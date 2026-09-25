"""How outcomes are said on the pages, and the sentences built from the records (frozen with the code).

The words attached to each registered outcome, the plain name of every check, the direction words
and the sentences that sum the checks up live here, so they are fingerprinted with everything else
(freeze.py) and export_web.py only lays them out. Every sentence is assembled from a check record:
counts, names and signs. Nothing here is typed about a particular result.
"""

from __future__ import annotations

# The registered outcomes (config.OUTCOME_STATUS), a neutral gloss for each. "fail" is the status of
# a CHECK: the evidence and the expectation written in advance differ by more than the pass mark.
OUTCOME_WORDS = {
    "agrees": {"label": "Agrees", "gloss": "the evidence meets the pass mark fixed in advance"},
    "disagrees": {"label": "Disagrees", "gloss": "the evidence falls on the other side of the pass mark fixed in advance"},
    "inconclusive": {"label": "Inconclusive", "gloss": "the evidence falls between the two marks fixed in advance"},
    "not_testable": {"label": "Not testable", "gloss": "the data the rule needs could not be found or is too thin"},
    "pending": {"label": "Pending", "gloss": "the data the rule scores has not arrived yet"},
}
STATUS_WORDS = {"pass": "pass", "fail": "fail", "disclosed": "shown, not scored", "pending": "waiting for data"}
STATUS_NOTE = ("A check's status says how the evidence compares with the pass mark written before the data were "
               "compared. \"Fail\" means the evidence came out on the other side of that mark; it says nothing "
               "about an agency or a farmer.")

# One plain name per check, used on every page beside the registered name.
PLAIN = {
    "G-R1": {"short": "Rule vs agency", "question": "Does each country's rule, applied to satellite rain, give the "
             "dates the weather agency itself declared?"},
    "G-R2": {"short": "El Niño and the start", "question": "Do the rains start later after a warm Pacific winter "
             "(or, in Java, a warm July to September)?"},
    "G-R3": {"short": "Rule choice", "question": "Does the answer to the El Niño question change if every region "
             "uses Indonesia's rule instead of its own?"},
    "G-R4": {"short": "Thai planting", "question": "In the Thai Central Plain, does main-season planting move with "
             "the start of the rains?"},
    "G-R5": {"short": "Luzon harvest", "question": "In Central Luzon, does more of the wet-season harvest slip into "
             "October to December when the rains start late?"},
    "G-R6": {"short": "Mekong sowing", "question": "In the Mekong Delta, is half the summer-autumn crop sown before "
             "the rains start?"},
    "G-R7": {"short": "Radar vs calendar", "question": "Do planting dates read from radar follow the official monthly "
             "figures in the two pilot areas?"},
    "G-R8": {"short": "Model transfer", "question": "Does a model trained in Java count crops per year correctly in "
             "the Mekong Delta?"},
    "G-R9": {"short": "One satellite", "question": "With one radar satellite, do two viewing tracks date the same "
             "plantings?"},
    "G-R10": {"short": "Early calls", "question": "Do the onset dates called on early, preliminary rain hold up "
              "when the final rain data arrive?"},
}

WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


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


def tally(gates: list) -> dict:
    """How many checks have each outcome; the outcomes in the registered order."""
    order = ["agrees", "disagrees", "inconclusive", "not_testable", "pending"]
    n = {k: sum(1 for g in gates if g.get("outcome", "pending") == k) for k in order}
    return {"counts": n, "total": len(gates),
            "names": {k: [g["id"] for g in gates if g.get("outcome", "pending") == k] for k in order}}


def lead(gates: list) -> str:
    """One sentence that says what the checks found, from their outcomes only."""
    t = tally(gates)["counts"]
    ref = "with the expectation written in advance"
    bits = []
    if t["agrees"]:
        bits.append(f"{word(t['agrees'])} {'agrees' if t['agrees'] == 1 else 'agree'} {ref}")
    if t["disagrees"]:
        bits.append(f"{word(t['disagrees'])} {'disagrees' if t['disagrees'] == 1 else 'disagree'}"
                    + ("" if t["agrees"] else f" {ref}"))
    if t["inconclusive"]:
        bits.append(f"{word(t['inconclusive'])} {'is' if t['inconclusive'] == 1 else 'are'} inconclusive")
    if t["not_testable"]:
        bits.append(f"{word(t['not_testable'])} could not be tested")
    if t["pending"]:
        bits.append(f"{word(t['pending'])} {'is' if t['pending'] == 1 else 'are'} waiting for data")
    return f"Of the {word(len(gates))} checks, {join(bits)}."


def direction(rho: float | None, positive: str, negative: str, none: str = "no clear direction") -> str:
    """A direction word from a sign; the threshold for 'clear' is the check's own, applied by the caller."""
    if rho is None:
        return none
    return positive if rho > 0 else negative if rho < 0 else none


def days_word(d: float | None) -> str:
    if d is None:
        return "not computed"
    n = abs(round(d))
    return f"{n} day{'s' if n != 1 else ''} {'later' if d > 0 else 'earlier' if d < 0 else ''}".strip()


# Where planting is tested, and whether each registered outcome means planting follows the rain.
# G-R6 is worded the other way round ("sowing does not wait for the rain"): its "agrees" means it does not.
PLANTING = {"G-R4": ("the Thai Central Plain", {"agrees": True, "disagrees": False}),
            "G-R5": ("Central Luzon", {"agrees": True, "disagrees": False}),
            "G-R6": ("the Mekong Delta", {"agrees": False, "disagrees": True})}


def answer(recs: dict) -> str:
    """The case's answer in two sentences, from the records of G-R2 and G-R4..G-R6 only."""
    r2 = recs.get("G-R2") or {}
    regions = r2.get("regions") or {}
    n_ag = sum(1 for v in regions.values() if v.get("outcome") == "agrees")
    o2 = r2.get("outcome", "pending")
    if o2 == "agrees":
        s1 = (f"After a warm Pacific the rains start later in all {word(n_ag)} rice regions checked." if n_ag == len(regions)
              else f"After a warm Pacific the rains start later in {word(n_ag)} of the {word(len(regions))} rice regions checked.")
    elif o2 == "disagrees":
        s1 = "The rains do not start later after a warm Pacific in most of the rice regions checked."
    elif o2 == "pending":
        s1 = "Whether the rains start later after a warm Pacific has not been checked yet."
    else:
        s1 = (f"The rains start later after a warm Pacific clearly enough to meet the mark in {word(n_ag)} of the "
              f"{word(len(regions))} rice regions checked, not in the rest.")
    groups = {"yes": [], "no": [], "undecided": [], "untested": []}
    for gid, (place, means) in PLANTING.items():
        o = (recs.get(gid) or {}).get("outcome", "pending")
        if o in means:
            groups["yes" if means[o] else "no"].append(place)
        elif o == "inconclusive":
            groups["undecided"].append(place)
        else:
            groups["untested"].append(place)
    bits = []
    if groups["yes"]:
        bits.append(f"planting follows the rain in {join(groups['yes'])}")
    if groups["no"]:
        bits.append(f"{'it does not' if groups['yes'] else 'planting does not follow the rain'} in {join(groups['no'])}")
    if groups["undecided"]:
        bits.append(f"the evidence cannot decide in {join(groups['undecided'])}")
    if groups["untested"]:
        bits.append(f"{join(groups['untested'])} could not be tested yet")
    return s1 + (" " + cap("; ".join(bits)) + "." if bits else "")
