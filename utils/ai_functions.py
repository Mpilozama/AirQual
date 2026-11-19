import os
import json

import requests
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
TIMEOUT = 10  # seconds, so a slow API can't hang the app

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

WHO_PM25_24H = 15     # µg/m³, WHO 2021 guideline, 24-hour average
WHO_PM25_ANNUAL = 5   # µg/m³, WHO 2021 guideline, annual average

_client = None


def _get_client():
    """Create the Gemini client on first use, so a missing key doesn't crash on import."""
    global _client
    if _client is None:
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set in .env")
        _client = genai.Client(api_key=api_key)
    return _client


def _ask_gemini(prompt):
    response = _get_client().models.generate_content(model=MODEL, contents=prompt)
    return response.text


def get_climate_data(city):
    """Return city coordinates + PM2.5/ozone, or None if the city isn't found or an API fails."""
    try:
        geo = requests.get(
            GEOCODE_URL, params={"name": city, "count": 1}, timeout=TIMEOUT
        ).json()
        results = geo.get("results")
        if not results:
            return None

        place = results[0]
        lat, lon = place["latitude"], place["longitude"]

        aq = requests.get(
            AIR_URL,
            params={"latitude": lat, "longitude": lon, "current": "pm2_5,ozone"},
            timeout=TIMEOUT,
        ).json()

        return {
            "city": place["name"],
            "lat": lat,
            "lon": lon,
            "pm25": aq["current"]["pm2_5"],
            "ozone": aq["current"]["ozone"],
        }
    except (requests.RequestException, KeyError, ValueError):
        return None


def get_neighbor_data(lat, lon):
    """PLACEHOLDER: coordinates offset ~0.1° (~11 km). Replace with a labelled
    locations table before treating this as a real neighbourhood comparison."""
    try:
        aq = requests.get(
            AIR_URL,
            params={"latitude": lat + 0.1, "longitude": lon + 0.1, "current": "pm2_5"},
            timeout=TIMEOUT,
        ).json()
        return aq["current"]["pm2_5"]
    except (requests.RequestException, KeyError, ValueError):
        return None


def calculate_footprint(transport, diet, energy):
    transport_map = {"car": 2.3, "electric": 0.8, "public": 0.4, "walking": 0, "bike": 0, "walk": 0}
    diet_map = {"meat_heavy": 3.0, "balanced": 2.0, "vegetarian": 1.5, "vegan": 1.0}
    energy_map = {"fossil": 2.5, "mixed": 1.5, "renewable": 0.5}

    total = (
        transport_map.get(transport, 0)
        + diet_map.get(diet, 0)
        + energy_map.get(energy, 0)
    )
    return round(total, 2)


def get_climate_advice(city_data, score):
    pm25 = city_data["pm25"]
    if pm25 > WHO_PM25_24H:
        return (
            f"{city_data['city']}'s current PM2.5 estimate is {pm25} µg/m³, about "
            f"{round(pm25 / WHO_PM25_24H, 1)}x the WHO 24-hour guideline of {WHO_PM25_24H}. "
            "This is one reading, so it says little about long-term exposure."
        )
    return (
        f"{city_data['city']}'s current PM2.5 estimate is within the WHO 24-hour guideline. "
        "One reading says little about long-term exposure."
    )


def get_ai_disruption(user_data, city_data, neighbor_pm25):
    neighbor_line = (
        f"The nearby area has a model-estimated PM2.5 of {neighbor_pm25}."
        if neighbor_pm25 is not None
        else "Nearby comparison data is unavailable, so skip the neighbor comparison."
    )
    prompt = f"""
    The user lives in {city_data['city']}.
    Their carbon footprint is {user_data['score']}kg today.
    Their local air toxicity (PM2.5) is {city_data['pm25']}.
    {neighbor_line}

    TASK: Write exactly 3 sentences, an 'Uncomfortable Truth'.
    1. Explain how their daily carbon output (from {user_data['transport']}) contributes to global warming, which is a separate problem from the local air pollution above. Do not claim it caused the local PM2.5.
    2. Explain the health damage fine particles can do (lungs, heart). Do not quote statistics or percentages.
    3. Mention the nearby reading only as a model estimate. Do not claim inequality unless the numbers clearly differ, and if they are equal, say the data cannot tell the two places apart.
    Tone: Disruptive, haunting, and urgent. No corporate talk. No 'lame' advice.
    """
    try:
        return _ask_gemini(prompt)
    except Exception as e:
        print(f"[gemini error] {e}")
        return (
            f"In {city_data['city']}, PM2.5 sits at {city_data['pm25']} µg/m³. "
            "Fine particles reach deep into the lungs and bloodstream, and the people "
            "breathing the worst air are rarely the ones who chose it."
        )


def get_2030_prediction(city_data, score):
    prompt = f"""
    CONTEXT: It is 2026. The city is {city_data['city']}.
    Current Air Toxicity (PM2.5): {city_data['pm25']} µg/m³.
    User's daily carbon output: {score}kg.

    TASK: Project the reality of this city in the year 2030 if nothing changes.
    Focus on:
    1. How heat could change daily life in this city.
    2. How often the air could be unhealthy to breathe.
    3. The specific impact on the general public.
    RULES: You have no climate model. Do NOT state any number of degrees, days or percentages. Use words like "could" and "likely".

    TONE: Brutal, prophetic, and gritty. Max 3 sentences. No fluff.
    """
    try:
        return _ask_gemini(prompt)
    except Exception as e:
        print(f"[gemini error] {e}")
        return (
            f"By 2030, {city_data['city']} could see hotter summers and more days when the air is "
            "unhealthy to breathe, unless emissions and pollution fall. "
            "(General statement, not a forecast. The AI service was unavailable.)"
        )


ALLOWED_YEARS = [2030, 2035, 2040, 2050, 2075, 2100]


def get_future_scenarios(city_data, score, neighbor_pm25, year):
    try:
        year = int(year)
    except (TypeError, ValueError):
        year = 2030
    if year not in ALLOWED_YEARS:
        year = 2030

    prompt = f"""
    CONTEXT: It is 2026. City: {city_data['city']}.
    Current PM2.5: {city_data['pm25']} µg/m³ (WHO daily guideline is 15).
    Current ozone: {city_data.get('ozone')} µg/m³.
    PM2.5 in an area about 15 km away: {neighbor_pm25} µg/m³.
    The user's daily carbon output: {score} kg.

    TASK: Describe two possible futures for this city in {year}.
    Return ONLY JSON with exactly two keys:
      "nothing": what life looks like if nothing changes
      "action":  what life looks like if real action is taken
    Rules: 3 sentences each. Gritty, urgent, no corporate talk.
    Talk about heat, breathable days, lungs and hearts, and the gap between
    neighbourhoods. Do not invent exact statistics; use words like
    "could", "likely" and "risk". The "action" future must be realistic
    (urban greening, cleaner transport, stricter emission controls in
    neglected areas), not magic.
    """

    try:
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        data = json.loads(response.text)
        return {"year": year, "nothing": data["nothing"], "action": data["action"]}
    except Exception as e:
        print(f"[gemini error] {e}")
        return {
            "year": year,
            "nothing": f"By {year}, if nothing changes, the air in {city_data['city']} keeps hurting lungs and hearts, and the gap between neighbourhoods keeps growing.",
            "action": f"By {year}, more trees, cleaner transport and stricter pollution rules could make {city_data['city']}'s air safer, starting in the neglected areas.",
        }


DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "locations.json")


def _load_pairs():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def _get_model_pm25(lat, lon):
    try:
        aq = requests.get(
            AIR_URL,
            params={"latitude": lat, "longitude": lon, "current": "pm2_5"},
            timeout=TIMEOUT,
        ).json()
        return aq["current"]["pm2_5"]
    except (requests.RequestException, KeyError, ValueError):
        return None


def get_area_comparison(city):
    """If the city is in our table of paired areas, return both areas with readings.
    Every reading is labelled with its source type so the page can be honest about it."""
    key = (city or "").strip().lower()
    for pair in _load_pairs():
        if key in pair["aliases"]:
            areas = []
            for area in pair["areas"]:
                areas.append({
                    **area,
                    "pm25": _get_model_pm25(area["lat"], area["lon"]),
                    "source_type": "model",
                })
            values = [a["pm25"] for a in areas]
            same_value = None not in values and len(set(values)) == 1
            return {"id": pair["id"], "areas": areas, "same_value": same_value}
    return None