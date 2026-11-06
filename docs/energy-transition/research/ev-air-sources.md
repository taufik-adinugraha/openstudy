# Sources for the electric cars and Jakarta's air study

Research for `docs/energy-transition/ev-air-plan.md`, its "Data" table (ids `sales`, `moto`, `fleet`, `evreg`, `inv`, `nonex`;
`no2` is already in the transport case and was not touched). Done 2026-11-06. Nothing here computes a result of the plan.

**How it was done.** Every saved page and file was fetched with curl's own user agent (`curl/8.7.1`); the fetch tool was
used only to read pages that refused curl, and nothing saved came from it. No browser imitation, no account, no form. antaranews.com was never fetched. Copies are under
`docs/energy-transition/research/sources/ev-air/<short-name>/`, each folder with a `source.url` listing every URL and the
fetch date. `git check-ignore -v` on that folder answers `docs/energy-transition/research/sources/.gitignore:1:*`, so it is
ignored and nothing there is committed.

**Marks.** [V] = the quote was found, word for word, in the saved copy (scripts, styles and tags stripped, entities
unescaped, whitespace collapsed, nothing else changed; 84 quotes found, and a test set of 81 of them, each with one digit or
letter altered, was rejected in full). [P] = read on the PDF page, because the text layer splits the sentence (two columns, or
a watermark woven through it). [I] = read from an image that has no text layer (Gaikindo's data graphics, one scanned BPS
book), so it could not be machine-checked. [D] = our arithmetic on the source's own numbers, shown as a consistency check; it
is not a result.

---

## 1. `sales`: battery-electric car sales in Indonesia, 2019–2026

**Sources**

Gaikindo's own data graphics (the primary source; gaikindo.or.id, the car makers' association):

| Id | Title | Posted | URL |
|---|---|---|---|
| G1 | Indonesia BEV, PHEV and Hybrid Vehicle Production and Sales, January–December 2023 | 19 Jan 2024 | https://www.gaikindo.or.id/indonesia-bev-phev-and-hybrid-vehicle-total-production-january-december-2023/ |
| G2 | Indonesia by Brand Whole Sales of BEV and PHEV, January–December 2024 | 17 Jan 2025 | https://www.gaikindo.or.id/jumlah-total-whole-sales-khusus-mobil-bev-dan-phev-berdasar-merek-di-indonesia-sepanjang-januari-desember-2024/ |
| G3 | Indonesia Domestic Whole Sales of HEV and FCEV Vehicles, January–December 2024 | 18 Jan 2025 | https://www.gaikindo.or.id/jumlah-total-whole-sales-khusus-hybrid-electric-vehicle-hev-dan-fuel-cell-electric-vehicle-fcev-berdasar-merek-di-indonesia-sepanjang-januari-desember-2024/ |
| G4 | BEV & PHEV whole sales by brand, 2024 year to date: January; January–May … January–November (8 posts) | 1 Jul – 19 Dec 2024 | listed in `gaikindo-ev-wholesale/source.url` |
| G5 | Monthly BEV / PHEV / HEV Whole Sales Volume, January–November 2025 (3 posts) | 11 Dec 2025 | e.g. https://www.gaikindo.or.id/monthly-battery-electric-vehicle-whole-sales-volume-january-november-2025/ |
| G6 | Indonesia BEV / PHEV / HEV Wholesale Market Performance, January–December 2025 (3 posts) | 14 Jan 2026 | e.g. https://www.gaikindo.or.id/indonesia-bev-wholesale-market-performance-january-december-2025/ |
| G7 | Indonesia's Automotive Electric Vehicle Whole Sales Trend, January–August 2026 | 22 Sep 2026 | https://www.gaikindo.or.id/indonesias-automotive-electric-vehicle-whole-sales-trend-january-august-2026/ |
| G8 | Indonesia's Automotive Whole Sales by Category, January–September 2026 | 23 Oct 2026 | https://www.gaikindo.or.id/indonesias-automotive-whole-sales-by-category-january-september-2026/ |

Text pages on Gaikindo's site (most are reprints of press articles, which Gaikindo names): 20 Dec 2022 (from Bisnis), 30 Jan
2023 (from Tirto), 19 Dec 2025 (from detik), 12 Jan 2026 (from Tempo), 1 Apr 2026 (English news page), 13 Sep 2026 and 7 Oct 2026.

Press quoting Gaikindo (acceptable but second-hand; the outlet is named each time): Jawa Pos 1 Aug 2024 (Rian Alfianto),
quoting Gaikindo's data file "Indonesia Market ICE & Non ICE 2019 - YTD JUNE 2024" (saved from the Internet Archive's
capture of 1 Aug 2024, because jawapos.com now answers curl with a CloudFront 403); CNN Indonesia 8 Sep 2023; detikOto 18 Dec
2025; Databoks (Katadata) 10 Feb 2021 and 13 Jan 2025; Jawa Pos 13 Jan 2026 and 27 Oct 2026 (the two the project already
uses).

**What it contains.** Wholesales (factory to dealer), units, Indonesia only, no province split. Battery-electric (BEV),
plug-in hybrid (PHEV) and ordinary hybrid (HEV) are reported apart. Yearly totals 2019–2025; months for 2023, 2025
(January–November) and 2026 (January–August); 2024 only as year-to-date totals. Gaikindo publishes no retail
(dealer-to-buyer) figure for electric cars; retail exists only for the whole market.

**Yearly wholesales**

| Year | BEV | PHEV | HEV | Source |
|---|---|---|---|---|
| 2019 | 0 | 25 | 787 | Jawa Pos 2024 [V]; Databoks 2025: none recorded [V]; detikOto 2025 (PHEV) [V] |
| 2020 | 125 (120 in Databoks 2025) | 8 (6 in Databoks 2021) | 1,191 (1,104 in Databoks 2021) | Jawa Pos 2024 [V]; Jawa Pos 2026 [V]; Databoks [V] |
| 2021 | 687 | 46 | 2,472 | Gaikindo 20 Dec 2022 [V]; CNN 2023 [V]; Jawa Pos 2024 [V] |
| 2022 | 10,327 | 10 | 10,344 | Gaikindo 30 Jan 2023 [V]; CNN 2023 [V]; Jawa Pos 2024 [V] |
| 2023 | 17,051 | 128 | 54,179 | G1 [I]; Jawa Pos 2024 [V] |
| 2024 | 43,188 | 136 | 59,904 HEV + FCEV (FCEV 1, a Toyota Mirai) | G2, G3 [I]; detikOto (PHEV 136) [V] |
| 2025 | 103,931 | 5,270 | 65,943 | G6 [I]; Jawa Pos 13 Jan 2026 and Gaikindo 1 Apr 2026 (BEV) [V] |
| Jan–Sep 2026 | 117,218 | – | – | Jawa Pos 27 Oct 2026 [V] |

Quotes:
- Jawa Pos, 1 Aug 2024 [V]: "Untuk Hybrid berjenis HEV, angka penjualan pada 2019 tercatat hanya 787 unit saja. Hingga pada
  2020, 2021 dan 2022, angkanya naik signifikan dari 1.191 unit, 2.472 unit sampai 10.344 unit di 2022." / "Pada 2019, angka
  wholesale berada di 25 unit saja, sementara pada 2020 menurun ke delapan unit saja. Dari 2021 sampai 2023, angkanya ada
  kenaikan, tapi nggak banyak yakni 46 unit, turun ke 10 unit dan naik ke 128 unit di 2023." / "Dimulai pada 2019 nol
  pengiriman, dan di 2020 lalu hanya tercatat 125 unit saja. Pada 2021 dan 2022, tercatat lonjakan dari 687 unit ke 10.327
  unit. Puncaknya ada di 2023 dengan angka sebesar 17.051 unit. Sementara di 2024, hingga Juni ini, pengiriman mobil listrik
  BEV baru tercatat di angka 11.938 saja."
  - English: HEV sales were 787 in 2019, then 1,191, 2,472 and 10,344 in 2020–2022. PHEV wholesales were 25 in 2019, 8 in
    2020, then 46, 10 and 128 in 2021–2023. BEV: zero shipped in 2019, 125 in 2020, 687 and 10,327 in 2021–2022, 17,051 in
    2023, and 11,938 to June 2024.
- CNN Indonesia, 8 Sep 2023 [V]: "Menurut data Gaikindo, penjualan mobil listrik 2021 hanya mencapai 687 unit, namun melonjak
  seketika menjadi 10.327 unit pada 2022." / "Selama 2021, penjualan mobil hybrid di Indonesia menurut data Gaikindo hanya
  2.472 unit, sementara 2022 tumbuh menjadi 10.344 unit" / "2021 memperoleh 46 unit, 2022 turun menjadi 10 unit" (PHEV).
- Gaikindo, 30 Jan 2023 [V]: "Jika diakumulasikan, total volume penjualan whole sale mobil listrik BEV di Indonesia periode
  Januari-Desember 2022 mencapai 10.327 unit." (English: in total, BEV wholesales January–December 2022 reached 10,327.)
- Databoks, 10 Feb 2021 [V]: "The Indonesian Automotive Industry Association (GAIKINDO) recorded sales of 125 battery electric
  vehicles (BEVs) in Indonesia throughout 2020." / "Sales totaled 1,104 HEV units and six PHEV units last year."
- Databoks, 13 Jan 2025 [V]: "there were no recorded wholesale sales of BEVs in the domestic market in 2018-2019. Wholesale BEV
  sales in Indonesia only began to be recorded in 2020, with a very small number of 120 units."
- Gaikindo, 1 Apr 2026 [V]: "EV sales are increasing, with a breakdown of 10,327 units in 2022, 17,051 units in 2023, 43,188
  units in 2024, and 103,931 units in 2025."
- G1 [I]: "Sales of BEV TOTAL 2023: 17,051 Units", "Sales of PHEV TOTAL 2023: 128 Units", "Sales of Hybrid TOTAL 2023: 54,179 Units".
- G2 [I]: "TOTAL BEV WHOLE SALES 2024 43,188 UNITS", "TOTAL PHEV WHOLE SALES 2024 136 UNITS". G3 [I]: "TOTAL 59,904 UNITS",
  with Toyota "B. FCEV : 1 / 1. Mirai : 1", so HEV alone is 59,903 [D].
- G6 [I]: "2025 BEV market reached 103,931 units"; "5,270 Total PHEV Wholesale Units"; "65,943 HEV Units Sold in 2025".

**Monthly wholesales**

- 2023, G1 [I], January to December. BEV: 298, 391, 1,107, 1,284, 1,560, 1,205, 1,074, 1,331, 1,926, 1,730, 1,939, 3,206.
  PHEV: 0, 3, 4, 2, 7, 9, 13, 21, 22, 21, 24, 2. HEV: 2,278, 1,973, 2,164, 2,873, 3,297, 4,753, 5,741, 7,169, 5,098, 6,034,
  6,389, 6,410. Each line sums to its printed total (17,051; 128; 54,179) [D].
- 2024, year to date only, G4 [I]. January "(TOTAL: 2,334 UNITS)" (BEV and PHEV together); January–May BEV 9,729, PHEV 38;
  January–June printed again as 9,729 and 38 (see doubts); January–July 17,826 and 92; January–August 23,216 and 107;
  January–September 27,548 and 118; January–October 31,994 and 121; January–November 38,774 and 130; the year 43,188 and 136
  (G2). Single months from June on come only by difference.
- 2025, G5 [I], January to November. BEV: 2,580, 5,203, 9,143, 8,566, 6,628, 6,842, 5,869, 6,345, 4,097, 13,862, 13,390
  (sum 82,525 [D], which Gaikindo's 19 Dec 2025 page states [V]: "distribusi pabrik ke dealer mencapai 82.525 unit selama
  Januari–November"). PHEV: 16, 16, 17, 41, 413, 1,237, 347, 686, 542, 482, 514. HEV: 4,230, 4,597, 5,136, 4,500, 4,355, 5,998,
  6,258, 5,439, 5,964, 5,088, 5,746. December is printed only for PHEV ("December Surge: 1,051 Units") and HEV ("Dec Peak:
  8,631") in G6 [I]; BEV December is not printed (103,931 − 82,525 = 21,406 [D]).
- 2026, G7 [I], January to August, columns Hybrid / PHEV / BEV / "ICE KBH2/LCGC" / "ICE NON KBH2 (PC & CV)" / total:
  Jan 4,522 / 502 / 10,261 / 10,694 / 40,519 / 66,498; Feb 6,078 / 663 / 12,313 / 11,412 / 50,781 / 81,247;
  Mar 7,322 / 355 / 10,397 / 6,725 / 36,472 / 61,271; Apr 8,414 / 580 / 14,824 / 8,992 / 47,979 / 80,789;
  May 7,815 / 512 / 9,290 / 8,232 / 43,370 / 69,219; Jun 8,218 / 2,403 / 12,701 / 9,451 / 44,823 / 77,596;
  Jul 8,004 / 1,973 / 13,972 / 9,127 / 48,039 / 81,115; Aug 7,667 / 1,993 / 17,413 / 9,675 / 45,008 / 81,756.
  Every month's five parts add to its total [D]. FCEV is printed as "-" each month.
- September 2026: no Gaikindo graphic yet. Jan–Sep 117,218 minus Jan–Aug 101,171 gives 16,047 [D]. A search result shows Media
  Indonesia reporting 16,043, but that site refuses curl, so it is not saved or relied on.

**What the project's two figures rest on**
- 2025, "103,931 electric of 803,687 cars (12.93%)": the sentence is Jawa Pos's, 13 Jan 2026 [V]: "penjualan mobil nasional
  sepanjang 2025 melalui jalur wholesales mencapai 803.687 unit. Dengan kontribusi 103.931 unit, mobil listrik kini menguasai
  pangsa pasar sebesar 12,93 persen." Both numbers are Gaikindo's: 103,931 in G6 [I] and Gaikindo's 1 Apr 2026 page [V];
  803,687 in Gaikindo's 12 Jan 2026 reprint of Tempo [V]: "mencatat penjualan mobil nasional sepanjang 2025 mencapai 803.687
  unit penjualan dari pabrik ke dealer ( whole sales ). Angka ini turun 7,2 persen dibandingkan 2024 yang mencapai 865.723
  unit." The 12.93% is Jawa Pos's own division.
- January–September 2026, "117,218 of 679,020": 117,218 from Jawa Pos, 27 Oct 2026 [V]: "penjualan mobil listrik berbasis
  baterai atau battery electric vehicle (BEV) mencapai 117.218 unit pada sembilan bulan pertama 2026, naik 112,25 persen
  dibandingkan periode yang sama tahun lalu." and "Data tersebut merupakan penjualan wholesales , yakni distribusi kendaraan dari
  pabrik ke dealer." 679,020 from Gaikindo, 7 Oct 2026 [V]: "distribusi kendaraan dari pabrikan ke dealer ( whole sales )
  mencapai 679.020 unit hingga September 2026." G8 [I] gives the same total and its months (66,498; 81,247; 61,271; 80,777;
  69,219; 77,596; 81,115; 81,757; 79,540).
- Both denominators are all four-wheeled wholesales, commercial vehicles included: G7 labels the rest "ICE NON KBH2 (PC & CV)",
  and G8 splits January–September 2026 into "4x2 Type 58.1% 394,584 units", "Pick Up 14.8% 100,313 units", "Low Cost Green Cars
  4x2 12.4% 83,997 units", "Truck 9.6% 63,163 units", "Double Cabin 4x2 / 4x4 2.5% 16,726 units", "4x4 Type 1.9% 12,685 units",
  "Bus 0.4% 3,001 units", "Sedan Type 0.4% 2,526 units" [I]. So "share of new cars" is a share of new four-wheeled vehicles of
  every kind. The BEV count also holds a few vans and pick-ups: G6 names "Wuling Mitra EV Leads Light Commercial Segment (488
  Units)" for 2025 [I].

**Licence or terms.** No open licence. Gaikindo's pages end "2025 Gaikindo. All rights reverved" [V] (sic). Its robots.txt
(saved) says "Content-Signal: search=yes,ai-train=no,use=reference" [V] for all agents, and blocks AI-training crawlers by
name; the copies are kept for reference only. Press articles are each outlet's copyright. The figures are facts and can be
cited with attribution; do not republish Gaikindo's images. Databoks' tables are paywalled; only its free text is used.

**Saved.** `sources/ev-air/gaikindo-ev-wholesale/` (54 files besides `source.url`: each post's HTML, its image as served, and a PNG conversion of
each AVIF for reading); `sources/ev-air/press-ev-sales/` (7 files). The two Jawa Pos 2026 copies were taken from the
electric-car study's own saved copies (`cases/energy-transition/data/raw/sources/ev-2026-11/`, fetched 4 Nov 2026), because a
fresh fetch was refused and the Internet Archive has no capture; this is stated in `source.url`.

**Missing or doubtful**
- Wholesale is not sales to buyers, and not registrations. No retail figure for electric cars exists from Gaikindo.
- The three 2025 year graphics (G6) carry a "NotebookLM" watermark: they were made with an AI tool. The BEV one's month axis
  runs "AUG, OCT, NOT, NOV, DEC" with no September, and its labelled "OCT (10,593 Units)" does not match G5's 13,862 for
  October. The PHEV total does not match Gaikindo's own months: 4,311 to November + 1,051 for December =
  5,362, not 5,270 [D]. HEV agrees within 1 (57,311 + 8,631 = 65,942 against 65,943 [D]). detikOto gives PHEV January–November
  2025 as 4,312 [V], against 4,311 [D]. Use G5's months, not G6's charts.
- The 2024 January–June graphic repeats January–May (9,729 BEV, 38 PHEV); Jawa Pos gives 11,938 BEV to June 2024 [V].
- 2019–2020 exist in two vintages: BEV 2020 125 or 120, HEV 2020 1,191 or 1,104, PHEV 2020 8 or 6. The later file (Jawa Pos
  2024, Gaikindo's 2019–2024 table) is the one to use.
- Small revisions between Gaikindo's own graphics: April 2026 total 80,789 (G7) or 80,777 (G8); August 81,756 or 81,757.
  January–September 2025 BEV from G5 is 55,273 [D]; Jawa Pos's "112,25 persen" implies 55,226 [D].
- No months for 2019–2022, no single months for February–May 2024, no BEV December 2025 and no September 2026 from Gaikindo.

---

## 2. `moto`: electric motorbike sales or registrations, 2020–2026

**Sources**
- Kompas.com, "Penjualan Motor Listrik 2025 Turun 28,6%", 6 Jan 2026 (Dio Dananjaya), quoting the chair of AISMOLI (the
  electric-motorbike makers' association), Budi Setiyadi, reading the Transport Ministry's type-registration certificates
  (SRUT KBLBB). https://otomotif.kompas.com/read/2026/01/06/070200915/penjualan-motor-listrik-2025-turun-28-6-
- CNN Indonesia, 22 Sep 2026, and Otorider, 24 Sep 2026: AISMOLI at the DPR Commission VII hearing of 21 Sep 2026, for 2026.
- The Ministry of Industry's purchase subsidy (Rp7 million a unit, tracked in its SISAPIRa system): niaga.asia 16 Jan 2024
  (2023), Kompas 28 May 2024 and 8 Sep 2024, detikOto 2 Nov 2024 (2024).
- AISI (the motorbike makers' association) statistics page, https://www.aisi.or.id/statistic/ : monthly domestic distribution,
  all motorbikes, no electric split.

**What it contains.** National only, units, by year: SRUT counts 2021–2025, AISMOLI's 2026 to August, subsidised units 2023
and 2024. No months, no provinces, nothing for 2020.

**Quotes**
- Kompas, 6 Jan 2026 [V]: "Berikut ini angka penjualan motor listrik berdasarkan SRUT KBLBB yang dikeluarkan Kemenhub: Tahun
  2021: 10.546 unit Tahun 2022: 17.198 unit Tahun 2023: 62.409 unit Tahun 2024: 77.078 unit Tahun 2025: 55.059 unit"
  - English: electric-motorbike sales by SRUT issued by the Transport Ministry: 10,546 (2021), 17,198 (2022), 62,409 (2023),
    77,078 (2024), 55,059 (2025).
- Same article, why SRUT [V]: "Jadi SRUT itu setiap kendaraan yang nanti akan didaftarkan di polisi harus ada SRUT-nya," and
  "Saya pernah minta, tapi mereka agak keberatan, karena menyangkut rahasia perusahaan dan sebagainya. Jadi saya ambil dari
  Kementerian Perhubungan , melalui SRUT yang dikeluarkan Kemenhub, jadi itu termasuk penjualan Honda (dan anggota AISI),"
  - English: every vehicle to be registered with the police must have an SRUT; makers declined to share sales as company
    secrets, so he took the Transport Ministry's SRUT count, which includes Honda's and AISI members' sales.
- CNN Indonesia, 22 Sep 2026 [V]: "Hingga Agustus, angka penjualan baru menyentuh kisaran 18.900 unit." (To August 2026, about
  18,900.) Otorider, 24 Sep 2026 [V], same figure.
- Ministry of Industry subsidy, 2023, niaga.asia [V]: "Kementerian Perindustrian mencatat serapan dari program subsidi motor
  listrik tersebut pada tahun 2023 mencapai 11.532 unit atau senilai Rp80,7 miliar. Sementara itu, target yang ditetapkan
  sebesar 200.000 unit dengan total anggaran Rp1,4 triliun."
- Subsidy, 2024, detikOto 2 Nov 2024, reading SISAPIRa [V]: "Sebanyak 60.815 unit kendaraan motor listrik subsidi diterima
  masyarakat di tahun 2024. Sedangkan tahun 2023, hanya 11.532 unit yang tersalurkan." Kompas 8 Sep 2024 [V]: 60,857 received
  by 4 Sep 2024, before some transactions were removed; Kompas 28 May 2024 [V]: 30,083 by 27 May 2024.

**Licence or terms.** Press copyright; no licence. The figures can be cited with attribution.

**Saved.** `sources/ev-air/emoto-sales/` (9 files, including the AISI statistics page and the now-unrelated sisapira.id).

**Missing or doubtful**
- AISI publishes no electric split, and AISMOLI says makers have no duty to report sales. SRUT counts type-registration
  certificates as issued; they are not police registrations and not retail sales.
- AISMOLI's own chair told the DPR a different 2023 figure, Otorider [V]: "Di tahun 2023, karena mungkin masih awal, kita hanya
  bisa menjual sekitar angka hanya sekitar 15.000." (about 15,000), against SRUT's 62,409.
- Nothing for 2020. The 2026 figure is "sekitar" (about) and to August only.
- The subsidy system's domain sisapira.id now serves an unrelated blog (saved copy), so the official counts can only be cited
  through the press.

---

## 3. `fleet`: registered vehicles by type, Indonesia and DKI Jakarta

**Sources**
- BPS (Statistics Indonesia), "Perkembangan Jumlah Kendaraan Bermotor Menurut Jenis" (Unit), table var 57, national,
  2015–2024, source "Kepolisian Republik Indonesia", last update 8 Dec 2025, fetched through the BPS Web API.
  https://www.bps.go.id/id/statistics-table/2/NTcjMg==/perkembangan-jumlah-kendaraan-bermotor-menurut-jenis.html
- BPS, Statistik Transportasi Darat 2024 (Land Transportation Statistics), released 1 Dec 2025, Table 3.3, printed page 38.
- BPS DKI Jakarta, "Jumlah Kendaraan Bermotor Menurut Jenis Kendaraan (unit) di Provinsi DKI Jakarta", table var 786, 2016–2024,
  source "Kepolisian Republik Indonesia (Korlantas POLRI)", last update 7 Oct 2025.
  https://jakarta.bps.go.id/en/statistics-table/2/Nzg2IzI=/number-of-registered-motor-vehicles-by-type-of-motor-vehicles--units--in-dki-jakarta-province.html
- BPS DKI Jakarta, Statistik Transportasi Provinsi DKI Jakarta 2025, released 26 May 2026, Table 2.1, printed page 12.
- BPS DKI Jakarta, Statistik Transportasi Provinsi DKI Jakarta 2022, released 23 Nov 2023, Tables 2.1 and 2.2, printed pages
  13–14 (scanned pages; read from images [I]).
- BPS DKI Jakarta, table var 289, monthly registered vehicles in the Polda Metro Jaya area, 2020–2022.
- Korlantas (the police's traffic corps) ERI dashboard, "JUMLAH DATA KENDARAAN PER POLDA",
  http://rc.korlantas.polri.go.id:8900/eri2017/laprekappolda.php , "Last update : 2026-11-05 00:18:34".
- detikOto, 17 Jun 2026, citing BPS's newer table "Jumlah Kendaraan Bermotor Menurut Provinsi dan Jenis Kendaraan (unit), 2025".

**What it contains.** Registered stock at year end, units, by type (passenger car, bus, goods vehicle or truck, motorbike;
some tables add special vehicles). National 2019–2024; DKI 2019–2025 with a break in coverage (see below); the Polda Metro Jaya
area (Jakarta plus Tangerang, Bekasi and Depok) 2018–2022 and November 2026.

**Every registration or only active ones.** Both BPS books define the count as all registered vehicles except the armed
forces', the police's and diplomats': national [P] "Kendaraan bermotor yang dicatat adalah semua jenis kendaraan kecuali
kendaraan bermotor TNI/ Polri dan Korps Diplomatik." (Statistik Transportasi Darat 2024, p. 11), DKI [P] "Kendaraan bermotor
yang dicatat adalah semua jenis kendaraan kecuali kendaraan bermotor TNI/Polri dan Korps Diplomatik." (Statistik
Transportasi DKI 2025, p. 5). Neither says inactive vehicles are removed. The law
allows the police to delete a registration two years after the STNK lapses (CNN Indonesia, 5 Jan 2026 [V]: "data registrasi
kendaraan yang Pajak Kendaraan Bermotor (PKB) tak dibayarkan selama dua tahun usai periode lima tahun STNK habis bisa dihapus
kepolisian"), but no national figure for deletions or for inactive registrations was found. Treat the counts as all
registrations, cars no longer driven included, as the plan already assumes.

**Numbers**

National, BPS var 57 (API JSON) and Table 3.3 of Statistik Transportasi Darat 2024 (2020–2024 identical; 2023 marked revised):

| Year | Passenger cars | Buses | Goods vehicles | Motorbikes | Total |
|---|---|---|---|---|---|
| 2019 | 15,592,419 | 231,569 | 5,021,888 | 112,771,136 | 133,617,012 |
| 2020 | 15,797,746 | 233,261 | 5,083,405 | 115,023,039 | 136,137,451 |
| 2021 | 16,413,348 | 237,566 | 5,299,361 | 120,042,298 | 141,992,573 |
| 2022 | 18,948,976 | 262,403 | 5,880,541 | 126,952,280 | 152,044,200 |
| 2023 | 19,710,434 | 272,793 | 6,087,299 | 133,051,310 | 159,121,836 |
| 2024 | 20,444,507 | 293,991 | 6,277,403 | 139,450,013 | 166,465,914 |
| 2025 | – | – | – | – | 172,938,093 (BPS 2025 table, via detikOto [V]) |

DKI Jakarta, BPS var 786 (2019–2024) and Statistik Transportasi DKI 2025, Table 2.1 (2023–2025, source "Korlantas Polda Metro
Jaya, 2026" [V], 2025 "Angka Sementara", provisional):

| Year | Passenger cars | Buses | Trucks | Motorbikes | Total |
|---|---|---|---|---|---|
| 2019 | 3,310,426 | 34,905 | 669,724 | 15,868,191 | 19,883,246 |
| 2020 | 3,365,467 | 35,266 | 679,708 | 16,141,380 | 20,221,821 |
| 2021 | 3,544,491 | 36,339 | 713,059 | 16,711,638 | 21,005,527 |
| 2022 | 2,120,532 | 33,151 | 475,488 | 8,550,413 | 11,179,584 |
| 2023 | 2,272,301 | 34,877 | 500,146 | 8,889,450 | 11,696,774 |
| 2024 | 2,333,391 | 36,381 | 520,051 | 9,167,512 | 12,057,335 |
| 2025* | 2,336,960 | 37,981 | 527,841 | 9,376,276 | 12,279,058 |

In these two tables the thousands separators are shown as commas; the API prints none and the books print dots. The values
are otherwise as printed.

Jabodetabek (Polda Metro Jaya area), Statistik Transportasi DKI 2022, Table 2.1, source "Ditlantas Polda Metro Jaya, 2023",
"Catatan: Tidak termasuk kendaraan TNI, Polri, dan Korps Diplomatik" [I]:

| Year | Motorbikes | Passenger cars | Goods vehicles | Buses | Special | Total |
|---|---|---|---|---|---|---|
| 2018 | 14.859.283 | 3 910.648 | 735.912 | 341.947 | 148.393 | 19.996.183 |
| 2019 | 15.644.530 | 4.064.836 | 763.374 | 342.036 | 150.932 | 20.965.708 |
| 2020 | 16.018.716 | 4.061.033 | 772.672 | 342.835 | 152.056 | 21.347.312 |
| 2021 | 16.519.197 | 4.111.231 | 785.600 | 342.667 | 153.104 | 21.911.799 |
| 2022 | 17.062.273 | 4.210.390 | 849.132 | 344.357 | 153.881 | 22.620.033 |

(printed with dots as thousands separators; "3 910.648" as printed). Table 2.2 splits 2022 by area [I]: the five Jakarta
cities hold 2,931,993 passenger cars and 9,127,446 motorbikes (the text says so: "sebanyak 9.127.446 unit terdaftar di wilayah
DKI Jakarta" and "sebanyak 2.931.993 unit terdaftar di DKI Jakarta"), Bodetabek 1,278,397 cars and 7,934,827 motorbikes; DKI's
total is 13,027,434 [D].

Korlantas ERI, 5 Nov 2026 [V]: Polda Metro Jaya "4.146.266" passenger cars, "56.789" buses, "888.120" goods vehicles,
"20.389.467" motorbikes, "76.693" special, total "25.557.355" (14.21% of the country); national total row "21.566.471 318.189
6.686.715 151.044.976 175.863 179.811.433". The ERI table has no fuel or power-train split.

**Licence or terms.** BPS books: "Dilarang mereproduksi dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan
komersial tanpa izin tertulis dari Badan Pusat Statistik" [V] (no commercial reproduction without written permission;
openstudy.id is non-commercial). BPS Web API: a page that uses API data must show «Layanan ini menggunakan API Badan Pusat
Statistik (BPS).» (terms saved earlier as `sources/dl/bps_api_tou.pdf`). Korlantas ERI: no licence stated.

**Saved.** `sources/ev-air/fleet-registered/` (15 files: the API replies as JSON, the three BPS books as PDF with text
extracts, the two 2022 table pages rendered as PNG, the ERI page, and the two articles). The API key is not in any saved file.

**Missing or doubtful**
- DKI's series is not one series. BPS var 786 drops from 21,005,527 (2021) to 11,179,584 (2022). Its 2019–2021 values are of
  the size of the whole Polda Metro Jaya area (Jabodetabek 2021: 21,911,799), its 2022–2025 values of DKI alone. BPS prints no
  note on the change beyond "Angka 2022 angka sementara". The bus count also differs by a factor of ten between var 786 (36,339
  in 2021) and Polda Metro's own table (342,667), so the two use different classes. This reading is ours, from the sizes.
- Even for one year the two DKI sources disagree: 2022 passenger cars 2,120,532 (Korlantas, var 786) or 2,931,993 (Ditlantas
  Polda Metro, Table 2.2); motorbikes 8,550,413 or 9,127,446.
- The Polda Metro monthly table (var 289) jumps from 21,911,799 in December 2021 to 24,393,636 in January 2022, a third series
  that matches neither.
- Nationally, passenger cars rise by 2,535,628 from 2021 to 2022 [D] with no note from BPS; check before using 2019–2021 and
  2022–2024 as one line.
- No 2025 national split by type was found (only the total, through detikOto); BPS's new province table exists on bps.go.id but
  not in the API's table list.
- "Passenger car" means at most eight seats (national: driver included or at most 3,500 kg; DKI: driver excluded); DKI's
  definitions put taxis among passenger cars and pick-ups among goods vehicles.

---

## 4. `evreg`: electric vehicles registered, by province

**Sources**
- Kompas.com, "Ganjil Genap Jakarta Dievaluasi, Bagaimana Nasib Mobil Listrik?", 30 Sep 2026, quoting Korlantas's director
  of registration, Brigjen Pol Komarudin (29 Sep 2026).
- CNN Indonesia, 23 Jul 2026, and detikOto, 27 Jul 2026, quoting the head of Jakarta's revenue agency (Bapenda DKI), Lusiana
  Herawati, at Jakarta Budget Talks, 22 Jul 2026.
- Kompas.com, 26 Sep 2023, quoting Kakorlantas Irjen Pol Firman Shantyabudi (25 Sep 2023); Disway, 6 Oct 2022, quoting
  Korlantas's then director Brigjen Pol Yusri Yunus; Databoks, 19 May 2021 (Korlantas data compiled by ESDM, to Sep 2020).
- Ministry of Industry (Kemenperin) population counts through the press: Kompas.com 16 Aug 2026, OtoDream 10 Sep 2026, IDN
  Times 18 Oct 2026; ESDM's car count through Uzone, 28 Apr 2026.

**What it contains.** Spoken figures, not tables: Korlantas's national count of registered electric vehicles (all types
together) at three dates and its "Jakarta" count; Bapenda DKI's count of tax-exempt electric vehicles in DKI; Kemenperin's
national counts split into two-wheelers and passenger four-wheelers.

**Quotes**
- Korlantas, 29 Sep 2026 [V]: "Kendaraan listrik di Jakarta saat ini 327.439 unit. 60 persen dari populasi kendaraan listrik
  nasional," and "Secara nasional jumlah kendaraan listrik saat ini 544.369 unit, sementara kendaraan bermotor 178.455.122 unit.
  Tahun 2024 bertambah 149.691 unit kendaraan listrik. Tahun 2025 bertambah 171.320 unit kendaraan listrik."
  - English: 327,439 electric vehicles in Jakarta, 60% of the national 544,369, out of 178,455,122 motor vehicles; 149,691 were
    added in 2024 and 171,320 in 2025.
- Korlantas, 25 Sep 2023 [V]: "Di mana hingga saat ini terdata 157.484.407 kendaraan berbahan bakar fosil, dan 68.207 kendaraan
  listrik berbagai jenis," and on method [V]: "Kemenhub mencatat kendaraan listrik dari SUT (Sertifikat Uji Tipe) dan SRUT
  (Sertifikat Registrasi Uji Tipe). Sementara Polri menghimpun berdasarkan pendaftaran STNK dan BPKB."
  - English: 157,484,407 fossil-fuel and 68,207 electric vehicles of all kinds on record; the Transport Ministry counts type
    certificates, the police count STNK and BPKB registrations.
- Korlantas, Oct 2022, Disway [V]: "sedikitnya sudah ada sekitar 23.000 unit kendaraan listrik yang terdaftar dan legal digunakan".
- Bapenda DKI, 22 Jul 2026 (CNN [V]): "untuk PKB itu Rp515 miliar atau 109.172 KBM sedangkan untuk BBNKB ini Rp1,5 triliun
  dengan 53.419 KBM. Jadi ini sampai dengan Juni penjualan mobil listrik di Jakarta," and "Karena ternyata dari total mobil
  listrik di Indonesia, 63 persen ada di Jakarta,"; detikOto glosses KBM as "(kendaraan bermotor)" [V].
  - English: the annual-tax exemption covers 109,172 vehicles and the transfer-tax exemption 53,419, to June 2026; 63% of
    Indonesia's electric cars are in Jakarta.
- Kemenperin, Kompas 16 Aug 2026 [V]: "total populasi kendaraan listrik di Indonesia telah mencapai 468.231 unit hingga April
  2026. Dari jumlah tersebut, kendaraan listrik roda dua mencapai 242.909 unit, sedangkan kendaraan listrik roda empat
  penumpang sebanyak 223.100 unit." OtoDream [V]: 541,678 to August 2026 and 406,916 for 2025. IDN Times [V]: 274,802 in June
  2025, "sekitar 77.277 unit merupakan mobil listrik". ESDM via Uzone [V]: about 119,000 electric passenger cars to February 2026.
- Databoks, 2021 [V]: "Di DKI Jakarta, jumlahnya mencapai 1.092 unit kendaraan yang tercatat di Polda Metro Jaya. Selain itu juga
  terdapat tiga unit bus listrik dan 55 unit mobil listrik."

**Licence or terms.** Press copyright; Databoks' table is paywalled (free text only).

**Saved.** `sources/ev-air/ev-registrations/` (10 files; four copied from the electric-car study's saved copies of 4 Nov 2026,
as `source.url` says).

**Missing or doubtful**
- No official table of electric vehicles by province exists in what Korlantas publishes; its ERI dashboard has no fuel split.
  Every province figure above is a spoken statement.
- Korlantas's "Jakarta" is not defined; its data run by police region, and Polda Metro Jaya also covers Tangerang, Bekasi and
  Depok. Its counts are not split into cars and motorbikes.
- Bapenda's 109,172 counts DKI only but is ambiguous: "KBM" means any motor vehicle, while the same sentence speaks of "mobil
  listrik" (electric cars).
- The national counts disagree by source and date (Kemenperin's 223,100 passenger cars in April 2026 against ESDM's about
  119,000 in February 2026), as the earlier research (ev-daily-life.md, C3) also found.

---

## 5. `inv`: Jakarta's emission inventory, NOx by source and vehicle type

**Source.** Dinas Lingkungan Hidup Provinsi DKI Jakarta (DKI's environment agency) and Vital Strategies, *Laporan
Inventarisasi Emisi Pencemar Udara DKI Jakarta 2020*, base year 2018; PDF created 20 Jan 2021; served by Jakarta's
air-quality portal under a file name dated 3 Dec 2021. https://rendahemisi.jakarta.go.id/page/downloadContentFile/173 (listed on https://rendahemisi.jakarta.go.id/reports).
The report says [V] "Kajian ini merupakan hasil kerja sama Dinas Lingkungan Hidup Provinsi DKI Jakarta dengan Vital Strategies
dengan dukungan dari Bloomberg Philanthropies." Lead researcher Safrul Amri; advisers include Ir. Raden Driejana (no
affiliation printed). ITB is not a named partner; the ITB inventory is Lestari's, below.

**What it contains.** Tonnes a year of SO2, NOx, CO, PM10, PM2.5, BC and NMVOC from energy industry, manufacturing, transport
(road, sea, air), commercial and residential sources, inside DKI, for 2018. Tier 1, from fuel sold: "metode yang paling layak
(feasible) saat ini adalah pendekatan menggunakan Tier – 1 yaitu berdasarkan data konsumsi bahan bakar dan jenis bahan bakar
tersebut" [V] (p. 3); "Keseluruhan data aktivitas menggunakan data tahun 2018." [V] (p. 19). Page numbers are the PDF's; the
report prints none.

**Quotes, NOx**
- All sources (p. 4) [V]: "Beban emisi Nitrogen Oksida (NOx) sebesar 106.068 ton/tahun dengan sektor pengemisi terbesar adalah
  transportasi yaitu sebesar 76.793 ton/tahun atau sebesar 72,4% dimana transportasi darat berkontribusi secara signifikan
  terhadap emisi NOx." and "Industri Energi dan Industri Manufaktur memberikan kontribusi yang cukup signifikan yaitu sebesar
  12.244,27 ton/tahun (11,54%) dan 12.182,50 ton/tahun(11,49%)."
- p. 25 [V]: "Sektor Perumahan dan Sektor Komersial mengemisikan NOx masing-masing sebesar 4.526,96 ton/tahun (4,27%) dan 321,15
  ton/tahun (0,3%)". Table 4 (p. 23) gives the same in tonnes, dots as thousands separators: energy industry 12.244,
  manufacturing 12.183, transport 76.793, commercial 321, residential 4.527, total 106.068.
- Transport modes (p. 37) [V]: "Dari ketiga moda transportasi yaitu moda darat, laut dan penerbangan diperoleh penyumbang
  terbesar yaitu moda transportasi darat sebesar 89% dengan total emisi 68.694 ton/tahun." Gambar 22 prints sea 5,002 and air
  3,096 t/yr [I].
- Vehicle types, shares of land-transport NOx: p. 37 [V] "Mobil beban/Truk adalah kontributor terbesar beban emisi NOx yaitu
  sebesar 66,7% atau sebesar 45.819,67 ton/tahun. Berdasarkan kajian sebelumnya. diperoleh bahwa 47,48% beban emisi NOx berasal
  dari heavy duty vehicles – Diesel (Lestari, 2020)."; p. 39 [V] "Jenis kendaraan lain seperti Sepeda motor dan Mobil Bus-Solar
  berkontribusi sebesar 14,11% dan 12,76%."
  - English: total NOx 106,068 t/yr; transport 76,793 t (72.4%), energy industry 11.54%, manufacturing 11.49%, residential 4.27%,
    commercial 0.3%. Road transport is 89% of transport NOx (68,694 t). Of road NOx: trucks 66.7%, motorbikes 14.11%, buses
    12.76%.
- Passenger cars (petrol and diesel) are drawn in Gambar 23 (p. 38) without printed values. By subtraction they are 6.43% of
  road NOx [D].
- Fuel use by vehicle type, 2018, Gambar 28 (p. 42) [I]: motorbikes 40%, petrol cars 10%, diesel cars 2%, diesel trucks 32%,
  diesel buses 16%; text [V] "Sepeda motor mengkonsumsi bahan bakar sebesar 40% dari total konsumsi dengan jumlah kendaraan
  sebesar 74,5% di DKI Jakarta."

**Peer-reviewed alternative.** Lestari, Arrohman, Damayanti and Klimont, "Emissions and spatial distribution of air pollutants
from anthropogenic sources in Jakarta", *Atmospheric Pollution Research* 13(9), 101521, September 2022,
https://doi.org/10.1016/j.apr.2022.101521 . Closed access (Unpaywall: "oa_status":"closed"); not bought. Its conference abstract
is open (EGU General Assembly 2023, EGU23-6686, https://doi.org/10.5194/egusphere-egu23-6686, CC BY 4.0) [V]: "The total 2015
emissions of NO X , CO, PM 2.5 , PM 10 , NMVOC, BC and SO 2 were estimated at around 53 kt, 144 kt, 4.6 kt, 6 kt, 48.6 kt, 1.2 kt,
and 20 kt, respectively. The biggest contribution for NOx, CO, BC and NMVOC emissions originated from road transportation
sector which contributed about 57%, 93% and 75%, 96% respectively" and "Heavy duty vehicles contribute the most NO x and BC
emissions in the transport sector, while motorcycles emit the most CO." No car or motorbike NOx share is given in the abstract.

**Licence or terms.** The portal's terms (saved) [V]: "Penggunaan Anda tidak diperkenankan menyalin, memproduksi ulang,
mempublikasikan, menyebarluaskan secara utuh materi yang disajikan situs ini, baik berupa berita, informasi, data, gambar,
foto dan logo, dengan cara apapun dan/atau melalui media apapun, kecuali untuk digunakan sendiri dan tidak bersifat komersial."
(No copying or republishing the material in full, except for one's own non-commercial use; other uses need written approval.)
Cite the figures with attribution; do not re-host the PDF. EGU abstract: CC BY 4.0.

**Saved.** `sources/ev-air/dki-inventory-2020/` (the PDF, its text extract, DLH's summary article of 11 Oct 2021, the portal's
terms); `sources/ev-air/dki-policy-brief-2022/` (DLH and Vital Strategies' 2022 English policy brief, which only repeats
transport as "more than 57%" of NOx from ITB's 1990–2018 analysis); `sources/ev-air/lestari-jakarta-inventory/` (the EGU
abstract page, the article's Crossref and Unpaywall records).

**Missing or doubtful**
- No printed NOx share for passenger cars; only the 6.43% remainder [D] or a reading of the chart.
- One year, 2018, from fuel sold in DKI, with the vehicle split from fuel-use shares. The 2018 trucks' 66.7% is far above ITB's
  47.48% for heavy diesel vehicles, which the report itself cites.
- The report calls 14,773,012 motorbikes "di DKI Jakarta" (p. 41, [V]); that is the size of the whole Polda Metro Jaya area
  (14,859,283 in 2018, item 3), not DKI alone.
- Sources outside DKI are not in it (by design), which the plan already treats as making B-2 an upper bound.

---

## 6. `nonex`: what electric cars still put into the air

**Source.** OECD (2020), *Non-exhaust Particulate Emissions from Road Transport: An Ignored Environmental Policy Challenge*,
OECD Publishing, Paris, revised version December 2020, https://doi.org/10.1787/4a4dc6ca-en . PDF:
https://www.oecd.org/content/dam/oecd/en/publications/reports/2020/12/non-exhaust-particulate-emissions-from-road-transport_707739b7/4a4dc6ca-en.pdf
(the publication pages are behind a Cloudflare challenge; the PDF itself downloads).

**What it contains.** A review of brake, tyre and road wear and road-dust resuspension: emission factors, health evidence,
the change from petrol to battery cars by weight class, projections to 2030 and policy options. 149 pages.

**Quotes** (page numbers as printed; PDF page in brackets)
- p. 8 (PDF 10) [V]: "While they stand to eliminate exhaust emissions, this report shows that electric vehicles are not likely
  to provide substantial benefits in terms of non-exhaust emissions reductions."
- p. 9 (PDF 11) [V]: "Electric vehicles are estimated to emit 5-19% less PM10 from non-exhaust sources per kilometre than
  internal combustion engine vehicles (ICEVs) across vehicle classes. However, EVs do not necessarily emit less PM2.5 than ICEVs.
  Although lightweight EVs emit an estimated 11-13% less PM2.5 than ICEV equivalents, heavier weight EVs emit an estimated 3-8%
  more PM2.5 than ICEVs."
- p. 9 (PDF 11) [V]: "non-exhaust emissions are quickly becoming the dominant source of PM emissions from road traffic, and are
  expected to comprise the vast majority of all PM from road traffic as early as 2035."
- p. 13 (PDF 15) [V]: lightweight means "battery packs enabling a driving range of about 100 miles", heavier "battery packs
  enabling a driving range of 300 miles or higher".
- p. 96 (PDF 98), Table 3.8 [V]: "Heavier EVs lead to marginal reductions in PM10 emissions of 4.5-6.5%, and increase PM2.5
  emissions across all vehicle classes by 2.6-7.8%."

**Licence or terms.** "© OECD 2020" and [V] "The use of this work, whether digital or print, is governed by the Terms and
Conditions to be found at http://www.oecd.org/termsandconditions." That page could not be fetched (Cloudflare challenge). A
short quotation with the citation the report asks for is ordinary use.

**Saved.** `sources/ev-air/oecd-nonexhaust/` (the PDF and its text extract).

**Missing or doubtful.** The estimates are for vehicles in OECD countries (US-class weights; ranges in miles); none is for
Indonesia. The battery cars selling best in Indonesia are small (item 1's sources name the BYD Atto 1 and Wuling models), which
is closer to the report's lighter class, but that is a reading, not a measurement.

---

## Not found, and what to do instead

1. **Retail (dealer-to-buyer) sales of electric cars.** Gaikindo publishes wholesale only. Use wholesale and say so; drop the
   word "retail" from the plan's `sales` row.
2. **Monthly electric-car sales before 2023, single months in February–May 2024, December 2025 and September 2026.** Gaikindo
   gives months for 2023, 2025 (to November) and 2026 (to August); 2024 only year to date. Keep A-1 yearly for 2019–2022 and draw
   the monthly line from January 2023, filling 2024 and the two missing months by difference and marking them so; or keep A-1
   yearly throughout.
3. **AISI figures for electric motorbikes.** AISI does not split them. Use the SRUT series (AISMOLI, through Kompas) for
   2021–2025 and AISMOLI's "about 18,900" to August 2026, with the subsidy counts (11,532 in 2023, 60,815 in 2024) and
   Kemenperin's 242,909 electric two-wheelers (April 2026) as checks. Nothing exists for 2020: start A-3 in 2021 and say so.
4. **One consistent DKI fleet series for 2019–2025.** BPS's DKI table changes coverage in 2022, and two police sources disagree
   for 2022. Amend A-2 to use DKI's 2022–2025 Korlantas figures (Statistik Transportasi DKI 2025) for "Jakarta", or the Polda
   Metro Jaya area throughout (2018–2022 from BPS DKI's 2022 book, November 2026 from ERI), whichever matches the NO2 box; the
   national series (2019–2024) is usable but has a step in 2022 to check first.
5. **The national 2025 fleet by type.** Only the total (172,938,093) was found. Use 2024 as the last full year, or take
   Korlantas ERI's November 2026 snapshot for the end point and say it is a different source.
6. **An official table of electric vehicles by province.** Not published. Keep `evreg` as a check only, using Korlantas's spoken
   327,439 ("Jakarta", all types) and Bapenda DKI's 109,172 tax-exempt vehicles (DKI, to June 2026), with their ambiguities said;
   for a firm number, a letter to Korlantas or Bapenda DKI would be needed. Otherwise drop the Jakarta electric share from A-2 and
   state the national share with Bapenda's "63 persen" of electric cars in Jakarta as context.
7. **A printed NOx share for passenger cars in Jakarta.** Not in the 2020 inventory, and the peer-reviewed paper is closed.
   Use the remainder by subtraction (6.43% of road NOx), shown as such, in B-1; or ask the authors (Lestari, ITB) for the paper's
   table.
8. **An inventory nearer 2026.** None found; the plan's limit "The inventory is for one year" stays, and the year is 2018.
