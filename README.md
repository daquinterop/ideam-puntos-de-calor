<<<<<<< HEAD
# ideam-puntos-de-calor
A simple script to download and analyze the VIIRS hotspots data from IDEAM.
=======
# Puntos de Calor en Colombia (IDEAM) 2024 - 2026

Este proyecto descarga y procesa los archivos CSV diarios de **Puntos de Calor** publicados por el **IDEAM** (Instituto de Hidrología, Meteorología y Estudios Ambientales de Colombia) y genera un análisis de la evolución mensual del promedio diario de puntos de calor desde **enero de 2024 hasta agosto de 2026**.

## 📊 Gráfico de Promedio Mensual

![Promedio Mensual de Puntos de Calor en Colombia (2024-2026)](puntos_de_calor_colombia_2024_2026.png)

---

## 📈 Tabla de Promedios Mensuales (2024 - 2026)

| Año-Mes | Promedio Diario de Puntos de Calor (Filas/Día) |
| :--- | :--- |
| **2024-01** | **2,582.00** *(Pico máximo 2024)* |
| **2024-02** | 2,243.28 |
| **2024-03** | 1,818.48 |
| **2024-04** | 1,003.70 |
| **2024-05** | 136.13 |
| **2024-06** | 118.13 |
| **2024-07** | 197.06 |
| **2024-08** | 609.19 |
| **2024-09** | 666.27 |
| **2024-10** | 515.94 |
| **2024-11** | 305.83 |
| **2024-12** | 599.52 |
| **2025-01** | 1,607.32 |
| **2025-02** | 1,897.82 |
| **2025-03** | 1,857.71 |
| **2025-04** | 438.83 |
| **2025-05** | 161.32 |
| **2025-06** | 120.17 |
| **2025-07** | 304.23 |
| **2025-08** | 432.26 |
| **2025-09** | 464.67 |
| **2025-10** | 247.39 |
| **2025-11** | 289.70 |
| **2025-12** | 881.90 |
| **2026-01** | 662.13 |
| **2026-02** | 1,966.46 |
| **2026-03** | **2,208.93** *(Pico máximo 2026)* |
| **2026-04** | 433.13 |
| **2026-05** | 238.39 |
| **2026-06** | 240.57 |
| **2026-07** | 373.61 |
| **2026-08** | 790.88 |

---

## 🛠️ Requisitos y Ejecución

El proyecto está gestionado con [`uv`](https://github.com/astral-sh/uv).

### 1. Clonar el repositorio
```bash
git clone https://github.com/daquinterop/ideam-puntos-de-calor.git
cd ideam-puntos-de-calor
```

### 2. Ejecutar la descarga y generación de gráfica
```bash
uv run python download_and_plot.py
```

El script descargará en paralelo los archivos diarios desde la fuente oficial del IDEAM, almacenará los resúmenes en la carpeta `data/` y actualizará la imagen del gráfico.

---

## 🌐 Fuente de Datos

- **Fuente oficial**: [IDEAM - Archivos CSV de Puntos de Calor](https://puntosdecalor.ideam.gov.co/archivos-csv/)
- **Sensores**: VIIRS & MODIS (NASA FIRMS)
>>>>>>> a1920c9 (feat: add heat points download script, monthly aggregation, plot, and README)
