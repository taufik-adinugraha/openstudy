# Q1, Q2, Q8 · How fast is the forest disappearing, where, and do satellites catch it as it happens?

Research note for the forest revamp (cases/forest-watch, live as /forest/). Scope: the rate and trend of forest loss (Q1), where it happens now (Q2), and near-real-time clearing alerts (Q8). Questions 3–7 belong to other notes; this one only points to them. Researched 2026-10-28.

## Summary

1. **There is no single number.** For 2024, the last year that all the main records cover, the figures run from 175,400 ha to 1.12 million ha. They can all be right, because each counts something different:
   - forestry ministry, net deforestation: 175,437.75 ha (gross 216,200 ha, minus 40,800 ha regrowth);
   - Nusantara Atlas, primary forest: 242,000 ha;
   - UMD/Global Forest Watch, loss inside 2001 primary forest: 258,812 ha (the old case recomputed 260,764 ha);
   - Auriga Nusantara, natural forest: 261,575 ha;
   - JRC Tropical Moist Forest, deforestation: about 428,000 ha (our calculation);
   - MapBiomas Indonesia, natural forest turned into anything else: about 519,000 ha (our calculation);
   - UMD tree cover loss, including plantation harvests: 1.12 million ha.
2. **2025 splits the records.**
   - UMD/WRI: primary forest loss rose 14%, to about 296,000 ha, "well below the highs of the mid-2010s".
   - Auriga: deforestation rose 66%, to 433,751 ha, the highest in eight years. WALHI: 283,803 ha.
   - Ministry: 166,450 ha for January–September only, provisional. No final official 2025 figure was found.
   - On Auriga's wider scope (secondary and regrowing forest included), WRI says its own data give about 410,000 ha for 2025, close to Auriga's 433,751 ha. So most of the gap in the 2025 *level* is definition. Whether the 66% *jump* is partly a method change is open: Auriga changed its method in 2025.
3. **The long view (official net figures).**
   - 1996–2000: 3.5 million ha a year, the highest on record.
   - 2002–2014: 0.75 million ha a year on average.
   - 2014–15: 1.09 million ha; 2015–16: 0.63 million ha.
   - 2016–2019: 0.44–0.50 million ha a year.
   - 2019–20 to 2023: 104,000–121,100 ha a year; the low point was 104,000 ha in 2021–22.
   - 2024: 175,400 ha.
4. **The same shape on satellites.**
   - UMD primary forest loss peaked at about 935,000 ha in 2016 (2012: 861,000 ha).
   - It fell to about 204,000 ha in 2021, then rose to 260,000–298,000 ha in 2023–2025.
   - 2025 is 68% below 2016 (our reading of the old case's 2001–2025 series).
   - Every record agrees on the fall after 2016. They disagree on how much loss has come back since 2022.
5. **Said simply.**
   - Primary forest loss in 2025 equals about one football pitch every 76 seconds, or about 4.5 times the area of Jakarta.
   - The official 2024 net figure equals one pitch every two minutes, or 2.6 Jakartas.
   - Two published comparisons failed our check. In 2021 an NGO called 570,000 ha "almost equal to Jakarta's 660,000 ha"; Jakarta is about 66,400 ha, a factor of ten off. WALHI's "almost four times Jakarta" for 283,803 ha is in fact 4.3 times.
6. **Where: still mostly Kalimantan and Sumatra; the east's share is growing, its area only in some records.**
   - MapBiomas: Sulawesi, Maluku and Papua together had 9–13% of natural-forest loss in 1991–2015, and 15% in 2021–2024. Papua alone went from about 3% to 6.5%. In hectares, the east's loss in MapBiomas still halved over the same years.
   - Official figures: the east's share of net deforestation was 16.6% in 2020–21 and 22.5% in 2024, and its area doubled (18,900 to 39,500 ha), mostly in Sulawesi. In 2019–20 it had been 34,700 ha (30%), so the official series swings a lot.
   - 2025 brought the clearest jump in area. Auriga's Papua figure rose from 17,341 ha to 77,678 ha (+348%). WRI and Nusantara Atlas tie Papua to food estates and oil palm, and Sulawesi to nickel mining.
7. **Q8: satellites do catch clearing within weeks, but not all of it and not equally everywhere.**
   - RADD (radar, 10 m, every 6–12 days) works through cloud. In its Congo validation, 97.6% of its alerts were right and it found 95.0% of clearings of 0.2 ha or more. 74% of fully cleared ("core") pixels were confirmed within 24 days. No validation of RADD in Indonesia was found.
   - Optical GLAD-L alerts captured 80% of Kalimantan's mapped annual loss in 2014.
   - A 2021 test in Sumatra found GLAD-L detected only 15.4% of disturbances, against 63.3% for a Sentinel-1 radar method, with almost no false alarms in either.
   - In Indonesia the "integrated alerts" are only GLAD-L plus RADD: the third system, GLAD-S2, covers only the Amazon.
8. **Known blind spots of the alerts.**
   - Clouds delay optical alerts.
   - Wet peat soil and felled trees left on the ground can hide clearing from radar.
   - Swamp forests give radar false alarms.
   - RADD only watches the 2001 primary-forest mask.
   - Every provider says alerts should not be summed into annual trends or areas.
   - The old case found radar alerts arrived a median 20 days before optical ones (radar first in 78% of matched pairs). Two sensors agreed on 78.6% of large, high-confidence events but on only 51% of all events.
9. **Method changes threaten every trend line.**
   - The ministry will map changes down to 1 ha instead of 6.25 ha from January 2026.
   - UMD's 2011–2025 data were reprocessed with a different method from 2001–2010.
   - Auriga changed its method between 2024 and 2025.
   - JRC TMF reclassifies its last three years.
   - Any check on "is it rising again" must fix its record and version before computing.
10. **Not obtained.**
    - The official net figure for 2022–23 as a stand-alone document (we have 121,100 ha only through press reports).
    - Official province figures for 2025.
    - UMD primary forest loss by province (it needs a free GFW API key, which we did not use, or the archived tiles in the backup bucket).
    - Nusantara Atlas's 2025 primary-forest total.
    - The ministry's own maps (only statistics are published).

---

## How to read this note

**Terms, defined once**
- **Forest (official)**: land over 6.25 ha with trees taller than 5 m and more than 30% canopy (the working definition in Indonesia's reference level; the legal minimum is 0.25 ha). Seven land-cover classes count as forest: primary and secondary dryland, swamp and mangrove forest, plus **plantation forest** (pulpwood and timber). Oil palm and rubber are "estate crops", not forest.
- **Gross deforestation (official)**: natural forest that became non-forest during the year. Harvesting a plantation forest is not counted.
- **Net deforestation (official)**: gross deforestation minus land that became forest again ("reforestation"), including new pulpwood plantations.
- **Tree cover loss (UMD/GFW)**: any 30 m pixel where trees over 5 m lost at least half their cover, for any reason, including harvesting a plantation. Not the same as deforestation.
- **Primary forest loss (UMD/GFW)**: tree cover loss inside the map of mature humid tropical forest standing in 2001 (Turubanova et al. 2018). Indonesia's ministry would call most of that area "natural forest" (primary plus secondary).
- **Alert**: a near-real-time flag that a pixel's forest was disturbed, issued days to weeks after a satellite pass.
- **User's accuracy**: the share of alerts that are real (high means few false alarms).
- **Producer's accuracy**: the share of real clearings that the system caught (high means few misses).
- **East**: in this note, Sulawesi, Maluku (incl. North Maluku) and Papua (all six provinces, or the two pre-2022 ones). Bali and Nusa Tenggara are reported separately.

**Tags**
- **[saved]**: the quoted words appear in a saved copy; the path follows. The check script (below) verifies every one.
- **[saved, checked above]**: a quote repeated in a summary table; it is checked where it first appears.
- **[calc]**: calculated by us from a saved file; the script path is given.
- **[case]**: computed by the old forest case's pipeline, read from its record file in the repo (`cases/forest-watch/web/src/data/article.json` or its README).
- **(web)**: read only through a fetch tool's summary. None are used in this note.
- **(snippet)**: a search-engine summary only. Not checked against the source.

**Saved copies**

All downloads are under `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/` (126 MB, session scratch space). Copy the folder to the backup bucket if the quotes must be re-checked later. Scripts are in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/`.

Quotes are written between French quotation marks (guillemets). The check script `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/check_quotes.py` looks for each [saved] quote in its saved copy. It reads PDFs with `pdftotext` (layout and reading order), HTML through `html2txt.py`, and JSON as raw text plus its string values. Before comparing it collapses whitespace and treats curly and straight quotes, and all dash characters, as the same. It also turns the private-use glyphs some PDF fonts print as spaces into spaces.

The note's quote layout, which the script relies on: a quote's file is either on the same line, on a "Saved:" line right after it, or in the nearest "Saved (all quotes below)" line above it in the same paragraph.

Indonesian quotes are followed by an English rendering.

---

## 1. Q1 · How fast is the forest disappearing, and is it speeding up?

### 1.1 The official record (Ministry of Forestry, formerly KLHK)

**Who publishes it, and where**
- The Directorate of Forest Resource Inventory and Monitoring (IPSDH), under the Directorate-General of Forestry Planning, maps land cover every year and publishes deforestation as statistics.
- Channels: a March press release (2024 figures: SP.031, 20 March 2025); the annual *Statistik Kementerian Kehutanan* book (province tables); *The State of Indonesia's Forests* (SOIFO; the 2022 and 2024 editions were seen); and the reference-level documents sent to the UN climate convention (FREL 2016, FRL 2022).
- Since the October 2024 split, the forestry ministry is at `kehutanan.go.id`, which resolves. The old `menlhk.go.id` hosts (statistics, SIGAP, PKTL, PHL) did not resolve from here on 2026-10-28; old documents were saved from the Wayback Machine.
- No maps are published with the figures. Auriga Nusantara writes that the government «only releases statistical data on deforestation, with no accompanying maps» [saved].
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_insight_2024.html`

**How it is made**
- Visual interpretation of Landsat imagery into 23 land-cover classes. The national monitoring system (Simontana) now checks for change every three months (press release of October 2025; when this started is not stated).
  - Quote [saved]: «mendeteksi perubahan tutupan lahan setiap tiga bulan sekali, dengan interpretasi berdasarkan 23 kelas tutupan lahan»
    - English: "detects land-cover change once every three months, interpreting 23 land-cover classes".
  - Quote [saved]: «Perubahan dari hutan menjadi bukan hutan disebut deforestasi bruto. Setelah dikurangi hasil penanaman kembali, kita dapatkan deforestasi netto»
    - English: "Change from forest to non-forest is called gross deforestation. After subtracting replanting, we get net deforestation."
  - Quote [saved]: «dengan tingkat akurasi mencapai 92%» ("with accuracy reaching 92%").
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kemenhut_news_ews_pemantauan.html` (press release SP.251, 25 October 2025)
- **Smallest mapped change: 6.25 ha, falling to 1 ha from January 2026.** This breaks comparability between 2025 and 2026 figures.
  - Quote [saved]: «mulai Januari tahun depan, satuan pengamatan deforestasi (Minimum Measurement Unit) akan ditingkatkan dari 6,25 hektare menjadi 1 hektare»
    - English: "from January next year the deforestation observation unit (minimum measurement unit) will be refined from 6.25 ha to 1 ha".
  - Saved: same file.
- 2024 imagery: Landsat 8 OLI, provided by the national research agency BRIN.
  - Quote [saved]: «Luas penutupan lahan ini berdasarkan data digital hasil penafsiran citra Landsat 8 OLI liputan tahun 2024» ("This land-cover area is based on digital interpretation of Landsat 8 OLI imagery covering 2024").
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kemenhut_buku_statistik_2024_pembaruan_191125.pdf`
- Map scale: commonly given as 1:250,000 (snippet, from a 2016 presentation); **not verified** in a saved official document.

**What counts as forest**
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/frl2_indonesia_2022_wayback.pdf` (Indonesia's second Forest Reference Level to the UNFCCC, January 2022; saved from the Wayback Machine because the UNFCCC site blocks scripts)
- Quote [saved]: «Indonesia formally defines forest as “a land area of more than 0.25 hectares with trees higher than 5 metres at maturity and a canopy cover of more than 30 percent, or trees able to reach these thresholds in situ” (MoFor, 2004).»
- Quote [saved]: «The working definition of forest used in this submission is “a land area of more than 6.25 ha with trees higher than 5 metres at maturity and a canopy cover of more than 30 percent”»
- The class table lists plantation forest as forest and estate crops as non-forest:
  - Quote [saved]: «2006 Plantation forest TP Plantation forest Forest»
  - Quote [saved]: «2010 Estate crop EP Non-forest Crop land»
- Quote [saved]: «deforestation is defined as the conversion of natural forest cover to other land-cover categories. This implies that timber harvesting in plantation forests will not be considered as deforestation. Conversely, the conversion of natural forests into plantation forests is considered as deforestation.»
- The statistics book confirms plantation forest is "planted forest inside and outside industrial plantation concessions":
  - Quote [saved]: «Hutan tanaman merupakan hutan hasil penanaman baik di dalam dan di luar konsesi Hutan Tanaman Industri»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kemenhut_buku_statistik_2024_pembaruan_191125.pdf`
- In 2026 the ministry restated the definition as a permanent loss of forest cover, and said that turning natural forest into plantation forest is counted only the first time it happens:
  - Quote [saved]: «Kementerian Kehutanan, misal, memaknai deforestasi sebagai hilangnya tutupan hutan secara permanen. Sementara, terdapat lembaga lain yang menggunakan pendekatan kehilangan tutupan pohon, tanpa membedakan sifat permanensinya.»
    - English: "The Ministry of Forestry, for example, takes deforestation to mean the permanent loss of forest cover. Other institutions use tree cover loss, without distinguishing whether it is permanent."
  - Quote [saved]: «penghitungan deforestasi hanya pada saat pertama kali terjadi perubahan dari hutan alam menjadi hutan tanaman»
    - English: "deforestation is counted only when natural forest first changes into plantation forest".
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/where/mongabayid_20260410_riset_auriga_2025.html` (Mongabay Indonesia, quoting ministry spokesman Ristianto Pribadi)

**Net counts new plantation forest as a gain.** The 2020–21 table shows it: natural forest had a net loss of 134,431 ha; the plantation-forest row is negative, a net *gain* of 20,897 ha; so the net figure is 113,534 ha.
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/soifo2022_klhk_wayback.pdf` (SOIFO 2022, Table 2.2, labelled "2020-2021")
- Quote [saved]: «Net Deforestation in 6,164 12,659 33,633 37,233 89,720 7,300 97,020 37,411 134,431»
- Quote [saved]: «C. Plantation Forest* 220.5 - - 1,592.9 - 19,299.5 - 20,671.9 - 111.3 - 20,783.2 - 113.9 - 20,897.1»
- Quote [saved]: «Net Deforestation 6,384.8 12,659.2 32,070.2 17,933.9 69,048.1 7,188.8 76,236.9 37,297.4 113,534.3»
- Glossary, same file. Quote [saved]: «A loss of only natural forest cover, excluding the dynamic change (harvesting) of the man-made forest.»

**The official series**

| Period | Net (ha) | Gross (ha) | Source (all [saved], quotes below) |
|---|---|---|---|
| 1990–1996 | about 1.9 million a year | – | Forestry attaché, JICA seminar 2024 |
| 1996–2000 | 3.5 million a year (3.51 in SOIFO 2022) | – | Ministry 2025; SOIFO 2022 |
| 2000–2003 | 1.1 million a year | – | JICA seminar 2024 |
| 2002–2014 | 0.75 million a year (average) | – | Ministry 2025 (Koran Jakarta) |
| 2014–2015 | 1.09 million | – | Mongabay Indonesia 2018, quoting the ministry |
| 2015–2016 | 0.63 million | – | same |
| 2016–2017 (July 2016–June 2017) | 496,370 | – | same |
| 2017–2018 | 439,400 | 493,300 | Ministry, April 2020 (Suara Surabaya, from Antara) |
| 2018–2019 | 462,400 (462,460 in a 2021 report) | 465,500 | same; Mongabay Indonesia 2021 |
| 2019–2020 | 115,459 | 119,092 (minister's 2025 table, labelled "2020") | Mongabay Indonesia 2021; CNBC Indonesia 2025 |
| 2020–2021 | 113,534.3 | 139,100 | Statistics book 2022, Table 1.8; Kontan 2023 |
| 2021–2022 | 104,000 | 119,400 | Kontan 2023 (director Belinda Margono) |
| 2023 | 121,100 | not found | Ministry 2025 (Koran Jakarta) |
| 2024 | 175,437.75 | 216,200 (216,216 in 2025) | Statistics book 2024; press release SP.031 |
| 2025, January–September (provisional) | – | 166,450 | Minister to parliament, 4 December 2025; deputy minister, 19 January 2026 |

Quotes for the table:
- JICA slides (Forestry Attaché, Indonesian Embassy Tokyo, May 2024). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/jica_2024_klhk_slides.pdf`
  - Quote [saved]: «Annual deforestation rate reached 1.9 million hectares between 1990-1996»
  - Quote [saved]: «This rate increased to 3.5 million hectares in 1996-2000 and then dropped to 1.1 million hectares in 2000-2003»
  - Quote [saved]: «Net deforestation in 2021-2022 was 104,000 ha»
- SOIFO 2022. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/soifo2022_klhk_wayback.pdf`
  - Quote [saved]: «The rate of deforestation 1996-2000 was 3.51 million hectares.»
  - Quote [saved]: «Deforestation fell to 1.09 million hectares between 2014-2015, and 470 thousand hectares in 2018-2019.»
- Koran Jakarta, 24 March 2025, reporting the ministry's press conference. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/koranjakarta_20250324_tren_sedekade.html`
  - Quote [saved]: «Angka itu lebih tinggi dibandingkan deforestasi yang tercatat 121,1 ribu hektare pada 2023, menurut data Kemenhut.»
    - English: "That figure is higher than the 121,100 ha of deforestation recorded in 2023, according to ministry data."
  - Quote [saved]: «Sementara itu deforestasi pada periode 2021-2022 mencapai sebesar 104 ribu hektare dan pemantauan hutan 2020-2021 menunjukkan deforestasi Indonesia sebesar 113,5 ribu hektare.»
  - Quote [saved]: «catatan deforestasi tertinggi terjadi pada periode 1996 sampai 2000, sebesar 3,5 juta hektare per tahun. Periode 2002 sampai 2014 sebesar 0,75 juta hektare per tahun»
    - English: "the highest deforestation on record was in 1996–2000, at 3.5 million ha a year; 2002–2014, 0.75 million ha a year".
- Mongabay Indonesia, 29 January 2018. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/mongabayid_20180129_deforestasi_2017.html`
  - Quote [saved]: «angka deforestasi Indonesia periode 2014-2015 sebesar 1,09 juta hektar dan 2015-2016 jadi 0,63 juta hektar»
  - Quote [saved]: «periode 2016-2017 alami penurunan jadi 496.370 hektar»
  - Quote [saved]: «angka deforestasi 497.000 hektar itu hasil analisa periode Juli 2016-Juni 2017»
    - English: "the 497,000 ha figure is from analysis of July 2016–June 2017". This is the July–June year.
- Suara Surabaya, 23 April 2020, republishing Antara (not fetched from Antara itself). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/suarasurabaya_389465.html`
  - Quote [saved]: «deforestasi netto pada 2018-2019, baik di dalam maupun di luar kawasan hutan mencapai 462.400 hektare (ha)»
  - Quote [saved]: «berasal dari angka deforestasi bruto sebesar 465.500 ha dengan dikurangi angka reforestasi (hasil pemantauan citra satelit) sebesar 3.100 ha»
  - Quote [saved]: «deforestasi netto periode 2017-2018, baik di dalam dan di luar kawasan hutan Indonesia adalah sebesar 439.400 ha, yang berasal dari angka deforestasi bruto sebesar 493.300 ha dengan dikurangi reforestasi (hasil pemantauan citra satelit) sebesar 53.900 ha»
- Mongabay Indonesia, 7 March 2021. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/mongabayid_20210307_turun.html`
  - Quote [saved]: «Indonesia berhasil menurunkan angka deforestasi bersih pada 2019-2020 seluas 115.459 hektar, dibandingkan tahun 2018-2019 sebesar 462.460 hektar.»
  - Quote [saved]: «Ini merupakan data deforestasi Indonesia pada 2020 yang disesuaikan dengan peta rupa bumi terbaru di Kebijakan Satu Peta.»
    - English: "These are Indonesia's 2020 deforestation data, adjusted to the latest base map under the One Map Policy." A base-map change coincides with the 75% one-year fall; see Risks.
- Statistics book 2022 (KLHK, Wayback copy). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/klhk_buku_statistik_2022_wayback.pdf`
  - Quote [saved]: «Angka Deforestasi Netto Di Dalam dan Diluar Kawasan Hutan Tahun 2020 - 2021 (Ha)»
  - Quote [saved]: «TOTAL 6.384,8 12.659,2 32.070,2 17.933,9 69.048,1 7.188,8 76.236,9 37.297,4 113.534,3»
- Kontan, 26 June 2023. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kontan_20230626_2021_2022_turun84.html`
  - Quote [saved]: «Jumlah itu berasal dari angka deforestasi bruto sebesar 119,4 ribu ha dikurangi reforestasi sebesar 15,4 ribu ha.»
  - Quote [saved]: «deforestasi Indonesia tahun 2020-2021 adalah sebesar 113,5 ribu ha, yang berasal dari angka deforestasi bruto sebesar 139,1 ribu ha dikurangi reforestasi sebesar 25,6 ribu ha»
- Statistics book 2024 (Kemenhut, updated 19 November 2025). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kemenhut_buku_statistik_2024_pembaruan_191125.pdf`
  - Quote [saved]: «identifikasi deforestasi netto tahun 2024 mencatat angka 175.437,75 hektar, baik di dalam maupun di luar kawasan hutan»
  - Quote [saved]: «Jumlah 8.578,8 18.611,4 38.495,6 35.737,0 11.696,6 62.318,3 175.437,7»
- Press release SP.031, 20 March 2025. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kemenhut_news_article10_hutan_deforestasi_2024.html`
  - Quote [saved]: «angka deforestasi netto tahun 2024 tercatat sebesar 175,4 ribu hektar. Angka ini diperoleh dari deforestasi bruto sebesar 216,2 ribu hektare dikurangi hasil reforestasi yang mencapai 40,8 ribu hektare.»
  - Quote [saved]: «luas lahan berhutan di Indonesia pada tahun 2024 mencapai 95,5 juta hektare, atau 51,1% dari total daratan»
  - Quote [saved]: «Mayoritas deforestasi bruto terjadi di hutan sekunder dengan luas 200,6 ribu hektare (92,8%)»
  - Quote [saved]: «tren deforestasi menunjukkan sedikit kenaikan, namun tetap lebih rendah dibandingkan rata-rata deforestasi dalam satu dekade terakhir»
    - English: "the deforestation trend shows a slight increase, but remains below the average of the past decade".
- 2025 (provisional). CNBC Indonesia, 6 December 2025, on the minister's hearing in parliament on 4 December. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/cnbc_20251206_menhut_data_deforestasi.html`
  - Quote [saved]: «Menhut mengungkapkan bahwa deforestasi Indonesia per September sebesar 166.450 Ha atau turun 49.766 Ha atau 23,01% dari 2024 yang mencapai 216.216 Ha.»
    - English: "The minister said deforestation to September was 166,450 ha, down 49,766 ha or 23.01% from 2024's 216,216 ha." Note: this compares nine months of 2025 with twelve months of 2024.
  - Quote [saved]: «karena kami akan ukur kembali nanti di akhir Desember» ("because we will measure again at the end of December").
  - Quote [saved]: «pada periode Januari hingga September 2025 tingkat deforestasi Indonesia sebesar 166.450 hektar» ("for January to September 2025, Indonesia's deforestation was 166,450 ha").
  - Quote [saved]: «dari jumlah hutan digunduli pada 2020 seluas 119.092 Ha» ("from the 119,092 ha of forest cleared in 2020").
- Deputy minister Rohmat Marzuki, parliament, 19 January 2026 (NU Online). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/nuonline_166450_2025.html`
  - Quote [saved]: «“Deforestasi tahun 2024 seluas 175.437 hektare, sampai dengan triwulan ketiga tahun 2025 sebesar 166.450 hektare,” tuturnya»
- Ministry spokesman, 1 April 2026 (IDN Times). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/idntimes_kemenhut_2025_sementara.html`
  - Quote [saved]: «data tersebut merupakan data sementara (sampai triwulan 3 tahun 2025) yang masih dalam proses finalisasi hingga akhir tahun (termasuk triwulan IV)»
    - English: "those are provisional data (to quarter 3 of 2025), still being finalised to year-end (including quarter 4)".

**The reference level's average, for scale.** Gross natural-forest deforestation averaged 755,500 ha a year from 2006/07 to 2019/20.
- Quote [saved]: «The average deforestation in Indonesia in the period of 2006/2007 to 2019/2020 was 755.5 thousand hectares.»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/frl2_indonesia_2022_wayback.pdf`

**Which months a "year" covers.** Until at least 2016–17 the official year ran July to June (quoted above). The 2025 figure is quoted by calendar quarter ("January to September"), so 2025 is a calendar year. For 2023 and 2024 the saved sources do not say; **unverified**.

**Licence of the official reports.** SOIFO 2024 allows reproduction with attribution:
- Quote [saved]: «The contents and materials in this book may be reproduced and disseminated in a manner that does not change the intended meaning of the contents. Permission to quote material from this book is granted if full attribution is provided.»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/soifo2024_excerpt_rhinorc.pdf` (first 18 pages only; the full SOIFO 2024 was not reachable)

### 1.2 Satellite records

**UMD Global Forest Change (Hansen et al.), shown on Global Forest Watch (now Global Nature Watch)**
- Version 1.13, covering 2001–2025, 30 m. The 2025 year was added in spring 2026: the GFW API's version record is dated 2026-03-18 and marked as the latest.
  - Quote [saved]: «"created_on":"2026-03-18T21:53:40.267714"» and Quote [saved]: «"version":"v1.13","is_latest":true»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_tree_cover_loss_v1.13.json`
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/hansen/gfc_2025_v1.13_download.html`
- Quote [saved]: «Global Forest Change 2000-2025»
- Licence. Quote [saved]: «This work is licensed under a Creative Commons Attribution 4.0 International License.»
- Trend caution. Quote [saved]: «Applying a temporal filter, for example a 3-year moving average, is often useful in discerning trends. However, definitive area estimation should not be made using pixels counts from the forest loss layers.»
- Quote [saved]: «The integrated use of version 1.0 2000-2012 data and updated version 1.13 2011-2025 data should be performed with caution.»
- Quote [saved]: «Improved detection of the clearing of short cycle plantations in sub-tropical and tropical ecozones.»
- GFW's own cautions. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_tree_cover_loss.json` (public dataset metadata, no key needed)
  - Quote [saved]: «As such, “loss” does not equate to deforestation.»
  - Quote [saved]: «the authors evaluated the overall prevalence of false positives (commission errors) in this data at 13%, and the prevalence of false negatives (omission errors) at 12%»
- Access: free tiles on Google Cloud Storage (lossyear for Indonesia about 0.9 GB per the old spec), or GFW's pre-masked tiles (303 MB for Indonesia, used by the old case). Country statistics by API need a free GFW key; **not used here**.
  - Quote [saved]: «lossyear 0.9 GB»
  - Saved: `~/Documents/MyWork/Demo/demo-lab/docs/spec-forest-watch.html`
  - Quote [saved]: «Needs `GFW_API_KEY` in the repo-root `.env` (free, expires yearly).»
  - Saved: `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/README.md`

**UMD primary humid tropical forest 2001 (Turubanova et al. 2018)**
- The mask GFW uses for "primary forest loss". Mapped Indonesian primary forest in 2001: 94.3 million ha (sample-based estimate 96.8 million ha). Mapped loss 2002–2014 under-counted the sample estimate by about 10% (6.8 vs 7.7 million ha).
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/papers/turubanova2018_erl_wayback.pdf`
- Quote [saved]: «Mapped primary forest area 2001 (this study) Map 3 433 857 1 045 960 942 620»
- Quote [saved]: «Sample-based primary forest area 2001 (this study) Sample 3 455 278 1 068 377 968 107»
- Quote [saved]: «Primary forest loss 2002–2014 (this study) Map 163 818 26 089 68 150»
- Quote [saved]: «Sample-based area of primary forest loss 2002–2014 (this study) Sample 191 210 35 696 76 708»
- Quote [saved]: «Indonesia primary forest loss 2000–2012 (Margono et al 2014) Map 60 840»
- Units are km² (the table header says «Units in km2» [saved]). Columns: Brazil, DRC, Indonesia.
- Licence of the map: **not stated.** The provider's page only asks for credit, and GFW's metadata has an empty licence field. The old case recorded it as CC BY 4.0; that record is not supported by either page today.
  - Quote [saved]: «We ask you to credit provided data as follows:»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/hansen/glad_primary_forest_humid_tropics.html`
  - Quote [saved]: «"license":""» (GFW's dataset record, 2026-10-28; the version record `umd_regional_primary_forest_2001_v201901.json` in the same folder has no licence field at all)
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_regional_primary_forest_2001.json`
  - Quote [saved]: «"umd_regional_primary_forest_2001": "CC BY 4.0"» (the old case's record, August 2026)
  - Saved: `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/web/src/data/article.json`

**Indonesia, UMD v1.13, 2001–2025 [case]** (computed by the old case at ≥30% canopy, native 30 m; its 2023 and 2024 figures were within 0.7–0.8% of GFW's published ones)

| Year | Tree cover loss (kha) | Primary forest loss (kha) |
|---|---|---|
| 2001 | 749.7 | 115.2 |
| 2004 | 1,298.5 | 482.5 |
| 2009 | 1,958.5 | 688.5 |
| 2012 | 2,275.9 | 861.3 |
| 2014 | 1,907.4 | 741.8 |
| 2015 | 1,758.5 | 671.3 |
| **2016 (peak)** | **2,438.9** | **935.1** |
| 2017 | 1,309.6 | 375.7 |
| 2018 | 1,227.4 | 342.3 |
| 2019 | 1,185.3 | 326.0 |
| 2020 | 968.2 | 271.9 |
| 2021 | 847.4 | 204.4 |
| 2022 | 891.5 | 231.6 |
| 2023 | 1,405.2 | 294.4 |
| 2024 | 1,128.2 | 260.8 |
| 2025 | 1,169.8 | 297.7 |

- Sums 2001–2025: 33.36 million ha of tree cover loss; 11.22 million ha of primary forest loss [calc]. Mean primary loss: 530,000 ha a year in 2002–2014; 258,000 ha a year in 2021–2025 [calc].
- Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/scale_and_series.py` (output `scale_and_series_out.txt` in the same folder).
- GFW's published anchors, as stored by the old case. Saved (all quotes below): `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/web/src/data/article.json`
  - Quote [saved]: «"gfw_published_primary_loss": { "2023": 292374, "2024": 258812 }»
  - Quote [saved]: «"gfw_published_ha": { "2023": 1395285, "2024": 1120264 }»
- 43% of 2001–2025 tree cover loss fell on land mapped as plantation today (this counts both forest cleared to make plantations and later harvests). The share varied from 65% (2010) to 21% (2016) [case]:
  - Quote [saved]: «**43.3 %** of 33.36 Mha (oil palm 9.51, rubber 2.81, wood fibre 2.12 Mha)»
  - Saved: `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/README.md`

**JRC Tropical Moist Forest (TMF), European Commission**
- Version 2025 (1990–2025), 30 m, Landsat Collection 2. Separates deforestation (a long disturbance, over 900 days, or more than three short ones) from degradation (a temporary disturbance, e.g. logging or fire) and regrowth.
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/jrc_tmf/jrc_TMF_data.html`
  - Quote [saved]: «List of updates integrated in the TMF 2025 products»
  - Quote [saved]: «Country-level statistics 1990-2025»
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/jrc_tmf/jrc_TMF_.html`
  - Quote [saved]: «Deforestation refers to a change in land cover (from forest to non-forested land) when degradation refers to a temporary disturbance in a forest remaining forested»
- Licence, from the dataset metadata. Quote [saved]: «No limitations on use.»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/jrc_tmf/jrc_tmf_metadata_DeforestationYear.txt`
- Caveats, from the FAQ. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/jrc_tmf/jrc_TMF_resources.html`
  - Quote [saved]: «there is uncertainty in the differentiation between deforestation and forest degradation during the past 3 years of analysis»
  - Quote [saved]: «overall accuracy is higher for Africa (94.6%) than for Latin America (91.0%) or Asia (89.0%)»
  - Quote [saved]: «it is recommended to combine any spatial wall to wall map with a sample-based reference dataset»
- Indonesia, from the country statistics CSV (0.66 MB, saved as `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/jrc_tmf/JRC_TMF_EvolutionChanges_1990_2025_vFebruary2026.csv`) [calc], thousand ha:

| Year | Deforestation (total) | of which after degradation | Degradation (total) |
|---|---|---|---|
| 2002 (TMF peak) | 1,684.2 | 276.6 | 1,410.4 |
| 2015 | 1,110.2 | 385.8 | 1,724.0 |
| 2016 | 638.5 | 202.3 | 798.2 |
| 2019 | 435.7 | 203.0 | 645.7 |
| 2020 | 263.0 | 109.6 | 294.4 |
| 2021 | 240.1 | 91.7 | 225.4 |
| 2022 | 238.3 | 74.9 | 257.2 |
| 2023 | 333.3 | 67.3 | 369.2 |
| 2024 | 428.1 | 179.3 | 232.3 |
| 2025 | 565.6 | 348.3 | 263.4 |

  - Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/tmf_indonesia.py`.
  - The 2023–2025 rise is mostly "deforestation after degradation", the category TMF itself says is uncertain in the last three years. Treat 2024–2025 as provisional.

**MapBiomas Indonesia (coordinated by Auriga Nusantara)**
- Collection 4.1: 13 land-cover classes, 1990–2024, 30 m Landsat; statistics by island, province and district (XLSX, 22 MB). Pulpwood plantation is an *agriculture* class, unlike the ministry's forest class.
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/landy_about.html`
  - Quote [saved]: «LANDY is now in Collection 4.0, which includes 13 land cover classes with data coverage up to 2024»
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/landy_statistics.html`
  - Quote [saved]: «Annual land cover 1990-2024 based on island, province and district administrative.»
- Licence: the terms page says CC BY-SA; the FAQ adds a non-commercial wording. openstudy.id is non-commercial, so both are satisfied; share-alike would apply to derived maps.
  - Quote [saved]: «MapBiomas Indonesia products are openly accessible, under the Creative Commons CC-BY-SA license.»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/landy_termsofuse.html`
  - Quote [saved]: «may be accessed freely for non-commercial users or for purposes which are in the public interest»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/landy_faq.html`
- Indonesia [calc]: annual transitions from any forest class (forest formation, mangrove, peat swamp forest) to any non-forest class. This is gross and likely includes short-lived changes, which would explain why it runs higher than other records:
  - 2016: 1,040,500 ha; 2019: 482,000 ha; 2020: 427,500 ha; 2021: 371,600 ha; **2022: 324,900 ha (low)**; 2023: 509,400 ha; 2024: 518,900 ha.
  - Where that forest went, 2024: other natural vegetation 276,800 ha; other agriculture 112,300 ha; other non-vegetated 69,000 ha; pulpwood 24,200 ha; mining 18,200 ha; oil palm 10,300 ha. New plantations are probably first mapped as bare land or other vegetation, so the last year under-counts them (not checked). Drivers are Q3.
  - Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/mapbiomas_island_loss.py` (output `mapbiomas_island_loss_out.csv`); input `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/stats/statistics_lulc_indonesia_col4-1.xlsx`.
- Accuracy figures for Collection 4.1 were not found (the accuracy page, saved as `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/landy_accuracy-assessment.html`, describes Collection 2's assessment without numbers in its text).
- Map downloads: yearly GeoTIFFs on Google Cloud Storage for Collections 2 and 3, per `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/mapbiomas/landy_collectionmap.html`; sizes not checked.

**Auriga Nusantara: Status of Deforestation in Indonesia (STADI), via Simontini**
- Annual natural-forest loss (primary and secondary; timber plantations excluded). Published each year since the 2023 data.
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_insight_2024.html`
  - Quote [saved]: «The deforestation referred to in this study is the loss of natural forest cover, and does not count loss in timber plantations and/or plantation forests.»
- National totals, 2021–2025. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_insight_2025.html`
  - Quote [saved]: «2021 229.982 ha 2022 230.760 ha 2023 257.385 ha 2024 261.574 ha 2025 433.751 ha»
  - Method 2025: GLAD alerts define search areas, then a U-Net model on 10 m Sentinel-2. Quote [saved]: «Monthly deforestation alerts produced by the University of Maryland (usually referred to as GLAD alerts) were compiled.»
  - Quote [saved]: «polygons smaller than one hectare could not be inspected and were consequently excluded from the deforestation area»
  - Quote [saved]: «Results of this accuracy assessment showed the 2025 deforestation data having an accuracy level of 89%»
  - The 2024 method was different: GLAD alerts plus a vegetation-index (NDVI) change on 4.7 m NICFI/Planet imagery. So part of the 66% jump could come from the method change; Auriga does not say how much. See Risks.
  - Quote [saved]: «NDVI was obtained through red band and NIR (near-infrared) extraction on 4.7-meter resolution NICFI/Planet satellite imagery.»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_insight_2024.html`
- Licence. Quote [saved]: «Data in Simontini is open and accessible to the public under a Creative Commons CC-CY-SA license» (sic, presumably CC BY-SA).
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_en_download.html`
- Access: the 2023 and 2024 maps are downloadable (WFS/zip links); the 2025 zip link returned 404 on 2026-10-28. The 2025 presentation (19 MB PPTX) is images only.

**Nusantara Atlas / TheTreeMap (David Gaveau)**
- Primary ("old-growth") forest loss, radar plus optical plus deep learning plus visual checks.
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/nusantara_atlas/na_primary_forest_loss_slows_2024.html`
- Quote [saved]: «In 2024, deforestation of primary forests in Indonesia declined by 14%, with 242,000 hectares lost — down from 279,000 hectares in 2023.»
- Quote [saved]: «integrates radar and optical medium-resolution imagery, deep learning (CNN), and expert visual interpretation»
- No 2025 primary-forest total was found. The site's post index, searched on 2026-10-28, is saved as `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/nusantara_atlas/na_wp_posts_search_deforestation.json`.
- Licence: no open licence found. Use is governed by an end-user agreement per subscription; downloads need an account, which we did not create.
  - Quote [saved]: «how you can use TTMs materials (see your end-user license agreement or EULA of your subscription level)»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/nusantara_atlas/na_privacy_policy_and_terms_of_use.html`

**WALHI** (national environmental NGO), 2025: 283,803 ha. Method not described in the saved article.
- Quote [saved]: «Sepanjang 2025 kami mencatat deforestasi seluas 283.803 hektare. Ini meningkat dari 2024 yang menurut data Kementerian Kehutanan mencapai 217.000 hektare»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kontan_walhi_283803.html`

**Side by side**

| Record | 2024 (ha) | 2025 (ha) | What it counts |
|---|---|---|---|
| Ministry, net | 175,437.75 | not published | forest (incl. pulpwood) to non-forest, minus regrowth and new plantations; MMU 6.25 ha |
| Ministry, gross | 216,200 | 166,450 (January–September, provisional) | forest to non-forest |
| Nusantara Atlas | 242,000 | not found | primary forest |
| UMD primary (GFW) | 258,812 (case: 260,764) | about 296,000 (case: 297,689) | tree cover loss inside 2001 primary forest, 30 m |
| Auriga (STADI) | 261,575 | 433,751 | natural forest, 10 m (2025) |
| WALHI | – | 283,803 | not stated |
| JRC TMF [calc] | 428,100 | 565,600 (provisional) | moist-forest deforestation, incl. after degradation |
| MapBiomas [calc] | 518,900 | not yet | any forest-class to non-forest transition |
| UMD tree cover loss [case] | 1,128,195 | 1,169,827 | all trees over 5 m, incl. plantation harvest |

### 1.3 Why the numbers differ (published explanations)

**Forest versus tree cover, gross versus net, minimum size, which months.** The clearest comparison is GFW's 2018 technical blog. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/explain/gfw_technical_blog_tcl_vs_national.html`
- Quote [saved]: «Includes shrubs, rubber and palm trees in addition to natural forests»
- Quote [saved]: «Rubber and oil palm trees not counted, timber plantations are counted»
- Quote [saved]: «Minimum Mapping Unit: 0.09 ha (30 x 30 m)»
- Quote [saved]: «Minimum Mapping Unit: 6.25 ha (250 x 250 m)»
- Quote [saved]: «MoEF defines one year of data by July of the previous year through June of the stated year»
- Quote [saved]: «As most fires happen late in the calendar year, UMD may not get a clear satellite image to detect the fire until early the following year.»
- For 2017: Quote [saved]: «UMD’s data shows Indonesia had 0.4 million hectares of primary forest loss in 2017.» and Quote [saved]: «The MoEF reported 0.5 million hectares of forest loss in 2017»
- Note: the blog's comparison table labels the ministry's figure "Net (loss – gain)" while its text says the ministry reports gross numbers. The ministry publishes both.

**"Primary forest" means different things.** WRI Indonesia, 2020. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/explain/wri_indonesia_gfw_technical_blog_2019_definitions_wayback.html`
- Quote [saved]: «Meanwhile, MoEF’s definition of 'primary forest' refers to intact natural forests only.»
- Quote [saved]: «In other words, the definition of 'primary forest' by UMD is closer to the term 'natural forest' according to MoEF’s definition.»
- Quote [saved]: «In 2019, GFW data shows that Indonesia experienced primary forest loss of 324 thousand hectares, whereas official data from the Indonesian government recorded a gross deforestation (permanent changes in forest cover without accounting for potential regrowth) of 465 thousand hectares.»

**The 2025 gap (66% versus 14%).** WRI's explanation, via Mongabay. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/mongabay_202604_tropical_loss_falls_2025.html`
- Quote [saved]: «Goldman attributed the difference to methodology, noting that Auriga includes secondary and regenerating forests, while WRI focuses on primary forests. When adjusted for comparable scope, WRI estimated 410,000 hectares (1.01 million acres) of total forest loss.»

**The ministry's explanation, 2026.** Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/idntimes_kemenhut_2025_sementara.html`
- Quote [saved]: «yaitu perubahan permanen kawasan berhutan menjadi tidak berhutan» ("namely the permanent change of forested area to non-forested").

**Our summary of the mechanisms**
1. **Plantations.** UMD tree cover loss counts every pulpwood harvest and oil palm replanting. The ministry counts pulpwood as forest, so harvest is not loss and new pulpwood is a gain in the net figure. MapBiomas and Auriga count pulpwood as non-forest.
2. **Gross versus net.** Net subtracts regrowth and new plantations: 40,800 ha in 2024, 53,900 ha in 2017–18.
3. **Which forest.** UMD's primary mask (94 million ha in 2001) is close to the ministry's natural forest; "primary" in ministry usage is a smaller, intact subset.
4. **Smallest patch.** 0.09 ha (UMD pixel), 0.1 ha (RADD), under 1 ha with rules that change by year (Auriga), 6.25 ha (ministry until 2025). Small clearings are invisible in the official series.
5. **Timing.** July–June versus calendar years; fires late in a year show up in UMD's next year.
6. **Temporary versus permanent.** TMF separates degradation; UMD does not; the ministry only counts permanent change.

### 1.4 The trend: peaks, the fall, and the recent rise (published statements)

**Peaks.** Official: 1996–2000 (3.5 million ha a year) and 2014–15 (1.09 million ha). UMD: 2016 (2.44 million ha of tree cover, 935,000 ha of primary forest) and 2012 (861,000 ha primary) [case]. The 2016 UMD peak likely includes burning and clearing from late 2015 that was only seen in 2016 (the mechanism GFW describes in 1.3). Fire itself is Q4 (separate note).

**The fall after 2016.** WRI, 2018. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/wri_2018_indonesia_dropped_60pct_2017.html`
- Quote [saved]: «a 60 percent drop in tree cover loss in primary forests compared with 2016»
- Quote [saved]: «2017 was a non-El Niño year, which brought wetter conditions and fewer fires compared to past years»

**Recent years.**
- WRI Global Forest Review, 2026 release of the 2025 data. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/wri_gfr_2025_latest_analysis.html`
  - Quote [saved]: «Primary forest loss increased by 14% in Indonesia from 2024 to 2025, but rates remained well below the highs of the mid-2010s.»
  - Quote [saved]: «Mining expansion, particularly for nickel, is also fueling forest loss in Sulawesi and other regions.»
- Mongabay, April 2026. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/mongabay_202604_tropical_loss_falls_2025.html`
  - Quote [saved]: «Indonesia ranked fourth, with 296,000 hectares (730,000 acres) of primary forest loss in 2025 — a 14% increase from the previous year, though still well below levels seen in the mid-2010s.»
- Auriga, 31 March 2026. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/auriga_status_deforestasi_2025_press.html`
  - Quote [saved]: «deforestation in Indonesia surged to a total of 433,751 hectares in 2025, an increase of 66% compared to the 261,575 hectares recorded in 2024.»
- Auriga's own framing of the series. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_insight_2025.html`
  - Quote [saved]: «These policies led to falls in deforestation rates in Indonesia for five consecutive years starting in 2017. However, in 2022, Indonesian deforestation rates began to rise again»
- The minister's December 2025 statement, as reported by Mongabay. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/mongabay_20260401_deforestation_surges_66.html`
  - Quote [saved]: «Gross deforestation in 2025 was on track to at least match 2024 levels, the highest since 2019, Forestry Minister Raja Juli Antoni told lawmakers in December 2025.»
  - The CNBC report of the same hearing (1.1) quotes the minister as saying 2025 was 23% *lower* than 2024, comparing nine months with twelve. Both are quoted; neither is judged here.
- The ministry's 2024 statement: a slight rise, still below the past decade's average (quoted in 1.1). The Jakarta Post reported it as a rise of 54,300 ha. Quote [saved]: «a rise of 54,300 ha from the previous year»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/jakpost_20250325_175000.html`

**What the records agree on**
- All fell sharply after 2016 and reached a low around 2021–2022: official 104,000 ha (2021–22); UMD primary 204,000 ha (2021); TMF 238,000 ha (2022); MapBiomas 325,000 ha (2022).
- Every record with data after 2022 shows more loss in 2023–2025 than in 2021–2022: UMD primary rose by 46% from 2021 to 2025 [calc from case]; official net rose from 104,000 ha (2021–22) to 175,400 ha (2024); TMF, MapBiomas and Auriga also rose.
- The path differs: UMD primary (−11%) and Nusantara Atlas (−14%) dipped in 2024; official, Auriga, TMF and MapBiomas did not.
- They disagree on size: 2025 was +14% (UMD primary) or +66% (Auriga) on 2024.

### 1.5 Saying it intuitively

**Units.** A football pitch for international matches is 100–110 m by 64–75 m, so 0.64–0.83 ha. We use 105 × 68 m = 0.714 ha, inside that range.
- Quote [saved]: «1.4 Dimensions for international matches Length (touchline): minimum 100 m (110 yds) maximum 110 m (120 yds) Length (goal line): minimum 64 m (70 yds) maximum 75 m (80 yds)»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/scale/ifab_law1_field_of_play.html` (IFAB Laws of the Game, Law 1)

**Areas.** Jakarta province: 66,401 ha. Bali: 578,006 ha. From the ministry's 2022 statistics book, Table 1.1, column "Luas Provinsi" (province area).
- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/klhk_buku_statistik_2022_wayback.pdf`
- Quote [saved]: «11 DKI Jakarta 220/Kpts-II/2000 02 Agustus 108.000,00 272,34 108.272,34 44,76 0,00 158,35 0,00 475,45 108.475,45 66.401»
- Quote [saved]: «17 Bali 433/Kpts-II/1999 15 Juni 1999 3.415,00 22.878,59 26.293,59 95.766,06 6.719,26 1.907,10 0,00 127.271,01 130.686,01 578.006»
- Quote [saved]: «Luas Provinsi»
- Other sources give Jakarta 661–662 km² (snippet); the difference does not change any multiple below by more than 0.4%.

**Conversions [calc]** (script `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/scale_and_series.py`; a year has 525,600 minutes)

| Figure | Hectares a minute | Football pitches | Times Jakarta | Times Bali |
|---|---|---|---|---|
| Official net 2024: 175,437.75 ha | 0.33 | one every 2 min 8 s | 2.6 | 0.30 |
| Official gross 2024: 216,216 ha | 0.41 | one every 1 min 44 s | 3.3 | 0.37 |
| UMD primary 2025: 296,000 ha | 0.56 | one every 76 s | 4.5 | 0.51 |
| Auriga 2025: 433,751 ha | 0.83 | about 1.2 a minute | 6.5 | 0.75 |
| UMD tree cover 2025: 1,169,827 ha | 2.23 | about 3 a minute | 17.6 | 2.0 |

**Published uses, checked**
- WRI, tropics 2025: «equivalent to more than 11 football (soccer) fields of forest per minute» [saved]. Check: 4.3 million ha ÷ 525,600 = 8.18 ha a minute = 11.5 pitches of 0.714 ha. **Correct.**
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/wri_gfr_2025_latest_analysis.html`
- WRI Indonesia, tropics 2019: «or the equivalent of losing a football pitch of forest every six seconds for the entire year» [saved]. Check: 3.8 million ha a year gives one 0.714 ha pitch every 5.9 s. **Correct.**
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/explain/wri_indonesia_gfw_technical_blog_2019_definitions_wayback.html`
- An NGO researcher (ICEL), 2021: «Data dari KLHK, deforestasi neto selama kurun waktu dua tahun, 2018-2020 itu sebesar 570.000 hektar, hampir setara luas Jakarta 660.000 hektar.» [saved] ("net deforestation over two years, 2018–2020, was 570,000 ha, almost equal to Jakarta's area of 660,000 ha"). Check: Jakarta is about 66,400 ha; 570,000 ha is **8.6 times Jakarta**. **Wrong by a factor of ten.**
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/mongabayid_20210307_turun.html`
- WALHI, January 2026: «Lonjakan deforestasi tersebut setara dengan hampir empat kali luas wilayah DKI Jakarta.» [saved] ("equal to almost four times the area of Jakarta"). Check: 283,803 ÷ 66,401 = 4.3. **"More than four times" would be right.**
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kontan_walhi_283803.html`
- Mongabay, April 2026: 433,751 ha is «an area more than twice the size of London» [saved]. Check: 2.8 times Greater London if London is 157,200 ha (London's area **not verified** here). Correct as worded.
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/mongabay_20260401_deforestation_surges_66.html`

---

## 2. Q2 · Where is it disappearing now?

### 2.1 Official figures by island

| Island group | 2019–20 (ha) | 2020–21 (ha) [calc] | 2024 (ha) [calc] |
|---|---|---|---|
| Sumatra | 17,900 | 41,668 (36.7%) | 78,031 (44.5%) |
| Kalimantan | 41,500 (35%) | 47,973 (42.3%) | 53,496 (30.5%) |
| Sulawesi | 15,300 | 11,033 (9.7%) | 27,201 (15.5%) |
| Maluku | 10,900 | 2,257 (2.0%) | 2,024 (1.2%) |
| Papua | 8,500 | 5,580 (4.9%) | 10,240 (5.8%) |
| Java, Bali, Nusa Tenggara | 21,334 | 5,023 (4.4%) | 4,446 (2.5%) |
| **East (Sulawesi + Maluku + Papua)** | **34,700 (30%)** | **18,871 (16.6%)** | **39,465 (22.5%)** |
| Total | 115,459 | 113,534 | 175,438 |

- 2019–20: Mongabay Indonesia quoting the ministry. Quote [saved]: «Kalimantan, menempati angka deforestasi tertinggi seluas 41.500 hektar (35%), diikuti Nusa Tenggara (21.300 hektar), Sumatera (17.900 hektar), Sulawesi (15.300 hektar), Maluku (10.900 hektar), Papua (8.500 hektar) dan Jawa (34 hektar).»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/mongabayid_20210307_turun.html`
- 2020–21 and 2024: summed from the province tables of the two statistics books. The sums reproduce the books' totals (113,534.3 ha and 175,437.7 ha). Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/klhk_province_net.py` (output `klhk_province_net_out.txt`).
- Riau had the largest 2024 figure of any province. Quote [saved]: «Riau 2.277,9 2.292,6 7.911,8 11.227,5 1.887,8 4.104,6 29.702,1»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/official/kemenhut_buku_statistik_2024_pembaruan_191125.pdf`
- Papua appears as two provinces in 2020–21 and six in 2024 (the 2022 split). Island totals are comparable; province rows are not.

### 2.2 Auriga by island, 2023–2025

| Island | 2023 | 2024 | 2025 | Change 2024→25 |
|---|---|---|---|---|
| Kalimantan | 124,611 | 129,896 | 158,283 | +22% |
| Sumatra | 33,311 | 91,248 | 144,150 | +58% |
| Papua | 55,981 | 17,341 | 77,678 | +348% |
| Sulawesi | 36,814 | 17,361 | 39,685 | +129% |
| Maluku | 4,034 | 3,537 | 7,527 | +113% |
| Bali and Nusa Tenggara | 2,052 | 1,780 | 4,209 | +136% |
| Java | 582 | 411 | 2,221 | +440% |
| **East share [calc]** | **37.6%** | **14.6%** | **28.8%** | |

- Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/simontini/simontini_insight_2025.html`
- Quote [saved]: «Kalimantan 124.611 129.896 158.283 28.387 22%»
- Quote [saved]: «Sumatera 33.311 91.248 144.150 52.901 58%»
- Quote [saved]: «Papua 55.981 17.341 77.678 60.337 348%»
- Quote [saved]: «Sulawesi 36.814 17.361 39.685 22.324 129%»
- Quote [saved]: «Maluku 4.034 3.537 7.527 3.989 113%»
- Quote [saved]: «Bali & Nusa Tenggara 2.052 1.780 4.209 2.429 136%»
- Quote [saved]: «Jawa 582 411 2.221 1.810 440%»
- Quote [saved]: «Total 257.385 261.575 433.751 172.177 66%»
- Auriga's own summary, from the press release. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/auriga_status_deforestasi_2025_press.html`
  - Quote [saved]: «Kalimantan once again recorded the greatest extent of deforestation, making it the region with the highest deforestation rate for consecutive years since 2013.»
- The east's share swings from 38% to 15% to 29% in three years. One year is not a trend.

### 2.3 MapBiomas by island, 1991–2024 [calc]

Mean gross natural-forest loss a year, thousand ha, and the east's share:

| Period | Sumatra | Kalimantan | Sulawesi | Maluku | Papua | Java | Bali+NT | Indonesia | East share | Papua share |
|---|---|---|---|---|---|---|---|---|---|---|
| 1991–2000 | 630.5 | 530.9 | 63.8 | 20.9 | 37.1 | 82.1 | 9.6 | 1,375.0 | 8.9% | 2.7% |
| 2001–2005 | 503.2 | 361.3 | 69.6 | 22.0 | 29.0 | 52.2 | 6.5 | 1,043.9 | 11.5% | 2.8% |
| 2006–2010 | 450.0 | 393.6 | 43.4 | 12.5 | 33.0 | 24.6 | 3.3 | 960.3 | 9.3% | 3.4% |
| 2011–2015 | 430.6 | 432.4 | 68.0 | 20.2 | 45.5 | 22.1 | 3.5 | 1,022.4 | 13.1% | 4.5% |
| 2016–2020 | 231.4 | 300.5 | 38.5 | 12.2 | 37.6 | 19.2 | 4.3 | 643.6 | 13.7% | 5.8% |
| 2021–2024 | 126.3 | 221.1 | 28.9 | 9.4 | 28.2 | 15.7 | 1.5 | 431.2 | 15.4% | 6.5% |

- Same script and input as in 1.2.
- Reading: Sumatra's loss fell fastest, so the east's *share* rose. The east's *area* fell, from 133,700 ha a year in 2011–2015 to 66,500 ha in 2021–2024.

### 2.4 UMD tree cover loss by province, 2015–2024 [calc from case]

- From the old case's reconciliation rows (`gfw_ha`, GFW's own API figure per province and year, 34 provinces with pre-2022 Papua). Script `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/gfw_province_east_share.py` (output `gfw_province_east_share_out.txt`).
- East share of *tree cover* loss: 24.4% (2015), 14.1% (2016), 18.6% (2019), 12.9% (2021), 14.2% (2023), 10.6% (2024).
- This metric is dominated by plantation harvests in Sumatra and Kalimantan, so it cannot show a shift of *forest* clearing. UMD *primary* loss by province would; it was not computed (see Open questions).

### 2.5 Published statements on an eastward shift

- Papua rose while the other regions fell in 2024 (Nusantara Atlas). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/nusantara_atlas/na_primary_forest_loss_slows_2024.html`
  - Quote [saved]: «the pattern reversed in Indonesian New Guinea (Papua), where deforestation rose by 10%, from 22,500 hectares in 2023 to 25,000 hectares in 2024.»
- Oil palm clearing in Papua doubled in 2025 (TheTreeMap). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/satellite/nusantara_atlas/na_palm_2025_doubles_papua.html`
  - Quote [saved]: «In Papua, palm-oil-driven deforestation doubled, reaching 7,333 ha cleared compared with 3,510 ha in 2024, marking the highest annual level since 2018.»
  - The same post names companies; this note does not repeat them. Drivers are Q3 (causes note).
- Food estate clearing in South Papua, 2025 (WRI via Mongabay). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/mongabay_202604_tropical_loss_falls_2025.html`
  - Quote [saved]: «Forest clearing linked to the government’s food estate program in South Papua accounted for about 10,000 hectares (25,000 acres) of primary forest loss last year»
  - Food estates are Q6 (programs note).
- Nickel mining in Sulawesi (WRI, quoted in 1.4). Mining is Q3.
- Forest Watch Indonesia, via Mongabay. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/trend/mongabay_20260401_deforestation_surges_66.html`
  - Quote [saved]: «“Now that deforestation is shifting eastward, Papua must be seen as a region that needs to be protected,” said Agung Ady Setiyawan of Forest Watch Indonesia.»
- Long view of Indonesian New Guinea (Gaveau et al. 2021, Biological Conservation; abstract saved from the Semantic Scholar API). Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/where/s2_gaveau2021_new_guinea.json`
  - Quote [saved]: «In 2019, 34.29 million hectares (Mha), or 83% of Indonesian New Guinea, supported old-growth forest. Over nineteen years, 2% (0.75 Mha) were cleared»
  - Quote [saved]: «Plantations and roads expanded rapidly after 2011, peaked in 2015/16, and declined thereafter.»
  - Quote [saved]: «A spatial model predicts that an additional 4.5 Mha of forest could be cleared by 2036 if Indonesian New Guinea follows similar relationships to Indonesian Borneo.»

### 2.6 What the records say together

- **Kalimantan and Sumatra still hold most of the loss** in every record and every year we found (Auriga 2025: 70% together; official 2024: 75%; MapBiomas 2021–2024: 80%).
- **The east's share has risen** in MapBiomas (9–13% before 2016, 15% in 2021–2024) and in the official data (16.6% in 2020–21 to 22.5% in 2024). It moves a lot from year to year.
- **The east's area is mixed.** MapBiomas: it halved from 2011–2015 to 2021–2024. Official: it doubled from 2020–21 (18,871 ha) to 2024 (39,465 ha), mostly Sulawesi, but 2019–20 had been 34,700 ha. Auriga: it fell from 2023 to 2024, then jumped in 2025, led by Papua. TheTreeMap: oil palm clearing in Papua doubled in 2025.
- So "clearing has moved east" is, as of October 2026, true as a *share* in the two long records, and true as an *area* jump in 2025 in the records that cover 2025 by island. A sustained rise in hectares is not shown by any long record yet.

---

## 3. Q8 · Can satellites catch clearing as it happens?

### 3.1 The alert systems available for Indonesia

| System | Sensor | Pixel / smallest event | How often | Indonesia coverage | Licence |
|---|---|---|---|---|---|
| RADD (Wageningen University) | Sentinel-1 radar (sees through cloud) | 10 m; 0.1 ha | weekly product; images every 6–12 days | primary humid forest, from January 2020 | CC BY 4.0 |
| GLAD-L (University of Maryland) | Landsat 8/9 optical | 30 m (0.09 ha) | daily product; images every 8 days | all tree cover, 30°N–30°S | CC BY 4.0 |
| GLAD-S2 (University of Maryland) | Sentinel-2 optical | 10 m | daily | **Amazon basin only; not Indonesia** | CC BY 4.0 |
| Integrated alerts (GFW) | the three above combined | 10 m | daily | in Indonesia = GLAD-L + RADD | CC BY 4.0 |
| DIST-ALERT (UMD with NASA OPERA) | Landsat + Sentinel-2 (HLS) optical | 30 m | images every 2–4 days; GFW copy weekly | global, all vegetation; GFW masks to tree cover | CC BY 4.0 (GFW copy) |
| Ministry (Simontana) | Landsat visual interpretation | 6.25 ha, 1 ha from 2026 | every three months | all land | statistics only, no maps published |

Latest versions on the GFW API on 2026-10-28 (from the version lists in the metadata files):
- RADD: Quote [saved]: «v20261018» — Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/wur_radd_alerts.json`
- GLAD-L: Quote [saved]: «v20261027» — Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_glad_landsat_alerts.json`
- Integrated: Quote [saved]: «v20261028» — Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/gfw_integrated_alerts.json`
- DIST-ALERT: Quote [saved]: «v20261024» — Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_glad_dist_alerts.json`

Quotes, from GFW's public dataset metadata:
- RADD. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/wur_radd_alerts.json`
  - Quote [saved]: «Alerts are available for the primary humid tropical forest areas of South America, sub-Saharan Africa and Southeast Asia at 10 m spatial resolution, with coverage from January 2019 to the present for Africa and January 2020 to the present for South America, Central America, and Southeast Asia.»
  - Quote [saved]: «Each disturbance alert is detected from a single observation in the latest image, and then marked as high confidence with subsequent imagery within a maximum 90-day period if the forest disturbance probability is above 97.5%.»
  - Quote [saved]: «The product has a minimum mapping unit of 0.1 ha (equivalent to 10 Sentinel-1 pixels) to minimize false detections.»
  - Quote [saved]: «Satelligence first scaled the system in Indonesia and Malaysia»
- GLAD-L. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_glad_landsat_alerts.json`
  - Quote [saved]: «Alerts are not classified as high confidence until two or more out of four consecutive observations are labelled as tree cover loss.»
  - Quote [saved]: «Alert dates represent the instance of detection, though tree cover loss could have taken place earlier, possibly weeks earlier, due to persistent cloud cover.»
- GLAD-S2. Quote [saved]: «GLAD-S2 alerts are available for primary forests in the Amazon basin from January 1st, 2019, to present, updated daily.»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_glad_sentinel2_alerts.json`
- Integrated. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/gfw_integrated_alerts.json`
  - Quote [saved]: «aggregates deforestation alerts from three alert systems (GLAD-L, GLAD-S2, RADD) into a single, integrated deforestation alert layer»
  - Quote [saved]: «Combined alerts have a higher producer's accuracy (fewer false negatives), but a lower user's accuracy (more false positives)»
- DIST-ALERT. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_glad_dist_alerts.json`
  - Quote [saved]: «Underlying product updated daily, with image revisit time every 2-4 days. Product on GNW updated weekly.»
  - Quote [saved]: «Anomalies of at least a 10% reduction from the minimum become alerts in the original product, and on GNW, a higher threshold of 30% is used»
- Licence strings (each metadata file): Quote [saved]: «[CC by 4.0](https://creativecommons.org/licenses/by/4.0/)»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/wur_radd_alerts.json`

### 3.2 Published accuracy and speed

**RADD, Congo Basin (Reiche et al. 2021, the method's paper; no Indonesia validation was found).** Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/papers/reiche2021_radd_erl.pdf` (open access, CC BY 4.0; Wayback copy because the publisher blocks scripts)
- Quote [saved]: «The user’s and producer’s accuracies of confirmed disturbance alerts were 97.6% and 95.0%, respectively»
- Quote [saved]: «events <0.2 ha, the producer’s accuracy was 83.5%»
- Quote [saved]: «We found 74% of all core pixels being confirmed within 24 days and 95% within 48 d.»
- Quote [saved]: «The percentage of unconfirmed alerts that were eventually confirmed was found to be 62 ± 28%»

**GLAD-L, Peru and Kalimantan (Hansen et al. 2016).** Accuracy was measured in Peru; for Kalimantan the paper compares alert totals with the annual loss map. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/papers/hansen2016_glad_erl.pdf`
- Quote [saved]: «Alerts totaled 74% of the annual mapped Peru forest disturbance and 80% of Kalimantan’s.»
- Peru, all samples. Quote [saved]: «All samples (including boundary pixels) 86.5 ± 2.0 86.1 ± 2.6 87.0 ± 3.0» (user's accuracy) and Quote [saved]: «All samples (including boundary pixels) 67.0 ± 7.4 77.6 ± 16.2 56.4 ± 7.0» (producer's accuracy).

**Sumatra 2021 (Balling et al. 2024, Int. J. Appl. Earth Obs. Geoinf. 132:103994; Wageningen).** The only Indonesian accuracy test of alert-type data we found. Their Sentinel-1 method is RADD's algorithm, run by the authors, not the operational RADD product. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/papers/balling2024_sumatra_jag.pdf`
- Producer's accuracy, Sentinel-1 then ALOS-2 (the PDF breaks the word "Sentinel-1" across lines, so the quote starts mid-word). Quote [saved]: «1 (63.3 ± 9.6 %) compared to ALOS-2 ScanSAR (40.8 ± 6.3 %)»
- Quote [saved]: «2 ScanSAR (UA: 98.6 ± 0.8 %) and Sentinel-1 (UA: 100 ± 0 %).»
- Quote [saved]: «ScanSAR resulted in reduced omission errors (PA: 78.9 ± 11.9 %),»
- Quote [saved]: «rather low producer accuracies (GLAD-L: 15.4 % ± 2.7 %; GFC: 54.3 %»
- Quote [saved]: «ALOS-2 ScanSAR detections showed a delay of up to 17.8 days»
- UA = user's accuracy, PA = producer's accuracy. GFC is UMD's annual tree cover loss map.
- Reading: in Sumatra in 2021, almost nothing these systems flagged was false (user's accuracy 98.6–100%), but they missed much: the optical alerts caught about one disturbance in seven, radar about two in three, radar from two satellites about four in five.

**Integrating alerts (Reiche et al. 2024).** Tested at ten sites in the **Amazon**, not Indonesia. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/papers/reiche2024_integrated_erl.pdf`
- Quote [saved]: «Alert integration resulted in faster detection of new disturbances by days to months, and also shortened the delay to increased confidence.»
- Quote [saved]: «An increased detection rate to an average of 97% when combining alerts»

**DIST-ALERT, global (Pickens et al. 2025, Nature Communications).** Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/papers/pickens2025_distalert_natcomms.html`
- Quote [saved]: «The product has an average lag from satellite imaging to public release of 2–3 days.»
- Quote [saved]: «Of all mapped high loss, 95.5 ± 1.5% had true loss»

### 3.3 Known blind spots

- **Swamp forest false alarms (radar).** Quote [saved]: «False detections may occur in swamp forests due to the high sensitivity of short wavelength C-band radar to moisture variations»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/wur_radd_alerts.json`
- **Large clearings can be slow (radar).** Quote [saved]: «Large-scale patches (e.g., plantation expansion) may take longer to reach a high enough probability to be flagged as alerts.»
  - Saved: same file.
- **Not for trends or areas (every provider).** Quote [saved]: «We do not recommend using deforestation alerts for global or regional trend assessment, nor for area estimates.»
  - Saved: same file.
- **Debris and wet soil hide clearing from radar; clouds hide it from optical (Nusantara Atlas).** Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/na_decoding_deforestation_alerts.html`
  - Quote [saved]: «RADD alerts detect ‘tree loss’ only within a global primary humid tropical forest mask»
  - Quote [saved]: «it is common for one sensor to detect deforestation that the other sensor does not»
  - Quote [saved]: «The detection of more deforestation alerts in one year compared to the previous year may not necessarily indicate an actual increase in deforestation, but rather inherent limitations of detection.»
- **Tidal and seasonal areas (WRI Indonesia's own use of GLAD-L).** Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfoi_deforestation_alert_module_20240909.pdf` (GFOI module on deforestation alerts, WRI/WUR/USGS, September 2024)
  - Quote [saved]: «WRI Indonesia uses GLAD-L alerts to monitor three activities: illegal logging, landscape change, and peatland clearing.»
  - Quote [saved]: «Errors (false positives) are also common in tidal areas and areas with high seasonality.»

### 3.4 Who uses them

- **Palm oil companies funded RADD's development** (2019), through WRI, Wageningen and Satelligence. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/wri_2019_palm_radar_release.html`
  - Quote [saved]: «A coalition of ten major palm oil producers and buyers are collaborating to support and fund the development of a new, publicly available radar-based forest monitoring system known as Radar Alerts for Detecting Deforestation (RADD).»
- **Supply-chain monitoring platforms** combine GLAD and RADD for no-deforestation and EU checks (Nusantara Atlas). Quote [saved]: «the new EU Deforestation Regulation»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/na_decoding_deforestation_alerts.html`
- **NGO field follow-up**: WRI Indonesia's quarterly "Places to Watch" (quoted in 3.3).
- **The government**: its own quarterly Simontana monitoring, with an AI-based early-warning system announced in October 2025 (1.1).
- **EU Deforestation Regulation (EUDR)**: due diligence starts on 30 December 2026 for large and medium operators. Saved (all quotes below): `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/ec_eudr_regulation_page.html`
  - Quote [saved]: «Large and medium operators: 30 December 2026»
  - Quote [saved]: «must be able to prove that the products do not originate from recently deforested land or have contributed to forest degradation»
  - The cut-off date (31 December 2020) is not on the saved page; **unverified** here (programs or causes note).

### 3.5 What the old forest case found (RADD v20260823, 2020-01-01 to 2026-08-19) [case]

Saved (all quotes below): `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/README.md`
- Quote [saved]: «404,287 disturbance events, 763,643 ha, clipped to Indonesia.»
- Quote [saved]: «RADD's detection domain in Indonesia is the UMD 2001 primary-forest mask.»
- Quote [saved]: «The 0.5 ha event floor keeps only 33 % of alerted hectares nationally»
- Quote [saved]: «of 17,062 high-confidence events ≥ 5 ha»
- Quote [saved]: «Radar lead over optical, in-window pairs»

From the record file. Saved (all quotes below): `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/web/src/data/article.json`
- Quote [saved]: «"agree_all_events": 0.5142»
- Quote [saved]: «"gate_share": 0.7861»
- Quote [saved]: «"median": 20.0, "p25": 3.0, "p75": 38.0, "share_radar_first": 0.78»
- Quote [saved]: «"out_of_window_share": 0.41»
- Quote [saved]: «"band": "0.5-1", "events": 197501, "agree": 0.4274»
- Quote [saved]: «"band": "100+", "events": 244, "agree": 0.8689»

Reading:
- GLAD-L confirmed 78.6% of large (≥5 ha) high-confidence radar events within ±60 days, but only 51% of all events. Agreement rose with size, from 43% (0.5–1 ha) to 87% (100 ha and more).
- Where both saw an event within 60 days, radar was first in 78% of cases, by a median of 20 days.
- 41% of matched pairs fell outside the 60-day window, so the two sensors often date the same clearing months apart.
- The old case's own question (an alert near a palm oil mill) is not repeated here. Its finding that 50 km mill catchments cover 42.5% of alertable forest belongs to Q3.
  - Quote [saved]: «Base rate: alertable forest within 50 km of a mill»
  - Saved: `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/README.md`

---

## 4. Datasets

| Dataset | Provider | Version | Years | Resolution | Licence (quote) | Access | Indonesia size |
|---|---|---|---|---|---|---|---|
| Official deforestation statistics | Ministry of Forestry (IPSDH) | annual release; book updated 19 Nov 2025 | 1990–2024 (gaps before 2011); 2025 provisional | MMU 6.25 ha (1 ha from 2026) | SOIFO 2024: «may be reproduced and disseminated» [saved, checked above] | PDFs on `kehutanan.go.id`; older ones via Wayback; no maps | 43 MB statistics book |
| Global Forest Change | UMD GLAD (Hansen) | v1.13 | 2001–2025 | 30 m | «This work is licensed under a Creative Commons Attribution 4.0 International License.» [saved, checked above] | GCS tiles, free; GFW API needs free key | lossyear ≈ 0.9 GB; GFW tcd30 tiles 303 MB (in backup bucket) |
| Primary humid tropical forest 2001 | UMD GLAD (Turubanova) | v201901 | 2001 | 30 m | none stated; credit requested («We ask you to credit provided data as follows:» [saved, checked above]) | GLAD page, Asia GeoTIFF; GFW tiles | 125 MB (GFW tiles, in backup bucket) |
| Tropical Moist Forest | EC JRC | v2025 (stats vFebruary2026) | 1990–2025 | 30 m | «No limitations on use.» [saved, checked above] | free tiles; country CSV | CSV 0.66 MB (saved); tiles not checked |
| MapBiomas Indonesia | MapBiomas Indonesia / Auriga | Collection 4.1 | 1990–2024 | 30 m | «Creative Commons CC-BY-SA license» [saved, checked above] | GEE, GCS GeoTIFF, XLSX statistics | statistics XLSX 22 MB (saved) |
| STADI deforestation | Auriga Nusantara (Simontini) | 2023, 2024, 2025 | 2023–2025 maps; 2001–2025 chart | 10 m (2025) | «Creative Commons CC-CY-SA license» [saved, checked above] | WFS/zip downloads (2025 zip 404 on 2026-10-28) | not checked |
| Nusantara Atlas | TheTreeMap | 2024 annual update | 2001–2024 | radar + optical | EULA by subscription [saved, checked above] | account needed: **stopped** | – |
| RADD alerts | Wageningen University | v20261018 | 2020– (SE Asia) | 10 m, MMU 0.1 ha | «CC by 4.0» [saved, checked above] | GFW API tiles (key), GEE | 703 MB (v20260823, backup bucket) |
| GLAD-L alerts | UMD GLAD | v20261027 | 2015/2018– | 30 m | «CC by 4.0» [saved, checked above] | GFW API tiles (key), GEE | 108 MB (v20260829, backup bucket) |
| Integrated alerts | GFW | v20261028 | 2019/2020– | 10 m | «CC by 4.0» [saved, checked above] | GFW download page, GEE | not checked |
| DIST-ALERT | UMD GLAD / NASA OPERA | v20261024 (GFW) | 2023– | 30 m | «CC by 4.0» (GFW copy) [saved, checked above] | GFW; NASA LP DAAC (Earthdata login, which we have) | not checked |
| Forest Reference Level 2 | Ministry, to UNFCCC | Jan 2022 | 2006–2020 averages | – | not stated | Wayback copy (UNFCCC blocks scripts) | 2.6 MB |

Licence quotes not shown above:
- RADD, GLAD-L, integrated and DIST-ALERT each carry the same licence line in their metadata. Quote [saved]: «[CC by 4.0](https://creativecommons.org/licenses/by/4.0/)»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/alerts/gfw_api/umd_glad_landsat_alerts.json`
- Backup bucket location of the old case's tiles. Quote [saved]: «The data files that were here are in gs://raw-data-open-study/cases/forest-watch/data/ (the backup bucket).»
  - Saved: `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/data/ARCHIVED.txt`
- Sizes of the old case's tiles. Quote [saved]: «Total raw ≈ **1.3 GB** (budget was 8 GB).»
  - Saved: `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/README.md`

---

## 5. Candidate checks (to pre-register)

Pass marks are proposals; the owner decides. Each check names its record and version, so a later data release cannot quietly change the answer.

**Disclosure.** L-1 and L-2 use national series that are printed in this note, so anyone (including the writer) can work out their result now. While writing, it was visible that L-1 would read "rising" (the 2023–2025 mean is about 20% above 2020–2022) and that L-2 would fail (5 of 9 year-to-year steps agree). Both are reported rather than re-tuned. For a blind test, apply the same rules to the next UMD release (2026 data, expected in 2027), shifting the windows by one year. L-3 to L-5 use data not examined here and are blind.

**L-1 · Is primary forest loss rising again? (Q1)**
- Tests: whether the post-peak fall has reversed.
- Data: UMD v1.13 primary forest loss for Indonesia, 2020–2025 (the old case's series, or GFW's published table).
- Rule: compare the mean of 2023–2025 with the mean of 2020–2022 (three-year means, as UMD itself recommends for trends). Call it "rising" if the later mean is at least 15% higher; "falling" if at least 15% lower; otherwise "flat".
- Why 15%: UMD warns of year-to-year inconsistencies, and the records disagree (14% vs 66%) on a single year. Three-year means damp the noise; 15% is about one typical year-to-year swing in 2017–2022 (mean absolute change about 14% [calc from case]). A stricter variant also requires the same direction in JRC TMF deforestation, with 2024–2025 flagged provisional.

**L-2 · Do the official and satellite records move together? (Q1)**
- Tests: whether the official series tells the same story, year by year, as an independent satellite record, despite different definitions.
- Data: official net deforestation and UMD primary forest loss, 2015–2024. Alignment fixed now: the official period ending in year t is paired with UMD year t; "2023" is paired with UMD 2023.
- Rule: count the year-to-year changes with the same sign (9 steps). Pass if at least 7 of 9 agree (chance of 7 or more by coin-flipping: 9%).
- Why: the levels differ by definition, but if both measure clearing, their ups and downs should mostly match. A fail points at timing (July–June years, late-year fires seen the next year) or at a method change (the 2019–20 base map) rather than at either record being wrong.

**L-3 · Has clearing moved east? (Q2)**
- Tests: whether Sulawesi, Maluku and Papua take a larger share of forest loss now than before.
- Data: UMD v1.13 primary forest loss by province (pre-2022 boundaries), computed from the archived tiles in the backup bucket. Use this record because the MapBiomas, Auriga and official shares were already seen while writing this note.
- Rule: east share of 2021–2025 versus 2011–2015. Pass ("moved east") if the share rose by at least 5 percentage points AND the east's hectares did not fall by more than a quarter.
- Why: a share can rise only because the west fell (MapBiomas shows exactly that); the second condition stops a falling west from being read as a rising east. 5 points is about a third more than MapBiomas's earlier east share.

**L-4 · Do alerts catch the year's clearing? (Q8, recall)**
- Tests: what share of the hectares that UMD's annual map records as primary forest loss in 2025 had a RADD alert (any confidence) dated in 2025 or up to 90 days after.
- Data: RADD (latest version, frozen at the run date) and UMD v1.13 lossyear 2025, both restricted to RADD's own forest domain (the 2001 primary mask minus 2001–2018 loss and mangroves, per its metadata); whole Indonesia, 30 m grid.
- Rule: pass if at least 75%.
- Why: GLAD-L captured 80% of Kalimantan's annual loss in 2014; a radar system that sees through cloud should not do worse. The two products use different satellites, so this is not circular.

**L-5 · Are the alerts right? (Q8, precision)**
- Tests: what share of 2025 high-confidence RADD alert area later appears as UMD 2025 or 2026 tree cover loss.
- Data: RADD high-confidence 2025 alerts; UMD lossyear 2025 and, when released, 2026.
- Rule: pass if at least 85%. Report swamp and peat forest separately (known false-alarm zones).
- Why: RADD reported 97.6% user's accuracy in the Congo; 85% leaves room for partial clearing and edge pixels, which an annual map may not count.

---

## 6. Risks and sensitivities

1. **Method changes inside every series.**
   - Official: MMU falls from 6.25 ha to 1 ha in January 2026, so 2026 will look higher for method reasons alone. The 2019–20 figure (−75%) coincided with a new base map.
   - UMD: 2001–2010 not reprocessed like 2011–2025; better detection of short-cycle plantations since.
   - Auriga: different method in 2024 (NICFI/Planet NDVI) and 2025 (U-Net on Sentinel-2); NICFI's Planet basemaps may have ended, which is likely why (**unverified**).
   - TMF: the last three years are reclassified each release.
2. **The official 2019–20 drop is larger than any satellite record's.** Official net fell 75% (462,400 to 115,459 ha). UMD primary fell 17% (2019 to 2020), TMF 40%, MapBiomas 11% [case/calc]. Periods differ (July–June against calendar years), and the base map changed. Any page sentence about "the 2020 low" should name the record.
3. **Nine months against twelve.** The minister's "23% lower in 2025" compares January–September 2025 with all of 2024. The final 2025 figure may differ.
4. **Plantations and fire in UMD tree cover loss.** Using tree cover loss for "deforestation" overstates it several-fold in Indonesia; using it for the east-west comparison hides the eastward shift.
5. **Which "primary forest".** UMD's mask and the ministry's "primary" class are not the same thing; say "old-growth or natural forest" in plain copy and define it once.
6. **Licences.**
   - UMD primary forest mask: no licence stated now; the old case recorded CC BY 4.0. Check with GLAD or GFW before redistributing the mask itself (showing derived numbers with credit is likely fine).
   - MapBiomas and Simontini: share-alike; derived maps must keep the licence.
   - Nusantara Atlas: not open; numbers can be quoted with attribution, data cannot be redistributed.
7. **Sensitive wording.**
   - Government statements are quoted and attributed, not judged.
   - Several sources name companies (Auriga, TheTreeMap); this note does not, and the page should not unless the owner decides otherwise.
   - Food estates (Q6) and nickel (Q3) are politically sensitive; attribute every number.
8. **Pre-registration contamination.** The MapBiomas, official and Auriga island shares, and the UMD national series, were all seen while writing this note. L-1 and L-2 are therefore confirmations, not blind tests (see the disclosure in section 5); L-3 uses a record not examined here.
9. **Unreachable government hosts.** The old `menlhk.go.id` family did not resolve from here; the Simontana portal did not resolve either. Older official documents came from the Wayback Machine.
10. **Old case's raw data are archived, not on the laptop.** L-3 to L-5 need the tiles from `gs://raw-data-open-study/cases/forest-watch/data/` (about 1.3 GB) and a newer RADD version: run on the research VM, not the laptop.

---

## 7. Open questions

1. **Official 2022–23 and 2023 documents.** Is 121,100 ha net for "2023" or for "2022–23"? Gross and regrowth for that year? Find the March 2024 press release or the 2023 statistics book (not found on `kehutanan.go.id` or the Wayback index).
2. **Official calendar.** Do the 2023 and 2024 figures cover January–December or July–June? 2025 is clearly calendar quarters.
3. **Final official 2025 figure.** Expected around March 2026 by past practice; not found as of 2026-10-28.
4. **Map scale.** Confirm the 1:250,000 scale of the national land-cover map in an official document (SNI 8033:2014, or SOIFO 2024 chapter 3).
5. **UMD primary forest loss by province, 2001–2025.** Needed for L-3. Compute from the archived tiles, or ask whether the GFW key (free) may be used.
6. **Nusantara Atlas 2025 primary-forest total.** Not published as of 2026-10-28.
7. **MapBiomas Collection 4.1 accuracy.** Not found in the page text.
8. **RADD in Indonesia.** A published validation of the operational RADD product in Indonesia or Borneo (not the method) was not found. Wageningen or Satelligence may have one.
9. **UMD primary forest licence.** Ask GLAD (glad@umd.edu) or GFW which licence covers `umd_regional_primary_forest_2001`.
10. **Auriga 2025 map.** The STADI-2025 zip returned 404; check later for the digital map.
11. **Keeping the saved copies.** The scratch folder is temporary. Copy `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/` (126 MB) to the backup bucket if the quote check must run again.

---

## 8. Sources

| # | Source | Publisher, date | URL | Saved as |
|---|---|---|---|---|
| 1 | Buku Statistik Kementerian Kehutanan 2024 (updated) | Kemenhut, 19 Nov 2025 | https://www.kehutanan.go.id/s/uploads/Buku_Statistik_2024_Pembaruan_191125_1_cb68f4d25d.pdf | official/kemenhut_buku_statistik_2024_pembaruan_191125.pdf |
| 2 | Statistik KLHK 2022 | KLHK, 2023 | menlhk.go.id/cadmin/uploads/Buku_Statistik_2022_01_09_23_bd7b07b9fb.pdf (Wayback 2025-04-14) | official/klhk_buku_statistik_2022_wayback.pdf |
| 3 | Hutan dan Deforestasi Indonesia Tahun 2024 (SP.031) | Kemenhut, 20 Mar 2025 | https://www.kehutanan.go.id/news/article-10 | official/kemenhut_news_article10_hutan_deforestasi_2024.html |
| 4 | Pemantauan hutan untuk early warning system (SP.251) | Kemenhut, 25 Oct 2025 | https://www.kehutanan.go.id/news/kementerian-kehutanan-perkuat-pemantauan-hutan-untuk-early-warning-system-pencegahan-deforestasi | official/kemenhut_news_ews_pemantauan.html |
| 5 | The State of Indonesia's Forests 2022 | KLHK, Sep 2022 | phl.menlhk.go.id/media/publikasi/1664941652-Digital_SoIFO 2022_09.25.22.pdf (Wayback 2023-06-24) | official/soifo2022_klhk_wayback.pdf |
| 6 | The State of Indonesia's Forests 2024 (pp. 1–18) | KLHK, Jul 2024 | https://rhinoresourcecenter.com/wp-content/uploads/2025/10/2024-Indonesia-State-Forest-p018-AA-REF.pdf | official/soifo2024_excerpt_rhinorc.pdf |
| 7 | Second Forest Reference Level | Government of Indonesia, Jan 2022 | redd.unfccc.int/files/2nd_frl_indonesia_final_submit.pdf (Wayback 2026-08-29) | official/frl2_indonesia_2022_wayback.pdf |
| 8 | Current situation of Indonesia's tropical forests | Forestry Attaché, JICA seminar, May 2024 | https://www.jica.go.jp/information/seminar/2024/__icsFiles/afieldfile/2024/06/03/1540460_06.pdf | official/jica_2024_klhk_slides.pdf |
| 9 | Kemenhut sebut tren deforestasi masih turun… | Koran Jakarta, 24 Mar 2025 | https://koran-jakarta.com/2025-03-24/kemenhut-sebut-tren-deforestasi-masih-turun-dibandingkan-rata-rata-sedekade | official/koranjakarta_20250324_tren_sedekade.html |
| 10 | KLHK: laju deforestasi 2021-2022 turun 8,4% | Kontan, 26 Jun 2023 | https://nasional.kontan.co.id/news/klhk-laju-deforestasi-indonesia-tahun-2021-2022-turun-84 | official/kontan_20230626_2021_2022_turun84.html |
| 11 | Angka deforestasi Indonesia turun | Mongabay Indonesia, 7 Mar 2021 | https://mongabay.co.id/2021/03/07/angka-deforestasi-indonesia-turun/ | official/mongabayid_20210307_turun.html |
| 12 | Deforestasi Indonesia 2017 turun, definisi masih perdebatan | Mongabay Indonesia, 29 Jan 2018 | https://mongabay.co.id/2018/01/29/deforestasi-indonesia-2017-turun-definisi-masih-perdebatan/ | official/mongabayid_20180129_deforestasi_2017.html |
| 13 | Indonesia kehilangan tutupan hutan 462.400 ha | Suara Surabaya (from Antara), 23 Apr 2020 | https://www.suarasurabaya.net/?p=389465 | official/suarasurabaya_389465.html |
| 14 | Menhut buka data deforestasi | CNBC Indonesia, 6 Dec 2025 | https://www.cnbcindonesia.com/research/20251206032341-128-691644/menhut-raja-juli-buka-data-deforestasi-hutan-ri-faktanya-makin-parah | official/cnbc_20251206_menhut_data_deforestasi.html |
| 15 | 166.450 hektare hutan lenyap pada 2025 | NU Online, Jan 2026 | https://nu.or.id/nasional/166-450-hektare-hutan-lenyap-pada-2025-penanaman-sawit-menjamur-di-kawasan-hutan-konservasi-0KS4p | official/nuonline_166450_2025.html |
| 16 | Kemenhut: data deforestasi 2025 masih sementara | IDN Times, 1 Apr 2026 | https://www.idntimes.com/news/indonesia/ada-kajian-66-persen-hutan-hilang-kemenhut-data-deforestasi-2025-masih-sementara-00-sbfjr-lg3v72 | official/idntimes_kemenhut_2025_sementara.html |
| 17 | Deforestasi 2025 tembus 283.803 ha (WALHI) | Kontan, 30 Jan 2026 | https://industri.kontan.co.id/news/deforestasi-2025-tembus-283803-hektare-walhi-soroti-arah-pembangunan-era-prabowo | official/kontan_walhi_283803.html |
| 18 | Deforestation climbed to 175,000 ha in 2024 | The Jakarta Post, 25 Mar 2025 | https://www.thejakartapost.com/indonesia/2025/03/25/deforestation-climbed-to-175000-ha-in-2024-ministry-admits | official/jakpost_20250325_175000.html |
| 19 | Global Forest Change 2000–2025 v1.13 | UMD GLAD | https://storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/download.html | satellite/hansen/gfc_2025_v1.13_download.html |
| 20 | Primary humid tropical forests | UMD GLAD | https://glad.umd.edu/dataset/primary-forest-humid-tropics | satellite/hansen/glad_primary_forest_humid_tropics.html |
| 21 | Turubanova et al. 2018, Environ. Res. Lett. 13:074028 | IOP | https://doi.org/10.1088/1748-9326/aacd1c (Wayback PDF) | satellite/papers/turubanova2018_erl_wayback.pdf |
| 22 | GFW dataset metadata (7 datasets) | GFW Data API | https://data-api.globalforestwatch.org/dataset/{id} | alerts/gfw_api/*.json |
| 23 | TMF data access, home, resources, metadata, country CSV | EC JRC | https://forobs.jrc.ec.europa.eu/TMF/data | satellite/jrc_tmf/ |
| 24 | MapBiomas Indonesia pages and Collection 4.1 statistics | MapBiomas Indonesia | https://landy.mapbiomas.id/en/statistics | satellite/mapbiomas/ |
| 25 | Simontini: STADI 2024, STADI 2025, downloads | Auriga Nusantara | https://simontini.id/en/download | satellite/simontini/ |
| 26 | Status of deforestation 2025 (press release) | Auriga Nusantara, 31 Mar 2026 | https://auriga.or.id/press_release/detail/65/status-deforestasi-indonesia-2025 | trend/auriga_status_deforestasi_2025_press.html |
| 27 | Indonesia's primary forest loss slows in 2024 | Nusantara Atlas, 30 Jun 2025 | https://nusantara-atlas.org/indonesias-primary-forest-loss-slows-in-2024/ | satellite/nusantara_atlas/na_primary_forest_loss_slows_2024.html |
| 28 | Palm-oil-driven deforestation stable in 2025 but doubles in Papua | TheTreeMap, 1 Mar 2026 | https://nusantara-atlas.org/palm-oil-driven-deforestation-stable-in-indonesia-in-2025-but-doubles-in-papua/ | satellite/nusantara_atlas/na_palm_2025_doubles_papua.html |
| 29 | Privacy policy and terms of use | Nusantara Atlas | https://nusantara-atlas.org/privacy-policy-and-terms-of-use/ | satellite/nusantara_atlas/na_privacy_policy_and_terms_of_use.html |
| 30 | Tropical rainforest loss slowed in 2025 | WRI Global Forest Review, 2026 | https://gfr.wri.org/latest-analysis-deforestation-trends | trend/wri_gfr_2025_latest_analysis.html |
| 31 | Tropical forest loss falls in 2025 | Mongabay, Apr 2026 | https://news.mongabay.com/2026/04/tropical-forest-loss-falls-in-2025-but-world-still-off-track-on-deforestation-goals/ | trend/mongabay_202604_tropical_loss_falls_2025.html |
| 32 | Indonesia's deforestation surges 66% in 2025 | Mongabay, 3 Apr 2026 | https://news.mongabay.com/2026/04/indonesias-deforestation-surges-66-in-2025-reversing-years-of-decline/ | trend/mongabay_20260401_deforestation_surges_66.html |
| 33 | Indonesia's deforestation dropped 60 percent in 2017 | WRI, 2018 | https://www.wri.org/insights/indonesias-deforestation-dropped-60-percent-2017-theres-more-do | trend/wri_2018_indonesia_dropped_60pct_2017.html |
| 34 | Technical blog: tree cover loss and national deforestation data explained | GFW, 2 Oct 2018 | https://www.globalforestwatch.org/blog/data-and-tools/technical-blog-indonesia-tree-cover-loss-and-national-deforestation-data-explained/ | explain/gfw_technical_blog_tcl_vs_national.html |
| 35 | Definition and methodology of 2019 forest loss data in Indonesia | WRI Indonesia, 26 Jun 2020 | wri-indonesia.org/en/insights/global-forest-watch-technical-blog-definition-and-methodology-2019-forest-loss-data (Wayback 2025-06-23) | explain/wri_indonesia_gfw_technical_blog_2019_definitions_wayback.html |
| 36 | Riset Auriga ungkap lonjakan deforestasi 2025 | Mongabay Indonesia, 10 Apr 2026 | https://mongabay.co.id/2026/04/10/riset-auriga-ungkap-lonjakan-deforestasi-2025/ | where/mongabayid_20260410_riset_auriga_2025.html |
| 37 | Gaveau et al. 2021, Biological Conservation 261:109225 (abstract) | Semantic Scholar API | https://doi.org/10.1016/j.biocon.2021.109225 | where/s2_gaveau2021_new_guinea.json |
| 38 | Reiche et al. 2021, Environ. Res. Lett. 16:024005 | IOP | https://doi.org/10.1088/1748-9326/abd0a8 (Wayback PDF) | alerts/papers/reiche2021_radd_erl.pdf |
| 39 | Hansen et al. 2016, Environ. Res. Lett. 11:034008 | IOP | https://doi.org/10.1088/1748-9326/11/3/034008 (Wayback PDF) | alerts/papers/hansen2016_glad_erl.pdf |
| 40 | Reiche et al. 2024, Environ. Res. Lett. 19:054011 | IOP | https://doi.org/10.1088/1748-9326/ad2d82 (Wayback PDF) | alerts/papers/reiche2024_integrated_erl.pdf |
| 41 | Balling et al. 2024, Int. J. Appl. Earth Obs. Geoinf. 132:103994 | Elsevier (WUR repository copy) | https://edepot.wur.nl/662576 | alerts/papers/balling2024_sumatra_jag.pdf |
| 42 | Pickens et al. 2025, Nature Communications 16:8948 | Nature | https://www.nature.com/articles/s41467-025-64014-9 | alerts/papers/pickens2025_distalert_natcomms.html |
| 43 | GFOI Module: Deforestation Alerts | GFOI, 9 Sep 2024 | https://www.reddcompass.org/mgd/resources/GFOI-DeforestationAlertModule-20240909.pdf | alerts/gfoi_deforestation_alert_module_20240909.pdf |
| 44 | Decoding deforestation alerts in Nusantara Atlas | TheTreeMap, 17 May 2023 | https://nusantara-atlas.org/decoding-deforestation-alerts-in-nusantara-atlas/ | alerts/na_decoding_deforestation_alerts.html |
| 45 | Palm oil industry to jointly develop radar monitoring | WRI, 31 Oct 2019 | https://www.wri.org/news/release-palm-oil-industry-jointly-develop-radar-monitoring-technology-detect-deforestation | alerts/wri_2019_palm_radar_release.html |
| 46 | Regulation on deforestation-free products | European Commission | https://environment.ec.europa.eu/topics/forests/deforestation/regulation-deforestation-free-products_en | alerts/ec_eudr_regulation_page.html |
| 47 | Laws of the Game, Law 1: the field of play | IFAB | https://www.theifab.com/laws/latest/the-field-of-play/ | scale/ifab_law1_field_of_play.html |
| 48 | Old forest case: README, record file, archive note | this repo | `cases/forest-watch/README.md`, `cases/forest-watch/web/src/data/article.json`, `cases/forest-watch/data/ARCHIVED.txt` | (in repo) |

"Saved as" paths are relative to `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/loss/`.

## Quote check

Result of `python3 -I /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/scripts-loss/check_quotes.py` on this file, 2026-10-28: **205 of 205 [saved] quotes found in their saved copies** (0 missing). The 11 licence quotes repeated in the datasets table are tagged "[saved, checked above]" and are not counted twice.
