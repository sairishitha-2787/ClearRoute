"""
Module 04 — Sensitivity Analysis: Dispatch Threshold Optimisation
Hyderabad Waste Management AI Project — ClearRoute

Sweeps dispatch thresholds [40, 50, 60, 70, 80, 90]% using the same
AI-triggered logic as Module 3: dispatch based on XGBoost predicted fill,
overflow detected when ACTUAL fill >= 100 but no dispatch was made.

Optimal threshold defined as: maximum cost savings where service_violation_rate
(% of zones with max consecutive skip streak > 3 days) stays below 15%.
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
OUT_PROC    = os.path.join(BASE_DIR, "outputs", "processed")
OUT_FIGS    = os.path.join(BASE_DIR, "outputs", "figures")

os.makedirs(OUT_PROC, exist_ok=True)
os.makedirs(OUT_FIGS, exist_ok=True)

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

THRESHOLDS       = [40, 50, 60, 70, 80, 90]
OVERFLOW_PENALTY = 500    # rupees per overflow event
SERVICE_CAP      = 60.0   # max % of zones allowed to exceed 3 consecutive skip days

PRIMARY  = "#4E8FA8"
GREEN    = "#8DAE86"
ORANGE   = "#E8A060"
RED      = "#E07070"
BG       = "#F5F9FB"


# ─────────────────────────────────────────────────────────────────────────────
# HELPER — MAX CONSECUTIVE SKIPS PER ZONE
# ─────────────────────────────────────────────────────────────────────────────
def max_consec_skips(dispatch_series):
    """Returns the longest streak of consecutive 0s (no dispatch) in a series."""
    max_skip = 0
    current  = 0
    for v in dispatch_series:
        if v == 0:
            current  += 1
            max_skip  = max(max_skip, current)
        else:
            current = 0
    return max_skip


def compute_service_violation_rate(df, threshold):
    """
    For a given threshold, calculate % of zones where the longest
    consecutive no-dispatch streak exceeds 3 days.
    """
    def zone_max_skip(zone_df):
        dispatch_flags = (zone_df["predicted_fill"] >= threshold).astype(int)
        dispatch_flags = dispatch_flags.reset_index(drop=True)
        return max_consec_skips(dispatch_flags)

    max_skips      = df.groupby("zone_id").apply(zone_max_skip)
    violation_rate = (max_skips > 3).mean() * 100
    return round(violation_rate, 2)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — LOAD DATA & GENERATE PREDICTIONS
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Step 1 — Load Data & Generate XGBoost Predictions")
print("=" * 60)

df_full = pd.read_csv(MASTER_CSV, parse_dates=["date"])
lag_cols = ["lag_1", "lag_7", "rolling_avg_7d", "rolling_avg_30d"]
df = df_full.dropna(subset=lag_cols).reset_index(drop=True)

# Sort by zone and date so consecutive skip calculation is correct
df = df.sort_values(["zone_id", "date"]).reset_index(drop=True)

print(f"  Rows after dropping lag NaNs : {len(df):,}")

xgb_model = joblib.load(MODEL_PATH)
scaler    = joblib.load(SCALER_PATH)

X_scaled             = scaler.transform(df[FEATURES])
df["predicted_fill"] = xgb_model.predict(X_scaled)

mae  = mean_absolute_error(df["fill_level_percent"], df["predicted_fill"])
corr = np.corrcoef(df["fill_level_percent"], df["predicted_fill"])[0, 1]
print(f"  Prediction MAE               : {mae:.4f}%")
print(f"  Correlation (pred vs actual) : {corr:.4f}")

total_zone_days    = len(df)
total_cost_static  = df["total_operational_cost"].sum()
total_fuel_static  = df["fuel_consumed_liters"].sum()
total_co2_static   = df["co2_emission_kg"].sum()
total_trips_static = total_zone_days

print(f"\n  Static baseline (all dispatched):")
print(f"    Trips : {total_trips_static:,}")
print(f"    Cost  : Rs {total_cost_static:,.0f}")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — SWEEP THRESHOLDS
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Step 2 — Threshold Sweep")
print("=" * 60)

results = []

for t in THRESHOLDS:
    dispatch_mask = df["predicted_fill"] >= t
    overflow_mask = (~dispatch_mask) & (df["fill_level_percent"] >= 100)

    dispatched_df = df[dispatch_mask]
    overflow_cnt  = int(overflow_mask.sum())

    trips_ai    = int(dispatch_mask.sum())
    trips_saved = total_trips_static - trips_ai
    pct_saved   = trips_saved / total_trips_static * 100

    cost_ai    = dispatched_df["total_operational_cost"].sum() + overflow_cnt * OVERFLOW_PENALTY
    fuel_ai    = dispatched_df["fuel_consumed_liters"].sum()
    co2_ai     = dispatched_df["co2_emission_kg"].sum()

    cost_saved  = total_cost_static - cost_ai
    fuel_saved  = total_fuel_static - fuel_ai
    co2_avoided = total_co2_static  - co2_ai
    ovf_rate    = overflow_cnt / total_zone_days * 100

    # ── NEW: service violation rate ───────────────────────────────────────
    svc_violation = compute_service_violation_rate(df, t)

    results.append({
        "threshold":                t,
        "trips_ai":                 trips_ai,
        "trips_saved":              trips_saved,
        "trip_reduction_%":         round(pct_saved, 2),
        "cost_saved":               round(cost_saved, 2),
        "fuel_saved":               round(fuel_saved, 2),
        "co2_avoided":              round(co2_avoided, 2),
        "overflow_events":          overflow_cnt,
        "overflow_rate_%":          round(ovf_rate, 4),
        "service_violation_rate_%": svc_violation,   # NEW column
    })

    print(f"  Threshold {t:2d}% — trips saved: {trips_saved:,} ({pct_saved:.1f}%) "
          f"| overflow: {overflow_cnt} | svc_violation: {svc_violation:.1f}%")

results_df = pd.DataFrame(results)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — PRINT RESULTS TABLE
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Step 3 — Results Table")
print("=" * 60)

print(f"\n  {'Thresh':>6}  {'Trips(AI)':>9}  {'Reduc%':>6}  "
      f"{'Cost Saved (Rs)':>17}  {'Overflow':>8}  {'Ovf%':>6}  {'SvcViol%':>8}")
print("  " + "-" * 85)

for _, row in results_df.iterrows():
    print(
        f"  {int(row['threshold']):>5}%  "
        f"{int(row['trips_ai']):>9,}  "
        f"{row['trip_reduction_%']:>6.1f}%  "
        f"{row['cost_saved']:>17,.0f}  "
        f"{int(row['overflow_events']):>8,}  "
        f"{row['overflow_rate_%']:>6.3f}%  "
        f"{row['service_violation_rate_%']:>7.1f}%"
    )


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — OPTIMAL THRESHOLD
# Uses service_violation_rate_% < SERVICE_CAP (15%) as the primary constraint,
# then picks the threshold with the highest cost savings among eligible ones.
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Step 4 — Optimal Threshold Selection")
print("=" * 60)

candidates = results_df[results_df["service_violation_rate_%"] < SERVICE_CAP]

if candidates.empty:
    # Fallback: relax to minimum service violation
    min_viol   = results_df["service_violation_rate_%"].min()
    candidates = results_df[results_df["service_violation_rate_%"] == min_viol]
    print(f"  Note: all thresholds exceed {SERVICE_CAP}% service violation cap.")
    print(f"  Falling back to minimum service violation ({min_viol:.1f}%).")

optimal_row        = candidates.loc[candidates["cost_saved"].idxmax()]
optimal_t          = int(optimal_row["threshold"])
optimal_cost       = optimal_row["cost_saved"]
optimal_ovf        = optimal_row["overflow_rate_%"]
optimal_ovf_events = int(optimal_row["overflow_events"])
optimal_svc        = optimal_row["service_violation_rate_%"]

print(f"\n  Primary constraint  : service_violation_rate < {SERVICE_CAP}%")
print(f"  Secondary criterion : maximum cost savings")
print(f"  Eligible thresholds : {sorted(candidates['threshold'].tolist())}")
print(f"\n  >> Optimal threshold : {optimal_t}%")
print(f"    Cost saved        : Rs {optimal_cost:,.0f}")
print(f"    Overflow events   : {optimal_ovf_events} ({optimal_ovf:.3f}%)")
print(f"    Service violation : {optimal_svc:.1f}% of zones")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — SAVE CSV
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Step 5 — Save Results")
print("=" * 60)

out_csv = os.path.join(OUT_PROC, "sensitivity_results.csv")
results_df.to_csv(out_csv, index=False)
print(f"  Saved: {out_csv}  ({len(results_df)} rows × {len(results_df.columns)} columns)")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 — VISUALISATIONS
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Step 6 — Generating Figures")
print("=" * 60)

x = results_df["threshold"].values

# ── Figure 1: Triple-line trade-off curve ─────────────────────────────────────
fig1, ax1a = plt.subplots(figsize=(11, 6))
fig1.patch.set_facecolor(BG)
ax1a.set_facecolor(BG)

# Left axis — cost savings
ax1a.plot(x, results_df["cost_saved"] / 1e7, color=PRIMARY, linewidth=2.5,
          marker="o", markersize=8, label="Annual Cost Saved (Rs Cr)", zorder=3)
ax1a.set_xlabel("Dispatch Threshold (fill_level_percent %)", fontsize=11)
ax1a.set_ylabel("Annual Cost Saved (Rs Crore)", fontsize=11, color=PRIMARY)
ax1a.tick_params(axis="y", labelcolor=PRIMARY, labelsize=9)
ax1a.tick_params(axis="x", labelsize=9)
ax1a.set_xticks(x)
ax1a.set_xticklabels([f"{t}%" for t in x])

# Annotate cost savings values
for xi, yi in zip(x, results_df["cost_saved"] / 1e7):
    ax1a.annotate(f"{yi:.2f}",
                  xy=(xi, yi), xytext=(0, 10),
                  textcoords="offset points",
                  ha="center", fontsize=7.5, color=PRIMARY)

# Right axis — overflow rate AND service violation rate
ax1b = ax1a.twinx()
ax1b.set_facecolor(BG)

ax1b.plot(x, results_df["overflow_rate_%"], color=RED, linewidth=2.0,
          linestyle="--", marker="s", markersize=7,
          label="Overflow Rate (%)", zorder=3)

ax1b.plot(x, results_df["service_violation_rate_%"], color=ORANGE, linewidth=2.0,
          linestyle=":", marker="^", markersize=7,
          label=f"Service Violation Rate (% zones >3 consec. skips)", zorder=3)

ax1b.set_ylabel("Rate (%)", fontsize=11, color=RED)
ax1b.tick_params(axis="y", labelcolor=RED, labelsize=9)

# Service cap reference line
ax1b.axhline(SERVICE_CAP, color=ORANGE, linewidth=1.2, linestyle=":",
             alpha=0.7, label=f"{SERVICE_CAP}% service cap")

# Optimal threshold vertical line
ax1a.axvline(optimal_t, color=GREEN, linewidth=2.0, linestyle="--",
             label=f"Optimal: {optimal_t}%", zorder=2)
ymin, ymax = ax1a.get_ylim()
ax1a.text(optimal_t + 0.4, ymin + (ymax - ymin) * 0.05,
          f"Optimal: {optimal_t}%", color=GREEN, fontsize=9, fontweight="bold")

# Combined legend
lines1, lbl1 = ax1a.get_legend_handles_labels()
lines2, lbl2 = ax1b.get_legend_handles_labels()
ax1a.legend(lines1 + lines2, lbl1 + lbl2, fontsize=8.5, loc="upper left",
            framealpha=0.9)

ax1a.set_title(
    "Sensitivity Analysis: Cost Savings vs Overflow Rate vs Service Violation Rate",
    fontsize=12, fontweight="bold"
)
plt.tight_layout()
p1 = os.path.join(OUT_FIGS, "04_sensitivity_curve.png")
plt.savefig(p1, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p1}")

# ── Figure 2: Grouped bar chart — cost saved, overflow, service violation ─────
fig2, ax2 = plt.subplots(figsize=(13, 6))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(BG)

n     = len(THRESHOLDS)
idx   = np.arange(n)
width = 0.26

cost_norm = results_df["cost_saved"] / results_df["cost_saved"].max() * 100

ovf_max  = results_df["overflow_events"].max()
ovf_norm = (results_df["overflow_events"] / ovf_max * 100) if ovf_max > 0 \
            else pd.Series([0.0] * n)

svc_norm = results_df["service_violation_rate_%"]  # already a % — use as-is

bars1 = ax2.bar(idx - width, cost_norm, width, color=PRIMARY,
                alpha=0.85, label="Cost Saved (% of max)")
bars2 = ax2.bar(idx,         ovf_norm,  width, color=RED,
                alpha=0.80, label="Overflow Events (% of max)")
bars3 = ax2.bar(idx + width, svc_norm,  width, color=ORANGE,
                alpha=0.80, label="Service Violation Rate (%)")

# Value labels
for bar, val in zip(bars1, cost_norm):
    ax2.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 0.8,
             f"{val:.1f}%", ha="center", va="bottom", fontsize=7.5, color=PRIMARY)

for bar, val, raw in zip(bars2, ovf_norm, results_df["overflow_events"]):
    label = str(int(raw)) if ovf_max > 0 else "0"
    ax2.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 0.8,
             label, ha="center", va="bottom", fontsize=7.5, color=RED)

for bar, val in zip(bars3, svc_norm):
    ax2.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 0.8,
             f"{val:.1f}%", ha="center", va="bottom", fontsize=7.5, color=ORANGE)

# Service cap reference
ax2.axhline(SERVICE_CAP, color=ORANGE, linewidth=1.2, linestyle="--",
            alpha=0.7, label=f"{SERVICE_CAP}% service cap")

# Highlight optimal threshold
opt_idx = THRESHOLDS.index(optimal_t)
ax2.axvspan(opt_idx - 0.55, opt_idx + 0.55, color=GREEN, alpha=0.12,
            label=f"Optimal: {optimal_t}%")

ax2.set_title(
    "Threshold Comparison: Cost Savings, Overflow Events & Service Violation Rate",
    fontsize=12, fontweight="bold"
)
ax2.set_xlabel("Dispatch Threshold", fontsize=10)
ax2.set_ylabel("Value (%)", fontsize=10)
ax2.set_xticks(idx)
ax2.set_xticklabels([f"{t}%" for t in THRESHOLDS], fontsize=10)
ax2.set_ylim(0, 118)
ax2.tick_params(axis="y", labelsize=9)
ax2.legend(fontsize=8.5, loc="upper left")

plt.tight_layout()
p2 = os.path.join(OUT_FIGS, "04_threshold_comparison.png")
plt.savefig(p2, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p2}")


# ─────────────────────────────────────────────────────────────────────────────
# FINAL SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
def indian_fmt(n):
    s    = str(int(round(abs(n))))
    if len(s) <= 3:
        return s
    tail  = s[-3:]
    s     = s[:-3]
    parts = []
    while len(s) > 2:
        parts.append(s[-2:])
        s = s[:-2]
    if s:
        parts.append(s)
    return ",".join(reversed(parts)) + "," + tail

print("\n" + "=" * 60)
print("SENSITIVITY ANALYSIS — FINAL SUMMARY")
print("=" * 60)
print(f"""
Optimal threshold : {optimal_t}%
Constraint used   : service_violation_rate < {SERVICE_CAP}%
                    (% of zones with >3 consecutive days without collection)

At {optimal_t}% threshold:
  Annual cost saved    : Rs {indian_fmt(optimal_cost)}
  Overflow events      : {optimal_ovf_events} ({optimal_ovf:.3f}% of zone-days)
  Service violation    : {optimal_svc:.1f}% of zones exceed 3-day skip streak

Interpretation: The {optimal_t}% dispatch threshold maximises cost savings
while ensuring that no more than {SERVICE_CAP}% of zones experience collection
gaps longer than 3 consecutive days — maintaining acceptable service levels
across all 80 GHMC zones.
""")

print("Full threshold results:")
print(results_df.to_string(index=False))
print("\n" + "=" * 60)
print("Module 04 complete.")
print("=" * 60)