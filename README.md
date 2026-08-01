# ClearRoute — Techno-Economic Analysis of AI-Driven Waste Collection

*Research project, Woxsen University, 2025 — Hyderabad, 80 simulated zones, 365 days of dispatch data.*

## What it does

ClearRoute simulates a smart waste management system for Hyderabad and measures whether AI-driven dispatch actually beats a fixed collection schedule. It combines IoT fill-level sensors, ML demand forecasting, route optimization, anomaly detection, and recycling-revenue modeling into one techno-economic picture — the kind of analysis a city would need before actually investing in this.

## What it found

| Metric | Result |
|---|---|
| Trip reduction vs. fixed schedule | 69% |
| Annual cost savings | Rs 14.57 crore |
| CO2 avoided | 32,400 kg/year |
| Recycling revenue | Rs 2.31 crore/year |
| Best forecasting model | XGBoost, R² = 0.997 |

Switching from a static daily collection schedule to threshold-triggered AI dispatch cuts annual trips from about 15,400 to 4,700 across all 80 zones, without any overflow events at the chosen 70% fill threshold.

## How it's built

Six sequential Python modules take synthetic IoT data through enrichment, model training (XGBoost/Random Forest/Linear Regression across three forecasting horizons), route optimization, threshold sensitivity analysis, anomaly detection (IsolationForest plus Z-score), and recycling revenue modeling. Results feed a six-tab Streamlit dashboard with interactive maps and charts, and a separate React landing page presents the project narratively.

```
ClearRoute/
├── dataset_generation.py      # synthetic IoT data generator
├── modules/                   # 6 analysis modules, run in order
├── dashboard/app.py           # Streamlit analytics dashboard
├── landing/                   # React + Tailwind landing page
└── outputs/                   # figures, trained models, result CSVs
```

## Running it

Needs Python 3.11+ and Node 18+.

```
pip install -r requirements.txt
python dataset_generation.py
python rerun_modules.py                    # runs all 6 modules
python -m streamlit run dashboard/app.py   # localhost:8501

cd landing && npm install && npm run dev   # localhost:5173 (optional)
```

## Data

All data is synthetically generated for simulation purposes — 80 zones (residential, commercial, market) with a year of daily sensor readings, about 29,200 records total. Submitted as academic research; no real operational data involved.
