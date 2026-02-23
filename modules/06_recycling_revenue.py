"""
Module 06 -- Recycling Revenue Analysis
Hyderabad Waste Management AI Project -- ClearRoute

Three parts:
  A) Actual revenue analysis by month and zone_type
  B) XGBoost revenue prediction model
  C) Segregation improvement scenarios (+10%, +20%, +30% recyclable_kg)
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, r2_score

# -----------------------------------------------------------------------------
# PATHS
# -----------------------------------------------------------------------------
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_CSV = os.path.join(BASE_DIR, "data",    "processed", "hyderabad_waste_master.csv")
OUT_PROC   = os.path.join(BASE_DIR, "outputs", "processed")
OUT_FIGS   = os.path.join(BASE_DIR, "outputs", "figures")

os.makedirs(OUT_PROC, exist_ok=True)
os.makedirs(OUT_FIGS, exist_ok=True)

# -----------------------------------------------------------------------------
# CONSTANTS
# -----------------------------------------------------------------------------
FEATURES_REV = [
    "recyclable_kg", "waste_generated_kg", "zone_type_encoded",
    "month", "festival_flag", "seasonal_factor",
    "population_density", "avg_income_level",
]

TARGET = "recycling_revenue"

BLUE       = "#4E8FA8"
GREEN      = "#8DAE86"
LT_GREEN   = "#A8CBA5"
DK_GREEN   = "#81A282"
BG         = "#F5F9FB"
RED        = "#E07070"

ZONE_TYPE_COLORS = {
    "Residential": BLUE,
    "Commercial":  "#A8744E",
    "Market":      GREEN,
}

MONTH_LABELS = ["Jan","Feb","Mar","Apr","May","Jun",
                "Jul","Aug","Sep","Oct","Nov","Dec"]


def section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def fmt_inr(value):
    """Format large rupee value in Indian notation (lakhs / crores)."""
    if value >= 1e7:
        return f"Rs {value/1e7:.2f} Cr"
    elif value >= 1e5:
        return f"Rs {value/1e5:.2f} L"
    else:
        return f"Rs {value:,.0f}"


# =============================================================================
# STEP 1 -- LOAD DATA
# =============================================================================
section("Step 1 -- Load Data")

df = pd.read_csv(MASTER_CSV, parse_dates=["date"])
print(f"  Loaded : {df.shape}")

# Revenue-per-kg ratio (used in scenario projections)
total_revenue     = df["recycling_revenue"].sum()
total_recyclable  = df["recyclable_kg"].sum()
rev_per_kg        = total_revenue / total_recyclable
print(f"  Total recycling revenue : {fmt_inr(total_revenue)}")
print(f"  Total recyclable kg     : {total_recyclable:,.0f} kg")
print(f"  Revenue per kg (ratio)  : Rs {rev_per_kg:.4f}/kg")

# =============================================================================
# STEP 2 -- PART A: ACTUAL REVENUE ANALYSIS
# =============================================================================
section("Step 2 -- Part A: Actual Revenue Analysis")

# --- By month ---
monthly_rev = (
    df.groupby(["month", "month_name"])
    .agg(
        total_revenue    = ("recycling_revenue",     "sum"),
        total_recyclable = ("recyclable_kg",         "sum"),
        total_opex       = ("total_operational_cost","sum"),
    )
    .reset_index()
    .sort_values("month")
)
monthly_rev["rev_per_kg"]     = monthly_rev["total_revenue"] / monthly_rev["total_recyclable"]
monthly_rev["cumulative_rev"] = monthly_rev["total_revenue"].cumsum()
monthly_rev["net_offset_pct"] = (
    monthly_rev["total_revenue"] / monthly_rev["total_opex"] * 100
)

print("\n  Revenue by month:")
for _, row in monthly_rev.iterrows():
    print(f"    {row['month_name'][:3]:3s} : revenue={fmt_inr(row['total_revenue']):>15s}  "
          f"opex={fmt_inr(row['total_opex']):>15s}  "
          f"offset={row['net_offset_pct']:.1f}%")

# --- By zone_type ---
zone_rev = (
    df.groupby("zone_type")
    .agg(
        total_revenue    = ("recycling_revenue",     "sum"),
        total_recyclable = ("recyclable_kg",         "sum"),
        total_opex       = ("total_operational_cost","sum"),
        record_count     = ("recycling_revenue",     "count"),
    )
    .reset_index()
)
zone_rev["rev_per_kg"]     = zone_rev["total_revenue"] / zone_rev["total_recyclable"]
zone_rev["net_offset_pct"] = zone_rev["total_revenue"] / zone_rev["total_opex"] * 100

print("\n  Revenue by zone_type:")
print(zone_rev[["zone_type","total_revenue","total_recyclable",
                "rev_per_kg","net_offset_pct"]].to_string(index=False, float_format="{:.2f}".format))

# Grand totals
total_opex_all = df["total_operational_cost"].sum()
overall_offset = total_revenue / total_opex_all * 100
print(f"\n  Annual recycling revenue : {fmt_inr(total_revenue)}")
print(f"  Annual operational cost  : {fmt_inr(total_opex_all)}")
print(f"  Revenue offset of OPEX   : {overall_offset:.1f}%")

# =============================================================================
# STEP 3 -- PART B: XGBOOST REVENUE PREDICTION
# =============================================================================
section("Step 3 -- Part B: XGBoost Revenue Prediction")

df_model = df.dropna(subset=FEATURES_REV + [TARGET]).copy()
df_model = df_model.sort_values("date").reset_index(drop=True)

split_idx = int(len(df_model) * 0.80)
train = df_model.iloc[:split_idx]
test  = df_model.iloc[split_idx:]

X_train = train[FEATURES_REV]
y_train = train[TARGET]
X_test  = test[FEATURES_REV]
y_test  = test[TARGET]

xgb = XGBRegressor(
    n_estimators=100, learning_rate=0.1, max_depth=6,
    random_state=42, verbosity=0,
)
xgb.fit(X_train, y_train)

y_pred = xgb.predict(X_test)
mae    = mean_absolute_error(y_test, y_pred)
r2     = r2_score(y_test, y_pred)
mape   = np.mean(np.abs((y_test - y_pred) / y_test.clip(lower=1))) * 100

print(f"  Train rows : {len(train):,}   Test rows : {len(test):,}")
print(f"  MAE  : Rs {mae:,.2f}")
print(f"  MAPE : {mape:.2f}%")
print(f"  R2   : {r2:.4f}")

# Feature importance
imp = pd.Series(xgb.feature_importances_, index=FEATURES_REV).sort_values(ascending=False)
print("\n  Feature importances:")
for feat, score in imp.items():
    print(f"    {feat:<30s} {score:.4f}")

# =============================================================================
# STEP 4 -- PART C: SEGREGATION IMPROVEMENT SCENARIOS
# =============================================================================
section("Step 4 -- Part C: Segregation Improvement Scenarios")

scenarios = {
    "Base":  1.00,
    "+10%":  1.10,
    "+20%":  1.20,
    "+30%":  1.30,
}

scenario_results = []
for label, multiplier in scenarios.items():
    new_recyclable   = df["recyclable_kg"] * multiplier
    new_revenue      = new_recyclable * rev_per_kg
    added_revenue    = new_revenue.sum() - total_revenue
    new_offset_pct   = new_revenue.sum() / total_opex_all * 100

    scenario_results.append({
        "scenario":        label,
        "multiplier":      multiplier,
        "total_recyclable_kg":  new_recyclable.sum(),
        "total_revenue":        new_revenue.sum(),
        "added_revenue":        added_revenue,
        "opex_offset_pct":      new_offset_pct,
    })

    print(f"  {label:5s}: recyclable={new_recyclable.sum():>12,.0f} kg  "
          f"revenue={fmt_inr(new_revenue.sum()):>15s}  "
          f"added={fmt_inr(added_revenue):>13s}  "
          f"OPEX offset={new_offset_pct:.1f}%")

scenario_df = pd.DataFrame(scenario_results)

# =============================================================================
# STEP 5 -- SAVE CSV
# =============================================================================
section("Step 5 -- Save Outputs")

# Monthly summary enriched with scenario projections
monthly_scenarios = monthly_rev.copy()
for label, multiplier in scenarios.items():
    col = f"revenue_{label.replace('+','p').replace('%','pct')}"
    monthly_scenarios[col] = monthly_scenarios["total_recyclable"] * multiplier * rev_per_kg

out_csv = os.path.join(OUT_PROC, "recycling_results.csv")
monthly_scenarios.to_csv(out_csv, index=False)
print(f"  Saved monthly results : {out_csv}")

out_scen = os.path.join(OUT_PROC, "recycling_scenarios.csv")
scenario_df.to_csv(out_scen, index=False)
print(f"  Saved scenario results: {out_scen}")

# =============================================================================
# STEP 6 -- VISUALISATIONS
# =============================================================================
section("Step 6 -- Figures")

# ---- Figure 1: Monthly revenue bars + cumulative line ----------------------
fig1, ax1a = plt.subplots(figsize=(13, 6))
fig1.patch.set_facecolor(BG)
ax1a.set_facecolor(BG)

x = np.arange(12)
bars = ax1a.bar(x, monthly_rev["total_revenue"] / 1e5,
                color=BLUE, alpha=0.85, width=0.55, label="Monthly Revenue (L)")

for bar, val in zip(bars, monthly_rev["total_revenue"]):
    ax1a.text(bar.get_x() + bar.get_width() / 2,
              bar.get_height() + 0.3,
              f"{val/1e5:.1f}L",
              ha="center", va="bottom", fontsize=7.5)

ax1b = ax1a.twinx()
ax1b.plot(x, monthly_rev["cumulative_rev"] / 1e7,
          color=DK_GREEN, linewidth=2.2, marker="o", markersize=5,
          label="Cumulative Revenue (Cr)")
ax1b.set_ylabel("Cumulative Revenue (Cr)", fontsize=10, color=DK_GREEN)
ax1b.tick_params(axis="y", labelcolor=DK_GREEN, labelsize=9)

ax1a.set_title("Monthly Recycling Revenue with Cumulative Total",
               fontsize=12, fontweight="bold")
ax1a.set_xlabel("Month", fontsize=10)
ax1a.set_ylabel("Revenue (Lakhs)", fontsize=10)
ax1a.set_xticks(x)
ax1a.set_xticklabels(MONTH_LABELS, fontsize=9)
ax1a.tick_params(axis="y", labelsize=9)

lines1, labels1 = ax1a.get_legend_handles_labels()
lines2, labels2 = ax1b.get_legend_handles_labels()
ax1a.legend(lines1 + lines2, labels1 + labels2, fontsize=9, loc="upper left")

plt.tight_layout()
p1 = os.path.join(OUT_FIGS, "06_revenue_monthly.png")
plt.savefig(p1, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p1}")

# ---- Figure 2: Segregation scenario comparison (grouped bars) ---------------
fig2, ax2 = plt.subplots(figsize=(10, 6))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(BG)

sc_labels  = list(scenarios.keys())
sc_revenues = [r["total_revenue"] / 1e7 for r in scenario_results]
sc_offsets  = [r["opex_offset_pct"] for r in scenario_results]
sc_colors   = [BLUE, GREEN, LT_GREEN, DK_GREEN]

bars2 = ax2.bar(sc_labels, sc_revenues, color=sc_colors, alpha=0.88, width=0.5)

for bar, val, off in zip(bars2, sc_revenues, sc_offsets):
    ax2.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 0.02,
             f"{val:.2f} Cr\n({off:.1f}% offset)",
             ha="center", va="bottom", fontsize=9)

ax2.set_title("Recycling Revenue by Segregation Improvement Scenario",
              fontsize=12, fontweight="bold")
ax2.set_xlabel("Scenario (increase in recyclable_kg)", fontsize=10)
ax2.set_ylabel("Total Annual Revenue (Crores)", fontsize=10)
ax2.tick_params(axis="both", labelsize=10)

# Horizontal reference line at base revenue
ax2.axhline(sc_revenues[0], color=RED, linestyle="--", linewidth=1.2,
            alpha=0.7, label=f"Base revenue ({sc_revenues[0]:.2f} Cr)")
ax2.legend(fontsize=9)

plt.tight_layout()
p2 = os.path.join(OUT_FIGS, "06_revenue_scenarios.png")
plt.savefig(p2, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p2}")

# ---- Figure 3: Dual bar — OPEX vs Revenue by month, with offset % line -----
fig3, ax3a = plt.subplots(figsize=(14, 6))
fig3.patch.set_facecolor(BG)
ax3a.set_facecolor(BG)

width = 0.35
x3   = np.arange(12)

bars_opex = ax3a.bar(x3 - width/2,
                     monthly_rev["total_opex"] / 1e5,
                     width, color=RED, alpha=0.75, label="OPEX (L)")
bars_rev  = ax3a.bar(x3 + width/2,
                     monthly_rev["total_revenue"] / 1e5,
                     width, color=GREEN, alpha=0.85, label="Recycling Revenue (L)")

ax3b = ax3a.twinx()
ax3b.plot(x3, monthly_rev["net_offset_pct"],
          color=BLUE, linewidth=2.2, marker="D", markersize=5,
          label="Revenue as % of OPEX")
ax3b.set_ylabel("Revenue / OPEX (%)", fontsize=10, color=BLUE)
ax3b.tick_params(axis="y", labelcolor=BLUE, labelsize=9)
ax3b.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))

ax3a.set_title("Monthly OPEX vs Recycling Revenue — with Offset Percentage",
               fontsize=12, fontweight="bold")
ax3a.set_xlabel("Month", fontsize=10)
ax3a.set_ylabel("Amount (Lakhs)", fontsize=10)
ax3a.set_xticks(x3)
ax3a.set_xticklabels(MONTH_LABELS, fontsize=9)
ax3a.tick_params(axis="y", labelsize=9)

lines_a, labels_a = ax3a.get_legend_handles_labels()
lines_b, labels_b = ax3b.get_legend_handles_labels()
ax3a.legend(lines_a + lines_b, labels_a + labels_b, fontsize=9, loc="upper right")

plt.tight_layout()
p3 = os.path.join(OUT_FIGS, "06_opex_vs_revenue.png")
plt.savefig(p3, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p3}")

# =============================================================================
# FINAL SUMMARY
# =============================================================================
section("Module 06 -- Final Summary")

print(f"""
  Part A -- Actual Revenue
    Annual recycling revenue : {fmt_inr(total_revenue)}
    Annual OPEX              : {fmt_inr(total_opex_all)}
    Revenue offset of OPEX   : {overall_offset:.1f}%
    Revenue per kg (ratio)   : Rs {rev_per_kg:.4f}/kg

  Part B -- XGBoost Prediction
    Train / Test rows        : {len(train):,} / {len(test):,}
    MAE                      : Rs {mae:,.2f}
    MAPE                     : {mape:.2f}%
    R2                       : {r2:.4f}

  Part C -- Segregation Scenarios
""")
for r in scenario_results:
    print(f"    {r['scenario']:5s}: {fmt_inr(r['total_revenue']):>15s}  "
          f"(+{fmt_inr(r['added_revenue']):>12s})  "
          f"OPEX offset = {r['opex_offset_pct']:.1f}%")

print(f"""
  Output CSVs:
    recycling_results.csv    (monthly breakdown)
    recycling_scenarios.csv  (scenario projections)

  Figures:
    06_revenue_monthly.png
    06_revenue_scenarios.png
    06_opex_vs_revenue.png
""")

print("=" * 60)
print("Module 06 complete.")
print("=" * 60)
