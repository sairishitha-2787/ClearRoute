"""
Module 01 — Data Enrichment & Feature Engineering
Hyderabad Waste Management AI Project
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from sklearn.preprocessing import LabelEncoder

# ─────────────────────────────────────────────────────────────────────────────
# PATH SETUP
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_OPS    = os.path.join(BASE_DIR, "data", "raw", "waste_operations_enriched.csv")
RAW_ZONES  = os.path.join(BASE_DIR, "data", "raw", "zones_dimension_enriched.csv")
OUT_MASTER = os.path.join(BASE_DIR, "data", "processed", "hyderabad_waste_master.csv")
OUT_ZONES  = os.path.join(BASE_DIR, "data", "processed", "zones_enriched.csv")
OUT_FIG    = os.path.join(BASE_DIR, "outputs", "figures", "01_data_overview.png")

os.makedirs(os.path.join(BASE_DIR, "data", "processed"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "outputs", "figures"), exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — LOAD AND MERGE
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 1 — Load & Merge")
print("=" * 65)

ops   = pd.read_csv(RAW_OPS,   parse_dates=["date"])
zones = pd.read_csv(RAW_ZONES)

df = ops.merge(zones, on="zone_id", how="left", suffixes=("", "_zone"))

# Drop duplicate city_id brought in from zones
if "city_id_zone" in df.columns:
    df.drop(columns=["city_id_zone"], inplace=True)

print(f"Shape after merge  : {df.shape}")
print(f"\nNull counts (non-zero only):\n{df.isnull().sum()[df.isnull().sum() > 0].to_string() or '  none'}")
print(f"\nDtypes:\n{df.dtypes.to_string()}")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — DATE FEATURE ENGINEERING
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 2 — Date Feature Engineering")
print("=" * 65)

df["day_of_week"] = df["date"].dt.dayofweek          # 0 = Monday, 6 = Sunday
df["day_name"]    = df["date"].dt.day_name()
df["month"]       = df["date"].dt.month
df["month_name"]  = df["date"].dt.month_name()
df["is_weekend"]  = (df["day_of_week"] >= 5).astype(int)
df["day_of_year"] = df["date"].dt.day_of_year
df["quarter"]     = df["date"].dt.quarter

print("Date features added successfully:")
print("  day_of_week, day_name, month, month_name, is_weekend, day_of_year, quarter")
print(df[["date", "day_of_week", "day_name", "month", "month_name",
          "is_weekend", "day_of_year", "quarter"]].head(3).to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — DATA QUALITY FIXES
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 3 — Data Quality Fixes")
print("=" * 65)

# --- 3a. Cap fill_level_percent at 100
df["fill_level_percent"] = df["fill_level_percent"].clip(upper=100)
assert df["fill_level_percent"].max() == 100.0, (
    f"fill_level_percent max is {df['fill_level_percent'].max()}, expected 100"
)
above_100 = (df["fill_level_percent"] > 100).sum()
print(f"fill_level_percent capped at 100. Values above 100: {above_100}  [OK]")

# --- 3b. Verify labor_cost is variable by zone_type
print("\nMean labor_cost by zone_type:")
print(df.groupby("zone_type")["labor_cost"].mean().round(2).to_string())

# --- 3c. Verify festival_flag dates
festival_dates = (
    df[df["festival_flag"] == 1]["date"]
    .dt.normalize()
    .unique()
)
festival_dates_sorted = sorted(festival_dates)
print(f"\nFestival flag — unique dates ({len(festival_dates_sorted)}):")
for d in festival_dates_sorted:
    print(f"  {pd.Timestamp(d).strftime('%Y-%m-%d')}")
assert len(festival_dates_sorted) == 10, (
    f"Expected 10 festival dates, found {len(festival_dates_sorted)}"
)
print("Exactly 10 unique festival dates confirmed.  [OK]")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — FEATURE ENGINEERING FOR ML
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 4 — Feature Engineering for ML")
print("=" * 65)

# zone_type_encoded — fixed ordinal mapping
ZONE_TYPE_MAP = {"Residential": 0, "Commercial": 1, "Market": 2}
df["zone_type_encoded"] = df["zone_type"].map(ZONE_TYPE_MAP)

# weather_encoded — label encode (alphabetical order assigned by sklearn)
le_weather = LabelEncoder()
df["weather_encoded"] = le_weather.fit_transform(df["weather_condition"])
print(f"weather_encoded classes: {dict(enumerate(le_weather.classes_))}")

# Ratio features
df["waste_per_capita"] = df["waste_generated_kg"] / df["population"]
df["fuel_efficiency"]  = df["waste_generated_kg"] / df["fuel_consumed_liters"]

# NOTE: cost_per_kg is derived from total_operational_cost which is an output
# variable. Include in dataset for analysis but EXCLUDE from ML feature lists.
df["cost_per_kg"] = df["total_operational_cost"] / df["waste_generated_kg"]

# Rolling averages and lags — computed per zone_id sorted by date
df = df.sort_values(["zone_id", "date"]).reset_index(drop=True)

df["rolling_avg_7d"] = (
    df.groupby("zone_id")["waste_generated_kg"]
    .transform(lambda x: x.rolling(7, min_periods=1).mean())
)
df["rolling_avg_30d"] = (
    df.groupby("zone_id")["waste_generated_kg"]
    .transform(lambda x: x.rolling(30, min_periods=1).mean())
)
df["lag_1"] = df.groupby("zone_id")["waste_generated_kg"].shift(1)
df["lag_7"] = df.groupby("zone_id")["waste_generated_kg"].shift(7)

print("\nML features added:")
ml_features = [
    "zone_type_encoded", "weather_encoded",
    "waste_per_capita", "fuel_efficiency",
    "rolling_avg_7d", "rolling_avg_30d",
    "lag_1", "lag_7",
]
for f in ml_features:
    print(f"  {f}")

print(
    "\nWARNING — cost_per_kg is derived from total_operational_cost (an output "
    "variable).\n  Treat it as analysis-only; exclude from model feature lists."
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — SAVE OUTPUTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 5 — Save Outputs")
print("=" * 65)

# Master dataset
df.to_csv(OUT_MASTER, index=False)
print(f"Saved master file   : {OUT_MASTER}")

# Zones with zone_type_encoded
zones_enriched = zones.copy()
zones_enriched["zone_type_encoded"] = zones_enriched["zone_type"].map(ZONE_TYPE_MAP)
zones_enriched.to_csv(OUT_ZONES, index=False)
print(f"Saved zones file    : {OUT_ZONES}")

print(f"\nFinal shape : {df.shape}")
print(f"\nAll columns ({len(df.columns)}):")
for col in df.columns:
    print(f"  {col}")

null_summary = df.isnull().sum()[df.isnull().sum() > 0]
print(f"\nNull count summary (non-zero only):")
if null_summary.empty:
    print("  None (lag_1 / lag_7 NaNs for first rows are expected)")
else:
    print(null_summary.to_string())


# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 — OVERVIEW VISUALISATION
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 6 — Visualisation")
print("=" * 65)

PRIMARY   = "#4E8FA8"
SECONDARY = "#8DAE86"
TERTIARY  = "#A8744E"
BG        = "#F5F9FB"

festival_months = {pd.Timestamp(d).month for d in festival_dates_sorted}
zone_type_order = ["Residential", "Commercial", "Market"]

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.patch.set_facecolor(BG)

# ── Plot 1: Monthly avg waste line chart, festival months in green ────────────
ax1 = axes[0, 0]
ax1.set_facecolor(BG)

monthly_avg  = df.groupby("month")["waste_generated_kg"].mean()
point_colors = [SECONDARY if m in festival_months else PRIMARY for m in monthly_avg.index]
month_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

ax1.plot(monthly_avg.index, monthly_avg.values, color=PRIMARY, linewidth=2, zorder=2)
ax1.scatter(monthly_avg.index, monthly_avg.values, c=point_colors, s=90, zorder=3)
ax1.set_title("Monthly Avg Waste Generated (kg)", fontsize=12, fontweight="bold")
ax1.set_xlabel("Month")
ax1.set_ylabel("Avg Waste (kg)")
ax1.set_xticks(range(1, 13))
ax1.set_xticklabels(month_labels, fontsize=8)
ax1.tick_params(axis="both", labelsize=9)

legend_elements = [
    Line2D([0], [0], marker="o", color="w", markerfacecolor=SECONDARY,
           markersize=9, label="Festival month"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=PRIMARY,
           markersize=9, label="Regular month"),
]
ax1.legend(handles=legend_elements, fontsize=8, loc="upper left")

# ── Plot 2: Box plot of waste_generated_kg by zone_type ──────────────────────
ax2 = axes[0, 1]
ax2.set_facecolor(BG)

data_by_zone = [
    df[df["zone_type"] == zt]["waste_generated_kg"].values
    for zt in zone_type_order
]
bp = ax2.boxplot(data_by_zone, patch_artist=True, tick_labels=zone_type_order,
                 medianprops=dict(color="black", linewidth=1.5))
for patch, color in zip(bp["boxes"], [PRIMARY, SECONDARY, TERTIARY]):
    patch.set_facecolor(color)
    patch.set_alpha(0.75)

ax2.set_title("Waste Generated (kg) by Zone Type", fontsize=12, fontweight="bold")
ax2.set_xlabel("Zone Type")
ax2.set_ylabel("Waste (kg)")
ax2.tick_params(axis="both", labelsize=9)

# ── Plot 3: Bar chart of avg fill_level_percent by zone_type ─────────────────
ax3 = axes[1, 0]
ax3.set_facecolor(BG)

fill_avg = df.groupby("zone_type")["fill_level_percent"].mean().reindex(zone_type_order)
bars3 = ax3.bar(fill_avg.index, fill_avg.values,
                color=[PRIMARY, SECONDARY, TERTIARY], alpha=0.85, width=0.55)
for bar, val in zip(bars3, fill_avg.values):
    ax3.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.4,
        f"{val:.1f}%",
        ha="center", va="bottom", fontsize=9
    )
ax3.set_title("Avg Fill Level (%) by Zone Type", fontsize=12, fontweight="bold")
ax3.set_xlabel("Zone Type")
ax3.set_ylabel("Avg Fill Level (%)")
ax3.tick_params(axis="both", labelsize=9)

# ── Plot 4: Day of week avg waste bar chart (Mon–Sun) ────────────────────────
ax4 = axes[1, 1]
ax4.set_facecolor(BG)

day_labels_short = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
dow_avg = (
    df.groupby("day_of_week")["waste_generated_kg"]
    .mean()
    .reindex(range(7))
)
bar_colors4 = [SECONDARY if d >= 5 else PRIMARY for d in range(7)]
bars4 = ax4.bar(day_labels_short, dow_avg.values, color=bar_colors4, alpha=0.85, width=0.6)
for bar, val in zip(bars4, dow_avg.values):
    ax4.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.3,
        f"{val:.0f}",
        ha="center", va="bottom", fontsize=8
    )
ax4.set_title("Avg Waste (kg) by Day of Week", fontsize=12, fontweight="bold")
ax4.set_xlabel("Day of Week")
ax4.set_ylabel("Avg Waste (kg)")
ax4.tick_params(axis="both", labelsize=9)

# ── Save ──────────────────────────────────────────────────────────────────────
plt.tight_layout()
plt.savefig(OUT_FIG, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"Figure saved : {OUT_FIG}")

print("\n" + "=" * 65)
print("Module 01 complete.")
print("=" * 65)
print(df['fill_level_percent'].describe(percentiles=[.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.99]))