"""
Module 03 — Schedule Optimisation & Savings Analysis (Model-Predicted Dispatch)
Hyderabad Waste Management AI Project — ClearRoute

Dispatch decisions are driven by XGBoost fill-level predictions,
NOT by ground-truth fill_level_percent, making this a realistic
simulation of the deployed AI system.
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_CSV  = os.path.join(BASE_DIR, "data",    "processed", "hyderabad_waste_master.csv")
MODEL_PATH  = os.path.join(BASE_DIR, "outputs", "models",    "xgb_daily_fill.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "outputs", "models",    "scaler.pkl")
OUT_FIGS    = os.path.join(BASE_DIR, "outputs", "figures")
OUT_PROC    = os.path.join(BASE_DIR, "outputs", "processed")

os.makedirs(OUT_FIGS, exist_ok=True)
os.makedirs(OUT_PROC, exist_ok=True)

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
FEATURES = [
    "zone_type_encoded", "weather_encoded", "population_density",
    "area_sq_km", "latitude", "longitude", "avg_income_level",
    "landfill_distance_km", "seasonal_factor", "festival_flag",
    "traffic_factor", "day_of_week", "month", "is_weekend",
    "day_of_year", "quarter", "rolling_avg_7d", "rolling_avg_30d",
    "lag_1", "lag_7", "waste_per_capita",
]

DISPATCH_THRESHOLD = 70      # predicted fill >= this → dispatch
OVERFLOW_PENALTY   = 500     # rupees per overflow event

# Color palette
STATIC_CLR   = "#4E8FA8"    # blue  — Static scenario
AI_CLR       = "#8DAE86"    # green — AI scenario
OVERFLOW_CLR = "#E07070"    # red   — overflow events
ACCENT_CLR   = "#E07B4F"    # orange — savings line / avg dashed line
BG           = "#F5F9FB"

ZONE_COLORS = {
    "Residential": STATIC_CLR,
    "Commercial":  AI_CLR,
    "Market":      "#A8744E",
}

ZONE_TYPES = ["Residential", "Commercial", "Market"]
MONTH_NAMES = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def indian_fmt(n):
    """Format integer in Indian comma style (e.g. 1,23,45,678)."""
    s = str(int(round(abs(n))))
    if len(s) <= 3:
        return ("-" if n < 0 else "") + s
    tail  = s[-3:]
    s     = s[:-3]
    parts = []
    while len(s) > 2:
        parts.append(s[-2:])
        s = s[:-2]
    if s:
        parts.append(s)
    result = ",".join(reversed(parts)) + "," + tail
    return ("-" if n < 0 else "") + result


def section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — LOAD DATA AND GENERATE PREDICTIONS
# ─────────────────────────────────────────────────────────────────────────────
section("Step 1 — Load Data & Generate Predictions")

# Load master dataset
df_full = pd.read_csv(MASTER_CSV, parse_dates=["date"])
print(f"  Master loaded        : {df_full.shape}")

# Drop rows where lag / rolling features are null (matches Module 2 daily setup)
lag_cols = ["lag_1", "lag_7", "rolling_avg_7d", "rolling_avg_30d"]
df = df_full.dropna(subset=lag_cols).reset_index(drop=True)
print(f"  After dropping NaNs  : {df.shape}  ({len(df_full) - len(df)} rows removed)")

# Load model artefacts
xgb_model = joblib.load(MODEL_PATH)
scaler    = joblib.load(SCALER_PATH)
print(f"  XGB model loaded     : {MODEL_PATH.split(os.sep)[-1]}")
print(f"  Scaler loaded        : {SCALER_PATH.split(os.sep)[-1]}")

# Scale features — transform only, do NOT refit
X_scaled = scaler.transform(df[FEATURES])

# Predict fill level
predicted_fill = xgb_model.predict(X_scaled)
df["predicted_fill"] = predicted_fill

# Sanity checks
corr = np.corrcoef(df["fill_level_percent"], predicted_fill)[0, 1]
mae  = mean_absolute_error(df["fill_level_percent"], predicted_fill)
print(f"\n  Prediction sanity check:")
print(f"    Correlation (pred vs actual fill) : {corr:.4f}  {'[OK >0.95]' if corr > 0.95 else '[WARN <0.95]'}")
print(f"    MAE (predicted vs actual fill)    : {mae:.4f} %")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — SCENARIO DEFINITIONS
# ─────────────────────────────────────────────────────────────────────────────
section("Step 2 — Scenario Setup")

# Dispatch flags
df["dispatch_static"] = True
df["dispatch_ai"]     = df["predicted_fill"] >= DISPATCH_THRESHOLD

# Overflow: actual bin full (>=100) but AI did NOT dispatch (model under-predicted)
df["is_overflow"] = (df["fill_level_percent"] >= 100) & (~df["dispatch_ai"])

# Per-row costs
df["cost_static"] = df["total_operational_cost"]
df["cost_ai"] = np.where(
    df["dispatch_ai"],
    df["total_operational_cost"],
    np.where(df["is_overflow"], OVERFLOW_PENALTY, 0.0),
)

print(f"  Dispatch threshold   : predicted_fill >= {DISPATCH_THRESHOLD}%")
print(f"  AI dispatches        : {df['dispatch_ai'].sum():,} of {len(df):,} zone-days")
print(f"  AI skips             : {(~df['dispatch_ai']).sum():,}")
print(f"  Overflow events      : {df['is_overflow'].sum():,}  (actual fill >= 100 and no dispatch)")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — CALCULATE RESULTS
# ─────────────────────────────────────────────────────────────────────────────
section("Step 3 — Scenario Metrics")

# --- Scenario A (Static)
trips_A = len(df)
cost_A  = df["cost_static"].sum()
fuel_A  = df["fuel_consumed_liters"].sum()
co2_A   = df["co2_emission_kg"].sum()

# --- Scenario B (AI)
trips_B          = int(df["dispatch_ai"].sum())
cost_B           = df["cost_ai"].sum()
fuel_B           = df.loc[df["dispatch_ai"], "fuel_consumed_liters"].sum()
co2_B            = df.loc[df["dispatch_ai"], "co2_emission_kg"].sum()
overflow_events  = int(df["is_overflow"].sum())
overflow_rate    = overflow_events / len(df) * 100

# --- Savings
trips_saved  = trips_A - trips_B
pct_saved    = trips_saved / trips_A * 100
cost_saved   = cost_A   - cost_B
fuel_saved   = fuel_A   - fuel_B
co2_avoided  = co2_A    - co2_B

print(f"\n  Scenario A (Static):")
print(f"    Trips    : {trips_A:,}")
print(f"    Cost     : Rs {cost_A:,.0f}")
print(f"    Fuel     : {fuel_A:,.1f} L")
print(f"    CO2      : {co2_A:,.1f} kg")

print(f"\n  Scenario B (AI-Predicted Dispatch):")
print(f"    Trips    : {trips_B:,}")
print(f"    Cost     : Rs {cost_B:,.0f}")
print(f"    Fuel     : {fuel_B:,.1f} L")
print(f"    CO2      : {co2_B:,.1f} kg")
print(f"    Overflow : {overflow_events} events  ({overflow_rate:.2f}% of zone-days)")
print(f"\n  Implementation cost  : Rs 0  (software-only — no capital expenditure assumed)")

# ─────────────────────────────────────────────────────────────────────────────
# ZONE-TYPE BREAKDOWN
# ─────────────────────────────────────────────────────────────────────────────
section("Breakdown by Zone Type")

zone_rows = []
for zt in ZONE_TYPES:
    dfz = df[df["zone_type"] == zt]
    t_a = len(dfz)
    t_b = int(dfz["dispatch_ai"].sum())
    c_a = dfz["cost_static"].sum()
    c_b = dfz["cost_ai"].sum()
    f_a = dfz["fuel_consumed_liters"].sum()
    f_b = dfz.loc[dfz["dispatch_ai"], "fuel_consumed_liters"].sum()
    e_a = dfz["co2_emission_kg"].sum()
    e_b = dfz.loc[dfz["dispatch_ai"], "co2_emission_kg"].sum()
    ovf = int(dfz["is_overflow"].sum())

    zone_rows.append({
        "Zone Type":       zt,
        "Trips (Static)":  t_a,
        "Trips (AI)":      t_b,
        "Trips Saved":     t_a - t_b,
        "Trip Reduc.":     f"{(t_a - t_b) / t_a * 100:.1f}%",
        "Cost Saved (Rs)": f"{c_a - c_b:,.0f}",
        "Fuel Saved (L)":  f"{f_a - f_b:,.1f}",
        "CO2 Avoided(kg)": f"{e_a - e_b:,.1f}",
        "Overflow":        ovf,
    })

zone_df = pd.DataFrame(zone_rows)
print(zone_df.to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# MONTHLY BREAKDOWN
# ─────────────────────────────────────────────────────────────────────────────
section("Monthly Breakdown")

monthly_rows = []
for m in range(1, 13):
    dfm = df[df["month"] == m]
    dis = dfm[dfm["dispatch_ai"]]
    skp = dfm[~dfm["dispatch_ai"]]

    c_a  = dfm["cost_static"].sum()
    c_b  = dfm["cost_ai"].sum()
    f_a  = dfm["fuel_consumed_liters"].sum()
    f_b  = dis["fuel_consumed_liters"].sum()
    e_a  = dfm["co2_emission_kg"].sum()
    e_b  = dis["co2_emission_kg"].sum()
    ovf  = int(dfm["is_overflow"].sum())

    monthly_rows.append({
        "Month":         MONTH_NAMES[m - 1],
        "month_num":     m,
        "trips_static":  len(dfm),
        "trips_ai":      len(dis),
        "cost_static":   c_a,
        "cost_ai":       c_b,
        "cost_saved":    c_a - c_b,
        "fuel_static":   f_a,
        "fuel_ai":       f_b,
        "fuel_saved":    f_a - f_b,
        "co2_static":    e_a,
        "co2_ai":        e_b,
        "co2_avoided":   e_a - e_b,
        "overflow":      ovf,
    })

monthly_df = pd.DataFrame(monthly_rows)
print(
    monthly_df[["Month","trips_static","trips_ai","cost_saved","fuel_saved","co2_avoided","overflow"]]
    .rename(columns={
        "trips_static": "Trips-Static",
        "trips_ai":     "Trips-AI",
        "cost_saved":   "Cost-Saved(Rs)",
        "fuel_saved":   "Fuel-Saved(L)",
        "co2_avoided":  "CO2-Avoided(kg)",
        "overflow":     "Overflow",
    })
    .to_string(index=False, float_format="{:,.1f}".format)
)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — HEADLINE RESULTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n")
print("=" * 52)
print("CLEARROUTE -- KEY RESULTS (Model-Predicted Dispatch)")
print("=" * 52)
print(f"Prediction MAE (fill level):  {mae:.2f} %")
print(f"Total trips -- Static:         {trips_A:,}")
print(f"Total trips -- AI:              {trips_B:,}")
print(f"Trips saved:                  {trips_saved:,} ({pct_saved:.1f}%)")
print(f"Annual cost saved:            Rs {indian_fmt(cost_saved)}")
print(f"Fuel saved:                   {fuel_saved:,.0f} litres")
print(f"CO2 avoided:                  {co2_avoided:,.0f} kg")
print(f"Overflow events:              {overflow_events} ({overflow_rate:.2f}% of zone-days)")
print("=" * 52)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — SAVE OUTPUT CSVs
# ─────────────────────────────────────────────────────────────────────────────
section("Step 5 — Save Output CSVs")

# Full row-level results
row_csv = df[[
    "zone_id", "zone_name", "zone_type", "date",
    "fill_level_percent", "predicted_fill",
    "dispatch_ai", "dispatch_static",
    "cost_ai", "cost_static", "is_overflow",
]].copy()
row_csv.columns = [
    "zone_id", "zone_name", "zone_type", "date",
    "actual_fill", "predicted_fill",
    "dispatch_ai", "dispatch_static",
    "cost_ai", "cost_static", "is_overflow",
]
p1 = os.path.join(OUT_PROC, "optimization_results.csv")
row_csv.to_csv(p1, index=False)
print(f"  Saved row-level     : {p1}  ({len(row_csv):,} rows)")

# Monthly summary
p2 = os.path.join(OUT_PROC, "optimization_monthly.csv")
monthly_df.to_csv(p2, index=False)
print(f"  Saved monthly       : {p2}  ({len(monthly_df)} rows)")

# Zone-type summary
p3 = os.path.join(OUT_PROC, "optimization_by_zonetype.csv")
zone_df.to_csv(p3, index=False)
print(f"  Saved zone-type     : {p3}  ({len(zone_df)} rows)")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 — VISUALISATIONS
# ─────────────────────────────────────────────────────────────────────────────
section("Step 6 — Generating Figures")

# ── Figure 1: Monthly cost — grouped bar + savings overlay line ───────────────
fig1, ax1a = plt.subplots(figsize=(14, 6))
fig1.patch.set_facecolor(BG)
ax1a.set_facecolor(BG)

x     = np.arange(12)
width = 0.35

ax1a.bar(x - width / 2, monthly_df["cost_static"] / 1e6,
         width, color=STATIC_CLR, alpha=0.85, label="Static Cost")
ax1a.bar(x + width / 2, monthly_df["cost_ai"]     / 1e6,
         width, color=AI_CLR,     alpha=0.85, label="AI Cost")

ax1a.set_xlabel("Month", fontsize=10)
ax1a.set_ylabel("Total Cost (Rs, millions)", fontsize=10)
ax1a.set_title("Monthly Cost: Static vs AI Schedule (Model-Predicted Dispatch)",
               fontsize=12, fontweight="bold")
ax1a.set_xticks(x)
ax1a.set_xticklabels(MONTH_NAMES, fontsize=9)
ax1a.tick_params(axis="y", labelsize=9)

ax1b = ax1a.twinx()
ax1b.set_facecolor(BG)
ax1b.plot(x, monthly_df["cost_saved"] / 1e3, color=ACCENT_CLR, linewidth=2.5,
          marker="o", markersize=5, label="Monthly Savings (Rs '000)")
ax1b.set_ylabel("Monthly Savings (Rs, thousands)", fontsize=10, color=ACCENT_CLR)
ax1b.tick_params(axis="y", labelcolor=ACCENT_CLR, labelsize=9)

lines1, lbl1 = ax1a.get_legend_handles_labels()
lines2, lbl2 = ax1b.get_legend_handles_labels()
ax1a.legend(lines1 + lines2, lbl1 + lbl2, fontsize=9, loc="upper left")

plt.tight_layout()
p_fig1 = os.path.join(OUT_FIGS, "03_cost_savings_monthly.png")
plt.savefig(p_fig1, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p_fig1}")

# ── Figure 2: Trips by zone type — grouped bar ────────────────────────────────
fig2, ax2 = plt.subplots(figsize=(9, 6))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(BG)

x2    = np.arange(len(ZONE_TYPES))
w2    = 0.35
t_sta = [next(r["Trips (Static)"] for r in zone_rows if r["Zone Type"] == zt) for zt in ZONE_TYPES]
t_ai  = [next(r["Trips (AI)"]     for r in zone_rows if r["Zone Type"] == zt) for zt in ZONE_TYPES]

b1 = ax2.bar(x2 - w2 / 2, t_sta, w2, color=STATIC_CLR, alpha=0.85, label="Static trips")
b2 = ax2.bar(x2 + w2 / 2, t_ai,  w2, color=AI_CLR,     alpha=0.85, label="AI trips")

for bar, val in zip(b1, t_sta):
    ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 40,
             f"{val:,}", ha="center", va="bottom", fontsize=8)
for bar, val in zip(b2, t_ai):
    ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 40,
             f"{val:,}", ha="center", va="bottom", fontsize=8)

ax2.set_title("Annual Trips by Zone Type: Static vs AI (Model-Predicted)",
              fontsize=12, fontweight="bold")
ax2.set_xlabel("Zone Type", fontsize=10)
ax2.set_ylabel("Total Trips", fontsize=10)
ax2.set_xticks(x2)
ax2.set_xticklabels(ZONE_TYPES, fontsize=10)
ax2.tick_params(axis="y", labelsize=9)
ax2.legend(fontsize=9)

plt.tight_layout()
p_fig2 = os.path.join(OUT_FIGS, "03_trips_comparison.png")
plt.savefig(p_fig2, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p_fig2}")

# ── Figure 3: Monthly CO2 avoided ────────────────────────────────────────────
fig3, ax3 = plt.subplots(figsize=(12, 6))
fig3.patch.set_facecolor(BG)
ax3.set_facecolor(BG)

avg_co2 = monthly_df["co2_avoided"].mean()
bar_colors3 = [AI_CLR if v >= avg_co2 else STATIC_CLR for v in monthly_df["co2_avoided"]]
bars3 = ax3.bar(MONTH_NAMES, monthly_df["co2_avoided"],
                color=bar_colors3, alpha=0.85, width=0.6)

for bar, val in zip(bars3, monthly_df["co2_avoided"]):
    ax3.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + monthly_df["co2_avoided"].max() * 0.01,
             f"{val:,.0f}", ha="center", va="bottom", fontsize=8)

ax3.axhline(avg_co2, color=ACCENT_CLR, linewidth=1.8, linestyle="--",
            label=f"Monthly avg: {avg_co2:,.0f} kg")
ax3.set_title("Monthly CO2 Avoided (kg) — AI vs Static (Model-Predicted)",
              fontsize=12, fontweight="bold")
ax3.set_xlabel("Month", fontsize=10)
ax3.set_ylabel("CO2 Avoided (kg)", fontsize=10)
ax3.tick_params(axis="both", labelsize=9)
ax3.legend(fontsize=9)

plt.tight_layout()
p_fig3 = os.path.join(OUT_FIGS, "03_co2_savings.png")
plt.savefig(p_fig3, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p_fig3}")

# ── Figure 4: Predicted vs Actual fill — scatter coloured by zone_type ────────
fig4, ax4 = plt.subplots(figsize=(9, 8))
fig4.patch.set_facecolor(BG)
ax4.set_facecolor(BG)

# Plot non-overflow points per zone type
for zt, clr in ZONE_COLORS.items():
    mask = (df["zone_type"] == zt) & (~df["is_overflow"])
    ax4.scatter(
        df.loc[mask, "fill_level_percent"],
        df.loc[mask, "predicted_fill"],
        c=clr, alpha=0.25, s=6, label=zt, rasterized=True,
    )

# Overlay overflow points in red (actual >=100 but model under-predicted)
if df["is_overflow"].any():
    ovf_mask = df["is_overflow"]
    ax4.scatter(
        df.loc[ovf_mask, "fill_level_percent"],
        df.loc[ovf_mask, "predicted_fill"],
        c=OVERFLOW_CLR, alpha=0.8, s=30, zorder=5,
        label=f"Overflow ({overflow_events} events)", marker="x", linewidths=1.5,
    )

# Perfect-prediction diagonal
diag_min = min(df["fill_level_percent"].min(), df["predicted_fill"].min())
diag_max = max(df["fill_level_percent"].max(), df["predicted_fill"].max())
ax4.plot([diag_min, diag_max], [diag_min, diag_max],
         color="black", linewidth=1.2, linestyle="--", label="Perfect prediction (y = x)")

ax4.set_title(
    f"Predicted vs Actual Fill Level\n"
    f"Corr = {corr:.4f}   MAE = {mae:.2f}%   n = {len(df):,}",
    fontsize=12, fontweight="bold",
)
ax4.set_xlabel("Actual fill_level_percent (%)", fontsize=10)
ax4.set_ylabel("Predicted fill_level_percent (%)", fontsize=10)
ax4.tick_params(axis="both", labelsize=9)
ax4.legend(fontsize=9, markerscale=2)

plt.tight_layout()
p_fig4 = os.path.join(OUT_FIGS, "03_prediction_vs_actual.png")
plt.savefig(p_fig4, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p_fig4}")

print("\n" + "=" * 60)
print("Module 03 complete.")
print("=" * 60)
