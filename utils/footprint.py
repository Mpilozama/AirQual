"""Carbon footprint estimate for AirQual, built from published emission factors.

Covers three things only: getting around, food, and home electricity.
Flights, shopping, heating fuels, waste and more are NOT included.
"""

# ---- Emission factors, with sources --------------------------------------
# South Africa national generation grid emission factor, 2024.
# DFFE "South Africa's 2024 Grid Emission Factors Report" (Government Gazette No. 55353).
GRID_KG_PER_KWH = 0.960

# Average petrol car, kg CO2e per km. UK Government GHG conversion factors 2025
# (0.18084, as summarised by the Energy Saving Trust). UK fleet; South African cars are
# on average older, so this is an approximation.
PETROL_CAR_KG_PER_KM = 0.181

# Average electric car energy use, kWh per km. UK Government GHG conversion factors 2025
# (0.2171, as summarised by the Energy Saving Trust). Check against the spreadsheet.
EV_KWH_PER_KM = 0.217

# Local bus, kg CO2e per passenger-km. UK Government 2025: 0.21 per passenger-mile / 1.609.
# Used as a stand-in for taxi, bus and train: no South African minibus-taxi factor found.
PUBLIC_KG_PER_PKM = 0.131

# Daily dietary emissions, kg CO2e per day (2,000 kcal diets).
# Scarborough et al. 2014, Climatic Change 125:179-192. UK diets.
DIET_KG_PER_DAY = {
    "meat_heavy": 7.19,   # high meat-eaters, 100 g/day or more
    "balanced": 5.63,     # medium meat-eaters, 50 to 99 g/day
    "low_meat": 4.67,     # low meat-eaters, under 50 g/day
    "fish": 3.91,         # fish-eaters
    "vegetarian": 3.81,
    "vegan": 2.89,
}

# ---- Our own assumptions (NOT data) --------------------------------------
# Midpoints of the answer bands. Chosen by us.
DISTANCE_BANDS = {
    "short": ("under 10 km", 5),
    "medium": ("10 to 30 km", 20),
    "long": ("30 to 60 km", 45),
    "very_long": ("more than 60 km", 75),
}
KWH_BANDS = {
    "low": ("under 200 kWh", 100),
    "mid": ("200 to 400 kWh", 300),
    "high": ("400 to 700 kWh", 550),
    "very_high": ("more than 700 kWh", 850),
}
DEFAULT_DISTANCE = "medium"
DEFAULT_KWH = "mid"
DEFAULT_HOUSEHOLD = 3

# Share of the home's electricity that still comes from the grid.
GRID_SHARE = {"fossil": 1.0, "mixed": 0.5, "renewable": 0.1}

DAYS_PER_MONTH = 365 / 12


def calculate_footprint_detailed(transport, distance, diet, energy, kwh, household):
    """Return the daily footprint (kg CO2e per person), broken down, plus what we assumed."""
    assumed = []

    if distance not in DISTANCE_BANDS:
        distance = DEFAULT_DISTANCE
        assumed.append("how far you travel (we assumed 10 to 30 km a day)")
    if kwh not in KWH_BANDS:
        kwh = DEFAULT_KWH
        assumed.append("your home's electricity use (we assumed 200 to 400 kWh a month)")
    try:
        people = max(1, int(household))
    except (TypeError, ValueError):
        people = DEFAULT_HOUSEHOLD
        assumed.append(f"how many people share your home (we assumed {DEFAULT_HOUSEHOLD})")
    if diet not in DIET_KG_PER_DAY:
        diet = "balanced"
        assumed.append("your diet (we assumed some meat)")

    km = DISTANCE_BANDS[distance][1]
    monthly_kwh = KWH_BANDS[kwh][1]
    grid_share = GRID_SHARE.get(energy, 1.0)

    if transport == "car":
        getting_around = km * PETROL_CAR_KG_PER_KM
    elif transport == "electric":
        getting_around = km * EV_KWH_PER_KM * GRID_KG_PER_KWH * grid_share
    elif transport == "public":
        getting_around = km * PUBLIC_KG_PER_PKM
    else:  # walking or cycling
        getting_around = 0.0

    food = DIET_KG_PER_DAY[diet]
    electricity = monthly_kwh * GRID_KG_PER_KWH * grid_share / DAYS_PER_MONTH / people

    total = getting_around + food + electricity
    rows = [
        {"label": "Getting around", "kg": round(getting_around, 2)},
        {"label": "Food", "kg": round(food, 2)},
        {"label": "Home electricity (your share)", "kg": round(electricity, 2)},
    ]
    for r in rows:
        r["share"] = round(r["kg"] / total * 100) if total else 0

    return {
        "total": round(total, 1),
        "per_year_tonnes": round(total * 365 / 1000, 1),
        "breakdown": rows,
        "biggest": max(rows, key=lambda r: r["kg"])["label"],
        "assumed": assumed,
    }