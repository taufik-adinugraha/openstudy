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


def of(k: int, n: int) -> str:
    """'three of eight', 'all eight', 'none of the eight'."""
    return f"all {word(n)}" if k == n and n > 1 else f"none of the {word(n)}" if k == 0 else f"{word(k)} of {word(n)}"


def cnt(k: int) -> str:
    """A count as a word, with 'none' for zero ('none passed', not 'no passed')."""
    return "none" if k == 0 else word(k)


def cities(k: int, noun: str = "city", plural: str = "cities") -> str:
    """'one city', 'five cities'."""
    return f"{word(k)} {noun if k == 1 else plural}"


def of_cities_were(k: int, n: int) -> str:
    """'one of the eight cities was', 'three of the eight cities were', 'all eight cities were', 'none ... was'."""
    if k == 0:
        return f"none of the {word(n)} cities was"
    if k == n and n > 1:
        return f"all {word(n)} cities were"
    return f"{word(k)} of the {word(n)} cities {'was' if k == 1 else 'were'}"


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
    s1 = (f"In {of(k, n)} cities it had never seen, the boosted-tree model's daily PM2.5 error was lower "
          f"than GEOS-CF's. In the median city, its error was {pc(abs(med))} {'lower' if med >= 0 else 'higher'}.")
    r = chosen["rung"]
    if r == "m0":
        s2 = ("Neither trained model passed that test, so the dashboard shows GEOS-CF's own number with its measured "
              "error.")
    else:
        s2 = (f"The dashboard shows the {RUNGS[r]['name']} ({RUNGS[r]['code']}), the simplest model that passed the "
              f"same test.")
    lo, hi = g4["threshold"]["city_band"]
    k4 = g4["cities_in_band"]
    s3 = (f"Its {RANGE_PCT}% ranges held the measured value on {pc(g4['pooled_coverage'])} of days, averaged over the cities; "
          f"{of_cities_were(k4, g4['cities'])} within the registered band of {pc(lo)} to {pc(hi)}.")
    rose = g5["top_over_bottom"] is not None and g5["top_over_bottom"] > 1
    s4 = (f"Its errors were {'larger' if rose else 'not larger'} on the days least like Thailand's: the least-alike "
          f"fifth of days had a typical error {g5['top_over_bottom']:.2f} times the most-alike fifth's.")
    c = stats["counts"]
    s5 = (f"Of the {word(N_CHECKS)} registered checks, {cnt(c['pass'])} passed, {cnt(c['fail'])} failed and "
          f"{cnt(c['disclosed'])} {'is' if c['disclosed'] == 1 else 'are'} disclosed as inconclusive or not testable.")
    plain_open = opener.split(",")[0].rstrip(".") + "."
    return {"opener": opener, "plain_open": plain_open, "sentences": [s1, s2, s3, s4, s5],
            "answer": " ".join([opener, s1, s2])}


def _f(x, d=2, sign=False):
    if x is None:
        return "n/a"
    s = f"{abs(x):.{d}f}"
    if float(s) == 0:
        return s
    return ("−" if x < 0 else ("+" if sign and x > 0 else "")) + s


def finding(c: dict) -> str:
    """One plain sentence of what each check measured, from its record only."""
    g, o = c["id"], c["outcome"]
    t = c["threshold"]
    if o == "not_testable":
        return f"Not testable as written: {c.get('not_testable_reason')}."
    if g == "G-A1":
        m1 = c["m1_judged_by_this_rule"]
        return (f"In {of(c['cities_lower'], c['cities'])} held-out cities the boosted trees' error (RMSE) was "
                f"below GEOS-CF's; the median skill was {_f(c['median_skill'], sign=True)}. The simple correction, judged "
                f"by the same rule, {OUTCOME_WORDS[m1['outcome']]['plain']}: lower in {word(m1['cities_lower'])} cities, "
                f"median skill {_f(m1['median_skill'], sign=True)}.")
    if g == "G-A2":
        return (f"The boosted trees had lower error than the simple correction in {of(c['cities_m2_lower'], c['cities'])} "
                f"cities, and the simple correction in {word(c['cities_m1_lower']) if c['cities_m1_lower'] else 'none'}. The median gain "
                f"was {_f(c['median_gain'], sign=True)}.")
    if g == "G-A3":
        return (f"The median skill was {_f(c['heldout_median_skill'], sign=True)} in the held-out cities and "
                f"{_f(c['thai_median_skill'], sign=True)} in {word(c['thai_units_scored']) if c['thai_units_scored'] <= 12 else c['thai_units_scored']} "
                f"Thai units scored out of fold: a ratio of {_f(c['ratio'])}.")
    if g == "G-A4":
        lo, hi = t["city_band"]
        return (f"{cap(of(c['cities_in_band'], c['cities']))} cities had coverage between {pc(lo)} and "
                f"{pc(hi)}. Averaged over the cities, the ranges held the measured value on {pc(c['pooled_coverage'])} "
                f"of days.")
    if g == "G-A5":
        b = c["bins"]
        return (f"Split into five equal groups by how unlike Thailand's training days they were, the typical error "
                f"(log scale) went from {_f(b[0]['median_abs_log_error'], 3)} in the most-alike group to "
                f"{_f(b[-1]['median_abs_log_error'], 3)} in the least-alike: {_f(c['top_over_bottom'])} times, with a "
                f"rank correlation of {_f(c['rho'])}.")
    if g == "G-A6":
        return (f"In {cities(c['cities_qualifying'])} with enough days on both sides, skill before its training "
                f"data begins minus skill after had a median of {_f(c['median_drop'], sign=True)}.")
    if g == "G-A7":
        return (f"On {c['rows']:,} Thai station-days that both versions cover, the error was {_f(c['rmse_v1'], 1)} µg/m³ "
                f"with the old version's inputs and {_f(c['rmse_v2'], 1)} with the new one's: a ratio of {_f(c['ratio'])}.")
    if g == "G-A8":
        return (f"{cap(cities(c['cities_qualifying']))} had enough unhealthy days to test. The trees' critical "
                f"success index was higher than GEOS-CF's in {of(c['cities_m2_better'], c['cities_qualifying'])}; pooled, it was "
                f"{_f(c['pooled_m2']['csi'])} against {_f(c['pooled_m0']['csi'])}.")
    if g == "G-A9":
        j = c["jakarta"][0]
        moved = "lowered" if j["rmse_corrected"] < j["rmse_raw"] else "raised"
        return (f"The Bangkok correction lowered the error at {of(c['lowered'], c['transfer_sensors'])} "
                f"sensors elsewhere. At Jakarta Marunda it {moved} it, from {_f(j['rmse_raw'], 1)} to "
                f"{_f(j['rmse_corrected'], 1)} µg/m³.")
    if g == "G-A10":
        return (f"In {c['units_scored']} Thai units with enough NO2 days, the median skill against GEOS-CF's own NO2 "
                f"was {_f(c['median_skill'], sign=True)}.")
    return ""
