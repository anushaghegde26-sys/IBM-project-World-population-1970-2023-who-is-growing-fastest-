# 🌍 World Population 1970–2023: Who is Growing Fastest?

> **A complete end-to-end data analytics project** — from raw CSV to a fully interactive HTML report with 30+ Python-generated charts, statistical tests, feature engineering, and Parquet exports.

---

## 👩‍🎓 Student Details

| Field | Details |
|---|---|
| **Name** | Anusha G Hegde |
| **Reg No.** | 26250118 |
| **Branch** | MCA |
| **Year** | 1st Year |
| **College** | St. Aloysius (Deemed to be University), Mangalore |
| **Date** | 19 / 12 / 2026 |

---

## 📌 Project Overview

This project analyses world population data from **1970 to 2023** across **234 countries and territories** to identify the fastest-growing countries and continents. It compares population changes, growth rates, density patterns, and long-term trends to understand how the global population is evolving.

The entire analysis pipeline — data loading, cleaning, profiling, EDA, feature engineering, and visualisation — is written in **Python** and the final findings are presented in a **3-panel interactive HTML report** styled with the St. Aloysius University brand colours (navy blue & gold).

---

## 🔗 Dataset

| Property | Details |
|---|---|
| **Source** | Kaggle |
| **Dataset** | [World Population Data — sazidthe1](https://www.kaggle.com/datasets/sazidthe1/world-population-data) |
| **File** | `world_population_data.csv` |
| **Size** | 27.5 KB |
| **Rows** | 234 (countries & territories) |
| **Columns** | 17 |
| **Years Covered** | 1970, 1980, 1990, 2000, 2010, 2015, 2020, 2022, 2023 |
| **Continents** | 6 (Africa, Asia, Europe, North America, Oceania, South America) |

---

## 📁 Project Structure

```
myproject/
│
├── archive/
│   └── world_population_data.csv       # Raw dataset
│
├── output/
│   ├── world_population_report.html    # ✅ Final HTML report (open in browser)
│   ├── world_population_final.parquet  # Cleaned wide-format dataset (234 × 34 cols)
│   ├── world_population_long.parquet   # Long/melted dataset (2,106 × 21 cols)
│   ├── analysis.json                   # Base analysis data + chart b64
│   ├── eda_data.json                   # EDA stats + chart b64
│   ├── feature_eng_summary.json        # Feature engineering summaries
│   └── profile_data.json               # Dataset profile metadata
│
├── analyze.py                          # Core analysis + chart generation
├── build_report.py                     # Initial HTML report builder
├── build_about_section.py              # About Data section
├── build_advcleaning_section.py        # Advanced Cleaning section
├── build_deepprofile_section.py        # Deep Profile section
├── build_eda_section.py                # EDA section
├── build_features_section.py          # Feature Engineering section
├── audit_data.py                       # Data quality audit script
├── run_eda.py                          # EDA computations + chart generation
├── run_feature_eng.py                  # Feature engineering pipeline
├── run_profile.py                      # Dataset profiling
├── remove_sections.py                  # Section management utility
└── README.md                           # This file
```

---

## 🚀 How to Run

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/world-population-analysis.git
cd world-population-analysis
```

### 2. Install dependencies

```bash
pip install pandas numpy matplotlib seaborn scipy pyarrow
```

### 3. Run the full pipeline

```bash
# Step 1 — Core analysis + initial charts
python analyze.py

# Step 2 — Build the base HTML report
python build_report.py

# Step 3 — Run EDA computations
python run_eda.py

# Step 4 — Run feature engineering + save Parquet
python run_feature_eng.py

# Step 5 — Inject all sections into the report
python build_about_section.py
python build_advcleaning_section.py
python build_deepprofile_section.py
python build_eda_section.py
python build_features_section.py
```

### 4. Open the report

```bash
# Windows
start output/world_population_report.html

# macOS
open output/world_population_report.html

# Linux
xdg-open output/world_population_report.html
```

---

## 📊 Report Sections

The final HTML report is a **3-panel layout** (Left Nav | Center Content | Right Panel):

| # | Section | Description |
|---|---|---|
| 1 | 🗂️ **About Data** | Dataset title, description, data preview table (colour-coded columns), column descriptions |
| 2 | 📈 **EDA** | Per-column histograms + KDE + box + Q-Q plots, normality tests, outlier maps, transformations, group comparisons, log-scale density |
| 3 | ⚙️ **Feature Engineering** | 7 derived columns, 4 binning columns, groupby aggregations, pivot tables, rankings, LEFT JOIN, Parquet export |
| 4 | 🧬 **Deep Profile** | df.info(), missing-value map, duplicate checks, numeric & categorical summaries with sparklines, data dictionary |
| 5 | 🔬 **Adv. Cleaning** | 8-step fix log, type casting, text cleaning, outlier flagging, population decline detection, melt transformation, world total verification, before/after comparison |
| 6 | 📋 **Dataset Overview** | 8 KPI cards |
| 7 | 🏆 **Top 10 Countries** | Scrollable table — top 10 most populous countries 2023 |
| 8 | 📐 **Descriptive Stats** | Mean, median, std, min, max per column |
| 9 | 📊 **Population Charts** | Top 10 bar + continent pie |
| 10 | 📈 **Growth Trends** | 1970–2023 line chart (top 7 countries) |
| 11 | 🌱 **Growth Rates** | Fastest & slowest growing countries |
| 12 | 🏙️ **Density** | Top 10 densest countries + continent growth chart |
| 13 | 💡 **Key Insights** | 7 data-driven story points |

---

## 🔑 Key Findings

| Finding | Detail |
|---|---|
| 🥇 Most populous country (2023) | **India** — 1.43 Billion (overtook China) |
| 📈 Fastest annual growth | **Syria** +4.98% / **Moldova** +4.98% |
| 📉 Fastest decline | **Ukraine** −7.45% (geopolitical conflict) |
| 🏙️ Densest territory | **Macau** — 21,403 people/km² |
| 🌱 Continent growing fastest | **Africa** — avg 2.13%/year |
| 🌍 Largest 53-year growth | **UAE** — +3,093% (1970→2023) |
| 🔵 Most countries with decline | **Europe** — 7 of 10 declining countries |
| 📊 Total world population | **8.04 Billion** (2023) |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| **Python 3.x** | Core analysis language |
| **pandas** | Data loading, cleaning, transformation, groupby, pivot, melt |
| **numpy** | Numerical operations, log transforms |
| **matplotlib** | All chart generation (30+ charts) |
| **seaborn** | Violin plots, box plots, heatmaps, strip plots |
| **scipy.stats** | Shapiro-Wilk, D'Agostino, Kruskal-Wallis, KDE, Q-Q |
| **pyarrow** | Parquet file export |
| **HTML / CSS** | 3-panel report layout with St. Aloysius branding |

---

## 📦 Output Files

| File | Description |
|---|---|
| `output/world_population_report.html` | Full interactive HTML report — **open in any browser** |
| `output/world_population_final.parquet` | Wide-format cleaned dataset — 234 rows × 34 columns |
| `output/world_population_long.parquet` | Long/melted format — 2,106 rows × 21 columns (ideal for time-series) |

### Load Parquet files

```python
import pandas as pd

# Wide format (one row per country)
df = pd.read_parquet('output/world_population_final.parquet')

# Long format (one row per country per year)
df_long = pd.read_parquet('output/world_population_long.parquet')
```

---

## 🧹 Data Cleaning Summary

| Fix | Issue | Action |
|---|---|---|
| F01 | `growth rate` stored as `str` with "%" | Cast to `float64`, renamed `growth_rate` |
| F02 | `world percentage` stored as `str` with "%" | Cast to `float64`, renamed `world_pct` |
| F03 | Column names had UTF-8 encoding artifact (²→?) | Renamed to `area_km2`, `density_km2` |
| F04 | Potential whitespace in string columns | `.str.strip()` applied — 0 issues found |
| F05 | 2 territories have density = 0 (true density < 1) | Flagged with `density_flag` column |
| F06 | 4 growth rate outliers (IQR method) | Flagged with `growth_rate_flag` column |
| F07 | 83 countries show population decrease at some point | Flagged with `pop_decline_flag` column |
| F08 | World total vs UN estimate differs by 0.021% | Verified — within acceptable bounds |

> **0 rows were dropped.** All anomalies are flagged, not deleted.

---

## 📄 License

This project is for academic/educational purposes as part of the MCA curriculum at St. Aloysius (Deemed to be University), Mangalore.

Dataset is publicly available on Kaggle under open data terms:
[https://www.kaggle.com/datasets/sazidthe1/world-population-data](https://www.kaggle.com/datasets/sazidthe1/world-population-data)

---

<div align="center">
  <sub>Made with ❤️ by Anusha G Hegde · MCA 1st Year · St. Aloysius University · 2026</sub>
</div>
