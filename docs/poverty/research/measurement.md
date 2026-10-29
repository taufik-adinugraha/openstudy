# How poverty is counted: measurement research for the poverty revamp

Track: measurement. Questions 1 (8% or 60%?), 2 (what the line buys) and 4 (is poverty falling, and how fast?).
Compiled 29 October 2026 for the rebuild of `cases/poverty-map` (/poverty/).

**Latest data in this report.** BPS: March 2026 round, released 5 August 2026. BPS regency data: March 2025 round, released 28 November 2025. World Bank: Poverty and Inequality Platform release 20260922 (22 September 2026), Macro Poverty Outlook of October 2026, and the BPS–World Bank joint statement of 10 September 2026.

**How to read the quotes.** Text between guillemets is verbatim. The tag after it says how it was checked:
- [V]: copied from a copy saved in the scratch folder and confirmed by `scripts/check_quotes.py`. The script lower-cases both texts, keeps only letters and digits, and drops the bps.go.id watermark fragments that pdftotext mixes into BPS PDFs.
- [F]: read through a fetch summary, or read by eye from a saved page image.
- [S]: words from a search-engine snippet; not verified.
- [T]: a headline only.

The key in brackets, such as (BRS26M), names the source in section 6. Indonesian quotes are followed by an English gloss in plain text; the gloss is ours. **No figure in this report was computed by us.** Every number is a published figure or the output of a shape probe (section 5).

Scratch folder: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/measurement/`. Saved sources are in `sources/`, extracted text in `text/`, API probe outputs in `probes/`, and scripts in `scripts/`.

---

## 0. The answers first

1. **8% and 64% are both right, because they answer different questions with the same survey.**
   - BPS counts people whose spending is below the cost of a basic Indonesian basket: 8.07% in March 2026.
   - The World Bank counts people below the line typical of upper-middle-income countries: 64.1% in 2025, at US$8.30 a day (2021 PPP).
   - Both use Susenas. The two institutions said so together on 10 September 2026, in a joint statement. They say the gap is «mainly about the poverty line, not worsening living conditions» [V] (BPSJS26en).
   - BPS's line is «about US$3.60 per day» [V] (BPSJS26en). That sits between the World Bank's $3.00 and $4.20 lines, far below $8.30.
2. **The "60%" in circulation is an older, different measure.** It is the World Bank's 2024 rate at US$6.85 a day in 2017 PPP (60.3%), from April 2025. The June 2025 switch to 2021 PPP gave 68.3% for 2024 at $8.30. A later vintage gives 68.1% for the same year. The 2025 survey gives 64.1%.
3. **The line buys a basic diet plus a small allowance for housing, clothing, schooling and health.**
   - In March 2026 the line was Rp669,235 per person per month: Rp499,886 for food (74.70%) and Rp169,349 for non-food.
   - For the average poor household of 4.62 people, it was Rp3,091,866 a month.
   - The food part is the cost of 2,100 kcal a day, priced from what a reference group of near-poor households actually eats. Rice is the largest item (20.52% of the urban line, 24.60% of the rural line), and filter clove cigarettes the second (10.83% and 10.18%).
   - The non-food part rests on expenditure ratios from a 2004 survey.
4. **The official series runs from 1976, but it changes method several times.**
   - Breaks: the 1998 "new standard" (1996 is published both ways), February/December/March reference months before 2011, March and September rounds since 2011, and no September round in 2023.
   - February fieldwork replaced March in 2025 and 2026 because of Ramadan.
   - A peer-reviewed review finds that national and provincial figures share one method only since 2007.
   - The World Bank's own platform splits Indonesia's series into seven comparable spells; the latest runs 2015–2025.
5. **A method change is pending.** BPS has said since mid-2025 that it is revising the line. On 8 September 2026 it said the formula, parameters and timing «have not been finalized» [V] (TEMPO260908). Options under study include a 2024 base year and 57 food commodities instead of 52. The March 2026 release still uses the old method.
6. **Regency figures are not independent yearly measurements.** BPS sets each regency's line by carrying last year's regency line forward with inflation and a provincial elasticity. It then anchors a provisional regency rate to the province's change. Regency rates cannot be split into urban and rural.
7. **Licences allow the work.**
   - BPS content: free to use, including commercially, with citation.
   - BPS WebAPI: free; commercial use needs approval. Every page that uses API data must display «"Layanan ini menggunakan API Badan Pusat Statistik (BPS)."» [V] (BPSAPITOU) ("This service uses the BPS API").
   - World Bank PIP: CC BY 4.0.
   - The 2023 World Bank poverty assessment: non-commercial reproduction with attribution.

---

## 1. What is known

### 1.1 How BPS counts the poor (questions 1 and 2)

**The approach.**
- «Untuk mengukur kemiskinan, BPS menggunakan konsep kemampuan memenuhi kebutuhan dasar (basic needs approach).» [V] (BRS26M). (To measure poverty, BPS uses the concept of the ability to meet basic needs.)
- «Penduduk miskin adalah penduduk yang memiliki rata-rata pengeluaran per kapita per bulan di bawah Garis Kemiskinan.» [V] (BRS26M). (The poor are people whose average monthly spending per person is below the poverty line.)
- So the welfare measure is household spending divided by household size: «Pengeluaran per kapita adalah pengeluaran rumah tangga dibagi dengan banyaknya anggota rumah tangga.» [V] (KABKOTA25). The unit counted is the person.

**The food line.**
- «Garis Kemiskinan Makanan (GKM) merupakan nilai pengeluaran kebutuhan minimum makanan yang disetarakan dengan 2100 kkalori per kapita per hari. Paket komoditas kebutuhan dasar makanan diwakili oleh 52 jenis komoditas» [V] (BRS26M). (The food line is the minimum food spending equal to 2,100 kcal per person per day; the basket is 52 commodities.)
- It is priced from a reference group, not from a nutritionist's diet: «Tahap pertama adalah menentukan penduduk referensi, yaitu 20 persen penduduk yang berada di atas garis kemiskinan sementara. Garis kemiskinan sementara adalah Garis Kemiskinan periode sebelumnya yang di-inflate dengan inflasi umum Indeks Harga Konsumen (IHK).» [V] (MAKRO25).
  - Gloss: first, take the 20% of people just above a provisional line, which is the previous line raised by CPI inflation.
  - BPS then prices a calorie from that group's spending: «Penyetaraan nilai pengeluaran kebutuhan minimum makanan dilakukan dengan menghitung harga rata-rata kalori dari ke-52 komoditi tersebut.» [V] (MAKRO25). The average price per calorie is multiplied by 2,100 (MAKRO25, section 2.4).

**The non-food line.**
- «Garis Kemiskinan Bukan Makanan (GKBM) adalah kebutuhan minimum untuk perumahan, sandang, pendidikan, dan kesehatan. Paket komoditas kebutuhan dasar bukan makanan diwakili oleh 51 jenis komoditas di perkotaan dan 47 jenis komoditas di perdesaan.» [V] (BRS26M). (Minimum needs for housing, clothing, education and health; 51 items in urban areas, 47 in rural areas.)
- The minimum for each item comes from a fixed ratio: «Rasio tersebut dihitung dari hasil SPKKD 2004» [V] (MAKRO25). (The ratio is computed from the 2004 Basic Needs Commodity Package Survey.)

**Where lines are set.**
- «Penghitungan garis kemiskinan dilakukan secara terpisah untuk masing-masing provinsi daerah perkotaan dan perdesaan.» [V] (MAKRO25). (Lines are computed separately for the urban and rural parts of each province.)
- The joint statement counts «75 urban and rural areas in every province» [V] (BPSJS26en). That is 38 provinces times two, less rural Jakarta.
- The World Bank's October 2024 brief described the same system with 67 lines, the count before the four new Papua provinces. It said: «The national poverty line is calculated as the population weighted average of the 67 local poverty lines.» [V] (WBPEB24).
- The national count is a sum: «Penduduk miskin untuk level nasional merupakan jumlah dari penduduk miskin provinsi» [V] (MAKRO25). (The national number of poor is the sum of the provincial numbers.)

**The household line is a presentation of the per-person line.**
- «Garis Kemiskinan per rumah tangga dihitung dari Garis Kemiskinan per kapita dikalikan dengan rata-rata banyaknya anggota rumah tangga pada rumah tangga miskin.» [V] (BRS26M). (Household line = per-person line × average size of poor households.)
- BPS's May 2025 explainer frames this differently: «Unlike the World Bank’s per capita approach, BPS measures poverty at the household level, acknowledging that expenditures and consumption typically occur collectively within families.» [V] (BPS702en).
- The page should report both statements as BPS made them. The status test in BPS's own definition is per person.

**The three indicators.** BPS uses the Foster–Greer–Thorbecke family. P0 is the share below the line. P1, the depth index, is «ukuran rata-rata kesenjangan pengeluaran masing-masing penduduk miskin terhadap garis kemiskinan» [V] (MAKRO25): the average gap between each poor person's spending and the line. P2, the severity index, «memberikan gambaran mengenai penyebaran pengeluaran diantara penduduk miskin» [V] (MAKRO25): it describes the spread of spending among the poor.

**The survey.**
- «Susenas is conducted twice a year. In 2024, the March survey covered 345,000 households across the country, while the September survey sampled 76,310 households.» [V] (BPS702en).
- For March 2025, detikFinance reported, after BPS's press conference: «Jumlah sampel sebanyak 345 ribu rumah tangga yang tersebar di 38 provinsi dan 514 kabupaten/kota.» [V] (DETIK250725). Fieldwork was in February.
- Fieldwork month. «Adapun pendataan Susenas Maret 2026 dilakukan pada Februari 2026. Hal ini dikarenakan bulan Maret 2026 bertepatan dengan bulan Ramadhan dan Hari Raya Idul Fitri yang dapat memengaruhi pola konsumsi rumah tangga.» [V] (BRS26M). (The "March 2026" round was collected in February 2026, because March fell in Ramadan and Eid.) The March 2025 round was also collected in February: «Pendataan Susenas Maret 2025 dilakukan pada Februari 2025.» [V] (BRS25M).
- One round is missing. «Pada tahun 2023, tidak dilakukan Survei Sosial Ekonomi Nasional September» [V] (BPSVARS). (No September Susenas was run in 2023.)
- Population weights are old. «penimbang data Susenas (weight) yang digunakan pada tahun 2025 merupakan penimbang proyeksi penduduk hasil Survei Penduduk Antar Sensus (SUPAS) 2015» [V] (MAKRO25). (The 2025 weights are population projections from the 2015 intercensal survey.)
- Sampling error is published for provinces, in an appendix titled «Sampling Error Persentase Penduduk Miskin di Wilayah Perkotaan + Perdesaan Menurut Provinsi, Maret 2025» [V] (MAKRO25), with relative standard errors and confidence intervals. None of the 23 WebAPI variables in the poverty subject carries them.

**How regency lines and rates are made.** This is different from provinces, and it matters for every regency series.
- BPS gives two reasons: «Keterbatasan jumlah sampel untuk populasi referensi di level kabupaten/kota.» [V] (KABKOTA25) and «Estimasi di tingkat kabupaten/kota tidak dapat dibedakan berdasarkan perkotaan dan perdesaan.» [V] (KABKOTA25). (Too few reference households per regency; regency estimates cannot be split urban/rural.)
- Step 1: a provisional regency line. Read from the formula on page 5 of the saved publication [F]: last year's regency line × (1 + E × I). E is «Elastisitas provinsi ke-j (rasio antara pertumbuhan garis kemiskinan provinsi ke-j terhadap inflasi provinsi ke-j)» [V] (KABKOTA25), the province's line growth relative to its inflation. I is «Inflasi kabupaten/kota ke-i di provinsi ke-j» [V] (KABKOTA25), the regency's inflation. For regencies without a CPI, «laju inflasinya diperoleh dari kabupaten/kota yang berdekatan (pendekatan sister city)» [V] (KABKOTA25): inflation is borrowed from a nearby city.
- Step 2: «Menentukan P0 sementara kabupaten/kota ke-i di provinsi ke-j yaitu dengan cara mengalikan pertumbuhan P0 provinsi ke-j periode t ke t-1 dengan P0 kabupaten ke-i pada tahun t-1.» [V] (KABKOTA25). (A provisional regency rate = last year's regency rate × the province's change in P0.)
- Step 3: «Menetapkan Garis Kemiskinan dengan cara menarik titik potong antara GKS dan P0 sementara.» [V] (KABKOTA25). (The line is set where the provisional line and the provisional rate meet.) The exact rule for this "meeting point" is not spelled out in the publication.
- Regency figures come from the March round only: «data Susenas Modul Konsumsi dan Pengeluaran Maret 2025 (VSEN25.KP)» [V] (KABKOTA25).

### 1.2 The latest official figures (seen; questions 1, 2 and 4)

From the March 2026 release (BRS No. 80/08/Th. XXIX, 5 August 2026):
- Rate: «Persentase penduduk miskin pada Maret 2026 sebesar 8,07 persen, menurun 0,18 persen poin terhadap September 2025 dan menurun 0,40 persen poin terhadap Maret 2025.» [V] (BRS26M).
- Number of poor people: «Jumlah penduduk miskin pada Maret 2026 sebesar 22,93 juta orang» [V] (BRS26M).
- Line: «Garis Kemiskinan pada Maret 2026 tercatat sebesar Rp669.235,00/kapita/bulan dengan komposisi Garis Kemiskinan Makanan sebesar Rp499.886,00 (74,70 persen) dan Garis Kemiskinan Bukan Makanan sebesar Rp169.349,00 (25,30 persen).» [V] (BRS26M).
- Urban and rural lines, March 2026 (food, non-food, total, Rp per person per month):
  - urban: «Maret 2026 512.099 180.807 692.906» [V] (BRS26M);
  - rural: «Maret 2026 483.081 152.091 635.172» [V] (BRS26M).
- Household line: «Secara rata-rata, Garis Kemiskinan per rumah tangga miskin pada Maret 2026 adalah sebesar Rp3.091.866,00/bulan, naik sebesar 1,26 persen dibanding kondisi September 2025 yang sebesar Rp3.053.269,00/bulan.» [V] (BRS26M).
  - BPS's Table 5 shows the per-person line, average poor household size and household line: «Maret 2026 669.235 4,62 3.091.866» [V] (BRS26M).
  - BPS's table gives the change in average poor household size from September 2025 as «-2,94» [V] (BRS26M) percent. The household line therefore rose less than the per-person line.
- Depth and severity: «Pada Maret 2026, Indeks Kedalaman Kemiskinan (P1) sebesar 1,268, menurun dibandingkan September 2025 yang sebesar 1,290 dan Maret 2025 yang sebesar 1,365. Sementara itu, Indeks Keparahan Kemiskinan (P2) pada Maret 2026 sebesar 0,291» [V] (BRS26M).

Earlier rounds:
- September 2025: «Persentase penduduk miskin pada September 2025 sebesar 8,25 persen» [V] (BRS25S); line «Rp641.443,00/kapita/bulan» [V] (BRS25S).
- March 2025: «Garis Kemiskinan per rumah tangga miskin pada Maret 2025 adalah sebesar Rp2.875.235,00/bulan» [V] (BRS25M).
- September 2024: «Persentase penduduk miskin pada September 2024 sebesar 8,57 persen» [V] (BRS24S). «Pada September 2024, rata-rata rumah tangga miskin di Indonesia memiliki 4,71 orang anggota rumah tangga. Dengan demikian, besarnya Garis Kemiskinan per rumah tangga secara rata-rata adalah sebesar Rp2.803.590,00/rumah tangga miskin/bulan.» [V] (BRS24S).
- March 2024: «Persentase penduduk miskin pada Maret 2024 sebesar 9,03 persen» [V] (BRS24M). «Pada Maret 2024, rata-rata rumah tangga miskin di Indonesia memiliki 4,78 orang anggota rumah tangga.» [V] (BRS24M).

### 1.3 What the line buys (question 2)

**What is inside it, March 2026.**
- Rice: «Beras masih memberi sumbangan terbesar, yakni sebesar 20,52 persen di perkotaan dan 24,60 persen di perdesaan.» [V] (BRS26M).
- Cigarettes: «Rokok kretek filter memberikan sumbangan terbesar kedua terhadap GK (10,83 persen di perkotaan dan 10,18 persen di perdesaan).» [V] (BRS26M). Filter clove cigarettes are the second-largest item and are counted in the food line.
- Next come eggs, chicken, coffee and instant noodles (BRS26M, Table 4).
- Non-food: «adalah perumahan (9,13 persen di perkotaan dan 9,17 persen di perdesaan), bensin (2,97 persen di perkotaan dan 2,95 persen di perdesaan), dan listrik (2,78 persen di perkotaan dan 1,63 persen di perdesaan)» [V] (BRS26M). (Housing, petrol and electricity.)

**BPS's own plain-language description of the basket.** «The food component is designed to provide a minimum of 2,100 kilocalories per person per day and is constructed from commonly consumed household items such as rice, eggs, tofu, tempeh, cooking oil, and vegetables, in line with Indonesian consumption patterns.» [V] (BPS702en).

**BPS warns against the per-day shortcut.**
- «Poverty cannot be simplistically defined as earning less than IDR 20,000 per day per person; and it cannot be concluded that someone earning Rp20,000 per day is not considered poor.» [V] (BPS702en).
- BPS's worked example: in Jakarta the per-person line in September 2024 was «IDR 846,085 per month» [V] (BPS702en), and the household line «IDR 4,238,886» [V] (BPS702en).

**The World Bank's lines in rupiah.**
- June 2025, in 2024 terms: «$3.00 per day (equivalent to about 546,400 Rupiah per month after accounting for Indonesia’s cost of living)» [V] (WBFS25). Also «$4.20 per day (about 765,000 Rupiah per person per month), and among UMIC countries at $8.30 per day (about 1,512,000 Rupiah per person per month)» [V] (WBFS25).
- September 2026, per day: «US$3.00 per day (equivalent to Rp18,465 per day) for low-income countries, US$4.20 (Rp25,851 per day) for lower-middle-income countries, and US$8.30 (Rp51,087 per day) for upper-middle-income countries» [V] (BPSJS26en).

**Against a healthy diet.**
- FAO: «FAO's The State of Food Security and Nutrition in the World 2025 report estimates that a healthy diet in Indonesia costs USD 4.75 PPP per person per day, higher than the average in high-income countries at USD 4.22. This makes healthy diets unaffordable to an estimated 43.5%, or 123 million, of Indonesia’s population.» [V] (FAOIDN).
- A 2025 study using local market prices reached a different conclusion: «We find that household food spending was sufficient to meet national dietary guidelines using the least expensive locally available items for over 98% of Indonesians, but almost all households consume substantial quantities of discretionary foods and mixed dishes while consuming too little energy from fruits, vegetables, and legumes, nuts, and seeds.» [V] (ARXIV2509).
- The two differ in prices (international PPP versus local markets) and in units.

**Regency spread (our own published record).** The old case's article (`cases/poverty-map/web/src/data/article.json`, key `lineGeography`) already published the 2025 regency lines from BPS variable 624: lowest Rp344,125, highest Rp1,253,343 a month. Within West Java, Garut's line was Rp407,191 and Depok's Rp884,633. These are BPS values that our site has already shown; they are seen.

### 1.4 The World Bank's lines and counts (question 1)

**The lines.**
- «The international poverty line — also called the extreme poverty line — is revised from $2.15 to $3.00, while the two other poverty lines more applicable to lower-middle and upper-middle income countries are revised from $3.65 to $4.20, and from $6.85 to $8.30, respectively.» [V] (WBBLOG25).
- How they are set: «Specifically, the three lines are based on the median national poverty line (in PPP terms) within the respective income group.» [V] (WBBLOG25). And: «In this update, the database has been expanded to 1,747 lines covering 163 countries, which form the basis of the new poverty lines of $3.00, $4.20 and $8.30.» [V] (WBLINES21).
- The old series is kept: «A legacy series using the 2017 PPPs continues to be available in PIP.» [V] (WBBLOG25).

**Indonesia's numbers, by vintage.** The same year can carry different values in different releases.

| Source | Year | $3.00 | $4.20 | $8.30 | Tag |
|---|---|---|---|---|---|
| World Bank factsheet, 13 June 2025 | 2024 | 5.4 | 19.9 | 68.3 | [V] (WBFS25) |
| Macro Poverty Outlook, October 2026 | 2023 | 6.7 | 21.9 | 69.6 | [V] (WBMPO26) |
| same | 2024 | 5.4 | 19.8 | 68.1 | [V] (WBMPO26) |
| same (actual) | 2025 | 3.7 | 15.5 | 64.1 | [V] (WBMPO26) |
| same (estimate) | 2026e | 3.0 | 13.3 | 61.2 | [V] (WBMPO26) |
| same (forecast) | 2027f / 2028f | 2.4 / 1.9 | 11.5 / 9.7 | 58.3 / 55.4 | [V] (WBMPO26) |
| Macro Poverty Outlook, April 2026 (press) | 2026 | — | — | 64.2 | [S] |

- The factsheet's sentence: «According to the new international extreme poverty line, 5.4 percent of Indonesians were poor in 2024,19.9 percent were poor according to the line typical of lower middle-income countries (LMICs), and 68.3 were poor according to the line typical of upper middle-income countries (UMICs).» [V] (WBFS25).
- The MPO's poverty rows, read in order: «6.7 21.9 69.6 5.4 19.8 68.1 3.7 15.5 64.1 3.0 13.3 61.2 2.4 11.5 58.3 1.9 9.7 55.4» [V] (WBMPO26). Its note: «Calculations based on EAPPOV harmonization, using 2025-SUSENAS. Actual data: 2025. Forecasts are from 2026 to 2028.» [V] (WBMPO26).
- The older 2017-PPP figure: «In early April 2025, the World Bank, through its Macro Poverty Outlook , reported that more than 60.3 percent of Indonesia’s population in 2024—equivalent to approximately 171.8 million people—were living below the poverty line.» [V] (BPS702en). BPS adds that this used the US$6.85 line, «which is based on the median poverty line of 37 upper-middle-income countries» [V] (BPS702en).

**How the World Bank measures Indonesia.**
- Since 2024 it adjusts for local prices by regency: «In 2024, the World Bank amended its approach to poverty and welfare calculations for Indonesia to apply deflation adjustments to household welfare that account for spatial differences in the cost of living. An annual regency-level spatial deflator based on a Paasche-type index was introduced.» [V] (WBPEB24).
- «Following these adjustments, the past practice of applying separate urban and rural PPP conversion factors was discontinued.» [V] (WBPEB24).
- The platform's PPP table now gives Indonesia one 2021 factor for national, urban and rural alike (probe, section 5).

**The World Bank's 2023 Poverty Assessment.** This is the latest; no newer assessment was found.
- On the lines: «Indonesia may want to widen its focus beyond extreme poverty by moving from the US$ 1.90 2011 PPP poverty line to higher lines for middle-income countries.» [V] (WBPA23).
- On statistics: «Indonesia needs to create an absolute poverty line and create an appropriate rural consumer price index (CPI).» [V] (WBPA23).
- The same report describes the pace of the past: «Poverty, measured at the lower middle-income country line of US$ 3.20 2011 PPP per day, also declined steeply from 61 percent in 2002 to 16 percent in 2022.» [V] (WBPA23).

### 1.5 Why the two counts differ, in their own words (question 1)

The joint statement, Jakarta, 10 September 2026, posted by BPS on 11 September (English version, BPSJS26en; Indonesian, BPSJS26).
- Same data: «Both BPS and the World Bank use Indonesia's National Socioeconomic Survey (SUSENAS) as their data source, but they measure poverty differently because these measures serve different purposes.» [V] (BPSJS26en)
- What BPS measures: «BPS measures poverty based on the cost of living in Indonesia.» [V] (BPSJS26en) And: «In March 2026, that threshold stood at IDR 669,235 per person per month, or about US$3.60 per day.» [V] (BPSJS26en)
- What the World Bank adjusts for: «World Bank poverty estimates account for three types of price dynamics: changes over time using the CPI, differences across districts (kabupaten/kota), and differences in prices between countries using PPP-based adjustments.» [V] (BPSJS26en)
- Why the gap is so large: «The large difference is mainly about the poverty line, not worsening living conditions. When Indonesia became an upper-middle-income country in 2023, the World Bank raised the poverty benchmark it uses, from US$4.20 to US$8.30 per person per day.» [V] (BPSJS26en)
- Why the $8.30 line is high for Indonesia: «The US$8.30 line also reflects living standards in a broad group of upper-middle-income countries, including countries with incomes per person up to almost three times Indonesia’s.» [V] (BPSJS26en)
- Why the trends can differ: «The two measures also treat prices differently over time. BPS adjusts its poverty line as consumption patterns and living standards evolve, while the World Bank applies a fixed international standard and adjusts it for inflation. As a result, the two measures can show different trends in poverty reduction.» [V] (BPSJS26en)
- Which to use: «For tracking Indonesia's own progress and shaping national economic and development policy, the BPS measure is what matters most.» [V] (BPSJS26en) And: «Neither measure is more “correct”; they serve different purposes and provide complementary perspectives on eradicating poverty in Indonesia.» [V] (BPSJS26en)
- The World Bank's 2025 figures: «For a global snapshot, the World Bank's 2025 estimates place 3.7% of Indonesians in extreme poverty, 15.5% below the lower-middle-income line, and 64.1% below the upper-middle-income line.» [V] (BPSJS26en)
- The same statement in Indonesian gives the line as «Rp669.235 per orang per bulan, atau sekitar US$3,60 per hari» [V] (BPSJS26).

The World Bank's own factsheet of 13 June 2025 (WBFS25):
- «Poverty in Indonesia has not increased.» [V] (WBFS25). This answers why its rates rose when the lines changed.
- «The national definition of poverty does not use the CPI to adjust for price differences over time.» [V] (WBFS25).
- «Previous poverty lines and the resulting poverty rates remain valid» [V] (WBFS25).
- Indonesia sits low in the upper-middle-income group, «including countries with Gross Domestic Income (GDI) per capita up to $14,005, nearly three times Indonesia’s level of $4810 in 2023» [V] (WBFS25).

BPS's explainer of 1 May 2025 (BPS702en):
- «While the difference between these two figures appears stark, it is important to recognize that they do not contradict one another.» [V] (BPS702en).
- «In 2024, US$1 PPP was equivalent to IDR 5,993.03.» [V] (BPS702en). That was on the 2017 PPP basis then in use.

### 1.6 Other counts and earlier research

**BPS's own extreme-poverty count, at the World Bank's old line.**
- «Pada Maret 2025, persentase penduduk miskin ekstrem yang mengacu pada garis kemiskinan ekstrem Bank Dunia sebesar US$2,15 (2017 PPP) per kapita per hari, tercatat sebesar 0,85 persen atau 2,38 juta orang, menurun dibandingkan September 2024 yang sebesar 0,99 persen atau 2,78 juta orang.» [V] (BRS25M). (Extreme poverty at US$2.15, 2017 PPP: 0.85% or 2.38 million in March 2025.)
- How the line is updated: «GKE ini dihitung dengan mengalikan GKE Maret 2024 dengan perubahan IHK periode Maret 2024–Februari 2025.» [V] (BRS25M). (Last year's extreme line times CPI change.)
- **The September 2025 and March 2026 releases contain no extreme-poverty figure.** The word "ekstrem" appears 0 times in either saved text, against 6 times in March 2025.
- The World Bank's extreme rate at $3.00 (2021 PPP) is 3.7% for 2025 (above). The government target is «kemiskinan ekstrem harus menjadi 0 persen pada tahun 2026» [V] (MP241231). So the page has to say which line measures that target.

**BPS's economic classes (multiples of the line).**
- «the vulnerable poor (those with income 1.0 to 1.5 times the poverty line)» [V] (BPS702en).
- September 2024: «24.42 percent vulnerable poor (68.51 million)» [V] (BPS702en).
- These bear on question 6; they are listed here because they share the line.

**Bappenas's plan targets.** From the minister and head of Bappenas, Rachmat Pambudy, on 30 December 2024: «penurunan tingkat kemiskinan menjadi 4,5 persen pada tahun 2029 dan kemiskinan ekstrem harus menjadi 0 persen pada tahun 2026» [V] (MP241231). (Poverty down to 4.5% by 2029; extreme poverty 0% by 2026.) Other outlets give the 2029 target as 4.5–5.0% [S]; the Perpres 12/2025 annex was not read.

**National Economic Council (DEN) proposal, June 2025.** DEN member Arief Anshory Yusuf, 10 June 2025:
- «Arief mengusulkan acuan garis kemiskinan yang baru idealnya dimulai dengan mengadopsi standar negara berpendapat menengah bawah dari Bank Dunia yakni US$ 4,2 PPP per orang per hari atau sekitar Rp 765.000 per bulan.» [V] (IT250610). (He proposed adopting the $4.20 PPP line, about Rp765,000 a month.)
- Effect: «Angka kemiskinan dapat naik sekitar 20%.» [V] (IT250610). The Indonesian is ambiguous between "rise to about 20%" and "rise by about 20%"; Bloomberg Technoz reported "to around 20%" [S].
- The obstacles he named: «“Pertama, kekhawatiran politisasi terhadap lonjakan angka kemiskinan,” kata Arief» [V] (IT250610). (First, fear that a jump in poverty would be politicised.)
- DEN chair Luhut Binsar Pandjaitan, 13 June 2025: «"This revision doesn't indicate anything negative. It's simply a matter of ensuring our poverty data is accurate. There's nothing unusual about this," Luhut said.» [V] (JG250613).

**CELIOS (a research institute) critique.**
- Director of public policy Media Wahyudi Askar, 28 May 2025: «Pendekatan ini sah di era 1970-an, tetapi gagal menangkap tantangan kontemporer seperti beban utang, ketimpangan akses layanan, dan tekanan keuangan kelas menengah» [V] (KONTAN250528). (The approach was valid in the 1970s but misses debt burdens, unequal access to services and middle-class financial pressure.)
- Kontan's summary of CELIOS's argument: «garis kemiskinan yang digunakan saat ini justru berasal dari kelompok referensi dengan daya beli menurun, menyebabkan ilusi perbaikan kemiskinan padahal kesejahteraan memburuk» [V] (KONTAN250528). (The line comes from a reference group whose purchasing power has fallen, creating an illusion of improvement.) This is a testable claim; see check C4-C.
- Executive director Bhima Yudhistira, 16 August 2025: «"Going forward, we will also file a request to the UN to probe the poverty line data," said Bhima» [V] (TEMPO250816).
- Per the project's rules, these are reported as the critics' claims, in their words, with dates.

**LPEM FEB UI.** Researcher Muhammad Hanri: «"Although the trend of poverty reduction continues, the unequal distribution of income remains a serious problem that needs attention," Hanri stated in the LPEM FEB UI "Labor Market Brief" report published on February 3, 2025.» [V] (TEMPO250203). An LPEM outlook for the second quarter of 2025 reportedly put the vulnerable group at 24.2% in 2024 [S].

**SMERU and earlier academic work.**
- On regional lines and the reference group, Pradhan, Suryahadi, Sumarto and Pritchett (2000): «Choosing the reference population is important for defining the price level by which to deflate money expenditures to reach the same welfare level, but one needs to know the price level to define the reference population as a group with the same real expenditures.» [V] (PRADHAN00).
- On the 1997–98 crisis, Suryahadi, Sumarto and Pritchett (2003), using a reconciled series that differs from BPS's official one: «The poverty rate increased from the lowest point of approximately 15% at the onset of the crisis in the middle of 1997 to the highest point of approximately 33% nearing the end of 1998.» [V] (SMERU03).
- TNP2K Working Paper 48 (January 2020), "Measurement of Poverty Line in Indonesia: Theoretical Review and Proposed Improvements" (Adji, Hidayat, Asmanto, Tuhiman, Kurniawati, Maulana) [T]. The TNP2K server could not be reached on 29 October 2026. A search snippet says it discusses updating the calorie norm toward 2,150 kcal [S].

### 1.7 Method changes and announced revisions, 2024–2026 (questions 1 and 4)

| When | What (source key) |
|---|---|
| Jan 2024 | The CPI moved to base 2022=100, covering 150 regencies and cities: «Mulai inflasi Januari 2024 yang dirilis 1 Februari 2024 akan menggunakan SBH dengan tahun dasar 2022.» [V] (BPS539) Also «Cakupan kota SBH 2022 berubah menjadi 150 kab/kota dari 38 provinsi, sebelumnya hanya 90 kab/kota.» [V] (BPS539) |
| 2024 | Poverty data move to 38 provinces: «Angka Provinsi Papua Barat dan Papua sebelum tahun 2024 merupakan angka provinsi sebelum mengalami pemekaran Daerah Otonom Baru (DOB)» [V] (BPSVARS) |
| 2024 | The World Bank introduced a regency-level spatial deflator for Indonesia and dropped separate urban/rural PPPs (WBPEB24, quoted in 1.4) |
| Feb 2025 | The "March 2025" round was collected in February because of Ramadan (BRS25M, quoted in 1.1) |
| 15 Jul 2025 | The March 2025 release was postponed from that date. BPS's West Sulawesi office: «This postponement is purely an administrative decision and is purely a central-level decision. There is no non-technical intervention.» [V] (BPSSULBAR) It came out on 25 July 2025 (WebAPI release list). |
| 25 Jul 2025 | Bisnis reported that BPS's social statistics deputy tied the delay to consultation with the World Bank on the extreme-poverty method. Headline [T]: "Sempat Tunda Rilis Data Kemiskinan, BPS Sebut Kini Ikuti Standar Bank Dunia"; the content is known only from a search snippet [S]. The site returned 403. |
| June 2025 | The World Bank moved to 2021 PPP lines ($3.00, $4.20, $8.30) (WBBLOG25). DEN proposed a higher national line (IT250610, JG250613; quoted in 1.6). |
| 25 Jul 2025 | BPS officials on a new method. Deputy Ateng Hartono: «Harapannya metode baru itu sudah siap jika diimplementasikan pada 2026.» [V] (DETIK250725) Director Nurma Midayanti: «Kita menghitung metode sekarang itu dari tahun 1998, jadi memang sudah lebih dari dua dekade.» [V] (DETIK250725) Also: «Keputusan metode baru ini tidak murni oleh BPS, (tetapi juga) oleh Bappenas, DEN ikut sekarang untuk mengawal penghitungan metode baru» [V] (DETIK250725) |
| 5 Feb 2026 | The September 2025 release carries no extreme-poverty figure: the word "ekstrem" does not occur in its saved text (BRS25S). |
| Feb 2026 | The "March 2026" round was collected in February because of Ramadan and Eid (BRS26M, quoted in 1.1) |
| 5 Aug 2026 | The March 2026 release keeps the old method text: 2,100 kcal, 52 food commodities, 51 and 47 non-food items (BRS26M, quoted in 1.1) |
| 8 Sep 2026 | BPS in writing to Tempo: «Alternative methodologies under study include using the 2024 base year, increasing the food basket from 52 to 57 commodities, and setting a fixed energy sufficiency threshold of 2,100 kilocalories per capita per day.» [V] (TEMPO260908) Also: «BPS stated that the formula, parameters, and timing for implementing the new methodology have not been finalized.» [V] (TEMPO260908) And: «Any changes in the future need to consider empirical evidence, statistical principles, data comparability between periods, as well as input from experts and stakeholders» [V] (TEMPO260908) |
| 10 Sep 2026 | BPS–World Bank joint statement (BPSJS26en, quoted in 1.5) |
| 22 Sep 2026 | PIP release 20260922, with 2021-PPP and 2017-PPP versions (probe, section 5) |
| Oct 2026 | Macro Poverty Outlook gives 68.1 for 2024 at $8.30, against 68.3 in the June 2025 factsheet (WBMPO26, WBFS25; quoted in 1.4) |

### 1.8 The long series (question 4)

**How far back it goes.**
- «Badan Pusat Statistik (BPS) pertama kali menghitung jumlah dan persentase penduduk miskin pada tahun 1984, menggunakan data Survei Sosial Ekonomi Nasional (Susenas) Modul Konsumsi untuk periode 1976-1981. Sejak saat itu, data kemiskinan rutin dikeluarkan setiap tiga tahun. Pada tahun 2002, BPS mulai menerbitkan data kemiskinan setiap tahun, baik untuk daerah perkotaan maupun perdesaan» [V] (MAKRO25). (First computed in 1984 for 1976–1981; then every three years; yearly from 2002.)
- Geography came later: «Sampai dengan tahun 1987, informasi mengenai jumlah dan persentase penduduk miskin hanya disajikan untuk tingkat nasional» [V] (KABKOTA25). Provinces followed: «sejak tahun 1993, informasi mengenai jumlah dan persentase penduduk miskin sudah dapat disajikan untuk seluruh provinsi» [V] (KABKOTA25). Regencies: «sejak tahun 2002 BPS telah menyajikan data dan informasi kemiskinan untuk tingkat kabupaten/kota» [V] (KABKOTA25).

**Breaks, as BPS notes them.**
- The 1998 standard: «Sejak Desember 1998 digunakan standar kemiskinan baru yang merupakan penyempurnaan standar lama.» [V] (ST1494). And: «Data tahun 1976-1996 menggunakan standar lama, angka tahun 1996-2013 menggunakan standar baru» [V] (ST1494). 1996 therefore appears twice in the long table.
- Reference months: «Referensi waktu untuk data tahun 1996 dan 1999–2005 adalah Februari, sedangkan data tahun 1998 adalah Desember dan tahun 2006–2010 adalah Maret. Data mulai tahun 1999 tanpa Timor Timur.» [V] (BPSVARS). (February for 1996 and 1999–2005, December for 1998, March for 2006–2010; East Timor excluded from 1999.)
- Two rounds a year from 2011: «Tahun 2011-2016, Susenas Modul Konsumsi (Maret dan September)» [V] (BPSVARS).
- The missing September 2023 round and the February fieldwork of 2025 and 2026 (section 1.1).
- Province changes: «Data Provinsi Kalimantan Utara pada tahun 2013 dan 2014 masih bergabung dengan Provinsi Kalimantan Timur» [V] (BPSVARS), and the Papua split from 2024.
- One regency gap: «Tidak ada data Susenas Maret 2015 di Kabupaten Nduga, Provinsi Papua. Angka kemiskinan Kab Nduga tahun 2015 memakai angka tahun 2014» [V] (BPSVARS). (No 2015 survey data in Nduga; the 2014 figure is reused.)
- A peer-reviewed judgement on comparability, Priebe (2014): «In fact, only poverty estimates (at the national and provincial level) since 2007 are based on the same methodological approach.» [V] (PRIEBE14).
- The World Bank's own comparability coding for Indonesia (probe of the PIP framework table): seven spells. They are 1984–1990, 1993–1999, 2000–2001, 2002–2004 (note: "new spatial deflated"), 2005–2010, 2011–2014 and 2015–2025.

**COVID and other shocks, in BPS's words.**
- «Peningkatan jumlah dan persentase penduduk miskin pada September 2022 terjadi akibat kenaikan harga bahan bakar minyak. Sementara itu, kenaikan pada Maret dan September 2020 disebabkan oleh pandemi Covid-19 yang melanda Indonesia.» [V] (BRS26M). (Rises in September 2022 from the fuel-price increase; in March and September 2020 from the pandemic.)
- The March 2015 rise is also attributed to fuel prices: «Peningkatan jumlah dan persentase penduduk miskin pada Maret 2015 dan September 2022 terjadi akibat kenaikan harga bahan bakar minyak.» [V] (BRS25M). The peak of the 2015–2026 window: «Tingkat kemiskinan tertinggi selama periode tersebut tercatat pada Maret 2015, dengan jumlah penduduk miskin mencapai 28,59 juta orang atau 11,22 persen.» [V] (BRS26M).

**The recent pace.**
- This pass found no published source that measures a slowdown for 2022–2026 over a stated window.
- The World Bank called 2024's decline slow and steady: «Indonesia’s poverty rate continued its slow and steady decline in 2024, supported by strong economic growth.» [V] (WBPEB24).
- The MPO projects «Poverty is projected to decline to 9.7 percent by 2028» [V] (WBMPO26), at the $4.20 line.
- The pace question is left to the checks in section 3.

---

## 2. The data

### 2.1 BPS WebAPI (`https://webapi.bps.go.id/v1/api/`, domain 0000, subject 23 "Kemiskinan dan Ketimpangan")

The variable list and year counts come from shape probes on 29 October 2026 (section 5). "Years" is the number of year labels the API lists.

| var | Content | Geography | Years listed | Rounds | Main question |
|---|---|---|---|---|---|
| 184 | P0 (%) | national: urban, rural, total | 30: 1996, 1998–2026 | sem 1 (Maret), sem 2 (September), annual | 1, 4 |
| 183 | number poor (million) | national by area | (not probed) | as 184 | 4 |
| 182 | poverty line (Rp/person/month) | national by area | 30 | as 184 | 2, 4 |
| 198 / 199 | P1 / P2 | national by area | 28 for 198 (199 not probed) | as 184 | 4 |
| 192 | P0 (%) | 38 provinces × area | 20: 2007–2026 | as 184 | 3, 4 |
| 185 | number poor (thousand) | province × area | (not probed) | | 3 |
| 195 | poverty line | province × area | 14 (page 1 shows 2017–2026) | | 2 |
| 505 / 506 | food / non-food line | province × area | (not probed) | | 2 |
| 503 / 504 | P1 / P2 | province × area | 20 for 503 | | 4 |
| 619 | number poor (thousand) | 514 regencies | 22 | March only | 3 |
| 621 | P0 (%) | 514 regencies | 22: 2004–2025 | March only | 3, 4 |
| 622 / 623 | P1 / P2 | 514 regencies | 22 each | March only | 3, 4 |
| 624 | poverty line (Rp/person/month) | 514 regencies | 22 | March only | 2 |
| 207 | household characteristics by poverty status | national | (not probed) | | 5 |
| 1538 / 1539 | P0 by sex / by age group (SDG 1.2.1) | national | (not probed) | | 5 |
| 98 | Gini | province × area | (not probed) | | — |
| 1, 2, 1709 | monthly inflation; CPI; CPI 90 cities | national | (not probed) | monthly | 4 (deflating the line) |

Shape notes:
- A data call needs `/th/<year-1900>/`.
- Area codes are `vervar` 1 Kota (urban), 2 Desa (rural), 3 Kota+Desa (total). Rounds are `turtahun` 61 "Semester 1 (Maret)", 62 "Semester 2 (September)", 63 "Tahunan" (annual).
- Regency tables list all 552 current rows (38 province headers plus 514 regencies) for every year. Only regencies that existed carry cells: the 2004 probe of var 624 held 414 regency cells and 31 province cells. A long regency series therefore needs a split (pemekaran) crosswalk, as the old case built.
- The latest regency vintage was last updated on 2025-12-01 13:45:51 (`last_update` field of the var 624 probe). The 2026 regency data are not yet in the API.
- Past regency books came out on 30 Nov 2020, 30 Nov 2021, 30 Nov 2022, 30 Nov 2023, 29 Nov 2024 and 28 Nov 2025 (publication list probe). The 2026 edition can be expected around the end of November 2026; this is an inference from the pattern, not a BPS announcement.
- Notes attached to the variables carry the breaks quoted in section 1.8.
- The descriptive User-Agent `openstudy.id research (non-commercial; https://openstudy.id)` was accepted (HTTP 200) on every call. The old case's claim that the firewall needs a browser user-agent no longer holds; see section 4.

**Access and licence.**
- Free key (in `.env`).
- WebAPI terms (read 29 October 2026, BPSAPITOU):
  - Attribution is required: «menampilkan atribusi berikut pada aplikasi atau layanan yang menggunakan data dari WebAPI BPS: "Layanan ini menggunakan API Badan Pusat Statistik (BPS)."» [V] (BPSAPITOU).
  - Commercial use only by agreement: «Penggunaan WebAPI BPS untuk tujuan komersial hanya diperbolehkan apabila telah memperoleh persetujuan atau diatur dalam perjanjian kerja sama atau ketentuan lain yang ditetapkan BPS.» [V] (BPSAPITOU). openstudy.id is non-commercial.
  - Stale caches must not pass as current: «Pengguna bertanggung jawab memastikan bahwa data yang disimpan secara lokal tidak disajikan sebagai data terbaru apabila telah terdapat pembaruan pada sumber data BPS.» [V] (BPSAPITOU).
  - Our results are not BPS's: «Pengguna tidak boleh menyatakan bahwa hasil pengolahan atau analisis tersebut merupakan produk resmi BPS kecuali telah memperoleh persetujuan dari BPS.» [V] (BPSAPITOU).
  - Prohibited, among others: «menyembunyikan atau memalsukan identitas Pengguna atau aplikasi» [V] (BPSAPITOU) (hiding or faking the identity of the user or application), and placing the key in public code: «Pengguna dilarang menempatkan Token API pada sumber kode yang bersifat publik, repository publik, dokumentasi publik» [V] (BPSAPITOU).
  - Data reuse follows the website terms, which grant use «for both commercial and non-commercial purposes» [V] (BPSTOU). They require citation: «The citation should include the title of the content, accessed date, the author (if applicable), and a direct link to the original content on the Website.» [V] (BPSTOU).
  - An earlier (December 2022) version of the API terms, quoted in `docs/energy-transition/research/open-data.md`, committed BPS to free API access "untuk tujuan non-komersial"; the current text no longer has that sentence.
- Allows: compute, quote and republish tables with citation and the API sentence.
- Download links returned by the API are opaque tokens (`download.php?f=…`). Cite the bps.go.id page or the BRS number instead; do not publish the token links.

### 2.2 BPS publications

| Item | Coverage | Access | Use |
|---|---|---|---|
| BRS "Profil Kemiskinan di Indonesia" (press release PDF), one per round | national, urban/rural, islands, provinces; line composition; household line; P1/P2; method notes | WebAPI press-release list (keyword "Profil Kemiskinan"): 7 hits, of which 5 PDFs were saved (brs_id 167857, 167822, 149542, 149507, 67679) | the official numbers per round (questions 1, 2, 4) |
| "Penghitungan dan Analisis Kemiskinan Makro di Indonesia 2025" (28 Nov 2025, 20.7 MB) | method chapter; province sampling errors (appendices 3–5); profiles | WebAPI publication list; PDF saved | method, sampling error (questions 1, 4) |
| "Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2025" (28 Nov 2025, 26.2 MB) | regency method; 514 regencies, March 2025 | PDF saved | regency lines (question 2), regency data (question 3) |
| Static table 1494 "Jumlah Penduduk Miskin, Persentase Penduduk Miskin dan Garis Kemiskinan, 1970-2017" (updated 5 Jan 2018) | 1970 (total only), 1976, 1978, 1980, 1981, 1984, 1987, 1990, 1993, 1996 (twice), 1998, 1999, 2000–2010, March and September 2011–2017 | WebAPI `view/model/statictable/.../id/1494` | the pre-1996 series (question 4) |
| Susenas microdata | household level | Silastik, paid: «Panduan penggunaan SILASTIK (Berbayar)» [V] (SILASTIK) | not used; the case works from published aggregates |

Licence: BPS website terms (above). The PDFs also carry a notice: «Dilarang mereproduksi dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan komersial tanpa izin tertulis dari Badan Pusat Statistik.» [V] (BRS26M). (No commercial reproduction without BPS's written permission.) Non-commercial use with citation is fine.

### 2.3 World Bank Poverty and Inequality Platform (PIP)

- **API.** `https://api.worldbank.org/pip/v1/`. No key.
  - Endpoints seen: `pip` (headcount at any line), `aux?table=…` (26 tables, including `framework`, `cpi`, `ppp`, `poverty_lines`, `survey_means`, `dictionary`), `versions`, `citation`, `pip-info`, `health-check`.
  - The `pip` endpoint takes `country`, `year` (or `all`), `povline` (any value) and `format`.
  - It returns `headcount` as a fraction. The Malaysia probe returned 0.0287, meaning 2.87%. Other fields include `poverty_gap`, `poverty_severity`, `reporting_level`, `welfare_type`, `survey_comparability`, `comparable_spell`, `distribution_type` and `estimate_type`.
  - A year without a survey returns an empty list unless gaps are filled. The Malaysia 2022 probe returned `[]`.
- **Versions.** Current is `20260922_2021_01_02_PROD` (2021 PPP), with a parallel `20260922_2017_01_02_PROD` (2017 PPP). Older releases back to 20220909 are listed as available (`pip-info`). Pin the version in every call.
- **Indonesia coverage** (framework table probe):
  - 33 surveys, all Susenas, welfare = consumption, coverage national: 1984, 1987, 1990, 1993, 1996, and every year 1998–2025.
  - 1984–1990 are grouped data (`use_groupdata` 1); 1993 onward are microdata.
  - Comparability codes 0–6, as in section 1.8; 2002 carries the note "new spatial deflated".
  - The 2021 PPP for Indonesia is 5,353.56 rupiah per international dollar, the same value for national, urban and rural.
  - The default lines in the `poverty_lines` table are 3.00 (default), 4.20 and 8.30.
- **Licence.** «This dataset is licensed under Creative Commons Attribution 4.0» [V] (WBCAT). Compute, quote and republish with attribution.
  - Suggested citation from the API: «World Bank (2026), Poverty and Inequality Platform (version 20260922_2021_01_02_PROD) [data set]. pip.worldbank.org. Accessed on 2026-10-29» [V] (PIPCIT).
- **Limits.**
  - Not stated in the framework table: which Susenas round (March, September or both) PIP uses for an Indonesian year, and how the regency deflator is built. Ask the World Bank's Indonesia poverty team or read the "What's New" note before relying on round-level comparisons.
  - Nowcasts carry `estimate_type`; use survey years only for checks.

### 2.4 World Bank documents

| Document | Date | What it gives | Licence |
|---|---|---|---|
| Macro Poverty Outlook, Indonesia (WBMPO26) | October 2026 | $3.00/$4.20/$8.30 rates 2023–2028 (2025 actual) | not stated in the 2-page file; quote with attribution |
| Poverty & Equity Brief, Indonesia (WBPEB24) | October 2024 | method notes: 67 lines, 2024 regency deflator | not stated; quote with attribution |
| Factsheet "updated global poverty lines – Indonesia" (WBFS25) | 13 June 2025 | 2024 rates at the new lines; rupiah equivalents; Q&A | not stated on the page; quote with attribution |
| Indonesia Poverty Assessment, "Pathways Towards Economic Security" (WBPA23) | May 2023 (executive summary saved) | recommendations: absolute line, rural CPI | «this work may be reproduced, in whole or in part, for noncommercial purposes as long as full attribution to this work is given.» [V] (WBPA23) |
| June 2025 PIP update blogs (WBBLOG25, WBLINES21) | June 2025 | how the lines are set | not stated on the page; quote with attribution |

The October 2026 Poverty & Equity Brief for Indonesia could not be fetched: the old databank URL returned 403 and the listing page loads its table by script.

### 2.5 Other data that bear on the questions

| Source | Coverage | Licence | Question | Status |
|---|---|---|---|---|
| BPS CPI (vars 1, 2, 1709; 2022=100 from Jan 2024) | national and cities, monthly; base years 1996, 2002, 2007, 2012, 2018, 2022 | BPS terms | 4 (real value of the line) | base changes need chaining. Notes quoted: «Mulai Tahun 2014, digunakan tahun dasar 2012, IHK dihitung berdasarkan pola konsumsi hasil SBH di 82 kota tahun 2012 (2012 = 100)» [V] (BPSCPI) and «Mulai Tahun 2020, digunakan tahun dasar 2018, IHK dihitung berdasarkan pola konsumsi hasil SBH di 90 kota tahun 2018 (2018=100)» [V] (BPSCPI) |
| FAO SOFI / World Bank Food Prices for Nutrition (cost of a healthy diet) | country-year, PPP | licence not confirmed in this pass | 2 | FAO figure quoted [V]; data access and licence to confirm |
| Old case records (`cases/poverty-map/web/src/data/article.json`) | 2016–2025 regency P0/line summaries | ours | 2, 4 | seen (section 5.3) |

---

## 3. Proposed measures and candidate checks

General rules the spec should fix first:
- **Vintages.** BPS as released by 5 August 2026 (national and provinces, March 2026) and 28 November 2025 (regencies, March 2025). PIP `20260922_2021_01_02_PROD`. MPO October 2026.
  - Store the SHA-256 of each saved PDF (section 6).
  - If BPS changes method or revises figures after the spec is frozen, show the new figures as a separate, labelled series. Do not overwrite.
- **Rounds.** Use March rounds for anything about pace. March has the large sample, the only regency data, and a constant season. Show September rounds as context, never inside a slope.
- **Units.** Rupiah per person per month for BPS lines. PPP dollars per person per day for World Bank lines. Fix one conversion between them (decision D4).
- **What is already seen.**
  - Every number in section 5.2 is seen. A check that can be settled from those numbers alone is a display, not a test. The spec should label it so.
  - Examples: the ordering 3.7 < 8.07 < 15.5 < 64.1, and the COVID rise in 2020.

### Question 1: 8% or 60%?

**M1-1 Ladder of lines (display).**
- Show BPS's March 2026 line and the World Bank's $3.00, $4.20 and $8.30 lines in one unit, with their published equivalents: BPS ≈ US$3.60/day, and Rp18,465 / 25,851 / 51,087 per day (BPSJS26en).
- Beside each line, show the share of people below it: 8.07% (BPS, March 2026), and 3.7 / 15.5 / 64.1% (World Bank, 2025 actual).
- The two years differ (March 2026 against 2025). The display must say so, or use March 2025 BPS (8.47%) beside the 2025 World Bank figures. Recommended: the latter, since it is the same survey year.

**C1-1 One survey, two cut-offs.** Is BPS's count what the World Bank's own distribution gives at BPS's own line?
- Data: PIP, pinned version, `country=IDN&year=2025&povline=L`. L is BPS's March 2025 national line (Rp609,160 per person per month, BRS25M) in 2021 PPP dollars per day, converted with PIP's own `ppp` and `cpi` tables (decision D4).
- Statistic: D = PIP headcount at L minus BPS P0 for March 2025 (8.47).
- Pass: |D| ≤ 1.5 points. Reading: "the gap is about the line", the joint statement's claim. Fail: |D| > 3.0 points. Reading: "the line explains part of the gap; the welfare measure, the regency price adjustment or the timing explain the rest". Between: "mostly the line".
- Why 1.5 points:
  - Sampling error should be much smaller. BPS publishes provincial standard errors (MAKRO25, appendix 5); the spec should read the national one before fixing the mark. Standard errors are not the answer, so reading them first is allowed.
  - What remains is method: 75 provincial and urban/rural lines against one regency-deflated national line, and the price basis of the conversion. The check measures exactly that.
  - 1.5 points is about a sixth of the level. A gap that large would change how the page explains the difference.
- Fails or is undecidable if:
  - PIP's 2025 Indonesian record is a nowcast rather than a survey year;
  - the `cpi` table lacks the months needed to bring a March-2025 rupiah line to PIP's price basis;
  - the World Bank cannot say which Susenas round PIP's 2025 uses. A September-only or pooled year would mix seasons.
- Sensitivity, deciding nothing: repeat for 2024 (BPS March 2024: 9.03%).

**C1-2 Decomposition of the gap (display, fixed formula, no pass mark).**
- (BPS P0) → (PIP at BPS's line) → (PIP at $4.20) → (PIP at $8.30), same year.
- Each step is labelled: method, then line height, then line height.
- This is the visual answer to "why both can be right".

**C1-3 Labelling rule (not a check).** Every World Bank number carries its line, its PPP round and its vintage:
- 60.3% = 2024, $6.85, 2017 PPP, April 2025;
- 68.3% = 2024, $8.30, 2021 PPP, June 2025;
- 68.1% = the same year in the October 2026 vintage;
- 64.1% = 2025 actual;
- 61.2% = 2026 estimate.

### Question 2: What does the poverty line buy?

**M2-1 Line per person and per household (display from BPS).**
- National, urban and rural (BRS Table 3), per province (var 195, and BRS Table 10 for households), per regency (var 624).
- If a per-day figure is shown, fix the convention now: monthly × 12 / 365. Add BPS's own caution against the "Rp20,000 a day" reading (BPS702en).
- Show the household line as BPS defines it: per-person line × average poor household size. When the two change at different rates, say that household size changed: −2.94% from September 2025 to March 2026 (BRS26M).

**M2-2 What is inside (display).** The BRS Table 4 shares for March 2026, urban and rural. Say plainly that BPS counts filter clove cigarettes in the food line, and that the basket is what the reference group buys, scaled to 2,100 kcal.

**C2-1 Does the food line buy a healthy diet?**
- Statistic: R = (national food line per person per day, March 2025) ÷ (cost of a healthy diet in Indonesia per person per day, same year, converted to rupiah with the same conversion as C1-1).
- Pass ("buys it"): R ≥ 1.0. Fail ("does not"): R < 0.9. Between: "about the cost".
- Why: it tests the line against an outside food standard rather than calories. The FAO estimate (USD 4.75 PPP per person per day, SOFI 2025) is the obvious reference.
- Undecidable if:
  - the healthy-diet cost cannot be put on the same price year and PPP round;
  - its licence does not allow showing it.
- Disclosed beside it: the local-price study (ARXIV2509), which finds least-cost healthy diets within reach of over 98% of people. The answer depends on prices and units, and the page should say so.

**M2-3 Spread across regencies (display).**
- The 2025 regency lines are already seen (section 1.3). The page can show them, with the warning that regency lines are carried forward from last year, not separately priced (section 1.1).
- No check on the spread.

### Question 4: Is poverty falling, and how fast?

**Windows, fixed before any slope is computed.** They follow the World Bank's comparability spells and Indonesia's survey history, not the data:
- W-a 2011–2014 (spell 5: two rounds a year begin);
- W-b 2015–2019 (spell 6, before COVID; 2015 is where PIP's current comparable spell starts);
- W-c 2019–2022 (COVID and recovery);
- W-d 2022–2026 (recent).

Pace in a window = ordinary least-squares slope of March P0 on year, in points per year. The slope uses every March point in the window, so one odd year moves it less than an end-to-end difference does. Also shown, deciding nothing: the same slope divided by the window's mean P0 (percent of the level per year).

**C4-A Has the decline slowed?**
- Statistic: ratio Q = slope(W-d) ÷ slope(W-b), both negative if poverty falls.
- Verdicts: Q < 0.75 → "slowed"; Q ≥ 1.0 → "not slowed"; between → "about the same pace". If W-d's slope is ≥ 0 → "stopped falling".
- Why 0.75: a quarter slower is a change a reader would notice. With four or five points per window, smaller differences are within the year-to-year noise of a survey estimate. Our old record puts that noise at 0.41 points for regencies (section 5.3); the national figure rests on a far larger sample and should be less noisy.
- Disclosed beside it:
  - the relative pace;
  - the February fieldwork of 2025 and 2026;
  - the old SUPAS 2015 weights.
- Undecidable if BPS revises any March value in W-b or W-d under a new method before the page is built. Then rerun on the new series and say so.

**C4-B Does the decline hold at a fixed standard?** The joint statement says the two measures «can show different trends in poverty reduction» [V] (BPSJS26en); this measures by how much.
- Data: PIP, pinned version, 2015–2025 (one comparability spell). Lines: $4.20, $8.30, and L2015, which is BPS's March 2015 national line converted to 2021 PPP dollars per day, held fixed in real terms.
- Verdict: "holds" if the PIP headcount at L2015 falls over 2015–2019 and over 2022–2025, the same direction as BPS's March P0. "Does not hold" if either window rises.
- Also reported: the ratio of BPS's slope to the fixed-line slope over 2015–2025. Between 0.67 and 1.5 = "similar pace"; outside = "different pace", with the direction said.
- Why 0.67–1.5: a pace within a factor of 1.5 tells the same story in words; beyond it, the page must explain the difference.
- Undecidable if PIP's spell breaks inside 2015–2025 in the pinned version, or if 2025 is a nowcast.

**C4-C Has BPS's line kept its real value?** This tests the reference-group argument (KONTAN250528) and the joint statement's words that BPS «adjusts its poverty line as consumption patterns and living standards evolve» [V] (BPSJS26en).
- Statistic: real line index = (GK_2026 ÷ GK_2015) ÷ (CPI March 2026 ÷ CPI March 2015).
  - GK is the national total line, March rounds (var 182).
  - The CPI is chained across its 2018 and 2022 base changes at an overlapping month (vars 2 and 1709, plus the 2022=100 series).
- Verdicts: within ±5% → "kept its real value"; above +5% → "rose in real terms" (BPS's decline understates the decline at a fixed bar); below −5% → "fell in real terms" (part of BPS's decline reflects a lower bar).
- Why ±5%: over 11 years that is under half a percent a year. We judge that a drift that small cannot be told apart from the error of chaining CPI bases and of using a city CPI for the poor's basket. Beyond it, the bar has moved.
- Sensitivity, deciding nothing:
  - the food CPI instead of the general CPI, since about three quarters of the line is food;
  - urban and rural lines separately against the same CPI. The CPI covered rural areas only from 2024 (BPS539), which the page must disclose.
- Undecidable if no overlapping month exists to chain a CPI base change.

**C4-D Depth and severity: did the poorest gain as much?**
- Statistic: proportional change of P2 against proportional change of P0, March 2015 to March 2026 (vars 184, 199).
- Verdict: "the poorest gained at least as much" if P2 fell by at least the same proportion as P0. Otherwise "the poorest gained less". Same for P1.
- Why: P2 weights the poorest most, so this answers "who moved?" in one line.
- Undecidable: no.

**C4-E COVID dent (display only; already seen).** September 2019 to September 2020 and the return path, March and September rounds, with BPS's attribution quoted (BRS26M). The figures are in BRS Figure 1, so this cannot be a blind test.

**C4-F Integrity (hard).**
- Every national and provincial value the page shows, P0 and the lines from 2015 to 2026, must equal the BRS PDF of its round at the printed decimals.
- The pre-2011 values must equal static table 1494 where they overlap the API (1996, 1998–2010).
- Pass: all equal. Any mismatch is listed and resolved by the BRS of the round, with the mismatch shown in the method notes.
- Why: we publish official figures exactly or not at all.

**M4-1 The long series (display).**
- One chart 1976–2026, broken into eras: 1976–1996 (old standard); 1996–2006 (new standard, February, December 1998, March 2006); 2007–2010 (March, Priebe's common-method era begins); 2011–2026 (March and September). Mark 1996 twice and leave September 2023 empty.
- No line is drawn across an era boundary, and no slope spans one.
- PIP's spells are shown underneath as a second, fixed-line view.
- The SMERU crisis series (SMERU03) is quoted as a different reconstruction, not merged.

**Regency series.** Do not use regency P0 changes to judge pace. They are carried forward from the previous year and anchored to province changes (section 1.1). The who-where track should know this before it ranks regencies by change.

---

## 4. Risks and traps

1. **Wording.** Official figures are what they measure. Write "BPS counts people below a line of Rp669,235 a month", never "BPS hides the poor". Critics' claims (CELIOS, DEN) are theirs, quoted with dates. The July 2025 postponement is reported with BPS's own explanation.
2. **Three "extreme poverty" numbers.**
   - BPS's at $2.15 (2017 PPP): 0.85% in March 2025, and not published since.
   - The World Bank's at $3.00 (2021 PPP): 3.7% in 2025.
   - Older $1.90 (2011 PPP) figures in the 2023 assessment.
   - The plan's "0% by 2026" target needs one of them named.
3. **Vintages move.** The World Bank's 2024 rate at $8.30 is 68.3 in June 2025 and 68.1 in October 2026. The 2026 value is an estimate (61.2 in October 2026; 64.2 reported for April 2026 [S]). The BPS March 2026 press-release record shows `updt_date` 2026-08-28, after the 5 August release; whether the PDF changed is unknown, so keep the SHA-256 and recheck before building.
4. **A pending BPS method change.** BPS may adopt the new method in the September 2026 round (expected around February 2027), or later. It may back-cast a few years or none. The spec must say what the page does then: freeze on the old series and add the new one beside it, labelled.
5. **The "March" round is not always March.** It was February in 2025 and 2026. Ramadan moves about 11 days earlier each year, so the timing may shift again. Read the fieldwork month in each BRS.
6. **No September 2023 round.** Any half-year series has a hole; do not interpolate it.
7. **Weights.** The 2025 counts use SUPAS 2015 population projections. A move to newer projections (the 2020 census, or SUPAS 2025: «Tabel Publikasi Indikator Kependudukan SUPAS 2025 telah tersedia dalam bentuk Tabel Statistik» [V] (BPSJS26), from the BPS site banner) would revise the number of poor in millions more than the rate. Prefer rates for trends.
8. **Breaks in the long series.** Old versus new standard (1996 published twice); reference months; East Timor before 1999; North Kalimantan inside East Kalimantan in 2013–2014; Papua's split in 2024; regency splits (414 regency cells in 2004 against 514 today). Priebe: only 2007 onward is one method.
9. **Regency lines are carried forward**, and regency rates are anchored to province changes. Regency rates cannot be split urban/rural and come only from March rounds. Regency changes are therefore weak evidence of local progress.
10. **"Per household" is per person times household size.** The household line can rise less than the per-person line because poor households got smaller. BPS's "household level" framing (BPS702en) and its per-person definition (BRS26M) must both be shown accurately.
11. **Conversions.** The joint statement's per-day rupiah values (2026), the factsheet's per-month values (2024) and BPS's own "US$1 PPP = IDR 5,993.03" (2024, 2017 PPP) are three different bases. Mixing them gives wrong comparisons. Fix one (decision D4).
12. **The CPI is not the poor's price index.** It covered cities only before 2024 (90 cities); since January 2024 it covers 150 regencies and cities: «Dilakukan penambahan di wilayah rural sehingga dapat merefleksikan pola konsumsi di wilayah rural» [V] (BPS539). It has base changes in 2014 (2012=100), 2020 (2018=100) and 2024 (2022=100). The World Bank's 2023 assessment asks for a rural CPI.
13. **The PIP API returns fractions; BPS publishes percents.** A missed ×100 is easy.
14. **API etiquette and terms.**
    - The old case's `bps.py` sends a browser user-agent. The current terms forbid hiding or faking the application's identity, and the descriptive user-agent now works. The new pipeline should send the descriptive one.
    - The key must stay out of the repo and out of logged URLs.
    - Every page that uses API data needs the attribution sentence.
    - Cached data must show its vintage.
15. **Sites that blocked us.** bisnis.com (403), tnp2k.go.id (unreachable), media.neliti.com (403) and the PIP brief's old databank URL (403). Claims from them stay [S] or [T] until read.
16. **Already-seen numbers.** The national series 2015–2026 (BRS Figure 1), the World Bank's 2023–2028 rates, and the 2025 regency lines (old record) are all seen. Checks C1-1, C2-1, C4-A, C4-B, C4-C and C4-D need computations not yet run. Their outcomes are not known to this track.

---

## 5. Seen

### 5.1 Probes and fetches (29 October 2026)

Every call used the descriptive User-Agent, one at a time per site. Values marked "values seen" are published figures; the rest returned shape only.

| # | Call | Returned |
|---|---|---|
| 1 | BPS WebAPI `list/model/subject/domain/0000` (pages 1–6) | 52 subjects; 23 = Kemiskinan dan Ketimpangan; 3 = Inflasi |
| 2 | `list/model/var/.../subject/23` pages 1–3 | 23 variables with notes (table 2.1); notes saved to `text/BPSVARS.txt` |
| 3 | `list/model/th/.../var/{184,192,621}` (all pages) and `{619,622,623,624,182,198,503,195}` (page 1) | year lists, given in table 2.1 |
| 4 | `list/model/data/.../var/184/th/126` | 2026 national P0, values seen: March 2026 urban 6.34, rural 10.67, total 8.07 (published in BRS26M); round codes 61/62/63; last_update 2026-08-05 |
| 5 | `list/model/data/.../var/624/th/104` | shape only: 552 vervar rows, 414 regency cells + 31 province cells for 2004; last_update 2025-12-01. Values not inspected |
| 6 | `list/model/pressrelease/...keyword/Profil Kemiskinan` | 7 releases with dates and titles. Titles show 8.07% (Mar 2026), 8.25% (Sep 2025), 8.47% (Mar 2025), 8.57% (Sep 2024), 9.03% (Mar 2024) |
| 7 | `list/model/publication/...keyword/Kemiskinan` page 1; `view/model/publication` × 2 | regency books 2020–2025 and macro books 2020, 2024, 2025, with release dates; two PDFs downloaded |
| 8 | `list/model/statictable/...keyword/Penduduk Miskin`; `view/model/statictable/.../1494` | table 1494, 1970–2017. Values seen: the console showed the 1970–1981 rows and the 2011–2017 March/September rows |
| 9 | `list/model/var/.../subject/3` page 1 | CPI variables 1, 2, 1709 and group indices; notes saved |
| 10 | PIP `versions`, `pip-info`, `health-check`, `citation` | version list; current 20260922 |
| 11 | PIP `aux` list; `aux?table=framework`, `poverty_lines`, `ppp`, `dictionary` | Indonesia: 33 Susenas consumption surveys 1984–2025, comparability codes 0–6; lines 3.00/4.20/8.30; IDN 2021 PPP 5,353.56; field definitions. No Indonesian headcount was requested |
| 12 | PIP `pip?country=MYS&year=2022&povline=8.3` | `[]` (not a survey year) |
| 13 | PIP `pip?country=MYS&year=all&povline=8.3` | shape: 14 rows, fields listed in 2.3. Values seen for Malaysia only (2021 headcount 0.0287), an unrelated series |
| 14 | Downloads with curl or the same script (not in the probe log): BPS joint statement (ID and EN), BPS term-of-use (ID and EN), WebAPI developer page, 5 BRS PDFs, 2 BPS publications | saved under `sources/` |
| 15 | Downloads that failed: bisnis.com (403); tnp2k.go.id (no connection); media.neliti.com (403); databankfiles PEB (403); OKR bitstream (login page); thedocs mpo-idn under the consolidated hash (404) | nothing used |

The full call log is in `probes/probe_log.tsv` (81 lines). Discovery used about twenty web searches. Four pages were read with the WebFetch tool, which sends its own user-agent: bisnis.com (403), the World Bank's Poverty & Equity Brief listing, the Macro Poverty Outlook listing, and the MerahPutih article (later saved with the descriptive user-agent).

### 5.2 Published figures that bear directly on the questions

**Question 1:**
- BPS P0 8.07% (March 2026), 8.25% (Sep 2025), 8.47% (Mar 2025), 8.57% (Sep 2024), 9.03% (Mar 2024).
- Number poor 22.93 million (Mar 2026).
- BPS line ≈ US$3.60/day (Mar 2026).
- World Bank: 3.7 / 15.5 / 64.1% at $3.00 / $4.20 / $8.30 (2025); 5.4 / 19.9 / 68.3% (2024, June 2025 vintage); 5.4 / 19.8 / 68.1% (2024, October 2026 vintage); 6.7 / 21.9 / 69.6% (2023); 61.2% at $8.30 (2026e); 64.2% (2026, April 2026 MPO, [S]); 60.3% at $6.85 2017 PPP (2024, April 2025).
- October 2024 brief: 61.8% at $6.85 and 1.8% at $2.15 (both for 2023, 2017 PPP).
- BPS extreme poverty 0.85% (Mar 2025) and 0.99% (Sep 2024).
- DEN proposal Rp765,000 (≈$4.20), poverty "about 20%".
- FAO: 43.5% cannot afford a healthy diet (SOFI 2025, cited by FAO Indonesia on 16 October 2025).
- SMERU crisis series ≈15% (mid-1997) to ≈33% (end 1998).

**Question 2:**
- Line Rp669,235 per person per month (Mar 2026): food Rp499,886 (74.70%), non-food Rp169,349 (25.30%). Urban Rp692,906; rural Rp635,172.
- Household line Rp3,091,866 (4.62 members, Mar 2026); Rp3,053,269 (4.76, Sep 2025); Rp2,875,235 (Mar 2025); Rp2,803,590 (4.71, Sep 2024); Rp2,786,415 (4.78, Mar 2024).
- Commodity shares, March 2026: rice 20.52/24.60%; filter clove cigarettes 10.83/10.18%; housing 9.13/9.17%; petrol 2.97/2.95%; electricity 2.78/1.63%.
- Jakarta per-person line Rp846,085 and household line Rp4,238,886 (Sep 2024).
- World Bank rupiah equivalents: Rp546,400 / 765,000 / 1,512,000 per month (2024 basis); Rp18,465 / 25,851 / 51,087 per day (2026 basis).
- Healthy diet USD 4.75 PPP per person per day (SOFI 2025).

**Question 4:**
- BRS Figure 1 series, March 2015–March 2026, both rounds: rates and millions as printed in BRS26M.
- P1 1.268 / 1.290 / 1.365 and P2 0.291 / 0.303 / 0.319 (Mar 2026 / Sep 2025 / Mar 2025).
- Static table 1494 rows seen on the console (1970–1981; 2011–2017).
- World Bank $3.20 (2011 PPP): 61% (2002) to 16% (2022). $1.90: 19% (2002) to 1.5% (2022).
- MPO projections to 2028.

**Seen while reading, belonging to other tracks:**
- Island table and province table of the poor (BRS26M, Tables 2 and 7; question 3).
- Labour and assistance factors listed by BPS in BRS26M section 7 (questions 5 and 7).
- BPS economic classes, September 2024 (question 6).

### 5.3 Our own earlier records that bear on these questions

Read from `cases/poverty-map/web/src/data/article.json`, which is already published on the old page:
- `lineGeography`: 2025 regency lines from Rp344,125 to Rp1,253,343 (ratio 3.642). The median within-province ratio is 1.617. The widest province is West Java: Garut Rp407,191, Depok Rp884,633.
- `offsetExplained.line_range_idr`: province lines Rp434,076 to Rp918,778.
- `surveyNoise`: 0.4063 points RMSE about a quadratic trend, 514 regencies × 10 years.

---

## 6. Sources

All were fetched or read on 29 October 2026. Saved copies are under the scratch folder named above. "text/…" is the extracted text the check script reads.

| Key | Publisher, title, date | URL | Saved copy | How read |
|---|---|---|---|---|
| BPSJS26en / BPSJS26 | BPS (with the World Bank), "National and International Poverty Line" / "Garis Kemiskinan Nasional dan Internasional", Jakarta 10 Sep 2026, posted 11 Sep 2026 | https://www.bps.go.id/en/news/2026/09/11/940/garis-kemiskinan-nasional-dan-internasional.html (id: /id/…) | sources/bps-joint-2026/page_en.html, page.html | local, [V] |
| BRS26M | BPS, BRS No. 80/08/Th. XXIX, "Profil Kemiskinan di Indonesia Maret 2026", 5 Aug 2026 (brs_id 167857) | PDF link in the WebAPI press-release record | sources/brs/brs_167857.pdf (sha256 6fbc9f32…) | local, [V] |
| BRS25S | BPS, BRS No. 19/02/Th. XXIX, "Profil Kemiskinan … September 2025", 5 Feb 2026 (167822) | as above | sources/brs/brs_167822.pdf (a058a43e…) | local, [V] |
| BRS25M | BPS, BRS No. 63/07/Th. XXVIII, "… Maret 2025", 25 Jul 2025 (149542) | as above | sources/brs/brs_149542.pdf (235b024c…) | local, [V] |
| BRS24S | BPS, BRS No. 07/01/Th. XXVIII, "… September 2024", 15 Jan 2025 (149507) | as above | sources/brs/brs_149507.pdf (cd73c5fd…) | local, [V] |
| BRS24M | BPS, BRS No. 50/07/Th. XXVII, "… Maret 2024", 1 Jul 2024 (67679) | as above | sources/brs/brs_67679.pdf (1a09c28b…) | local, [V] |
| MAKRO25 | BPS, "Penghitungan dan Analisis Kemiskinan Makro di Indonesia 2025", 28 Nov 2025 (pub_id 69563c639b0a87bb38837064) | WebAPI publication record | sources/pub/pubview_makro2025.pdf (d380ad42…) | local, [V] |
| KABKOTA25 | BPS, "Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2025", 28 Nov 2025 (f7534097ff9c717e794cd6e1) | WebAPI publication record | sources/pub/pubview_kabkota2025.pdf (a468dbaa…); page 19 rendered to scratch_img/ | local, [V]; formula [F] |
| ST1494 | BPS static table 1494, "Jumlah Penduduk Miskin, Persentase Penduduk Miskin dan Garis Kemiskinan, 1970-2017", updated 5 Jan 2018 | WebAPI `view/model/statictable/lang/ind/domain/0000/id/1494` | probes/st_1494.json → text/ST1494_clean.txt | local, [V] |
| BPSVARS / BPSCPI | BPS WebAPI variable notes, subjects 23 and 3 | WebAPI `list/model/var` | probes/var_s23_p*.json, var_s3_p1.json | local, [V] |
| BPSAPITOU | BPS, "Ketentuan Penggunaan WebAPI BPS" (developer page) | https://webapi.bps.go.id/developer/ | sources/bps-webapi/developer.html | local, [V] |
| BPSTOU | BPS, "Term of Use" | https://www.bps.go.id/en/term-of-use | sources/bps-terms/terms_en.html | local, [V] |
| BPS702en | BPS, "Understanding the Differences in Poverty Rates Reported by the World Bank and Statistics Indonesia (BPS)", 1–2 May 2025 | https://www.bps.go.id/en/news/2025/05/02/702/memahami-perbedaan-angka-kemiskinan-versi-bank-dunia-dan-bps.html | sources/bps-news/news702_en.html (and _id) | local, [V] |
| BPSSULBAR | BPS Sulawesi Barat, "BPS Sulbar Affirms Commitment to Transparency Despite Postponement of Poverty Data Release", 15 Jul 2025 | https://sulbar.bps.go.id/en/news/2025/07/15/426/bps-sulbar-tegaskan-komitmen-keterbukaan-meski-rilis-kemiskinan-ditunda.html | sources/bps-news/sulbar_20250715.html | local, [V] |
| BPS539 | BPS, "Sosialisasi Hasil SBH 2022: Perubahan Tahun Dasar IHK", 12 Dec 2023 | https://www.bps.go.id/en/news/2023/12/12/539/sosialisasi-hasil-sbh-2022--perubahan-tahun-dasar-ihk.html | sources/bps-news/news539_en.html | local, [V] |
| SILASTIK | BPS Silastik login page | https://silastik.bps.go.id/v3/index.php/site/login/ | sources/bps-terms/silastik.html | local, [V] |
| WBFS25 | World Bank, factsheet "Updated global poverty lines: Indonesia", 13 Jun 2025 | https://www.worldbank.org/en/news/factsheet/2025/06/13/updated-global-poverty-lines-indonesia | sources/wb/factsheet_20250613_idn.html | local, [V] |
| WBMPO26 | World Bank, Macro Poverty Outlook, Indonesia, October 2026 | https://thedocs.worldbank.org/en/doc/c6aceb75bed03729ef4ff9404dd7f125-0500012021/related/mpo-idn.pdf | sources/wb/mpo-idn.pdf (4e27ad55…) | local, [V] |
| WBPEB24 | World Bank, Poverty & Equity Brief, Indonesia, October 2024 | https://documents1.worldbank.org/curated/en/099124001062512710/pdf/IDU1bc79f79214c1314c0d19a351de1a45668677.pdf | sources/wb/doc_099124001062512710.pdf | local, [V] |
| WBPA23 | World Bank (2023), "Indonesia Poverty Assessment – Pathways Towards Economic Security" (executive summary file) | https://documents1.worldbank.org/curated/en/099050123031525009/pdf/P17567403dbd0904f09f1e07010a89fb9cf.pdf | sources/wb/pa2023_en.pdf | local, [V] |
| WBBLOG25 | World Bank Data Blog, "June 2025 global poverty update from the World Bank: 2021 PPPs…", Jun 2025 | https://blogs.worldbank.org/en/opendata/june-2025-global-poverty-update-from-the-world-bank--2021-ppps-a | sources/wb/blog_june2025_update.html | local, [V] |
| WBLINES21 | World Bank Data Blog, "The World Bank's new global poverty lines in 2021 prices", Jun 2025 | https://blogs.worldbank.org/en/opendata/the-world-bank-s-new-global-poverty-lines-in-2021-prices | sources/wb/blog_new_lines_2021.html | local, [V] |
| WBCAT | World Bank Data Catalog, "Poverty and Equity Database (Poverty and Inequality Platform)" | https://datacatalog.worldbank.org/search/dataset/0038020/poverty-and-equity-database-poverty-and-inequality-platform | sources/wb/datacatalog_0038020.html | local, [V] |
| PIPCIT | PIP API citation endpoint | https://api.worldbank.org/pip/v1/citation?version=20260922_2021_01_02_PROD | probes/pip_citation.json | local, [V] |
| TEMPO260908 | Tempo English (Anastasya Lavenia Yudi), "How far has BPS progressed in revising Indonesia's poverty standard?", 8 Sep 2026, read via the APSN repost | https://en.tempo.co/read/2119158/how-far-has-bps-progressed-in-revising-indonesias-poverty-standar (repost: https://www.asia-pacific-solidarity.net/news/2026-09-08/how-far-has-bps-progressed-revising-indonesias-poverty-standard.html) | sources/news/apsn_20260908.html | local, [V] |
| TEMPO250816 | Tempo English, "Celios to file UN audit request over BPS poverty line data…", 16 Aug 2025, via APSN | https://www.asia-pacific-solidarity.net/news/2025-08-16/celios-file-un-audit-request-over-bps-poverty-line-data-cites-malaysian-precedent.html | sources/news/apsn_20250816_celios.html | local, [V] |
| TEMPO250203 | Tempo English, "Indonesia's poverty rate falls, but inequality rises: LPEM FEB UI", Feb 2025, via APSN | https://www.asia-pacific-solidarity.net/news/2025-02-06/indonesias-poverty-rate-falls-inequality-rises-lpem-feb-ui.html | sources/news/apsn_20250206_lpem.html | local, [V] |
| JG250613 | Jakarta Globe (Erfan Maruf, Heru Andriyanto), "Indonesia prepares new poverty line formula to align with global standards", 13 Jun 2025, via APSN | https://www.asia-pacific-solidarity.net/news/2025-06-13/indonesia-prepares-new-poverty-line-formula-align-global-standards.html | sources/news/apsn_20250613.html | local, [V] |
| DETIK250725 | detikFinance, "Cara Hitung Orang Miskin di RI Mau Diganti, Ini Bocorannya", 25 Jul 2025 | https://finance.detik.com/berita-ekonomi-bisnis/d-8029961/cara-hitung-orang-miskin-di-ri-mau-diganti-ini-bocorannya | sources/news/detik_8029961.html | local, [V] |
| IT250610 | Investortrust, "Anggota DEN Paparkan Usulan dan Hambatan Revisi Garis Kemiskinan Indonesia", 10 Jun 2025 | https://investortrust.id/macro/68960/anggota-den-paparkan-usulan-dan-hambatan-revisi-garis-kemiskinan-indonesia | sources/news/investortrust_68960.html | local, [V] |
| MP241231 | MerahPutih (Ikhsan Aryo Digdo), "Kepala Bappenas Sebut RPJMN Targetkan 0 Persen Kemiskinan Ekstrem pada 2026", 31 Dec 2024 | https://www.merahputih.com/post/amp/kepala-bappenas-sebut-rpjmn-targetkan-0-persen-kemiskinan-ekstrem-pada-2026 | sources/news/merahputih_20241231.html | local, [V] |
| KONTAN250528 | Kontan, "CELIOS Kritik Metodologi Pengukuran Kemiskinan BPS, Dinilai Usang dan Tidak Relevan", May 2025 | https://nasional.kontan.co.id/news/celios-kritik-metodologi-pengukuran-kemiskinan-bps-dinilai-usang-dan-tidak-relevan | sources/news/kontan_celios.html | local, [V] |
| PRIEBE14 | Priebe, "Official Poverty Measurement in Indonesia since 1984: A Methodological Review", BIES 50(2):185–205 (2014), abstract | https://ideas.repec.org/a/taf/bindes/v50y2014i2p185-205.html | sources/lit/priebe2014_repec.html | local, [V] |
| PRADHAN00 | Pradhan, Suryahadi, Sumarto, Pritchett, "Measurements of poverty in Indonesia: 1996, 1999, and beyond", World Bank PRWP 2438 (2000), abstract | https://ideas.repec.org/p/wbk/wbrwps/2438.html | sources/lit/pradhan2000_repec.html | local, [V] |
| SMERU03 | Suryahadi, Sumarto, Pritchett, "Evolution of Poverty During the Crisis in Indonesia", Asian Economic Journal 17(3) (2003), abstract | https://ideas.repec.org/a/bla/asiaec/v17y2003i3p221-241.html | sources/lit/smeru2003_repec.html | local, [V] |
| FAOIDN | FAO Indonesia, "On World Food Day, FAO calls for collective actions to deliver healthy food for all Indonesians", Jakarta, 16 Oct 2025 | https://www.fao.org/indonesia/news/detail/on-world-food-day--fao-calls-for-collective-actions-to-deliver-healthy-food-for-all-indonesians/en | sources/lit/fao_idn_wfd.html | local, [V] |
| ARXIV2509 | "Healthy diets are affordable but often displaced by other foods in Indonesia", arXiv 2509.20203 (2025), abstract | https://arxiv.org/abs/2509.20203 | sources/lit/arxiv_2509.20203.html | local, [V] |
| — | Bisnis, "Sempat Tunda Rilis Data Kemiskinan, BPS Sebut Kini Ikuti Standar Bank Dunia", 25 Jul 2025 | https://ekonomi.bisnis.com/read/20250725/9/1896365/sempat-tunda-rilis-data-kemiskinan-bps-sebut-kini-ikuti-standar-bank-dunia | 403 | [T]/[S] |
| — | TNP2K WP 48 (Jan 2020), "Measurement of Poverty Line in Indonesia: Theoretical Review and Proposed Improvements" | https://tnp2k.go.id/downloads/measurement-of-poverty-line-in-indonesia-theoretical-review-and-proposed-improvements | unreachable | [T]/[S] |
| — | April 2026 MPO coverage (64.2% for 2026) | https://data.goodstats.id/statistic/bank-dunia-64-penduduk-indonesia-berada-di-bawah-standar-kemiskinan-global-pada-2026-lFqgQ | not fetched | [S] |

Never fetched, by rule: antaranews.com, which appeared in search results.

---

## 7. Quote check

`scripts/check_quotes.py` reads this file. It finds every quote that is tagged [V] and followed by a source key in brackets, reduces the quote and the saved text to letters and digits after dropping watermark lines, and confirms the quote appears. Result of the last run is given in the final message of this track. Command:

```sh
python3 -I <scratch>/measurement/scripts/check_quotes.py ~/Documents/MyWork/Demo/demo-lab/docs/poverty/research/measurement.md
```

---

## Decisions for the owner

- **D1 Headline pairing.** Show BPS March 2025 (8.47%) beside the World Bank's 2025 actual figures, same survey year? Or BPS March 2026 (8.07%), latest, with the year difference said? Recommended: the same-year pairing for the comparison, and the latest BPS figure in the opening line.
- **D2 Vintage freeze and a BPS method change.** Freeze on the 5 August 2026 BPS release and PIP 20260922. If BPS publishes a new method before the page ships, add it as a second labelled series.
- **D3 Wait for the 2026 regency data?** They are expected around the end of November 2026, judging by the last six editions. This matters for question 3 and the regency line spread in question 2.
- **D4 One conversion between rupiah and PPP dollars.** Recommended: PIP's own `ppp` and `cpi` tables for computations, with the joint statement's published equivalents quoted for display.
- **D5 Which "extreme poverty".** BPS's $2.15 (2017 PPP), last published March 2025, or the World Bank's $3.00 (2021 PPP)? The government's 0% target needs one of them.
- **D6 Pace windows and metric.** The windows in section 3 follow PIP's spells. The primary metric is points per year; percent of the level per year is shown beside it.
- **D7 The healthy-diet comparison (C2-1).** Keep it only if the cost-of-diet data's licence allows display.
