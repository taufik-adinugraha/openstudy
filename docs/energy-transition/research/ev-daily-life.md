# Owning an electric car in Indonesia: source facts

Research notes for the openstudy.id case page on daily EV ownership and the electricity behind it. Retrieved 4 November 2026. Source facts only: nothing here is a derived result and nothing is page copy.

**Marks.** [V] means every quote in that entry was found word for word in its saved copy by the script at the end of this file. [V*] means the same, except that some of the text sits in page data or a link rather than visible HTML, so it was found in the unstripped copy. [unverified] means no saved quote. This run: 291 quotes across 149 entries; 284 found in the stripped copy, 7 in the unstripped copy, 0 not found.

**Where the sources are.** `cases/energy-transition/data/raw/sources/ev-2026-11/` (git-ignored). PDFs have a `.txt` from `pdftotext -layout`, and most also a `.raw.txt` in reading order, because two-column pages interleave under `-layout`.

**How strong each kind of source is.** Regulations and PLN or ESDM documents are primary. Gaikindo's site often reprints press. Sellers (ICA, Masko, Suryaqua, Titantek, Elmecon, Renergy, Power Surya) have an interest in the answer. Small outlets (Pikiran Lampung, Techfin, SitusEnergi, Realitas Online) mostly carry PLN's releases, which is useful when the figure is PLN's own and weak otherwise.

## A. Paying for electricity at home

### 1. PLN's household tariff, October-December 2026

**In short:** Unchanged this quarter. Per kWh: 450 VA Rp415; 900 VA subsidised Rp605; 900 VA non-subsidised (RTM) Rp1,352; 1,300 VA and 2,200 VA Rp1,444.70; R-2 (3,500-5,500 VA) and R-3 (6,600 VA and up) Rp1,699.53.

**1a. Household tariffs, Oct-Dec 2026: 450 VA Rp415; 900 VA subsidised Rp605; 900 VA non-subsidised (RTM) Rp1,352; 1,300 VA and 2,200 VA Rp1,444.70; 3,500-5,500 VA and 6,600 VA+ Rp1,699.53 per kWh** [V]

- Date: Q4 2026; article 26 Oct 2026
- Source: Kompas TV, https://www.kompas.tv/info-publik/698086/tarif-listrik-akhir-oktober-2026-ini-daftar-harga-per-kwh-semua-golongan
- File: `kompastv-tarif-listrik-2026-10-26.html`
- "Tarif listrik PLN pada akhir Oktober 2026 masih berlaku sesuai ketetapan Triwulan IV, yakni untuk periode Oktober hingga Desember 2026. Pemerintah tidak menaikkan tarif listrik pada periode tersebut."
  - English: PLN's electricity tariff at the end of October 2026 still follows the Quarter IV setting, for the period October to December 2026. The government did not raise the tariff in that period.
- "Tarif Listrik Rumah Tangga Bersubsidi 450 VA: Rp415 per kWh 900 VA: Rp605 per kWh Tarif Listrik Rumah Tangga Nonsubsidi 900 VA (RTM): Rp1.352 per kWh 1.300 VA: Rp1.444,70 per kWh 2.200 VA: Rp1.444,70 per kWh 3.500–5.500 VA: Rp1.699,53 per kWh 6.600 VA ke atas: Rp1.699,53 per kWh"
  - English: Subsidised household tariff 450 VA: Rp415 per kWh, 900 VA: Rp605 per kWh. Non-subsidised household tariff 900 VA (RTM): Rp1,352 per kWh, 1,300 VA: Rp1,444.70 per kWh, 2,200 VA: Rp1,444.70 per kWh, 3,500-5,500 VA: Rp1,699.53 per kWh, 6,600 VA and up: Rp1,699.53 per kWh.
- Note: Best single source: it carries both the subsidised and non-subsidised rates with decimals. A 7,700 VA home-charging connection falls in the 6,600 VA and up class.

**1b. PLN confirms the tariff is unchanged for Oct-Dec 2026** [V]

- Date: statement 3 Nov 2026
- Source: Kontan, quoting PLN's EVP Gregorius Adi Trianto, https://industri.kontan.co.id/news/pln-tegaskan-tarif-listrik-hingga-akhir-2026-tak-naik-ini-penjelasannya
- File: `kontan-pln-tarif-tak-naik-2026-11-03.html`
- "Untuk periode Oktober-Desember 2026, tarif listrik tetap dan tidak mengalami perubahan dari periode sebelumnya"
  - English: For the October-December 2026 period, the electricity tariff is fixed and has not changed from the previous period

**1c. Same non-subsidised list from detikFinance, two decimals (published before the Q4 decision)** [V]

- Date: 1 Oct 2026
- Source: detikFinance, https://finance.detik.com/energi/d-8687317/daftar-tarif-listrik-yang-berlaku-per-1-oktober-2026
- File: `detik-tarif-listrik-2026-10-01.html`
- "Golongan R-1/TR daya 900 VA, seharga Rp 1.352,00 per kWh."
  - English: Class R-1/TR 900 VA, priced at Rp1,352.00 per kWh.
- "Golongan R-1/TR daya 1.300 VA, seharga Rp 1.444,70 per kWh."
  - English: Class R-1/TR 1,300 VA, priced at Rp1,444.70 per kWh.
- "Golongan R-1/TR daya 2.200 VA, seharga Rp 1.444,70 per kWh."
  - English: Class R-1/TR 2,200 VA, priced at Rp1,444.70 per kWh.
- "Golongan R-2/TR daya 3.500-5.500 VA, seharga Rp 1.699,53 per kWh."
  - English: Class R-2/TR 3,500-5,500 VA, priced at Rp1,699.53 per kWh.
- "Golongan R-3/TR daya 6.600 VA ke atas, seharga Rp 1.699,53 per kWh."
  - English: Class R-3/TR 6,600 VA and up, priced at Rp1,699.53 per kWh.
- "Hal ini sesuai dalam Peraturan Menteri ESDM Nomor 28 Tahun 2016 jo Peraturan Menteri ESDM Nomor 8 Tahun 2023"
  - English: This is in line with ESDM Regulation 28/2016 jo. ESDM Regulation 8/2023

**1d. CNBC Indonesia prints the same list rounded: Rp1,445 and Rp1,700 per kWh** [V]

- Date: 2 Nov 2026
- Source: CNBC Indonesia, https://www.cnbcindonesia.com/news/20261102103438-4-781436/resmi-daftar-tarif-listrik-pln-per-kwh-berlaku-hingga-desember-2026
- File: `cnbc-tarif-listrik-2026-11-02.html`
- "Golongan R-1/ TR daya 1.300 VA, Rp 1.445 per kWh."
  - English: Class R-1/TR 1,300 VA, Rp1,445 per kWh.
- "Golongan R-2/ TR daya 3.500-5.500 VA, Rp 1.700 per kWh."
  - English: Class R-2/TR 3,500-5,500 VA, Rp1,700 per kWh.
- "Sesuai Peraturan Menteri ESDM Nomor 7 Tahun 2024 tentang Tarif Tenaga Listrik yang Disediakan oleh PT PLN (Persero)"
  - English: Under ESDM Regulation 7/2024 on the electricity tariff provided by PLN
- Note: Rounding only. Use the two-decimal figures.

**1e. ESDM's own table for the subsidised rates: R.1/450 VA Rp415, R.1/900 VA Rp605 (2024 edition, the latest I saved)** [V]

- Date: data to end 2024
- Source: ESDM, Buku Statistik Ketenagalistrikan 2024, https://gatrik.artristik.co.id/gatrik-api//storage/migrasi/download_index/files/91fa8-buku-statistik-ketenagalistrikan-2024.pdf
- File: `esdm-statistik-ketenagalistrikan-2024.pdf`
- "R.1 / 450 VA TR 1.498,52 1.530,32 1.639,53 1.734,98 1.772,22 415,00"
  - English: R.1 / 450 VA, low voltage; economic-tariff columns 2020-2024, then the charged tariff 415.00.
- "R.1 / 900 VA TR 1.498,52 1.530,32 1.639,53 1.734,98 1.772,22 605,00"
  - English: R.1 / 900 VA, low voltage; economic-tariff columns 2020-2024, then the charged tariff 605.00.
- Note: The official Q4 2026 ESDM release was not found; every Q4 figure above comes through the press. This PDF came from the host the search returned, gatrik.artristik.co.id, which looks like a mirror of ESDM's electricity directorate. Its customer total matches PLN's 92,877,292.

**1f. VAT on household electricity (related cost): PLN says only homes above 6,600 VA pay; the finance minister's words differ** [V]

- Date: 16 Dec 2024
- Source: Kontan (PLN) and DDTCNews (Sri Mulyani), https://industri.kontan.co.id/news/berlaku-1-januari-2025-cek-golongan-listrik-pln-yang-kena-tarif-ppn-12
- File: `kontan-ppn-listrik-golongan-2024-12-25.html`
- "Direktur Utama PT PLN Darmawan Prasodjo menyampaikan PPN 12% dikenakan kepada 400 ribu pelanggan PLN yang memiliki daya di atas 6.600 VA."
  - English: PLN president director Darmawan Prasodjo said the 12% VAT applies to 400 thousand PLN customers with connections above 6,600 VA.
- Note: See contradiction C4. No 2026 restatement found.

**1g. The legal text as reported: electricity is VAT-exempt, except homes above 6,600 VA (PP 49/2022 Art. 6(2))** [V]

- Date: Dec 2024
- Source: DDTCNews, https://news.ddtc.co.id/berita/nasional/1807607/pelanggan-listrik-pln-dengan-daya-segini-bakal-kena-ppn-12
- File: `ddtc-ppn-listrik-6600va-2024-12-16.html`
- "sesuai dengan Pasal 6 ayat (2) PP 49/2022, salah satu BKP tertentu bersifat strategis yang bebas PPN adalah listrik, termasuk biaya penyambungan listrik dan biaya beban listrik, kecuali untuk rumah dengan daya di atas 6.600 VA."
  - English: under Article 6(2) of PP 49/2022, one of the strategic goods exempt from VAT is electricity, including connection fees and electricity load charges, except for homes with a connection above 6,600 VA.
- "Untuk pelanggan listrik 3.500-6.600 VA dikenakan PPN"
  - English: For electricity customers of 3,500-6,600 VA, VAT is charged

### 2. Night discount and home-charger promotions

**In short:** Yes, a night discount exists now: 30% off the kWh rate, 22.00-05.00 WIB, to 31 December 2026, stated for customers of PLN's HCS Ultima package. The earlier HCS 2.0 version ended 30 June 2026. HCS 3.0 gives 50% off the connection fee for new connections or upgrades to 7,700 VA, household class, to 31 December 2026.

**2a. Night discount exists now: 30% off the kWh rate, 22.00-05.00 WIB, to 31 Dec 2026, for HCS Ultima customers** [V]

- Date: 2 Aug 2026 (PLN director)
- Source: Liputan6, https://www.liputan6.com/bisnis/read/8260280/promo-pln-pasang-home-charger-mobil-listrik-cuma-rp-12-jutaan
- File: `liputan6-hcs-ultima-2026-08-02.html`
- "pelanggan HCS Ultima berhak mendapatkan diskon tarif listrik sebesar 30% untuk pengisian daya kendaraan listrik pada pukul 22.00 hingga 05.00 WIB yang berlaku hingga 31 Desember 2026."
  - English: HCS Ultima customers are entitled to a 30% electricity tariff discount for charging electric vehicles from 22.00 to 05.00 WIB, valid until 31 December 2026.
- "Seluruh proses—mulai dari pengajuan, pemasangan perangkat, penambahan daya listrik jika diperlukan, hingga aktivasi layanan—dapat dilakukan dalam satu langkah melalui aplikasi PLN Mobile."
  - English: The whole process, from application, device installation and power upgrade if needed to service activation, can be done in one step through the PLN Mobile app.

**2b. Same terms in PLN's first-half 2026 release: installation from Rp11.7 million, voucher up to Rp1.3 million, 30% discount to 31 Dec 2026** [V]

- Date: 6 Aug 2026
- Source: SitusEnergi, https://situsenergi.com/2026/08/pelanggan-home-charging-pln-bertambah-21-865-pada-semester-i-2026-konsumsi-listrik-ev-melonjak/
- File: `situsenergi-hcs-semester1-2026-08-06.html`
- "PLN juga menawarkan program HCS Ultima dengan harga pemasangan mulai Rp11,7 juta, bonus voucher listrik hingga Rp1,3 juta, serta diskon tarif listrik 30 persen untuk pengisian daya pada pukul 22.00–05.00 WIB hingga 31 Desember 2026."
  - English: PLN also offers the HCS Ultima programme with installation from Rp11.7 million, an electricity voucher bonus of up to Rp1.3 million, and a 30 percent electricity tariff discount for charging from 22.00 to 05.00 WIB until 31 December 2026.

**2c. HCS Ultima package prices listed in PLN Mobile, February 2026: Rp15.83-21.10 million by charger brand** [V]

- Date: 7 Feb 2026 (IIMS)
- Source: Liputan6, https://www.liputan6.com/otomotif/read/6273582/pln-hadirkan-diskon-tambah-daya-dan-home-charging-di-iims-2026
- File: `liputan6-pln-iims-2026-02-07.html`
- "Paket ABB Obsidian ditawarkan dengan kisaran harga Rp 15,83 juta, Autel Rp 17,81 juta, Delta Rp 18,77 juta, Zhida Rp 20,48 juta, serta ABB Terra dengan estimasi Rp 21,10 juta."
  - English: The ABB Obsidian package is offered at around Rp15.83 million, Autel Rp17.81 million, Delta Rp18.77 million, Zhida Rp20.48 million, and ABB Terra at an estimated Rp21.10 million.
- "Layanan ini ditujukan untuk mendorong pengisian daya kendaraan listrik di luar jam beban puncak."
  - English: This service is meant to encourage EV charging outside peak-load hours.
- Note: The stated HCS Ultima start price differs by date and source: see contradiction C5.

**2d. GIIAS promotion: HCS Ultima from 'Rp12 million-odd', and the voucher is tied to the GIIAS booth** [V]

- Date: 2 Aug 2026
- Source: SindoNews, https://ekbis.sindonews.com/read/1734797/34/giias-2026-pln-promo-hcs-ultima-bonus-voucher-listrik-hingga-rp13juta-1785650909
- File: `sindonews-hcs-ultima-2026-08-02.html`
- "Kami memberikan Promo Harga Spesial HCS Ultima yang dijual mulai dari harga Rp12 jutaan."
  - English: We are giving a Special Price Promo on HCS Ultima, sold from around Rp12 million.
- "Pelanggan yang mengajukan HCS Ultima di Booth PLN GIIAS juga berkesempatkan untuk mendapatkan cashback voucher listrik hingga Rp1,3 juta."
  - English: Customers who apply for HCS Ultima at the PLN GIIAS booth also have the chance of a cashback electricity voucher of up to Rp1.3 million.

**2e. Connection promotion now running: HCS 3.0, 50% off the connection fee to 31 Dec 2026, household tariff class only** [V]

- Date: 31 Oct 2026
- Source: Pikiran Lampung, quoting PLN UID Lampung, https://www.pikiranlampung.com/2026/10/dukung-ekosistem-kendaraan-listrik-pln.html
- File: `pikiranlampung-hcs3-2026-10-31.html`
- "Program ini berlaku hingga 31 Desember 2026."
  - English: This programme runs until 31 December 2026.
- "Dalam program ini, diskon 50 persen berlaku untuk biaya penyambungan pemasangan baru dengan daya 7.700 VA satu fasa maupun 13.200 VA tiga fasa. Sementara untuk program diskon 50 persen tambah daya hanya berlaku untuk tambah daya dengan tujuan 1 fasa 7.700 VA dan tambah daya tujuan 3 fasa 16.500 hingga 33.000 VA."
  - English: In this programme the 50 percent discount applies to the connection fee for a new installation of 7,700 VA single-phase or 13,200 VA three-phase. The 50 percent power-upgrade discount applies only to upgrades to 7,700 VA single-phase and to 16,500-33,000 VA three-phase.
- "Program berlaku bagi pelanggan dengan golongan tarif rumah tangga."
  - English: The programme applies to customers in the household tariff class.
- "Perlu diperhatikan bahwa biaya penyambungan belum termasuk biaya NIDI, SLO, token perdana, PPN, biaya jaringan estetika, serta biaya lain di luar standar PLN."
  - English: Note that the connection fee excludes NIDI and SLO certification fees, the first token, VAT, aesthetic wiring costs and other costs outside the PLN standard.
- Note: The two HCS 3.0 reports I saved do not mention the 30% night discount. Whether a HCS 3.0 customer gets it is not stated anywhere I found.

**2e2. Second report of HCS 3.0: same terms** [V]

- Date: 1 Nov 2026
- Source: IDN Times Lampung, quoting PLN UID Lampung, https://lampung.idntimes.com/news/lampung/diskon-50-persen-home-charging-services-3-0-kendaraan-listrik-00-jx8f8-1h2srs
- File: `idntimes-lampung-hcs3-2026-11-01.html`
- "Program teranyar digulirkan PT PLN (Persero) ini berlaku hingga 31 Desember 2026."
  - English: This newest programme from PLN runs until 31 December 2026.
- Note: A text search of both HCS 3.0 pages finds no '30 persen', '30%', '22.00' or 'malam' (night).

**2f. Earlier scheme, now ended: HCS 2.0 gave the 30% night discount and 50% connection discount from 1 Jul 2025 to 30 Jun 2026** [V]

- Date: 24 Jul 2025
- Source: CNBC Indonesia, https://www.cnbcindonesia.com/news/20250724113848-4-651863/pln-gelar-diskon-50-pasang-baru-nambah-daya-charger-ev-rumahan
- File: `cnbc-hcs2-diskon-2025-07-24.html`
- "PLN juga memberikan diskon tarif sebesar 30% untuk pengisian daya kendaraan listrik bagi konsumen pada pukul 22:00 - 05:00. Seluruh promo ini berlangsung mulai dari 1 Juli 2025 hingga 30 Juni 2026."
  - English: PLN also gives a 30% tariff discount for EV charging for consumers from 22:00 to 05:00. All these promotions run from 1 July 2025 to 30 June 2026.
- "ke 7.700 VA yang awalnya Rp6.201.600 kini menjadi Rp3.100.800 setelah promo diskon."
  - English: to 7,700 VA, originally Rp6,201,600, now Rp3,100,800 after the promotional discount.
- "pasang baru golongan 1 fasa daya 7.700 VA dari harga normal sebesar Rp7.461.300 menjadi hanya Rp3.730.650"
  - English: a new single-phase 7,700 VA connection, from a normal price of Rp7,461,300 to only Rp3,730,650
- Note: The upgrade prices quoted are for 1,300 VA to 7,700 VA.

**2g. A general 50% upgrade promotion for any single-phase customer ('Energi Berdikari') ended today, 4 Nov 2026** [V]

- Date: 22 Oct-4 Nov 2026
- Source: detikFinance, https://finance.detik.com/energi/d-8719195/tambah-daya-listrik-diskon-50-begini-cara-dapatnya
- File: `detik-tambah-daya-50-2026-10-22.html`
- "Promo berlangsung mulai 22 Oktober hingga 4 November 2026."
  - English: The promotion runs from 22 October to 4 November 2026.
- "Diskon tambah daya listrik 50% berlaku bagi konsumen 1 fasa seluruh golongan tarif."
  - English: The 50% power-upgrade discount applies to single-phase consumers in all tariff classes.
- "pelanggan dengan daya awal 1.300 VA yang ingin menambah daya menjadi 7.700 VA cukup membayar Rp 3.100.800. Nilai tersebut lebih hemat 50% dibandingkan biaya tambah daya normal sebesar Rp 6.201.600."
  - English: a customer starting at 1,300 VA who wants to upgrade to 7,700 VA pays only Rp3,100,800. That is 50% less than the normal upgrade cost of Rp6,201,600.

**2h. Uptake: over 92,000 home-charging customers by June 2026; home charging used 110.55 GWh in H1 2026** [V]

- Date: H1 2026; 6 Aug 2026
- Source: SitusEnergi, https://situsenergi.com/2026/08/pelanggan-home-charging-pln-bertambah-21-865-pada-semester-i-2026-konsumsi-listrik-ev-melonjak/
- File: `situsenergi-hcs-semester1-2026-08-06.html`
- "lebih dari 92 ribu pelanggan telah memanfaatkan layanan pengisian daya kendaraan listrik di rumah hingga Juni 2026."
  - English: more than 92 thousand customers have used the home EV charging service up to June 2026.
- "Pada Semester I 2026, konsumsi listrik mencapai 110,55 gigawatt hour (GWh), naik 93,59 persen dibandingkan 57,12 GWh pada periode yang sama tahun sebelumnya."
  - English: In the first half of 2026 electricity consumption reached 110.55 GWh, up 93.59 percent from 57.12 GWh in the same period a year earlier.

**2i. Independent description of the two incentives, and that 7,700-11,000 VA is required for HCS** [V]

- Date: IETO 2026 (Nov 2025 file)
- Source: IESR, Indonesia Energy Transition Outlook 2026, https://iesr.or.id/wp-content/uploads/2025/11/Indonesia-Energy-Transition-Outlook-IETO-2026-IESR-1.pdf
- File: `iesr-ieto-2026.pdf`
- "PLN promotes HCS through two main incentives; a 30% discount on electricity rates for off-peak charging (10 PM–5 AM) and reduced fees for capacity upgrades to 7,700–11,000 VA, which are required for HCS."
- "Home charging service (HCS) dominates BEV use, consuming three times more electricity than public charging (28 GWh vs 9 GWh)."
- "in 2024, PLN offered a heavily discounted upgrade—costing around IDR 702,000 for eligible customers—while in 2025, the incentive changed to a 50% discount scheme, bringing upgrade costs to about IDR 1.5–3.5 million depending on initial capacity."

## B. Paying at a public charger

### 3. Price at PLN public chargers

**In short:** Rp2,466.78 per kWh at every charger type. On top of that a per-session service fee: none on slow or medium; at most Rp25,000 on fast; at most Rp57,000 on ultra-fast. Set by Permen ESDM 1/2023 and Kepmen ESDM 182.K/2023.

**3a. PLN public charger price: Rp2,466.78 per kWh for all four charger technologies** [V]

- Date: undated page, retrieved 4 Nov 2026
- Source: PLN, Informasi Kendaraan Listrik, https://www.pln.co.id/bisnis-kami-id/produk-dan-layanan-kami-id/informasi-kendaraan-listrik-id
- File: `pln-informasi-kendaraan-listrik-2026-11-04.html`
- "Teknologi SPKLU Rp 2.466,78 / kWh Nikmati setiap teknologi di bawah ini dengan tarif kompetitif hanya Rp 2.466,78 per kWh"
  - English: SPKLU technology Rp2,466.78 / kWh. Enjoy each technology below at a competitive tariff of only Rp2,466.78 per kWh
- "Medium Charging 7 kW - 22 kW Teknologi pengisian ulang listrik pada SPKLU dengan daya keluaran lebih dari 7 (tujuh) kilowatt sampai dengan 22 (dua puluh dua) kilowatt"
  - English: Medium Charging 7-22 kW: SPKLU charging technology with output above 7 up to 22 kilowatts
- "Fast Charging 22 kW - 50 kW Teknologi pengisian ulang listrik pada SPKLU dengan daya keluaran lebih dari 22 (dua puluh dua) kilowatt sampai dengan 50 (lima puluh) kilowatt"
  - English: Fast Charging 22-50 kW: SPKLU charging technology with output above 22 up to 50 kilowatts
- "Ultra Fast Charging > 50 kW Teknologi pengisian ulang listrik pada SPKLU dengan daya keluaran lebih dari 50 (lima puluh) kilowatt"
  - English: Ultra Fast Charging above 50 kW: SPKLU charging technology with output above 50 kilowatts
- "Standard Charging > 7 kW Teknologi pengisian ulang listrik pada SPKLU dengan daya keluaran sampai dengan 7 (tujuh) kilowatt"
  - English: Standard Charging [label: above 7 kW]: SPKLU charging technology with output up to 7 kilowatts
- Note: The per-kWh price is the same across types; the difference between types is the per-session service fee (3c). PLN's label for the lowest type reads 'Standard Charging > 7 kW' while its description says up to 7 kW; the label looks like a typo.

**3b. The regulation: Permen ESDM 1/2023 Art. 29. Energy price is the special-service tariff times a factor of at most 1.5, set by the operator; no service fee on slow or medium chargers** [V]

- Date: in force 13 Jan 2023
- Source: ESDM regulation (JDIH), https://jdih.esdm.go.id/common/dokumen-external/Permen%20ESDM%20Nomor%201%20Tahun%202023.pdf
- File: `jdih-permen-esdm-1-2023.pdf`
- "merupakan biaya pembelian tenaga listrik atau energy charge (kWh) sesuai dengan tarif tenaga listrik untuk keperluan layanan khusus menggunakan faktor pengali N paling tinggi 1,5 (satu koma lima)."
  - English: is the cost of purchasing electricity or energy charge (kWh) in line with the special-service electricity tariff, using a multiplier N of at most 1.5.
- "Penerapan faktor pengali N sebagaimana dimaksud pada ayat (1) ditetapkan oleh Badan Usaha SPKLU."
  - English: The multiplier N in paragraph (1) is set by the SPKLU operator.
- "Biaya layanan tidak dikenakan pada SPKLU dengan Teknologi Pengisian Lambat (Slow Charging), Teknologi Pengisian Menengah (Medium Charging),"
  - English: No service fee is charged at SPKLU with Slow Charging or Medium Charging technology,
- "dilakukan evaluasi setiap 2 (dua) tahun atau sewaktu-waktu apabila diperlukan."
  - English: is evaluated every 2 (two) years or at any time if needed.
- "Diundangkan di Jakarta pada tanggal 13 Januari 2023"
  - English: Promulgated in Jakarta on 13 January 2023
- Note: The special-service tariff is Rp1,644.52 per kWh (3d); times 1.5 gives PLN's Rp2,466.78.

**3c. Service-fee ceilings, per charge: fast charging at most Rp25,000; ultra-fast at most Rp57,000 (Kepmen ESDM 182.K/2023)** [V]

- Date: 31 Jul 2023
- Source: ESDM press release 337.Pers/04/SJI/2023, https://www.esdm.go.id/id/media-center/arsip-berita/percepat-ekosistem-kendaraan-listrik-pemerintah-resmi-terbitkan-tarif-dan-biaya-layanan-pengisian-listrik-pada-spklu
- File: `esdm-tarif-biaya-layanan-spklu-2023-07-31.html`
- "Besaran Biaya Layanan pengisian listrik untuk SPKLU Fast Charging paling banyak Rp25.000. Sedangkan untuk Ultrafast Charging paling banyak Rp57.000. Biaya layanan ini bersifat ceiling atau batasan maksimum dan dikenakan untuk setiap 1 (satu) kali charging"
  - English: The charging service fee for Fast Charging SPKLU is at most Rp25,000, and for Ultrafast Charging at most Rp57,000. This fee is a ceiling, charged per one charging session
- "badan usaha SPKLU dapat menerapkan biaya layanan di bawah Penetapan Menteri ESDM"
  - English: SPKLU operators may apply a service fee below the Minister's decision
- Note: I found no later decision changing these ceilings, and no published list of the fee PLN actually charges in 2026.

**3d. The special-service tariff L behind the calculation: Rp1,644.52 per kWh, Q4 2026** [V]

- Date: 26 Oct 2026
- Source: Kompas TV, https://www.kompas.tv/info-publik/698086/tarif-listrik-akhir-oktober-2026-ini-daftar-harga-per-kwh-semua-golongan
- File: `kompastv-tarif-listrik-2026-10-26.html`
- "Tarif Layanan Khusus L/TR, TM, dan TT: Rp1.644,52 per kWh"
  - English: Special-service tariff L/low, medium and high voltage: Rp1,644.52 per kWh

**3e. Press statement of the same structure, with fast defined from 25 kW** [V]

- Date: 25 Nov 2024
- Source: Kompas.com, https://otomotif.kompas.com/read/2024/11/25/161100715/sekian-tarif-charger-mobil-listrik-di-spklu
- File: `kompas-tarif-spklu-2024-11-25.html`
- "tarif tarif pengisian daya SPKLU, yaitu Rp 2.466 per kilowatt hour (kWh)."
  - English: the SPKLU charging tariff, namely Rp2,466 per kilowatt hour (kWh).
- "Rp 25.000 per pengisian untuk SPKLU Fast Charger (25 kW sampai 50 kW)."
  - English: Rp25,000 per charge for Fast Charger SPKLU (25 kW to 50 kW).
- "Rp 57.000 per pengisian untuk SPKLU Ultra Fast Charger (>50kW)."
  - English: Rp57,000 per charge for Ultra Fast Charger SPKLU (above 50 kW).
- Note: PLN's own page draws the fast band from 22 kW; see contradiction C6.

**3f. A 2026 press statement that the price still stands** [V]

- Date: 23 Feb 2026
- Source: VIVA Otomotif, https://www.viva.co.id/otomotif/1881849-seberapa-efisien-pasang-panel-surya-di-rumah-untuk-mengecas-mobil-listrik
- File: `viva-panel-surya-mobil-listrik-2026-02-23.html`
- "tarif pengisian publik berada di kisaran Rp2.466 per kWh dengan tambahan biaya layanan untuk pengisian cepat maupun ultra cepat."
  - English: the public charging tariff is around Rp2,466 per kWh with an additional service fee for fast and ultra-fast charging.

## C. Petrol

### 4. Pertamina pump prices

**In short:** Jakarta and Java, November 2026: Pertalite Rp10,000; Pertamax Rp15,950; Pertamax Turbo Rp19,600 per litre.

**4a. Pump prices, Jabodetabek, November 2026: Pertalite Rp10,000; Pertamax Rp15,950; Pertamax Green Rp19,150; Pertamax Turbo Rp19,600 per litre** [V]

- Date: 3 Nov 2026
- Source: Okezone, citing Pertamina's site, https://economy.okezone.com/amp/2026/11/03/320/3251724/harga-bbm-pertamina-hari-ini-3-november-2026-cek-pertalite-hingga-pertamax
- File: `okezone-bbm-2026-11-03.html`
- "Harga BBM Pertamax masih dijual Rp15.950 per liter. Harga BBM Pertamax Green dijual Rp19.150 per liter dan Pertamax Turbo dibanderol Rp19.600 per liter."
  - English: Pertamax is still sold at Rp15,950 per litre. Pertamax Green is sold at Rp19,150 per litre and Pertamax Turbo is priced at Rp19,600 per litre.
- "Sementara harga BBM subsidi seperti Pertalite tetap Rp10.000 per liter dan Biosolar juga tetap Rp6.800 per liter."
  - English: Subsidised fuel: Pertalite stays at Rp10,000 per litre and Biosolar stays at Rp6,800 per litre.
- "Pertamina tidak menaikkan harga BBM di tengah lonjakan harga minyak dunia yang menembus level USD100 per barel."
  - English: Pertamina did not raise fuel prices amid a surge in world oil prices past USD100 per barrel.

**4b. Same prices for DKI Jakarta and the rest of Java, province by province** [V]

- Date: 2 Nov 2026
- Source: detikSulsel, https://www.detik.com/sulsel/bisnis/d-8734445/harga-terbaru-bbm-pertamina-november-2026-naik-atau-turun/amp
- File: `detik-bbm-november-2026-11-02.html`
- "DKI Jakarta Pertalite: Rp 10.000 Pertamax: Rp 15.950 Pertamax Pertashop: Rp 15.850 Pertamax Turbo: Rp 19.600 Pertamax Green: Rp 19.150"
  - English: DKI Jakarta: Pertalite Rp10,000; Pertamax Rp15,950; Pertamax at Pertashop outlets Rp15,850; Pertamax Turbo Rp19,600; Pertamax Green Rp19,150
- "Jawa Tengah Pertalite: Rp 10.000 Pertamax: Rp 15.950 Pertamax Pertashop: Rp 15.850 Pertamax Turbo: Rp 19.600 Pertamax Green: Rp 19.150"
  - English: Central Java: the same prices

**4c. When the Pertamax price last moved: two sources disagree** [V]

- Date: 1 Nov 2026
- Source: Beritasatu and VIVA, https://www.beritasatu.com/ekonomi/3037983/cek-harga-bbm-pertamina-1-november-2026-pertamax-berubah
- File: `beritasatu-bbm-2026-11-01.html`
- "Harga Pertamax di wilayah Jabodetabek tercatat Rp 15.950 per liter. Harga tersebut tidak berubah sejak 1 Agustus 2026."
  - English: The Pertamax price in Jabodetabek is recorded at Rp15,950 per litre. That price has not changed since 1 August 2026.
- Note: See 4d and contradiction C7.

**4d. VIVA, citing MyPertamina: prices last updated 2 Sep 2026** [V]

- Date: 1 Nov 2026
- Source: VIVA, https://www.viva.co.id/bisnis/1940139-daftar-harga-bbm-pertamina-1-november-2026-pertalite-rp10000-pertamax-belum-berubah
- File: `viva-bbm-2026-11-01.html`
- "Berdasarkan informasi dari situs resmi MyPertamina, harga sejumlah produk BBM Pertamina masih sama seperti bulan sebelumnya. Harga tersebut terakhir diperbarui pada 2 September 2026 dan masih berlaku hingga 1 November 2026."
  - English: According to the official MyPertamina site, the prices of several Pertamina fuels are the same as last month. Those prices were last updated on 2 September 2026 and still apply until 1 November 2026.
- Note: Pertamina's own price page (mypertamina.id) loads its data by script; my fetch showed no prices, so no copy was kept and I rely on these reports.

## D. Can a normal house charge a car?

### 5. How household customers split by connection size

**In short:** Statistik PLN does not publish the split: no edition I checked (2015, 2019, 2023, 2024, 2025) goes below R-1, R-2 and R-3. The split below 2,200 VA exists only as a statement by PLN's president director in December 2024: 450 VA 24.6 million, 900 VA 38 million, 1,300 VA 14.1 million, 2,200 VA 4.6 million, of 84 million households. End-2025 class totals: R-1 84.5 million, R-2 2.37 million, R-3 0.51 million.

**5a. Latest official count by tariff class, end 2025: R-1 (450-2,200 VA) 84,522,694; R-2 (3,500-5,500 VA) 2,365,289; R-3 (6,600 VA+) 511,665; all customers 96,174,234** [V]

- Date: end 2025; PDF dated 29 Jul 2026
- Source: PLN, Statistics PLN 2025, Table 14, https://www.pln.co.id/webapi/media/file/webkorp/asset/Statistik-2025-2907.pdf
- File: `pln-statistik-2025-edition-2026-07-29.pdf`
- "R-1 84.522.694 77.793,67 115.516,70 110.872.144.904,25"
  - English: R-1: customers 84,522,694; connected 77,793.67 MVA; sold 115,516.70; revenue Rp110,872,144,904.25 thousand
- "R-2 2.365.289 10.155,41 12.173,80 20.679.599.904,08"
  - English: R-2: customers 2,365,289; connected 10,155.41 MVA; sold 12,173.80; revenue Rp20,679,599,904.08 thousand
- "R-3 511.665 6.229,62 6.873,35 11.661.965.233,63"
  - English: R-3: customers 511,665; connected 6,229.62 MVA; sold 6,873.35; revenue Rp11,661,965,233.63 thousand
- "Total 96.174.234 192.620,59 317.691,86 353.493.374.051,90"
  - English: Total: customers 96,174,234
- "Kelompok rumah tangga, adalah penjumlahan golongan tarif R-1, R-2, dan R-3."
  - English: The household group is the sum of tariff classes R-1, R-2 and R-3.
- "84.665.236*) pelanggan pada akhir tahun 2024 menjadi 87.404.502*) pelanggan pada akhir tahun 2025"
  - English: 84,665,236 customers at the end of 2024 to 87,404,502 customers at the end of 2025
- "*) Termasuk Pelanggan Alat Penyalur Daya Listrik (APDAL)"
  - English: *) Including customers of electrical power distribution equipment (APDAL)
- Note: THE BOOK HAS NO 450 / 900 / 1,300 / 2,200 VA ROWS. Table 14 stops at R-1. The class-to-VA mapping comes from the tariff lists in 1c. The intro's household total (87,404,502) is slightly above the sum of the three rows; its footnote says it includes APDAL customers, which likely explains the gap. The 'Sold' column header says MWh but the size implies GWh.

**5b. Same table one year earlier, end 2024: R-1 81,982,399; R-2 2,249,430; R-3 428,553; all customers 92,877,292** [V]

- Date: end 2024
- Source: PLN, Statistics PLN 2024, Table 14, https://www.pln.co.id/webapi/media/file/webkorp/asset/Statistik2024.pdf
- File: `pln-statistik-2024-edition-2025.pdf`
- "R-1 81.982.399 74.615,47 111.894,17 120.422.876.515,97"
  - English: R-1: customers 81,982,399
- "R-2 2.249.430 9.645,26 12.028,04 20.417.528.860,08"
  - English: R-2: customers 2,249,430
- "R-3 428.553 5.397,26 6.510,89 11.020.891.655,99"
  - English: R-3: customers 428,553
- "Total 92.877.292 182.026,25 306.219,42 353.188.837.189,74"
  - English: Total: customers 92,877,292
- Note: I also checked the 2015, 2019 and 2023 editions (not kept) and they have no VA rows either.

**5c. The split inside R-1, the only one published: 450 VA 24.6 million; 900 VA 38 million; 1,300 VA 14.1 million; 2,200 VA 4.6 million; total 81.4 million of 84 million household customers** [V]

- Date: Dec 2024
- Source: CNBC Indonesia, https://www.cnbcindonesia.com/news/20241225150446-4-598680/ada-batasan-ini-hitungan-biaya-pengeluaran-listrik-setelah-diskon-50
- File: `cnbc-diskon-listrik-rincian-2024-12-25.html`
- "jumlah pelanggan yang menerima diskon tarif listrik ini mencapai 81,4 juta pelanggan Rumah Tangga (RT) atau setara dengan 97% dari total 84 juta pelanggan golongan rumah tangga PLN."
  - English: the customers receiving this tariff discount reach 81.4 million household customers, equal to 97% of the total 84 million household customers of PLN.
- "Pelanggan yang dikenakan diskon tarif listrik 50% tersebut antara lain 24,6 juta pelanggan dengan daya listrik 450 VA, kemudian 38 juta pelanggan 900 VA, lalu 14,1 juta pelanggan 1.300 VA dan 4,6 juta pelanggan 2.200 VA."
  - English: The customers given the 50% discount include 24.6 million customers at 450 VA, 38 million at 900 VA, 14.1 million at 1,300 VA and 4.6 million at 2,200 VA.
- Note: This is the figure to use for the split. It comes from PLN's president director at the government press conference of 16 Dec 2024, as reported; I found no PLN table behind it.

**5d. Liputan6 reports the same split in Darmawan Prasodjo's words, and gives 450 VA as both 24.6 and 24.7 million in one article** [V]

- Date: 16 Dec 2024; article 18 Dec 2024
- Source: Liputan6, https://www.liputan6.com/bisnis/read/5840311/814-juta-pelanggan-pln-bisa-dapat-diskon-listrik-50-siapa-saja
- File: `liputan6-diskon-listrik-2024-12-18.html`
- "Jumlah pelanggan rumah tangga yang terdaftar saat ini sebesar 84 juta, sedangkan pelanggan kategori 2.200 VA ke bawah sebanyak 81,4 juta."
  - English: Registered household customers currently number 84 million, while customers at 2,200 VA and below number 81.4 million.
- "Terdiri dari 24,6 juta pelanggan 450 Watt, kemudian 38 juta pelanggan 900 Watt, 14,1 juta pelanggan 1.300 Watt, dan 4,6 juta pelanggan 2.200 Watt."
  - English: Made up of 24.6 million customers at 450 Watt, then 38 million at 900 Watt, 14.1 million at 1,300 Watt and 4.6 million at 2,200 Watt.
- "pelanggan rumah tangga dengan daya 450 VA sebanyak 24,7 juta pelanggan, 900 VA sebanyak 38 juta pelanggan, 1.300 VA sebanyak 14,1 juta pelanggan, dan 2.200 VA sebanyak 4,6 juta pelanggan."
  - English: household customers at 450 VA number 24.7 million, at 900 VA 38 million, at 1,300 VA 14.1 million, and at 2,200 VA 4.6 million.
- "tutur Direktur Utama PLN Darmawan Prasodjo dalam Konferensi Pers Paket Kebijakan Ekonomi di Kantor Kementerian Perekonomian, Jakarta, Senin (16/12/2024)."
  - English: said PLN president director Darmawan Prasodjo at the Economic Policy Package press conference at the Coordinating Ministry, Jakarta, Monday (16 Dec 2024).
- Note: 24.6 + 38 + 14.1 + 4.6 = 81.3; with 24.7 the parts add to the stated 81.4. Small rounding gap, flagged in C1.

**5e. Third report of the same split (Kontan)** [V]

- Date: 25 Dec 2024
- Source: Kontan, https://industri.kontan.co.id/news/berlaku-1-januari-2025-cek-golongan-listrik-pln-yang-kena-tarif-ppn-12
- File: `kontan-ppn-listrik-golongan-2024-12-25.html`
- "Diskon listrik 50% ini diberikan untuk 81,4 juta pelanggan PLN yang terdiri dari 24,6 juta pelanggan 450 VA, 38 juta pelanggan 900 VA, 14,1 juta pelanggan 1.300 VA, dan 4,6 juta pelanggan 2.200 VA."
  - English: This 50% discount goes to 81.4 million PLN customers, made up of 24.6 million at 450 VA, 38 million at 900 VA, 14.1 million at 1,300 VA and 4.6 million at 2,200 VA.

**5f. ESDM's official total for the same group: 81.42 million households up to 2,200 VA** [V]

- Date: 31 Dec 2024
- Source: ESDM press release, https://www.esdm.go.id/id/media-center/arsip-berita/masuki-awal-tahun-2025-pemerintah-putuskan-tarif-listrik-tetap-dan-berikan-diskon-untuk-rumah-tangga
- File: `esdm-diskon-listrik-2024-12-31.html`
- "diskon 50% biaya listrik kepada pelanggan rumah tangga PT PLN (Persero) dengan daya terpasang listrik sampai dengan daya 2.200 VA yang menyasar 81,42 juta pelanggan."
  - English: a 50% electricity discount for PLN household customers with an installed connection up to 2,200 VA, targeting 81.42 million customers.
- Note: ESDM gives the total only, not the split.

**5g. A later partial marker: about 79.3 million households at 1,300 VA and below** [V]

- Date: May 2025
- Source: CNBC Indonesia, quoting the Coordinating Ministry's secretary, https://www.cnbcindonesia.com/news/20250530154741-4-637339/daftar-pelanggan-yang-akan-dapat-diskon-tarif-listrik-50-di-juni-juli
- File: `cnbc-diskon-793juta-2025-05-30.html`
- "diskon tarif listrik sebesar 50% akan berlaku untuk sekitar 79,3 juta pelanggan rumah tangga, terutama untuk pelanggan 1.300 VA ke bawah."
  - English: the 50% tariff discount will apply to about 79.3 million household customers, mainly customers at 1,300 VA and below.
- Note: The word 'terutama' (mainly) makes this looser than it looks, and the programme was later cancelled (5h). A second reference point only.

**5h. That June-July 2025 discount did not go ahead** [V]

- Date: 3 Jun 2025
- Source: CNBC Indonesia, https://www.cnbcindonesia.com/news/20250603082150-4-638026/diskon-tarif-listrik-50-batal-sri-mulyani-beberkan-alasannya
- File: `cnbc-diskon-listrik-batal-2025-06-03.html`
- "Diskon Tarif Listrik 50% Batal, Sri Mulyani Beberkan Alasannya"
  - English: 50% electricity tariff discount cancelled; Sri Mulyani explains why

**5i. How many of those customers are subsidised: 33,041,512 at 450 VA or 900 VA combined** [V]

- Date: customer data as of April 2023
- Source: KPK / Stranas PK, https://www.kpk.go.id/id/ruang-informasi/berita/stranas-pk-ingatkan-rekomendasi-subsidi-listrik-agar-tepat-sasaran
- File: `kpk-subsidi-listrik-2023-11-17.html`
- "Dari total 33.041.512 pelanggan PLN yang mendapat subsidi listrik 450 VA atau 900 VA, hanya 50,25% atau 16.601.914 pelanggan, yang NIK-nya sudah padan dengan DTKS."
  - English: Of the total 33,041,512 PLN customers receiving the 450 VA or 900 VA subsidy, only 50.25% or 16,601,914 have an ID number matched to the social welfare database.
- "temuan Stranas PK berdasarkan data pelanggan per April 2023"
  - English: the Stranas PK finding, based on customer data as of April 2023
- Note: Old, but the only official count found of subsidised customers. No split between 450 VA and subsidised 900 VA, and no count for the 900 VA non-subsidised (RTM) group.

**5j. Plain press statement of what most houses have** [V]

- Date: 14 Jul 2022
- Source: Kompas.com, https://otomotif.kompas.com/read/2022/07/14/114200515/mengecas-baterai-wuling-air-ev-di-rumah-butuh-daya-minimal-2.200-w
- File: `kompas-wuling-air-ev-2200w-2022-07-14.html`
- "Untuk rumah tangga, mayoritas menggunakan daya listrik 900 VA hingga 1.300 VA."
  - English: For households, the majority use 900 VA to 1,300 VA.

**5k. PLN's statistics index lists editions 2014 to 2025; the 2025 file is the newest** [V*]

- Date: retrieved 4 Nov 2026
- Source: PLN, Laporan Statistik, https://www.pln.co.id/hubungan-investor-id/publikasi-investor-id/laporan-statistik-id
- File: `pln-laporan-statistik-index-2026-11-04.html`
- "https://www.pln.co.id/webapi/media/file/webkorp/asset/Statistik-2025-2907.pdf" (found in embedded page data, see [V*])

### 6. How much power home charging draws

**In short:** PLN says at least 7,700 VA for a car, and that the charger draws about 7,000 VA on average. That refers to PLN's home-charging service, which fits a wall charger. Portable chargers draw far less: about 2.2 kW in ICCT's assumption, 2,200-3,500 W in an installer's table, and Wuling said 2,200 W minimum in 2022. BYD's published portable-charger figure was not found.

**6a. PLN: at least 7,700 VA for a car; the home charger needs about 7,000 VA on average** [V]

- Date: 3 Dec 2024, hearing with DPR Commission VI
- Source: CNBC Indonesia, https://www.cnbcindonesia.com/news/20241203134507-4-592987/catat-ini-minimal-daya-listrik-rumah-untuk-bisa-charger-mobil-listrik
- File: `cnbc-minimal-daya-charger-2024-12-03.html`
- "setidaknya daya listrik minimum yang dibutuhkan untuk pengguna kendaraan listrik melakukan pengisian daya di rumah minimal sebesar 7.700 Volt Ampere (VA) untuk mobil."
  - English: the minimum power needed for EV users to charge at home is at least 7,700 Volt Ampere (VA) for cars.
- "untuk home charging ini kan daya yang diperlukan rata-rata sekitar 7.000 VA."
  - English: for home charging the power needed is on average about 7,000 VA.
- "Mobil listrik ini layaknya handphone. Pengisian daya dilakukan pada malam hari di rumah masing-masing. SPKLU hanya digunakan ketika perjalanan jarak jauh"
  - English: An electric car is like a mobile phone. Charging is done at night at each person's home. SPKLU are used only on long journeys
- "Adapun promo pasang baru home charging untuk meningkatkan daya menjadi 7.700 VA hanya dikenakan biaya sebesar Rp 850 ribu."
  - English: The new home-charging connection promotion, raising the supply to 7,700 VA, costs only Rp850 thousand.

**6b. PLN repeated the 7,700 VA advice in 2025; owners can keep a separate token (meter) for the charger** [V]

- Date: 10 Sep 2025
- Source: Kompas.com, https://otomotif.kompas.com/read/2025/09/10/130100415/charge-mobil-listrik-di-rumah-ini-daya-listrik-minimalnya
- File: `kompas-daya-minimal-charge-2025-09-10.html`
- "PLN menyarankan daya listrik minimal 7.700 Volt Ampere (VA) agar pengisian daya kendaraan listrik bisa berjalan optimal."
  - English: PLN advises at least 7,700 Volt Ampere (VA) so that EV charging runs optimally.
- "token listrik untuk wall charger dipisahkan dari listrik rumah."
  - English: the electricity token for the wall charger is kept separate from the house electricity.

**6c. BYD Atto 1: portable charger in the box, wall charger Rp8.5 million extra, needs a 7,700 W home supply** [V]

- Date: 15 Aug 2025 (BYD's Luther Panjaitan)
- Source: detikOto, https://oto.detik.com/mobil-listrik/d-8062154/byd-atto-1-dijual-tanpa-wall-charger-segini-tambah-biaya-kalau-mau-pasang
- File: `detik-atto1-tanpa-wall-charger-2025-08-15.html`
- "BYD Atto 1 dipasarkan tanpa fasilitas wall charger"
  - English: BYD Atto 1 is sold without a wall charger
- "harga device wall charger-nya saja kisaran Rp 8,5 juta."
  - English: the wall charger device alone costs about Rp8.5 million.
- "Menurut Luther, untuk wall charger yang harganya Rp 8,5 juta tersebut, butuh setidaknya listrik rumah tangga berdaya 7.700 watt."
  - English: According to Luther, the Rp8.5 million wall charger needs a household supply of at least 7,700 watts.

**6d. Atto 1 wall charger rated 7.7 kW; only a portable charger is included** [V]

- Date: 15 Aug 2025
- Source: Oto.com, https://www.oto.com/berita-mobil/konsumen-atto-1-butuh-wall-charger-byd-sediakan-dengan-harga-rp8-jutaan
- File: `oto-atto1-wall-charger-2025-08-15.html`
- "BYD tidak menyertakan perangkat pengisian daya atau wall charger 7,7 kW yang biasanya ditempatkan di rumah. Pihak perusahaan hanya menyertakan portable charger untuk pengisian daya di rumah."
  - English: BYD does not include the 7.7 kW charger or wall charger usually placed at home. The company includes only a portable charger for charging at home.

**6d2. What a wall charger costs on top: Rp8.5 million device, Rp7-8 million upgrade without a promotion, Rp16-17 million in all; Rp850,000 upgrade under a past promotion** [V]

- Date: 23 Aug 2025
- Source: Kompas.com, from BYD and PLN, https://otomotif.kompas.com/read/2025/08/23/092200115/hitung-biaya-tambahan-untuk-instalasi-wall-charger-byd-atto-1
- File: `kompas-biaya-wall-charger-atto1-2025-08-23.html`
- "Berdasarkan informasi dari BYD dan PLN, wall charger Atto 1 memerlukan daya minimum 7.700 VA untuk berfungsi secara optimal."
  - English: According to BYD and PLN, the Atto 1 wall charger needs a minimum of 7,700 VA to work optimally.
- "Jika tanpa adanya promo, biaya untuk penambahan daya bisa mencapai Rp 7 juta hingga Rp 8 juta, sehingga total pengeluaran untuk perangkat charger dan penyesuaian listrik dapat mencapai Rp16 juta hingga Rp17 juta."
  - English: Without a promotion the power upgrade can reach Rp7-8 million, so the total for charger device and electrical changes can reach Rp16-17 million.

**6e. Atto 1 portable charger: 0-100% may take 14-20 hours; car's AC inlet accepts up to 6.6 kW** [V]

- Date: 6 Oct 2025
- Source: detikOto, https://oto.detik.com/mobil-listrik/d-8147716/byd-atto-1-jadi-mobil-pertama-fitur-fiturnya-emang-sesuai-banget
- File: `detik-atto1-mobil-pertama-2025-10-06.html`
- "BYD Atto 1 dibekali colokan AC yang bisa mengakomodir hingga 6,6 kW."
  - English: The BYD Atto 1 has an AC socket that accepts up to 6.6 kW.
- "Waktu pengisian dengan portable charger AC itu terdengar lama, dari titik nol hingga 100 persen mungkin bisa memakan waktu 14 hingga 20 jam."
  - English: Charging time with the AC portable charger sounds long: from zero to 100 percent it may take 14 to 20 hours.
- "Pengisian malam normal misalnya dari 20 hingga 90% rasanya pengisian jauh lebih singkat."
  - English: A normal overnight charge, say from 20 to 90%, feels much shorter.

**6f. Atto 1 portable charger power, loosely stated: about two-point-something kW** [V]

- Date: 14 Aug 2025
- Source: Realitas Online, https://www.realitasonline.id/otomotif/102415728720/waktu-pengisian-byd-atto-1-dengan-portable-charger-bawaan-seberapa-lama-sebenarnya-untuk-isi-baterai-dari-kosong-hingga-penuh
- File: `realitasonline-atto1-portable-2025-08-14.html`
- "Portable charger bawaan biasanya hanya mengisi dengan daya sekitar dua ribuan watt atau sekitar dua koma sekian kilowatt."
  - English: The included portable charger usually charges at only about two thousand-odd watts, or about two-point-something kilowatts.
- Note: Weak source and no exact figure. BYD's own published figure for the portable charger was not found. A dealer blog says ~7 kW (C8), which is not credible for a plug-in cable.

**6f2. A dealer blog's outlier: portable charger ~7 kW, stated for 60-82 kWh BYD models** [V]

- Date: undated, retrieved 4 Nov 2026
- Source: Dealer BYD BIPO (blog), https://byd-id.com/penggunaan-charger-byd-dengan-daya-ac-dc/
- File: `bydbipo-penggunaan-charger-2026-11-04.html`
- "Portable charger: ~7 kW (rumah); pengisian penuh baterai 60–82 kWh memakan waktu 8–22 jam"
  - English: Portable charger: about 7 kW (home); a full charge of a 60-82 kWh battery takes 8-22 hours
- Note: Not a figure for the Atto 1, and at odds with 6f and 6p. Do not use.

**6g. Atto 1 dealer spec: AC 6.6 kW on all variants; DC 30 kW (Standard, Dynamic), 40 kW (Premium)** [V]

- Date: undated, retrieved 4 Nov 2026
- Source: BYD Tangerang (dealer), https://indonesia.byd-tangerang.com/atto1.php
- File: `bydtangerang-atto1-harga-2026-11-04.html`
- "DC Charging Max 30 kW 30 kW 40 kW AC Charging 6,6 kW 6,6 kW 6,6 kW"
  - English: Maximum DC charging 30 kW, 30 kW, 40 kW; AC charging 6.6 kW on all three variants

**6g2. Press disagreement on the Atto 1's AC limit: Carvaganza says 7 kW; GridOto says up to 6.6 kW** [V]

- Date: 18 Aug 2025
- Source: Carvaganza, https://carvaganza.com/beli-atto-1-tidak-termasuk-charger-di-rumah-byd-tawarkan-beli-terpisah/
- File: `carvaganza-atto1-charger-2025-08-18.html`
- "Secara teknis, Atto 1 mendukung pengisian daya AC 7 kW untuk kebutuhan harian."
  - English: Technically the Atto 1 supports 7 kW AC charging for daily needs.

**6g3. GridOto on the AC limit** [V]

- Date: 31 Jul 2025
- Source: GridOto, https://www.gridoto.com/read/224279661/colokan-byd-atto-1-enak-banget-bisa-dicas-di-rumah-atau-spklu-fast-charging
- File: `gridoto-colokan-atto1-2025-07-31.html`
- "Baik Atto 1 Dynamic maupun Atto 1 Premium, pada colokan AC Type 2 mampu mengisi daya hingga 6,6 kW."
  - English: Both Atto 1 Dynamic and Premium can charge at up to 6.6 kW on the AC Type 2 socket.

**6h. Wuling Air ev: Wuling said minimum 2,200 W just for the car** [V]

- Date: 14 Jul 2022
- Source: Kompas.com, quoting Wuling's Danang Wiratmoko, https://otomotif.kompas.com/read/2022/07/14/114200515/mengecas-baterai-wuling-air-ev-di-rumah-butuh-daya-minimal-2.200-w
- File: `kompas-wuling-air-ev-2200w-2022-07-14.html`
- "Minimum 2.200 W khusus untuk mengisi daya Air ev saja"
  - English: Minimum 2,200 W just for charging the Air ev
- Note: These are 2022 launch statements for the first Air ev. No newer maker statement could be saved because wuling.id refused the request.

**6i. Air ev charging times: at 2.2 kW, 20-100% takes 8.5-11 h; at 6.6 kW, 4 h** [V]

- Date: 19 Jul 2022
- Source: Carvaganza, https://carvaganza.com/cuma-butuh-4-jam-ngecas-wuling-air-ev-di-rumah/
- File: `carvaganza-wuling-air-ev-2022-07-19.html`
- "Dengan daya 2.2 kW bisa memakan waktu 8,5 hingga 11 jam dari 20 persen sampai full. Sementara dengan daya 6,6 kW cuma butuh 4 jam saja (20 persen-100 persen)."
  - English: At 2.2 kW it can take 8.5 to 11 hours from 20 percent to full. At 6.6 kW it takes just 4 hours (20 to 100 percent).
- "Jadi jika daya listrik rumah tangga Anda di bawah itu, maka harus di-upgrade dulu ke PLN"
  - English: So if your household supply is below that, you must first upgrade with PLN

**6j. Wuling and PLN in 2022: 2,200 W normal charging 7-8 h, about 3,300 W in 3-4 h; PLN's sales director advised 5,500 VA to be safe** [V]

- Date: 24 Sep 2022
- Source: Otodriver, https://otodriver.com/berita/2022/mau-memboyong-wuling-air-ev-segini-daya-listrik-yang-dibutuhkan-di-rumah-mauciibfmah
- File: `otodriver-wuling-air-ev-daya-2022-09-24.html`
- "membutuhkan daya 2200 watt waktu pengisian normal 7 sampai 8 jam dan daya sekitar 3.300 watt untuk fast charging dengan durasi pengisian sekitar 3 sampai 4 jam."
  - English: needs 2,200 watts for normal charging of 7 to 8 hours and about 3,300 watts for fast charging of about 3 to 4 hours.
- "Jadi supaya aman 5500 VA untuk kendaraan listrik, dan akan ada diskon nantinya"
  - English: So to be safe, 5,500 VA for an electric vehicle, and there will be a discount later

**6k. Wuling New Air ev listing today: 17.3 kWh AC 0-100% about 8.5 h; 26.7 kWh about 4 h; portable cable included** [V]

- Date: listing 2026, retrieved 4 Nov 2026
- Source: Moladin, https://moladin.com/mobil-baru/wuling/wuling-new-air-ev/
- File: `moladin-wuling-new-air-ev-2026-11-04.html`
- "Kabel Pengisi Daya Portable Ada Kapasitas Baterai 17.3 Regenerative Braking Ada AC Charging 0–100% ±8.5 hours"
  - English: Portable charging cable: yes. Battery capacity 17.3. Regenerative braking: yes. AC charging 0-100% about 8.5 hours
- "Kabel Pengisi Daya Portable Ada Kapasitas Baterai 26.7 Regenerative Braking Ada AC Charging 0–100% ±4 hours"
  - English: Portable charging cable: yes. Battery capacity 26.7. Regenerative braking: yes. AC charging 0-100% about 4 hours

**6l. Wuling Aira ev: AC 20-100% about 4.8 h (16.2 kWh) and 7.2 h (25.1 kWh), from Wuling's spec table** [V]

- Date: 15 Oct 2026
- Source: Otosia / Liputan6, https://otosia.liputan6.com/otosia/read/8313554/harga-mobil-wuling-aira-ev
- File: `otosia-wuling-aira-harga-2026-10-15.html`
- "Pengisian AC (20% sampai 100%) Sekitar 4,8 jam Sekitar 7,2 jam Pengisian DC (30% sampai 80%) Sekitar 35 menit Sekitar 35 menit"
  - English: AC charging (20% to 100%) about 4.8 hours, about 7.2 hours; DC charging (30% to 80%) about 35 minutes, about 35 minutes
- Note: The kW of the Aira's charger was not found.

**6m. An installer's table: 10 A portable about 2,200 W needs 2,200 VA; 16 A about 3,500 W needs 3,500 VA; 7 kW wall charger needs 7,700 VA** [V]

- Date: 12 Aug 2026
- Source: Titantek (installer), https://titantek.id/artikel/berapa-watt-charging-mobil-listrik-rumah/
- File: `titantek-berapa-watt-charging-2026-08-12.html`
- "Portable charger 10A sekitar 2.200 watt 2.200 VA (pas-pasan, matikan perangkat besar lain saat charging) Portable charger 16A sekitar 3.500 watt 3.500 VA Wall charger 7kW 7.000 watt 7.700 VA"
  - English: Portable charger 10A, about 2,200 watts, 2,200 VA (tight, switch off other large appliances while charging). Portable charger 16A, about 3,500 watts, 3,500 VA. Wall charger 7 kW, 7,000 watts, 7,700 VA.

**6n. A second installer: 2,200 VA not recommended without an upgrade; 3,500 VA portable only; 5,500 VA a 3.7 kW wallbox; 7,700 VA a 7 kW wallbox** [V]

- Date: 8 Aug 2026
- Source: Elmecon (installer), https://elmecon-mk.com/panduan-memilih-ev-charger-rumahan-sesuai-daya-pln/
- File: `elmecon-panduan-ev-charger-2026-08-08.html`
- "2.200 VA Sangat terbatas Tidak disarankan tanpa upgrade daya 3.500 VA 1.500-2.000 watt Portable charger, bukan wallbox 5.500 VA 2.500-3.500 watt Wallbox 3,7 kW single phase 7.700 VA 4.500-5.500 watt Wallbox 7 kW single phase"
  - English: 2,200 VA: very limited, not recommended without a power upgrade. 3,500 VA: 1,500-2,000 watts spare, portable charger, not a wallbox. 5,500 VA: 2,500-3,500 watts spare, 3.7 kW single-phase wallbox. 7,700 VA: 4,500-5,500 watts spare, 7 kW single-phase wallbox.

**6o. A workshop owner's lower figure: 3,500 W minimum** [V]

- Date: 24 Nov 2024
- Source: Kompas.com, quoting Lung Lung of Dokter Mobil, https://otomotif.kompas.com/read/2024/11/24/174100415/sekian-daya-listrik-yang-ideal-untuk-charger-mobil-listrik-di-rumah
- File: `kompas-daya-ideal-charger-2024-11-24.html`
- "kapasitas daya listrik rumah minimal yang direkomendasikan untuk pengisian mobil listrik adalah 3.500 watt."
  - English: the minimum recommended household capacity for charging an electric car is 3,500 watts.

**6p. Research assumption: portable chargers under 3 kW (2.2 kW assumed); wall chargers 7 kW; about 20% of EV owners use wall chargers; 99% of housing is single-family** [V]

- Date: Feb 2024
- Source: ICCT working paper, Charging Indonesia's Vehicle Transition, https://theicct.org/wp-content/uploads/2024/02/ID-88-%E2%80%93-Indonesia-charging_final2.pdf
- File: `icct-indonesia-charging-2024-02.pdf`
- "it has a power output below 3 kW."
- "This study assumed portable chargers in Indonesia have a 2.2 kW capacity"
- "Based on PLN data, around 20% of EV owners use wall chargers."
- "99% of Indonesian housing is single-family houses rather than apartment complexes."
- "PLN also assumed 80% of electric passenger car owners charge at home overnight and that vehicle batteries are full before work commutes."

## E. Public chargers

### 7. Chargers and cars on the road

**In short:** Counts depend on the source and unit: 4,892 (ESDM, May 2026), 5,081 (PLN, September 2026), 7,062 machines at 5,189 locations (ESDM data via DataIndonesia, 3 November 2026). Target 62,918 by 2030. Electric passenger cars: 223,100 (Kemenperin, April 2026) or about 119,000 (ESDM, February 2026). All electric vehicles: 541,678 (Kemenperin, August 2026). Province list exists (7a, 7h). No current Korlantas figure found.

**7a. Newest count: 7,062 charging machines at 5,189 locations, from ESDM data, as of 3 Nov 2026, with a province list** [V]

- Date: 3 Nov 2026
- Source: DataIndonesia.id, processing ESDM data, https://dataindonesia.id/energi-sda/detail/provinsi-dengan-jumlah-mesin-spklu-terbanyak-di-indonesia-per-3-november-2026-jakarta-nomor-1
- File: `dataindonesia-spklu-provinsi-2026-11-03.article.txt`
- "Berdasarkan data Kementerian Energi dan Sumber Daya Mineral (ESDM) yang diolah DataIndonesia.id per 3 November 2026, terdapat 7.062 mesin SPKLU yang tersebar di 5.189 lokasi di Indonesia."
  - English: According to ESDM data processed by DataIndonesia.id as of 3 November 2026, there are 7,062 SPKLU machines spread across 5,189 locations in Indonesia.
- "Jakarta: 1.766 mesin Jawa Barat: 1.331 mesin Jawa Timur: 641 mesin Jawa Tengah: 612 mesin Banten: 608 mesin Sumatra Utara: 300 mesin Bali: 256 mesin Sulawesi Selatan: 210 mesin Lampung: 171 mesin Sumatra Barat: 147 mesin Kalimantan Timur: 135 mesin Sumatra Selatan: 114 mesin DI Yogyakarta: 83 mesin Nusa Tenggara Barat: 79 mesin Riau: 66 mesin Kalimantan Barat: 66 mesin Kalimantan Selatan: 63 mesin Aceh: 57 mesin Jambi: 45 mesin Nusa Tenggara Timur: 40 mesin Kepulauan Bangka Belitung: 36 mesin Bengkulu: 35 mesin"
  - English: Jakarta 1,766 machines; West Java 1,331; East Java 641; Central Java 612; Banten 608; North Sumatra 300; Bali 256; South Sulawesi 210; Lampung 171; West Sumatra 147; East Kalimantan 135; South Sumatra 114; DI Yogyakarta 83; West Nusa Tenggara 79; Riau 66; West Kalimantan 66; South Kalimantan 63; Aceh 57; Jambi 45; East Nusa Tenggara 40; Bangka Belitung 36; Bengkulu 35
- "Di sisi lain, jumlah mesin SPKLU paling sedikit terdapat di Gorontalo, yakni enam unit."
  - English: At the other end, the fewest SPKLU machines are in Gorontalo, six units.
- Note: The article body sits in the page's embedded data, not its visible HTML, so the saved article text was extracted from that data (raw page kept beside it). The list continues beyond Bengkulu in the file. This number is much higher than the 5,081 PLN gave in September (7d) and the gap is unexplained: see C2.

**7b. ESDM official: about 4,892 four-wheel units in May 2026; target 62,918 by 2030** [V]

- Date: 8 May 2026
- Source: CNN Indonesia, quoting ESDM's Ferry Triansyah, https://www.cnnindonesia.com/otomotif/20260510172527-603-1357146/jumlah-spklu-khusus-mobil-listrik-kini-tembus-4892-unit/amp
- File: `cnn-spklu-4892-2026-05-10.html`
- "Hingga Mei 2026, SPKLU roda empat di Indonesia telah mencapai sekitar 4.892 unit. Target pertumbuhan SPKLU roda empat pada tahun 2030 sebesar 62.918 unit,"
  - English: Up to May 2026, four-wheel SPKLU in Indonesia have reached about 4,892 units. The growth target for four-wheel SPKLU in 2030 is 62,918 units,
- Note: Kompas.com carries the same statement, citing the ministry's official release (7b2).

**7b2. Kompas carries the same ESDM statement, citing the ministry's official release** [V]

- Date: 11 May 2026
- Source: Kompas.com, https://otomotif.kompas.com/read/2026/05/11/150100315/pemerintah-klaim-populasi-spklu-tembus-4.892-unit
- File: `kompas-spklu-4892-2026-05-11.html`
- "hingga Mei 2026 jumlah SPKLU roda empat di Indonesia telah mencapai sekitar 4.892 unit."
  - English: up to May 2026 the number of four-wheel SPKLU in Indonesia has reached about 4,892 units.

**7c. ESDM two weeks earlier gave 4,892 as a February figure, with 3,163 locations, 3,638 on Java, 1,405 in Jakarta, about 119,000 cars, and a 1:29 ratio** [V]

- Date: Apr 2026 report; data Feb 2026
- Source: Uzone, quoting ESDM's Trois Dilisusendi, https://uzone.id/4-ribu-spklu-harus-bisa-menampung-119-ribu-unit-mobil-listrik-di-ri
- File: `uzone-spklu-119ribu-2026-04-28.html`
- "hingga Februari 2026 mencatat adanya lonjakan populasi mobil penumpang listrik yang masif, mencapai sekitar 119.000 unit."
  - English: up to February 2026 records a massive surge in the electric passenger car population, reaching about 119,000 units.
- "Hingga Februari 2026, ketersediaan SPKLU secara nasional baru mencapai 4.892 titik yang tersebar di 3.163 lokasi berbeda."
  - English: As of February 2026 national SPKLU availability has reached only 4,892 points across 3,163 different locations.
- "yakni kurang lebih 1:29."
  - English: namely about 1:29.
- "dengan 3.638 unit dari total nasional berlokasi di kawasan ini. Bahkan, 1.405 titik SPKLU terpusat di Jakarta."
  - English: with 3,638 of the national total located in this area. In fact, 1,405 SPKLU points are concentrated in Jakarta.
- Note: Same number under two dates; see C2. A second outlet (Koran Manado) reports the same, citing detikOto. The detikOto original was not saved.

**7c2. A second report of the February reading, citing detikOto** [V]

- Date: 27 Apr 2026
- Source: Koran Manado, https://www.koranmanado.co.id/pemerataan-spklu-populasi-mobil-listrik
- File: `koranmanado-pemerataan-spklu-2026-04-27.html`
- "Hingga periode Februari 2026, tercatat baru tersedia 4.892 titik pengisian yang tersebar di 3.163 lokasi berbeda di seluruh wilayah Indonesia."
  - English: As of February 2026 only 4,892 charging points were recorded, across 3,163 different locations throughout Indonesia.
- "Kondisi ketimpangan tersebut memicu terjadinya antrean pengisian daya pada lokasi-lokasi yang memiliki tingkat kepadatan tinggi."
  - English: This imbalance triggers charging queues at high-density locations.

**7d. PLN and partners: 5,016 units at 3,132 locations by June 2026 (4,655 at end 2025); SPKLU electricity 62.4 million kWh in H1 2026** [V]

- Date: Jun 2026; article 7 Aug 2026
- Source: Periskop, https://periskop.id/otomotif/20260807/konsumsi-spklu-tembus-624-juta-kwh-pln-perluas-jaringan-mobil-listrik
- File: `periskop-spklu-624juta-kwh-2026-08-07.html`
- "Hingga Juni 2026, PLN bersama mitra telah menyediakan 5.016 unit SPKLU yang tersebar di 3.132 lokasi. Jumlah tersebut meningkat dibandingkan akhir 2025 ketika PLN mengoperasikan 4.655 mesin SPKLU di seluruh Indonesia."
  - English: By June 2026 PLN with its partners had provided 5,016 SPKLU units across 3,132 locations, up from the end of 2025 when PLN operated 4,655 SPKLU machines across Indonesia.
- "konsumsi listrik di Stasiun Pengisian Kendaraan Listrik Umum atau SPKLU telah mencapai 62,4 juta kilowatt hour (kWh), melampaui total pemakaian sepanjang 2025 yang sebesar 48,5 juta kWh."
  - English: electricity consumption at SPKLU reached 62.4 million kWh, passing the total use across 2025 of 48.5 million kWh.
- Note: The 62.4 million kWh is for January-June 2026; compare home charging's 110.55 GWh in the same half (2h).

**7e. The 5,081st SPKLU** [V]

- Date: 13 Sep 2026
- Source: Akurat.co, https://www.akurat.co/riil/890151/spklu-pln-tembus-5-081-unit-signature-andara-resmi-beroperasi
- File: `akurat-spklu-5081-2026-09-13.html`
- "Fasilitas ini menjadi SPKLU ke-5.081 secara nasional"
  - English: This facility is the 5,081st SPKLU nationally

**7f. Kompas's own count from PLN Mobile: 5,030 chargers, PLN's only, excluding private operators; roughly 44 cars per charger** [V]

- Date: 8 Sep 2026
- Source: Kompas.com, https://otomotif.kompas.com/read/2026/09/08/071442515/rasio-mobil-listrik-dan-spklu-di-indonesia-mulai-merenggang
- File: `kompas-rasio-spklu-merenggang-2026-09-08.html`
- "saat ini sudah tersedia 5.030 casan yang tersebar di seluruh Indonesia."
  - English: there are now 5,030 chargers across Indonesia.
- "terdapat sekitar 44 mobil listrik untuk setiap satu unit casan."
  - English: there are about 44 electric cars for every charger.
- "Jumlah 5.030 casan juga terhitung hanya milik PLN, belum termasuk yang dibangun oleh pihak swasta."
  - English: The 5,030 chargers count only PLN's, not including those built by private parties.
- "kebutuhan SPKLU diproyeksikan meningkat dari sekitar 5.810 unit pada 2025 menjadi 9.633 unit pada 2026, kemudian terus bertambah hingga sekitar 62.918 unit pada 2030 untuk melayani proyeksi 943.764 KBLBB"
  - English: SPKLU needs are projected to rise from about 5,810 units in 2025 to 9,633 units in 2026, then on to about 62,918 units in 2030 to serve a projected 943,764 battery EVs
- Note: The last quote is an analyst (Yannes Pasaribu) reading Kepmen ESDM 24.K/2025. Against that plan's 9,633 for 2026, compare 5,081 in September.

**7g. Investment ministry official: 'one to 47'** [V]

- Date: 8 Sep 2026
- Source: Republika, quoting BKPM's Dendy Apriandi, https://ekonomi.republika.co.id/berita/tl1odl349/rasio-satu-spklu-untuk-47-kendaraan-listrik-pemerintah-khawatirkan-bom-waktu
- File: `republika-rasio-spklu-2026-09-08.html`
- "penggunaan SPKLU itu perbandingannya sudah tidak masuk akal, satu banding 47 antreannya."
  - English: SPKLU use is at a ratio that no longer makes sense, one to 47 in the queue.

**7h. Older province snapshot from PLN's own map: Jakarta 731, West Java 539, Banten 295, East Java 245, Central Java 220, Bali 116, North Sumatra 104, West Sumatra 77, East Kalimantan 68, South Sulawesi 57** [V]

- Date: 23 Jun 2026
- Source: GoodStats, reading petaspklu.id (PLN), https://data.goodstats.id/statistic/10-provinsi-dengan-stasiun-pengisian-kendaraan-listrik-terbanyak-juni-2026-m00uv
- File: `goodstats-spklu-provinsi-2026-06-23.html`
- "Per 23 Juni 2026, jumlah stasiun pengisian kendaraan lisrik di provinsi ini mencapai 731 unit."
  - English: As of 23 June 2026 the number of charging stations in this province reached 731 units.
- "Peringkat kedua ditempati oleh Jawa Barat yang mencatatkan sebanyak 539 unit SPKLU. Banten menyusul di urutan ketiga dengan banyaknya stasiun pengisian kendaraan listrik sejumlah 295 unit."
  - English: Second is West Java with 539 SPKLU. Banten follows third with 295 charging stations.
- "Jakarta (731 unit) menjadi provinsi dengan Stasiun Pengisian Kendaraan Listrik Umum terbanyak, diikuti Jawa Barat (529 unit) dan Banten (295 unit)"
  - English: Jakarta (731 units) is the province with the most SPKLU, followed by West Java (529 units) and Banten (295 units)
- "Jawa Timur dan Jawa Tengah bertengger di bangku keempat dan kelima, dengan perolehan stasiun pengisian kendaraan listrik yang beroperasi di provinsi ini berturut-turut sebanyak 245 unit dan 220 unit."
  - English: East Java and Central Java are fourth and fifth, with 245 and 220 charging stations respectively.
- "Bali berada di peringkat keenam dengan jumlah SPKLU per 23 Juni 2026 sejumlah 116 unit."
  - English: Bali is sixth with 116 SPKLU as of 23 June 2026.
- "dengan banyak stasiun pengisian kendaraan listrik mencapai 104 unit."
  - English: with charging stations reaching 104 units [North Sumatra, seventh].
- "posisi kedelapan diduduki oleh Sumatra Barat dengan angka yang lebih kecil, yaitu sebanyak 77 unit stasiun pengisian kendaraan listrik. Kalimantan Timur berada di urutan kesembilan dengan angka 68 unit."
  - English: eighth is West Sumatra with a smaller figure, 77 stations. East Kalimantan is ninth with 68 units.
- "dengan total stasiun sebanyak 57"
  - English: with a total of 57 stations [South Sulawesi, tenth]
- Note: Same article gives West Java as 539 and 529. It counts stations, not machines, so it is not comparable with 7a.

**7i. PLN's charger mix and island split, March 2025: Java 2,667, Sumatra 442; ultra-fast 306, fast 452, medium 2,209, standard 805** [V]

- Date: data to Mar 2025; slides 24 Apr 2025
- Source: PLN presentation (Rudiana Nurhadian) at re-invest.id, https://reinvest.id/assets/source/materials/indonesia-as-the-next-ev-production-hub/Rudiana%20Nurhadian%20-%20PLN.pdf
- File: `reinvest-pln-ev-2025-04-24.pdf`
- "3.772 SPKLU di 2.515 Lokasi siap mendukung mobilitas Kendaraan Listrik Indonesia"
  - English: 3,772 SPKLU at 2,515 locations ready to support EV mobility in Indonesia
- "Ultra Fast Charger (>50 kW): 306 Unit"
  - English: Ultra Fast Charger (above 50 kW): 306 units
- "Fast Charger (>22 sd 50 kW): 452 Unit"
  - English: Fast Charger (above 22 to 50 kW): 452 units
- "Medium Charger (>7 sd 22 kW): 2.209 Unit"
  - English: Medium Charger (above 7 to 22 kW): 2,209 units
- "Standard Charger (≤ 7 kW): 805 Unit"
  - English: Standard Charger (up to 7 kW): 805 units
- "Sumber: (1) EV - Gaikindo dan KORLANTAS dan (2) SPKLU – Dashboard SPKLU PLN & Mitra"
  - English: Source: (1) EV: Gaikindo and Korlantas; (2) SPKLU: PLN and Partners SPKLU Dashboard
- "2.667 SPKLU"
  - English: 2,667 SPKLU [Java]
- "442 SPKLU"
  - English: 442 SPKLU [Sumatra]
- Note: This is the only breakdown by charger type found. It is 19 months old.

**7j. EV population, Kemenperin: 468,231 all types by April 2026, of which 223,100 passenger four-wheelers and 242,909 two-wheelers** [V]

- Date: Apr 2026; article 16 Aug 2026
- Source: Kompas.com, https://otomotif.kompas.com/read/2026/08/16/080100615/populasi-kendaraan-listrik-indonesia-sudah-tembus-ratusan-ribu-unit
- File: `kompas-populasi-ev-2026-08-16.html`
- "total populasi kendaraan listrik di Indonesia telah mencapai 468.231 unit hingga April 2026. Dari jumlah tersebut, kendaraan listrik roda dua mencapai 242.909 unit, sedangkan kendaraan listrik roda empat penumpang sebanyak 223.100 unit."
  - English: the total EV population in Indonesia reached 468,231 units by April 2026. Of these, electric two-wheelers reached 242,909 units and electric four-wheel passenger vehicles 223,100 units.
- Note: Almost twice ESDM's 119,000 cars for two months earlier (7c). Gap unexplained: see C3.

**7j2. A year earlier the ministry's car count was much lower: 77,277 cars of 274,802 EVs, June 2025** [V]

- Date: 18 Oct 2026
- Source: IDN Times, citing Kemenperin, https://www.idntimes.com/automotive/car/jelang-2-tahun-prabowo-insentif-mobil-listrik-masih-tarik-ulur-00-7cdnt-s7d3fb
- File: `idntimes-insentif-tarik-ulur-2026-10-18.html`
- "mencapai 274.802 unit per Juni 2025. Dari jumlah tersebut, sekitar 77.277 unit merupakan mobil listrik."
  - English: reached 274,802 units as of June 2025. Of these, about 77,277 are electric cars.

**7k. Latest all-types total, Kemenperin: 541,678 by August 2026 (406,916 in 2025). No car-only figure given for August** [V]

- Date: Aug 2026; article 10 Sep 2026
- Source: OtoDream, quoting Kemenperin's Setia Diarta to DPR Commission VII, https://www.otodream.com/ev/36292-populasi-kendaraan-listrik-di-indonesia-tembus-541-678-unit-hingga-agustus-2026
- File: `otodream-populasi-ev-2026-09-10.html`
- "jumlah kendaraan listrik yang tercatat hingga Agustus 2026 telah mencapai 541.678 unit. Angka tersebut meningkat 134.762 unit dibandingkan populasi pada 2025 yang tercatat sebanyak 406.916 unit."
  - English: the number of EVs recorded up to August 2026 reached 541,678 units, up 134,762 from the 2025 population of 406,916 units.

### 8. Charging during Lebaran 2026

**In short:** Measured by PLN: record day 18,088 sessions and 427,980 kWh on 23 March; 303,234 sessions and 7.16 million kWh over 12-31 March. Network 4,769 units nationally, 1,681 on the main routes. No measured queue length or waiting time was found.

**8a. Record day: 23 Mar 2026 (2 days after Lebaran), 18,088 sessions and 427,980 kWh; a year earlier 4,360 and 103,010** [V]

- Date: statement 29 Mar 2026
- Source: RRI, quoting PLN's Darmawan Prasodjo, https://rri.co.id/bandar-lampung/arus-mudikbalik/2293701/pln-catat-rekor-transaksi-spklu-saat-mudik-lebaran-2026
- File: `rri-spklu-mudik-2026-03-29.html`
- "PT PLN (Persero) mencatat rekor transaksi harian penggunaan Stasiun Pengisian Kendaraan Listrik Umum (SPKLU) tertinggi sepanjang masa pada periode mudik Idulfitri 1447 Hijriah."
  - English: PLN recorded its highest-ever daily SPKLU transactions in the Idulfitri 1447 H travel period.
- "mencapai 18.088 kali dengan konsumsi energi sebesar 427.980 kWh."
  - English: reached 18,088 times with energy consumption of 427,980 kWh.
- "periode yang sama tahun sebelumnya yang mencatat 4.360 transaksi dan 103.010 kWh."
  - English: the same period the previous year, which recorded 4,360 transactions and 103,010 kWh.

**8b. Whole period 12-31 Mar 2026: 303,234 sessions (from 73,161) and 7.16 million kWh (from 1.75 million)** [V]

- Date: 2 Apr 2026
- Source: Techfin, from PLN's release, https://techfin.id/teknologi/spklu-lebaran-2026/
- File: `techfin-spklu-lebaran-2026-04-02.html`
- "Dalam periode 12–31 Maret 2026: Transaksi pengisian: 303.234 kali (naik dari 73.161) Konsumsi listrik: 7,16 juta kWh (naik dari 1,75 juta kWh)"
  - English: In the period 12-31 March 2026: charging transactions 303,234 (up from 73,161); electricity consumption 7.16 million kWh (up from 1.75 million kWh)

**8c. Network for the holiday: 4,769 units at 3,097 points nationally, about 22 km apart on average; 1,681 units at 994 points on the Trans Sumatra, Java and Bali routes; 15 mobile units** [V]

- Date: 29 Mar 2026
- Source: Pikiran Lampung, from PLN's release, https://www.pikiranlampung.com/2026/03/rekor-baru-transaksi-spklu-pln-melonjak.html
- File: `pikiranlampung-spklu-rekor-2026-03-29.html`
- "4.769 unit SPKLU yang tersebar di 3.097 titik di seluruh Indonesia, dengan jarak antar SPKLU rata-rata sekitar 22 kilometer. Khusus di jalur mudik utama Trans Sumatra, Jawa, dan Bali, tersedia 1.681 unit SPKLU di 994 titik baik jalur tol maupun non-tol, meningkat sekitar 70 persen dibandingkan Idulfitri tahun sebelumnya."
  - English: 4,769 SPKLU units across 3,097 points in Indonesia, on average about 22 kilometres apart. On the main Trans Sumatra, Java and Bali travel routes alone, 1,681 SPKLU units at 994 points on toll and non-toll roads, about 70 percent more than the previous Idulfitri.
- "Kami juga menyiagakan 15 unit SPKLU Mobile di titik-titik strategis exit tol"
  - English: We also have 15 mobile SPKLU units on standby at strategic toll exits

**8d. Pre-holiday promise on queues, and 53 rest areas on the Trans Java toll road** [V]

- Date: 2 Mar 2026
- Source: Kompas.com, quoting PLN's Edwin Nugraha Putra, https://otomotif.kompas.com/read/2026/03/02/132100115/persiapan-mudik-lebaran-2026-simak-daftar-spklu-di-tol-trans-jawa?page=all
- File: `kompas-spklu-tol-trans-jawa-2026-03-02.html`
- "PLN berkomitmen tentunya akan mengganti SPKLU yang masih 22 atau 40 menjadi 180, sehingga insya-allah nanti pada mudik , baik Imlek maupun Idul Fitri, tidak ada antrean yang berarti"
  - English: PLN is committed to replacing SPKLU still at 22 or 40 with 180, so that, God willing, during the Imlek and Idul Fitri holiday travel there will be no significant queues
- "total ada 53 rest area di Tol Trans Jawa yang telah dilengkapi SPKLU"
  - English: in total 53 rest areas on the Trans Java toll road are equipped with SPKLU

**8e. On queues afterwards, only opinion: the EV owners' club head says holiday queues do not prove a shortage** [V]

- Date: 3 Jun 2026
- Source: Kompas.com, quoting Arwani Hidayat of Koleksi, https://otomotif.kompas.com/read/2026/06/03/114200015/antre-spklu-saat-libur-panjang-masih-bisa-maklum?page=all
- File: `kompas-antre-spklu-libur-2026-06-03.html`
- "antrean di SPKLU yang terkadang terjadi saat musim liburan tidak bisa dijadikan ukuran bahwa infrastrukturnya kurang memadai."
  - English: queues at SPKLU that sometimes occur in the holiday season cannot be taken as a measure that the infrastructure is inadequate.
- Note: No measured queue length or waiting time for Lebaran 2026 was found from PLN or anyone else.

**8f. PLN's summary multiple for Ramadan and Idulfitri: 4.14 times 2025** [V]

- Date: 7 Aug 2026
- Source: Periskop, https://periskop.id/otomotif/20260807/konsumsi-spklu-tembus-624-juta-kwh-pln-perluas-jaringan-mobil-listrik
- File: `periskop-spklu-624juta-kwh-2026-08-07.html`
- "Penggunaannya selama periode Ramadan dan Idulfitri melonjak hingga 4,14 kali dibandingkan periode yang sama pada 2025."
  - English: Use during Ramadan and Idulfitri jumped up to 4.14 times the same period in 2025.

## F. The cars

### 9. Share of car sales

**In short:** 2025: 103,931 of 803,687 wholesale, 12.93%. January-September 2026: 117,218 battery cars against a market of 679,020 wholesale. Kemenperin's own share figure: 16.88% to August 2026.

**9a. 2025: 103,931 battery cars of 803,687 wholesale, a 12.93% share; 2024 was 43,188** [V]

- Date: 13 Jan 2026
- Source: Jawa Pos, from Gaikindo wholesale data, https://www.jawapos.com/bisnis/2601130201/penjualan-mobil-listrik-meledak-141-persen-terjual-103931-unit-pada-2025
- File: `jawapos-bev-2025-103931-2026-01-13.html`
- "sepanjang 2025 tercatat sebanyak 103.931 unit mobil listrik tersalurkan ke pasar nasional."
  - English: throughout 2025, 103,931 electric cars were distributed to the national market.
- "penjualan mobil nasional sepanjang 2025 melalui jalur wholesales mencapai 803.687 unit. Dengan kontribusi 103.931 unit, mobil listrik kini menguasai pangsa pasar sebesar 12,93 persen."
  - English: national car sales throughout 2025 via wholesale reached 803,687 units. With a contribution of 103,931 units, electric cars now hold a 12.93 percent market share.
- "dibandingkan 2024 yang membukukan distribusi 43.188"
  - English: compared with 2024, which recorded distribution of 43,188

**9b. 2025 totals from Gaikindo's own site: wholesale 803,687; retail 833,692** [V]

- Date: 12 Jan 2026 (from Tempo)
- Source: Gaikindo, https://www.gaikindo.or.id/penjualan-mobil-menutup-2025-dengan-kinerja-positif/
- File: `gaikindo-penjualan-2025-2026-01-12.html`
- "sepanjang 2025 mencapai 803.687 unit penjualan dari pabrik ke dealer"
  - English: throughout 2025 reached 803,687 units of factory-to-dealer sales
- "sepanjang 2025 tercatat 833.692 unit atau turun 6,3 persen dibandingkan 2024 yang mencapai 889.680 unit."
  - English: throughout 2025 recorded 833,692 units, down 6.3 percent from 889,680 units in 2024.

**9c. January-September 2026: 117,218 battery cars wholesale, up 112.25%** [V]

- Date: 28 Oct 2026
- Source: Jawa Pos, from Gaikindo, https://www.jawapos.com/otomotif/2610270497/5-mobil-listrik-terlaris-di-indonesia-januari-hingga-september-2026
- File: `jawapos-ev-terlaris-jan-sep-2026-10-28.html`
- "penjualan mobil listrik berbasis baterai atau battery electric vehicle (BEV) mencapai 117.218 unit pada sembilan bulan pertama 2026, naik 112,25 persen dibandingkan periode yang sama tahun lalu."
  - English: sales of battery electric vehicles reached 117,218 units in the first nine months of 2026, up 112.25 percent from the same period last year.
- "Data tersebut merupakan penjualan wholesales , yakni distribusi kendaraan dari pabrik ke dealer."
  - English: This is wholesale data, the distribution of vehicles from factory to dealer.

**9d. January-September 2026 market totals: wholesale 679,020 and retail 676,223** [V]

- Date: 7 Oct 2026
- Source: Gaikindo, https://www.gaikindo.or.id/whole-sales-januari-september-2026-toyota-teratas-byd-masuk-lima-besar/
- File: `gaikindo-wholesale-jan-sep-2026-10-07.html`
- "mencapai 679.020 unit hingga September 2026."
  - English: reached 679,020 units up to September 2026.
- "Penjualan retail kendaraan (dari dealer kepada konsumen) mencapai 676.223 unit selama sembilan bulan pertama 2026."
  - English: Retail sales (dealer to consumer) reached 676,223 units in the first nine months of 2026.
- Note: Dividing 9c by 9d is left to you. Retail figures for battery cars alone were not found.

**9e. Government's share figure: 16.88% to August 2026, from 0.99% in 2022** [V]

- Date: 29 Oct 2026
- Source: Kompas.com, quoting Kemenperin, https://otomotif.kompas.com/read/2026/10/29/160100315/pangsa-mobil-listrik-melonjak-dari-0-99-persen-jadi-16-88-persen
- File: `kompas-pangsa-1688-2026-10-29.html`
- "Pangsa pasar BEV roda empat meningkat dari 0,99 persen pada 2022 menjadi 16,88 persen pada Agustus 2026."
  - English: The four-wheel BEV market share rose from 0.99 percent in 2022 to 16.88 percent in August 2026.

**9f. First half 2026: 69,739 battery cars of 436,564, about 15.97%** [V]

- Date: 20 Aug 2026
- Source: Kompas.com, from Gaikindo, https://otomotif.kompas.com/read/2026/08/20/080200315/tren-pasar-mobil-listrik-indonesia-2026--bev-dominan-hev-melesat?page=all
- File: `kompas-tren-pasar-ev-2026-08-20.html`
- "Penjualan BEV pada Januari-Juni 2026 mencapai 69.739 unit, dengan kontribusi sekitar 15,97 persen terhadap total pasar kendaraan nasional."
  - English: BEV sales in January-June 2026 reached 69,739 units, about 15.97 percent of the total national vehicle market.
- "penjualan xEV telah mencapai 117.108 unit dari total pasar 436.564 unit."
  - English: xEV sales reached 117,108 units of a total market of 436,564 units.

### 10. Battery, range and price

**In short:** Atto 1: Rp199-245 million, 30.08 or 38.88 kWh, 300 or 380 km NEDC. Air ev: about Rp214-307 million, 17.3 or 26.7 kWh, 200 or 300 km CLTC. Aira ev: Rp155-175 million, 16.2 or 25.1 kWh, 205 or 301 km CLTC. Best seller January-September 2026 is the Jaecoo J5 EV (Rp279.9-324.9 million, 60.9 kWh, 461 km NEDC), ahead of the Atto 1.

**10a. BYD Atto 1, BYD's own price list: Standard Rp199,000,000 (30.08 kWh, 300 km NEDC); Dynamic Rp210,000,000 (30.08 kWh, 300 km); Premium Rp245,000,000 (38.88 kWh, 380 km)** [V*]

- Date: price list dated June 2026, retrieved 4 Nov 2026
- Source: BYD Indonesia, Daftar Harga, https://www.byd.com/id/pricelist
- File: `byd-pricelist-official-2026-11-04.html`
- "name:'BYD Atto 1',type:'Standard',rangeType:'Standard Range'" (found in embedded page data, see [V*])
- "price:'Rp199.000.000',pricePer:'June 2026',specifications:{maxTorque:'135 N.m',maxPower:'55 kW',drivingRangeNedc:'300 km',batteryCapacity:'30.08 kwh'" (found in embedded page data, see [V*])
- "name:'BYD Atto 1',type:'Dynamic',rangeType:'Standard Range'" (found in embedded page data, see [V*])
- "price:'Rp210.000.000',pricePer:'June 2026'" (found in embedded page data, see [V*])
- "name:'BYD Atto 1',type:'Premium',rangeType:'Long Range'" (found in embedded page data, see [V*])
- "price:'Rp245.000.000',pricePer:'June 2026'" (found in embedded page data, see [V*])
- Note: Price data sits in a script block of the page, so the strict check strips it; verified by the same check on the unstripped copy. Prices were lower at launch in Aug 2025 (Dynamic Rp195 million, Premium Rp235 million, per detikOto).

**10a2. Launch prices a year earlier: Dynamic Rp195 million, Premium Rp235 million** [V]

- Date: 15 Aug 2025
- Source: detikOto, https://oto.detik.com/mobil-listrik/d-8062154/byd-atto-1-dijual-tanpa-wall-charger-segini-tambah-biaya-kalau-mau-pasang
- File: `detik-atto1-tanpa-wall-charger-2025-08-15.html`
- "Tipe Dynamic dengan jarak tempuh 300 km dijual seharga Rp 195 juta, sementara spek tertinggi Premium yang punya jangkauan 380 km, dipasarkan Rp 235 juta."
  - English: The Dynamic with a 300 km range sells at Rp195 million, while the top Premium with a 380 km range is marketed at Rp235 million.

**10b. BYD dealer page matches the list, and shows the home-charging bundle costs Rp14.5 million more** [V]

- Date: retrieved 4 Nov 2026
- Source: BYD Arista (dealer), https://byd.arista-group.co.id/produk/byd-atto-1-jakarta/
- File: `bydarista-atto1-harga-2026-11-04.html`
- "Standard Mulai dari IDR 199.000.000 *(Harga OTR Jakarta) Standard + Home Charging & Instalasi Mulai dari IDR 213.500.000 *(Harga OTR Jakarta) Dynamic Mulai dari IDR 210.000.000 *(Harga OTR Jakarta) Dynamic + Home Charging & Instalasi Mulai dari IDR 224.500.000 *(Harga OTR Jakarta) Premium Mulai dari IDR 245.000.000 *(Harga OTR Jakarta) Premium + Home Charging & Instalasi Mulai dari IDR 259.500.000"
  - English: Standard from IDR 199,000,000 (OTR Jakarta); with Home Charging and installation from IDR 213,500,000. Dynamic from IDR 210,000,000; with Home Charging and installation from IDR 224,500,000. Premium from IDR 245,000,000; with Home Charging and installation from IDR 259,500,000.

**10c. BYD's model page: up to 380 km NEDC, 38.88 kWh** [V]

- Date: retrieved 4 Nov 2026
- Source: BYD Indonesia, https://www.byd.com/id/car/atto1
- File: `byd-atto1-official-2026-11-04.html`
- "Hingga 380km* Jarak (NEDC) 38,88 kWh* Kapasitas Baterai"
  - English: Up to 380 km* range (NEDC), 38.88 kWh* battery capacity

**10d. Wuling Aira ev (the new cheap model): Standard Range Rp155 million, up to 205 km CLTC, 16.2 kWh; Long Range Rp175 million, up to 301 km CLTC, 25.1 kWh** [V]

- Date: 15 Oct 2026
- Source: Otosia / Liputan6, reading Wuling's site, https://otosia.liputan6.com/otosia/read/8313554/harga-mobil-wuling-aira-ev
- File: `otosia-wuling-aira-harga-2026-10-15.html`
- "Harga Wuling Aira EV mulai Rp 155 juta untuk Standard Range dan Rp 175 juta untuk Long Range, keduanya OTR Jakarta menurut situs resmi Wuling per 15 Oktober 2026."
  - English: The Wuling Aira EV starts at Rp155 million for Standard Range and Rp175 million for Long Range, both OTR Jakarta according to Wuling's official site as of 15 October 2026.
- "Standard Range Hingga 205 km 16,2 kWh (LFP) Rp 155 juta Long Range Hingga 301 km 25,1 kWh (LFP) Rp 175 juta"
  - English: Standard Range up to 205 km, 16.2 kWh (LFP), Rp155 million; Long Range up to 301 km, 25.1 kWh (LFP), Rp175 million
- "Dengan angka itu, Aira EV menjadi mobil listrik paling murah di jajaran Wuling."
  - English: At that figure the Aira EV is the cheapest electric car in Wuling's line-up.
- Note: wuling.id refused my requests, so Wuling's prices come through this report. 'Cheapest in Wuling's range' is verified; 'cheapest in Indonesia' is not.

**10e. Wuling Air ev (New Air ev): Lite 200 km Rp214 million; Lite 300 km Rp251 million; Pro 300 km Rp307 million** [V]

- Date: 25 Mar 2026
- Source: Suara.com, from Wuling data, https://www.suara.com/otomotif/2026/03/25/131151/update-harga-wuling-air-ev-maret-2026-unit-baru-mulai-rp214-jutaan
- File: `suara-wuling-air-ev-harga-2026-03-25.html`
- "New Air ev Lite 200 km: Rp214 jutaan New Air ev Lite 300 km: Rp251 jutaan New Air ev Pro 300 km: Rp307 jutaan"
  - English: New Air ev Lite 200 km: about Rp214 million; New Air ev Lite 300 km: about Rp251 million; New Air ev Pro 300 km: about Rp307 million
- Note: Newest dated price found for this model. Range basis is CLTC per Moladin's listing.

**10f. Wuling Air ev batteries: 17.3 kWh (Lite 200 km) and 26.7 kWh (Lite 300 km, Pro 300 km)** [V]

- Date: listing 2026, retrieved 4 Nov 2026
- Source: Moladin, https://moladin.com/mobil-baru/wuling/wuling-new-air-ev/
- File: `moladin-wuling-new-air-ev-2026-11-04.html`
- "dua pilihan kapasitas baterai, yaitu 17,3 kWh untuk Lite 200 km dan 26,7 kWh untuk Lite 300 km serta Pro 300 km"
  - English: two battery capacities: 17.3 kWh for Lite 200 km and 26.7 kWh for Lite 300 km and Pro 300 km
- "Wuling menyebut varian 17,3 kWh mampu menempuh hingga 200 km, sedangkan varian 26,7 kWh mampu menempuh hingga 300 km."
  - English: Wuling says the 17.3 kWh variant can travel up to 200 km, and the 26.7 kWh variant up to 300 km.
- "Standar Jangkauan CLTC (China standard)"
  - English: Range standard: CLTC (China standard)

**10g. Best sellers, January-September 2026 wholesale: Jaecoo J5 EV 26,635; BYD Atto 1 24,749; Geely EX2 11,659** [V]

- Date: 12 Oct 2026
- Source: Kontan, from Gaikindo, https://industri.kontan.co.id/news/10-mobil-listrik-terlaris-di-indonesia-hingga-september-2026
- File: `kontan-ev-terlaris-2026-10-12.html`
- "penjualan Jaecoo J5 EV sepanjang Januari-September 2026 mencapai 26.635 unit."
  - English: Jaecoo J5 EV sales in January-September 2026 reached 26,635 units.
- "Posisi kedua ditempati BYD Atto 1 dengan penjualan sebanyak 24.749 unit. Sementara Geely EX2 berada di peringkat ketiga dengan penjualan 11.659 unit."
  - English: Second is the BYD Atto 1 with 24,749 units. The Geely EX2 is third with 11,659 units.
- Note: So the best seller to date is the Jaecoo J5 EV, not the Atto 1.

**10h. September 2026 alone: Atto 1 first at 4,840; J5 EV 3,276; Aira ev 855** [V]

- Date: 16 Oct 2026
- Source: KatadataOTO, from Gaikindo, https://otomotif.katadata.co.id/mobil/10-mobil-listrik-terlaris-september-2026-ev-mungil-diminati-25412
- File: `katadataoto-ev-terlaris-2026-10-16.html`
- "pada periode September 2026 mobil listrik mungil BYD Atto 1 masih memimpin dengan jumlah 4.840 unit."
  - English: in September 2026 the small BYD Atto 1 still leads with 4,840 units.
- "wholesales Wuling Aira ev adalah 855 unit."
  - English: Wuling Aira ev wholesale was 855 units.
- "Wholesales J5 EV sepanjang September 2026 adalah 3.276 unit"
  - English: J5 EV wholesale in September 2026 was 3,276 units

**10i. Jaecoo J5 EV: Standard Rp279.9 million, Premium Rp324.9 million** [V]

- Date: 29 Sep 2026
- Source: Kompas.com, https://otomotif.kompas.com/pameranotomotifnasional2026/read/2026/09/29/144100215/jaecoo-j5-ev-naik-harga-cek-cicilannya-mulai-rp-4-9-juta-
- File: `kompas-jaecoo-j5-naik-harga-2026-09-29.html`
- "Kini, Jaecoo J5 EV Standard dijual Rp 279,9 juta, sementara J5 EV Premium dibanderol Rp 324,9 juta."
  - English: Now the Jaecoo J5 EV Standard sells at Rp279.9 million, while the J5 EV Premium is priced at Rp324.9 million.
- Note: Moladin lists the range as Rp279.9-329.9 million.

**10j. Jaecoo J5 EV: 60.9 kWh, claimed 461 km NEDC** [V]

- Date: 14 Apr 2026
- Source: Moladin, https://moladin.com/news/spesifikasi-jaecoo-j5-ev-2026/
- File: `moladin-jaecoo-j5-spesifikasi-2026-04-14.html`
- "SUV listrik ini mengandalkan baterai berkapasitas 60,9 kWh. Dalam kondisi penuh, jarak tempuhnya diklaim mencapai 461 km berdasarkan pengujian NEDC."
  - English: This electric SUV relies on a 60.9 kWh battery. When full, its range is claimed to reach 461 km on the NEDC test.

### 11. Incentives gained and lost

**In short:** Lost from 1 January 2026: 0% import duty and 0% luxury tax on imported cars, and the 10-point government-paid VAT on local cars. Promised replacement (100% or 40% PPN DTP) had no implementing rule as of mid-October 2026. Jakarta: still exempt from odd-even (Pergub 88/2019) and still 0% PKB and BBNKB, though Permendagri 11/2026 removed the automatic national exemption.

**11a. Lost on 31 Dec 2025: imported (CBU) cars' 0% import duty and 0% luxury tax; the 10-point government-paid VAT (PPN DTP) for local cars with 40% local content** [V]

- Date: 6 Jan 2026
- Source: CNN Indonesia, https://www.cnnindonesia.com/otomotif/20260106152925-603-1314149/daftar-insentif-mobil-listrik-yang-disetop-tak-berlaku-tahun-ini
- File: `cnn-insentif-disetop-2026-01-06.html`
- "Soal impor CBU, pemerintah memastikan tak akan memperpanjang insentif per 31 Desember 2025. Insentif BEV kategori CBU tersebut berakhir sesuai Permenperin Nomor 6 Tahun 2023."
  - English: On CBU imports, the government confirmed it will not extend the incentive beyond 31 December 2025. The CBU BEV incentive ended in line with Permenperin 6/2023.
- "mobil listrik CBU mendapat insentif bea nol persen dari seharusnya 50 persen, PPnBM nol persen dari seharusnya 15 persen."
  - English: CBU electric cars got a zero percent duty instead of 50 percent and zero percent luxury tax instead of 15 percent.
- "insentif Pajak Pertambahan Nilai Ditanggung Pemerintah (PPN DTP) 10 persen untuk pabrikan yang melakukan CKD dan telah memenuhi TKDN 40 persen berakhir pada Desember 2025 sesuai PMK 12/2025."
  - English: the 10 percent government-paid VAT (PPN DTP) for manufacturers doing CKD and meeting 40 percent local content ended in December 2025 under PMK 12/2025.

**11b. Kemenperin confirms what lapsed, in April 2026, and that nothing replaced it yet** [V]

- Date: 22 Apr 2026
- Source: Kompas.com, https://otomotif.kompas.com/read/2026/04/22/173614515/kemenperin-update-insentif-mobil-listrik-tahun-ini-belum-jelas
- File: `kompas-kemenperin-insentif-belum-jelas-2026-04-22.html`
- "Kebijakan yang habis masa berlakunya antara lain PPN ditanggung pemerintah sebesar 10 persen dan pembebasan bea masuk untuk kendaraan listrik berbasis baterai impor."
  - English: The policies that expired include the 10 percent government-paid VAT and the import duty exemption for imported battery EVs.
- "Posisinya dalam tahap pembahasan, belum ada putusan"
  - English: It is under discussion; there is no decision yet

**11c. Promised, not delivered: 100% / 40% PPN DTP plan. In force? No implementing rule as of mid-October 2026** [V]

- Date: 22 Oct 2026
- Source: Kompas.id, https://www.kompas.id/artikel/kemenperin-dorong-insentif-mobil-hibrida-dan-reev
- File: `kompasid-insentif-hibrida-reev-2026-10-22.html`
- "Pemerintah sebelumnya merencanakan insentif PPN DTP 100 persen untuk mobil listrik berbaterai nikel dan 40 persen untuk baterai lain guna mendukung hilirisasi nikel. Namun, hingga pertengahan Oktober 2026 aturan pelaksanaannya belum terbit."
  - English: The government earlier planned a 100 percent PPN DTP for nickel-battery electric cars and 40 percent for other batteries, to support nickel downstreaming. But as of mid-October 2026 the implementing rule has not been issued.
- Note: This is the newest status I found. Nothing later than 22 Oct 2026 says otherwise.

**11c2. Contradicting claim: a university blog says PMK 35/2026 renewed the 10-point PPN DTP** [V]

- Date: 12 May 2026
- Source: BINUS Online (accounting blog), https://online.binus.ac.id/accounting/2026/05/12/stimulus-fiskal-2026-analisis-kebijakan-ppn-dtp-sektor-aviasi-dan-kendaraan-listrik/
- File: `binus-stimulus-fiskal-2026-05-12.html`
- "Pemerintah merilis PMK Nomor 35 Tahun 2026 yang memperpanjang insentif PPN DTP untuk kendaraan bermotor listrik (KBL) roda empat dan bus tertentu."
  - English: The government issued PMK 35/2026 extending the PPN DTP incentive for certain four-wheel electric vehicles and buses.
- Note: No other source mentions it, and the later Kompas.id (11c) and DDTCNews (11d) reports contradict it. I could not check the regulation itself. Treat as wrong unless JDIH Kemenkeu shows it.

**11c3. Contradicting claim: Medcom wrote on 1 June that the incentive had started** [V]

- Date: 1 Jun 2026
- Source: Medcom, https://www.medcom.id/otomotif/mobil/4ba1x80b-insentif-mobil-listrik-2026-nilai-kuota-dan-pencairannya
- File: `medcom-insentif-2026-06-01.html`
- "Insentif kendaraan listrik mulai diberlakukan per Juni 2026 ini."
  - English: The electric vehicle incentive takes effect from this June 2026.
- Note: Overtaken by the delay reported three weeks later (11d).

**11d. Delay stated by the coordinating minister in June 2026** [V]

- Date: 23 Jun 2026
- Source: DDTCNews, https://news.ddtc.co.id/berita/nasional/1820265/ppn-dtp-kendaraan-listrik-belum-dirilis-airlangga-masih-dikaji-ulang
- File: `ddtc-ppn-dtp-ditunda-2026-06-23.html`
- "Pemerintah menunda pemberian insentif untuk kendaraan listrik ( electric vehicle /EV), baik mobil maupun motor listrik, meski dijadwalkan bakal berlaku pada pertengahan 2026."
  - English: The government is delaying incentives for electric vehicles, both cars and motorcycles, though they were scheduled for mid-2026.
- "Iya ditunda lagi, sementara dikaji dulu"
  - English: Yes, delayed again; being reviewed for now

**11e. August 2026 promise: the President would launch a stimulus within two or three weeks; no confirmation it happened** [V]

- Date: 6 Aug 2026
- Source: Suara.com, quoting finance minister Purbaya, https://www.suara.com/bisnis/2026/08/06/104843/purbaya-pastikan-ada-insentif-baru-untuk-1-juta-mobil-motor-listrik-diumumkan-bulan-ini
- File: `suara-purbaya-insentif-2026-08-06.html`
- "Dalam dua atau tiga minggu ke depan, Presiden akan meluncurkan stimulus tambahan untuk kendaraan listrik"
  - English: In the next two or three weeks, the President will launch an additional stimulus for electric vehicles

**11f. IDN Times timeline, October 2026: the 14 Aug announcement was for motorcycle makers, not car buyers** [V]

- Date: 18 Oct 2026
- Source: IDN Times, https://www.idntimes.com/automotive/car/jelang-2-tahun-prabowo-insentif-mobil-listrik-masih-tarik-ulur-00-7cdnt-s7d3fb
- File: `idntimes-insentif-tarik-ulur-2026-10-18.html`
- "Pengumuman insentif untuk perusahaan produsen motor listrik tersebut berbeda dari rencana stimulus pembelian mobil listrik. Karena itu, keduanya perlu dipisahkan agar konsumen tidak menganggap fasilitas pajak untuk mobil listrik telah resmi tersedia."
  - English: That announcement of incentives for electric motorcycle makers is different from the planned electric car purchase stimulus. So the two must be kept apart so consumers do not assume a tax facility for electric cars is officially available.

**11g. Luxury tax for locally made cars: the base scheme PP 73/2019 as amended by PP 74/2021 still exists; 2026 status for battery cars not stated clearly** [V]

- Date: 22 Apr 2026
- Source: Kompas.com, quoting Kemenperin, https://otomotif.kompas.com/read/2026/04/22/173614515/kemenperin-update-insentif-mobil-listrik-tahun-ini-belum-jelas
- File: `kompas-kemenperin-insentif-belum-jelas-2026-04-22.html`
- "sebenarnya sekarang masih ada program LCEV di mana tidak hanya BEV yang dapat fasilitas tetapi teknologi elektrifikasi lainnya"
  - English: actually the LCEV programme still exists, in which not only BEVs but other electrification technologies get a facility
- "Peraturan Pemerintah (PP) Nomor 73 Tahun 2019 yang telah direvisi menjadi PP Nomor 74 Tahun 2021"
  - English: Government Regulation 73/2019, revised as PP 74/2021
- Note: I did not find a clean 2026 sentence stating the battery-car luxury tax rate. Treat as not established.

**11h. Jakarta odd-even: battery EVs exempt under Pergub 88/2019 Art. 3(3)(i); reaffirmed 5 May 2026** [V]

- Date: 5 May 2026
- Source: Kompas.com, https://otomotif.kompas.com/read/2026/05/05/130100315/mobil-listrik-tetap-bebas-ganjil-genap-di-jakarta
- File: `kompas-ganjil-genap-ev-2026-05-05.html`
- "Pemerintah Provinsi (Pemprov) DKI Jakarta memastikan kendaraan listrik tetap mendapat pengecualian dari kebijakan ganjil genap di Ibu Kota."
  - English: The Jakarta provincial government confirmed that electric vehicles stay exempt from the capital's odd-even rule.
- "pengecualian kendaraan listrik dari aturan ganjil genap telah diatur dalam Peraturan Gubernur DKI Jakarta Nomor 88 Tahun 2019 tentang perubahan atas Pergub Nomor 155 Tahun 2018"
  - English: the exemption of electric vehicles from the odd-even rule is set in Jakarta Governor Regulation 88/2019, amending Pergub 155/2018
- "Pada Pasal 3 ayat (3) huruf i disebutkan bahwa kendaraan bermotor listrik berbasis baterai tidak termasuk dalam pembatasan lalu lintas tersebut."
  - English: Article 3(3)(i) states that battery electric motor vehicles are not included in the traffic restriction.
- Note: No report of a change after May 2026 was found.

**11i. Regional tax: Jakarta keeps 0% annual tax (PKB) and transfer tax (BBNKB) for battery EVs, under Home Affairs circular 900.1.13.1/3764/SJ** [V]

- Date: 5 May 2026
- Source: Kompas.com, quoting Jakarta's revenue chief, https://megapolitan.kompas.com/read/2026/05/05/09130881/kendaraan-listrik-di-jakarta-tetap-bebas-pajak-dan-ganjil-genap
- File: `kompas-megapolitan-ev-pajak-2026-05-05.html`
- "kebijakan Pemprov DKI Jakarta sejalan dengan ketentuan tersebut, yakni tetap memberikan insentif berupa pembebasan PKB dan BBNKB bagi kendaraan listrik berbasis baterai"
  - English: the Jakarta government's policy is in line with that provision, namely continuing to give an exemption from PKB and BBNKB for battery electric vehicles
- "kini kendaraan listrik tidak lagi otomatis bebas dari pajak daerah."
  - English: electric vehicles are no longer automatically free of regional tax.

**11j. National change: Permendagri 11/2026 removed electric vehicles from the list of exempt objects; regions may still cut it to zero** [V]

- Date: 20 Apr and 5 May 2026
- Source: Investortrust; Periskop, https://investortrust.id/macro/100604/tak-lagi-gratis-kendaraan-listrik-dikenai-pajak-mulai-tahun-ini
- File: `investortrust-tak-lagi-gratis-2026-04-20.html`
- "Kendaraan listrik kini masuk objek PKB, setelah Permendagri Nomor 11 Tahun 2026 tidak lagi mengecualikan kendaraan berbasis listrik, berbeda dengan kebijakan sebelumnya."
  - English: Electric vehicles are now subject to PKB, after Permendagri 11/2026 no longer exempts electricity-based vehicles, unlike the earlier policy.
- "Aturan lama, yakni Permendagri Nomor 7 Tahun 2025 masih memberikan pengecualian pajak bagi kendaraan listrik dan energi terbarukan."
  - English: The old rule, Permendagri 7/2025, still gave a tax exemption for electric and renewable-energy vehicles.
- Note: The text of Permendagri 11/2026 itself was not saved; this is press reporting of it. Rules in provinces other than Jakarta were not surveyed.

**11k. Periskop's plain statement of the national position, and a Jakarta council proposal to tax EVs** [V]

- Date: 5 May 2026
- Source: Periskop, https://periskop.id/kota/20260505/mobil-listrik-tetap-bebas-ganjil-genap-di-jakarta-pajak-juga-nol-rupiah
- File: `periskop-ganjil-genap-ev-2026-05-05.html`
- "kendaraan listrik tetap dikenakan PKB dan BBNKB, namun besaran pajaknya bisa dikurangi bahkan menjadi nol persen , tergantung kebijakan daerah."
  - English: electric vehicles are still subject to PKB and BBNKB, but the amount can be reduced even to zero percent, depending on regional policy.
- "DPRD DKI Usul Pajaki Mobil Listrik, PAD Bisa Naik Rp3 Triliun"
  - English: Jakarta council proposes taxing electric cars; regional revenue could rise Rp3 trillion

### 12. 2030 target

**In short:** 2 million electric cars and 13 million electric two-wheelers (ESDM, 2024). A later ministerial decree on chargers plans around a lower 943,764 cars. Perpres 55/2019 itself sets no population target.

**12a. Government target: 2 million electric cars and 13 million electric two-wheelers on the road by 2030** [V]

- Date: 22 May 2024
- Source: ESDM press release 286.Pers/04/SJI/2024, https://www.esdm.go.id/id/media-center/arsip-berita/ini-target-pemerintah-untuk-populasi-kendaraan-listrik-di-tahun-2030
- File: `esdm-target-populasi-ev-2024-05-22.html`
- "yang bertujuan untuk memiliki 2 juta unit mobil listrik dan 13 juta unit kendaraan listrik roda dua di jalan pada tahun 2030"
  - English: aiming to have 2 million electric cars and 13 million electric two-wheelers on the road in 2030

**12b. The same target still repeated in press in October 2026** [V]

- Date: 18 Oct 2026
- Source: IDN Times, https://www.idntimes.com/automotive/car/jelang-2-tahun-prabowo-insentif-mobil-listrik-masih-tarik-ulur-00-7cdnt-s7d3fb
- File: `idntimes-insentif-tarik-ulur-2026-10-18.html`
- "Pemerintah menargetkan populasi dua juta mobil listrik dan 13 juta sepeda motor listrik pada 2030."
  - English: The government targets a population of two million electric cars and 13 million electric motorcycles in 2030.

**12c. A second, much lower number in a ministerial decree: 943,764 by 2030 (Kepmen ESDM 24.K/2025 charger plan)** [V]

- Date: 24 Apr 2025
- Source: PLN presentation at re-invest.id, https://reinvest.id/assets/source/materials/indonesia-as-the-next-ev-production-hub/Rudiana%20Nurhadian%20-%20PLN.pdf
- File: `reinvest-pln-ev-2025-04-24.pdf`
- "Berdasarkan Keputusan Menteri ESDM Nomor 24.K/TL.01/MEM.L/2025 tentang Rencana Pengembangan SPKLU 2025-2030 diproyeksikan populasi mobil listrik mencapai 944 ribu unit pada tahun 2030, dengan kebutuhan 62,9 ribu SPKLU"
  - English: Under ESDM Ministerial Decision 24.K/TL.01/MEM.L/2025 on the SPKLU Development Plan 2025-2030, the electric car population is projected to reach 944 thousand units in 2030, needing 62.9 thousand SPKLU
- Note: See contradiction C9. The 62,918 charger target rests on this lower projection, not on 2 million cars.

**12d. Perpres 55/2019 itself sets no population target; its roadmap is about local content (80% from 2030)** [V]

- Date: signed Aug 2019
- Source: Perpres 55/2019 (JDIH BPK), https://peraturan.bpk.go.id/Download/107874/Perpres%20Nomor%2055%20Tahun%202019.pdf
- File: `bpk-perpres-55-2019.pdf`
- "Tahun 2030 dan seterusnya, TKDN minimum sebesar 80% (delapan puluh per seratus)."
  - English: From 2030 onward, minimum local content is 80% (eighty percent).
- Note: I searched the scanned text for 2030, juta (million), target and sasaran; only this local-content line matched for 2030. OCR is imperfect, so this is a search result, not a full reading. Perpres 79/2023 amended it and I did not read that text.

**12e. Kemenperin's scenario: battery cars could overtake combustion cars in 2029-2031 (fast) or 2032-2034 (moderate). A projection, not a target** [V]

- Date: 30 Sep 2026
- Source: CNN Indonesia, quoting vice minister Faisol Riza, https://www.cnnindonesia.com/otomotif/20260930095718-603-1409831/kemenperin-populasi-mobil-listrik-bisa-lebih-dari-ice-pada-2029/amp
- File: `cnn-kemenperin-populasi-2029-2026-09-30.html`
- "Kami mencatat kalau kita memakai skenario cepat maka ada kemungkinan 2029-2031 ini di EV akan melampaui kendaraan ICE namun kalau kita melihat dengan skenario moderat saya kira pada 2032-2034 ini kemungkinan besar BEV akan melampaui ICE"
  - English: We note that with a fast scenario EVs may overtake ICE vehicles in 2029-2031, but with a moderate scenario I think BEVs will most likely overtake ICE in 2032-2034

## G. Solar panels at home

### 13. What 1 kWp makes

**In short:** National mean 3.77 kWh per kWp per day (World Bank, 2020). Java cities, Global Solar Atlas: 1,328 (Jakarta) to 1,570 (Surabaya) kWh per kWp per year.

Global Solar Atlas long-term average, annual PV output in kWh per kWp. The points are city-centre coordinates I chose, so they are samples and not provincial averages. The API needs no account. Long-term average to 2025; data updated 1 April 2026. Source: World Bank / Solargis, https://globalsolaratlas.info/ (API: `https://api.globalsolaratlas.info/data/lta?loc=<lat>,<lon>`).

| City | Lat, lon | kWh per kWp per year | Quote from saved file | File | Mark |
|---|---|---:|---|---|---|
| Bandung | -6.9, 107.6 | 1,405 | `"PVOUT_csi":1404.558349609375` | `gsa-lta-bandung-2026-11-04.json` | [V] |
| Denpasar | -8.65, 115.22 | 1,627 | `"PVOUT_csi":1626.935791015625` | `gsa-lta-denpasar-2026-11-04.json` | [V] |
| Jakarta | -6.2, 106.85 | 1,328 | `"PVOUT_csi":1327.5938720703125` | `gsa-lta-jakarta-2026-11-04.json` | [V] |
| Kupang | -10.17, 123.6 | 1,695 | `"PVOUT_csi":1695.147216796875` | `gsa-lta-kupang-2026-11-04.json` | [V] |
| Makassar | -5.14, 119.43 | 1,521 | `"PVOUT_csi":1520.8284912109375` | `gsa-lta-makassar-2026-11-04.json` | [V] |
| Medan | 3.6, 98.67 | 1,306 | `"PVOUT_csi":1305.50146484375` | `gsa-lta-medan-2026-11-04.json` | [V] |
| Pontianak | -0.03, 109.33 | 1,360 | `"PVOUT_csi":1359.8853759765625` | `gsa-lta-pontianak-2026-11-04.json` | [V] |
| Semarang | -6.98, 110.42 | 1,548 | `"PVOUT_csi":1548.307861328125` | `gsa-lta-semarang-2026-11-04.json` | [V] |
| Surabaya | -7.25, 112.75 | 1,570 | `"PVOUT_csi":1569.559326171875` | `gsa-lta-surabaya-2026-11-04.json` | [V] |
| Yogyakarta | -7.8, 110.37 | 1,462 | `"PVOUT_csi":1462.35009765625` | `gsa-lta-yogyakarta-2026-11-04.json` | [V] |

Layer description in the same file, shown for Jakarta: `"PVOUT_csi":{"method":"PV simulation model","period":{"from":"satregion","to":"2025"}`; `"updated":"2026-04-01","version":"2.2.68","unit":"kWh/kWp"`

**13a. National mean: 3.77 kWh per kWp per day** [V]

- Date: June 2020
- Source: World Bank / ESMAP, Global Photovoltaic Power Potential by Country, https://documents1.worldbank.org/curated/en/466331592817725242/pdf/Global-Photovoltaic-Power-Potential-by-Country.pdf
- File: `wb-global-pv-potential-2020.pdf`
- "Indonesia and Turkey are both striking examples: the mean GHI value is similar, 4.75 and 4.66 kWh/m2,"
- "higher compared to Indonesia (4.32 and 3.77 kWh/kWp, respectively)."
- Note: Indonesia's is the second number: 3.77. The other (4.32) is Turkey.

**13b. An installer's rule of thumb: about 120 kWh per month per kWp** [V]

- Date: 8 Jun 2026
- Source: PT ICA (installer), https://ica.id/biaya-pasang-plts-atap-rumah-estimasi-roi/
- File: `ica-biaya-plts-atap-2026-06-08.html`
- "1 kWp Rp15 juta – Rp20 juta Rumah kecil / pelengkap ~120 kWh"
  - English: 1 kWp, Rp15-20 million, small house or supplement, about 120 kWh [per month]

**13c. Another installer's rough working: 3 kWp makes about 10-12 kWh per day** [V]

- Date: 15 Jul 2026
- Source: Masko Electrical (Jatim Raya Group), https://www.maskoelectrical.com/post/plts-atap-mobil-listrik-panduan
- File: `masko-plts-mobil-listrik-2026-07-15.html`
- "Sistem PLTS atap 3 kWp, dengan asumsi rata-rata 4–4,5 jam puncak matahari efektif di Indonesia dan efisiensi sistem sekitar 80%, dapat menghasilkan kira-kira 10–12 kWh listrik per hari"
  - English: A 3 kWp rooftop system, assuming an average 4-4.5 effective peak-sun hours in Indonesia and about 80% system efficiency, can make roughly 10-12 kWh of electricity per day

### 14. What a home system costs

**In short:** Named installers, 2026: about Rp15-20 million for 1 kWp, Rp40-55 million for 3 kWp, Rp65-85 million for 5 kWp, without battery. No IESR or government price for 2025-26 was found.

**14a. A named installer's 2026 estimate, on-grid without battery: 1 kWp Rp15-20 million; 3 kWp Rp40-55 million; 5 kWp Rp65-85 million; 10 kWp Rp120-160 million** [V]

- Date: 8 Jun 2026
- Source: PT ICA (installer), https://ica.id/biaya-pasang-plts-atap-rumah-estimasi-roi/
- File: `ica-biaya-plts-atap-2026-06-08.html`
- "Angka ini merupakan kisaran rata-rata untuk sistem on-grid berkualitas baik, belum termasuk baterai."
  - English: These are average ranges for a good-quality on-grid system, excluding battery.
- "1 kWp Rp15 juta – Rp20 juta Rumah kecil / pelengkap ~120 kWh 3 kWp Rp40 juta – Rp55 juta Rumah tipe 36-70 ~360 kWh 5 kWp Rp65 juta – Rp85 juta Rumah menengah ~600 kWh 10 kWp Rp120 juta – Rp160 juta Rumah besar / usaha rumahan ~1.200 kWh"
  - English: 1 kWp Rp15-20 million, about 120 kWh; 3 kWp Rp40-55 million, about 360 kWh; 5 kWp Rp65-85 million, about 600 kWh; 10 kWp Rp120-160 million, about 1,200 kWh

**14b. Press report citing a named installer (Power Surya): 1 kWp Rp15-20 million; 2-3 kWp Rp25-40 million; 5 kWp Rp70-90 million** [V]

- Date: 12 Mar 2026
- Source: Katadata, https://katadata.co.id/ekonomi-hijau/energi-baru/69b26590cf900/berapa-biaya-pasang-plts-atap-di-rumah-ini-hitung-hitungan-awalnya
- File: `katadata-biaya-plts-atap-2026-03-12.html`
- "Berdasarkan informasi dari Power Surya, kisaran biaya panel untuk kapasitas 1 kWp (1.000 Wp) sekitar Rp15 juta sampai Rp20 juta. Kemudian, kapasitas 2-3 kWp, sekitar Rp25 juta sampai Rp40 juta. Sedangkan 5 kWp, antara Rp70 juta sampai Rp90 juta."
  - English: According to Power Surya, the cost of panels for 1 kWp (1,000 Wp) is about Rp15-20 million. For 2-3 kWp, about Rp25-40 million. For 5 kWp, Rp70-90 million.
- Note: Katadata calls these panel costs, then lists inverter, battery, frame and labour as other items; Power Surya's own page also says 'panel'. So they may not be all-in. See C10.

**14b2. Power Surya's own wording** [V]

- Date: 17 Jan 2026
- Source: Power Surya (installer), https://powersurya.co.id/biaya-pasang-plts/
- File: `powersurya-biaya-plts-2026-01-17.html`
- "Panel 1 kWp (1.000 Wp) biasanya sekitar Rp15 juta – Rp20 juta. Sistem 2–3 kWp bisa mencapai Rp25 juta – Rp40 juta. Sistem yang lebih besar seperti 5 kWp bahkan bisa mencapai Rp70 juta – Rp90 juta."
  - English: A 1 kWp (1,000 Wp) panel is usually about Rp15-20 million. A 2-3 kWp system can reach Rp25-40 million. Larger systems such as 5 kWp can reach Rp70-90 million.

**14c. A third seller's itemised packages: 2,200 W on-grid Rp37.2 million; 3,500 W on-grid Rp56.5 million, hybrid with 5 kWh battery Rp74.5 million** [V]

- Date: 6 May 2026
- Source: Suryaqua (seller blog), https://suryaqua.com/2026/05/06/harga-paket-plts-rumah-lengkap-2026/
- File: `suryaqua-paket-plts-2026-05-06.html`
- "Total On-Grid 37.200.000"
  - English: Total on-grid 37,200,000
- "Baterai (opsional) 5kWh LiFePO4 18.000.000"
  - English: Battery (optional) 5 kWh LiFePO4 18,000,000
- "Total On-Grid 56.500.000 Total Hybrid 74.500.000"
  - English: Total on-grid 56,500,000; total hybrid 74,500,000

**14d. An outlier: VIVA's 1.5-2 kWp at Rp60-90 million** [V]

- Date: 23 Feb 2026
- Source: VIVA Otomotif, https://www.viva.co.id/otomotif/1881849-seberapa-efisien-pasang-panel-surya-di-rumah-untuk-mengecas-mobil-listrik
- File: `viva-panel-surya-mobil-listrik-2026-02-23.html`
- "sistem PLTS berkapasitas sekitar 1,5–2 kWp umumnya sudah mampu menyuplai energi tahunan kendaraan."
  - English: a PV system of about 1.5-2 kWp can generally supply a vehicle's annual energy.
- "Biaya pemasangan PLTS dengan kapasitas tersebut diperkirakan berada di kisaran Rp60 jutaan hingga Rp90 jutaan."
  - English: The installation cost at that capacity is estimated at Rp60-90 million.
- Note: Far above the installers' figures per kWp. VIVA calls this its own calculation; it is not a quote. See C10.

**14e. A real owner's cost: Rp140 million for 5,000 W with battery, about three years ago** [V]

- Date: 30 Apr 2025
- Source: Kontan, https://industri.kontan.co.id/news/menjaring-pengguna-plts-atap-rumah-tangga-melalui-edukasi
- File: `kontan-pengguna-plts-rumah-2025-04-30.html`
- "Andri kemudian merogoh kocek Rp 140 juta untuk memasang PLTS atap berkapasitas 5.000 watt. Dana itu digunakannya untuk persiapan, hingga pemasangan panel surya berikut dengan baterai untuk menyimpan daya listrik di siang hari agar bisa digunakan untuk malam hari."
  - English: Andri then spent Rp140 million to install a 5,000 watt rooftop system. The money covered preparation through to installing the panels with a battery to store daytime power for use at night.
- "Bila sebelumnya Andri membayar tagihan listrik Rp 1,2 juta - Rp 1,3 juta per bulan, kini dengan PLTS atap, ia hanya membayar listrik Rp 400.000-Rp 800.000 per bulan saja."
  - English: Before, Andri paid Rp1.2-1.3 million a month; now with rooftop PV he pays only Rp400,000-800,000 a month.
- "Hampir tiga tahun lamanya, Andri Septian (37 tahun) memanfaatkan setrum"
  - English: For almost three years, Andri Septian (37) has been using power
- Note: He has no electric car in this story. By his account of nearly three years, his system predates the 2024 rule.

### 15. Who qualifies, how the quota works, EV charging, batteries

**In short:** Any person or body qualifies; capacity follows need within a quota; applications only in January or July; exports earn nothing on the bill; batteries allowed. The 2026 quota is reported as fully taken. An installer gives advice on charging a car from panels, but I found no documented household case. Batteries about Rp2-4 million per kWh, from a trade guide.

**15a. Who qualifies: any person or body with a system connected to the grid. No household-specific limit** [V]

- Date: in force 31 Jan 2024
- Source: Permen ESDM 2/2024, Art. 1(2), https://jdih.esdm.go.id/common/dokumen-external/Permen%20ESDM%20Nomor%202%20Tahun%202024.pdf
- File: `jdih-permen-esdm-2-2024.pdf`
- "Pelanggan PLTS Atap adalah setiap orang atau badan yang memasang Sistem PLTS Atap yang terhubung pada sistem tenaga listrik pemegang izin usaha penyediaan tenaga listrik untuk kepentingan umum."
  - English: A Rooftop PV Customer is any person or body that installs a Rooftop PV System connected to the power system of a public electricity supply licence holder.
- "Diundangkan di Jakarta pada tanggal 31 Januari 2024"
  - English: Promulgated in Jakarta on 31 January 2024

**15b. Capacity follows the customer's need, inside the quota. Batteries allowed** [V]

- Date: in force 31 Jan 2024
- Source: Permen ESDM 2/2024, https://jdih.esdm.go.id/common/dokumen-external/Permen%20ESDM%20Nomor%202%20Tahun%202024.pdf
- File: `jdih-permen-esdm-2-2024.pdf`
- "disesuaikan dengan kapasitas kebutuhan calon Pelanggan PLTS Atap berdasarkan kuota pengembangan Sistem PLTS Atap"
  - English: is matched to the prospective customer's capacity need, based on the Rooftop PV development quota
- "dapat dilengkapi dengan baterai atau media penyimpanan energi listrik lainnya"
  - English: may be fitted with a battery or other electricity storage

**15c. Art. 13: surplus sent to the grid earns nothing on the bill** [V]

- Date: in force 31 Jan 2024
- Source: Permen ESDM 2/2024, https://jdih.esdm.go.id/common/dokumen-external/Permen%20ESDM%20Nomor%202%20Tahun%202024.pdf
- File: `jdih-permen-esdm-2-2024.pdf`
- "Kelebihan energi listrik dari Sistem PLTS Atap yang masuk ke jaringan Pemegang IUPTLU tidak diperhitungkan dalam penentuan jumlah tagihan listrik Pelanggan PLTS Atap."
  - English: Excess electricity from a Rooftop PV System entering the licence holder's network is not counted in determining the customer's electricity bill.

**15d. Art. 14-15: apply only in January or July; refused for lack of quota means a waiting list** [V]

- Date: in force 31 Jan 2024
- Source: Permen ESDM 2/2024, https://jdih.esdm.go.id/common/dokumen-external/Permen%20ESDM%20Nomor%202%20Tahun%202024.pdf
- File: `jdih-permen-esdm-2-2024.pdf`
- "disampaikan pada bulan Januari atau pada bulan Juli setiap tahunnya."
  - English: submitted in January or in July each year.
- "Dalam hal permohonan ditolak dengan alasan kuota pengembangan Sistem PLTS Atap sebagaimana dimaksud dalam Pasal 9 tidak tersedia, calon Pelanggan PLTS Atap dimasukkan dalam daftar tunggu untuk diproses pada periode berikutnya"
  - English: Where an application is refused because the quota in Article 9 is unavailable, the prospective customer is placed on a waiting list to be processed in the next period

**15e. The official five-year quota: 2026 is 1,065 MW nationally (Kepdirjen 279.K/2024); Java-Madura-Bali 910 MW** [V]

- Date: 27 May 2024 decision
- Source: Kumparan; CNBC Indonesia for the regional list, https://kumparan.com/kumparanbisnis/kementerian-esdm-klaim-plts-atap-laku-keras-usai-ada-sistem-kuota-23OBsRs5ZxC
- File: `kumparan-plts-atap-kuota-2024-08-24.html`
- "Pemerintah menetapkan kuota PLTS atap di tahun ini sebesar 901 MW melalui Keputusan Dirjen Ketenagalistrikan Nomor 279.k/TL.03/DJL.2/2024"
  - English: The government set this year's rooftop quota at 901 MW through Decision 279.k/TL.03/DJL.2/2024
- "Adapun rinciannya yakni di 2025 sebesar 1,004 GW, di 2026 1,065 GW, serta di 2027 sebesar 1,183 GW."
  - English: The breakdown: 1.004 GW in 2025, 1.065 GW in 2026, and 1.183 GW in 2027.

**15f. Regional quota for 2026** [V]

- Date: 4 Jun 2024
- Source: CNBC Indonesia, https://www.cnbcindonesia.com/news/20240604104152-4-543613/sah-esdm-tetapkan-kuota-plts-atap-pln-2024-2028-ini-datanya
- File: `cnbc-kuota-plts-atap-2024-06-04.html`
- "Jawa Madura Bali 2024: 825,0 MW 2025: 900,0 MW 2026: 910,0 MW 2027: 1.010,0 MW 2028: 1.400 MW"
  - English: Java-Madura-Bali 2024: 825.0 MW; 2025: 900.0 MW; 2026: 910.0 MW; 2027: 1,010.0 MW; 2028: 1,400 MW

**15g. Actual 2026 state: the industry says this year's 485 MW is 100% taken, with a 200 MW waiting list and 400-500 MW more hoped for** [V]

- Date: 17 Apr 2026
- Source: Bloomberg Technoz, quoting AESI chair Mada Ayu Habsari, https://www.bloombergtechnoz.com/detail-news/106407/kuota-plts-atap-2026-sudah-habis-bakal-ditambah-500-mw-lagi
- File: `bloombergtechnoz-kuota-plts-habis-2026-04-17.html`
- "Kuota saat ini 485 MW sudah 100% terserap, daftar tunggu 200 MW. Selain itu insyaallah ada penambahan sekitar 400—500 MW lagi"
  - English: The current 485 MW quota is 100% taken, the waiting list is 200 MW. God willing there will be about 400-500 MW more
- Note: 485 MW against the decree's 1,065 MW: see C11.

**15h. PLN's count: 11,840 rooftop customers and 861 MWp by March 2026** [V]

- Date: 21 Apr 2026
- Source: Bloomberg Technoz, citing PLN data, https://www.bloombergtechnoz.com/detail-news/106705/kapasitas-terpasang-plts-atap-ri-853-mw-antrean-ditaksir-1-5-gw/2
- File: `bloombergtechnoz-plts-853mw-p2-2026-04-21.html`
- "hingga Maret 2026 PLTS atap yang terhubung ke jaringan listrik perseroan mencapai 11.840 pelanggan dengan total kapasitas modul surya 861 megawatt peak (MWp)"
  - English: by March 2026 rooftop PV connected to the company's grid reached 11,840 customers with a total module capacity of 861 MWp
- "masih terdapat sisa kuota sekitar 130 MW pada clustering unit PLN yang tidak memiliki permintaan PLTS atap."
  - English: about 130 MW of quota remains in PLN cluster units with no demand for rooftop PV.
- "dari total kuota PLTS atap sebesar 2 GW hingga saat ini telah terealisasi sekitar 1,2 GW dari total alokasi tahun ini sebesar 1,39 MW."
  - English: of a total rooftop quota of 2 GW, about 1.2 GW has so far been realised, out of this year's total allocation of 1.39 MW [as printed; the unit looks like a typo].
- Note: These are all rooftop customers, not only households. No household-only count was found.

**15i. Government's own review note: quota raised to 2,073 MW for 2024-2028; rule under review** [V]

- Date: after 20 Aug 2026 (undated)
- Source: Kemenko Perekonomian policy brief, https://deputi4.ekon.go.id/uploads/analisis_kebijakan/Optimalisasi_PLTS_Atap_melalui_Perubahan_Permen_ESDM_No__2_Tahun_20242.pdf
- File: `kemenko-optimalisasi-plts-atap.pdf`
- "Kuota sistem PLN untuk periode 2024–2028 tercatat 1.593 MW dan kemudian disesuaikan menjadi 2.073 MW,"
  - English: The PLN system quota for 2024-2028 stood at 1,593 MW and was later adjusted to 2,073 MW,
- "Reviu Permen ESDM 2/2024 perlu diarahkan pada penyesuaian kuota PLTS berdasarkan kebutuhan dan kemampuan Jaringan"
  - English: The review of Permen ESDM 2/2024 should aim at adjusting PV quotas to need and grid capability
- Note: Those numbers do not match the 1,065 MW-per-year schedule. See C11. No amended regulation was found.

**15j. Installer's advice on EV charging from rooftop solar** [V]

- Date: 15 Jul 2026
- Source: Masko Electrical (Jatim Raya Group), https://www.maskoelectrical.com/post/plts-atap-mobil-listrik-panduan
- File: `masko-plts-mobil-listrik-2026-07-15.html`
- "Mobil listrik, dalam konteks ini, adalah beban rumah tangga terbesar yang paling gampang dipindah ke siang hari."
  - English: An electric car, in this context, is the largest household load that is easiest to move to the daytime.
- "Untuk kebanyakan rumah tangga Indonesia yang penghuninya bekerja kantoran, kombinasi realistis biasanya: charging parsial di akhir pekan siang hari + charging malam dari grid seperti biasa, sambil mempertimbangkan baterai sebagai investasi tahap dua jika anggaran memungkinkan."
  - English: For most Indonesian households whose occupants work in offices, the realistic mix is usually partial charging on weekend days plus night charging from the grid as usual, while considering a battery as a second-stage investment if the budget allows.
- Note: This is advice from a seller, not a measured case. I found no named Indonesian household documented as charging an electric car from its rooftop panels.

**15k. Home batteries: Rp2-4 million per kWh for LiFePO4 (capacity basis)** [V]

- Date: 2 Jun 2026
- Source: Builder.id (trade guide), https://www.builder.id/tips-memilih-baterai-plts/
- File: `builder-baterai-plts-2026-06-02.html`
- "Harga per kWh (kapasitas total) Rp 2–4 juta/kWh Rp 1,5–2,5 juta/kWh Rp 800rb–1,5 juta/kWh Harga per kWh utilisasi Rp 2–5 juta/kWh Rp 3–5 juta/kWh Rp 1,6–3 juta/kWh"
  - English: Price per kWh (total capacity): Rp2-4 million/kWh [LiFePO4], Rp1.5-2.5 million/kWh [AGM/gel], Rp0.8-1.5 million/kWh [flooded]. Price per usable kWh: Rp2-5 million, Rp3-5 million, Rp1.6-3 million.
- Note: Column order in the page's table: LiFePO4, then AGM/Gel, then flooded lead-acid. Suryaqua's Rp18 million for 5 kWh (14c) sits at the upper end. No IESR or government price per kWh was found.

### 16. Panels by day, cars by night

**In short:** Published in general terms by IESR (households peak at night, panels peak by day), and directly about cars only by installers. PLN's own message and the 30% discount steer owners to night charging. No IESR or ESDM study of EV and solar timing was found.

**16a. IESR published the daytime-versus-night point about households, in general terms, not about cars** [V]

- Date: 23 Feb 2024
- Source: Kontan, quoting IESR's Fabby Tumiwa, https://industri.kontan.co.id/news/iesr-untungkan-pln-beleid-plts-atap-turunkan-minat-pelanggan-rumah-tangga
- File: `kontan-iesr-plts-rumah-tangga-2024-02-23.html`
- "pelanggan rumah tangga atau bisnis kecil akan cenderung menunda adopsi PLTS atap karena permintaan puncak listrik mereka terjadi di malam hari, sedangkan PLTS menghasilkan puncak energi di siang hari."
  - English: household or small-business customers will tend to delay adopting rooftop PV because their electricity demand peaks at night, whereas PV produces its peak energy in the day.
- "Tanpa net-metering, investasi PLTS atap menjadi lebih mahal, terutama jika pengguna harus mengeluarkan dana tambahan untuk penyimpanan energi (battery energy storage)."
  - English: Without net metering, rooftop PV investment becomes more expensive, especially if users must spend extra on battery energy storage.

**16b. Same point in Metro TV / Media Indonesia, and DPR's research office repeats it** [V]

- Date: 25 Feb 2024
- Source: Metro TV, https://www.metrotvnews.com/read/kewCaldO-ada-aturan-baru-biaya-plts-atap-rumah-tangga-lebih-mahal
- File: `metrotv-plts-rumah-2024-02-25.html`
- "penghilangan skema net metering dianggap tidak menguntungkan untuk pelanggan listrik rumah tangga yang beban puncaknya terjadi pada malam hari. Sedangkan PLTS atap menghasilkan energi dari pagi menjelang sore."
  - English: removing net metering is seen as unfavourable for household customers whose peak load is at night, while rooftop PV makes energy from morning to late afternoon.

**16b2. DPR's research office repeats the same point** [V]

- Date: Feb 2024
- Source: Pusat Analisis Keparlemenan, DPR, https://berkas.dpr.go.id/pusaka/files/isu_sepekan/Isu%20Sepekan---V-PUSLIT-Februari-2024-245.pdf
- File: `dpr-puslit-permen-plts-atap-2024-02.pdf`
- "Fabby Tumiwa, menilai penghilangan skema net-metering tidak menguntungkan untuk pelanggan listrik rumah tangga yang beban puncaknya terjadi pada malam hari, sedangkan PLTS Atap menghasilkan energi dari pagi hingga menjelang sore."
  - English: Fabby Tumiwa judged that removing net metering is unfavourable for household customers whose peak load falls at night, whereas rooftop PV makes energy from morning to late afternoon.

**16c. The direct EV version comes from an installer: night charging needs a battery, whose payback is much longer; daytime charging suits those at home** [V]

- Date: 15 Jul 2026
- Source: Masko Electrical (Jatim Raya Group), https://www.maskoelectrical.com/post/plts-atap-mobil-listrik-panduan
- File: `masko-plts-mobil-listrik-2026-07-15.html`
- "Cocok untuk rumah yang penghuninya WFH, pensiunan, atau punya jadwal fleksibel — mobil di-charge saat panel surya sedang produktif (biasanya pukul 09.00–15.00)."
  - English: Suits homes whose occupants work from home, are retired or have flexible schedules: the car is charged while the panels are productive (usually 09.00-15.00).
- "harga baterai penyimpanan skala rumah tangga di Indonesia saat ini masih relatif tinggi, sehingga payback period opsi ini bisa jauh lebih panjang dibanding sistem PLTS tanpa baterai."
  - English: household-scale storage batteries in Indonesia are still relatively expensive, so this option's payback can be much longer than a system without a battery.

**16d. A second seller says the same more softly** [V]

- Date: 6 Dec 2025
- Source: Renergy Nusantara (seller), https://renergynusantara.com/optimasi-plts-dan-mobil-listrik/
- File: `renergy-plts-mobil-listrik-2025-12-06.html`
- "Jika pola pemakaian mobil dan listrik rumah bertepatan dengan jam produksi energi surya, efisiensi penggunaan energi meningkat maksimal."
  - English: If the pattern of car and household electricity use coincides with solar production hours, energy use efficiency rises to the maximum.

**16e. The other half of the point: PLN's message and tariff both steer owners to night charging** [V]

- Date: 3 Dec 2024; 2 Aug 2026
- Source: CNBC Indonesia (6a); Liputan6 (2a), https://www.cnbcindonesia.com/news/20241203134507-4-592987/catat-ini-minimal-daya-listrik-rumah-untuk-bisa-charger-mobil-listrik
- File: `cnbc-minimal-daya-charger-2024-12-03.html`
- "Pengisian daya dilakukan pada malam hari di rumah masing-masing."
  - English: Charging is done at night at each person's home.
- Note: No source says outright that the 30% night discount works against daytime solar charging. That link is yours to draw; I did not find it published.

## Contradictions between sources

- **C1. 450 VA customers.** 24.6 million (CNBC, Kontan, Liputan6) or 24.7 million (Liputan6, same article). With 24.6 the four parts add to 81.3 million, with 24.7 to the stated 81.4. ESDM says 81.42 million in total. See 5c-5f.
- **C2. Number of chargers.** ESDM's 4,892 is dated February 2026 by one official (7c) and May 2026 by another (7b). PLN and partners: 5,016 in June (7d), 5,081 in September (7e). Kompas reads 5,030 in PLN Mobile and says it is PLN's only (7f). DataIndonesia, from ESDM data, gives 7,062 machines at 5,189 locations on 3 November (7a), about 2,000 more than September with no explanation. Locations read 3,163 in February, 3,097 in March (8c) and 3,132 in June. Jakarta: 1,405 points in February (7c), 731 stations in June (7h), 1,766 machines in November (7a). Units are not comparable: points, machines and stations are used loosely.
- **C3. Electric cars on the road.** ESDM about 119,000 in February 2026 (7c). Kemenperin 223,100 passenger cars in April 2026 (7j). Kemenperin 77,277 in June 2025 (7j2). No source explains the gap. Published ratios differ accordingly: 1:29 (ESDM), about 1:44 (Kompas) and 1:47 (BKPM).
- **C4. VAT on home electricity.** PLN and PP 49/2022 as reported: only above 6,600 VA. Finance minister, December 2024: 3,500-6,600 VA is charged. See 1f, 1g. Matters because a 7,700 VA connection is above the line either way, but R-2 homes are in dispute. No 2026 restatement found.
- **C5. HCS Ultima start price.** Rp15.83 million in the app listing in February 2026 (2c); 'from around Rp12 million' at GIIAS (2d); 'from Rp11.7 million' in the August release (2b). The cashback voucher is tied to the GIIAS booth in one report and not in another.
- **C6. Where 'fast' starts.** PLN's page and slides: above 22 kW (3a, 7i). Kompas: 25 kW (3e). This decides which chargers carry the fee.
- **C7. When Pertamax last changed.** 1 August 2026 (Beritasatu, 4c) or 2 September 2026 (VIVA citing MyPertamina, 4d). The price itself is not in dispute.
- **C8. Atto 1 home charging.** AC limit 6.6 kW (dealer 6g, detikOto 6e, GridOto 6g3) or 7 kW (Carvaganza 6g2). The wall charger is sold as 7.7 kW (6d), above the car's stated limit. Portable charger: two-point-something kW (6f) or a dealer blog's ~7 kW for bigger models (6f2, do not use).
- **C9. 2030 car target.** 2 million (ESDM 2024, repeated in 2026: 12a, 12b) or 943,764 (Kepmen ESDM 24.K/2025 plan: 12c, 7f). Both are current. The 62,918 charger target rests on the lower number.
- **C10. Rooftop cost.** Dividing the installers' prices by size gives about Rp12-20 million per kWp (my division, 14a, 14b, 14c). VIVA: Rp60-90 million for 1.5-2 kWp (14d), which is far higher and is VIVA's own calculation. Katadata and Power Surya label their figures as panel cost, though the size of the numbers looks like a system price (14b, 14b2).
- **C11. 2026 rooftop quota.** 1,065 MW in the 2024 decree (15e). 485 MW 'fully taken' per the industry association (15g). Kemenko's note gives 1,593 MW raised to 2,073 MW for 2024-2028 (15i), and Bloomberg Technoz gives '2 GW' with 1.2 GW realised (15h). These cannot all be the same measure and I could not reconcile them.
- **C12. Whether the new VAT incentive is in force.** No, per Kompas.id on 22 October 2026 (11c), DDTCNews in June (11d) and IDN Times in October (11f). Yes, per a BINUS blog on PMK 35/2026 (11c2) and Medcom on 1 June (11c3). I trust the first group: they are later and specific. I could not open the regulation database to rule PMK 35/2026 out.
- **C13. Which rule sets the tariff.** Permen ESDM 7/2024 (CNBC 1d, Kompas TV, Statistik PLN) or Permen 28/2016 jo. 8/2023 (detikFinance 1c). The tariff figures are the same.

## Not found

- **The VA split in Statistik PLN.** It is not there. Table 14 stops at R-1, R-2, R-3 in the 2015, 2019, 2023, 2024 and 2025 editions. ESDM's Statistik Ketenagalistrikan 2024 has no such table either; its VA rows are tariffs only.
- **Any VA split newer than December 2024**, or a count of 900 VA subsidised against 900 VA non-subsidised. Also no count of households at exactly 3,500, 4,400, 5,500, 6,600 or 7,700 VA, only the R-2 and R-3 class totals.
- **ESDM's own Q4 2026 tariff release.** All Q4 figures come through the press.
- **Pertamina's own price page in a usable copy.** It loads its data by script; my fetch showed no prices, so no copy was kept.
- **The service fee PLN actually charges in 2026**, or the result of the two-yearly fee review due in 2025. Only the 2023 ceilings were found.
- **Whether the 30% night discount reaches anyone other than HCS Ultima customers**, including HCS 3.0 customers, and what happens after 31 December 2026.
- **BYD's own figure for the Atto 1 portable charger, and the kW of the Aira ev's charger.** Wuling's site refused my requests.
- **A current Korlantas count of electric cars.** PLN's slides cite Korlantas as a source; no number was found.
- **Measured queues at Lebaran 2026.** Only promises and opinion.
- **Retail sales of battery cars**, as opposed to wholesale.
- **A clean 2026 statement of the luxury tax on locally made battery cars**, and the text of Permendagri 11/2026. Rules in provinces other than Jakarta were not surveyed.
- **A named Indonesian household charging its car from its own panels.** Only installers' advice and one solar owner with no car.
- **An IESR, ESDM or academic statement tying rooftop solar timing to home EV charging specifically.** IESR's statements are about household load in general.
- **A household-only count of rooftop customers, an ESDM figure for kWh per kWp, and an authoritative price per kWh for home batteries.** The battery figure is from a trade guide.

## Sites that refused or failed

- **web.pln.co.id** does not resolve from this machine, so PLN's PDFs came from www.pln.co.id, where its statistics index now points.
- **wuling.id** returned 403 to the requested user agent and to the fetch tool. I did not retry in disguise. Wuling's figures come through Otosia, Suara and Moladin.
- **tempo.co, bisnis.com, mediaindonesia.com, voi.id** returned 403, and **babelinsight.id, bydev.id** did not resolve. I used other outlets for the same facts.
- **iesr.or.id** article pages returned 403, but its PDFs downloaded normally. IESR's quotes on the day-and-night point come through Kontan, Metro TV and DPR.
- **ebtke.esdm.go.id and gatrik.esdm.go.id** returned a script shell with no article text, so nothing from them is cited.
- **DataIndonesia.id** keeps the article body in embedded page data. `dataindonesia-spklu-provinsi-2026-11-03.article.txt` is that text with tags removed, extracted by my script; the raw page is beside it. This is the one place a saved copy was made another way.
- **antaranews.com** was never fetched. Some saved pages carry an ANTARA photo credit; that is all.

## How the quotes were checked

Each quote was compared with its saved copy by this logic. HTML pages have scripts, styles and tags stripped, entities unescaped and whitespace collapsed; text and JSON copies only have whitespace collapsed; nothing else changes. For a PDF, the `.txt` and then the `.raw.txt` are tried. If an HTML quote is absent after stripping but present in the unstripped page, it is marked [V*].

```python
def normalise_html(raw):
    s = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()
```

To test that the check can fail, one digit (or one letter, if the quote has no digit) was changed in every quote and the check re-run: 291 altered quotes were rejected, 0 were still found.

Limits of the check: it proves a quote is in the saved copy, not that the source is right. Some PDFs are OCR scans, so a misread digit in the source would pass. File names follow `<site>-<topic>-<yyyy-mm-dd>` except PDFs named by edition or month, and pages with no stated date, which carry the retrieval date.
