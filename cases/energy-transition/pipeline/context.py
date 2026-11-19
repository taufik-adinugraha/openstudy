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

Where the nickel goes is given as two estimates on different bases, CREA's and CORE Indonesia's, neither "the" number;
then where the nickel meant for batteries goes (the exports of mixed hydroxide precipitate, read from UN Comtrade's
record of Indonesia's customs data; the biggest cell plant's exports; the policy and the planned plant). Each of these
facts is quoted word for word from a saved copy of its source (data/raw/sources/, git-ignored; a PDF is kept with its
`pdftotext -layout` text) in QUOTES below, and every figure typed in such a fact must appear in its quotes. `--check`
confirms both, collapsing whitespace and nothing else; the JSON is not written while a quote or a figure fails. The
older facts above them were quoted before saved copies were kept, and are not part of the check, except the ICCT's
comparison of electric and petrol cars, whose report is now saved and whose figures are checked like the rest.

Writes web/src/data/context.json.

    python3 pipeline/context.py            # check the quoted facts, then write the JSON
    python3 pipeline/context.py --check    # only confirm the quotes and figures against the saved copies
"""

from __future__ import annotations

import csv
import html
import json
import re
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent
OUT = CASE / "web" / "src" / "data" / "context.json"
TEXTS = CASE / "data" / "raw" / "sources"
# saved on 6 November 2026, for the sources that replaced weaker ones
REVIEW = "review-2026-11-06/"
# saved on 19 November 2026, for the sources that replaced weaker ones after the source audit of that month
AUDIT = "review-2026-11-19/"
# UN Comtrade's record of Indonesia's customs data, as read through its public API on 19 October 2026 (the battery-nickel
# research of that day): one row per product, flow and year, with China's part of the value
COMTRADE = CASE / "data" / "research-battery-nickel-2026-10-19" / "comtrade_indonesia_2023_2025.csv"

SOURCES = [
    {"id": "crea-nickel", "name": "CREA (Moezbar and Hasan), Indonesia's nickel: Aimed at EVs but still parked in stainless "
     "steel, 16 April 2026", "url": "https://energyandcleanair.org/publication/indonesias-nickel-aimed-at-evs-but-still-parked-in-stainless-steel/",
     "what": "Where Indonesia's nickel went in 2025", "terms": "Cited"},
    {"id": "ev-sales", "name": "KatadataOTO, the 20 best-selling electric cars in Indonesia in 2025 by wholesales, 14 January "
     "2026, from Gaikindo's figures", "url": "https://auto.katadata.co.id/car/wholesales-20-best-selling-electric-cars-in-indonesia-2025-byd-dominates-22945",
     "what": "Electric cars sold in Indonesia in 2025 and 2024, and the 20 best-selling models of 2025", "terms": "Cited"},
    {"id": "byd-blade", "name": "BYD, Blade Battery (BYD UK's technology page), read 6 November 2026",
     "url": "https://www.byd.com/uk/technology/byd-blade-battery",
     "what": "BYD's Blade battery is a lithium iron phosphate (LFP) battery, made with iron and phosphate where other batteries "
     "use cobalt and nickel", "terms": "Cited"},
    {"id": "byd-atto1", "name": "BYD Indonesia, BYD Atto 1 (model page), read 6 November 2026", "url": "https://www.byd.com/id/car/atto1",
     "what": "The Atto 1 sold in Indonesia has BYD's Blade battery", "terms": "Cited"},
    {"id": "byd-m6", "name": "BYD Indonesia, BYD M6 (model page), read 6 November 2026", "url": "https://www.byd.com/id/car/m6",
     "what": "The M6 sold in Indonesia has BYD's Blade battery", "terms": "Cited"},
    {"id": "byd-sealion7", "name": "BYD Indonesia, BYD Sealion 7 (model page), read 6 November 2026", "url": "https://www.byd.com/id/car/sealion7",
     "what": "The Sealion 7 sold in Indonesia has BYD's Blade battery", "terms": "Cited"},
    {"id": "byd-atto3", "name": "BYD Indonesia, BYD Atto 3 (model page), read 6 November 2026", "url": "https://www.byd.com/id/car/atto3",
     "what": "The Atto 3 sold in Indonesia has BYD's Blade battery", "terms": "Cited"},
    {"id": "byd-seal", "name": "BYD Indonesia, BYD Seal (model page), read 6 November 2026", "url": "https://www.byd.com/id/car/seal",
     "what": "The Seal sold in Indonesia has BYD's Blade battery", "terms": "Cited"},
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
    {"id": "lfp", "name": "IEA, Global EV Outlook 2025, May 2025 (revised July 2025), page 139",
     "url": "https://iea.blob.core.windows.net/assets/7ea38b60-3033-42a6-9589-71134f4229f4/GlobalEVOutlook2025.pdf",
     "what": "LFP batteries made up nearly 50% of the world's electric-vehicle battery market in 2024", "terms": "CC BY 4.0; cited"},
    {"id": "icct", "name": "ICCT (Mera and Bieker), Comparison of the life-cycle greenhouse gas emissions of combustion engine "
     "and electric passenger cars and two-wheelers in Indonesia, September 2023",
     "url": "https://theicct.org/publication/comparison-life-cycle-ghg-emissions-combustion-engine-and-electric-pv-and-2w-indonesia-sept23/",
     "what": "Life-cycle greenhouse gas emissions of electric and petrol cars in Indonesia, on its grid", "terms": "Cited"},
    {"id": "smm-stainless", "name": "SMM, The Sideways Champion: Five Years of Rerouting Indonesia's Stainless Steel, 27 July 2026",
     "url": "https://news.metal.com/en/newscontent/104026584-smm-analysis-the-sideways-champion-five-years-of-rerouting-indonesias-stainless-steel",
     "what": "Indonesia's stainless steel exports and where they go", "terms": "Cited"},
    {"id": "ruptl", "name": "ESDM press release 046.Pers/04/SJI/2025, Menteri ESDM Umumkan RUPTL PLN 2025-2034, Serap Lebih dari 1,7 "
     "Juta Tenaga Kerja Baru, 26 May 2025 (PLN's electricity business plan, RUPTL 2025-2034, approved by ESDM decision "
     "188.K/TL.03/MEM.L/2025), read 19 November 2026",
     "url": "https://www.esdm.go.id/id/media-center/arsip-berita/menteri-esdm-umumkan-ruptl-pln-2025-2034-serap-lebih-dari-17-juta-tenaga-kerja-baru",
     "what": "What PLN plans to build from 2025 to 2034, as the ministry announced it", "terms": "Government publication; cited"},
    {"id": "ruptl-enerdata", "name": "Enerdata, Indonesia aims to add 69.5 GW of new power capacity between 2025 and 2034, 28 May 2025",
     "url": "https://www.enerdata.net/publications/daily-energy-news/indonesia-aims-add-695-gw-new-power-capacity-between-2025-and-2034.html",
     "what": "The same plan's figures, summarised in English", "terms": "Cited"},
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
    {"id": "esa-co2m", "name": "ESA, CO2M mission page, read 17 October 2026", "url": "https://sup.apex.esa.int/missions/co2m",
     "what": "Europe's satellites built to measure the carbon dioxide people release, and when they are due",
     "terms": "Cited"},
    {"id": "epa-so2", "name": "US Environmental Protection Agency, Sulfur Dioxide Basics",
     "url": "https://www.epa.gov/so2-pollution/sulfur-dioxide-basics",
     "what": "Where sulphur dioxide comes from: burning fuel in power plants, and getting metal out of ore",
     "terms": "US government publication; cited"},
    {"id": "carn-so2", "name": "Carn, Fioletov, McLinden, Li and Krotkov, A decade of global volcanic SO2 emissions measured from "
     "space, Scientific Reports 7, 44095, 2017, read 19 November 2026", "url": "https://doi.org/10.1038/srep44095",
     "what": "Indonesia's volcanoes give off sulphur dioxide steadily: the sources a satellite counted there in 2005–2015 (Table 1)",
     "terms": "CC BY 4.0; cited"},
    # where the nickel goes, the second estimate; and where the nickel meant for batteries goes
    {"id": "core-nickel", "name": "Bisnis Indonesia (Lorenzo Anugrah Mahardhika), Sosialisasi MediaMIND 2026: Hilirisasi Nikel "
     "Dituntut Naik Kelas, in the Indonesian Mining Association's Daily News Update of 15 September 2026, quoting CORE "
     "Indonesia's executive director, Mohammad Faisal, on 14 September 2026",
     "url": "https://ima-api.org/wp-content/uploads/2026/09/IMA-Daily-News-Update-Tuesday-September-15-2026.pdf",
     "what": "CORE Indonesia's estimate of where Indonesia's nickel goes: about 71% into stainless steel, about 3% into batteries",
     "terms": "Cited"},
    {"id": "comtrade-mhp", "name": "UN Comtrade, Indonesia's exports as its customs data report them, HS 7501.20 (nickel oxide "
     "sinters and other intermediate products of nickel metallurgy, which takes in mixed hydroxide precipitate), 2025, "
     "read through the public API on 19 October 2026", "url": "https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=360&period=2025&cmdCode=750120&flowCode=X",
     "what": "How much mixed hydroxide precipitate Indonesia exported in 2025, and how much of its value went to China",
     "terms": "Cited"},
    {"id": "kontan-kni", "name": "Kontan (Amalia Nur Fitri), Masih On-Track, PT KNI Targetkan Proyek HPAL Mulai Produksi Perdana "
     "Agustus 2026, 13 June 2026, quoting PT Kolaka Nickel Indonesia's vice general manager, Yang Bo",
     "url": "https://jelajahekonomi.kontan.co.id/pariwisata/news/masih-on-track-pt-kni-targetkan-proyek-hpal-mulai-produksi-perdana-agustus-2026",
     "what": "A plant that turns nickel ore into mixed hydroxide precipitate, and why its first output goes to China",
     "terms": "Cited"},
    {"id": "cnbc-mhp", "name": "CNBC Indonesia, Mirip Matcha! Harita Punya Produk Nikel Untuk Bahan Baku Baterai EV, 14 June 2025",
     "url": "https://www.cnbcindonesia.com/news/20250613193841-4-640930/mirip-matcha-harita-punya-produk-nikel-untuk-bahan-baku-baterai-ev",
     "what": "What mixed hydroxide precipitate looks like: a green powder, like matcha", "terms": "Cited"},
    {"id": "katadata-hli", "name": "KatadataOTO (Adi Hidayat), Hyundai Produces 120,000 Battery Cells Per Day, Targets Export "
     "Market, 14 May 2025, quoting HLI Green Power", "url": "https://auto.katadata.co.id/car/hyundai-produces-120000-battery-cells-per-day-targets-export-market-18948",
     "what": "HLI Green Power, Southeast Asia's largest battery-cell factory, says 98% of its cells are exported", "terms": "Cited"},
    {"id": "kumparan-hli", "name": "kumparanOTO, 98 Persen Produksi Baterai Mobil Listrik HLI Green Power Karawang untuk Ekspor, "
     "15 May 2025", "url": "https://kumparan.com/kumparanoto/98-persen-produksi-baterai-mobil-listrik-hli-green-power-karawang-untuk-ekspor-254J2trkJ1e",
     "what": "The same split of HLI Green Power's cells: 98% for export, 2% for cars built in Indonesia", "terms": "Cited"},
    {"id": "swarajya-hli", "name": "Swarajya, A Giant Leap For EV Ambitions: Hyundai And LG Energy Unveil Indonesia’s First "
     "Battery Cell Factory, 3 July 2024", "url": "https://swarajyamag.com/amp/story/economy/a-giant-leap-for-ev-ambitions-hyundai-and-lg-energy-unveil-indonesias-first-battery-cell-factory",
     "what": "Where HLI Green Power's plant is, who owns it, and what it makes", "terms": "Cited"},
    {"id": "kompas-kona", "name": "Kompas.com (Aprida Mega Nanda), Hyundai Kona Electric Pakai Sel Baterai Lokal, TKDN 80 Persen, "
     "15 May 2025", "url": "https://otomotif.kompas.com/read/2025/05/15/072200715/hyundai-kona-electric-pakai-sel-baterai-lokal-tkdn-80-persen",
     "what": "The only car in Indonesia that uses HLI Green Power's cells", "terms": "Cited"},
    {"id": "kompas-bahlil", "name": "Kompas.com, Insentif Mobil Listrik Berbasis Baterai Nikel, Bahlil: Bagian dari Strategi, "
     "4 August 2026", "url": "https://money.kompas.com/read/2026/08/04/104300726/insentif-mobil-listrik-berbasis-baterai-nikel-bahlil--bagian-dari-strategi",
     "what": "The government plans incentives that favour electric cars with nickel batteries; no final decision yet", "terms": "Cited"},
    # These two carry the same ids as article.json's sources (written by export_web.py, which runs only where the study's
    # data are) and supersede them on the pages until export_web.py, fixed to the same addresses, is next run.
    {"id": "nickel-ban", "name": "ESDM Regulation 11/2019 (Peraturan Menteri ESDM Nomor 11 Tahun 2019, Berita Negara 2019 "
     "Nomor 984), Article 62A and Article II: in force from 1 January 2020", "url": "https://peraturan.go.id/files/bn984-2019.pdf",
     "what": "The end of nickel ore exports", "terms": "Government regulation; cited"},
    {"id": "celios", "name": "CELIOS (Askar, Lianasari, Adhinegara and Darmawan), Energy Transition Readiness Index (ETRI) 2026, "
     "March 2026, with Greenpeace, Table 1; published on 31 March 2026 as the Village Energy Transition Readiness Index 2026, "
     "read 6 November 2026", "url": "https://celios.co.id/publications/village-energy-transition-readiness-index-2026",
     "what": "Provincial readiness scores; only their correlation with this study's measures is shown",
     "terms": "© 2026 CELIOS; cited, scores not reproduced"},
    {"id": "btechnoz-dragon", "name": "Bloomberg Technoz (Nyoman Ary Wahyudi), Memahami Proyek Dragon: Kongsi Baterai CATL & IBC "
     "Nyaris Rp100 T, 7 May 2025", "url": "https://www.bloombergtechnoz.com/detail-news/70509/memahami-proyek-dragon-kongsi-baterai-catl-ibc-nyaris-rp100-t/2",
     "what": "A planned plant in East Halmahera to turn mixed hydroxide precipitate into battery material, from the end of 2027",
     "terms": "Cited"},
]

def q(key: str, source: str, file: str, quote: str, en: str | None = None) -> dict:
    d = {"key": key, "source": source, "file": file, "quote": quote}
    if en:
        d["en"] = en
    return d


# Every quote below, word for word from the saved copy of its source (data/raw/sources/<file>; a web page as saved, read
# without its scripts and styles; a PDF as `pdftotext -layout` gives it). Collapsing whitespace is the only change the
# check allows: line-break artefacts and odd spellings in the sources stay as they are. The IMA digest prints Bisnis's
# Indonesian text beside its own English, so its cited pages are also kept with each column cut apart (the .columns.txt).
# A translation (en) is ours.
QUOTES = [
    # --- where the nickel goes: CREA's estimate (its report, and its web page)
    q("crea-83", "crea-nickel", "crea-nickel-2026.txt", "83% of Indonesia’s 2025 nickel production was absorbed by the stainless steel sector"),
    q("crea-17", "crea-nickel", "crea-nickel-2026.txt", "Only 17% currently goes into the Electric Vehicle (EV) battery supply chain"),
    q("crea-date", "crea-nickel", "crea-nickel-2026.txt", "16 April 2026"),
    q("crea-page", "crea-nickel", "crea-nickel-page.html",
      "the vast majority (83%) of Indonesiaʼs nickel production was absorbed by the stainless steel sector in 2025, with only 17% "
      "going to the EV battery supply chain"),
    # --- where the nickel goes: CORE Indonesia's estimate, as Bisnis reported it (the IMA digest's pages 8 and 9)
    q("core-71", "core-nickel", "ima-daily-2026-09-15.p8-9.columns.txt",
      "Menurutnya, sekitar 71% pemanfaatan nikel Indonesia masih mengarah ke industri baja nirkarat atau stainless steel.",
      "In his view, about 71% of the nickel Indonesia uses still goes to the stainless steel industry."),
    q("core-3", "core-nickel", "ima-daily-2026-09-15.p8-9.columns.txt", "kontribusi nikel untuk industri baterai baru sekitar 3%.",
      "nickel's contribution to the battery industry is only about 3%."),
    q("core-en", "core-nickel", "ima-daily-2026-09-15.p8-9.columns.txt",
      "According to him, approximately 71% of Indonesia's nickel consumption is still directed towards the stainless steel "
      "industry. Meanwhile, nickel's contribution to the battery industry is only around 3%."),
    q("core-who", "core-nickel", "ima-daily-2026-09-15.p8-9.columns.txt", "Direktur Eksekutif Core Indonesia Mohammad Faisal",
      "CORE Indonesia's executive director, Mohammad Faisal"),
    q("core-when", "core-nickel", "ima-daily-2026-09-15.p8-9.columns.txt",
      "Hal itu terungkap dalam acara Sosialisasi MediaMIND 2026 di Jakarta, Senin (14/9/2026).",
      "This came out at the MediaMIND 2026 briefing in Jakarta on Monday, 14 September 2026."),
    # --- which batteries hold no nickel: BYD Indonesia's page for each model names its Blade battery; BYD says what Blade is
    q("byd-atto1-blade", "byd-atto1", REVIEW + "byd-id-atto1.html", "Teknologi Baterai Blade Berpaten Ultra-Aman",
      "Patented ultra-safe Blade battery technology"),
    q("byd-m6-blade", "byd-m6", REVIEW + "byd-id-m6.html", "Teknologi Baterai Blade Berpaten Ultra-Aman",
      "Patented ultra-safe Blade battery technology"),
    q("byd-sealion7-blade", "byd-sealion7", REVIEW + "byd-id-sealion7.html", "Teknologi Baterai Blade Berpaten Ultra-Aman",
      "Patented ultra-safe Blade battery technology"),
    q("byd-atto3-blade", "byd-atto3", REVIEW + "byd-id-atto3.html", "Teknologi Baterai Blade Berpaten Ultra-Aman",
      "Patented ultra-safe Blade battery technology"),
    q("byd-seal-blade", "byd-seal", REVIEW + "byd-id-seal.html", "Teknologi Baterai Blade Berpaten Ultra-Aman",
      "Patented ultra-safe Blade battery technology"),
    q("byd-blade-lfp", "byd-blade", REVIEW + "byd-uk-blade-battery.html",
      "The Blade Battery is a lithium iron phosphate (LFP) battery developed by BYD"),
    q("byd-blade-iron", "byd-blade", REVIEW + "byd-uk-blade-battery.html", "More sustainable materials (iron and phosphate)"),
    # --- LFP in the world's electric vehicles: the IEA's report, page 139
    q("iea-lfp-2024", "lfp", REVIEW + "iea-gevo-2025.txt",
      "In 2024, LFP batteries made up nearly half of the global EV battery market"),
    # --- sulphur dioxide from Indonesia's volcanoes: Carn et al. 2017, its abstract and its results
    q("carn-years", "carn-so2", AUDIT + "carn-2017-srep44095.html",
      "made by the Ozone Monitoring Instrument (OMI) on NASA’s Aura satellite in 2005–2015"),
    q("carn-indonesia", "carn-so2", AUDIT + "carn-2017-srep44095.html", "including new constraints on fluxes from Indonesia"),
    q("carn-dukono", "carn-so2", AUDIT + "carn-2017-srep44095.html", "The most prominent of these is Dukono (Halmahera, Indonesia), ranked 8"),
    # --- PLN's plan for 2025-2034, in the ministry's release of 26 May 2025
    q("ruptl-total", "ruptl", AUDIT + "esdm-siaran-pers-046-ruptl-2025-05-26.html",
      "pemerintah menargetkan penambahan kapasitas pembangkit sebesar 69,5 GW hingga 2034. Dari total ini, sekitar 76 persen "
      "kapasitas akan berasal dari Energi Baru Terbarukan (EBT) dan sistem penyimpanan energi seperti baterai dan pumped storage.",
      "the government aims to add 69.5 GW of generating capacity by 2034. Of this, about 76 percent will come from new and "
      "renewable energy and energy storage such as batteries and pumped storage."),
    q("ruptl-first", "ruptl", AUDIT + "esdm-siaran-pers-046-ruptl-2025-05-26.html",
      "Pada lima tahun pertama, akan dibangun pembangkit sebesar 27,9 GW--yang terdiri dari 9,2 GW berbasis gas, 12,2 GW dari EBT, "
      "3 GW untuk sistem penyimpanan, dan 3,5 GW pembangkit batubara yang sudah dalam tahap penyelesaian konstruksi.",
      "In the first five years 27.9 GW of plants will be built: 9.2 GW of gas, 12.2 GW of new and renewable energy, 3 GW of "
      "storage, and 3.5 GW of coal plants whose construction is being completed."),
    q("ruptl-solar", "ruptl", AUDIT + "esdm-siaran-pers-046-ruptl-2025-05-26.html", "tenaga surya (17,1 GW)", "solar (17.1 GW)"),
    q("ruptl-release", "ruptl", AUDIT + "esdm-siaran-pers-046-ruptl-2025-05-26.html", "SIARAN PERS NOMOR: 046.Pers/04/SJI/2025 Tanggal: 26 Mei 2025"),
    # --- the end of nickel ore exports: ESDM Regulation 11/2019, Article 62A and Article II
    q("ban-62a-what", "nickel-ban", REVIEW + "permen-esdm-11-2019-bn984.txt",
      "untuk penjualan nikel dengan kadar <1,7% (kurang dari satu koma tujuh persen) ke luar negeri",
      "for selling nickel of a grade below 1.7% abroad"),
    q("ban-62a", "nickel-ban", REVIEW + "permen-esdm-11-2019-bn984.txt", "paling lama tanggal 31 Desember 2019",
      "at the latest 31 December 2019"),
    q("ban-in-force", "nickel-ban", REVIEW + "permen-esdm-11-2019-bn984.txt",
      "Peraturan Menteri ini mulai berlaku pada tanggal 1 Januari 2020", "This regulation comes into force on 1 January 2020"),
    # --- CELIOS's readiness report at its present address (the scores themselves are read by the study's own pipeline)
    q("celios-title", "celios", REVIEW + "celios-etri-2026.txt", "Energy Transition Readiness Index (ETRI) 2026"),
    q("celios-date", "celios", REVIEW + "celios-etri-2026.txt", "Publication March 2026"),
    q("celios-page", "celios", REVIEW + "celios-village-etri-2026.html",
      "31 March 2026 Village Energy Transition Readiness Index 2026 CELIOS, in collaboration with Greenpeace, has released "
      "the 2026 Village Energy Transition Readiness Index report"),
    q("core-bisnis", "core-nickel", "ima-daily-2026-09-15.txt", "Sosialisasi MediaMIND 2026: Hilirisasi Nikel Bisnis",
      "The article's title in the digest's contents, beside the newspaper it comes from, Bisnis."),
    # --- the plants make mixed hydroxide precipitate (MHP), a powder, and send it to China for the next steps
    q("kni-mhp", "kontan-kni", "kontan-kni-2026-06-13.html", "untuk menghasilkan produk utama Mixed Hydroxide Precipitate (MHP).",
      "to make its main product, mixed hydroxide precipitate (MHP)."),
    q("kni-ore", "kontan-kni", "kontan-kni-2026-06-13.html",
      "Bijih nikel ini nantinya akan diproses menggunakan asam sulfat di dalam autoclave yang beroperasi pada suhu dan tekanan "
      "tinggi untuk menghasilkan produk MHP.",
      "The nickel ore will be processed with sulphuric acid in an autoclave at high temperature and pressure to make MHP."),
    q("kni-none", "kontan-kni", "kontan-kni-2026-06-13.html",
      "karena saat ini Indonesia belum memiliki fasilitas hilirisasi lanjutan yang memadai untuk mengolah MHP menjadi material "
      "baterai, maka seluruh produksi awal akan diekspor ke China melalui Huayou.",
      "because Indonesia does not yet have adequate plants to process MHP further into battery material, all of the first "
      "output will be exported to China through Huayou."),
    q("kni-china", "kontan-kni", "kontan-kni-2026-06-13.html",
      "MHP akan dikirim ke China karena proses lanjutan untuk menjadi bahan baku baterai masih dilakukan di sana.",
      "MHP will be sent to China because the further processing into battery raw material is still done there."),
    q("kni-who", "kontan-kni", "kontan-kni-2026-06-13.html",
      "Vice General Manager PT KNI, Yang Bo, kepada Kontan saat menyambangi pembangunannya di Pomalaa, Kolaka, Selasa (9/6/2026).",
      "PT KNI's vice general manager, Yang Bo, told Kontan at the construction site in Pomalaa, Kolaka, on Tuesday, 9 June 2026."),
    q("cnbc-powder", "cnbc-mhp", "cnbc-harita-mhp-2025-06-13.html",
      "Produk itu bernama Mixed Hydroxide Precipitate (MHP). Jika dilihat lebih teliti, produk ini ' plek ketiplek ' mirip seperti "
      "matcha atau teh hijau berbentuk serbuk, dari warna hingga serbuknya, apabila sudah dilebur dari bongkahan awal.",
      "The product is called mixed hydroxide precipitate (MHP). Looked at closely, it is just like matcha, green tea in powder "
      "form, from its colour to its powder, once the first lumps are broken up."),
    q("cnbc-hpal", "cnbc-mhp", "cnbc-harita-mhp-2025-06-13.html",
      "Produk 'matcha' ini dihasilkan melalui smelter berteknologi High Pressure Acid Leaching (HPAL) milik PT Trimegah Bangun "
      "Persada Tbk (Harita Nikel).",
      "This 'matcha' is made by the high pressure acid leaching (HPAL) smelter of PT Trimegah Bangun Persada Tbk (Harita Nickel)."),
    # --- the biggest battery-cell plant, who runs it, and where its cells go
    q("kat-largest", "katadata-hli", "katadata-hli-2025-05-14.html",
      "The company, named Hyundai LG Indonesia (HLI) Green Power, is located in Karawang and has become the largest battery cell "
      "factory in Southeast Asia."),
    q("kat-98", "katadata-hli", "katadata-hli-2025-05-14.html",
      "About 98 percent or around 19.7 million battery cells are sent to export markets in South Korea and India. While the "
      "remaining 2 percent or 375,264 are used for domestic needs,"),
    q("kum-98", "kumparan-hli", "kumparan-hli-2025-05-15.html",
      "98 persen atau sekitar 19.752.300 sel baterai per tahun digunakan untuk kebutuhan ekspor. Sementara 2 persen sisanya atau "
      "sekitar 375.264 sel per tahun digunakan untuk memenuhi kebutuhan produksi mobil listrik domestik di fasilitas HMMI.",
      "98 percent, about 19,752,300 battery cells a year, are for export. The other 2 percent, about 375,264 cells a year, go "
      "to the electric cars built in Indonesia at HMMI's plant."),
    q("kum-who", "kumparan-hli", "kumparan-hli-2025-05-15.html",
      "PT Hyundai LG Industry (HLI) Green Power, perusahaan kemitraan Hyundai Motor Group dengan LG Energy Solution",
      "PT Hyundai LG Industry (HLI) Green Power, a partnership of Hyundai Motor Group and LG Energy Solution"),
    q("swa-near", "swarajya-hli", "swarajya-hli-2024-07-03.html", "Strategically located near Jakarta and adjacent to a Hyundai car manufacturing facility"),
    q("swa-who", "swarajya-hli", "swarajya-hli-2024-07-03.html",
      "Located in Karawang, West Java province, the plant has been developed by HLI Green Power, a 50:50 joint venture between "
      "LG Energy Solution and Hyundai Motor."),
    q("swa-gwh", "swarajya-hli", "swarajya-hli-2024-07-03.html",
      "annual production capacity of 10 Gigawatt-hours (GWh) of NCMA (nickel-cobalt-manganese-aluminum) lithium-ion battery cells"),
    q("swa-open", "swarajya-hli", "swarajya-hli-2024-07-03.html", "have opened a $1.2 billion battery cell plant in Indonesia"),
    q("kona-only", "kompas-kona", "kompas-kona-2025-05-15.html",
      "All-new Kona EV saat ini menjadi satu-satunya mobil listrik Hyundai yang menggunakan sel baterai buatan PT HLI Green Power. "
      "Saat ini untuk pemakaian sel baterai di Indonesia baru Kona EV saja.",
      "The All-new Kona EV is the only Hyundai electric car that uses battery cells made by PT HLI Green Power. In Indonesia, so "
      "far only the Kona EV uses the cells."),
    q("kona-who", "kompas-kona", "kompas-kona-2025-05-15.html",
      "Ucap Ubaidah Jarrah, Professional Cell Technology Team PT HLI Green Power, di Karawang, Jawa Barat, Rabu (14/5/2025).",
      "said Ubaidah Jarrah, of PT HLI Green Power's professional cell technology team, in Karawang, West Java, on Wednesday, 14 May 2025."),
    # --- the policy, and the plant planned to turn the powder into battery material at home
    q("bahlil-nmc", "kompas-bahlil", "kompas-bahlil-2026-08-04.html",
      "Bahlil Lahadalia memastikan pemerintah tengah mengarahkan kebijakan insentif untuk mendukung pengembangan kendaraan listrik "
      "berbasis baterai nickel-manganese-cobalt (NMC) sebagai bagian dari strategi memperkuat industri nikel nasional.",
      "Bahlil Lahadalia said the government is steering its incentives to support electric vehicles with nickel-manganese-cobalt "
      "(NMC) batteries, as part of a strategy to strengthen the national nickel industry."),
    q("bahlil-when", "kompas-bahlil", "kompas-bahlil-2026-08-04.html",
      "ujar Bahlil saat ditemui di Kantor Kementerian ESDM, Jakarta, Senin (3/8/2026)",
      "Bahlil said at the energy ministry in Jakarta on Monday, 3 August 2026"),
    q("bahlil-final", "kompas-bahlil", "kompas-bahlil-2026-08-04.html",
      "Hingga kini, pemerintah belum mengumumkan keputusan final mengenai bentuk maupun waktu implementasi kebijakan tersebut.",
      "So far the government has not announced a final decision on the form or the timing of the policy."),
    q("dragon-cam", "btechnoz-dragon", "btechnoz-dragon-p2.html",
      "Pabrik berlokasi di Halmahera Timur itu bakal mengolah mixed hydroxide precipitate (MHP) menjadi ternery (NCM) prekursor dan "
      "kemudian prekursor menjadi cathode active material (CAM) dengan kapasitas produksi 30.000 ton CAM per tahun.",
      "The plant in East Halmahera will turn mixed hydroxide precipitate (MHP) into ternary (NCM) precursor, and the precursor "
      "into cathode active material (CAM), 30,000 tonnes of it a year."),
    q("dragon-q4", "btechnoz-dragon", "btechnoz-dragon-p2.html", "Konsorsium menargetkan proyek ini bisa beroperasi komersial pada kuartal IV-2027.",
      "The consortium aims for the plant to begin commercial operation in the fourth quarter of 2027."),
    q("dragon-fid", "btechnoz-dragon", "btechnoz-dragon-p2.html",
      "Saat ini, konsorsium tengah memasuki tahap pemenuhan condition precedent (CP) pada joint venture agreement (JVA), termasuk "
      "anggaran dasar, antitrust filling , serta menunggu CBL melengkapi dokumen yang digunakan untuk f inal investment decision "
      "(FID), termasuk offtake agreement.",
      "The consortium is meeting the conditions of its joint venture agreement, and waiting for CBL to complete the documents for "
      "the final investment decision (FID), including the offtake agreement."),
    # --- an electric car against a petrol car over its whole life, and the grid the ICCT's 47–56% assumes: the grid mix as
    # it develops over the life of a car sold in 2023, under a Baseline (the national energy policy's targets and PLN's
    # plan to 2030) at the 47% end and a Net-zero 2060 scenario (the government's target) at the 56% end
    q("icct-47-56", "icct", "icct-lca-indonesia-2023.txt", "Current BEVs correspond to 47%–56% lower life-cycle GHG emissions than gasoline cars."),
    q("icct-grid", "icct", "icct-lca-indonesia-2023.txt",
      "The higher values in these ranges correspond to future development of the grid mix under the Baseline scenario, and the "
      "lower values show the emissions under the Net-zero 2060 scenario. BEV emissions are 47%–49% lower than for comparable "
      "gasoline cars under the Baseline scenario and 54%–56% lower under the Net-zero 2060 scenario."),
    q("icct-2023", "icct", "icct-lca-indonesia-2023.txt",
      "In the Baseline scenario for the development of the electricity mix over the lifetime of vehicles sold in 2023, electric "
      "passenger cars correspond to 47%–49% lower emissions than their gasoline counterparts, depending on the segment. Under the "
      "Net-zero 2060 scenario for the grid, the GHG emissions of BEVs sold in 2023 are 54%–56% lower than for gasoline cars."),
    q("icct-baseline", "icct", "icct-lca-indonesia-2023.txt",
      "The Baseline scenario reflects the targets of the 2014 Kebijakan Energi Nasional, the National Energy Policy, which were "
      "also stated in the 2017 Rencana Umum Energi Nasional, the National Energy Plan (Government of Indonesia, 2014): a 23% share "
      "of renewables in the total energy supply by 2025 and a 31% share by 2050."),
    q("icct-ruptl", "icct", "icct-lca-indonesia-2023.txt",
      "Until 2030, the “optimal scenario” in the Rencana Usaha Penyediaan Tenaga Listrik, the National Electricity Supply Business "
      "Plan 2021-2030 (Government of Indonesia and PLN, 2021), projects attaining a 23% share of renewables."),
    q("icct-netzero", "icct", "icct-lca-indonesia-2023.txt",
      "The alternative Net-zero 2060 scenario reflects the Government of Indonesia’s target of reaching net zero emissions by "
      "2060 “or sooner,”"),
    q("icct-renew", "icct", "icct-lca-indonesia-2023.txt",
      "Once fully powered by renewable electricity, they would have 85%–89% lower emissions than gasoline vehicles."),
    q("icct-table10", "icct", "icct-lca-indonesia-2023.txt",
      "Table 10. Average life-cycle GHG emissions of electricity mix scenarios during the lifetime of 2023 and 2030 passenger cars "
      "and two-wheelers in Indonesia."),
    q("icct-737", "icct", "icct-lca-indonesia-2023.txt", "Baseline 737 2023–2040 electricity mix"),
    q("icct-scooter", "icct", "icct-lca-indonesia-2023.txt",
      "Today’s electric scooters correspond to 26%–35% lower life-cycle GHG emissions than gasoline scooters."),
]

# Checked like the rest, but not written for the page: why the video and the page say "a plant ... planned for the end of
# 2027" and not "the first plants": another company's nickel precursor plant was expected by the end of 2026 (an
# operating LFP cathode plant and Harita's nickel sulphate, both at home, are other reasons; not quoted here).
HELD = [
    q("cngr-2026", "petromindo-cngr", "petromindo-cngr-2025-04-30.html",
      "a new nickel-based pCAM production facility for ternary batteries with a designed capacity of 20,000 metal tons, expected "
      "to commence operations by the end of 2026"),
]
HELD_SOURCES = {"petromindo-cngr"}

# Where Indonesia's nickel goes: two estimates on different bases, neither "the" number. CREA's (its key findings and its
# web page) is of 2025's production, "according to publicly available industry data"; CORE Indonesia's executive director
# gave his of the nickel used, in September 2026, with no year, and it leaves about a quarter unassigned. The top-level
# year and shares are CREA's, as before; the range is the two estimates' lowest and highest.
NICKEL_ESTIMATES = [
    {"id": "crea", "who": "CREA", "about": False, "of_year": 2025, "date": "16 April 2026", "source": "crea-nickel",
     "figures": {"stainless_pct": 83, "battery_pct": 17, "of_year": 2025}, "quotes": ["crea-83", "crea-17", "crea-date", "crea-page"]},
    {"id": "core", "who": "CORE Indonesia", "about": True, "of_year": None, "date": "14 September 2026", "source": "core-nickel",
     "figures": {"stainless_pct": 71, "battery_pct": 3}, "quotes": ["core-71", "core-3", "core-en", "core-who", "core-when", "core-bisnis"]},
]
NICKEL = {"year": 2025, "stainless_pct": 83, "battery_pct": 17, "source": "crea-nickel",
          "quote": "the vast majority (83%) of Indonesiaʼs nickel production was absorbed by the stainless steel sector "
                   "in 2025, with only 17% going to the EV battery supply chain"}

# Where the nickel meant for batteries goes, each fact in its sources' words (the exports themselves are read from the
# Comtrade record at run time, below, never typed).
BATTERY = {
    "powder": {"what": "mixed hydroxide precipitate (MHP)", "looks": "a green powder, like matcha", "sources": ["kontan-kni", "cnbc-mhp"],
               "quotes": ["kni-mhp", "kni-ore", "cnbc-powder", "cnbc-hpal"]},
    "next_steps": {"who": "Yang Bo, vice general manager of PT Kolaka Nickel Indonesia", "date": "9 June 2026", "source": "kontan-kni",
                   "quotes": ["kni-china", "kni-none", "kni-who"]},
    "cells": {"plant": "HLI Green Power", "owners": "Hyundai and LG Energy Solution", "where": "Karawang, West Java", "near": "Jakarta",
              "export_to": ["South Korea", "India"], "date": "14 May 2025", "sources": ["katadata-hli", "kumparan-hli", "swarajya-hli"],
              "figures": {"export_pct": 98, "domestic_pct": 2, "gwh": 10},
              "quotes": ["kat-largest", "kat-98", "kum-98", "kum-who", "swa-near", "swa-who", "swa-gwh", "swa-open"]},
    "car": {"model": "Hyundai Kona Electric", "source": "kompas-kona", "quotes": ["kona-only", "kona-who"]},
    "policy": {"who": "Bahlil Lahadalia, the energy minister", "date": "3 August 2026", "final": False, "source": "kompas-bahlil",
               "quotes": ["bahlil-nmc", "bahlil-when", "bahlil-final"]},
    "plant": {"project": "Dragon", "where": "East Halmahera", "due": "end of 2027", "makes": "precursor and cathode material",
              "source": "btechnoz-dragon", "figures": {"due_year": 2027, "cam_t_per_year": 30000},
              "quotes": ["dragon-cam", "dragon-q4", "dragon-fid"]},
}

# Gaikindo's wholesales as KatadataOTO lists them: the year's total, the year before's, and the 20 best-selling models
# in the source's order (it lists the Jaecoo J5 EV after the Omoda E5 although it sold more; the order is kept).
EV_YEAR, EV_TOTAL, EV_TOTAL_BEFORE = 2025, 103915, 43188
EV_MODELS = [("BYD", "Atto 1", 22582), ("BYD", "M6", 10682), ("BYD", "Sealion 7", 8402), ("Denza", "D9", 7474),
             ("Chery", "J6", 6070), ("VinFast", "VF e34", 5974), ("Wuling", "BinguoEV", 4213), ("Wuling", "Air ev", 3894),
             ("VinFast", "VF 5", 3106), ("Aion", "V", 3087), ("BYD", "Atto 3", 2991), ("Wuling", "Cloud EV", 2312),
             ("Geely", "EX5", 2240), ("Aion", "Hyptec HT", 1914), ("VinFast", "VF 3", 1772), ("Wuling", "Darion EV", 1706),
             ("Chery", "Omoda E5", 1404), ("Jaecoo", "J5 EV", 1663), ("BYD", "Seal", 1195), ("Aion", "UT", 1087)]

# Nickel-free (LFP) batteries, only where a source says so: each of BYD's five best-sellers, whose BYD Indonesia page
# names its Blade battery (BYD's own Blade page says Blade is LFP), the Denza D9 (BYD's premium brand, its Indonesian spec
# page names the Blade LFP battery), and two of Wuling's. No brand-wide rule: a model counts only with its own source.
LFP_BRANDS = {"Denza": "denza-blade"}
LFP_MODELS = {("BYD", "Atto 1"): "byd-atto1", ("BYD", "M6"): "byd-m6", ("BYD", "Sealion 7"): "byd-sealion7",
              ("BYD", "Atto 3"): "byd-atto3", ("BYD", "Seal"): "byd-seal",
              ("Wuling", "BinguoEV"): "wuling-lfp", ("Wuling", "Air ev"): "wuling-lfp"}

# LFP batteries in the world's electric vehicles, in the IEA's words ("nearly half", said as a percentage on the pages).
LFP_WORLD = {"year": 2024, "words": "nearly 50%", "source": "lfp",
             "quote": "In 2024, LFP batteries made up nearly half of the global EV battery market"}
# Checked only, not written: the IEA's year, BYD's word for the Blade, and the regulation's two dates.
LFP_CHECK = {"source": "lfp", "figures": {"year": 2024}, "quotes": ["iea-lfp-2024"]}
BYD_CHECK = {"sources": ["byd-blade", "byd-atto1", "byd-m6", "byd-sealion7", "byd-atto3", "byd-seal"],
             "quotes": ["byd-blade-lfp", "byd-blade-iron", "byd-atto1-blade", "byd-m6-blade", "byd-sealion7-blade",
                        "byd-atto3-blade", "byd-seal-blade"]}
BAN_CHECK = {"source": "nickel-ban", "figures": {"last_year": 2019, "in_force_year": 2020},
             "quotes": ["ban-62a-what", "ban-62a", "ban-in-force"]}

# Electric cars and petrol cars over their whole life on Indonesia's grid, in the ICCT's words: cars sold in 2023, the
# grid as it is expected to change over their life (a Baseline and a Net-zero 2060 scenario), the battery's making included.
ICCT = {"year_sold": 2023, "lo_pct": 47, "hi_pct": 56, "renew_lo_pct": 85, "renew_hi_pct": 89, "grid_g_per_kwh": 737, "source": "icct",
        "quote": ["Current BEVs correspond to 47%–56% lower life-cycle GHG emissions than gasoline cars.",
                  "Once fully powered by renewable electricity, they would have 85%–89% lower emissions than gasoline vehicles."],
        # the same study's electric scooters (Gesits G1 against Honda Beat), sold in 2023, the same two grid futures
        "scooter_lo_pct": 26, "scooter_hi_pct": 35,
        "scooter_quote": "Today's electric scooters correspond to 26%–35% lower life-cycle GHG emissions than gasoline scooters."}
# The ICCT's figures, checked against its saved report like the facts below: every number typed above must appear in the
# quotes (icct-* in QUOTES), and those quotes say which grid the 47–56% assumes. Checked only; nothing here is written.
ICCT_CHECK = {"source": "icct", "figures": {k: ICCT[k] for k in ("year_sold", "lo_pct", "hi_pct", "renew_lo_pct", "renew_hi_pct",
                                                                   "grid_g_per_kwh", "scooter_lo_pct", "scooter_hi_pct")},
              "quotes": ["icct-47-56", "icct-grid", "icct-2023", "icct-baseline", "icct-ruptl", "icct-netzero", "icct-renew",
                         "icct-table10", "icct-737", "icct-scooter"]}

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

# PLN's plan for 2025-2034 as the ministry announced it on 26 May 2025 (its release gives the first stretch as "the first
# five years"; Enerdata's English summary, kept as a second source, prints it as 2025-2030).
RUPTL = {"years": "2025–2034", "new_gw": 69.5, "clean_storage_pct": 76, "solar_gw": 17.1, "first_years": "2025–2030",
         "first_span_years": 5,
         "first_gw": 27.9, "first_renew_gw": 12.2, "first_storage_gw": 3, "first_gas_gw": 9.2, "first_coal_gw": 3.5, "source": "ruptl",
         "summary_source": "ruptl-enerdata",
         "quote": "sekitar 76 persen kapasitas akan berasal dari Energi Baru Terbarukan (EBT) dan sistem penyimpanan energi"}
# Checked only: every figure of the plan typed above is in the release's own words.
RUPTL_CHECK = {"source": "ruptl", "figures": {k: RUPTL[k] for k in ("new_gw", "clean_storage_pct", "solar_gw", "first_gw", "first_renew_gw",
                                                                    "first_storage_gw", "first_gas_gw", "first_coal_gw")},
               "quotes": ["ruptl-total", "ruptl-first", "ruptl-solar", "ruptl-release"]}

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
    # the volcanoes: the satellite inventory of Carn et al. (2017); how many of its sources are in Indonesia is counted from
    # the saved copy of its Table 1 when this runs (volcano_sources), never typed
    "so2": {"sources": ["epa-so2", "carn-so2"], "volcano_years": "2005–2015",
            "quote": ["The largest source of SO2 in the atmosphere is the burning of fossil fuels by power plants and other "
                      "industrial facilities.",
                      "Smaller sources of SO2 emissions include: industrial processes such as extracting metal from ore;",
                      "The OMI measurements permit estimation of SO2 emissions from over 90 volcanoes, including new constraints on "
                      "fluxes from Indonesia",
                      "significant, persistent SO2 degassing at remote volcanoes in the South Sandwich Islands (Michael and Montagu), "
                      "the Kuriles (Ketoi, Kudriavy), the Aleutians (Gareloi, Korovin), Indonesia (e.g., Dukono, Batu Tara - Lewotolo, "
                      "Sirung, Ebulobo)"]},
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


# Checked only: the years of the volcano inventory, in its abstract's words.
VOLCANO_CHECK = {"source": "carn-so2", "figures": {"first_year": 2005, "last_year": 2015},
                 "quotes": ["carn-years", "carn-indonesia", "carn-dukono"]}
CARN_TABLE = AUDIT + "carn-2017-srep44095-table1.html"


def volcano_sources(country: str = "Indonesia") -> int:
    """How many of the inventory's sources of steady sulphur dioxide are in one country: the rows of Carn et al.'s Table 1
    (as saved from the journal's page) whose Country cell is that country. A paired source (Bromo + Semeru) is one row."""
    raw = (TEXTS / CARN_TABLE).read_text(encoding="utf-8", errors="replace")
    rows = [[html.unescape(re.sub(r"(?s)<[^>]+>", "", c)).strip() for c in re.findall(r"(?s)<t[dh][^>]*>(.*?)</t[dh]>", r)]
            for r in re.findall(r"(?s)<tr.*?</tr>", raw)]
    head = next(r for r in rows if "Country" in r)
    n = sum(1 for r in rows if len(r) == len(head) and r[head.index("Country")] == country)
    if not n:
        raise SystemExit(f"no row for {country} in the saved copy of Carn et al.'s Table 1")
    return n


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


NAMES_2022 = {"Papua Barat Daya": "Southwest Papua", "Papua Tengah": "Central Papua", "Papua Selatan": "South Papua",
              "Papua Pegunungan": "Highland Papua"}


def access() -> dict:
    """Who has electricity: the province with the fewest households connected, and the gap in PLN's sales per person
    between the provinces that buy the most and the least, from the study's own record (provinces.json).

    The study's frame is BPS's 34 provinces (decisions D12 and A4): the four provinces created in 2022 are folded into
    their parents. ESDM's table prints all 38, and a reader knows 38, so the provinces with the fewest households
    connected are also given as ESDM prints them (lowest_38): the four new provinces' own rows, kept in the table's
    check record (data/official/esdm_checks.json); each parent's own row, worked back from its folded figure and
    households (data/official/esdm_electrification_2024.parquet); and the other provinces as they stand."""
    import pandas as pd
    pv = json.loads((OUT.parent / "provinces.json").read_text())
    lo = min(pv, key=lambda p: p["indicators"]["C1"])
    hi_k, lo_k = max(pv, key=lambda p: p["indicators"]["C2"]), min(pv, key=lambda p: p["indicators"]["C2"])
    official = OUT.parents[3] / "data" / "official"
    folded = json.loads((official / "esdm_checks.json").read_text())["electrification_2024"]["folded_rows_not_in_frame"]
    el = pd.read_parquet(official / "esdm_electrification_2024.parquet").set_index("province_code")
    kids = {}
    rows = [{"name": NAMES_2022[n], "name_id": n, "ratio_pct": v["ratio_pct"]} for n, v in folded.items()]
    for n, v in folded.items():
        kids.setdefault(v["parent"], []).append(v)
    for p in pv:
        if p["code"] in kids:
            hh = float(el.loc[p["code"], "households"])
            lit = float(el.loc[p["code"], "ratio_pct"]) / 100 * hh - sum(k["ratio_pct"] / 100 * k["households"] for k in kids[p["code"]])
            own = hh - sum(k["households"] for k in kids[p["code"]])
            rows.append({"name": p["name"], "name_id": p["name"], "ratio_pct": round(100 * lit / own, 2), "worked_back": True})
        else:
            rows.append({"name": p["name"], "name_id": p["name"], "ratio_pct": p["indicators"]["C1"]})
    rows.sort(key=lambda r: r["ratio_pct"])
    return {"lowest_name": lo["name"], "lowest_pct": lo["indicators"]["C1"], "lowest_without_per_100": round(100 - lo["indicators"]["C1"]),
            "provinces_38": len(rows),
            "lowest_38": [{**r, "without_per_100": round(100 - r["ratio_pct"])} for r in rows[:3]],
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


def comtrade_mhp(year: int = 2025) -> dict:
    """Indonesia's exports of HS 7501.20 (where mixed hydroxide precipitate is counted) in one year, from the Comtrade
    record: the product's weight (not its nickel), its value, and China's part of the value."""
    rows = [r for r in csv.DictReader(line for line in COMTRADE.read_text().splitlines() if not line.startswith("#"))
            if r["hs"] == "750120" and r["flow"] == "export" and int(r["year"]) == year]
    if len(rows) != 1:
        raise SystemExit(f"the Comtrade record has {len(rows)} rows for HS 750120 exports in {year}")
    r = rows[0]
    kt, usd, cn = float(r["weight_kt"]), float(r["value_usd_million"]), float(r["china_value_usd_million"])
    if abs(100 * cn / usd - float(r["china_share_of_value_pct"])) > 0.05:
        raise SystemExit("the Comtrade record's China share does not match its own values")
    return {"year": year, "hs": "7501.20", "weight_kt": kt, "weight_mt": kt / 1000, "value_usd_m": usd, "china_value_usd_m": cn,
            "china_share_of_value": cn / usd, "others": r["other_top_partners_usd_million"], "source": "comtrade-mhp"}


# ── the check: every quote in its saved copy, every typed figure in its fact's quotes ──
def _flat(s: str) -> str:
    for ch in (" ", " ", " ", " "):
        s = s.replace(ch, " ")
    return re.sub(r"\s+", " ", s).strip()


def _saved(file: str) -> str | None:
    """A saved copy as text: a web page without its scripts, styles and tags; a text file as it is."""
    p = TEXTS / file
    if not p.exists():
        return None
    raw = p.read_bytes().decode("utf-8", errors="replace")
    if p.suffix == ".html":
        raw = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
        raw = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    return _flat(raw)


def _forms(v) -> set[str]:
    """How a typed figure may be printed in a source: 30000, 30,000, 30.000 or 30 000; 1.5 or 1,5."""
    if isinstance(v, bool) or v is None:
        return set()
    if isinstance(v, int):
        f = f"{v:,}"
        return {str(v), f, f.replace(",", "."), f.replace(",", " ")}
    s = repr(float(v))
    return {s, s.replace(".", ",")}


def _facts() -> list[tuple[str, dict]]:
    return ([(f"nickel.{e['id']}", e) for e in NICKEL_ESTIMATES] + [(f"battery.{k}", v) for k, v in BATTERY.items()]
            + [("icct", ICCT_CHECK), ("lfp_world", LFP_CHECK), ("byd", BYD_CHECK), ("nickel_ban", BAN_CHECK),
               ("ruptl", RUPTL_CHECK), ("volcanoes", VOLCANO_CHECK)])


def check() -> int:
    problems, found, texts = [], 0, {}
    by_key = {}
    for d in QUOTES + HELD:
        if d["key"] in by_key:
            problems.append(f"quote key used twice: {d['key']}")
        by_key[d["key"]] = d
    source_ids = {s["id"] for s in SOURCES} | HELD_SOURCES
    for d in QUOTES + HELD:
        if d["source"] not in source_ids:
            problems.append(f"{d['key']}: unknown source {d['source']}")
        if d["file"] not in texts:
            texts[d["file"]] = _saved(d["file"])
        t = texts[d["file"]]
        if t is None:
            problems.append(f"{d['key']}: no saved copy {d['file']}")
        elif _flat(d["quote"]) not in t:
            problems.append(f"{d['key']}: NOT FOUND word for word in {d['file']}: {d['quote'][:90]}")
        else:
            found += 1
    n_fig = 0
    for path, fact in _facts():
        srcs = set(fact.get("sources", [])) | ({fact["source"]} if "source" in fact else set())
        quoted = []
        for k in fact["quotes"]:
            if k not in by_key:
                problems.append(f"{path}: unknown quote {k}")
            elif by_key[k]["source"] not in srcs:
                problems.append(f"{path}: quote {k} is from {by_key[k]['source']}, not one of this fact's sources")
            else:
                quoted.append(_flat(by_key[k]["quote"]))
        joined = " | ".join(quoted)
        for name, v in fact.get("figures", {}).items():
            n_fig += 1
            if not any(re.search(rf"(?<![\d.,]){re.escape(f)}(?![\d])", joined) for f in _forms(v)):
                problems.append(f"{path}: figure {name}={v} is not in its quotes")
    used = {d["source"] for d in QUOTES}
    quoted_sources = {"crea-nickel"} | {s for _p, f in _facts() for s in (f.get("sources") or [f.get("source")])}
    for sid in sorted(quoted_sources - used):
        problems.append(f"source {sid} has no quote")
    try:
        c = comtrade_mhp()
        cx = f"Comtrade {c['year']}: {c['weight_kt']:,.0f} thousand tonnes, US${c['value_usd_m']:,.0f} million, {c['china_share_of_value']:.2%} of the value to China"
    except (OSError, KeyError, ValueError, SystemExit) as e:
        problems.append(f"Comtrade record: {e}")
        cx = "Comtrade record unreadable"
    try:
        volcano_sources()
    except (OSError, StopIteration, SystemExit) as e:
        problems.append(f"Carn et al.'s Table 1: {e}")
    for p in problems:
        print("  PROBLEM", p)
    print(f"  {found} of {len(QUOTES) + len(HELD)} quotes found word for word in {sum(t is not None for t in texts.values())} saved "
          f"copies; {n_fig} typed figures checked against their quotes; {cx}" + (f"; {len(problems)} problem(s)" if problems else ""))
    return 1 if problems else 0


def _resolve(fact: dict) -> dict:
    """A fact for the JSON: its quote keys replaced by the quotes (with their translations, without the file names)."""
    by_key = {d["key"]: d for d in QUOTES}
    out = {k: v for k, v in fact.items() if k not in ("quotes", "figures")}
    out.update(fact.get("figures", {}))
    out["quotes"] = [{x: by_key[k][x] for x in ("source", "quote", "en") if x in by_key[k]} for k in fact["quotes"]]
    return out


def main() -> None:
    if check():
        raise SystemExit("context.json not written: a quoted fact does not check against its saved copy")
    models = [{"brand": b, "model": m, "units": u, "lfp_source": lfp_source(b, m)} for b, m, u in EV_MODELS]
    assert sum(r["units"] for r in models) < EV_TOTAL, "the 20 best-sellers cannot outsell the whole market"
    lfp = [r for r in models if r["lfp_source"]]
    byd = [r for r in models if r["brand"] == "BYD"]
    denza = [r for r in models if r["brand"] == "Denza"]
    wuling_lfp = [r for r in lfp if r["brand"] == "Wuling"]
    best = max(models, key=lambda r: r["units"])
    n_lfp, n_byd, n_wuling = (sum(r["units"] for r in x) for x in (lfp, byd, wuling_lfp))
    est = [_resolve(e) for e in NICKEL_ESTIMATES]
    for e in est:
        e["unassigned_pct"] = 100 - e["stainless_pct"] - e["battery_pct"]          # what an estimate does not assign to either
    nickel = {**NICKEL, "estimates": est,
              "stainless_lo": min(e["stainless_pct"] for e in est), "stainless_hi": max(e["stainless_pct"] for e in est),
              "battery_lo": min(e["battery_pct"] for e in est), "battery_hi": max(e["battery_pct"] for e in est)}
    battery = {"exports": comtrade_mhp(), **{k: _resolve(v) for k, v in BATTERY.items()}}
    out = {
        "nickel": nickel,
        "battery_nickel": battery,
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
        "gases": {**GASES, "so2": {**GASES["so2"], "indonesia_volcano_sources": volcano_sources()}},
        "sources": SOURCES,
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"  wrote {OUT.name}: {n_lfp:,} of {EV_TOTAL:,} electric cars sold in {EV_YEAR} have batteries known to hold "
          f"no nickel ({n_lfp / EV_TOTAL:.1%}); BYD {n_byd:,} ({n_byd / EV_TOTAL:.1%}); best-seller {best['brand']} "
          f"{best['model']} {best['units']:,}; nickel into stainless steel {nickel['stainless_lo']}–{nickel['stainless_hi']}%, "
          f"into batteries {nickel['battery_lo']}–{nickel['battery_hi']}% (two estimates)")


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        sys.exit(check())
    main()
