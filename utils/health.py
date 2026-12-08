"""Health-risk estimates from published epidemiology. Every number here has a source."""

# Chen & Hoek (2020), Environment International 143:105974, a review done for the
# WHO 2021 guidelines: long-term PM2.5 exposure and natural-cause mortality.
# Risk ratio 1.08 (95% CI 1.06 to 1.09) per 10 µg/m³ increase in ANNUAL average PM2.5.
RR_PER_10 = 1.08
RR_LOW, RR_HIGH = 1.06, 1.09
WHO_ANNUAL_GUIDELINE = 5  # µg/m³, WHO 2021

SOURCE = "Chen & Hoek 2020, Environment International 143:105974"


def excess_mortality_risk(annual_pm25, baseline=WHO_ANNUAL_GUIDELINE):
    """Percent higher risk of death from natural causes at `annual_pm25` compared with
    living at `baseline`, assuming the risk compounds per 10 µg/m³.

    ONLY valid for a long-term (annual) average, never for a single reading.
    """
    if annual_pm25 is None or annual_pm25 <= baseline:
        return None
    steps = (annual_pm25 - baseline) / 10

    def pct(rr):
        return round((rr ** steps - 1) * 100, 1)

    return {
        "best": pct(RR_PER_10),
        "low": pct(RR_LOW),
        "high": pct(RR_HIGH),
        "baseline": baseline,
        "source": SOURCE,
    }