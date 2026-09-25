"""How outcomes are said on the pages, and the sentences built from the records (frozen with the code).

The words attached to each registered outcome, the plain name of every check, the question, and the
answer sentences live here, so they are fingerprinted with everything else (freeze.py) and
export_web.py only lays them out. Every sentence is assembled from a check record or the season
monitor: counts, names, dates and signs. Nothing here is typed about a particular result.

Revised 2026-09-26 (wording only; no computation changed): the answer says only what was measured.
It gives this season's dates first, on a rainfall-only version of each agency's criteria; it states
the El Nino link as a tendency with its months and its weak regions; it names the cool or warm Pacific
winter before this season; and it describes planting without the word "follow".
"""

from __future__ import annotations

import datetime as dt

QUESTION = "When do the rains start for the rice of five Southeast Asian regions, and does planting move with them?"

# The registered outcomes (config.OUTCOME_STATUS), a neutral gloss for each. "fail" is the status of
# a CHECK: the evidence and the expectation written in advance differ by more than the pass mark.
OUTCOME_WORDS = {
    "agrees": {"label": "Agrees", "gloss": "the evidence meets the pass mark fixed in advance"},
    "disagrees": {"label": "Disagrees", "gloss": "the evidence falls on the other side of the pass mark fixed in advance"},
    "inconclusive": {"label": "Cannot decide", "gloss": "the evidence falls between the two marks fixed in advance"},
    "not_testable": {"label": "Not testable", "gloss": "the data the rule needs could not be found or is too thin"},
    "pending": {"label": "Waiting for data", "gloss": "the data the rule scores has not arrived yet"},
}
STATUS_WORDS = {"pass": "pass", "fail": "fail", "disclosed": "shown, not scored", "pending": "waiting for data"}
STATUS_NOTE = ("A check's status says how the evidence compares with the pass mark written before the data were "
               "compared. \"Fail\" means the evidence came out on the other side of that mark; it says nothing "
               "about an agency or a farmer.")
PLAIN_OUTCOME_NOTE = ("\"Agrees\" means the result met the pass mark we wrote down before looking at the data. "
                      "\"Disagrees\" means it fell on the other side of that mark. \"Cannot decide\" means it fell "
                      "between the two marks. These words describe the evidence, not an agency, a farmer or a "
                      "government.")
BUG_FIX_LINE = "This result changed twice on the day of the first run, after two bugs were fixed."

# The rules as this case applies them: rainfall only, per district.
RULE_BASIS = {"bmkg": "a rainfall-only version of BMKG's criteria",
              "vn_south": "a rainfall-only version of the Southern Regional Hydro-Meteorological Center's criteria",
              "tmd": "a rainfall-only version of TMD's criteria (winds and station counts left out)",
              "pagasa": "a rainfall-only version of PAGASA's criteria (winds and station counts left out)"}
AGENCY_SHORT = {"pagasa": "PAGASA", "tmd": "TMD", "srhmc": "the Southern Regional Hydro-Meteorological Center",
                "bmkg": "BMKG"}
# Each country's own word for its units.
UNIT_WORDS = {"java": ("regency or city", "regencies and cities"), "mekong": ("district", "districts"),
              "thai_central": ("district", "districts"), "central_luzon": ("municipality or city",
                                                                            "municipalities and cities"),
              "tonle_sap": ("district", "districts")}
NORTH = ("mekong", "thai_central", "central_luzon", "tonle_sap")
NAMES = {"java": "Java", "mekong": "the Mekong Delta", "thai_central": "the Thai Central Plain",
         "central_luzon": "Central Luzon", "tonle_sap": "the Tonle Sap plain"}
SHORT_NAMES = {"java": "Java", "mekong": "the Mekong Delta", "thai_central": "the Thai plain",
               "central_luzon": "Central Luzon", "tonle_sap": "the Tonle Sap"}
# Presentation cut-offs for how strong G-R2's link is in a region (rank correlation), and NOAA's El Nino
# convention for a warm or cool season (+/- 0.5 degrees C).
STRONG_RHO, WEAK_RHO = 0.6, 0.4
ENSO_WARM, ENSO_COOL = 0.5, -0.5

# One plain name per check, used on every page beside the registered name.
PLAIN = {
    "G-R1": {"display": "Our rainfall-only rules match the agencies' dates", "short": "Our rules vs the agencies",
             "question": "Do our rainfall-only versions of the agencies' criteria, applied to satellite rain, give "
                         "the dates the agencies announced?"},
    "G-R2": {"display": "The rains start later after a warmer Pacific", "short": "El Niño and the start",
             "question": "Do the rains start later after a warmer Pacific (December to February before the rains in "
                         "the north; July to September on Java)?"},
    "G-R3": {"display": "The rule does not decide the answer", "short": "Rule choice",
             "question": "Does the answer to the El Niño question change if every region uses BMKG's rule instead "
                         "of its own?"},
    "G-R4": {"display": "Thai planting moves with the rains", "short": "Thai planting",
             "question": "In the Thai Central Plain, does main-season planting move with the start of the rains?"},
    "G-R5": {"display": "The Luzon wet-season harvest moves with the rains", "short": "Luzon harvest",
             "question": "In Central Luzon, does more of the wet-season harvest fall in October to December when the "
                         "rains start late?"},
    "G-R6": {"display": "Half the Mekong crop is sown before the rains", "short": "Mekong sowing",
             "question": "In the Mekong Delta, is half the summer-autumn crop sown before the rains start?"},
    "G-R7": {"display": "Radar planting dates follow the official monthly figures", "short": "Radar vs official figures",
             "question": "Do planting dates read from radar follow the official monthly figures in the two pilot "
                         "areas?"},
    "G-R8": {"display": "A model trained in Java counts crops a year in the Mekong", "short": "Model transfer",
             "question": "Does a model trained in Java count how many rice crops a field grows each year in the "
                         "Mekong Delta?"},
    "G-R9": {"display": "Two tracks of one satellite date the same plantings", "short": "One satellite",
             "question": "With one radar satellite, do its two viewing tracks date the same plantings?"},
    "G-R10": {"display": "Start dates called early stay the same", "short": "Early calls",
              "question": "Do the start dates called on early, preliminary rain stay the same when the final rain "
                          "data arrive?"},
}

# Neutral labels for the freeze history, in order (the pages do not name the build process).
FREEZE_LABELS = ["before the first run", "after fixing this season's onset dates",
                 "after fixing the Mekong sowing check", "after removing two reservoirs and a forest area from "
                 "Java's list; the answer's wording revised"]

WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def word(n: int) -> str:
    return WORDS[n] if 0 <= n < len(WORDS) else str(n)


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def join(xs) -> str:
    xs = list(xs)
    if not xs:
        return ""
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def label(outcome: str) -> str:
    return OUTCOME_WORDS[outcome]["label"]


def day(iso: str, year: bool = False) -> str:
    d = dt.date.fromisoformat(str(iso)[:10])
    return f"{d.day} {MONTHS[d.month - 1]}" + (f" {d.year}" if year else "")


def signed(x: float, nd: int = 2) -> str:
    return ("+" if x > 0 else "−" if x < 0 else "") + f"{abs(x):.{nd}f}"


def tally(gates: list) -> dict:
    """How many checks have each outcome; the outcomes in the registered order."""
    order = ["agrees", "disagrees", "inconclusive", "not_testable", "pending"]
    n = {k: sum(1 for g in gates if g.get("outcome", "pending") == k) for k in order}
    return {"counts": n, "total": len(gates),
            "names": {k: [g["id"] for g in gates if g.get("outcome", "pending") == k] for k in order}}


def lead(gates: list) -> str:
    """One sentence that says what the checks found, from their outcomes only."""
    t = tally(gates)["counts"]
    ref = "with their expectation"
    bits = []
    if t["agrees"]:
        bits.append(f"{word(t['agrees'])} {'agrees' if t['agrees'] == 1 else 'agree'} {ref}")
    if t["disagrees"]:
        bits.append(f"{word(t['disagrees'])} {'disagrees' if t['disagrees'] == 1 else 'disagree'}"
                    + ("" if t["agrees"] else f" {ref}"))
    if t["inconclusive"]:
        bits.append(f"{word(t['inconclusive'])} cannot decide")
    if t["not_testable"]:
        bits.append(f"{word(t['not_testable'])} could not be tested")
    if t["pending"]:
        bits.append(f"{word(t['pending'])} {'is' if t['pending'] == 1 else 'are'} waiting for data")
    return f"Of the {word(len(gates))} checks written in advance, {join(bits)}."


# ── the answer ─────────────────────────────────────────────────────────────────────────
def season_sentences(mon: dict) -> list[str]:
    """This season first, with dates, on the rules' stated basis."""
    diffs, dates = [], []
    for r in NORTH:
        c = mon["north"][r]["rules"]["country"]
        if c.get("region_onset_days") is not None and c.get("normal_days") is not None:
            diffs.append(round(c["region_onset_days"] - c["normal_days"]))
            dates.append(c["region_onset"])
    out = []
    if diffs:
        lo, hi = min(diffs), max(diffs)
        if lo > 0:
            span = f"{lo} to {hi} days later than usual"
        elif hi < 0:
            span = f"{-hi} to {-lo} days earlier than usual"
        else:
            span = f"between {-lo} days earlier and {hi} days later than usual"
        out.append(f"This year the rains in the {word(len(diffs))} regions north of the equator started {span}, "
                   f"between {day(min(dates))} and {day(max(dates))}, on a rainfall-only version of each agency's "
                   f"criteria (BMKG's in Cambodia).")
    j = mon.get("java") or {}
    if j.get("available"):
        begun = sum(v for k, v in j["status"].items() if k in ("onset", "onset_provisional"))
        if begun == 0:
            out.append(f"On Java they have not started yet; they usually start around {day(j['normal'])}.")
        else:
            out.append(f"On Java they have started in {begun} of {j['regencies']} regencies and cities; they usually "
                       f"start around {day(j['normal'])}.")
    e = (mon.get("enso") or {}).get("roni_djf")
    if e:
        kind = "cool" if e["anom"] <= ENSO_COOL else "warm" if e["anom"] >= ENSO_WARM else "near-normal"
        out.append(f"This year's northern rains followed a {kind} Pacific winter (December to February {e['year']}, "
                   f"relative ONI {signed(e['anom'])} °C).")
    return out


def enso_sentences(r2: dict) -> list[str]:
    regions = r2.get("regions") or {}
    if not regions:
        return []
    ys = [s["season"] for v in regions.values() for s in v.get("series", [])]
    y0, y1 = min(ys), max(ys)
    o = r2.get("outcome", "pending")
    months = "(December to February before the rains in the north; July to September on Java)"
    if o == "disagrees":
        first = f"Over {y0}–{y1}, the rains did not tend to start later after a warmer Pacific {months}."
    else:
        first = (f"Over {y0}–{y1}, the rains tended to start later after a warmer Pacific {months} and earlier "
                 f"after a cooler one.")
    strong = [SHORT_NAMES[k] for k, v in regions.items() if v.get("rho") is not None and v["rho"] >= STRONG_RHO]
    mid = [SHORT_NAMES[k] for k, v in regions.items() if v.get("rho") is not None and WEAK_RHO <= v["rho"] < STRONG_RHO]
    weak = [SHORT_NAMES[k] for k, v in regions.items() if v.get("rho") is not None and v["rho"] < WEAK_RHO]
    parts = []
    if strong:
        parts.append(f"strong in {join(strong)}")
    if mid:
        parts.append(f"moderate in {join(mid)}")
    if weak:
        parts.append(f"weak in {join(weak)}")
    return [first] + ([f"The link is {join(parts)}."] if parts else [])


def planting_sentences(recs: dict) -> list[str]:
    out = []
    r4 = recs.get("G-R4") or {}
    o4 = r4.get("outcome", "pending")
    if o4 == "disagrees":
        out.append(f"In the Thai Central Plain, main-season planting in the lower Chao Phraya plain, most of it irrigated, "
                   f"moves very little with the start of the rains (median rank correlation {r4['median_rho']:.2f}, "
                   f"below the mark set in advance).")
    elif o4 == "agrees":
        out.append(f"In the Thai Central Plain, main-season planting in the lower Chao Phraya plain moves with the start "
                   f"of the rains (median rank correlation {r4['median_rho']:.2f}).")
    elif o4 == "inconclusive":
        out.append("In the Thai Central Plain, whether main-season planting moves with the start of the rains is too "
                   "weak to say.")
    else:
        out.append("In the Thai Central Plain, planting could not be tested.")
    o5 = (recs.get("G-R5") or {}).get("outcome", "pending")
    out.append({"agrees": "In Central Luzon, more of the wet-season harvest falls in October to December when the rains "
                          "start late.",
                "disagrees": "In Central Luzon, the wet-season harvest does not move with the start of the rains.",
                }.get(o5, "In Central Luzon, whether the wet-season harvest moves with the rains is too weak to say."))
    r6 = recs.get("G-R6") or {}
    t6 = [s for s in r6.get("seasons", []) if s.get("testable")]
    gaps = [s["gap_days_onset_minus_date50"] for s in t6 if s.get("gap_days_onset_minus_date50") is not None]
    years = join([str(s["year"]) for s in t6])
    o6 = r6.get("outcome", "pending")
    if o6 == "disagrees" and gaps:
        lo, hi = round(min(-g for g in gaps)), round(max(-g for g in gaps))
        out.append(f"In the Mekong Delta, in the {word(len(t6))} seasons that could be tested ({years}), half the "
                   f"summer-autumn crop was sown {lo}–{hi} days after the rains began; this shows the order, not that "
                   f"sowing waits for the rain.")
    elif o6 == "agrees" and gaps:
        lo, hi = round(min(gaps)), round(max(gaps))
        out.append(f"In the Mekong Delta, in the {word(len(t6))} seasons that could be tested ({years}), half the "
                   f"summer-autumn crop was sown {lo}–{hi} days before the rains began; this shows the order, not a "
                   f"cause.")
    elif o6 == "not_testable":
        out.append("In the Mekong Delta, too few seasons could be tested.")
    else:
        out.append("In the Mekong Delta, the seasons tested point different ways.")
    return out


def answer(recs: dict, mon: dict) -> str:
    """The case's answer, from the check records and the season monitor only."""
    return " ".join(season_sentences(mon) + enso_sentences(recs.get("G-R2") or {}) + planting_sentences(recs))


def answer_card(recs: dict, mon: dict) -> str:
    """A shorter answer for the case's card: this season, the El Nino tendency, planting in one sentence."""
    s = season_sentences(mon)[:2]
    e = enso_sentences(recs.get("G-R2") or {})[:1]
    if e and "tended to start later" in e[0]:
        e = [e[0].split(" (December")[0] + "."]
    bits = []
    o4 = (recs.get("G-R4") or {}).get("outcome")
    bits.append({"disagrees": "main-season planting in the Thai plain moves very little with the rains",
                 "agrees": "main-season planting in the Thai plain moves with the rains"}.get(
        o4, "in the Thai plain it is too weak to say whether planting moves with the rains"))
    o5 = (recs.get("G-R5") or {}).get("outcome")
    bits.append({"agrees": "in Central Luzon the wet-season harvest moves with them",
                 "disagrees": "in Central Luzon the wet-season harvest does not move with them"}.get(
        o5, "in Central Luzon it is too weak to say"))
    r6 = recs.get("G-R6") or {}
    n6 = sum(1 for x in r6.get("seasons", []) if x.get("testable"))
    bits.append({"disagrees": f"in the Mekong Delta half the summer-autumn crop was sown after the rains began, in "
                              f"the {word(n6)} seasons tested",
                 "agrees": f"in the Mekong Delta half the summer-autumn crop was sown before the rains began, in the "
                           f"{word(n6)} seasons tested"}.get(r6.get("outcome"), "in the Mekong Delta too few seasons "
                                                                                "could be tested"))
    return " ".join(s + e + [cap("; ".join(bits)) + "."])
