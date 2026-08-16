import os
import time
import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import urllib3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
import numpy as np

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = 'https://puntosdecalor.ideam.gov.co/archivos-csv/'
DATA_DIR = Path(__file__).parent / 'data'
DATA_DIR.mkdir(exist_ok=True)

START_DATE = datetime.date(2024, 1, 1)
END_DATE = datetime.date.today()

WORKERS = 20
TIMEOUT = 30
RETRY = 3
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0'
}

def date_range(start: datetime.date, end: datetime.date):
    current = start
    while current <= end:
        yield current
        current += datetime.timedelta(days=1)

def filename(date: datetime.date) -> str:
    return f'Puntos_de_calor_Colombia_{date.isoformat()}.csv'

def local_path(date: datetime.date) -> Path:
    return DATA_DIR / filename(date)

def count_rows(path: Path) -> int:
    try:
        lines = path.read_bytes().splitlines()
        non_empty = [l for l in lines if l.strip()]
        return max(0, len(non_empty) - 1)
    except Exception:
        return 0

def download_one(date: datetime.date) -> tuple[datetime.date, int | None]:
    path = local_path(date)
    if path.exists() and path.stat().st_size > 50:
        return date, count_rows(path)

    url = BASE_URL + filename(date)
    for attempt in range(RETRY + 1):
        try:
            r = requests.get(url, headers=HEADERS, verify=False, timeout=TIMEOUT)
            if r.status_code == 404:
                return date, None
            r.raise_for_status()
            content = r.content
            if len(content) < 10 or content.strip().startswith(b'<!DOC') or content.strip().startswith(b'<html'):
                return date, None
            path.write_bytes(content)
            return date, count_rows(path)
        except requests.RequestException:
            if attempt < RETRY:
                time.sleep(1)
            else:
                return date, None

def download_all() -> dict[datetime.date, int]:
    dates = list(date_range(START_DATE, END_DATE))
    results: dict[datetime.date, int] = {}
    total = len(dates)
    done = 0

    print(f'Downloading {total} daily files ({START_DATE} -> {END_DATE}) ...')
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {pool.submit(download_one, d): d for d in dates}
        for fut in as_completed(futures):
            date, count = fut.result()
            done += 1
            if count is not None:
                results[date] = count
            if done % 50 == 0 or done == total:
                print(f'  {done}/{total} processed - {len(results)} files OK')

    return results

def monthly_averages(daily: dict[datetime.date, int]) -> pd.Series:
    s = pd.Series(daily)
    s.index = pd.to_datetime(s.index)
    s = s.sort_index()
    monthly = s.resample('MS').mean()
    return monthly

def make_plot(monthly: pd.Series, out_path: Path):
    BG = '#0b0f19'
    PANEL = '#111827'
    ACCENT = '#ff6b6b'
    LINE = '#38bdf8'
    GRID = '#1f2937'
    TEXT = '#f3f4f6'
    TEXT2 = '#9ca3af'
    FILL = '#38bdf8'

    fig, ax = plt.subplots(figsize=(16, 7.5), facecolor=BG)
    ax.set_facecolor(PANEL)

    x = monthly.index
    y = monthly.values

    ax.fill_between(x, y, alpha=0.18, color=FILL)
    ax.plot(x, y, color=LINE, linewidth=2.8, zorder=3, marker='o', markersize=5, markerfacecolor=ACCENT, markeredgecolor=BG)

    max_y = max(y) if len(y) > 0 else 100
    ax.set_ylim(0, max_y * 1.18)

    if len(y) > 0:
        idx_max = np.argmax(y)
        max_date_str = x[idx_max].strftime('%b %Y')
        ax.annotate(
            f'Máximo: {y[idx_max]:,.0f} ({max_date_str})',
            xy=(x[idx_max], y[idx_max]),
            xytext=(x[idx_max], y[idx_max] + max_y * 0.07),
            color=ACCENT,
            fontsize=10,
            fontweight='bold',
            ha='center',
            arrowprops=dict(arrowstyle='->', color=ACCENT, lw=1.5),
        )

    ax.yaxis.grid(True, color=GRID, linewidth=0.8, linestyle='--')
    ax.xaxis.grid(True, color=GRID, linewidth=0.5, linestyle=':')
    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)

    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b\n%Y'))
    plt.setp(ax.get_xticklabels(), color=TEXT2, fontsize=8.5, rotation=0)

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:,.0f}'))
    plt.setp(ax.get_yticklabels(), color=TEXT2, fontsize=9)

    ax.set_ylabel('Promedio diario de puntos de calor (filas por archivo)', color=TEXT, fontsize=11, labelpad=12)
    ax.set_xlabel('Mes / Año', color=TEXT, fontsize=11, labelpad=10)

    fig.suptitle(
        'Puntos de Calor en Colombia - Promedio Mensual del Total Diario',
        color=TEXT, fontsize=16, fontweight='bold', y=0.97,
    )
    ax.set_title(
        'Fuente: IDEAM (archivos CSV de puntos de calor)  •  2024 - 2026',
        color=TEXT2, fontsize=10, pad=8,
    )

    ax.tick_params(colors=TEXT2, which='both')

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, dpi=200, bbox_inches='tight', facecolor=BG)
    print(f'\nPlot saved -> {out_path}')
    plt.close(fig)

if __name__ == '__main__':
    daily = download_all()

    if not daily:
        print('No data downloaded. Check network or server status.')
        raise SystemExit(1)

    print(f'\nBuilding monthly aggregates from {len(daily)} daily counts ...')
    
    # Save daily counts csv
    daily_df = pd.DataFrame(list(daily.items()), columns=['date', 'daily_heat_points']).sort_values('date')
    daily_csv_path = DATA_DIR / 'daily_counts.csv'
    daily_df.to_csv(daily_csv_path, index=False)
    print(f'Daily counts saved -> {daily_csv_path}')

    monthly = monthly_averages(daily)

    summary_path = DATA_DIR / 'monthly_averages.csv'
    monthly.to_csv(summary_path, header=['avg_daily_hotspots'])
    print(f'Monthly summary saved -> {summary_path}')
    print('\nMonthly Averages Table (2024 - 2026):')
    print(monthly.to_string())

    plot_path = DATA_DIR / 'puntos_de_calor_colombia_2024_2026.png'
    make_plot(monthly, plot_path)

    # Also save a copy in root directory for easy access
    root_plot_path = Path(__file__).parent / 'puntos_de_calor_colombia_2024_2026.png'
    make_plot(monthly, root_plot_path)

    print('\nDone!')


