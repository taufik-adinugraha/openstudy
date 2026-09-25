"""How outcomes are said on the pages, and the lead built from the records (frozen with the code).

Moved here from export_web.py on review so that the words attached to each registered
outcome, and the sentence that sums the checks up, are fingerprinted with everything else. The
lead is assembled from the check records only: counts, names, which sensitivities would decide
differently, which fits are weak, and the share of the economy not checked. Nothing here is typed
about a particular result.
"""

from __future__ import annotations

# The registered words, a neutral gloss for each, and no marks: the three outcomes get equal visual
# weight on every page, and "fail" (the status of a check) is never shown as a verdict on BPS.
OUTCOME_WORDS = {
    "agrees": {"label": "Agrees", "gloss": "no gap beyond the pass mark fixed in advance",
               "plain": "agrees"},
    "disagrees": {"label": "Disagrees", "gloss": "a gap beyond the pass mark fixed in advance, too steady to be chance",
                  "plain": "differs from the official figure by more than the pass mark allows"},
    "inconclusive": {"label": "Inconclusive", "gloss": "the evidence cannot decide either way",
                     "plain": "cannot decide"},
}
STATUS_NOTE = ("A check's status (pass, fail, disclosed) describes the check, not BPS: \"fail\" means the "
               "evidence and the official figure differ by more than the pass mark fixed in advance.")

# One name per check on every page: the registered name, with the evidence in the sub-line.
PLAIN_NAMES = {
    "G-G1": {"sector": "manufacturing outside oil and gas", "evidence": "the production index of large and medium factories",
             "lead": "manufacturing"},
    "G-G2": {"sector": "sea transport", "evidence": "cargo handled at five main ports", "lead": "sea transport"},
    "G-G3": {"sector": "electricity and gas supply", "evidence": "electricity delivered to customers",
             "lead": "electricity"},
    "G-G4": {"sector": "coal mining and metal-ore mining", "evidence": "tonnes of coal and of nickel ore mined",
             "lead": "mining"},
    "G-G5": {"sector": "growth in each province", "evidence": "growth in each province's electricity use",
             "lead": "provinces"},
    "G-G6": {"sector": "household consumption in each province",
             "evidence": "spending per person in the national household survey", "lead": "household spending"},
    "G-G7": {"sector": "exports", "evidence": "what Indonesia's trading partners record as imports from Indonesia",
             "lead": "trade"},
    "G-G8": {"sector": "manufacturing and sea transport", "evidence": "how much the two quarterly indicators vary",
             "lead": "steadiness"},
}
CLAUSE_NAME = {"coal": "coal", "metal_ores": "metal ores"}

# What each row did, from the record's `role` (not from the calendar).
ROLE_WORD = {"fitted": "fitted", "tested": "tested", "excluded": "not used (2020-21)", "unused": "not used",
             "before": "before the band"}

# The sensitivity each lead sentence names when a disagreement does not hold under it.
SOFTENING = {"G-G4": ("fit_uncertainty_ols", "fit_uncertainty_hac"), "G-G7": ("complete_years", "panel_matched")}
SOFTENING_WORDS = {"G-G4": "allowing for the uncertainty in the line the check compares against",
                   "G-G7": "allowing for trading partners that have not reported yet"}

WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def word(n: int) -> str:
    return WORDS[n] if 0 <= n < len(WORDS) else str(n)


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def join(xs: list) -> str:
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def pc(x: float) -> str:
    return f"{round(x * 100):.0f}%"


def is_weak(c: dict) -> bool:
    return bool((c.get("descriptors") or {}).get("weak"))


def informative(checks: list) -> list:
    """Agreeing sector fits that are not weak: whole checks, or clauses inside a check that is not."""
    out = []
    for c in checks:
        if c.get("fit") and c["outcome"] == "agrees" and not is_weak(c):
            out.append(PLAIN_NAMES[c["id"]]["lead"])
        for k, cl in (c.get("clauses") or {}).items():
            if cl["outcome"] == "agrees" and not is_weak(cl):
                out.append(f"within {PLAIN_NAMES[c['id']]['lead']}, {CLAUSE_NAME[k]}")
    return out


def holds(c: dict) -> dict:
    """Whether a disagreement holds under the sensitivities named for it (they decide nothing)."""
    keys = SOFTENING.get(c["id"], ())
    by = {s["key"]: s for s in c.get("sensitivity_list") or []}
    other = [k for k in keys if k in by and by[k]["outcome_if_it_decided"] != c["outcome"]]
    return {"holds": not other, "under": other, "words": SOFTENING_WORDS.get(c["id"])}


def lead(checks: list, ctx: dict) -> dict:
    n = {o: [c for c in checks if c["outcome"] == o] for o in OUTCOME_WORDS}
    N = len(checks)
    dis = n["disagrees"]
    s1 = (f"Of {word(N)} checks of BPS's GDP growth figures against evidence collected separately, "
          f"{word(len(n['agrees']))} agree, "
          f"{word(len(dis))} disagree{'s' if len(dis) == 1 else ''}"
          + (f" ({join([PLAIN_NAMES[c['id']]['lead'] for c in dis])})" if dis else "")
          + f" and {word(len(n['inconclusive']))} cannot tell.")
    s2 = ""
    if dis:
        h = [(c, holds(c)) for c in dis]
        soft = [(c, x) for c, x in h if not x["holds"]]
        firm = [c for c, x in h if x["holds"]]
        if soft and not firm:
            which = "Neither disagreement holds" if len(dis) == 2 else ("The disagreement does not hold" if len(dis) == 1
                                                                        else "None of the disagreements holds")
            s2 = (f"{which} up under extra tests that do not count toward the result: "
                  + join([f"{x['words']} ({PLAIN_NAMES[c['id']]['lead']})" for c, x in soft]) + ".")
        elif soft:
            s2 = ("Under extra tests that do not count toward the result, "
                  + join([f"the disagreement on {PLAIN_NAMES[c['id']]['lead']} does not hold ({x['words']})"
                          for c, x in soft])
                  + "; " + join([f"the one on {PLAIN_NAMES[c['id']]['lead']} does" for c in firm]) + ".")
        else:
            s2 = "The disagreement" + ("s hold" if len(dis) > 1 else " holds") + " under every extra test."
    agree = n["agrees"]
    weak = [c for c in agree if is_weak(c)]
    info = informative(checks)
    s3 = ""
    if agree:
        q = "Most of the agreements are weak tests" if len(weak) * 2 > len(agree) else (
            "Some of the agreements are weak tests" if weak else "None of the agreements is a weak test")
        s3 = q + (f"; the ones that carry information are {join(info).replace(' and within', ' and, within')}."
                  if info else ".")
    s4 = (f"Services other than sea transport, {pc(ctx['services_unmeasured_share'])} of GDP, "
          "were not checked.")
    plain_open = "Partly." if agree and len(agree) < N else ("Yes." if len(agree) == N else "No.")
    return {"sentences": [s1, s2, s3, s4], "lead": " ".join(x for x in (s1, s2, s3, s4) if x),
            "answer": " ".join(x for x in (s1, s2, s4) if x), "plain_open": plain_open,
            "informative": info, "weak_agreements": [c["id"] for c in weak],
            "counts": {o: len(v) for o, v in n.items()}}
