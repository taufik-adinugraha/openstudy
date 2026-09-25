"""How outcomes are said on the pages, and the answer built from the records (frozen with the code).

Every sentence here is a template filled only from check records: counts, directions and outcome
words are generated, never typed about a particular result. Measurement only: no sentence reads a
result as advice or policy. The words for each registered outcome carry equal weight on every page.
"""

from __future__ import annotations

import config

RANGE_PCT = int(round((0.90 - 0.10) * 100))     # the registered quantiles 0.10 and 0.90 bound an 80% range
N_CHECKS = len(config.GATES)

OUTCOME_WORDS = {
    "agrees": {"label": "Agrees", "gloss": "met the pass mark fixed in advance", "plain": "passed"},
    "disagrees": {"label": "Disagrees", "gloss": "met the fail mark fixed in advance", "plain": "failed"},
    "inconclusive": {"label": "Inconclusive", "gloss": "landed between the pass and fail marks fixed in advance",
                     "plain": "could not decide"},
    "not_testable": {"label": "Not testable", "gloss": "the registered rule could not be applied as written",
                     "plain": "could not be run as written"},
    "pending": {"label": "Pending", "gloss": "not run yet", "plain": "has not run"},
}
STATUS_NOTE = ("A check's status follows from its outcome: agrees is pass, disagrees is fail, and inconclusive or "
               "not testable is disclosed. The status describes the check, not the model's worth anywhere else.")

RUNGS = {
    "m0": {"code": "M0", "name": "GEOS-CF raw", "plain": "the physics model's own number",
           "what": "NASA's GEOS-CF chemistry model, read at the station's grid cell, with no learning."},
    "m1": {"code": "M1", "name": "simple correction", "plain": "a simple correction of the physics model",
           "what": "One straight-line correction of GEOS-CF on the log scale, using boundary-layer height, humidity, "
                   "wind, rain and the time of year, fitted on Thailand's monitors."},
    "m2": {"code": "M2", "name": "boosted trees", "plain": "a machine-learning model (boosted trees)",
           "what": "Gradient-boosted decision trees (LightGBM) on GEOS-CF, NASA POWER weather, satellite fire counts, "
                   "land cover, population and terrain, fitted on Thailand's monitors."},
}

# One plain name and one plain question per check, used on every page.
CHECK_PLAIN = {
    "G-A1": {"short": "beats the physics model", "q": "Is the boosted-tree model more accurate than GEOS-CF in the cities it never saw?"},
    "G-A2": {"short": "trees beat the simple correction", "q": "Is the boosted-tree model more accurate than the simple correction?"},
    "G-A3": {"short": "another country vs another province", "q": "Does it keep most of its gain in other countries, compared with Thai provinces it did not see?"},
    "G-A4": {"short": f"{RANGE_PCT}% ranges", "q": f"Do its {RANGE_PCT}% ranges hold the measured value on about {RANGE_PCT}% of days?"},
    "G-A5": {"short": "worse where unlike Thailand", "q": "Is it less accurate on days whose conditions are unlike anything in its Thai training data?"},
    "G-A6": {"short": "days before its training data", "q": "Does it work as well on days before its Thai training data begins?"},
    "G-A7": {"short": "GEOS-CF version switch", "q": "Does it keep its accuracy when GEOS-CF's newer version feeds it?"},
    "G-A8": {"short": "unhealthy days", "q": "Does it catch unhealthy days better than GEOS-CF?"},
    "G-A9": {"short": "low-cost sensor correction", "q": "Does a correction for low-cost sensors learned in Bangkok work in other places?"},
    "G-A10": {"short": "NO2 in unseen Thai provinces", "q": "Does the same approach estimate NO2 in Thai provinces it did not see?"},
}

DOES_NOT_SHOW = [
    "No satellite retrievals of aerosol optical depth or NO2 were used. No accounts were created for those "
    "data services, so the model sees aerosols only through GEOS-CF.",
    "Cambodia and Brunei get no score. Neither has a reference monitor in the data. Phnom Penh gets estimates only.",
    "NO2 is measured only by Thailand's network in these data, so the NO2 test stays inside Thailand.",
    "Image and sequence models are a later round on a GPU. Nothing here claims what they would do.",
    "A score is an average over station-days at monitors. It does not say how accurate an estimate is between "
    "monitors, or on a single day.",
    "The estimates are not a forecast and not a real-time feed. They run as far behind as GEOS-CF's public replay.",
    "Nothing here says what anyone should do about the air.",
]

WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def word(n: int) -> str:
    return WORDS[n] if 0 <= n < len(WORDS) else str(n)


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def pc(x: float, d: int = 0) -> str:
    return f"{x * 100:.{d}f}%"


def lead(C: dict, chosen: dict, stats: dict) -> dict:
    """The answer to the case question, built from the records only."""
    g1, g4, g5 = C["G-A1"], C["G-A4"], C["G-A5"]
    n, k, med = g1["cities"], g1["cities_lower"], g1["median_skill"]
    opener = {"agrees": "Yes, better than the physics model it starts from.",
              "disagrees": "No, not better than the physics model it starts from.",
              "inconclusive": "Not clearly better than the physics model it starts from."}[g1["outcome"]]
    s1 = (f"In {word(k)} of {word(n)} cities it had never seen, the boosted-tree model's daily PM2.5 error was lower "
          f"than GEOS-CF's. In the middle city its error was {pc(abs(med))} {'lower' if med >= 0 else 'higher'}.")
    r = chosen["rung"]
    if r == "m0":
        s2 = ("Neither trained model passed that test, so the dashboard shows GEOS-CF's own number with its measured "
              "error.")
    else:
        s2 = (f"The dashboard shows the {RUNGS[r]['name']} ({RUNGS[r]['code']}), the simplest model that passed the "
              f"same test.")
    s3 = (f"Its {RANGE_PCT}% ranges held the measured value on {pc(g4['pooled_coverage'])} of days, averaged over the cities "
          f"({word(g4['cities_in_band'])} of {word(g4['cities'])} cities were within the registered band).")
    rose = g5["top_over_bottom"] is not None and g5["top_over_bottom"] > 1
    s4 = (f"Its errors were {'larger' if rose else 'not larger'} on the days least like Thailand's: the least-alike "
          f"fifth of days had a typical error {g5['top_over_bottom']:.2f} times the most-alike fifth's.")
    c = stats["counts"]
    s5 = (f"Of the {word(N_CHECKS)} registered checks, {word(c['pass'])} passed, {word(c['fail'])} failed and "
          f"{word(c['disclosed'])} are disclosed as inconclusive or not testable.")
    plain_open = opener.split(",")[0].rstrip(".") + "."
    return {"opener": opener, "plain_open": plain_open, "sentences": [s1, s2, s3, s4, s5],
            "answer": " ".join([opener, s1, s2])}
