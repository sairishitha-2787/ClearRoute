# ClearRoute — Techno-Economic Analysis of AI-Driven Waste Collection Optimization

> **Research Project · Woxsen University · 2025**
> Hyderabad, Telangana · 80 Simulated Zones · 365-Day AI Dispatch Analysis

---

## Overview

**ClearRoute** is a comprehensive techno-economic research project that simulates and evaluates a smart waste management system for Hyderabad using realistic data modeling. It integrates IoT monitoring, machine learning forecasting, route optimization, anomaly detection, and recycling revenue analysis to assess operational efficiency, cost savings, and environmental impact — providing a data-driven framework for sustainable urban waste management.

### Key Results

| Metric | Value |
|--------|-------|
| Trip Reduction | **69%** vs static schedule |
| Annual Cost Savings | **Rs 14.57 Cr** |
| CO2 Avoided | **32,400 kg/yr** |
| Recycling Revenue | **Rs 2.31 Cr/yr** |
| OPEX Offset | **10.9%** |
| ML Model Accuracy | **R² = 0.9969** (XGBoost) |
| Anomalies Detected | **Combined IsolationForest + Z-Score** |
| Zones Simulated | **80** (Residential, Commercial, Market) |

---

## Project Architecture

```
ClearRoute/
├── dataset_generation.py          # Synthetic data generator (IoT simulation)
├── rerun_modules.py               # One-shot script to run all 6 modules
│
├── modules/                       # 6 analysis modules (run sequentially)
│   ├── 01_data_enrichment.py      # Feature engineering + data validation
│   ├── 02_ml_models.py            # XGBoost, RF, LR model training + evaluation
│   ├── 03_optimization.py         # AI dispatch vs static schedule comparison
│   ├── 04_sensitivity_analysis.py # Threshold sweep + service violation analysis
│   ├── 05_anomaly_detection.py    # IsolationForest + Z-Score anomaly pipeline
│   └── 06_recycling_revenue.py    # Revenue modeling + segregation scenarios
│
├── dashboard/
│   └── app.py                     # Streamlit analytics dashboard (6 tabs)
│
├── landing/                       # React + Tailwind landing page
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/
│   │       ├── Navbar.jsx
│   │       ├── Hero.jsx
│   │       ├── StorySection.jsx   # Animated 5-step storytelling section
│   │       ├── Modules.jsx
│   │       ├── Showcase.jsx
│   │       ├── TechStack.jsx
│   │       └── Footer.jsx
│   ├── tailwind.config.js
│   └── package.json
│
├── data/
│   ├── raw/                       # Source synthetic datasets
│   └── processed/                 # Enriched master dataset + zone data
│
└── outputs/
    ├── figures/                   # 17 analysis PNG charts
    ├── models/                    # Trained ML model files (.pkl)
    └── processed/                 # Module output CSVs
```

---

## Tech Stack

### Backend / Analysis
| Tool | Purpose |
|------|---------|
| Python 3.11+ | Core language |
| Pandas + NumPy | Data manipulation |
| XGBoost | Primary ML model (waste + fill forecasting) |
| scikit-learn | Random Forest, Linear Regression, IsolationForest, scalers |
| SciPy | Statistical analysis |
| Matplotlib + Seaborn | Module-level figure generation |

### Dashboard
| Tool | Purpose |
|------|---------|
| Streamlit | Interactive analytics dashboard |
| Plotly | Interactive charts (transparent glassmorphism theme) |
| Folium + streamlit-folium | Interactive zone maps with pulsing markers |
| PyArrow | Required by streamlit-folium |

### Landing Page
| Tool | Purpose |
|------|---------|
| React 18 + Vite | Frontend framework + build tool |
| Tailwind CSS | Utility-first styling |
| Framer Motion | Scroll-triggered animations, counters, SVG paths |
| Google Fonts (Syne + DM Sans + Plus Jakarta Sans) | Typography |

---

## Module Descriptions

### Module 01 — Data Enrichment (`01_data_enrichment.py`)
- Merges raw IoT sensor data with zone dimension data
- Engineers 15+ features: rolling averages, seasonal flags, festival indicators, zone type encodings
- Validates data quality and exports `hyderabad_waste_master.csv`
- **Output:** `data/processed/hyderabad_waste_master.csv`, `outputs/figures/01_data_overview.png`

### Module 02 — ML Models (`02_ml_models.py`)
- Trains 3 model families × 2 targets × 3 horizons = **18 models**
- Models: XGBoost, Random Forest, Linear Regression
- Targets: `waste_generated_kg`, `fill_level_percent`
- Horizons: daily, weekly, monthly
- Best performer: **XGBoost daily** — R² = 0.9969, MAPE = 0.45%
- **Outputs:** `outputs/models/*.pkl`, `outputs/models/model_results.csv`, 4 figures

### Module 03 — Route Optimization (`03_optimization.py`)
- Simulates AI dispatch (threshold-based, ML-predicted fill levels) vs static daily schedule
- Computes trip reduction, cost savings, fuel savings, CO2 avoidance
- Uses Rs 850/trip cost model with 4.2 km average zone distance
- **Key result:** 69% trip reduction, Rs 14.57 Cr annual savings
- **Outputs:** 3 CSVs + 4 figures

### Module 04 — Sensitivity Analysis (`04_sensitivity_analysis.py`)
- Sweeps dispatch threshold from 50% to 95% fill
- Tracks trip reduction vs service violation rate trade-off
- Identifies optimal threshold at 70% (balanced efficiency + compliance)
- **Outputs:** `sensitivity_results.csv`, 2 figures

### Module 05 — Anomaly Detection (`05_anomaly_detection.py`)
- **IsolationForest** (contamination = 5%) — multivariate outliers across 7 features
- **Z-Score** (threshold = 2.5) — univariate waste volume extremes
- **Combined flag** — union of both methods
- Correlates anomalies with festival dates (primary driver)
- **Outputs:** `anomalies.csv`, 3 calendar/timeline/zone figures

### Module 06 — Recycling Revenue (`06_recycling_revenue.py`)
- Revenue per kg: **Rs 8.00/kg** (stable across zone types)
- Annual revenue: **Rs 2.31 Cr** (10.9% OPEX offset)
- XGBoost prediction: R² = 0.9969, MAPE = 0.45%
- Segregation scenarios: Base → +30% segregation = Rs 3.0 Cr (+Rs 69.39 L)
- **Outputs:** `recycling_results.csv`, `recycling_scenarios.csv`, 3 figures

---

## Setup & Installation

### Prerequisites
- Python 3.11+
- Node.js 18+

### 1. Clone the repository
```bash
git clone https://github.com/sairishitha-2787/ClearRoute.git
cd ClearRoute
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate synthetic dataset
```bash
python dataset_generation.py
```

### 4. Run all analysis modules
```bash
python rerun_modules.py
```
Or run individual modules:
```bash
python modules/01_data_enrichment.py
python modules/02_ml_models.py
python modules/03_optimization.py
python modules/04_sensitivity_analysis.py
python modules/05_anomaly_detection.py
python modules/06_recycling_revenue.py
```

### 5. Launch the dashboard
```bash
python -m streamlit run dashboard/app.py
```
Dashboard opens at [http://localhost:8501](http://localhost:8501)

### 6. Run the landing page (optional)
```bash
cd landing
npm install
npm run dev
```
Landing page opens at [http://localhost:5173](http://localhost:5173)

---

## Dashboard — 6 Analytical Tabs

| Tab | Content |
|-----|---------|
| **Overview** | 4 global KPIs + Folium fill-level map + top-10 zones bar + monthly cost comparison |
| **Zone Map** | Full-width Folium map (color by fill / waste / OPEX / revenue) + zone scatter |
| **ML Models** | Model comparison figures + highlighted results table + interactive R² grouped bars |
| **AI vs Static** | Cost savings KPIs + 4 Module 3 figures + interactive cost breakdown + sensitivity chart |
| **Anomalies** | 4 KPIs + timeline + calendar heatmap + monthly stacked bar + filterable records |
| **Recycling** | 3 revenue KPIs + 3 Module 6 figures + interactive scenario comparison + monthly dual-axis |

**Dashboard design:** Glassmorphism cards, pink/teal/sage palette, pulsing Folium DivIcon markers, animated Plotly charts.

---

## Landing Page

The landing page is a full React SPA with:

- **Hero** — Animated 3D sphere + stats
- **Story Section** — 5-step scroll-animated waste management journey with inline SVG illustrations
- **Modules** — 6 module cards with animated SVG icons
- **Showcase** — Key metrics + technology highlights
- **Tech Stack** — Tool cards with color-coded hover glows
- **Footer** — Animated logo mark

Design system: Pink (#FF6FAF) / Teal (#14B8A6) / Sage (#9DC08B) on navy text. Framer Motion scroll triggers.

---

## Data Description

### Simulated Dataset
- **80 zones** across Hyderabad (Residential: 40, Commercial: 30, Market: 10)
- **365 days** of daily IoT sensor readings
- **29,200 records** total in master dataset
- Features: fill level %, waste kg, temperature, humidity, population density, festival flags, day-of-week, rolling averages

### Zone Types
| Type | Count | Avg Fill | Revenue Contribution |
|------|-------|----------|----------------------|
| Residential | 40 | ~68% | Highest |
| Commercial | 30 | ~72% | Medium |
| Market | 10 | ~79% | Highest per zone |

---

## Results Summary

### Cost & Efficiency
- Static schedule: **~15,400 annual trips** (all 80 zones, daily)
- AI dispatch: **~4,700 annual trips** (threshold-triggered)
- Trip reduction: **69.4%**
- Annual fuel savings: **~47,800 litres**
- Cost savings: **Rs 14.57 Crore/year**

### Environmental
- CO2 reduction: **32,400 kg/year**
- Fuel saved: ~47,800 litres/year
- Zero overflow events at 70% dispatch threshold

### Revenue
- Recycling revenue: **Rs 2.31 Cr/year** (Rs 8.00/kg)
- OPEX offset: **10.9%**
- Potential at +30% segregation: **Rs 3.0 Cr/year**

---

## File Outputs Reference

```
outputs/
├── figures/
│   ├── 01_data_overview.png
│   ├── 02_model_comparison_{daily|weekly|monthly}.png
│   ├── 02_feature_importance.png
│   ├── 03_cost_savings_monthly.png
│   ├── 03_trips_comparison.png
│   ├── 03_co2_savings.png
│   ├── 03_prediction_vs_actual.png
│   ├── 04_sensitivity_curve.png
│   ├── 04_threshold_comparison.png
│   ├── 05_anomaly_timeline.png
│   ├── 05_anomaly_calendar.png
│   ├── 05_anomaly_zones.png
│   ├── 06_revenue_monthly.png
│   ├── 06_revenue_scenarios.png
│   └── 06_opex_vs_revenue.png
│
├── models/
│   ├── model_results.csv          # All 18 model metrics (R², MAE, RMSE)
│   ├── xgb_*.pkl                  # XGBoost models (daily/weekly/monthly)
│   ├── rf_*.pkl                   # Random Forest models
│   ├── lr_*.pkl                   # Linear Regression models
│   └── scaler.pkl                 # Feature scaler
│
└── processed/
    ├── optimization_monthly.csv   # Month-wise AI vs static trip/cost data
    ├── optimization_results.csv   # Annual summary
    ├── optimization_by_zonetype.csv
    ├── sensitivity_results.csv    # Threshold sweep results
    ├── anomalies.csv              # All flagged anomaly records
    ├── recycling_results.csv      # Monthly revenue breakdown by zone type
    └── recycling_scenarios.csv    # Segregation improvement scenarios
```

---

## Citation

```
ClearRoute: Techno-Economic Analysis of AI-Driven Waste Collection Optimization
Woxsen University, Hyderabad · 2025
GitHub: https://github.com/sairishitha-2787/ClearRoute
```

---

## License

This project is submitted as academic research. All data is synthetically generated for simulation purposes.
