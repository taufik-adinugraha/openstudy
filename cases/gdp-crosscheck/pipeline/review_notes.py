"""Everything written AFTER the first results were published, kept apart from what was fixed before.

The first build (checks run 2026-09-25 ~15:10 UTC, pages the same evening) was reviewed by five
adversarial reviewers. Their findings and the orchestrator's decisions are applied here and in
checks.py; nothing in config.py (the pass marks) or caveats.py (the reasons written before any check
ran) is changed. Every text below is shown on the pages as written after the result was known.
Placeholders in braces are filled by export_web.py from the check records, never typed.
"""

from __future__ import annotations

REVIEWED = "2026-09-26"
FIRST_RESULT = "2026-09-25"

# ── notes written after the result was known ─────────────────────────────────────────────
POST_RESULT = {
    "G-G4": [
        "Indonesia banned exports of unprocessed nickel ore from January 2014, allowed some again from 2017 "
        "and banned them again from January 2020. {n_policy} of the {n_fitted} fitted years ({policy_years}) "
        "fall on those changes, and nickel ore tonnes moved sharply in each: {policy_growth}. That is a break "
        "in the ore series itself, not a change at a single mine.",
        "Since the 2020 ban, ore goes to smelters in Indonesia, and the value those smelters add is counted "
        "in manufacturing (basic metals), not in metal-ore mining.",
        "How ore is valued also changed once it could no longer be exported: domestic sales are priced "
        "against a government benchmark price.",
        "The sector also includes copper and gold from Grasberg, whose move to underground mining ran "
        "through the same years. Official metal-ore growth was {g_last_fit} in {y_last_fit}, then {g_after} "
        "in the two years after.",
    ],
    "G-G2": [
        "The official transport-and-storage series includes air, rail and road passenger transport, which "
        "fell and recovered with the pandemic; cargo at five ports cannot see passengers.",
    ],
}
POLICY_YEARS = (2014, 2018, 2019)   # ban from 2014; relaxed 2017-2019, with a rush before the 2020 ban

# ── statements the reviews asked for ─────────────────────────────────────────────────────
SHARED_SOURCE = {
    "checks": ["G-G1", "G-G3", "G-G4"],
    "text": ("BPS publishes most of this evidence too, from other surveys and records: its survey of large "
             "and medium factories, the state electricity company's sales data and the mining statistics. "
             "For manufacturing, electricity and mining, that is the kind of data national accountants use "
             "to estimate those sectors, so agreement there shows consistency more than independent "
             "confirmation."),
}

WEAK_WHY = {
    "r2": ("A weak test: in the fitted years the evidence explained almost none of the official figure's "
           "movement (R² {r2}), so the fitted line stays close to the fitted years' average."),
    "band_half_width": ("A weak test: the usual ranges are wide, from {min} to {max} points either side of "
                        "each province's usual gap (median {median})."),
    "floor_and_pairs": ("A weak test: it can only see official growth becoming at least twice as steady as its "
                        "evidence, and both pairs rest on indicators that barely tracked their sectors in the "
                        "fitted years."),
}

CANNOT_TELL_ADD = [
    "The checks that carry information end in {info_last}, so {after}–{latest} is covered only by weak checks.",
    "The checks use the official figures as BPS publishes them now, not as they were first released.",
    "Indicators that are often cited, such as bank credit, tax revenue, cement and vehicle sales, are not used.",
    "Some figures are provisional: official GDP for {prov_gdp}, and electricity and mining output for {prov_ind}.",
]

DISCLOSED_REPLACE = (
    "Before the rules were written, the author had read news reports of PLN's 2025 electricity sales and "
    "BPS's 2025 GDP growth. The electricity check compares electricity with the electricity sector, not "
    "with total GDP, and its data end in {elec_last}. The author had also read a report of tax revenue for "
    "January to August 2026, which no check uses."
)
DISCLOSED_KEEP = (0, 1, 4)     # indices of config.DISCLOSED shown as registered; 2 and 3 are replaced

DEPARTURES = [
    "The proposal planned one national index of all indicators. The registration replaced it with sector "
    "pairs, before any comparison, because a composite of factory output and port cargo cannot stand for "
    "services.",
    "The proposal said household spending would be compared after adjusting for prices. The registered "
    "check compares both in current prices.",
    "The proposal's first check said that if the index failed out of sample, it was not good enough to judge "
    "the official figures. That guard was not carried into the registration; the weak-test labels on the "
    "pages stand in for it and decide nothing.",
    "No check was registered for the 2022 change in the port series' coverage. A sensitivity leaving out "
    "2022 was added on review; it decides nothing.",
]

TIMELINE_TEXT = (
    "The official tables and the BPS indicator tables were loaded between {official_first} and "
    "{indicators_last} UTC and read for coverage only (labels, years, holes). The pass marks were committed "
    "at {prereg} UTC ({prereg_commit}). The household survey table (G-G6) and the partners' trade records "
    "(G-G7) finished loading after that, at {susenas} and {comtrade} UTC, and both loaders needed fixes "
    "first (the survey table arrived entity-escaped; the trade service stopped at 500 rows, about 28 "
    "reporters). Ship tracking finished at {portwatch}. No comparison was computed before the freeze at "
    "{freeze1} UTC; the checks ran at {run1} UTC. After review, Indonesia's exports by partner were loaded "
    "at {partners} UTC for one sensitivity, and the code and inputs were frozen again at {freeze2} UTC "
    "before the checks were re-run."
)

PLAIN_MINING = {
    "metal_ores": [
        "The metal-ore sector is not only nickel. It also includes copper and gold, most of it from one very "
        "large mine, Grasberg, whose output changed for its own reasons.",
        "Tonnes of ore do not say how rich the ore is. More ore of lower quality raises the tonnes faster "
        "than the value.",
        "The latest year of mining output is provisional.",
        "Nickel ore tonnes start in 2013 and the table has no 2016, so the relation was fitted on only "
        "{n_fitted} years.",
    ],
    "coal": ("A note on coal: tonnes do not say how much energy the coal holds. A shift towards lower-grade "
             "coal raises the tonnes faster than the value of what is mined."),
}

REVISIONS = [
    "The trade check (G-G7) is read as registered: all partners' recorded imports over Indonesia's exports. "
    "The first published build used a fixed set of partners as the status. That departure turned the "
    "registered outcome, disagrees, into inconclusive, so it is reverted. The fixed set of partners, now against "
    "Indonesia's exports to the same partners, and a reading on complete-reporting years only are shown "
    "beside it and decide nothing.",
    "Sensitivities that decide nothing were added: the fitted line's own uncertainty (manufacturing, sea "
    "transport, electricity, mining), an ordinary t test and the normal p (the same four), leaving out 2022 "
    "for sea transport, and two readings of the trade check. Descriptors were added: training R², slope t, "
    "the number of years or quarters fitted and tested.",
    "The freeze is now enforced in code: the checks refuse to run unless the code and inputs match the latest "
    "freeze, every record carries that freeze's digest, and publishing refuses a record from any other "
    "freeze. The code and inputs were frozen again and every check re-run; all registered outcomes came out "
    "the same except the trade check.",
    "The headline, the outcome glosses and every direction in the text are now generated from the records.",
    "The load timeline is stated as it happened: the household survey and trade records finished loading "
    "after the pass marks were committed.",
    "Wording that suggested more than the checks show was removed, and limits the reviews found missing "
    "were added.",
]
