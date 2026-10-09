"""The fixed wording of every verdict, written before any check ran (plan, section 5).

The pages show these sentences as they are. Plain pages use `plain` (no check codes, no statistics names);
the dashboard and the technical article use `verdict`. Numbers are filled in from the check records by the
exporter; the words around them do not change after a result is known.
"""

from __future__ import annotations

OUTCOME_WORDS = {"passes": "Passes", "fails": "Fails", "inconclusive": "Inconclusive", "not_testable": "Not testable"}

WORDING = {
    "R-1": {
        "passes": {"verdict": "The free census books add up: in all {n_tables} tables read, regencies sum to their "
                              "provinces and provinces to the national total, within 0.5%.",
                   "plain": "The free village-census books add up: every table read matches BPS's own totals."},
        "fails": {"verdict": "{n_failed} of {n_tables} tables do not add up to BPS's printed totals within 0.5%; each is "
                             "left out where it does not add up: for the provinces whose books disagree with the "
                             "national book, or everywhere if the provinces do not add up to the national total.",
                  "plain": "Some tables in the free census books do not match BPS's own totals, so they are left out "
                           "where they do not match."},
        "inconclusive": {"verdict": "Too few tables could be read ({n_tables} in the weakest wave) to check the books.",
                         "plain": "Too few tables could be read to check the census books against BPS's totals."},
    },
    "R-2": {
        "passes": {"verdict": "This index ranks regencies much as CELIOS's does: rank correlation {rho_2021} in 2021 "
                              "({n_2021} regencies) and {rho_2024} in 2024 ({n_2024}).",
                   "plain": "Built from open data, this index puts regencies in much the same order as CELIOS's index."},
        "fails": {"verdict": "This index and CELIOS's rank regencies differently: rank correlation {rho_2021} in 2021 and "
                             "{rho_2024} in 2024, where 0.50 was needed in both. Neither should be read as the other.",
                  "plain": "This index and CELIOS's put regencies in different orders, so one cannot stand in for the "
                           "other."},
        "not_testable": {"verdict": "Too few regencies could be matched to CELIOS's tables ({n_min}) to compare.",
                         "plain": "Too few regencies could be matched to CELIOS's tables to compare the two indices."},
    },
    "R-3": {
        "passes": {"verdict": "The ranking survives other weights: rank correlation at least {weakest_rho} with every "
                              "one of the {n_alternatives} alternatives.",
                   "plain": "Weighing the parts differently hardly changes the order of regencies, so one overall "
                            "score is shown."},
        "fails": {"verdict": "The ranking depends on the weights: rank correlation {weakest_rho} with the weakest "
                             "alternative ({weakest}), where 0.85 was needed. No overall score or ranking is shown.",
                  "plain": "The order of regencies changes too much with how the parts are weighed, so no single "
                           "ranking is shown, only the three parts."},
    },
    "R-4": {
        "passes": {"verdict": "Readiness is steady between waves: rank correlation {rho} between 2021 and 2024 "
                              "across {n} regencies.",
                   "plain": "Regencies keep much the same order from 2021 to 2024, so changes can be read."},
        "fails": {"verdict": "Readiness moves too much between waves (rank correlation {rho}, below 0.70) to track a "
                             "single regency's change; changes are shown for provinces and pillars only.",
                  "plain": "Regencies change order too much between 2021 and 2024 to follow any one regency's change."},
        "not_testable": {"verdict": "Too few regencies have both waves ({n}) to compare them.",
                         "plain": "Too few regencies have figures for both years to compare them."},
    },
    "R-5": {
        "passes": {"verdict": "Two village surveys agree: street lighting rank correlation {rho_lighting}, electricity "
                              "{rho_electricity}, across {n} regencies.",
                   "plain": "BPS's village census and the villages' own survey for the Village Ministry tell much the "
                            "same story about street lights and electricity."},
        "fails": {"verdict": "The two village surveys disagree (street lighting {rho_lighting}, electricity "
                             "{rho_electricity}). The village view shows each source as it reports itself.",
                  "plain": "BPS's village census and the villages' own survey disagree too much for one to stand in "
                           "for the other."},
        "not_testable": {"verdict": "Too few regencies qualify ({n}) to compare the two surveys.",
                         "plain": "Too few regencies could be compared across the two village surveys."},
    },
    "R-6": {
        "passes": {"verdict": "Readiness came before renewable use: rank correlation {rho} between 2021 readiness and "
                              "the share of villages using renewables in 2025, across {n} regencies.",
                   "plain": "Regencies that were more ready in 2021 had more villages using renewable energy by 2025."},
        "fails": {"verdict": "Readiness in 2021 does not predict renewable use in 2025 (rank correlation {rho}, below "
                             "0.30). Renewables in villages may follow the absence of the grid rather than readiness.",
                  "plain": "Regencies that were more ready in 2021 did not have more villages using renewables by "
                           "2025; village renewables may follow the lack of a grid instead."},
        "not_testable": {"verdict": "Too few regencies have both measures ({n}) to compare.",
                         "plain": "Too few regencies have both figures to compare readiness with renewable use."},
    },
}

RULES_OUT = {
    "R-1": "Tables that do not match BPS's totals are not used where they do not match.",
    "R-2": "The index is not presented as a copy or replacement of CELIOS's.",
    "R-3": "No single ranking of regencies is shown; the three parts are shown side by side.",
    "R-4": "No single regency's change from 2021 to 2024 is presented as meaningful.",
    "R-5": "The Village Ministry's survey is not used to stand in for BPS's census.",
    "R-6": "The index is not presented as predicting where villages take up renewables.",
}


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.2f}"
    return f"{v:,}" if isinstance(v, int) else str(v)


def fill(gid: str, outcome: str, numbers: dict, kind: str = "verdict") -> str:
    """The fixed sentence for this outcome, with the record's numbers put in."""
    text = WORDING[gid][outcome][kind]
    return text.format(**{k: _fmt(v) for k, v in numbers.items()})
