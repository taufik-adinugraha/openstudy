"""The facts behind the electric-car story that the study itself does not measure: what a car uses, what electricity and
petrol cost, what a home connection can carry, what a roof can make, and the sums those allow. It writes
web/src/data/car.json, beside context.json, and shares nothing with the freeze: no check rests on any of it.

Each figure is quoted word for word from a saved copy of its source (data/raw/sources/, git-ignored), and every figure typed
in a fact must appear in that fact's quotes. `--check` confirms both, collapsing whitespace and nothing else, and the JSON is
not written while either fails. The sums below are ours and are labelled so on the page: they use the sources' figures and
nothing else, and they decide nothing.

    python3 pipeline/car.py            # check the quotes, then write the JSON
    python3 pipeline/car.py --check    # only confirm the quotes and figures against the saved copies
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent
OUT = CASE / "web" / "src" / "data" / "car.json"
TEXTS = CASE / "data" / "raw" / "sources"
SUMMARY = CASE / "web" / "src" / "data" / "summary.json"
CONTEXT = CASE / "web" / "src" / "data" / "context.json"
TRANSPORT_AIR = CASE.parent / "transport" / "web" / "src" / "data" / "revamp" / "air.json"
TILE = CASE.parent.parent / "openstudy" / "public" / "tiles" / "electric-car.svg"

ICCT_NAME = ("ICCT (Mera and Bieker), Comparison of the life-cycle greenhouse gas emissions of combustion engine and electric "
             "passenger cars and two-wheelers in Indonesia, September 2023")

SOURCES = [
    {"id": "icct", "name": ICCT_NAME, "url": "https://theicct.org/publication/comparison-life-cycle-ghg-emissions-combustion-engine-and-electric-pv-and-2w-indonesia-sept23/",
     "what": "What comparable petrol and electric cars use in real driving, and the climate-warming gas each causes over its whole life", "terms": "Cited"},
    {"id": "heesi-2025", "name": "Ministry of Energy and Mineral Resources, Handbook of Energy and Economic Statistics of Indonesia 2025",
     "url": "https://www.esdm.go.id/en/publication/handbook-of-energy-economic-statistics-of-indonesia-heesi",
     "what": "The coal in PLN's fuel table and the electricity PLN's own coal plants made; losses in the wires; on-grid generation by fuel; the conversion factors",
     "terms": "Cited"},
    {"id": "tariff", "name": "Kompas TV, Tarif listrik akhir Oktober 2026, 26 October 2026", "url": "https://www.kompas.tv/info-publik/698086/tarif-listrik-akhir-oktober-2026-ini-daftar-harga-per-kwh-semua-golongan",
     "what": "PLN's household tariffs for October to December 2026", "terms": "Cited"},
    {"id": "tariff-pln", "name": "Kontan, PLN tegaskan tarif listrik hingga akhir 2026 tak naik, 3 November 2026", "url": "https://industri.kontan.co.id/news/pln-tegaskan-tarif-listrik-hingga-akhir-2026-tak-naik-ini-penjelasannya",
     "what": "PLN confirms the tariff is unchanged for the quarter", "terms": "Cited"},
    {"id": "night", "name": "Liputan6, Promo PLN pasang home charger mobil listrik, 2 August 2026", "url": "https://www.liputan6.com/bisnis/read/8260280/promo-pln-pasang-home-charger-mobil-listrik-cuma-rp-12-jutaan",
     "what": "PLN's 30% discount for charging from 10 pm to 5 am, for HCS Ultima customers, to 31 December 2026", "terms": "Cited"},
    {"id": "hcs-use", "name": "SitusEnergi, Pelanggan home charging PLN bertambah 21.865 pada semester I 2026, 6 August 2026", "url": "https://situsenergi.com/2026/08/pelanggan-home-charging-pln-bertambah-21-865-pada-semester-i-2026-konsumsi-listrik-ev-melonjak/",
     "what": "Home-charging customers and the electricity they used; the price of PLN's home-charging package", "terms": "Cited"},
    {"id": "hcs3", "name": "Pikiran Lampung, PLN's HCS 3.0 promotion, 31 October 2026", "url": "https://www.pikiranlampung.com/2026/10/dukung-ekosistem-kendaraan-listrik-pln.html",
     "what": "50% off the connection fee for 7,700 VA, household class, to 31 December 2026", "terms": "Cited"},
    {"id": "upgrade", "name": "detikFinance, Tambah daya listrik diskon 50%, 22 October 2026", "url": "https://finance.detik.com/energi/d-8719195/tambah-daya-listrik-diskon-50-begini-cara-dapatnya",
     "what": "What moving from 1,300 VA to 7,700 VA costs", "terms": "Cited"},
    {"id": "pln-ev", "name": "PLN, Informasi Kendaraan Listrik, read 4 November 2026", "url": "https://www.pln.co.id/bisnis-kami-id/produk-dan-layanan-kami-id/informasi-kendaraan-listrik-id",
     "what": "The price per kWh at PLN's public chargers", "terms": "Cited"},
    {"id": "fee", "name": "ESDM press release, Tarif dan biaya layanan pengisian listrik pada SPKLU, 31 July 2023", "url": "https://www.esdm.go.id/id/media-center/arsip-berita/percepat-ekosistem-kendaraan-listrik-pemerintah-resmi-terbitkan-tarif-dan-biaya-layanan-pengisian-listrik-pada-spklu",
     "what": "The most a public charger may add per session", "terms": "Cited"},
    {"id": "petrol", "name": "Okezone, Harga BBM Pertamina hari ini, 3 November 2026", "url": "https://economy.okezone.com/amp/2026/11/03/320/3251724/harga-bbm-pertamina-hari-ini-3-november-2026-cek-pertalite-hingga-pertamax",
     "what": "Pump prices in Greater Jakarta", "terms": "Cited"},
    {"id": "va-split", "name": "CNBC Indonesia, Ada batasan, hitungan biaya pengeluaran listrik setelah diskon 50%, 25 December 2024", "url": "https://www.cnbcindonesia.com/news/20241225150446-4-598680/ada-batasan-ini-hitungan-biaya-pengeluaran-listrik-setelah-diskon-50",
     "what": "How PLN's household customers split by connection size, the only split published", "terms": "Cited"},
    {"id": "va-7700", "name": "CNBC Indonesia, Catat, ini minimal daya listrik rumah untuk bisa charger mobil listrik, 3 December 2024", "url": "https://www.cnbcindonesia.com/news/20241203134507-4-592987/catat-ini-minimal-daya-listrik-rumah-untuk-bisa-charger-mobil-listrik",
     "what": "PLN: 7,700 VA for home charging, and charging is done at night", "terms": "Cited"},
    {"id": "icct-charge", "name": "ICCT, Charging Indonesia's Vehicle Transition, February 2024", "url": "https://theicct.org/wp-content/uploads/2024/02/ID-88-%E2%80%93-Indonesia-charging_final2.pdf",
     "what": "Portable chargers taken as 2.2 kW", "terms": "Cited"},
    {"id": "installer-va", "name": "Titantek (an installer), Berapa watt charging mobil listrik di rumah, 12 August 2026", "url": "https://titantek.id/artikel/berapa-watt-charging-mobil-listrik-rumah/",
     "what": "What a portable charger needs from a house", "terms": "Cited"},
    {"id": "wuling-2200", "name": "Kompas.com, Mengecas baterai Wuling Air ev di rumah butuh daya minimal 2.200 W, 14 July 2022", "url": "https://otomotif.kompas.com/read/2022/07/14/114200515/mengecas-baterai-wuling-air-ev-di-rumah-butuh-daya-minimal-2.200-w",
     "what": "Wuling's minimum for charging at home", "terms": "Cited"},
    {"id": "atto-wall", "name": "detikOto, BYD Atto 1 dijual tanpa wall charger, 15 August 2025", "url": "https://oto.detik.com/mobil-listrik/d-8062154/byd-atto-1-dijual-tanpa-wall-charger-segini-tambah-biaya-kalau-mau-pasang",
     "what": "The price of the Atto 1's wall charger", "terms": "Cited"},
    {"id": "atto-time", "name": "detikOto, BYD Atto 1 jadi mobil pertama, 6 October 2025", "url": "https://oto.detik.com/mobil-listrik/d-8147716/byd-atto-1-jadi-mobil-pertama-fitur-fiturnya-emang-sesuai-banget",
     "what": "How long a full charge takes on the portable charger", "terms": "Cited"},
    {"id": "public-use", "name": "Periskop, Konsumsi SPKLU tembus 62,4 juta kWh, 7 August 2026", "url": "https://periskop.id/otomotif/20260807/konsumsi-spklu-tembus-624-juta-kwh-pln-perluas-jaringan-mobil-listrik",
     "what": "Electricity used at public chargers", "terms": "Cited"},
    {"id": "fe", "name": "US Department of Energy and EPA, fueleconomy.gov vehicle data, downloaded 4 November 2026", "url": "https://www.fueleconomy.gov/feg/ws/index.shtml",
     "what": "Official energy figures for every model, petrol and electric", "terms": "US government work"},
    {"id": "tcl", "name": "US EPA, Data on Cars Used for Testing Fuel Economy, model years 2024 to 2026", "url": "https://www.epa.gov/compliance-and-fuel-economy-data/data-cars-used-testing-fuel-economy",
     "what": "Each test's weight, road-load coefficients and measured result", "terms": "US government work"},
    {"id": "cycles", "name": "US EPA, Dynamometer Drive Schedules", "url": "https://www.epa.gov/vehicle-and-fuel-emissions-testing/dynamometer-drive-schedules",
     "what": "Second-by-second speed traces of the city and highway tests", "terms": "US government work"},
    {"id": "thomas", "name": "Thomas (Oak Ridge National Laboratory), Drive Cycle Powertrain Efficiencies and Trends Derived from EPA Vehicle Dynamometer Results, SAE, 2014", "url": "https://www.osti.gov/biblio/1159471",
     "what": "The method for energy at the wheels, and the figure our code had to reproduce", "terms": "Cited"},
    {"id": "emission-cap", "name": "ESDM, Keputusan Menteri ESDM Nomor 14.K/TL.04/MEM.L/2023, technical approval of the upper limits on "
     "greenhouse gas emissions (PTBAE) of coal power plants connected to PLN's grid, first phase, 13 January 2023, annex",
     "url": "https://jdih.esdm.go.id/dokumen/view?id=2365",
     "what": "ESDM's emission caps for coal plants, 2023 to 2024, by plant size", "terms": "Government decision; cited"},
    {"id": "emission-cap-press", "name": "Kontan, Kementerian ESDM mulai berlakukan tingkat emisi GRK PLTU tahun ini, 24 January 2023", "url": "https://industri.kontan.co.id/news/kementerian-esdm-mulai-berlakukan-tingkat-emisi-grk-pltu-tahun-ini",
     "what": "The same caps, as Kontan reported them", "terms": "Cited"},
    {"id": "va-kompas", "name": "Kompas, Charge mobil listrik di rumah, ini daya listrik minimalnya, 10 September 2025", "url": "https://otomotif.kompas.com/read/2025/09/10/130100415/charge-mobil-listrik-di-rumah-ini-daya-listrik-minimalnya",
     "what": "PLN's recommended minimum for home charging", "terms": "Cited"},
    {"id": "charger-private", "name": "Kompas, Rasio mobil listrik dan SPKLU di Indonesia mulai merenggang, 8 September 2026", "url": "https://otomotif.kompas.com/read/2026/09/08/071442515/rasio-mobil-listrik-dan-spklu-di-indonesia-mulai-merenggang",
     "what": "PLN's charger count leaves out private ones", "terms": "Cited"},
    {"id": "carvaganza", "name": "Carvaganza, Beli Atto 1 tidak termasuk charger di rumah, 18 August 2025", "url": "https://carvaganza.com/beli-atto-1-tidak-termasuk-charger-di-rumah-byd-tawarkan-beli-terpisah/",
     "what": "What fitting a wall charger and a bigger connection cost", "terms": "Cited"},
    {"id": "viva-roof", "name": "VIVA, Seberapa efisien pasang panel surya di rumah untuk mengecas mobil listrik, 23 February 2026", "url": "https://www.viva.co.id/otomotif/1881849-seberapa-efisien-pasang-panel-surya-di-rumah-untuk-mengecas-mobil-listrik",
     "what": "A second estimate of what panels for a car cost", "terms": "Cited"},
    {"id": "dpr-roof", "name": "DPR research centre, Isu Sepekan on the rooftop solar rule, February 2024", "url": "https://berkas.dpr.go.id/pusaka/files/isu_sepekan/Isu%20Sepekan---V-PUSLIT-Februari-2024-245.pdf",
     "what": "Why the 2024 rooftop rule changed", "terms": "Cited"},
    {"id": "doe-gas", "name": "US Department of Energy and EPA, Where the Energy Goes: Gasoline Vehicles, read 4 November 2026", "url": "https://www.fueleconomy.gov/feg/atv.shtml",
     "what": "The official range for petrol cars; where the losses go", "terms": "US government work"},
    {"id": "doe-ev", "name": "US Department of Energy and EPA, All-Electric Vehicles, read 4 November 2026", "url": "https://www.fueleconomy.gov/feg/evtech.shtml",
     "what": "The official figure for electric cars; no tailpipe", "terms": "US government work"},
    {"id": "doe-hot", "name": "US Department of Energy and EPA, Fuel Economy in Hot Weather, read 4 November 2026", "url": "https://www.fueleconomy.gov/feg/hotweather.shtml",
     "what": "What air conditioning does in very hot weather", "terms": "US government work"},
    {"id": "doe-tests", "name": "US Department of Energy and EPA, Detailed Test Information, read 4 November 2026", "url": "https://www.fueleconomy.gov/feg/fe_test_schedules.shtml",
     "what": "The conditions of the air-conditioning test", "terms": "US government work"},
    {"id": "epa-range", "name": "US EPA, Fuel Economy and EV Range Testing, read 4 November 2026", "url": "https://www.epa.gov/greenvehicles/fuel-economy-and-ev-range-testing",
     "what": "The energy in a gallon of petrol, in kWh", "terms": "US government work"},
    {"id": "aaa", "name": "AAA, Electric Vehicle Range Testing, 2019", "url": "https://newsroom.aaa.com/wp-content/uploads/2019/06/AAA-Electric-Vehicle-Range-Testing-Report.pdf",
     "what": "Five electric cars in a lab at 95°F, with and without air conditioning", "terms": "Cited"},
    {"id": "tomtom", "name": "TomTom Traffic Index, Jakarta, read 4 November 2026", "url": "https://www.tomtom.com/traffic-index/city/jakarta/",
     "what": "How long 10 km takes in central Jakarta", "terms": "Cited"},
    {"id": "pln-stat-2024", "name": "PLN, Statistics PLN 2024", "url": "https://www.pln.co.id/webapi/media/file/webkorp/asset/Statistik2024.pdf",
     "what": "Gas and oil burned by PLN's power plants, and the electricity they made", "terms": "Cited"},
    {"id": "pln-stat", "name": "PLN, Statistics PLN 2025", "url": "https://www.pln.co.id/webapi/media/file/webkorp/asset/Statistik-2025-2907.pdf",
     "what": "All the electricity PLN sold in 2025", "terms": "Cited"},
    {"id": "chargers", "name": "DataIndonesia.id, Provinsi dengan jumlah mesin SPKLU terbanyak per 3 November 2026, from ESDM's data", "url": "https://dataindonesia.id/energi-sda/detail/provinsi-dengan-jumlah-mesin-spklu-terbanyak-di-indonesia-per-3-november-2026-jakarta-nomor-1",
     "what": "Public charging machines, province by province", "terms": "Cited"},
    {"id": "charger-pln", "name": "Akurat.co, SPKLU PLN tembus 5.081 unit, 13 September 2026", "url": "https://www.akurat.co/riil/890151/spklu-pln-tembus-5-081-unit-signature-andara-resmi-beroperasi",
     "what": "PLN's own count of chargers", "terms": "Cited"},
    {"id": "ratio-esdm", "name": "Uzone, 4 ribu SPKLU harus bisa menampung 119 ribu mobil listrik, 28 April 2026, quoting ESDM", "url": "https://uzone.id/4-ribu-spklu-harus-bisa-menampung-119-ribu-unit-mobil-listrik-di-ri",
     "what": "ESDM's count of electric cars and its cars-per-charger ratio", "terms": "Cited"},
    {"id": "ratio-bkpm", "name": "Republika, Rasio satu SPKLU untuk 47 kendaraan listrik, 8 September 2026", "url": "https://ekonomi.republika.co.id/berita/tl1odl349/rasio-satu-spklu-untuk-47-kendaraan-listrik-pemerintah-khawatirkan-bom-waktu",
     "what": "An investment ministry official's ratio", "terms": "Cited"},
    {"id": "cars-kemenperin", "name": "Kompas.com, Populasi kendaraan listrik Indonesia sudah tembus ratusan ribu unit, 16 August 2026", "url": "https://otomotif.kompas.com/read/2026/08/16/080100615/populasi-kendaraan-listrik-indonesia-sudah-tembus-ratusan-ribu-unit",
     "what": "The industry ministry's count of electric cars", "terms": "Cited"},
    {"id": "charger-plan", "name": "CNN Indonesia, Jumlah SPKLU khusus mobil listrik kini tembus 4.892 unit, 10 May 2026", "url": "https://www.cnnindonesia.com/otomotif/20260510172527-603-1357146/jumlah-spklu-khusus-mobil-listrik-kini-tembus-4892-unit/amp",
     "what": "The government's target for chargers in 2030", "terms": "Cited"},
    {"id": "lebaran-day", "name": "RRI, PLN catat rekor transaksi SPKLU saat mudik Lebaran 2026, 29 March 2026", "url": "https://rri.co.id/bandar-lampung/arus-mudikbalik/2293701/pln-catat-rekor-transaksi-spklu-saat-mudik-lebaran-2026",
     "what": "The busiest charging day at Lebaran 2026, against the year before", "terms": "Cited"},
    {"id": "lebaran-routes", "name": "Pikiran Lampung, Rekor baru transaksi SPKLU PLN, 29 March 2026", "url": "https://www.pikiranlampung.com/2026/03/rekor-baru-transaksi-spklu-pln-melonjak.html",
     "what": "Chargers on the main holiday routes", "terms": "Cited"},
    {"id": "sales-2025", "name": "Jawa Pos, Penjualan mobil listrik meledak, 13 January 2026, from Gaikindo", "url": "https://www.jawapos.com/bisnis/2601130201/penjualan-mobil-listrik-meledak-141-persen-terjual-103931-unit-pada-2025",
     "what": "Electric cars' share of new cars in 2025", "terms": "Cited"},
    {"id": "sales-2026", "name": "Jawa Pos, 5 mobil listrik terlaris di Indonesia Januari hingga September 2026, 28 October 2026, from Gaikindo", "url": "https://www.jawapos.com/otomotif/2610270497/5-mobil-listrik-terlaris-di-indonesia-januari-hingga-september-2026",
     "what": "Electric cars sold in the first nine months of 2026", "terms": "Cited"},
    {"id": "market-2026", "name": "Gaikindo, Whole sales Januari-September 2026, 7 October 2026", "url": "https://www.gaikindo.or.id/whole-sales-januari-september-2026-toyota-teratas-byd-masuk-lima-besar/",
     "what": "All new cars sold in the first nine months of 2026", "terms": "Cited"},
    {"id": "atto-price", "name": "BYD Indonesia, price list, June 2026, read 4 November 2026", "url": "https://www.byd.com/id/pricelist",
     "what": "The Atto 1's price and battery", "terms": "Cited"},
    {"id": "brio-price", "name": "Honda Indonesia, Brio variants, read 4 November 2026", "url": "https://www.honda-indonesia.com/Brio/variant",
     "what": "The Honda Brio's recommended on-the-road Jakarta price, cheapest version", "terms": "Cited"},
    {"id": "aira-price", "name": "Otosia, Harga mobil Wuling Aira EV, 15 October 2026", "url": "https://otosia.liputan6.com/otosia/read/8313554/harga-mobil-wuling-aira-ev",
     "what": "The Wuling Aira ev's price", "terms": "Cited"},
    {"id": "incentive-end", "name": "CNN Indonesia, Daftar insentif mobil listrik yang disetop, 6 January 2026", "url": "https://www.cnnindonesia.com/otomotif/20260106152925-603-1314149/daftar-insentif-mobil-listrik-yang-disetop-tak-berlaku-tahun-ini",
     "what": "The tax breaks that ended with 2025", "terms": "Cited"},
    {"id": "incentive-new", "name": "Kompas.id, Kemenperin dorong insentif mobil hibrida dan REEV, 22 October 2026", "url": "https://www.kompas.id/artikel/kemenperin-dorong-insentif-mobil-hibrida-dan-reev",
     "what": "The promised new tax break had no rule by mid-October 2026", "terms": "Cited"},
    {"id": "odd-even", "name": "Kompas.com, Mobil listrik tetap bebas ganjil genap di Jakarta, 5 May 2026", "url": "https://otomotif.kompas.com/read/2026/05/05/130100315/mobil-listrik-tetap-bebas-ganjil-genap-di-jakarta",
     "what": "Jakarta's odd-even exemption", "terms": "Cited"},
    {"id": "road-tax", "name": "Kompas.com, Kendaraan listrik di Jakarta tetap bebas pajak dan ganjil genap, 5 May 2026", "url": "https://megapolitan.kompas.com/read/2026/05/05/09130881/kendaraan-listrik-di-jakarta-tetap-bebas-pajak-dan-ganjil-genap",
     "what": "Jakarta's regional vehicle taxes", "terms": "Cited"},
    {"id": "target", "name": "ESDM press release, Ini target pemerintah untuk populasi kendaraan listrik di tahun 2030, 22 May 2024", "url": "https://www.esdm.go.id/id/media-center/arsip-berita/ini-target-pemerintah-untuk-populasi-kendaraan-listrik-di-tahun-2030",
     "what": "The government's target of two million electric cars by 2030", "terms": "Cited"},
    {"id": "wb-pv", "name": "World Bank and ESMAP, Global Photovoltaic Power Potential by Country, June 2020", "url": "https://documents1.worldbank.org/curated/en/466331592817725242/pdf/Global-Photovoltaic-Power-Potential-by-Country.pdf",
     "what": "What a kilowatt of panels makes in a day in Indonesia", "terms": "Cited"},
    {"id": "gsa", "name": "World Bank and Solargis, Global Solar Atlas, data updated 1 April 2026, read 4 November 2026", "url": "https://globalsolaratlas.info/",
     "what": "What a kilowatt of panels makes in a year, in Jakarta and Surabaya", "terms": "Cited"},
    {"id": "roof-price", "name": "PT ICA (an installer), Biaya pasang PLTS atap rumah, 8 June 2026", "url": "https://ica.id/biaya-pasang-plts-atap-rumah-estimasi-roi/",
     "what": "What a home rooftop system costs, without a battery", "terms": "Cited"},
    {"id": "roof-kit", "name": "Suryaqua (a seller), Harga paket PLTS rumah lengkap 2026, 6 May 2026", "url": "https://suryaqua.com/2026/05/06/harga-paket-plts-rumah-lengkap-2026/",
     "what": "A home package, itemised: the size of its panels", "terms": "Cited"},
    {"id": "roof-rule", "name": "ESDM Regulation 2/2024 on rooftop solar", "url": "https://jdih.esdm.go.id/common/dokumen-external/Permen%20ESDM%20Nomor%202%20Tahun%202024.pdf",
     "what": "Power sent to the grid does not count on the bill; applications in January or July only", "terms": "Cited"},
    {"id": "roof-quota", "name": "Bloomberg Technoz, Kuota PLTS atap 2026 sudah habis, 17 April 2026, quoting the solar industry association", "url": "https://www.bloombergtechnoz.com/detail-news/106407/kuota-plts-atap-2026-sudah-habis-bakal-ditambah-500-mw-lagi",
     "what": "This year's quota, reported as fully taken", "terms": "Cited"},
    {"id": "roof-count", "name": "Bloomberg Technoz, Kapasitas terpasang PLTS atap RI, 21 April 2026, citing PLN's data", "url": "https://www.bloombergtechnoz.com/detail-news/106705/kapasitas-terpasang-plts-atap-ri-853-mw-antrean-ditaksir-1-5-gw/2",
     "what": "How many PLN customers have rooftop panels", "terms": "Cited"},
    {"id": "roof-car", "name": "Masko Electrical (an installer), PLTS atap dan mobil listrik, 15 July 2026", "url": "https://www.maskoelectrical.com/post/plts-atap-mobil-listrik-panduan",
     "what": "An installer's advice on charging a car from the roof", "terms": "Cited"},
    {"id": "iesr-night", "name": "Kontan, IESR: untungkan PLN, beleid PLTS atap turunkan minat pelanggan rumah tangga, 23 February 2024", "url": "https://industri.kontan.co.id/news/iesr-untungkan-pln-beleid-plts-atap-turunkan-minat-pelanggan-rumah-tangga",
     "what": "IESR on panels by day and homes by night", "terms": "Cited"},
    {"id": "batt-price", "name": "Builder.id, Tips memilih baterai PLTS, 2 June 2026", "url": "https://www.builder.id/tips-memilih-baterai-plts/",
     "what": "What a home battery costs per kWh", "terms": "Cited"},
    {"id": "dki-inventory", "name": "DLH DKI Jakarta with Vital Strategies, Laporan Inventarisasi Emisi Pencemar Udara DKI Jakarta 2020 "
     "(base year 2018), read 6 November 2026", "url": "https://rendahemisi.jakarta.go.id/page/downloadContentFile/173",
     "what": "Jakarta's nitrogen oxides by source and by vehicle type, pages 4, 37 and 39", "terms": "Government publication; cited"},
    # the record behind the Sunday fine-dust figure, which this case reads from the transport case's results (street());
    # the entry follows that case's own record of the data set (cases/transport/pipeline/air_checks.py)
    {"id": "embassy-pm25", "name": "US Embassy Jakarta, PM2.5 monitors (AirNow), Jakarta Central and Jakarta South, from OpenAQ's "
     "archive, as used in openstudy.id's transport study", "url": "https://explore.openaq.org/locations/8637",
     "what": "Fine dust in Jakarta's air by day, behind the Sunday comparison", "terms": "US public domain, as listed by OpenAQ"},
]


def q(key: str, source: str, file: str, quote: str, en: str | None = None) -> dict:
    d = {"key": key, "source": source, "file": file, "quote": quote}
    if en:
        d["en"] = en
    return d


EV = "ev-2026-11/"
# saved on 6 November 2026, for the sources that replaced weaker ones
REVIEW = "review-2026-11-06/"


ICCT_TXT = "icct-lca-indonesia-2023.txt"
HEESI_TXT = "heesi-2025.txt"

QUOTES = [
    # --- what comparable cars use and emit: the ICCT's real-world table and its results
    q("icct-km", "icct", ICCT_TXT, "average annual mileage is assumed to be 13,600 km"),
    q("icct-sold", "icct", ICCT_TXT, "Life-cycle GHG emissions of A segment gasoline ICEVs and BEVs sold in Indonesia in 2023."),
    q("icct-life", "icct", ICCT_TXT, "lifetime of 18 years, this results in a lifetime mileage of 244,800 km"),
    q("icct-brio", "icct", ICCT_TXT, "Gasoline ICEV Honda Brio 5.4 a MIDC 7.4 — 2.4"),
    q("icct-rush", "icct", ICCT_TXT, "Gasoline ICEV Toyota Rush 6.9 c NEDC 9.4 — 3.0"),
    q("icct-innova", "icct", ICCT_TXT, "Gasoline ICEV Toyota Innova 9.1 h NEDC 12.5 — 4.0"),
    q("icct-air", "icct", ICCT_TXT, "BEV Wuling Air EV — 13.9 b"),
    q("icct-air-mj", "icct", ICCT_TXT, "13.9 b 0.5"),
    q("icct-kona", "icct", ICCT_TXT, "BEV Hyundai Kona 14.3 f WLTP — 17.0 0.6"),
    q("icct-e6", "icct", ICCT_TXT, "BEV BYD e6 19.7 i WLTP — 23.4 0.8"),
    q("icct-g-petrol", "icct", ICCT_TXT,
      "The life-cycle GHG emissions of gasoline ICEVs are estimated to be 246 g CO2 eq./km for A segment cars, 316 g CO2 eq./km "
      "for SUVs, and 420 g CO2 eq./km for MPVs."),
    q("icct-g-ev", "icct", ICCT_TXT,
      "108–127 g CO2 eq./km for A segment cars, 145–167 g CO2 eq./km for SUVs, and 194–224 g CO2 eq./km for MPVs."),
    q("icct-battery", "icct", ICCT_TXT,
      "For A segment cars, SUVs, and MPVs, battery manufacturing corresponds to 6 g CO2 eq./km, 9 g CO2 eq./km, and 16 g CO2 eq./km, respectively."),
    q("icct-replace", "icct", ICCT_TXT,
      "Even in this case, the life-cycle GHG emissions of BEVs would be 44%–52% lower than gasoline cars under the Baseline "
      "scenario and 50%–53% lower under the Net-zero 2060 scenario."),
    q("icct-outlast", "icct", ICCT_TXT, "This study assumes batteries last longer than the lifetime of vehicles."),
    q("icct-47-49", "icct", ICCT_TXT, "BEV emissions are 47%–49% lower than for comparable gasoline cars under the Baseline scenario and 54%–56% lower under the Net-zero 2060 scenario."),
    q("icct-2030", "icct", ICCT_TXT, "For vehicles sold in 2030, the life-cycle emissions"),
    q("icct-renew", "icct", ICCT_TXT, "Once fully powered by renewable electricity, they would have 85%–89% lower emissions than gasoline vehicles."),
    q("icct-737", "icct", ICCT_TXT, "Baseline 737 2023–2040 electricity mix"),
    q("icct-plan", "icct", ICCT_TXT,
      "Until 2030, the “optimal scenario” in the Rencana Usaha Penyediaan Tenaga Listrik, the National Electricity Supply Business "
      "Plan 2021-2030 (Government of Indonesia and PLN, 2021), projects attaining a 23% share of renewables."),
    q("icct-loss", "icct", ICCT_TXT, "it includes transmission and distribution losses of 8.6%"),
    q("icct-coal", "icct", ICCT_TXT, "Coal 1001"),
    q("icct-oil", "icct", ICCT_TXT, "Oil 840"),
    q("icct-gas", "icct", ICCT_TXT, "Natural gas 469"),
    q("icct-geo", "icct", ICCT_TXT, "Geothermal 45"),
    q("icct-chg15", "icct", ICCT_TXT, "adding 15% due to charging losses"),
    q("icct-charging", "icct", ICCT_TXT, "Energy losses during vehicle charging are already accounted for in the real-world electricity consumption values"),
    # --- coal behind a unit of electricity: PLN's own plants, the energy ministry's handbook
    q("heesi-coal", "heesi-2025", HEESI_TXT, "2024 71,719,964 2,682,044 227 190,671 460,624 990,980"),
    q("heesi-table", "heesi-2025", HEESI_TXT, "6.4.7 Fuel Consumption of PLN Power Plant"),
    q("cap-hi", "emission-cap-press", EV + "kontan-emisi-pltu.html", "dengan nilai PTBAE sebesar 1,297 ton CO2e/MWh."),
    q("cap-lo", "emission-cap-press", EV + "kontan-emisi-pltu.html", "dengan nilai PTBAE sebesar 0,911 ton CO2e /MWh."),
    # the decision itself is a scan with no text layer: these are read from its OCR text, checked by eye against the page images
    q("cap-hi-kepmen", "emission-cap", REVIEW + "kepmen-esdm-14k-2023-ptbae.ocr.txt", "dan Mulut Tambang 25 MW <x <100 MW 1,297 1,297"),
    q("cap-lo-kepmen", "emission-cap", REVIEW + "kepmen-esdm-14k-2023-ptbae.ocr.txt", "Nonmulut Tambang x > 400 MW 0,911 0,911"),
    q("cap-years", "emission-cap", REVIEW + "kepmen-esdm-14k-2023-ptbae.ocr.txt", "untuk kurun waktu tahun 2023 sampai dengan tahun 2024"),
    q("cap-date", "emission-cap", REVIEW + "kepmen-esdm-14k-2023-ptbae.ocr.txt", "NOMOR : 14.K/TL.04/MEM.L/2023 TANGGAL : 13 Januari 2023"),
    # Jakarta's inventory of nitrogen oxides (its figures are read by the air study from its own inputs; quoted here for the link)
    q("dki-nox", "dki-inventory", REVIEW + "dki-inventory-2020.txt", "Beban emisi Nitrogen Oksida (NOx) sebesar 106.068 ton/tahun"),
    q("dki-road", "dki-inventory", REVIEW + "dki-inventory-2020.txt", "moda transportasi darat sebesar 89% dengan total emisi 68.694 ton/tahun"),
    q("dki-trucks", "dki-inventory", REVIEW + "dki-inventory-2020.txt", "Mobil beban/Truk adalah kontributor terbesar beban emisi NOx yaitu sebesar 66,7%"),
    q("dki-moto-bus", "dki-inventory", REVIEW + "dki-inventory-2020.txt", "Sepeda motor dan Mobil Bus-Solar berkontribusi sebesar 14,11% dan 12,76%"),
    q("heesi-loss-2024", "heesi-2025", HEESI_TXT, "20244) 23.93 51.70 64.05 61,288 8.58 68,219"),
    q("heesi-perf", "heesi-2025", HEESI_TXT, "6.4.8 Electricity System Performance"),
    q("pln24-note", "pln-stat-2024", EV + "pln-statistik-2024-edition-2025.raw.txt", "Consumption of fuel from power plant owned by PLN, Leased, IPP and Project"),
    q("pln24-java-coal", "pln-stat-2024", EV + "pln-statistik-2024-edition-2025.txt", "511.106,95 52.317.942,34"),
    q("pln24-java-gen", "pln-stat-2024", EV + "pln-statistik-2024-edition-2025.txt", "Jawa 5.169,53 904,56 28,81 93.315,49"),
    q("pln25-r1", "pln-stat", EV + "pln-statistik-2025-edition-2026-07-29.txt", "R-1 84.522.694"),
    q("pln25-r2", "pln-stat", EV + "pln-statistik-2025-edition-2026-07-29.txt", "R-2 2.365.289"),
    q("pln25-r3", "pln-stat", EV + "pln-statistik-2025-edition-2026-07-29.txt", "R-3 511.665"),
    q("pln25-r3def", "pln-stat", EV + "pln-statistik-2025-edition-2026-07-29.raw.txt", "R-3 (6.600 VA - 200 kVA)"),
    q("upg-promo", "upgrade", EV + "detik-tambah-daya-50-2026-10-22.html", "Promo berlangsung mulai 22 Oktober hingga 4 November 2026."),
    q("hcs3-disc", "hcs3", EV + "pikiranlampung-hcs3-2026-10-31.html", "memberikan diskon 50 persen biaya penyambungan"),
    q("hcs3-fee", "hcs3", EV + "pikiranlampung-hcs3-2026-10-31.html", "biaya penyambungan belum termasuk biaya NIDI, SLO, token perdana, PPN"),
    q("va-kompas", "va-kompas", EV + "kompas-daya-minimal-charge-2025-09-10.html", "PLN menyarankan daya listrik minimal 7.700 Volt Ampere (VA)"),
    q("va-7000", "va-7700", EV + "cnbc-minimal-daya-charger-2024-12-03.html", "rata-rata sekitar 7.000 VA"),
    q("port-range", "installer-va", EV + "titantek-berapa-watt-charging-2026-08-12.html", "membutuhkan sekitar 2.200 sampai 3.500 watt"),
    q("wall-7kw", "installer-va", EV + "titantek-berapa-watt-charging-2026-08-12.html", "Wall charger 7kW 7.000 watt 7.700 VA"),
    q("air-price", "aira-price", EV + "otosia-wuling-aira-harga-2026-10-15.html", "Air EV Lite 200 km Rp 214 jutaan"),
    q("brio-lo", "brio-price", EV + "honda-brio-variant-2026-11-04.html", "170.400.000"),
    q("brio-otr", "brio-price", EV + "honda-brio-variant-2026-11-04.html", "Harga yang tertera adalah harga rekomendasi untuk OTR Jakarta"),
    q("aira-diff", "aira-price", EV + "otosia-wuling-aira-harga-2026-10-15.html", "Keduanya model berbeda yang dijual bersamaan."),
    q("chg-private", "charger-private", EV + "kompas-rasio-spklu-merenggang-2026-09-08.html", "hanya milik PLN, belum termasuk yang dibangun oleh pihak swasta."),
    q("wall-fit", "carvaganza", EV + "carvaganza-atto1-charger-2025-08-18.html", "instalasi, penanaman kabel, dan penambahan daya listrik yang biasanya Rp7–8 juta."),
    q("viva-kw", "viva-roof", EV + "viva-panel-surya-mobil-listrik-2026-02-23.html", "sistem PLTS berkapasitas sekitar 1,5–2 kWp"),
    q("viva-rp", "viva-roof", EV + "viva-panel-surya-mobil-listrik-2026-02-23.html", "Rp60 jutaan hingga Rp90 jutaan"),
    q("roof-more", "roof-quota", EV + "bloombergtechnoz-kuota-plts-habis-2026-04-17.html", "ada penambahan sekitar 400—500 MW lagi"),
    q("roof-left", "roof-count", EV + "bloombergtechnoz-plts-853mw-p2-2026-04-21.html", "sisa kuota sekitar 130 MW"),
    q("dpr-roof", "dpr-roof", EV + "dpr-puslit-permen-plts-atap-2024-02.txt", "dianggap tidak ekonomis dan membebani keuangan negara"),
    q("doe-12-30", "doe-gas", EV + "doe-where-energy-goes-gas-2026-11-04.html", "Only about 12%–30% of the energy from the fuel you put in a conventional vehicle is used to move it down the road"),
    q("doe-heat", "doe-gas", EV + "doe-where-energy-goes-gas-2026-11-04.html", "most of the fuel's energy is lost in the engine, primarily as heat."),
    q("doe-brake", "doe-gas", EV + "doe-where-energy-goes-gas-2026-11-04.html", "is lost as heat through friction at the brakes."),
    q("doe-regen", "doe-gas", EV + "doe-where-energy-goes-gas-2026-11-04.html", "use regenerative braking to recover some braking energy that would otherwise be lost."),
    q("doe-ev-77", "doe-ev", EV + "doe-all-electric-2026-11-04.html", "EVs convert over 77% of the electrical energy from the grid to power at the wheels."),
    q("doe-tail", "doe-ev", EV + "doe-all-electric-2026-11-04.html", "EVs emit no tailpipe pollutants, although the power plant producing the electricity may emit them."),
    q("doe-ac", "doe-hot", EV + "doe-hot-weather-2026-11-04.html", "Under very hot conditions, AC use can reduce a conventional vehicle's fuel economy by more than 25%"),
    q("doe-ac-ev", "doe-hot", EV + "doe-hot-weather-2026-11-04.html", "The AC's effect on hybrids, plug-in hybrids, and electric vehicles (EVs) can be even larger on a percentage basis."),
    q("doe-hot-test", "doe-tests", EV + "doe-test-schedules-2026-11-04.html", "Air Conditioning: Account for air conditioning use under hot outside conditions (95°F sun load)."),
    q("epa-337", "epa-range", EV + "epa-ev-range-testing-2026-11-04.html", "A gallon of gasoline has the energy equivalent of 33.7 kilowatt-hours of electricity."),
    q("aaa-17", "aaa", EV + "aaa-ev-range-2019.txt", "an ambient temperature of 95°F resulted in a 17 percent decrease of both combined driving range and combined equivalent fuel economy (when compared to testing conducted at 75°F)."),
    q("aaa-5", "aaa", EV + "aaa-ev-range-2019.txt", "an ambient temperature of 95°F resulted in a 4 percent decrease of combined driving range and a 5 percent decrease of combined equivalent fuel economy"),
    q("aaa-cars", "aaa", EV + "aaa-ev-range-2019.txt", "five (5) battery electric vehicles"),
    q("tomtom-10", "tomtom", EV + "tomtom-jakarta-2026-11-04.html", "Average travel time for a 10 km drive 26 min 19 s"),
    q("tomtom-rush", "tomtom", EV + "tomtom-jakarta-2026-11-04.html", "Average speed during rush hour 17.8 km/h"),
    q("icct-t8", "icct", ICCT_TXT, "Fossil gasoline Fossil 32.1 19.9 0 73.4"),
    q("icct-wtt", "icct", ICCT_TXT, "the upstream WTT emissions, which mostly correspond to petroleum extraction, processing, and transport"),
    q("icct-batt", "icct", ICCT_TXT, "a GHG emissions factor of 56 kg CO2 eq. per kWh of battery capacity."),
    q("icct-lfp", "icct", ICCT_TXT, "lithium iron phosphate (LFP)-based batteries produced in China"),
    q("icct-t3-brio", "icct", ICCT_TXT, "Honda Brio 65 920 3.5"),
    q("icct-t3-air", "icct", ICCT_TXT, "Wuling Air EV 30 890 2.8"),
    q("thomas-leaf", "thomas", EV + "thomas-2014.txt", "The net efficiency over the city cycle is approximately 94% (5762 kJ / 6152 kJ)"),
    q("thomas-again", "thomas", EV + "thomas-2014.txt", "a large amount of braking energy is recaptured and used a second time to propel the vehicle"),
    q("esdm-coal", "heesi-2025", HEESI_TXT, "Average Coal Ton 3.4554"),
    q("esdm-premium", "heesi-2025", HEESI_TXT, "Premium Kilo Liter 5.8275"),
    q("esdm-elec", "heesi-2025", HEESI_TXT, "Electric Power MWh 0.6130"),
    q("esdm-gas", "heesi-2025", HEESI_TXT, "Natural Gas MSCF 0.1796"),
    q("esdm-gasoil", "heesi-2025", HEESI_TXT, "Gasoil Kilo Liter 6.4871"),
    q("pln24-fuel", "pln-stat-2024", EV + "pln-statistik-2024-edition-2025.txt", "990.980,06 - 3.863.922,58 71.719.963,71 460.624,19"),
    q("pln24-gen", "pln-stat-2024", EV + "pln-statistik-2024-edition-2025.txt", "Indonesia 9.824,19 1.507,23 145,51 116.622,40 2.838,87 38.192,33 4.230,97 3.374,53 7.872,44"),
    q("heesi-gen", "heesi-2025", HEESI_TXT, "2024 11.656 4.231 14 7.037 114.158 59 2.084"),
    q("heesi-loss", "heesi-2025", HEESI_TXT, "transmission and distribution losses were maintained at 8.3%"),
    # --- what you pay: tariffs, the night discount, public chargers, the pump (November 2026)
    q("tar-list", "tariff", EV + "kompastv-tarif-listrik-2026-10-26.html",
      "Tarif Listrik Rumah Tangga Bersubsidi 450 VA: Rp415 per kWh 900 VA: Rp605 per kWh Tarif Listrik Rumah Tangga Nonsubsidi 900 VA (RTM): Rp1.352 per kWh 1.300 VA: Rp1.444,70 per kWh 2.200 VA: Rp1.444,70 per kWh 3.500–5.500 VA: Rp1.699,53 per kWh 6.600 VA ke atas: Rp1.699,53 per kWh"),
    q("tar-quarter", "tariff", EV + "kompastv-tarif-listrik-2026-10-26.html", "Pemerintah tidak menaikkan tarif listrik pada periode tersebut."),
    q("tar-pln", "tariff-pln", EV + "kontan-pln-tarif-tak-naik-2026-11-03.html", "Untuk periode Oktober-Desember 2026, tarif listrik tetap dan tidak mengalami perubahan dari periode sebelumnya"),
    q("night-30", "night", EV + "liputan6-hcs-ultima-2026-08-02.html",
      "pelanggan HCS Ultima berhak mendapatkan diskon tarif listrik sebesar 30% untuk pengisian daya kendaraan listrik pada pukul 22.00 hingga 05.00 WIB yang berlaku hingga 31 Desember 2026."),
    q("hcs-price", "hcs-use", EV + "situsenergi-hcs-semester1-2026-08-06.html",
      "PLN juga menawarkan program HCS Ultima dengan harga pemasangan mulai Rp11,7 juta, bonus voucher listrik hingga Rp1,3 juta, serta diskon tarif listrik 30 persen untuk pengisian daya pada pukul 22.00–05.00 WIB hingga 31 Desember 2026."),
    q("hcs-n", "hcs-use", EV + "situsenergi-hcs-semester1-2026-08-06.html", "lebih dari 92 ribu pelanggan telah memanfaatkan layanan pengisian daya kendaraan listrik di rumah hingga Juni 2026."),
    q("hcs-gwh", "hcs-use", EV + "situsenergi-hcs-semester1-2026-08-06.html", "Pada Semester I 2026, konsumsi listrik mencapai 110,55 gigawatt hour (GWh), naik 93,59 persen dibandingkan 57,12 GWh pada periode yang sama tahun sebelumnya."),
    q("hcs3-until", "hcs3", EV + "pikiranlampung-hcs3-2026-10-31.html", "Program ini berlaku hingga 31 Desember 2026."),
    q("hcs3-50", "hcs3", EV + "pikiranlampung-hcs3-2026-10-31.html", "Sementara untuk program diskon 50 persen tambah daya hanya berlaku untuk tambah daya dengan tujuan 1 fasa 7.700 VA"),
    q("upg-cost", "upgrade", EV + "detik-tambah-daya-50-2026-10-22.html", "pelanggan dengan daya awal 1.300 VA yang ingin menambah daya menjadi 7.700 VA cukup membayar Rp 3.100.800. Nilai tersebut lebih hemat 50% dibandingkan biaya tambah daya normal sebesar Rp 6.201.600."),
    q("spklu-price", "pln-ev", EV + "pln-informasi-kendaraan-listrik-2026-11-04.html", "Teknologi SPKLU Rp 2.466,78 / kWh Nikmati setiap teknologi di bawah ini dengan tarif kompetitif hanya Rp 2.466,78 per kWh"),
    q("spklu-fee", "fee", EV + "esdm-tarif-biaya-layanan-spklu-2023-07-31.html",
      "Besaran Biaya Layanan pengisian listrik untuk SPKLU Fast Charging paling banyak Rp25.000. Sedangkan untuk Ultrafast Charging paling banyak Rp57.000."),
    q("pump-mid", "petrol", EV + "okezone-bbm-2026-11-03.html", "Harga BBM Pertamax masih dijual Rp15.950 per liter. Harga BBM Pertamax Green dijual Rp19.150 per liter dan Pertamax Turbo dibanderol Rp19.600 per liter."),
    q("pump-low", "petrol", EV + "okezone-bbm-2026-11-03.html", "Sementara harga BBM subsidi seperti Pertalite tetap Rp10.000 per liter"),
    # --- can a house take it
    q("va-split", "va-split", EV + "cnbc-diskon-listrik-rincian-2024-12-25.html",
      "Pelanggan yang dikenakan diskon tarif listrik 50% tersebut antara lain 24,6 juta pelanggan dengan daya listrik 450 VA, kemudian 38 juta pelanggan 900 VA, lalu 14,1 juta pelanggan 1.300 VA dan 4,6 juta pelanggan 2.200 VA."),
    q("va-total", "va-split", EV + "cnbc-diskon-listrik-rincian-2024-12-25.html", "mencapai 81,4 juta pelanggan Rumah Tangga (RT) atau setara dengan 97% dari total 84 juta pelanggan golongan rumah tangga PLN."),
    q("va-pln", "va-7700", EV + "cnbc-minimal-daya-charger-2024-12-03.html", "setidaknya daya listrik minimum yang dibutuhkan untuk pengguna kendaraan listrik melakukan pengisian daya di rumah minimal sebesar 7.700 Volt Ampere (VA) untuk mobil."),
    q("va-night", "va-7700", EV + "cnbc-minimal-daya-charger-2024-12-03.html", "Pengisian daya dilakukan pada malam hari di rumah masing-masing."),
    q("port-kw", "icct-charge", EV + "icct-indonesia-charging-2024-02.txt", "This study assumed portable chargers in Indonesia have a 2.2 kW capacity"),
    q("port-va", "installer-va", EV + "titantek-berapa-watt-charging-2026-08-12.html", "Portable charger 10A sekitar 2.200 watt 2.200 VA (pas-pasan, matikan perangkat besar lain saat charging)"),
    q("wuling-min", "wuling-2200", EV + "kompas-wuling-air-ev-2200w-2022-07-14.html", "Minimum 2.200 W khusus untuk mengisi daya Air ev saja"),
    q("wall-price", "atto-wall", EV + "detik-atto1-tanpa-wall-charger-2025-08-15.html", "harga device wall charger-nya saja kisaran Rp 8,5 juta."),
    q("atto-hours", "atto-time", EV + "detik-atto1-mobil-pertama-2025-10-06.html", "dari titik nol hingga 100 persen mungkin bisa memakan waktu 14 hingga 20 jam."),
    q("pub-kwh", "public-use", EV + "periskop-spklu-624juta-kwh-2026-08-07.html", "konsumsi listrik di Stasiun Pengisian Kendaraan Listrik Umum atau SPKLU telah mencapai 62,4 juta kilowatt hour (kWh)"),
    q("pln-total", "pln-stat", EV + "pln-statistik-2025-edition-2026-07-29.txt", "Total 96.174.234 192.620,59 317.691,86 353.493.374.051,90"),
    # --- public chargers
    q("chg-n", "chargers", EV + "dataindonesia-spklu-provinsi-2026-11-03.article.txt", "per 3 November 2026, terdapat 7.062 mesin SPKLU yang tersebar di 5.189 lokasi di Indonesia."),
    q("chg-list", "chargers", EV + "dataindonesia-spklu-provinsi-2026-11-03.article.txt",
      "Jakarta: 1.766 mesin Jawa Barat: 1.331 mesin Jawa Timur: 641 mesin Jawa Tengah: 612 mesin Banten: 608 mesin Sumatra Utara: 300 mesin Bali: 256 mesin Sulawesi Selatan: 210 mesin Lampung: 171 mesin Sumatra Barat: 147 mesin Kalimantan Timur: 135 mesin Sumatra Selatan: 114 mesin DI Yogyakarta: 83 mesin Nusa Tenggara Barat: 79 mesin Riau: 66 mesin Kalimantan Barat: 66 mesin Kalimantan Selatan: 63 mesin Aceh: 57 mesin Jambi: 45 mesin Nusa Tenggara Timur: 40 mesin Kepulauan Bangka Belitung: 36 mesin Bengkulu: 35 mesin Sulawesi Utara: 32 mesin Kalimantan Tengah: 28 mesin Papua: 23 mesin Maluku: 22 mesin Sulawesi Tengah: 19 mesin Kalimantan Utara: 17 mesin Sulawesi Tenggara: 15 mesin Kepulauan Riau: 11 mesin Papua Barat: 11 mesin Maluku Utara: 10 mesin Sulawesi Barat: 7 mesin Gorontalo: 6 mesin"),
    q("chg-pln", "charger-pln", EV + "akurat-spklu-5081-2026-09-13.html", "Fasilitas ini menjadi SPKLU ke-5.081 secara nasional"),
    q("ratio-esdm", "ratio-esdm", EV + "uzone-spklu-119ribu-2026-04-28.html", "yakni kurang lebih 1:29."),
    q("cars-esdm", "ratio-esdm", EV + "uzone-spklu-119ribu-2026-04-28.html", "hingga Februari 2026 mencatat adanya lonjakan populasi mobil penumpang listrik yang masif, mencapai sekitar 119.000 unit."),
    q("ratio-bkpm", "ratio-bkpm", EV + "republika-rasio-spklu-2026-09-08.html", "satu banding 47 antreannya."),
    q("cars-kem", "cars-kemenperin", EV + "kompas-populasi-ev-2026-08-16.html", "sedangkan kendaraan listrik roda empat penumpang sebanyak 223.100 unit."),
    q("chg-target", "charger-plan", EV + "cnn-spklu-4892-2026-05-10.html", "Target pertumbuhan SPKLU roda empat pada tahun 2030 sebesar 62.918 unit,"),
    q("leb-day", "lebaran-day", EV + "rri-spklu-mudik-2026-03-29.html", "mencapai 18.088 kali dengan konsumsi energi sebesar 427.980 kWh."),
    q("leb-before", "lebaran-day", EV + "rri-spklu-mudik-2026-03-29.html", "periode yang sama tahun sebelumnya yang mencatat 4.360 transaksi dan 103.010 kWh."),
    q("leb-routes", "lebaran-routes", EV + "pikiranlampung-spklu-rekor-2026-03-29.html", "Khusus di jalur mudik utama Trans Sumatra, Jawa, dan Bali, tersedia 1.681 unit SPKLU di 994 titik"),
    # --- the market and the cars
    q("mkt-2025", "sales-2025", EV + "jawapos-bev-2025-103931-2026-01-13.html", "penjualan mobil nasional sepanjang 2025 melalui jalur wholesales mencapai 803.687 unit. Dengan kontribusi 103.931 unit, mobil listrik kini menguasai pangsa pasar sebesar 12,93 persen."),
    q("mkt-2026", "sales-2026", EV + "jawapos-ev-terlaris-jan-sep-2026-10-28.html", "mencapai 117.218 unit pada sembilan bulan pertama 2026"),
    q("mkt-all", "market-2026", EV + "gaikindo-wholesale-jan-sep-2026-10-07.html", "mencapai 679.020 unit hingga September 2026."),
    q("atto-std", "atto-price", EV + "byd-pricelist-official-2026-11-04.raw.txt", "price:'Rp199.000.000',pricePer:'June 2026',specifications:{maxTorque:'135 N.m',maxPower:'55 kW',drivingRangeNedc:'300 km',batteryCapacity:'30.08 kwh'"),
    q("atto-pre", "atto-price", EV + "byd-pricelist-official-2026-11-04.raw.txt", "price:'Rp245.000.000',pricePer:'June 2026'"),
    q("aira", "aira-price", EV + "otosia-wuling-aira-harga-2026-10-15.html", "Harga Wuling Aira EV mulai Rp 155 juta untuk Standard Range dan Rp 175 juta untuk Long Range"),
    q("inc-end", "incentive-end", EV + "cnn-insentif-disetop-2026-01-06.html", "insentif Pajak Pertambahan Nilai Ditanggung Pemerintah (PPN DTP) 10 persen untuk pabrikan yang melakukan CKD dan telah memenuhi TKDN 40 persen berakhir pada Desember 2025"),
    q("inc-none", "incentive-new", EV + "kompasid-insentif-hibrida-reev-2026-10-22.html", "Namun, hingga pertengahan Oktober 2026 aturan pelaksanaannya belum terbit."),
    q("oe", "odd-even", EV + "kompas-ganjil-genap-ev-2026-05-05.html", "Pemerintah Provinsi (Pemprov) DKI Jakarta memastikan kendaraan listrik tetap mendapat pengecualian dari kebijakan ganjil genap di Ibu Kota."),
    q("pkb-not-auto", "road-tax", EV + "kompas-megapolitan-ev-pajak-2026-05-05.html", "kini kendaraan listrik tidak lagi otomatis bebas dari pajak daerah."),
    q("pkb", "road-tax", EV + "kompas-megapolitan-ev-pajak-2026-05-05.html", "tetap memberikan insentif berupa pembebasan PKB dan BBNKB bagi kendaraan listrik berbasis baterai"),
    q("tgt", "target", EV + "esdm-target-populasi-ev-2024-05-22.html", "yang bertujuan untuk memiliki 2 juta unit mobil listrik dan 13 juta unit kendaraan listrik roda dua di jalan pada tahun 2030"),
    # --- the roof
    q("pv-national", "wb-pv", EV + "wb-global-pv-potential-2020.txt", "higher compared to Indonesia (4.32 and 3.77 kWh/kWp, respectively)."),
    q("pv-jkt", "gsa", EV + "gsa-lta-jakarta-2026-11-04.json", "\"PVOUT_csi\":1327.5938720703125"),
    q("pv-sby", "gsa", EV + "gsa-lta-surabaya-2026-11-04.json", "\"PVOUT_csi\":1569.559326171875"),
    q("roof-cost", "roof-price", EV + "ica-biaya-plts-atap-2026-06-08.html", "1 kWp Rp15 juta – Rp20 juta Rumah kecil / pelengkap ~120 kWh 3 kWp Rp40 juta – Rp55 juta"),
    q("roof-nobatt", "roof-price", EV + "ica-biaya-plts-atap-2026-06-08.html", "belum termasuk baterai."),
    q("roof-panel", "roof-kit", EV + "suryaqua-paket-plts-2026-05-06.html", "Panel Surya 6 × 370 Wp mono"),
    q("roof-art13", "roof-rule", EV + "jdih-permen-esdm-2-2024.txt", "Kelebihan energi listrik dari Sistem PLTS Atap yang masuk ke jaringan Pemegang IUPTLU tidak diperhitungkan dalam penentuan jumlah tagihan listrik Pelanggan PLTS Atap."),
    q("roof-window", "roof-rule", EV + "jdih-permen-esdm-2-2024.txt", "disampaikan pada bulan Januari atau pada bulan Juli setiap tahunnya."),
    q("roof-full", "roof-quota", EV + "bloombergtechnoz-kuota-plts-habis-2026-04-17.html", "Kuota saat ini 485 MW sudah 100% terserap, daftar tunggu 200 MW."),
    q("roof-n", "roof-count", EV + "bloombergtechnoz-plts-853mw-p2-2026-04-21.html", "hingga Maret 2026 PLTS atap yang terhubung ke jaringan listrik perseroan mencapai 11.840 pelanggan dengan total kapasitas modul surya 861 megawatt peak (MWp)"),
    q("roof-mix", "roof-car", EV + "masko-plts-mobil-listrik-2026-07-15.html", "kombinasi realistis biasanya: charging parsial di akhir pekan siang hari + charging malam dari grid seperti biasa"),
    q("roof-hours", "roof-car", EV + "masko-plts-mobil-listrik-2026-07-15.html", "mobil di-charge saat panel surya sedang produktif (biasanya pukul 09.00–15.00)."),
    q("iesr", "iesr-night", EV + "kontan-iesr-plts-rumah-tangga-2024-02-23.html", "permintaan puncak listrik mereka terjadi di malam hari, sedangkan PLTS menghasilkan puncak energi di siang hari."),
    q("batt", "batt-price", EV + "builder-baterai-plts-2026-06-02.html", "Harga per kWh utilisasi Rp 2–5 juta/kWh"),
]

# The figures the sums use, each of which must appear in the quotes named beside it (see check()).
SIZES = [
    {"id": "small", "label": "Small car", "petrol": "Honda Brio", "ev": "Wuling Air EV", "l_100": 7.4, "kwh_100": 13.9,
     "mj_petrol": 2.4, "mj_ev": 0.5, "g_petrol": 246, "g_ev_lo": 108, "g_ev_hi": 127, "g_battery": 6,
     "quotes": ["icct-brio", "icct-air", "icct-air-mj", "icct-g-petrol", "icct-g-ev", "icct-battery"]},
    {"id": "suv", "label": "SUV", "petrol": "Toyota Rush", "ev": "Hyundai Kona", "l_100": 9.4, "kwh_100": 17.0,
     "mj_petrol": 3.0, "mj_ev": 0.6, "g_petrol": 316, "g_ev_lo": 145, "g_ev_hi": 167, "g_battery": 9,
     "quotes": ["icct-rush", "icct-kona", "icct-g-petrol", "icct-g-ev", "icct-battery"]},
    {"id": "mpv", "label": "MPV", "petrol": "Toyota Innova", "ev": "BYD e6", "l_100": 12.5, "kwh_100": 23.4,
     "mj_petrol": 4.0, "mj_ev": 0.8, "g_petrol": 420, "g_ev_lo": 194, "g_ev_hi": 224, "g_battery": 16,
     "quotes": ["icct-innova", "icct-e6", "icct-g-petrol", "icct-g-ev", "icct-battery"]},
]
ICCT = {"charge_loss_pct": 15, "sold_year": 2023, "pub_year": 2023, "km_year": 13600, "life_km": 244800, "life_years": 18, "grid_g": 737, "plan_pct": 23, "plan_from": 2021, "plan_year": 2030, "loss_pct": 8.6,
        "coal_g": 1001, "oil_g": 840, "gas_g": 469, "clean_g": 45, "base_lo": 47, "base_hi": 49, "net_lo": 54, "net_hi": 56,
        "renew_year": 2030, "renew_lo": 85, "renew_hi": 89, "replace_base_lo": 44, "replace_base_hi": 52, "replace_net_lo": 50, "replace_net_hi": 53,
        "quotes": ["icct-km", "icct-chg15", "icct-sold", "icct-life", "icct-737", "icct-plan", "icct-loss", "icct-coal", "icct-oil", "icct-gas", "icct-geo",
                   "icct-47-49", "icct-2030", "icct-renew", "icct-replace"]}
COAL = {"year": 2024, "pln_coal_t": 71719964, "pln_coal_gwh": 114158, "pln_diesel_gwh": 7037, "pln_oil_gwh": 59, "loss_pct": 8.58,
        "quotes": ["heesi-coal", "heesi-gen", "heesi-loss-2024"]}
# Back to the fuel: ESDM's conversion table, so coal and petrol are on one basis, and what PLN's plants burned and made in 2024.
CHAIN = {"coal_boe_t": 3.4554, "premium_boe_kl": 5.8275, "elec_boe_mwh": 0.6130, "gas_boe_mscf": 0.1796, "gasoil_boe_kl": 6.4871,
         "gas_mmscf": 460624.19, "oil_kl": 3863922.58, "pltg_gwh": 2838.87, "pltgu_gwh": 38192.33, "pltmg_gwh": 7872.44, "diesel_gwh": 7037, "steam_oil_gwh": 59, "steam_gas_gwh": 2084,
         "java_coal_t": 52317942.34, "java_steam_gwh": 93315.49, "thermal_2024": 23.93,
         "quotes": ["esdm-coal", "esdm-premium", "esdm-elec", "esdm-gas", "esdm-gasoil", "pln24-fuel", "pln24-gen", "heesi-gen", "pln24-java-coal", "pln24-java-gen", "heesi-loss-2024"]}
PROOF = {"doe_lo": 12, "doe_hi": 30, "doe_ev": 77, "ac_petrol_pct": 25, "hot_f": 95, "cool_f": 75, "aaa_hvac_pct": 17, "aaa_no_hvac_pct": 5, "aaa_cars": 5, "tomtom_min": 26, "tomtom_s": 19, "tomtom_rush_kmh": 17.8,
         "brio_kw": 65, "brio_kg": 920, "brio_m2": 3.5, "air_kw": 30, "air_kg": 890, "air_m2": 2.8, "thomas_kj": 5762, "kwh_gal": 33.7, "wtt_g": 19.9, "ttw_g": 73.4, "battery_kg_kwh": 56,
         "quotes": ["doe-12-30", "doe-ev-77", "doe-ac", "doe-hot-test", "aaa-17", "aaa-5", "aaa-cars", "tomtom-10", "tomtom-rush", "icct-t3-brio", "icct-t3-air", "thomas-leaf", "epa-337", "icct-t8", "icct-batt"]}
CAPS = {"lo_t": 0.911, "hi_t": 1.297, "quotes": ["cap-lo", "cap-hi", "cap-lo-kepmen", "cap-hi-kepmen", "cap-years"]}
# What an owner meets, November 2026. Every number must be in the quotes named; the labels are ours.
TARIFF = {"as_of": "October to December 2026", "rp_450": 415, "rp_900_sub": 605, "rp_900": 1352, "rp_1300": 1444.70, "rp_2200": 1444.70, "rp_3500": 1699.53, "rp_6600": 1699.53,
          "quotes": ["tar-list"]}
NIGHT = {"pct": 30, "from": "22.00", "to": "05.00", "until": "31 December 2026", "package_from_rp_m": 11.7, "quotes": ["night-30", "hcs-price"]}
PUBLIC = {"rp_kwh": 2466.78, "fee_fast": 25000, "fee_ultra": 57000, "quotes": ["spklu-price", "spklu-fee"]}
PUMP = {"pertalite": 10000, "pertamax": 15950, "turbo": 19600, "quotes": ["pump-mid", "pump-low"]}
HOME = {"r1_2025": 84522694, "r2_2025": 2365289, "r3_2025": 511665, "as_of": "December 2024", "va450_m": 24.6, "va900_m": 38, "va1300_m": 14.1, "va2200_m": 4.6, "upto2200_m": 81.4, "total_m": 84, "quotes": ["va-split", "va-total", "pln25-r1", "pln25-r2", "pln25-r3"]}
CHARGING = {"fit_lo_m": 7, "fit_hi_m": 8, "promo_until": "4 November 2026", "kw_lo": 2200, "kw_hi": 3500, "portable_kw": 2.2, "wall_va": 7700, "min_w": 2200, "wall_rp_m": 8.5, "upgrade_rp": 6201600, "upgrade_promo_rp": 3100800, "promo_pct": 50, "atto_hours_lo": 14, "atto_hours_hi": 20,
            "quotes": ["port-kw", "va-pln", "wuling-min", "wall-price", "upg-cost", "hcs3-50", "atto-hours", "wall-fit", "port-range"]}
USE = {"hcs_k": 92, "home_gwh": 110.55, "public_kwh_m": 62.4, "pln_sold_gwh": 317691.86, "quotes": ["hcs-n", "hcs-gwh", "pub-kwh", "pln-total"]}
CHARGERS = {"as_of": "3 November 2026", "machines": 7062, "locations": 5189, "pln_sep": 5081, "ratio_lo": 29, "ratio_hi": 47, "cars_esdm": 119000, "cars_kemenperin": 223100, "target": 62918,
            "quotes": ["chg-n", "chg-pln", "ratio-esdm", "ratio-bkpm", "cars-esdm", "cars-kem", "chg-target"]}
# the list as the source prints it, by the province codes this study uses (the sum is checked against the total)
CHARGERS_BY = {"31": 1766, "32": 1331, "35": 641, "33": 612, "36": 608, "12": 300, "51": 256, "73": 210, "18": 171, "13": 147, "64": 135, "16": 114, "34": 83, "52": 79, "14": 66, "61": 66,
               "63": 63, "11": 57, "15": 45, "53": 40, "19": 36, "17": 35, "71": 32, "62": 28, "94": 23, "81": 22, "72": 19, "65": 17, "74": 15, "21": 11, "91": 11, "82": 10, "76": 7, "75": 6}
LEBARAN = {"sessions": 18088, "kwh": 427980, "sessions_before": 4360, "kwh_before": 103010, "route_units": 1681, "quotes": ["leb-day", "leb-before", "leb-routes"]}
MARKET = {"y2025": 103931, "all_2025": 803687, "share_2025_pct": 12.93, "jan_sep_2026": 117218, "all_jan_sep_2026": 679020, "quotes": ["mkt-2025", "mkt-2026", "mkt-all"]}
ATTO = {"rp_lo_m": 199, "rp_hi_m": 245, "kwh": 30.08, "quotes": ["atto-std", "atto-pre"]}
AIRA = {"air_lo_m": 214, "rp_lo_m": 155, "rp_hi_m": 175, "brio_lo_m": 170.4, "quotes": ["aira", "air-price", "brio-lo", "brio-otr"]}
TARGET = {"cars_m": 2, "bikes_m": 13, "year": 2030, "quotes": ["tgt"]}
SOLAR = {"quota_more_lo": 400, "quota_more_hi": 500, "quota_left": 130, "viva_lo_m": 60, "viva_hi_m": 90, "viva_kw_lo": 1.5, "viva_kw_hi": 2, "kwh_per_kwp_day": 3.77, "jakarta_year": 1327.5938720703125, "surabaya_year": 1569.559326171875, "panel_w": 370, "rp_1kwp_lo_m": 15, "rp_1kwp_hi_m": 20, "rp_3kwp_lo_m": 40, "rp_3kwp_hi_m": 55,
         "customers": 11840, "mwp": 861, "count_as_of": "March 2026", "quota_mw": 485, "wait_mw": 200, "batt_lo_m": 2, "batt_hi_m": 5, "hours_from": "09.00", "hours_to": "15.00", "quotes": ["pv-national", "pv-jkt", "pv-sby", "roof-panel", "roof-cost", "roof-n", "roof-full", "batt", "roof-hours", "roof-more", "roof-left", "viva-kw", "viva-rp"]}


def _flat(s: str) -> str:
    for ch in (" ", " ", " ", "​"):
        s = s.replace(ch, " ")
    return re.sub(r"\s+", " ", s).strip()


def _saved(file: str) -> str | None:
    p = TEXTS / file
    if not p.exists():
        return None
    raw = p.read_bytes().decode("utf-8", errors="replace")
    if p.suffix in (".html", ".htm"):
        raw = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
        raw = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    return _flat(raw)


def _forms(v) -> set[str]:
    if isinstance(v, bool) or v is None:
        return set()
    if isinstance(v, int):
        c = f"{v:,}"
        return {str(v), c, c.replace(",", "."), c.replace(",", " ")}
    s = repr(float(v))
    out = {s, s.replace(".", ",")}
    for d in (1, 2):
        c = f"{float(v):,.{d}f}"
        out |= {c, c.replace(",", "#").replace(".", ",").replace("#", ".")}
    if float(v).is_integer():
        out |= _forms(int(v))
    return out


def _numbers(fact: dict) -> list:
    return [v for v in fact.values() if isinstance(v, (int, float)) and not isinstance(v, bool)]


def _facts() -> list[tuple[str, dict]]:
    return [(f"size.{s['id']}", s) for s in SIZES] + [("icct", ICCT), ("coal", COAL), ("chain", CHAIN), ("proof", PROOF), ("caps", CAPS), ("tariff", TARIFF), ("night", NIGHT), ("public", PUBLIC), ("pump", PUMP), ("home", HOME),
                                                       ("charging", CHARGING), ("use", USE), ("chargers", CHARGERS), ("lebaran", LEBARAN), ("market", MARKET), ("atto", ATTO), ("aira", AIRA),
                                                       ("target", TARGET), ("solar", SOLAR)]


def check() -> int:
    problems, found, texts, by_key = [], 0, {}, {}
    for d in QUOTES:
        if d["key"] in by_key:
            problems.append(f"quote key used twice: {d['key']}")
        by_key[d["key"]] = d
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
        quoted = " ".join(_flat(by_key[k]["quote"]) for k in fact.get("quotes", []) if k in by_key)
        for k in fact.get("quotes", []):
            if k not in by_key:
                problems.append(f"{path}: unknown quote {k}")
        for v in _numbers(fact):
            if not any(form in quoted for form in _forms(v)):
                problems.append(f"{path}: figure {v} is in none of its quotes")
            else:
                n_fig += 1
    if sum(CHARGERS_BY.values()) != CHARGERS["machines"]:
        problems.append(f"chargers: the provinces sum to {sum(CHARGERS_BY.values())}, not {CHARGERS['machines']}")
    listed = _flat(by_key["chg-list"]["quote"])
    for n in CHARGERS_BY.values():
        if not any(f"{form} mesin" in listed for form in _forms(n)):
            problems.append(f"chargers: {n} is not in the source's list")
    for p in problems:
        print("  FAIL", p)
    print(f"  {found}/{len(QUOTES)} quotes found word for word; {n_fig} figures found in their quotes; {len(problems)} problems")
    return 1 if problems else 0


def sums() -> dict:
    """Our arithmetic, from the figures above and the case's own record of the grid. Labelled as ours on the page."""
    S = json.loads(SUMMARY.read_text())
    on = next(s for s in S["d2"]["steps"] if s["id"] == "on_grid")
    total = on["total_gwh"]
    coal, clean = on["coal_share"], on["renewable_share"]
    oil = (COAL["pln_diesel_gwh"] + COAL["pln_oil_gwh"]) / total
    gas = 1 - coal - clean - oil
    kg_per_kwh = COAL["pln_coal_t"] * 1000 / (COAL["pln_coal_gwh"] * 1e6)
    small = SIZES[0]
    out = {"grid": {"year": on["year"], "total_gwh": total, "coal_share": coal, "clean_share": clean, "oil_share": oil, "gas_share": gas,
                    "other_share": 1 - coal - clean},
           "kg_coal_per_kwh": kg_per_kwh}

    def year_of(size: dict) -> dict:
        kwh = ICCT["km_year"] * size["kwh_100"] / 100
        generated = kwh / (1 - COAL["loss_pct"] / 100)
        return {"kwh": kwh, "litres": ICCT["km_year"] * size["l_100"] / 100, "coal_kg": generated * coal * kg_per_kwh,
                "t_petrol": ICCT["km_year"] * size["g_petrol"] / 1e6, "t_ev_lo": ICCT["km_year"] * size["g_ev_lo"] / 1e6,
                "t_ev_hi": ICCT["km_year"] * size["g_ev_hi"] / 1e6}
    out["year"] = {s["id"]: year_of(s) for s in SIZES}

    # The ICCT's small electric car without its electricity is what is left of its Baseline figure once the electricity at its
    # stated carbon intensity is taken out. Put other grids in its place, each at the ICCT's own factors and its losses in the wires.
    rest = small["g_ev_hi"] - ICCT["grid_g"] * small["kwh_100"] / 100
    loss = 1 - ICCT["loss_pct"] / 100

    def against_petrol(g_kwh: float) -> dict:
        g_km = rest + g_kwh * small["kwh_100"] / 100
        return {"g_kwh": g_kwh, "g_km": g_km, "pct_less": 100 * (1 - g_km / small["g_petrol"])}
    frozen = (coal * ICCT["coal_g"] + gas * ICCT["gas_g"] + oil * ICCT["oil_g"] + clean * ICCT["clean_g"]) / loss
    out["stress"] = {"rest_g_km": rest, "frozen": against_petrol(frozen), "all_coal": against_petrol(ICCT["coal_g"] / loss)}

    # the bill: a hundred km and a year, a small car, at the prices above
    y = out["year"]["small"]
    night = TARIFF["rp_6600"] * (1 - NIGHT["pct"] / 100)

    def per100(rp_kwh: float) -> float:
        return small["kwh_100"] * rp_kwh
    out["bill"] = {"night_rp_kwh": night,
                   "home_100": per100(TARIFF["rp_2200"]), "big_100": per100(TARIFF["rp_6600"]), "night_100": per100(night), "public_100": per100(PUBLIC["rp_kwh"]),
                   "pertalite_100": small["l_100"] * PUMP["pertalite"], "pertamax_100": small["l_100"] * PUMP["pertamax"],
                   "home_year": y["kwh"] * TARIFF["rp_2200"], "pertalite_year": y["litres"] * PUMP["pertalite"], "pertamax_year": y["litres"] * PUMP["pertamax"],
                   "atto_full_home": ATTO["kwh"] * (1 + ICCT["charge_loss_pct"] / 100) * TARIFF["rp_2200"], "atto_full_public": ATTO["kwh"] * PUBLIC["rp_kwh"]}
    b = out["bill"]
    b["ratio_pertalite"] = b["home_100"] / b["pertalite_100"]
    b["ratio_pertamax"] = b["home_100"] / b["pertamax_100"]
    b["public_ratio_pertalite"] = b["public_100"] / b["pertalite_100"]
    b["saved_year_pertalite"] = b["pertalite_year"] - b["home_year"]
    b["saved_month_pertalite"] = b["saved_year_pertalite"] / 12
    b["saved_year_pertamax"] = b["pertamax_year"] - b["home_year"]

    r = lambda v, to=1000: int(round(v / to) * to)
    out["brio_wtt_g"] = small["mj_petrol"] * PROOF["wtt_g"]
    b["ratio_big_pertalite"] = b["big_100"] / b["pertalite_100"]
    b["rounded"] = {"big_100": r(b["big_100"]), "home_100": r(b["home_100"]), "public_100": r(b["public_100"]), "pertamax_100": r(b["pertamax_100"]), "saved_month_pertalite": r(b["saved_month_pertalite"], 10000),
                    "atto_full_home": r(b["atto_full_home"]), "pln_sold_gwh": r(USE["pln_sold_gwh"])}
    # the calculator's opening values, written at build time by the same sums it runs
    km0, days = ICCT["km_year"] / 365, 365 / 12
    pump, plug = km0 * days * small["l_100"] / 100 * PUMP["pertalite"], km0 * days * small["kwh_100"] / 100 * TARIFF["rp_2200"]
    out["calc_opening"] = {"km": km0, "pump_month": r(pump), "plug_month": r(plug), "less_month": r(pump - plug), "less_year": r((pump - plug) * 12)}
    ctx = json.loads((SUMMARY.parent / "context.json").read_text())
    out["vinfast_units"] = sum(m["units"] for m in ctx["ev"]["models"] if m["brand"] == "VinFast")

    # the house, the charger, the grid
    h = HOME
    out["house"] = {"upto900_share": (h["va450_m"] + h["va900_m"]) / h["total_m"], "upto1300_share": (h["va450_m"] + h["va900_m"] + h["va1300_m"]) / h["total_m"],
                    "upto2200_share": h["upto2200_m"] / h["total_m"], "above2200_share": 1 - h["upto2200_m"] / h["total_m"],
                    "above2200_m": h["total_m"] - h["upto2200_m"]}
    day_kwh = small["kwh_100"] * ICCT["km_year"] / 365 / 100
    home_kwh_m = USE["home_gwh"]
    half_total = USE["home_gwh"] + USE["public_kwh_m"]
    out["use"] = {"day_kwh": day_kwh, "portable_hours": day_kwh / CHARGING["portable_kw"], "home_share": USE["home_gwh"] / half_total, "half_total_gwh": half_total,
                  "share_of_pln": 2 * half_total / USE["pln_sold_gwh"], "target_gwh": TARGET["cars_m"] * 1e6 * y["kwh"] / 1e6, "target_share_of_pln": TARGET["cars_m"] * 1e6 * y["kwh"] / 1e6 / USE["pln_sold_gwh"]}
    # the roof
    kwp = day_kwh / SOLAR["kwh_per_kwp_day"]
    out["roof"] = {"kwp": kwp, "panels": -(-kwp * 1000 // SOLAR["panel_w"]), "rp_lo": kwp * SOLAR["rp_1kwp_lo_m"] * 1e6, "rp_hi": kwp * SOLAR["rp_1kwp_hi_m"] * 1e6,
                   "jakarta_day": SOLAR["jakarta_year"] / 365, "surabaya_day": SOLAR["surabaya_year"] / 365, "weekend_share": 2 / 7,
                   "battery_rp_lo": day_kwh * SOLAR["batt_lo_m"] * 1e6, "battery_rp_hi": day_kwh * SOLAR["batt_hi_m"] * 1e6,
                   "hcs_per_roof": USE["hcs_k"] * 1000 / SOLAR["customers"], "mean_kwp_per_customer": SOLAR["mwp"] * 1000 / SOLAR["customers"]}
    # the market
    out["market"] = {**{k: v for k, v in MARKET.items() if k != "quotes"}, "share_jan_sep_2026": MARKET["jan_sep_2026"] / MARKET["all_jan_sep_2026"]}
    # chargers
    java = ("31", "32", "33", "34", "35", "36")
    out["chargers"] = {**{k: v for k, v in CHARGERS.items() if k != "quotes"}, "by_province": CHARGERS_BY, "java_share": sum(CHARGERS_BY[c] for c in java) / CHARGERS["machines"],
                       "jakarta_share": CHARGERS_BY["31"] / CHARGERS["machines"]}
    out["lebaran"] = {**{k: v for k, v in LEBARAN.items() if k != "quotes"}, "x_sessions": LEBARAN["sessions"] / LEBARAN["sessions_before"], "kwh_per_session": LEBARAN["kwh"] / LEBARAN["sessions"]}
    return out


def street() -> dict:
    """The Sunday result from the transport case on this site (checks T-11 and T-12), read from its record."""
    a = json.loads(TRANSPORT_AIR.read_text())
    return {"no2_sunday_ratio": a["t11"]["value"], "no2_ci": a["t11"]["ci"], "n_sundays": a["t11"]["n_sundays"],
            "pm25_sunday_fall": a["t12"]["sunday"]["pm25_fall"], "pm25_lo": round(100 * (1 - a["t12"]["sunday"]["pm25"]["ci"][0])), "pm25_hi": round(100 * (a["t12"]["sunday"]["pm25"]["ci"][1] - 1)), "no2_sunday_fall_same_days": a["t12"]["sunday"]["no2_fall"],
            "window": a["window"],
            # the same Sunday comparison over a box around the Suralaya and Cilegon power plants, the study's own control
            "control": a["t11"]["control"]}


def tile(grid: dict) -> str:
    """The card's tile: three bands run together into a cable and a car, thick as their shares; standalone colours, CSS motion."""
    T, gap, x0, x1, x2, cy, cable = 118, 16, 26, 232, 286, 120, 8
    bands = [("#C17E35", grid["coal_share"]), ("#8A9428", grid["other_share"] - 0), ("#0AA87A", grid["clean_share"])]
    bands = [("#C17E35", grid["coal_share"]), ("#7E8724", grid["gas_share"] + grid["oil_share"]), ("#0AA87A", grid["clean_share"])]
    top = cy - (T + 2 * gap) / 2
    right = cy - T / 2
    cab = cy - cable / 2
    paths, flows = [], []
    for colour, v in bands:
        h, hc = v * T, v * cable
        a0, a1, r0, r1, c0, c1 = top, top + h, right, right + h, cab, cab + hc
        top += h + gap
        right += h
        cab += hc
        mx, tx = (x0 + x1) / 2, (x1 + x2) / 2
        paths.append(f'<path fill="{colour}" d="M{x0} {a0:.1f}C{mx} {a0:.1f} {mx} {r0:.1f} {x1} {r0:.1f}C{tx} {r0:.1f} {tx} {c0:.1f} {x2} {c0:.1f}'
                     f'L{x2} {c1:.1f}C{tx} {c1:.1f} {tx} {r1:.1f} {x1} {r1:.1f}C{mx} {r1:.1f} {mx} {a1:.1f} {x0} {a1:.1f}Z"/>')
        ca, cr, cc = (a0 + a1) / 2, (r0 + r1) / 2, (c0 + c1) / 2
        flows.append(f'<path class="f" d="M{x0} {ca:.1f}C{mx} {ca:.1f} {mx} {cr:.1f} {x1} {cr:.1f}C{tx} {cr:.1f} {tx} {cc:.1f} {x2} {cc:.1f}" stroke-width="{max(2, min(5, h / 7)):.1f}"/>')
    car = ('<g transform="translate(290 76) scale(0.36)"><path fill="#1C2120" stroke="#9BA39F" stroke-width="5" d="M6 138C2 138 0 134 0 128L0 104C0 92 8 86 20 83L52 74L92 28C96 23 102 20 110 20L204 20C214 20 220 23 226 30L258 78C270 82 284 90 284 106L284 128C284 134 281 138 276 138L250 138A29 29 0 0 0 192 138L92 138A29 29 0 0 0 34 138Z"/>'
           '<path fill="#22303A" d="M72 76L102 40C104 37 107 36 112 36L148 36L148 76ZM160 36L202 36C208 36 211 37 214 41L238 76L160 76Z"/>'
           '<circle cx="63" cy="140" r="24" fill="#0D0F0F" stroke="#9BA39F" stroke-width="5"/><circle cx="221" cy="140" r="24" fill="#0D0F0F" stroke="#9BA39F" stroke-width="5"/></g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" preserveAspectRatio="xMidYMid slice"><style>'
            '.f{fill:none;stroke:#fff;stroke-opacity:.45;stroke-linecap:round;stroke-dasharray:1 16;animation:m 1.3s linear infinite}'
            '@keyframes m{to{stroke-dashoffset:-17}}@media (prefers-reduced-motion:reduce){.f{animation:none}}</style>'
            '<rect width="400" height="240" fill="#0D0F0F"/>' + "".join(paths) + "".join(flows) + car + "</svg>\n")


def main() -> None:
    if check():
        sys.exit("  not written: a quote or a figure failed")
    calc = sums()
    public = lambda d: {k: v for k, v in d.items() if k != "quotes"}
    out = {
        "note": "From quoted sources. The sums are ours; no check rests on them.",
        "km_year": ICCT["km_year"], "km_day": ICCT["km_year"] / 365,
        "sizes": [public(s) for s in SIZES],
        "icct": public(ICCT),
        "coal": public(COAL),
        "chain": public(CHAIN),
        "proof": public(PROOF),
        "proof_caps": {**public(CAPS), "lo": round(CAPS["lo_t"] * 1000), "hi": round(CAPS["hi_t"] * 1000)},
        **calc,
        "street": street(),
        "prices_as_of": "November 2026",
        "tariff": public(TARIFF), "night": public(NIGHT), "public": public(PUBLIC), "pump": public(PUMP), "home": public(HOME), "charging": public(CHARGING), "use_raw": public(USE),
        "atto": public(ATTO), "aira": public(AIRA), "target": public(TARGET),
        "tariffs": [{"id": "home", "label": "At home, 1,300 or 2,200 VA", "rp_kwh": TARIFF["rp_2200"], "default": True},
                    {"id": "big", "label": "At home, 3,500 VA and up", "rp_kwh": TARIFF["rp_6600"]},
                    {"id": "night", "label": "At home at night, PLN's discount", "rp_kwh": calc["bill"]["night_rp_kwh"]},
                    {"id": "public", "label": "Public charger, before any fee", "rp_kwh": PUBLIC["rp_kwh"]}],
        "petrol": [{"id": "pertalite", "label": "Pertalite", "rp_l": PUMP["pertalite"], "default": True}, {"id": "pertamax", "label": "Pertamax", "rp_l": PUMP["pertamax"]},
                   {"id": "turbo", "label": "Pertamax Turbo", "rp_l": PUMP["turbo"]}],
        "solar": {**public(SOLAR), "panel_kw": SOLAR["panel_w"] / 1000, "rp_per_kwp_lo": SOLAR["rp_1kwp_lo_m"] * 1e6, "rp_per_kwp_hi": SOLAR["rp_1kwp_hi_m"] * 1e6},
        "sources": SOURCES,
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    TILE.write_text(tile(calc["grid"]))
    y = calc["year"]["small"]
    print(f"  wrote {OUT.name}: small car {y['kwh']:,.0f} kWh a year, {y['litres']:,.0f} litres, {y['coal_kg']:,.0f} kg of coal; "
          f"frozen grid {calc['stress']['frozen']['pct_less']:.1f}% less, all coal {calc['stress']['all_coal']['pct_less']:.1f}% less")


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        sys.exit(check())
    main()
