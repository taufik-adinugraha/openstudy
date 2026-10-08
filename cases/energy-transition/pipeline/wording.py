"""The fixed wording of every verdict, written before any check ran (plan, section 7: "fixed verdict wording").

The pages show these sentences as they are. Plain pages use `plain` (no check codes, no statistics names);
the dashboard and the technical article use `verdict`. Numbers are filled in from the check records by
export_web.py; the words around them do not change after a result is known.
"""

from __future__ import annotations

OUTCOME_WORDS = {"passes": "Passes", "fails": "Fails", "inconclusive": "Inconclusive", "not_testable": "Not testable"}

WORDING = {
    "G-T1": {
        "passes": {"verdict": "Satellites see the large sources: NO2 over {share_seen_pct} of the {n_with_data} large coal "
                              "plants and smelter parks stands at least 30% above the air around them.",
                   "plain": "From space, the big coal plants and smelter parks stand out: the air over most of them holds "
                            "clearly more NO2 than the air around."},
        "fails": {"verdict": "Satellites do not reliably see the large sources: only {share_seen_pct} of {n_with_data} "
                             "stand 30% above the air around them, short of 80%. NO2 is left out of the index.",
                  "plain": "From space, too many of the big coal plants and smelter parks do not stand out from the air "
                           "around them, so NO2 is not used to score provinces."},
        "inconclusive": {"verdict": "Too few large sources have a year of clear months to say whether satellites see "
                                    "them ({n_with_data} of {n_sources}).",
                         "plain": "Clouds left too few clear months to say whether the big plants stand out from space."},
    },
    "G-T2": {
        "passes": {"verdict": "Bigger sources show more NO2: rank correlation {rho} between capacity and excess NO2 "
                              "across {n_sources} sources.",
                   "plain": "The bigger the plant or park, the more NO2 sits over it."},
        "fails": {"verdict": "Size does not predict excess NO2 well enough (rank correlation {rho}, below 0.40). Excess "
                             "NO2 is not used as a measure of how hard a source runs.",
                  "plain": "The amount of NO2 over a plant does not follow its size closely enough to stand for how "
                           "hard it runs."},
        "inconclusive": {"verdict": "Too few sources ({n_sources}) to test whether size predicts excess NO2.",
                         "plain": "Too few plants had enough clear months to compare their size with their NO2."},
    },
    "G-T3": {
        "passes": {"verdict": "Our NO2 measure ranks the sources it shares with CREA much as CREA's emission estimates "
                              "do (rank correlation {rho}, {n_matched} sources).",
                   "plain": "An independent study by CREA ranks the same sources in much the same order."},
        "fails": {"verdict": "Our NO2 measure and CREA's emission estimates rank the shared sources differently (rank "
                             "correlation {rho}, {n_matched} sources). Ours is presented as NO2 over each source, not "
                             "as its emissions.",
                  "plain": "An independent study by CREA ranks the same sources differently, so the NO2 shown here is "
                           "described as what sits over each source, not what it emits."},
        "not_testable": {"verdict": "Too few of CREA's sources match ours within 20 km ({n_matched}) to compare.",
                         "plain": "Too few sources were in both this study and CREA's to compare them."},
    },
    "G-T4": {
        "passes": {"verdict": "Captive coal growth is visible: excess NO2 rose from 2019 to 2025 at {parks_higher} of the "
                              "{of} nickel parks.",
                   "plain": "Since 2019 the NO2 over the nickel parks has risen as their coal plants were built, and "
                            "satellites see it."},
        "fails": {"verdict": "Excess NO2 rose at only {parks_higher} of the {of} nickel parks from 2019 to 2025. The study "
                             "does not claim to measure captive coal growth from space.",
                  "plain": "Satellites do not show the NO2 over the nickel parks rising clearly enough to measure their "
                           "coal from space."},
        "inconclusive": {"verdict": "Excess NO2 rose at {parks_higher} of {of} nickel parks; {parks_missing} lack enough "
                                    "clear months in 2019 or 2025 to settle it.",
                         "plain": "Clouds left too few clear months at some nickel parks to settle whether NO2 rose."},
    },
    "G-T5": {
        "passes": {"verdict": "A known cut is visible: Suralaya's excess NO2 in September 2023 was {drop_pct} below the "
                              "same month a year before and after.",
                   "plain": "When Suralaya's output was cut during Jakarta's smog in 2023, the NO2 over it fell, and "
                            "satellites saw it."},
        "fails": {"verdict": "Suralaya's 2023 output cut does not show in monthly NO2: its excess changed by {change_signed} "
                             "against the Septembers around it, where a fall of 15% was needed. Changes at one plant "
                             "lasting under a month are out of reach.",
                  "plain": "A cut at one plant lasting a few weeks does not show in monthly satellite data, so the "
                           "pages do not read single months at single plants."},
        "inconclusive": {"verdict": "Clouds left one of the three Septembers without data at Suralaya, so the 2023 cut "
                                    "cannot be tested.",
                         "plain": "Clouds hid Suralaya in one of the months needed, so the 2023 cut cannot be checked."},
    },
    "G-T6": {
        "passes": {"verdict": "Night lights follow electricity: across provinces, rank correlation at least 0.85 in every "
                              "year from 2015 to 2024, and {growth_rho} for growth.",
                   "plain": "Provinces that use more electricity are brighter at night, and those whose use grew most "
                            "grew brighter."},
        "fails": {"verdict": "Night lights do not follow electricity closely enough (weakest year {weakest_level}, growth "
                             "{growth_rho}). They are not used to stand in for electricity use.",
                  "plain": "Brightness at night does not follow electricity use closely enough to stand in for it."},
    },
    "G-T7": {
        "passes": {"verdict": "Solar farms are found: TZ-SAM has a polygon within 1 km of {found} of {known} known solar "
                              "farms of 5 MW or more.",
                   "plain": "The satellite map of solar farms finds most of the known ones."},
        "fails": {"verdict": "TZ-SAM finds only {found} of {known} known solar farms of 5 MW or more, short of 70%. "
                             "Satellite solar maps are not used to count Indonesia's solar.",
                  "plain": "The satellite map of solar farms misses too many known ones to count Indonesia's solar."},
        "inconclusive": {"verdict": "Fewer than five known solar farms of 5 MW or more ({known}), too few to test.",
                         "plain": "Too few known solar farms to test the satellite map."},
    },
    "G-T8": {
        "passes": {"verdict": "The ranking survives other weights: rank correlation at least 0.80 with every alternative "
                              "(weakest {weakest_rho}).",
                   "plain": "The order of provinces barely changes when the parts are weighed differently, so one "
                            "overall ranking is shown."},
        "fails": {"verdict": "The ranking depends on the weights (weakest alternative: {weakest_rho}). The pages show the "
                             "three pillars and no single ranking.",
                  "plain": "The order of provinces changes too much with how the parts are weighed, so no single "
                           "ranking is shown, only the three parts."},
    },
}


def fill(gid: str, outcome: str, numbers: dict, which: str = "verdict") -> str:
    """The fixed sentence for a check's outcome, with its numbers formatted for reading."""
    t = WORDING[gid][outcome][which]
    return t.format_map(_Fmt(numbers))


class _Fmt(dict):
    """Formats numbers for reading: shares as percentages, correlations to two decimals; a missing key reads '-'."""

    def __missing__(self, k):
        return "-"

    def __getitem__(self, k):
        if k.endswith("_signed"):          # a signed percentage change: -4% is a fall, +4% a rise
            v = dict.get(self, k[:-7])
            return "-" if v is None else f"{v * 100:+.0f}%".replace("-", "\u2212")
        if k.endswith("_pct"):
            v = dict.get(self, k[:-4])
            return "-" if v is None else f"{v * 100:.0f}%"
        v = dict.get(self, k, None)
        if v is None:
            return "-"
        if isinstance(v, float):
            return f"{v:.2f}"
        return str(v)
