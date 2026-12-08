import json
import os

from utils.stations import (
    _load_airqo_sites,
    _load_openaq_sites,
    haversine_km,
    is_active,
    measures_pm25,
)

ROOT = os.path.dirname(os.path.dirname(__file__))
COVERAGE = os.path.join(ROOT, "data", "za_coverage.json")
OUT = os.path.join(ROOT, "data", "candidate_monitors.json")

RADIUS_KM = 40                      # monitors within this distance of the city centre
MIN_PAIR_KM, MAX_PAIR_KM = 3, 25    # close enough to compare, far enough to differ


def all_monitors():
    monitors = []
    for s in _load_airqo_sites():
        if s.get("country") == "South Africa":
            monitors.append({
                "name": s["name"], "network": "AirQo", "provider": "AirQo",
                "reference_grade": False, "lat": s["lat"], "lon": s["lon"],
            })
    for s in _load_openaq_sites():
        if is_active(s) and measures_pm25(s):
            monitors.append({
                "name": s["name"], "network": "OpenAQ", "provider": s.get("provider"),
                "reference_grade": bool(s.get("is_monitor")), "lat": s["lat"], "lon": s["lon"],
            })
    return monitors


def run():
    try:
        with open(COVERAGE, encoding="utf-8") as f:
            cities = json.load(f)
    except (OSError, ValueError):
        print("Run `python -m pipeline.coverage_report` first.")
        return

    monitors = all_monitors()
    result = []
    for c in cities:
        near = []
        for m in monitors:
            d = haversine_km(c["lat"], c["lon"], m["lat"], m["lon"])
            if d <= RADIUS_KM:
                near.append({**m, "km_from_centre": d})
        near.sort(key=lambda m: m["km_from_centre"])

        pairs = []
        for i in range(len(near)):
            for j in range(i + 1, len(near)):
                gap = haversine_km(near[i]["lat"], near[i]["lon"], near[j]["lat"], near[j]["lon"])
                if MIN_PAIR_KM <= gap <= MAX_PAIR_KM:
                    pairs.append({"a": near[i]["name"], "b": near[j]["name"], "km_apart": gap})

        result.append({
            "city": c["city"],
            "province": c.get("province"),
            "monitors": near,
            "pair_count": len(pairs),
            "pairs": pairs,
        })

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    result.sort(key=lambda r: len(r["monitors"]), reverse=True)
    print(f"Within {RADIUS_KM} km of each city centre (active PM2.5 monitors only)")
    print(f"{'City':<18}{'Monitors':<10}{'Reference':<11}{'AirQo':<7}Candidate pairs")
    for r in result:
        ref = sum(1 for m in r["monitors"] if m["reference_grade"])
        aq = sum(1 for m in r["monitors"] if m["network"] == "AirQo")
        print(f"{r['city']:<18}{len(r['monitors']):<10}{ref:<11}{aq:<7}{r['pair_count']}")


if __name__ == "__main__":
    run()