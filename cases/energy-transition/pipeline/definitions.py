"""How the plan's words are computed, where the plan leaves a choice.

Every entry was written before the check or index value it affects was computed, and carries the UTC
time it was written. None changes a threshold in config.GATES. A later change is a dated amendment
appended to AMENDMENTS, never an edit of an entry here.
"""

from __future__ import annotations

PREREG_COMMITS = ("24b225b", "e588bfb")
AUTHOR_LINE = "Analysis: Taufik Adi Nugraha (openstudy.id)"

DECISIONS = [
    {"id": "D1", "when": "2026-10-08T22:57Z", "affects": ["G-T1", "G-T2", "G-T3", "B3"],
     "text": "The source list. Coal-burning plants are Climate TRACE power assets in Indonesia whose asset type names "
             "coal (alone or with other fuels), with capacity of 300 MW or more. Plants closer than 15 km to each "
             "other (single linkage) are one source; its capacity is the sum of its coal-burning assets' capacity and "
             "its location their capacity-weighted centre. Each nickel park in config.NICKEL_PARKS is a source at "
             "CREA's coordinates; a plant cluster within 15 km of a park joins the park, adding its capacity."},
    {"id": "D2", "when": "2026-10-08T22:57Z", "affects": ["G-T1", "G-T2"],
     "text": "'Operating before 2023': at least one of the source's coal-burning assets has modelled output (activity "
             "above zero) for 2022 in Climate TRACE's API (year=2022). The API has no assets before 2021."},
    {"id": "D3", "when": "2026-10-08T22:57Z", "affects": ["G-T1", "G-T2", "G-T3", "G-T4", "G-T5", "B3"],
     "text": "NO2 at a source, each month: the largest TEMIS value among the 3x3 cells centred on the cell that holds "
             "the source. The ring: the median of cells whose centres lie 60-100 km (great circle) from the source. "
             "A month counts only when the source block has a value and the ring has at least 10 valid cells. "
             "Excess = source minus ring; excess ratio = mean source / mean ring over the months that count."},
    {"id": "D4", "when": "2026-10-08T22:57Z", "affects": ["G-T4", "B3"],
     "text": "A year's excess at a source is the mean over its months that count; a year needs at least 6 such months "
             "to be used. 'Higher in 2025 than in 2019' compares these two annual means."},
    {"id": "D5", "when": "2026-10-08T22:57Z", "affects": ["G-T3"],
     "text": "Matching with CREA: each CREA hotspot is matched to our nearest source within 20 km, one to one (a "
             "source matched once, to its nearest hotspot). Our value is the mean excess over every month that counts "
             "from May 2018 to December 2025. As a sensitivity that decides nothing, our excess is also computed at "
             "all 29 of CREA's own coordinates."},
    {"id": "D6", "when": "2026-10-08T22:57Z", "affects": ["G-T6"],
     "text": "Night lights by province and year: each regency in the night-lights case's ledger is assigned to the "
             "province whose geoBoundaries ADM1 polygon holds its representative point. A regency's annual value is the "
             "mean of its monthly sums of lights over the months its ledger has; gas-flare light is removed with the "
             "night-lights case's own per-regency, per-year flare share (3 km buffers). Provinces sum their regencies."},
    {"id": "D7", "when": "2026-10-08T22:57Z", "affects": ["G-T6"],
     "text": "Growth for G-T6 is the change in the natural logarithm from 2015 to 2024, for both series. The years "
             "checked for levels are every year 2015-2024 for which BPS var 859 has provincial values."},
    {"id": "D8", "when": "2026-10-08T22:57Z", "affects": ["G-T7"],
     "text": "Known solar plants: ESDM geoportal features typed as solar (PLTS) with capacity of 5 MW or more, from the "
             "power-plant layer and the layer of plants under 10 MW, plus Cirata floating solar at the location "
             "Climate TRACE or GEM's summary gives; points within 1 km of each other are one plant. A plant is found "
             "when any TZ-SAM analysis polygon's centre lies within 1 km of it."},
    {"id": "D9", "when": "2026-10-08T22:57Z", "affects": ["index", "G-T8"],
     "text": "Index. Each indicator is computed for the 34 provinces, capped at its 5th and 95th percentiles, then "
             "scaled to 0-100 (min to max). A pillar is the mean of its indicators; an indicator missing for a province "
             "is left out of that province's mean, and the count is shown. Per-person figures use BPS var 1975 "
             "(mid-year population) for the same year. Overall = mean of A, C and 100 - B."},
    {"id": "D10", "when": "2026-10-08T22:57Z", "affects": ["G-T8"],
     "text": "Alternatives for G-T8: (a) pillar weights from the first principal component of the three pillar scores "
             "(absolute loadings, normalised to sum to 1); (b) each pillar left out in turn (three rankings); (c) each "
             "indicator turned into its rank among the 34 (scaled 0-100) in place of capped min-max scaling. Six "
             "alternatives in all; the check needs rho of at least 0.80 for each."},
    {"id": "D11", "when": "2026-10-08T22:57Z", "affects": ["B4"],
     "text": "Flaring: each World Bank flare site is assigned to the province whose ADM1 polygon holds it, or, offshore, "
             "to the nearest province polygon. B4 is the province's total flared volume in the latest year."},
    {"id": "D12", "when": "2026-10-08T22:57Z", "affects": ["all"],
     "text": "Provinces: the 34 that BPS's API lists. ESDM rows for the four Papua provinces created in 2022 are added "
             "into Papua Barat (Papua Barat Daya) and Papua (Papua Selatan, Papua Tengah, Papua Pegunungan). Ratios "
             "(electrification) cannot be recombined without household counts; the parent's own row is used."},
]

AMENDMENTS: list[dict] = [
    {"id": "A1", "when": "2026-10-08T23:03Z", "replaces": "D6", "affects": ["G-T6"],
     "text": "D6 assumed a monthly ledger from 2015; the night-lights case's monthly ledger starts in January 2018 "
             "(NOAA-20 only). Annual values therefore come from the annual composites in its flare table: NASA Black "
             "Marble VNP46A4 (S-NPP) for 2012-2017 and VJ146A4 (NOAA-20) for 2018-2025, each regency's sum of lights "
             "times (1 - its flare share in 3 km buffers). The satellite changes in 2018, so 2015-to-2024 growth "
             "crosses it; a uniform difference between the sensors would not change the ranks G-T6 compares. Written "
             "after reading the ledger's columns and dates, before any lights value was computed or compared."},
]
