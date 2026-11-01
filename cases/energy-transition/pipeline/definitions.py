"""How the plan's words are computed, where the plan leaves a choice.

Every entry was written before the check or index value it affects was computed, and carries the UTC
time it was written. None changes a threshold in config.GATES. A later change is a dated amendment
appended to AMENDMENTS, never an edit of an entry here.
"""

from __future__ import annotations

PREREG_COMMITS = ("3c5748e", "87e2f0f")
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
    {"id": "D13", "when": "2026-10-08T23:06Z", "affects": ["A1", "A2", "A3", "B1", "B2", "D-2"],
     "text": "Plant types in ESDM's tables. Renewable: hydro (PLTA, PLTM, PLTMH), wind (PLTB), bioenergy (PLT Bio), "
             "geothermal (PLTP) and solar (PLTS). Coal: coal steam (PLTU/MT) and gasified coal (PLTGB). Gas, diesel "
             "and 'other' (PLT Lain) are neither. The renewable share (A2) is renewable over all installed capacity."},
    {"id": "D14", "when": "2026-10-08T23:06Z", "affects": ["B3", "index", "G-T8"],
     "text": "B3 (change in excess NO2 over a province's sources) enters the fossil-burning pillar only if G-T1 and "
             "G-T2 both pass. It is the sum, over the province's sources with both years usable (D4), of 2025 excess "
             "minus 2019 excess; a province with no such source scores zero change. The index is computed after "
             "checks G-T1 to G-T7 and before G-T8, which tests it."},
    {"id": "D15", "when": "2026-10-08T23:37Z", "affects": ["B1", "B2", "A2", "D-2"],
     "text": "The 2019 statistics book splits steam plants finer than 2024's. Its PLTU M/G (steam units fired by oil "
             "or gas) count as gas, not coal: the 2024 book's coal class does not hold them (PLN's East Java coal is "
             "2,790 MW in both editions, so Gresik's oil- and gas-fired steam units are outside it). This moves "
             "2,060 MW out of 2019 coal. Decided from the two books' tables, before any index value was computed."},
    {"id": "D16", "when": "2026-10-09T01:38Z", "affects": ["G-T7"],
     "text": "Known solar farms for G-T7. Features of ESDM's power-plant layer whose type is exactly PLTS (PLTSa is "
             "waste-to-energy) with recorded capacity of 5 MW or more. Two records are read as kilowatts written as "
             "megawatts and left out: PLTS Gili Air (recorded 160) and PLTS Gili Meno (recorded 60), built in 2011 on "
             "islands of under 2 square kilometres, which could not hold plants of that size. The layer's data date "
             "from December 2021, so every plant in it was built by the end of 2023. The layer of plants under 10 MW "
             "records no capacity and adds no plant not already listed. Cirata is added as amendment A3 says. Read "
             "from the layer before any TZ-SAM polygon was loaded."},
    {"id": "D17", "when": "2026-10-09T01:43Z", "affects": ["mines layer (descriptive; no check or index uses it)"],
     "text": "Mines: Xu et al.'s version 3 polygons in Indonesia. Each is assigned to the province holding its "
             "representative point, and takes the commodity of the ESDM permit area (WIUP) it overlaps most by area "
             "(coal for 'batubara', nickel for 'nikel', else other; 'no permit area' when it overlaps none). Yearly "
             "disturbance and reclamation areas are the version 3 table's period totals (1985-1990, 1991-1995, "
             "1996-2000, then each year 2001-2022), summed by province, commodity and period."},
]

AMENDMENTS: list[dict] = [
    {"id": "A1", "when": "2026-10-08T23:03Z", "replaces": "D6", "affects": ["G-T6"],
     "text": "D6 assumed a monthly ledger from 2015; the night-lights case's monthly ledger starts in January 2018 "
             "(NOAA-20 only). Annual values therefore come from the annual composites in its flare table: NASA Black "
             "Marble VNP46A4 (S-NPP) for 2012-2017 and VJ146A4 (NOAA-20) for 2018-2025, each regency's sum of lights "
             "times (1 - its flare share in 3 km buffers). The satellite changes in 2018, so 2015-to-2024 growth "
             "crosses it; a uniform difference between the sensors would not change the ranks G-T6 compares. Written "
             "after reading the ledger's columns and dates, before any lights value was computed or compared."},
    {"id": "A2", "when": "2026-10-08T23:06Z", "replaces": "D10 (its count only)", "affects": ["G-T8"],
     "text": "D10 says 'six alternatives in all'; the alternatives it lists, (a) one, (b) three and (c) one, are five. "
             "The method is unchanged; the check needs rho of at least 0.80 for each of the five."},
    {"id": "A3", "when": "2026-10-08T23:06Z", "replaces": "D8 (Cirata's location only)", "affects": ["G-T7"],
     "text": "D8 takes Cirata's location from Climate TRACE or GEM's summary. Climate TRACE lists no Indonesian solar "
             "plant and GEM's summary has no coordinates. Cirata's location is the centre of OpenStreetMap's feature "
             "for the Cirata floating solar plant (ODbL); if OpenStreetMap has none, Cirata is left out of the list "
             "and the pages say so. Written before any TZ-SAM polygon was read."},
    {"id": "A4", "when": "2026-10-08T23:37Z", "replaces": "D12 (its sentence on ratios)", "affects": ["C1"],
     "text": "D12 says ratios cannot be recombined without household counts. ESDM's electrification table prints "
             "households (by PLN, by others, and all), so a parent province with provinces carved out of it in 2022 "
             "gets the household-weighted ratio over itself and them: 100 x electrified households / all households."},
    {"id": "A5", "when": "2026-10-09T01:37Z", "replaces": "D9 (its population source)", "affects": ["A1", "A3", "B1", "B2", "C2"],
     "text": "D9 names BPS var 1975 for population; it holds the national total only (10 rows). No BPS series on the "
             "API gives provinces for 2024. Every per-person figure divides by BPS var 2781, population by province "
             "for 2025 (both sexes), the only year after 2020 the API gives by province. The figures divided are for "
             "2024; a year's population growth, about 1%, differs little between provinces and barely moves ranks. "
             "Written after the BPS tables loaded, before any per-person figure was computed."},
    {"id": "A6", "when": "2026-10-09T01:56Z", "replaces": "D6 (how a regency is placed in a province)", "affects": ["G-T6"],
     "text": "D6 places each regency in the province whose ADM1 polygon holds its representative point. Kepulauan "
             "Seribu, Jakarta's islands, falls outside every ADM1 polygon and nearest to Banten, which is wrong. A "
             "regency's province is instead the first two digits of its BPS code in the night-lights case's own "
             "crosswalk (geoBoundaries shapeID to BPS code, 519 regencies). Written after a run of the lights layer "
             "stopped on that regency, before any lights value was compared with anything."},
    {"id": "A7", "when": "2026-10-09T01:56Z", "replaces": "nothing (adds to A6)", "affects": ["G-T6"],
     "text": "The crosswalk lists five geoBoundaries units with no BPS code: lakes, reservoirs and a forest area "
             "(Danau, Danau Toba, Hutan, Waduk Cirata, Wadung Kedungombo). They are not regencies and belong to no "
             "province in BPS's tables; their light is left out. The layer records their share of national light "
             "for every year beside it."},
    {"id": "A8", "when": "2026-10-09T03:42Z", "replaces": "nothing (records a change made at 2026-10-09T01:52Z)", "affects": ["G-T7"],
     "text": "A3's first implementation averaged the centres of every OpenStreetMap feature named Cirata: the floating "
             "solar plant, a separate 1 MW array and the 1,008 MW hydro dam. It was corrected to the floating plant's "
             "feature alone (the solar feature with the largest stated output), as A3 says, before the first freeze and "
             "before any check ran (commit ec7c8b0). Recorded here after an independent review noticed it was not."},
    {"id": "A9", "when": "2026-10-09T03:42Z", "replaces": "D-2's computation (descriptive.py), not its question", "affects": ["D-2"],
     "text": "The plan registered D-2 as the three published renewable shares, 'with what each counts and how much of the "
             "gap each difference explains'. The first implementation compared capacity shares by owner, which does not "
             "explain the published figures: they are shares of generation. D-2 now rebuilds them from ESDM's handbook "
             "(HEESI 2025) generation tables: on-grid generation alone, then with off-grid generation added, then the "
             "2025 base that includes plants for own use and private utilities. The capacity shares by owner are kept "
             "beside it as context. D-2 decides nothing. Written after an independent review, after the results."},
]
