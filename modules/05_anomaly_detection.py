"""
Module 05 — Anomaly Detection
Hyderabad Waste Management AI Project — ClearRoute

Detects anomalous waste collection events using:
  - IsolationForest (unsupervised, contamination=0.05)
  - Z-score on waste_generated_kg (threshold = 2.5)
  - Combined flag: either method triggers
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from sklearn.ensemble import IsolationForest
from scipy import stats

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_CSV = os.path.join(BASE_DIR, "data",    "processed", "hyderabad_waste_master.csv")
OUT_PROC   = os.path.join(BASE_DIR, "outputs", "processed")
OUT_FIGS   = os.path.join(BASE_DIR, "outputs", "figures")

os.makedirs(OUT_PROC, exist_ok=True)
os.makedirs(OUT_FIGS,  exist_ok=True)

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
ANOMALY_FEATURES = [
    "waste_generated_kg", "fill_level_percent", "traffic_factor",
    "seasonal_factor", "festival_flag", "day_of_week", "month",
]

ZSCORE_THRESHOLD   = 2.5
CONTAMINATION      = 0.05

PRIMARY  = "#4E8FA8"   # blue  — normal
RED      = "#E07070"   # red   — anomaly
GREEN    = "#8DAE86"   # green — festival
BG       = "#F5F9FB"

ZONE_TYPE_COLORS = {
    "Residential": PRIMARY,
    "Commercial":  "#A8744E",
    "Market":      GREEN,
}

DAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — LOAD DATA
# ─────────────────────────────────────────────────────────────────────────────
def section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

section("Step 1 — Load Data")
df = pd.read_csv(MASTER_CSV, parse_dates=["date"])
print(f"  Loaded : {df.shape}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — ISOLATION FOREST
# ─────────────────────────────────────────────────────────────────────────────
section("Step 2 — IsolationForest")

iso = IsolationForest(contamination=CONTAMINATION, random_state=42, n_jobs=-1)
iso.fit(df[ANOMALY_FEATURES])

preds  = iso.predict(df[ANOMALY_FEATURES])           # -1 = anomaly, 1 = normal
scores = iso.decision_function(df[ANOMALY_FEATURES]) # more negative = more anomalous

df["is_anomaly"]   = (preds == -1).astype(int)
df["anomaly_score"] = scores

n_iso = df["is_anomaly"].sum()
print(f"  contamination = {CONTAMINATION}  =>  {n_iso:,} anomalies flagged  ({n_iso/len(df)*100:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — Z-SCORE
# ─────────────────────────────────────────────────────────────────────────────
section("Step 3 — Z-Score (waste_generated_kg > 2.5)")

df["waste_zscore"]    = np.abs(stats.zscore(df["waste_generated_kg"]))
df["zscore_anomaly"]  = (df["waste_zscore"] > ZSCORE_THRESHOLD).astype(int)

n_z = df["zscore_anomaly"].sum()
print(f"  |z| > {ZSCORE_THRESHOLD}  =>  {n_z:,} anomalies flagged  ({n_z/len(df)*100:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — COMBINED FLAG
# ─────────────────────────────────────────────────────────────────────────────
section("Step 4 — Combined Anomaly Flag")

df["combined_anomaly"] = ((df["is_anomaly"] == 1) | (df["zscore_anomaly"] == 1)).astype(int)

n_combined = df["combined_anomaly"].sum()
print(f"  IsolationForest anomalies  : {n_iso:,}")
print(f"  Z-score anomalies          : {n_z:,}")
print(f"  Combined anomalies (union) : {n_combined:,}  ({n_combined/len(df)*100:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
section("Step 5 — Analysis")

anomaly_df = df[df["combined_anomaly"] == 1].copy()

# --- Top 10 anomaly rows by most-negative anomaly_score
top10 = (
    anomaly_df
    .sort_values("anomaly_score")
    .head(10)[["date", "zone_name", "zone_type", "waste_generated_kg",
                "fill_level_percent", "festival_flag", "anomaly_score"]]
    .reset_index(drop=True)
)
print("\n  Top 10 most anomalous records (lowest IsolationForest score):")
print(top10.to_string(index=False, float_format="{:.3f}".format))

# --- Anomaly count by zone_type
print("\n  Anomaly count by zone_type:")
print(
    df.groupby("zone_type")["combined_anomaly"]
    .agg(["sum", "mean"])
    .rename(columns={"sum": "anomaly_count", "mean": "anomaly_rate"})
    .assign(anomaly_rate=lambda x: (x["anomaly_rate"] * 100).round(2))
    .to_string()
)

# --- Anomaly count by month
print("\n  Anomaly count by month:")
month_anom = (
    df.groupby(["month", "month_name"])["combined_anomaly"]
    .sum()
    .reset_index()
    .sort_values("month")
    .rename(columns={"combined_anomaly": "anomaly_count"})
)
print(month_anom[["month_name", "anomaly_count"]].to_string(index=False))

# --- Festival coincidence
fest_anomalies = anomaly_df[anomaly_df["festival_flag"] == 1]
print(f"\n  Anomalies coinciding with festival dates : {len(fest_anomalies):,}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 — SAVE ANOMALIES CSV
# ─────────────────────────────────────────────────────────────────────────────
section("Step 6 — Save Anomalies CSV")

save_cols = [
    "operation_id", "zone_id", "zone_name", "zone_type", "date",
    "waste_generated_kg", "fill_level_percent", "festival_flag",
    "is_anomaly", "anomaly_score", "waste_zscore",
    "zscore_anomaly", "combined_anomaly",
]
out_csv = os.path.join(OUT_PROC, "anomalies.csv")
anomaly_df[save_cols].to_csv(out_csv, index=False)
print(f"  Saved : {out_csv}  ({len(anomaly_df):,} rows)")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 7 — VISUALISATIONS
# ─────────────────────────────────────────────────────────────────────────────
section("Step 7 — Generating Figures")

# ── Pre-compute daily aggregates ──────────────────────────────────────────────
daily = (
    df.groupby("date")
    .agg(
        avg_waste       = ("waste_generated_kg", "mean"),
        mean_score      = ("anomaly_score",      "mean"),
        any_anomaly     = ("combined_anomaly",   "max"),
        day_of_week     = ("day_of_week",        "first"),
    )
    .reset_index()
)
daily["week_number"] = daily["date"].dt.isocalendar().week.astype(int)

festival_dates = (
    df[df["festival_flag"] == 1]["date"]
    .dt.normalize()
    .unique()
)
festival_dates = pd.to_datetime(sorted(festival_dates))

anomaly_days = daily[daily["any_anomaly"] == 1]["date"]

# ── Figure 1: Calendar heatmap — daily mean anomaly_score ────────────────────
fig1, ax1 = plt.subplots(figsize=(18, 4))
fig1.patch.set_facecolor(BG)
ax1.set_facecolor(BG)

cal = daily.pivot_table(
    index="day_of_week",
    columns="week_number",
    values="mean_score",
    aggfunc="mean",
)
# Ensure all 7 day rows exist
cal = cal.reindex(index=range(7))

sns.heatmap(
    cal,
    ax=ax1,
    cmap="RdYlGn",          # green = normal (higher score), red = anomalous (lower)
    center=0,
    linewidths=0.3,
    linecolor="#e0e0e0",
    cbar_kws={"label": "Anomaly Score (higher = more normal)", "shrink": 0.8},
    annot=False,
)

ax1.set_yticklabels(DAY_LABELS, rotation=0, fontsize=9)
ax1.set_xlabel("Week of Year", fontsize=10)
ax1.set_ylabel("Day of Week", fontsize=10)
ax1.set_title(
    "Calendar Heatmap — Daily Mean Anomaly Score (Red = Anomalous, Green = Normal)",
    fontsize=12, fontweight="bold",
)
plt.tight_layout()
p1 = os.path.join(OUT_FIGS, "05_anomaly_calendar.png")
plt.savefig(p1, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p1}")

# ── Figure 2: Anomaly count by zone — horizontal bar, top 20 ─────────────────
zone_anom = (
    df.groupby(["zone_name", "zone_type"])["combined_anomaly"]
    .sum()
    .reset_index()
    .sort_values("combined_anomaly", ascending=False)
    .head(20)
    .sort_values("combined_anomaly", ascending=True)   # for barh (lowest at bottom)
)

fig2, ax2 = plt.subplots(figsize=(10, 9))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(BG)

bar_colors = [ZONE_TYPE_COLORS[zt] for zt in zone_anom["zone_type"]]
bars = ax2.barh(zone_anom["zone_name"], zone_anom["combined_anomaly"],
                color=bar_colors, alpha=0.85, height=0.7)

for bar, val in zip(bars, zone_anom["combined_anomaly"]):
    ax2.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height() / 2,
             str(int(val)), va="center", fontsize=8)

# Legend for zone_type
from matplotlib.patches import Patch
legend_patches = [Patch(color=c, label=zt) for zt, c in ZONE_TYPE_COLORS.items()]
ax2.legend(handles=legend_patches, fontsize=9, loc="lower right")

ax2.set_title("Top 20 Zones by Anomaly Count (Combined Method)",
              fontsize=12, fontweight="bold")
ax2.set_xlabel("Number of Combined Anomalies", fontsize=10)
ax2.tick_params(axis="both", labelsize=8)

plt.tight_layout()
p2 = os.path.join(OUT_FIGS, "05_anomaly_zones.png")
plt.savefig(p2, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p2}")

# ── Figure 3: Timeline — daily avg waste with anomaly dots & festival lines ───
fig3, ax3 = plt.subplots(figsize=(16, 6))
fig3.patch.set_facecolor(BG)
ax3.set_facecolor(BG)

# Daily avg waste line
ax3.plot(daily["date"], daily["avg_waste"], color=PRIMARY,
         linewidth=1.4, alpha=0.85, label="Daily avg waste (kg)", zorder=2)

# Red dots on anomaly days
anom_daily = daily[daily["any_anomaly"] == 1]
ax3.scatter(anom_daily["date"], anom_daily["avg_waste"],
            color=RED, s=40, zorder=4, label=f"Anomaly day ({len(anom_daily)} days)")

# Green dashed lines on festival dates
for i, fd in enumerate(festival_dates):
    ax3.axvline(fd, color=GREEN, linewidth=1.2, linestyle="--",
                alpha=0.75, label="Festival date" if i == 0 else None)

ax3.set_title("Daily Avg Waste Generated — Anomaly Days & Festival Dates Highlighted",
              fontsize=12, fontweight="bold")
ax3.set_xlabel("Date", fontsize=10)
ax3.set_ylabel("Avg Waste Generated (kg)", fontsize=10)
ax3.xaxis.set_major_locator(mdates.MonthLocator())
ax3.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax3.tick_params(axis="both", labelsize=9)
ax3.legend(fontsize=9, loc="upper left")

plt.tight_layout()
p3 = os.path.join(OUT_FIGS, "05_anomaly_timeline.png")
plt.savefig(p3, dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print(f"  Saved: {p3}")

# ─────────────────────────────────────────────────────────────────────────────
# FINAL SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
section("Module 05 — Final Summary")

print(f"""
  Dataset rows          : {len(df):,}
  IsolationForest flags : {n_iso:,}  ({n_iso/len(df)*100:.1f}%)
  Z-score flags         : {n_z:,}  ({n_z/len(df)*100:.1f}%)
  Combined anomalies    : {n_combined:,}  ({n_combined/len(df)*100:.1f}%)
  Festival coincidences : {len(fest_anomalies):,}

  Output CSV : anomalies.csv  ({len(anomaly_df):,} rows)
  Figures    : 05_anomaly_calendar.png
               05_anomaly_zones.png
               05_anomaly_timeline.png
""")

print("=" * 60)
print("Module 05 complete.")
print("=" * 60)
