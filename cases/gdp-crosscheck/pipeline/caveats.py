"""The honest explanations for each check, written BEFORE any check has run.

The wording rule in config.py says a "disagrees" outcome is shown with the honest reasons that
could explain it listed first. Those reasons are written here, per check, before the checks are
run and while nobody knows which way any of them will come out, so that the list cannot be
tailored to a result. They are frozen with the code (freeze.py fingerprints this file).

Each entry has:
  measures      what the independent measure is, in one sentence
  not_covered   the part of the official sector the measure does not see
  explanations  reasons the measure and the official figure could part company that say nothing
                about whether the official figure is right: method changes, coverage, breaks on
                the indicator's side, the indicator's own noise
  agreement_limits  what an "agrees" outcome would NOT show

Nothing here says an official figure is wrong, and no page may say so either.
"""

from __future__ import annotations

CAVEATS = {
    "G-G1": {
        "measures": "BPS's production index for large and medium manufacturing firms (20 or more workers), "
                    "all industries, 2010 = 100.",
        "not_covered": "Small and micro firms, which the official sector includes. The index's total row also "
                       "includes coal and refined petroleum products, which the official non-oil-and-gas sector leaves out.",
        "explanations": [
            "The index measures gross output; the official figure measures value added. When firms buy a larger "
            "or smaller share of their inputs, the two grow at different rates without either being wrong.",
            "The index weights industries as they were in 2010. Industries that grew fast since then, such as "
            "nickel processing, count for less in the index than they do in today's economy.",
            "Small and micro firms are outside the index and inside the official figure.",
            "The industry classification moved to KBLI 2020 during the period, which re-sorts firms between "
            "industries.",
            "The index is built from a sample of firms, which changes over time and carries its own sampling noise.",
        ],
        "agreement_limits": "Agreement shows the official figure moves with factory output as it used to; it does "
                            "not check the level of manufacturing output, and both could share a common source.",
    },
    "G-G2": {
        "measures": "Tonnes of cargo loaded and unloaded by inter-island shipping at five main ports: Belawan, "
                    "Tanjung Priok, Tanjung Perak, Balikpapan and Makassar.",
        "not_covered": "Every other port and special terminal (most coal and nickel ore moves through these), "
                       "passenger shipping, and what shipping firms earn per tonne carried.",
        "explanations": [
            "BPS notes that from 2022 the port series was adjusted for ports added to or removed from coverage "
            "as Pelindo, the state port operator, was reorganised. That is a break on the indicator's side at the "
            "start of the test period.",
            "Five ports are a small and changing share of Indonesia's shipping. Cargo can move to other ports "
            "without sea transport as a whole changing.",
            "Tonnes handled are not value added: longer routes, higher freight rates or more passengers raise "
            "sea transport's value added without more tonnes at these ports.",
            "Bulk commodities (coal, nickel ore, palm oil) move largely through terminals outside the five ports.",
        ],
        "agreement_limits": "Agreement shows sea transport moves with cargo at five ports as it used to; it says "
                            "nothing about the rest of transport.",
    },
    "G-G3": {
        "measures": "Electricity distributed to customers, in gigawatt-hours, summed over provinces.",
        "not_covered": "Gas supply and ice production, which the official sector also contains, and power that "
                       "industrial estates and smelters generate for their own use.",
        "explanations": [
            "Smelters and industrial parks increasingly run their own power plants. Their output may enter the "
            "official sector's value added in ways the distribution figure does not follow.",
            "The official sector includes gas supply, which can grow at a different rate from electricity.",
            "Value added per gigawatt-hour changes when fuel costs change, for example between coal and gas.",
            "Annual data give only a few test years, so one unusual year moves the average a long way.",
            "The indicator table has no 2016 figure, so growth for 2016 and 2017 cannot be computed.",
        ],
        "agreement_limits": "Agreement shows the official figure moves with electricity sold; it does not check "
                            "any other sector.",
    },
    "G-G4": {
        "measures": "Coal production in tonnes, and nickel ore production in tonnes, from the mining statistics "
                    "BPS republishes.",
        "not_covered": "For metal ores: copper, gold, bauxite and tin, which the official sector includes and nickel "
                       "ore tonnage does not measure. For coal: differences in coal quality and in the cost of "
                       "digging it.",
        "explanations": [
            "Metal-ore value added includes copper and gold. Large changes at single mines, such as the move to "
            "underground mining at Grasberg, move the sector without changing nickel ore tonnes.",
            "Nickel ore tonnes do not measure ore grade. More ore of lower grade raises tonnes faster than value.",
            "Coal tonnes do not measure calorific value. A shift towards lower-grade coal raises tonnes faster than "
            "the value of what is mined.",
            "The latest year of mining output is provisional.",
            "Nickel ore tonnage starts in 2013 and the table has no 2016, so the metal-ore relation is fitted on "
            "few years.",
        ],
        "agreement_limits": "Agreement shows the official mining figures move with tonnes mined; it does not check "
                            "mining prices or other minerals.",
    },
    "G-G5": {
        "measures": "Each year, whether provinces whose electricity use grew faster also had faster official GDP "
                    "growth: a rank correlation across provinces.",
        "not_covered": "Everything in a province's economy that does not use more electricity as it grows: most "
                       "services, farming, mining that runs on its own power.",
        "explanations": [
            "Electricity growth ranks provinces by how their power use changed, which is only one part of how "
            "their economy changed.",
            "A province with a new smelter or plant on its own power can grow fast without buying more "
            "electricity from the grid.",
            "Provincial growth rates are close together in most years, so small differences reorder the ranking.",
            "Province boundaries changed during the period; the provinces affected are left out, which removes "
            "some of the fastest-changing places.",
        ],
        "agreement_limits": "Agreement shows the official figures rank provinces roughly as electricity use does; "
                            "it does not check any province's level of growth.",
    },
    "G-G6": {
        "measures": "Household spending per person from the national household survey (Susenas, March round), "
                    "against household consumption in each province's official accounts. Both are in current rupiah.",
        "not_covered": "The survey under-records spending by the richest households, who are hard to reach and "
                       "under-report. It measures March, not the whole year.",
        "explanations": [
            "The gap includes population growth, which differs between provinces and over time.",
            "The survey is known to capture less of the spending of rich households than the national accounts do, "
            "and that shortfall can widen as incomes at the top grow faster.",
            "The national accounts include things the survey does not ask about in the same way, such as the "
            "imputed rent of owner-occupied homes.",
            "The survey is a March snapshot; the accounts cover the whole year.",
            "Province boundaries changed during the period; the provinces affected are left out or enter later.",
        ],
        "agreement_limits": "Agreement shows the gap between the two sources stayed in its usual range; it does not "
                            "show that either measures the level of spending correctly.",
    },
    "G-G7": {
        "measures": "What Indonesia's trading partners record as imports from Indonesia, divided by what "
                    "Indonesia records as exports, both from UN Comtrade.",
        "not_covered": "This is a check on trade records, not on GDP directly. Services trade is not included.",
        "explanations": [
            "Partners value imports including freight and insurance; Indonesia values exports without them. When "
            "freight costs change, as they did after 2020, the ratio moves.",
            "Goods shipped at the end of one year arrive in the next, so the two sides count them in different years.",
            "Goods routed through a third country, such as Singapore, can be recorded against that country rather "
            "than Indonesia.",
            "Commodity prices move between the export and import dates, which matters for coal and nickel.",
            "Partners report late. The latest years are incomplete, so the ratio is computed on the partners that "
            "reported every year.",
        ],
        "agreement_limits": "Agreement shows the two sides of the trade record kept their usual relation; it does "
                            "not check any other part of GDP.",
    },
    "G-G8": {
        "measures": "Whether official growth became much steadier relative to its evidence after 2014: the ratio of "
                    "the spread of official growth to the spread of the indicator's growth.",
        "not_covered": "Only manufacturing and sea transport, the two quarterly pairs.",
        "explanations": [
            "An indicator built from one survey or five ports is noisier than an aggregate like GDP, so a ratio "
            "below one is expected; only a large fall in it is read.",
            "An indicator can become noisier on its own, for example through a break in its coverage, which lowers "
            "the ratio without the official figure changing.",
            "A calmer economy lowers both spreads; the ratio changes only if they fall at different rates.",
        ],
        "agreement_limits": "Agreement shows official growth did not become much steadier than its evidence; it "
                            "does not show the level of growth is right.",
    },
}

# What no check here can tell. Written once, shown on every page.
CANNOT_TELL = [
    "Services have no independent measure in these checks: trade, finance, government, education, health, "
    "information, property and business services.",
    "Farming, construction and oil and gas have no independent measure here either.",
    "The checks compare how growth moves, not how large the economy is.",
    "An indicator and an official figure can share a source; agreement then shows consistency, not independence.",
]

# Sectors each check's independent measure is paired with, by the BPS item codes in var 65/104
# (so the share of the economy the checks touch can be computed from the official table itself).
COVERED_ITEMS = {
    "G-G1": ["Industri Pengolahan Non Migas"],
    "G-G2": ["3. Angkutan Laut"],
    "G-G3": ["D. Pengadaan Listrik dan Gas"],
    "G-G4": ["2. Pertambangan Batubara dan Lignit", "3. Pertambangan Bijih Logam"],
}
# Service sections of the official table (G to U), used for the "about half" statement.
SERVICE_SECTIONS = ["G.", "H.", "I.", "J.", "K.", "L.", "M,N.", "O.", "P.", "Q.", "R,S,T,U."]
