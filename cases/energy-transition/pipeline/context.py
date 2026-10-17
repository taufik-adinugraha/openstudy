"""Facts from outside the study, set beside its measurements on the plain page: where Indonesia's nickel goes, which
electric cars Indonesians bought, which of those cars have batteries with no nickel in them, where the stainless steel
is sold, and what an electric car does for the climate on Indonesia's coal-heavy grid; then the questions people ask about
the power side: PLN's plan, rooftop solar and the 2024 rule, nuclear, the neighbours (Ember's data, read from Our World in
Data at run time), and whether readiness scores show where clean energy comes (read from the readiness study's records,
cases/energy-readiness, which this case now carries). Each figure is
quoted from its source, with the link, here and nowhere else; the shares the page prints are worked out below from
the quoted figures, so the page types none (ops/gates typed). No check rests on them, and they are outside the freeze.

Battery chemistry is counted only where a source below says it, and only the 20 best-selling models are listed, so
the share of cars with nickel-free batteries is a floor: a brand's count covers its best-sellers alone, and models the
sources do not cover are counted as not checked, never as nickel.

Writes web/src/data/context.json.

    python3 pipeline/context.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "src" / "data" / "context.json"

SOURCES = [
    {"id": "crea-nickel", "name": "CREA (Moezbar and Hasan), Indonesia's nickel: Aimed at EVs but still parked in stainless "
     "steel, 16 April 2026", "url": "https://energyandcleanair.org/publication/indonesias-nickel-aimed-at-evs-but-still-parked-in-stainless-steel/",
     "what": "Where Indonesia's nickel went in 2025", "terms": "Cited"},
    {"id": "ev-sales", "name": "KatadataOTO, the 20 best-selling electric cars in Indonesia in 2025 by wholesales, 14 January "
     "2026, from Gaikindo's figures", "url": "https://auto.katadata.co.id/car/wholesales-20-best-selling-electric-cars-in-indonesia-2025-byd-dominates-22945",
     "what": "Electric cars sold in Indonesia in 2025 and 2024, and the 20 best-selling models of 2025", "terms": "Cited"},
    {"id": "byd-blade", "name": "CnEVPost, BYD's blade battery now used in all of its all-electric models, 19 July 2021",
     "url": "https://cnevpost.com/2021/07/19/byds-blade-battery-now-used-in-all-of-its-all-electric-models/",
     "what": "BYD's electric cars run on its Blade battery, a lithium iron phosphate (LFP) battery", "terms": "Cited"},
    {"id": "wuling-lfp", "name": "detikOto, Disinggung Gibran, ini mobil listrik pengguna baterai LFP, 22 January 2024",
     "url": "https://oto.detik.com/mobil-listrik/d-7153685/disinggung-gibran-ini-mobil-listrik-pengguna-baterai-lfp",
     "what": "Wuling's Air ev and BinguoEV run on LFP batteries", "terms": "Cited"},
    {"id": "denza-blade", "name": "DENZA Indonesia (renamed DANZA in Indonesia in 2026), D9 EV specifications, PT BYD Motor "
     "Indonesia, read 17 October 2026", "url": "https://www.danza.co.id/id/car-config-d9",
     "what": "The Denza D9, BYD's premium brand's car sold in Indonesia, runs on BYD's Blade battery, a lithium iron phosphate (LFP) "
     "battery: \"Battery type: BYD Blade (LFP) Battery\"", "terms": "Cited"},
    {"id": "iron-steel-exports", "name": "DPR research centre (Pusat Analisis Keparlemenan), Isu Sepekan, June 2023, quoting the "
     "investment minister", "url": "https://berkas.dpr.go.id/pusaka/files/isu_sepekan/Isu%20Sepekan---V-PUSLIT-Juni-2023-245.pdf",
     "what": "Indonesia's iron and steel exports (HS 72) before and after the nickel ore export ban; the same figures are in "
     "UN Comtrade's record of BPS's data", "terms": "Cited"},
    {"id": "lfp", "name": "Climate Home News (Joe Lo), Cobalt and nickel-free electric car batteries boom in “good news” "
     "for rainforests, 29 May 2025, citing the IEA", "url": "https://www.climatechangenews.com/2025/05/29/cobalt-and-nickel-free-evs-car-batteries-boom-in-good-news-for-rainforests/",
     "what": "LFP batteries hold no nickel or cobalt; nearly half of the world's electric cars had them in 2024", "terms": "Cited"},
    {"id": "icct", "name": "ICCT (Mera and Bieker), Comparison of the life-cycle greenhouse gas emissions of combustion engine "
     "and electric passenger cars and two-wheelers in Indonesia, September 2023",
     "url": "https://theicct.org/publication/comparison-life-cycle-ghg-emissions-combustion-engine-and-electric-pv-and-2w-indonesia-sept23/",
     "what": "Life-cycle greenhouse gas emissions of electric and petrol cars in Indonesia, on its grid", "terms": "Cited"},
    {"id": "smm-stainless", "name": "SMM, The Sideways Champion: Five Years of Rerouting Indonesia's Stainless Steel, 27 July 2026",
     "url": "https://news.metal.com/en/newscontent/104026584-smm-analysis-the-sideways-champion-five-years-of-rerouting-indonesias-stainless-steel",
     "what": "Indonesia's stainless steel exports and where they go", "terms": "Cited"},
    {"id": "ruptl", "name": "Enerdata, Indonesia aims to add 69.5 GW of new power capacity between 2025 and 2034, 28 May 2025 "
     "(PLN's electricity business plan, RUPTL 2025-2034)", "url": "https://www.enerdata.net/publications/daily-energy-news/indonesia-aims-add-695-gw-new-power-capacity-between-2025-and-2034.html",
     "what": "What PLN plans to build from 2025 to 2034", "terms": "Cited"},
    {"id": "rooftop", "name": "Kontan, Realisasi terpasang PLTS atap sebesar 538 MWp hingga Juli 2025, 3 September 2025, quoting ESDM",
     "url": "https://industri.kontan.co.id/news/realisasi-terpasang-plts-atap-sebesar-538-mwp-hingga-juli-2025",
     "what": "Rooftop solar installed, and the number of PLN customers with it", "terms": "Cited"},
    {"id": "rooftop-quota", "name": "Kompas, Kapasitas PLTS atap di Indonesia ditargetkan capai 1 GW tahun ini, 2 September 2025",
     "url": "https://lestari.kompas.com/read/2025/09/02/151320886/kapasitas-plts-atap-di-indonesia-ditargetkan-capai-1-gw-tahun-ini",
     "what": "The rooftop solar quota to 2028", "terms": "Cited"},
    {"id": "rooftop-queue", "name": "CNBC Indonesia, Pada antre, ESDM bakal tambah kuota PLTS atap tahun ini, 29 April 2025",
     "url": "https://www.cnbcindonesia.com/news/20250429153537-4-629673/pada-antre-esdm-bakal-tambah-kuota-plts-atap-tahun-ini",
     "what": "The ministry asks for a larger quota because customers are queuing", "terms": "Cited"},
    {"id": "permen-2-2024", "name": "Investortrust, ESDM terbitkan Permen baru tentang PLTS atap, ini poin krusialnya, 5 March 2024 "
     "(ESDM Regulation 2/2024)", "url": "https://investortrust.id/business/9417/esdm-terbitkan-permen-baru-tentang-plts-atap-ini-poin-krusialnya",
     "what": "Rooftop power sent to the grid no longer lowers the bill; new panels need a quota", "terms": "Cited"},
    {"id": "oversupply", "name": "Indonesia Business Post, PLN targets resolution to Indonesia's electricity oversupply, 16 November 2023",
     "url": "https://indonesiabusinesspost.com/risks-opportunities/pln-targets-resolution-to-indonesias-electricity-oversupply-paving-way-for-large-scale-new-renewable-energy-development/",
     "what": "PLN's oversupply and its take-or-pay contracts", "terms": "Cited"},
    {"id": "energywatch", "name": "Kontan, Revisi Permen PLTS atap dinilai bisa tekan beban negara, 29 February 2024, quoting Energy Watch",
     "url": "https://industri.kontan.co.id/news/revisi-permen-plts-atap-dinilai-bisa-tekan-beban-negara",
     "what": "The argument for the 2024 rule: oversupply, and what each extra gigawatt costs", "terms": "Cited"},
    {"id": "usgs-nickel", "name": "USGS, Mineral Commodity Summaries 2026: Nickel", "url": "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-nickel.pdf",
     "what": "Nickel mined by country, and reserves", "terms": "US government publication; public domain"},
    {"id": "nuclear-first", "name": "Antara, Indonesia targets first nuclear power plant by 2032-2034, 4 March 2026",
     "url": "https://mataram.antaranews.com/berita/538171/indonesia-targets-first-nuclear-power-plant-by-2032-2034",
     "what": "The first nuclear plant: when, how big and where", "terms": "Cited"},
    {"id": "nuclear-2060", "name": "CNBC Indonesia, Ambisi RI 2060 bisa punya 44 GW pembangkit nuklir, 3 March 2026",
     "url": "https://www.cnbcindonesia.com/news/20260303145941-4-715590/ambisi-ri-2060-bisa-punya-44-gw-pembangkit-nuklir",
     "what": "The national energy policy's nuclear target for 2060", "terms": "Cited"},
    {"id": "thorcon", "name": "Indonesia Business Post, Indonesia moves closer to 1st nuclear power plant, approved site in Bangka Belitung, 8 August 2025",
     "url": "https://indonesiabusinesspost.com/4948/energy-and-resources/indonesia-moves-closer-to-1st-nuclear-power-plant-approved-site-in-bangka-belitung",
     "what": "BAPETEN's approval of ThorCon's site evaluation on Kelasa Island", "terms": "Cited"},
    {"id": "owid-ember", "name": "Ember, Yearly Electricity Data, via Our World in Data (shares of electricity by source), read 16 October 2026",
     "url": "https://ourworldindata.org/electricity-mix", "what": "Each neighbour's electricity by source", "terms": "CC BY 4.0"},
    {"id": "readiness", "name": "openstudy.id, Ready for the Energy Transition? (the readiness study this case carries), technical article",
     "url": "/readiness/article/", "what": "Readiness scores for 501 regencies, and villages using renewable energy in 2025", "terms": "Ours"},
    {"id": "nasa-no2", "name": "NASA Goddard, OMI tropospheric NO2: frequently asked questions",
     "url": "https://so2.gsfc.nasa.gov/tropno2/FAQs.htm", "what": "Where nitrogen oxides come from", "terms": "US government publication; cited"},
    {"id": "noaa-no2", "name": "NOAA Science On a Sphere, Nitrogen Dioxide (dataset page)",
     "url": "https://sos.noaa.gov/catalog/datasets/32/", "what": "Why NO2 stays close to where it is made", "terms": "US government publication; cited"},
    {"id": "epa-no2", "name": "US Environmental Protection Agency, Basic information about NO2",
     "url": "https://www.epa.gov/no2-pollution/basic-information-about-no2",
     "what": "What breathing NO2 does to people", "terms": "US government publication; cited"},
    {"id": "nasa-co2", "name": "NASA Jet Propulsion Laboratory (Alan Buis), The Atmosphere: Getting a Handle on Carbon "
     "Dioxide, 9 October 2019", "url": "https://science.nasa.gov/earth/climate-change/greenhouse-gases/the-atmosphere-getting-a-handle-on-carbon-dioxide/",
     "what": "How long carbon dioxide stays in the air", "terms": "US government publication; cited"},
    {"id": "nasa-co", "name": "NASA Earth Observatory, Seasonal Carbon Monoxide Measurements, 20 May 2004",
     "url": "https://science.nasa.gov/earth/earth-observatory/seasonal-carbon-monoxide-measurements-4497/",
     "what": "Where carbon monoxide comes from and how long it lasts", "terms": "US government publication; cited"},
    {"id": "lange-nox", "name": "Lange, Richter and Burrows, Variability of nitrogen oxide emission fluxes and lifetimes "
     "estimated from Sentinel-5P TROPOMI observations, Atmospheric Chemistry and Physics 22, 2745–2767, 2022",
     "url": "https://doi.org/10.5194/acp-22-2745-2022", "what": "How long nitrogen oxides last in daylight",
     "terms": "CC BY 4.0; cited"},
    {"id": "esa-co2m", "name": "ESA, Full steam ahead for carbon dioxide monitoring mission, 23 May 2022, and ESA's CO2M "
     "mission page (read 17 October 2026)", "url": "https://sup.apex.esa.int/missions/co2m",
     "what": "Europe's satellites built to measure the carbon dioxide people release, and when they are due",
     "terms": "Cited"},
    {"id": "epa-so2", "name": "US Environmental Protection Agency, Sulfur Dioxide Basics",
     "url": "https://www.epa.gov/so2-pollution/sulfur-dioxide-basics",
     "what": "Where sulphur dioxide comes from: burning fuel in power plants, and getting metal out of ore",
     "terms": "US government publication; cited"},
    {"id": "usgs-volcgas", "name": "US Geological Survey, Volcanic gases can be harmful to health, vegetation and infrastructure",
     "url": "https://www.usgs.gov/programs/VHP/volcanic-gases-can-be-harmful-health-vegetation-and-infrastructure",
     "what": "Volcanoes give off sulphur dioxide, often without stopping", "terms": "US government publication; cited"},
]

# CREA's brief, in its own words.
NICKEL = {"year": 2025, "stainless_pct": 83, "battery_pct": 17, "source": "crea-nickel",
          "quote": "the vast majority (83%) of Indonesiaʼs nickel production was absorbed by the stainless steel sector "
                   "in 2025, with only 17% going to the EV battery supply chain"}

# Gaikindo's wholesales as KatadataOTO lists them: the year's total, the year before's, and the 20 best-selling models
# in the source's order (it lists the Jaecoo J5 EV after the Omoda E5 although it sold more; the order is kept).
EV_YEAR, EV_TOTAL, EV_TOTAL_BEFORE = 2025, 103915, 43188
EV_MODELS = [("BYD", "Atto 1", 22582), ("BYD", "M6", 10682), ("BYD", "Sealion 7", 8402), ("Denza", "D9", 7474),
             ("Chery", "J6", 6070), ("VinFast", "VF e34", 5974), ("Wuling", "BinguoEV", 4213), ("Wuling", "Air ev", 3894),
             ("VinFast", "VF 5", 3106), ("Aion", "V", 3087), ("BYD", "Atto 3", 2991), ("Wuling", "Cloud EV", 2312),
             ("Geely", "EX5", 2240), ("Aion", "Hyptec HT", 1914), ("VinFast", "VF 3", 1772), ("Wuling", "Darion EV", 1706),
             ("Chery", "Omoda E5", 1404), ("Jaecoo", "J5 EV", 1663), ("BYD", "Seal", 1195), ("Aion", "UT", 1087)]

# Nickel-free (LFP) batteries, only where a source says so: every BYD-brand electric car, the Denza D9 (BYD's premium
# brand, its Indonesian spec page names the Blade LFP battery), and two of Wuling's.
LFP_BRANDS = {"BYD": "byd-blade", "Denza": "denza-blade"}
LFP_MODELS = {("Wuling", "BinguoEV"): "wuling-lfp", ("Wuling", "Air ev"): "wuling-lfp"}

# LFP batteries in the world's electric cars, as the article reports the IEA's figures.
LFP_WORLD = {"year": 2024, "words": "nearly half", "source": "lfp",
             "quote": "Lithium iron phosphate batteries do not contain cobalt and nickel"}

# Electric cars and petrol cars over their whole life on Indonesia's grid, in the ICCT's words: cars sold in 2023, the
# grid as it is expected to change over their life (a Baseline and a Net-zero 2060 scenario), the battery's making included.
ICCT = {"year_sold": 2023, "lo_pct": 47, "hi_pct": 56, "renew_lo_pct": 85, "renew_hi_pct": 89, "grid_g_per_kwh": 737, "source": "icct",
        "quote": ["Current BEVs correspond to 47%–56% lower life-cycle GHG emissions than gasoline cars.",
                  "Once fully powered by renewable electricity, they would have 85%–89% lower emissions than gasoline vehicles."],
        # the same study's electric scooters (Gesits G1 against Honda Beat), sold in 2023, the same two grid futures
        "scooter_lo_pct": 26, "scooter_hi_pct": 35,
        "scooter_quote": "Today's electric scooters correspond to 26%–35% lower life-cycle GHG emissions than gasoline scooters."}

# What processing at home earned: Indonesia's iron and steel exports (HS 72: ferronickel, nickel pig iron, stainless and
# other steel) the year the ore ban was first relaxed and after it was in force, as the investment minister gave them.
# Nominal, gross export values: not value added, and not what stays in Indonesia.
EXPORTS = {"what": "iron and steel", "hs": "72", "first_year": 2017, "first_bn_usd": 3.3, "last_year": 2022, "last_bn_usd": 27.8,
           "source": "iron-steel-exports",
           "quote": "Ekspor besi dan baja yang sebelumnya hanya USD3,3 miliar pada 2017 menjadi USD27,8 miliar pada 2022."}

# Indonesia's stainless steel exports, as SMM counts them. The article gives 4.70 million tonnes beside China's 4.21 and,
# in an earlier section, 4.77; the figure set beside China's is used.
STAINLESS = {"year": 2025, "exports_mt": 4.70, "china_exports_mt": 4.21, "base_year": 2021, "to_china_pct_base": 52,
             "to_china_pct": 25, "to_india_mt": 0.8, "source": "smm-stainless",
             "quote": "exported 4.70 million mt in 2025 against China's 4.21 million"}

# Nickel mined in Indonesia and the world, and reserves, from the USGS's 2026 summary (2025 is the USGS's estimate).
USGS = {"year": 2025, "indonesia_t": 2600000, "world_t": 3900000, "indonesia_2024_t": 2310000, "world_2024_t": 3710000,
        "indonesia_reserves_t": 62000000, "world_reserves_t_more_than": 140000000, "source": "usgs-nickel",
        "quote": "Estimated global nickel mine production increased by 5% to an estimated 3.9 million tons in 2025. Production in "
                 "Indonesia increased by an estimated 13% as new operations continued to ramp up production."}

# PLN's plan for 2025-2034 as Enerdata reports it.
RUPTL = {"years": "2025–2034", "new_gw": 69.5, "clean_storage_pct": 76, "solar_gw": 17.1, "first_years": "2025–2030",
         "first_gw": 27.9, "first_renew_gw": 12.2, "first_storage_gw": 3, "first_gas_gw": 9.2, "first_coal_gw": 3.5, "source": "ruptl",
         "quote": "around 76% would come from renewables and storage systems"}

# Rooftop solar, the 2024 rule, the quota, the queue, and the oversupply given as the reason, each as its source says it.
ROOFTOP = {"as_of": "July 2025", "mwp": 538, "customers": 10882, "source": "rooftop",
           "quota_gw": 2, "quota_to": 2028, "quota_source": "rooftop-quota", "queue_year": 2025, "queue_source": "rooftop-queue",
           "rule": "ESDM Regulation 2/2024", "rule_year": 2024, "rule_source": "permen-2-2024",
           "rule_quote": "Nilai kelebihan energi listrik dari sistem PLTS Atap pelanggan ke jaringan pemegang IUPTLU tidak diperhitungkan"}
OVERSUPPLY = {"year": 2022, "gw": 6, "rp_trillion_per_gw": 3, "source": "oversupply", "argument_source": "energywatch",
              "argument": "aturan ini merupakan langkah mitigasi untuk mengatasi situasi oversupply",
              "quote": ["In 2022, the oversupply reached around 6 GW",
                        "The take-or-pay scheme in power purchase agreements results in financial strain for PLN when there is a surplus",
                        "costing approximately Rp 3 trillion for every excess 1 GW"]}

# Nuclear: the first plant, the 2060 target, and the project furthest along.
NUCLEAR = {"first_mw": 500, "first_from": 2032, "first_by": 2034, "where": "Sumatra and Kalimantan", "source": "nuclear-first",
           "target_gw": 44, "target_year": 2060, "power_gw": 35, "hydrogen_gw": 9, "hydrogen_from": 2045, "policy": "PP 40/2025",
           "target_source": "nuclear-2060", "thorcon_approved": "July 2025", "thorcon_source": "thorcon"}

# The neighbours, from Ember's data as Our World in Data serves it: share of electricity by source, in per cent.
NEIGHBOURS = {"IDN": "Indonesia", "MYS": "Malaysia", "VNM": "Vietnam", "THA": "Thailand", "PHL": "the Philippines", "OWID_WRL": "the world"}
OWID = "https://ourworldindata.org/grapher/{chart}.csv?v=1&csvType=full&useColumnShortNames=true&country=" + "~".join(NEIGHBOURS)
CHARTS = {"coal": "share-electricity-coal", "solar": "share-electricity-solar", "wind": "share-electricity-wind",
          "clean": "share-electricity-low-carbon"}

# Where NO2 comes from and why a satellite map of it points at its sources, in the words of the EPA, NASA and NOAA.
NO2_WHAT = {"quote": ["NO2 primarily gets in the air from the burning of fuel. NO2 forms from emissions from cars, trucks and buses, "
                      "power plants, and off-road equipment.",
                      "Nitrogen oxides (NOx = NO + NO2) are produced during combustion processes (e.g., from vehicles, power plants, and factories).",
                      "NO2 is a pollutant with a relatively short atmospheric lifetime, so it does not get transported far from its source. "
                      "Thus, these satellite images provide a direct indication of where NO2 sources are located."],
            "sources": ["epa-no2", "nasa-no2", "noaa-no2"]}

# Why this study watches nitrogen dioxide and not the other gases coal gives off, each point in its source's words.
GASES = {
    "co2": {"lasts": "between 300 and 1,000 years", "source": "nasa-co2",
            "quote": "Once it's added to the atmosphere, it hangs around, for a long time: between 300 to 1,000 years."},
    "co": {"lasts": "from a few weeks to several months", "source": "nasa-co",
           "quote": ["CO is created when carbon-based fuels, like fossil fuels or wood, don't burn completely or efficiently.",
                     "Carbon monoxide molecules can last from a few weeks to several months in the atmosphere",
                     "the high levels of CO are linked to widespread fire activity"]},
    "so2": {"sources": ["epa-so2", "usgs-volcgas"],
            "quote": ["The largest source of SO2 in the atmosphere is the burning of fossil fuels by power plants and other "
                      "industrial facilities.",
                      "Smaller sources of SO2 emissions include: industrial processes such as extracting metal from ore;",
                      "significant amounts of carbon dioxide, sulfur dioxide, hydrogen sulfide and hydrogen halides",
                      "gases can often escape continuously into the atmosphere from the soil, volcanic vents, fumaroles, and "
                      "hydrothermal systems."]},
    "nox": {"hours_lo": 2, "hours_hi": 8, "source": "lange-nox",
            "quote": ["a lifetime of several hours in the boundary layer during daytime",
                      "Typical lifetimes of NOx range from 2 to 8 h in polluted air masses."]},
    "co2m": {"first_launch": "late 2027", "source": "esa-co2m",
             "quote": ["Once launched, the CO2M will be the first mission to monitor anthropogenic carbon emissions.",
                       "A constellation of three satellites (CO2M-A, -B and -C) is planned, with the first launch scheduled "
                       "for late 2027."]},
}

# What NO2 does to people who breathe it, in the EPA's words.
NO2_HEALTH = {"source": "epa-no2", "quote": [
    "Breathing air with a high concentration of NO2 can irritate airways in the human respiratory system.",
    "Such exposures over short periods can aggravate respiratory diseases, particularly asthma",
    "Longer exposures to elevated concentrations of NO2 may contribute to the development of asthma"]}


def lfp_source(brand: str, model: str) -> str | None:
    return LFP_MODELS.get((brand, model)) or LFP_BRANDS.get(brand)


def neighbours() -> dict:
    """Each neighbour's shares for the first year compared and the latest year every one of them has."""
    import csv
    import io
    import urllib.request
    rows = {}
    for key, chart in CHARTS.items():
        req = urllib.request.Request(OWID.format(chart=chart), headers={"User-Agent": "openstudy.id context.py"})
        text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
        for r in csv.DictReader(io.StringIO(text)):
            if r["code"] not in NEIGHBOURS:
                continue
            col = [k for k in r if k not in ("entity", "code", "year")][0]
            if r[col] != "":
                rows.setdefault(r["code"], {}).setdefault(int(r["year"]), {})[key] = float(r[col])
    latest = min(max(y for y, v in rows[c].items() if len(v) == len(CHARTS)) for c in NEIGHBOURS)
    first = 2019
    out = {"first": first, "latest": latest, "source": "owid-ember", "countries": []}
    for code, name in NEIGHBOURS.items():
        a, b = rows[code][first], rows[code][latest]
        out["countries"].append({"code": code, "name": name, "first": a, "latest": b,
                                 "sun_wind_first": a["solar"] + a["wind"], "sun_wind_latest": b["solar"] + b["wind"]})
    return out


def readiness() -> dict:
    """The readiness study's findings, from its own records, for the question this case now answers for it."""
    base = OUT.parent.parent.parent.parent.parent / "energy-readiness" / "web" / "src" / "data"
    summ = json.loads((base / "summary.json").read_text())
    checks = {c["id"]: c for c in json.loads((base / "checks.json").read_text())}
    art = json.loads((base / "article.json").read_text())
    rules = {r["id"]: r for r in art.get("rules_registered", [])}
    r6 = rules.get("R-6", {}).get("threshold", {})
    num = summ["lead"]["numbers"]
    ren = summ["after"]["renewables_2025"]
    return {"regencies": num["regencies"], "scored": num["regencies_scored_2024"], "waves": [2021, 2024], "outcome_year": 2025,
            "r6_rho": num["r6_rho"], "r6_status": checks["R-6"]["status"], "r6_plain": checks["R-6"]["plain"], "r6_threshold": r6,
            "r3_status": checks["R-3"]["status"], "celios_rho": [num["r2_rho_2021"], num["r2_rho_2024"]],
            "villages_median": ren["median"], "regencies_none": ren["share_zero"], "regencies_n": ren["n"], "source": "readiness"}


def mix() -> dict:
    """Capacity by kind of power plant in ESDM's two books, summed over the provinces' rows (owner 'all'), so the page
    prints totals a record holds rather than sums it made itself."""
    cap = json.loads((OUT.parent / "layers.json").read_text())["capacity"]
    mw = {}
    for r in cap:
        if r["owner"] == "all":
            e = mw.setdefault(str(r["edition"]), {})
            e[r["plant_type"]] = e.get(r["plant_type"], 0) + (r["mw"] or 0)
    mw = {y: {k: round(v, 1) for k, v in e.items()} for y, e in mw.items()}
    return {"mw": mw, "total": {y: round(sum(e.values()), 1) for y, e in mw.items()}, "source": "esdm-stat"}


def air_rank() -> dict:
    """Which watched site had the most extra NO2 in the study's last full year, from its own record (sources.json)."""
    src = json.loads((OUT.parent / "sources.json").read_text())
    years = sorted({int(y) for s in src for y in (s.get("excess_by_year") or {})})
    y = years[-1]
    ranked = sorted((s for s in src if (s.get("excess_by_year") or {}).get(str(y)) is not None),
                    key=lambda s: -s["excess_by_year"][str(y)])
    return {"year": y, "top_id": ranked[0]["id"], "top_kind": ranked[0]["kind"], "n_sites": len(ranked), "others": len(ranked) - 1}


def policy() -> dict:
    """The conditions of the coal-plant rule's exception, read from the policy sentence the pages print (summary.json)."""
    text = json.loads((OUT.parent / "summary.json").read_text())["policy_context"]["text"]
    m = re.search(r"at least (\d+)% less within (\w+) years than Indonesia's coal plants did on average in (\d{4}), and close by (\d{4})", text)
    words = {"five": 5, "ten": 10, "fifteen": 15, "twenty": 20}
    return {"cut_pct": int(m.group(1)), "within_years": words.get(m.group(2), m.group(2)), "base_year": int(m.group(3)),
            "close_by": int(m.group(4)), "rule_since": re.search(r"which since (\w+ \d{4}) bans new coal", text).group(1),
            "ban_since": re.search(r"^Since (\w+ \d{4})", text).group(1)}


def access() -> dict:
    """Who has electricity: the province with the fewest households connected, and the gap in PLN's sales per person
    between the provinces that buy the most and the least, from the study's own record (provinces.json)."""
    pv = json.loads((OUT.parent / "provinces.json").read_text())
    lo = min(pv, key=lambda p: p["indicators"]["C1"])
    hi_k, lo_k = max(pv, key=lambda p: p["indicators"]["C2"]), min(pv, key=lambda p: p["indicators"]["C2"])
    return {"lowest_name": lo["name"], "lowest_pct": lo["indicators"]["C1"], "lowest_without_per_100": round(100 - lo["indicators"]["C1"]),
            "kwh_max_name": hi_k["name"], "kwh_max": hi_k["indicators"]["C2"], "kwh_min_name": lo_k["name"], "kwh_min": lo_k["indicators"]["C2"],
            "kwh_ratio": hi_k["indicators"]["C2"] / lo_k["indicators"]["C2"],
            "year": json.loads((OUT.parent / "summary.json").read_text())["capacity_year"], "source": "esdm-stat"}


def grid_coal() -> dict:
    """Coal's share of Indonesia's electricity, from the study's own record of Ember's figures (article.json), so the
    page and the article print the same number."""
    art = json.loads((OUT.parent / "article.json").read_text())
    for d in art.get("disclosed", []):
        m = re.search(r"Ember (\d{4}) shares \(coal ([\d.]+)%", d)
        if m:
            return {"year": int(m.group(1)), "coal_pct": float(m.group(2)), "source": "ember"}
    raise SystemExit("Ember's coal share is no longer in article.json")


def main() -> None:
    models = [{"brand": b, "model": m, "units": u, "lfp_source": lfp_source(b, m)} for b, m, u in EV_MODELS]
    assert sum(r["units"] for r in models) < EV_TOTAL, "the 20 best-sellers cannot outsell the whole market"
    lfp = [r for r in models if r["lfp_source"]]
    byd = [r for r in models if r["brand"] == "BYD"]
    denza = [r for r in models if r["brand"] == "Denza"]
    wuling_lfp = [r for r in lfp if r["brand"] == "Wuling"]
    best = max(models, key=lambda r: r["units"])
    n_lfp, n_byd, n_wuling = (sum(r["units"] for r in x) for x in (lfp, byd, wuling_lfp))
    out = {
        "nickel": NICKEL,
        "ev": {
            "year": EV_YEAR, "total": EV_TOTAL, "total_before": EV_TOTAL_BEFORE, "growth": EV_TOTAL / EV_TOTAL_BEFORE,
            "source": "ev-sales", "models": models,
            "best": {"brand": best["brand"], "model": best["model"], "units": best["units"], "share": best["units"] / EV_TOTAL},
            "byd": {"n_models": len(byd), "units": n_byd, "share": n_byd / EV_TOTAL},
            "wuling_lfp": {"models": [r["model"] for r in wuling_lfp], "units": n_wuling, "share": n_wuling / EV_TOTAL},
            "denza": {"models": [r["model"] for r in denza], "units": sum(r["units"] for r in denza), "share": sum(r["units"] for r in denza) / EV_TOTAL},
            "lfp_known": {"units": n_lfp, "share": n_lfp / EV_TOTAL},
            "not_checked": {"units": EV_TOTAL - n_lfp, "share": (EV_TOTAL - n_lfp) / EV_TOTAL},
        },
        "lfp_world": LFP_WORLD,
        "icct": ICCT,
        "exports": EXPORTS,
        "stainless": STAINLESS,
        "grid": grid_coal(),
        "mix": mix(),
        "usgs": USGS,
        "air_rank": air_rank(),
        "policy": policy(),
        "access": access(),
        "ruptl": RUPTL,
        "rooftop": ROOFTOP,
        "oversupply": OVERSUPPLY,
        "nuclear": NUCLEAR,
        "neighbours": neighbours(),
        "readiness": readiness(),
        "no2_what": NO2_WHAT,
        "no2_health": NO2_HEALTH,
        "gases": GASES,
        "sources": SOURCES,
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"  wrote {OUT.name}: {n_lfp:,} of {EV_TOTAL:,} electric cars sold in {EV_YEAR} have batteries known to hold "
          f"no nickel ({n_lfp / EV_TOTAL:.1%}); BYD {n_byd:,} ({n_byd / EV_TOTAL:.1%}); best-seller {best['brand']} "
          f"{best['model']} {best['units']:,}")


if __name__ == "__main__":
    main()
