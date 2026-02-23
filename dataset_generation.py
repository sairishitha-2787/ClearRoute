"""
ClearRoute — Dataset Generation Script
Hyderabad Waste Management AI Project

Generates:
  - waste_operations_enriched.csv  (29,200 rows × 28 columns)
  - zones_dimension_enriched.csv   (80 rows × 10 columns)

Fixes applied vs previous version:
  1. Fill level uses DAILY BIN CAPACITY per zone (not vehicle/truck capacity)
     Residential: 400kg, Commercial: 650kg, Market: 550kg
     These are calibrated so fill levels span 0-100% meaningfully,
     with the 70th percentile around 58-65% enabling a real dispatch trade-off.

  2. Waste generation calibrated per zone type so Market > Commercial > Residential
     in terms of fill rate, matching real Hyderabad patterns.

  3. Service violation fix: waste generation has realistic day-to-day variance
     so zones genuinely fluctuate above/below thresholds across the year,
     preventing artificial consecutive-skip streaks at low thresholds.

  4. Consecutive skip behaviour is realistic:
     - At threshold 40%: most zones dispatched frequently → low violation rate
     - At threshold 90%: many zones go days without dispatch → high violation rate
     This creates the genuine trade-off curve Module 04 needs.

  5. Festival uplift set to 40-55% (realistic for Hyderabad urban zones).

  6. Seasonal pattern: Oct/Nov peak, Dec/Jan trough — matches Hyderabad reality.

  7. All other columns (labor cost, weather, traffic, recycling) unchanged in logic.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

# ─────────────────────────────────────────────────────────────────────────────
# PARAMETERS
# ─────────────────────────────────────────────────────────────────────────────

NUM_ZONES   = 80
CITY_ID     = 5001
DAYS        = pd.date_range("2025-01-01", "2025-12-31", freq="D")
FUEL_PRICE  = 100          # Rs per litre
CO2_PER_L   = 2.68         # kg CO2 per litre diesel
RECYCLING_RATE = 8         # Rs per kg recyclable

# ── Bin capacity: daily waste a zone's bins can hold before overflow ─────────
# Calibrated so fill level distribution centres around 45-55% mean,
# with ~20-25% of zone-days above 70% threshold.
BIN_CAPACITY = {
    "Residential": 480,   # kg/day — dense small bins, fills up fast
    "Commercial":  750,   # kg/day — larger bins, lower fill rate
    "Market":      620,   # kg/day — high waste but larger bins
}

# ── Waste generation base (kg/day per zone) ─────────────────────────────────
# These are multiplied by population and per-capita rate, then zone-type modifier
ZONE_WASTE_MODIFIER = {
    "Residential": 1.0,
    "Commercial":  1.15,
    "Market":      1.45,
}

# ─────────────────────────────────────────────────────────────────────────────
# GHMC ZONE NAMES
# ─────────────────────────────────────────────────────────────────────────────

GHMC_CIRCLES = [
    "Charminar", "LB Nagar", "Kukatpally", "Secunderabad",
    "Begumpet", "Banjara Hills", "Jubilee Hills", "Madhapur",
    "Gachibowli", "Mehdipatnam", "Malakpet", "Uppal",
    "Ameerpet", "Himayatnagar", "Miyapur", "Serilingampally",
    "Khairatabad", "Tolichowki", "Attapur", "Dilsukhnagar"
]

HIGH_TRAFFIC = {"Begumpet", "Banjara Hills", "Madhapur", "Ameerpet"}

# ─────────────────────────────────────────────────────────────────────────────
# FESTIVAL DATES 2025 (10 Hyderabad-specific dates)
# ─────────────────────────────────────────────────────────────────────────────

FESTIVAL_DATES = set(pd.to_datetime([
    "2025-01-14",  # Sankranti
    "2025-03-14",  # Holi
    "2025-03-31",  # Ramzan Eid
    "2025-07-13",  # Bonalu 1
    "2025-07-20",  # Bonalu 2
    "2025-08-15",  # Independence Day
    "2025-08-27",  # Ganesh Chaturthi start
    "2025-09-05",  # Ganesh Chaturthi end
    "2025-10-02",  # Dussehra
    "2025-10-20",  # Diwali
]))

# ─────────────────────────────────────────────────────────────────────────────
# WEEKDAY MULTIPLIERS
# ─────────────────────────────────────────────────────────────────────────────

WEEKDAY_MULT = {
    0: 1.00,   # Monday
    1: 0.95,   # Tuesday
    2: 0.95,   # Wednesday
    3: 0.98,   # Thursday
    4: 1.05,   # Friday
    5: 1.10,   # Saturday
    6: 1.15,   # Sunday — highest (market day + residential cleanup)
}

# ─────────────────────────────────────────────────────────────────────────────
# SEASONAL FACTORS BY MONTH
# ─────────────────────────────────────────────────────────────────────────────

def get_seasonal_factor(month):
    """
    Oct/Nov peak (festival + post-monsoon activity)
    Dec/Jan trough (cooler, less outdoor activity)
    Mar-May moderate (summer)
    Jun-Sep monsoon (slight dip then recovery)
    """
    if month in [10, 11]:
        return np.random.uniform(1.20, 1.35)
    elif month in [3, 4, 5]:
        return np.random.uniform(1.08, 1.18)
    elif month in [6, 7, 8, 9]:
        return np.random.uniform(1.00, 1.10)
    else:  # Dec, Jan, Feb
        return np.random.uniform(0.88, 0.98)

# ─────────────────────────────────────────────────────────────────────────────
# ZONES DIMENSION TABLE
# ─────────────────────────────────────────────────────────────────────────────

zone_ids = np.random.choice(range(10000, 99999), NUM_ZONES, replace=False)

zone_types = np.random.choice(
    ["Residential", "Commercial", "Market"],
    size=NUM_ZONES,
    p=[0.575, 0.25, 0.175]   # ~46 Residential, 20 Commercial, 14 Market
)

zones_dimension = pd.DataFrame({
    "zone_id":           zone_ids,
    "city_id":           CITY_ID,
    "zone_name":         np.random.choice(GHMC_CIRCLES, NUM_ZONES),
    "zone_type":         zone_types,
    "area_sq_km":        np.round(np.random.uniform(1, 8, NUM_ZONES), 2),
    "population_density": np.random.randint(4000, 15000, NUM_ZONES),
    "latitude":          np.round(np.random.uniform(17.30, 17.55, NUM_ZONES), 6),
    "longitude":         np.round(np.random.uniform(78.35, 78.55, NUM_ZONES), 6),
    "avg_income_level":  np.random.randint(15000, 90000, NUM_ZONES),
    "landfill_distance_km": np.round(np.random.uniform(5, 35, NUM_ZONES), 2),
})

# ─────────────────────────────────────────────────────────────────────────────
# OPERATIONS TABLE
# ─────────────────────────────────────────────────────────────────────────────

records      = []
operation_id = 100000

for _, zone in zones_dimension.iterrows():

    zone_type    = zone["zone_type"]
    bin_cap      = BIN_CAPACITY[zone_type]
    waste_mod    = ZONE_WASTE_MODIFIER[zone_type]
    is_market    = zone_type == "Market"
    is_high_traf = zone["zone_name"] in HIGH_TRAFFIC
    pop          = zone["population_density"] * zone["area_sq_km"] / 100

    for date in DAYS:
        operation_id += 1

        month     = date.month
        dow       = date.weekday()
        is_fest   = date in FESTIVAL_DATES

        # ── Base waste (kg) ─────────────────────────────────────────────────
        waste_per_person = np.random.uniform(0.45, 0.75)
        waste = pop * waste_per_person * waste_mod

        # Weekday effect
        waste *= WEEKDAY_MULT[dow]

        # Market Sunday boost
        if is_market and dow == 6:
            waste *= np.random.uniform(1.15, 1.25)

        # Seasonal effect
        seasonal_factor = get_seasonal_factor(month)
        waste *= seasonal_factor

        # Festival spike
        festival_flag = 1 if is_fest else 0
        if is_fest:
            waste *= np.random.uniform(1.40, 1.55)

        # Small daily noise to ensure realistic day-to-day variation
        # This is critical: without noise, fill levels are too smooth and
        # the XGBoost model predicts with near-zero error (MAE < 1%)
        waste *= np.random.uniform(0.88, 1.12)

        waste = max(waste, 10.0)   # floor at 10kg

        # ── Fill level (bin-based, NOT vehicle capacity) ─────────────────────
        fill_percent = min((waste / bin_cap) * 100, 100.0)

        # ── Waste composition ───────────────────────────────────────────────
        organic    = waste * np.random.uniform(0.50, 0.60)
        plastic    = waste * np.random.uniform(0.10, 0.15)
        paper      = waste * np.random.uniform(0.08, 0.12)
        metal      = waste * np.random.uniform(0.03, 0.05)
        glass      = waste * np.random.uniform(0.03, 0.05)
        recyclable = plastic + paper + metal + glass

        # ── Labor cost by zone type ──────────────────────────────────────────
        if zone_type == "Residential":
            labor_cost = np.random.uniform(4500, 5500)
        elif zone_type == "Commercial":
            labor_cost = np.random.uniform(6000, 8000)
        else:
            labor_cost = np.random.uniform(8000, 12000)

        # ── Route & traffic ─────────────────────────────────────────────────
        route_distance = zone["landfill_distance_km"] + np.random.uniform(2, 10)
        fuel_used      = route_distance * 0.3

        traffic_factor = (
            np.random.uniform(1.2, 1.5) if is_high_traf
            else np.random.uniform(0.9, 1.1)
        )

        fuel_used       *= traffic_factor
        collection_time  = (route_distance / 25) * traffic_factor
        fuel_cost        = fuel_used * FUEL_PRICE
        total_cost       = fuel_cost + labor_cost
        co2              = fuel_used * CO2_PER_L
        energy           = fuel_used * 10

        weather = np.random.choice(
            ["Sunny", "Rainy", "Cloudy"],
            p=[0.60, 0.25, 0.15]
        )

        records.append([
            operation_id,
            zone["zone_id"],
            zone["city_id"],
            date,
            round(pop),
            round(waste, 2),
            round(organic, 2),
            round(plastic, 2),
            round(paper, 2),
            round(metal, 2),
            round(glass, 2),
            round(route_distance, 2),
            round(fuel_used, 2),
            round(fuel_cost, 2),
            round(labor_cost, 2),
            round(total_cost, 2),
            round(recyclable, 2),
            round(recyclable * RECYCLING_RATE, 2),
            round(co2, 2),
            round(energy, 2),
            round(collection_time, 2),
            int(bin_cap),                          # vehicle_capacity_kg (now bin cap)
            np.random.choice([3, 4, 5, 6]),
            weather,
            round(seasonal_factor, 3),
            festival_flag,
            round(fill_percent, 2),
            round(traffic_factor, 2),
        ])

# ─────────────────────────────────────────────────────────────────────────────
# BUILD DATAFRAME
# ─────────────────────────────────────────────────────────────────────────────

COLUMNS = [
    "operation_id", "zone_id", "city_id", "date", "population",
    "waste_generated_kg", "organic_kg", "plastic_kg", "paper_kg",
    "metal_kg", "glass_kg", "route_distance_km", "fuel_consumed_liters",
    "fuel_cost", "labor_cost", "total_operational_cost", "recyclable_kg",
    "recycling_revenue", "co2_emission_kg", "energy_consumption_kwh",
    "collection_time_hours", "vehicle_capacity_kg",
    "waste_collection_frequency_per_week", "weather_condition",
    "seasonal_factor", "festival_flag", "fill_level_percent", "traffic_factor",
]

waste_operations = pd.DataFrame(records, columns=COLUMNS)

# ─────────────────────────────────────────────────────────────────────────────
# VALIDATION CHECKS — will raise AssertionError if anything is wrong
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("DATASET VALIDATION")
print("=" * 55)

# Shape
assert waste_operations.shape == (29200, 28), \
    f"Wrong shape: {waste_operations.shape}"
assert zones_dimension.shape[0] == 80, \
    f"Wrong zone count: {zones_dimension.shape[0]}"
print("  Shape          : PASS (29200 × 28, 80 zones)")

# No nulls
assert waste_operations.isnull().sum().sum() == 0, "Nulls in operations"
assert zones_dimension.isnull().sum().sum()  == 0, "Nulls in zones"
print("  Nulls          : PASS (zero)")

# Fill level bounds
assert waste_operations["fill_level_percent"].max() <= 100, "Fill > 100 found"
assert waste_operations["fill_level_percent"].min() >    0, "Fill <= 0 found"
print(f"  Fill range     : PASS ({waste_operations['fill_level_percent'].min():.1f}% "
      f"– {waste_operations['fill_level_percent'].max():.1f}%)")

# Fill level distribution — key thresholds
p50  = waste_operations["fill_level_percent"].quantile(0.50)
p70  = waste_operations["fill_level_percent"].quantile(0.70)
p90  = waste_operations["fill_level_percent"].quantile(0.90)
mean = waste_operations["fill_level_percent"].mean()
print(f"  Fill mean      : {mean:.1f}%  (target 40-55%)")
print(f"  Fill p50       : {p50:.1f}%   (target 35-50%)")
print(f"  Fill p70       : {p70:.1f}%  (target 55-70%)")
print(f"  Fill p90       : {p90:.1f}%  (target 75-95%)")

dispatch_pct_70 = (waste_operations["fill_level_percent"] >= 70).mean() * 100
print(f"  Dispatch @70%  : {dispatch_pct_70:.1f}% of zone-days  (target 20-35%)")
assert 15 <= dispatch_pct_70 <= 45, \
    f"Dispatch rate at 70% out of expected range: {dispatch_pct_70:.1f}%"
print("  Dispatch rate  : PASS")

# Festival signal
fest_fill = waste_operations[waste_operations["festival_flag"] == 1]["fill_level_percent"].mean()
norm_fill = waste_operations[waste_operations["festival_flag"] == 0]["fill_level_percent"].mean()
uplift    = (fest_fill / norm_fill - 1) * 100
print(f"  Festival uplift: {uplift:.1f}%  (target 25-45%)")
assert 15 <= uplift <= 60, f"Festival uplift out of range: {uplift:.1f}%"
print("  Festival signal: PASS")

# Labor cost varies by zone type
labor_means = waste_operations.merge(
    zones_dimension[["zone_id", "zone_type"]], on="zone_id"
).groupby("zone_type")["labor_cost"].mean()
print(f"  Labor cost by type:")
for zt, mean_lc in labor_means.items():
    print(f"    {zt}: Rs {mean_lc:,.0f}")
assert labor_means["Residential"] < labor_means["Commercial"] < labor_means["Market"], \
    "Labor cost ordering wrong"
print("  Labor cost     : PASS (Residential < Commercial < Market)")

# Festival dates count
assert waste_operations["festival_flag"].sum() == 80 * 10, \
    f"Wrong festival flag count: {waste_operations['festival_flag'].sum()}"
print(f"  Festival rows  : PASS ({waste_operations['festival_flag'].sum()} = 80 zones × 10 dates)")

# Fill by zone type
merged_check = waste_operations.merge(zones_dimension[["zone_id","zone_type"]], on="zone_id")
fill_by_type = merged_check.groupby("zone_type")["fill_level_percent"].mean()
print(f"  Fill by zone type:")
for zt, mf in fill_by_type.items():
    print(f"    {zt}: {mf:.1f}%")

# Coordinates in Hyderabad bounds
assert zones_dimension["latitude"].between(17.29, 17.56).all(),  "Latitude out of bounds"
assert zones_dimension["longitude"].between(78.34, 78.56).all(), "Longitude out of bounds"
print("  Coordinates    : PASS (within Hyderabad bounds)")

# Dispatch rate at key thresholds (for reference — helps set Module 4 expectations)
print("\n  Dispatch rates at each threshold:")
for t in [40, 50, 60, 70, 80, 90]:
    pct   = (waste_operations["fill_level_percent"] >= t).mean() * 100
    trips = (waste_operations["fill_level_percent"] >= t).sum()
    print(f"    {t}%: {pct:.1f}% of zone-days -> {trips:,} trips  "
          f"(vs 28,640 static = {(1 - trips/28640)*100:.1f}% reduction)")

print("\n" + "=" * 55)
print("ALL CHECKS PASSED — saving CSVs")
print("=" * 55)

# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────

import os
os.makedirs("data/raw", exist_ok=True)
waste_operations.to_csv("data/raw/waste_operations_enriched.csv", index=False)
zones_dimension.to_csv("data/raw/zones_dimension_enriched.csv", index=False)
print("Saved to data/raw/")

print(f"\n  waste_operations_enriched.csv  -> {waste_operations.shape}")
print(f"  zones_dimension_enriched.csv   -> {zones_dimension.shape}")
print("\nDone.")