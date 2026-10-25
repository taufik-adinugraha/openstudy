# Distribution and wealth: research for "Is Indonesia's 5% growth real?"

Research for the GDP case revamp (`cases/gdp-crosscheck`), covering the distribution-and-wealth questions.
Sources retrieved 2026-10-25. BPS tables came from the BPS WebAPI. Its key sits in `demo-lab/.env` as
`BPS_API_KEY` and appears in URLs below only as `{KEY}`. Downloaded files are kept in
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/gdp-research/distribution/`,
a temporary folder, so re-fetch before relying on them.

How to read this file:

- Every figure gives the number, unit and period; the source (publisher, title, date); the URL; and a
  verbatim quote. A quote is either the sentence or the table cell exactly as served.
- Some World Bank PDFs have a two-column text layer that jumbles sentences. Where we had to rebuild a sentence
  from that layer, it is marked **[reconstructed]** and should be checked against the PDF page.
- **[our computation]** marks a number we derived from published inputs. The inputs and the formula are given.
- **[unverified]** marks a figure we saw only in a search summary or a headline and could not read in full.
- Indonesian quotes keep the source's own spelling, typos included (marked *sic*).

## Terms used once and then assumed

- **Susenas**: BPS's National Socio-Economic Survey of households. It measures *consumption* (spending), not
  income. It runs in March every year, and some years also in September.
- **Sakernas**: BPS's labour force survey. It now runs quarterly: February, May, August and November.
- **Gini index (Gini ratio)**: a measure of inequality from 0 (everyone equal) to 1 (one person has everything).
  BPS's Gini is computed on Susenas consumption per person.
- **Decile**: one tenth of the population, ranked from poorest (decile 1) to richest (decile 10).
- **Growth incidence**: how fast consumption grew for each decile or percentile over a period. If the poorest
  grew faster than the richest, growth was "pro-poor".
- **Poverty line**:
  - BPS's national line is a "cost of basic needs" line: the spending needed for food plus basic non-food
    items, set per province and for urban and rural areas.
  - The World Bank's international lines are fixed dollar amounts at **PPP**, purchasing power parity. This
    is a conversion that equalises what a dollar buys across countries. Current lines use 2021 PPPs: $3.00,
    $4.20 and $8.30 a day.
- **GRDP (PDRB)**: gross regional domestic product, a province's GDP.
  - ADHB is at current prices; ADHK is at constant 2010 prices.
  - GRDP counts output produced in a province, including profits that flow to owners elsewhere.
- **Labour share**: the share of GDP paid to workers, the rest going to capital (profits, rents, interest).
- **Informal employment**: work without a formal contract or social-security registration (BPS uses the SDG
  8.3.1 definition).
- **Free float**: the share of a listed company's shares that the public can trade.
- **Petani gurem**: farming households that operate less than 0.5 hectare.
- **HGU**: *Hak Guna Usaha*, a plantation-land use right granted mostly to companies.
- **Wealth Gini**: the Gini index applied to net wealth (assets minus debts) instead of consumption.

---

## 1. Summary (10 lines)

1. **Official inequality is falling.** BPS's consumption Gini went from 0.414 (Sep 2014 peak) to 0.363 (Sep 2025) and was 0.368 in Mar 2026. The bottom 40%'s share of spending rose from 18.41% (Sep 2024) to 19.28% (Sep 2025).
2. **Growth incidence changed shape over time** [our computation from World Bank PIP Susenas deciles]:
   - 2005–2010 was top-heavy: the richest decile grew 6.1%/yr, the poorest 1.3%/yr.
   - 2015–2019 favoured the middle; the top decile lagged at 1.5%/yr.
   - 2019–2025 was U-shaped: deciles 8–9 grew slowest (about 1.6–1.7%/yr) and the poorest decile fastest (4.2%/yr).
3. **The middle class shrank on both available definitions.** BPS: 57.33m → 47.85m people, 2019–2024. LPEM UI: about 60m → 52m, 2018–2023. Over the same years the "aspiring middle class" grew.
4. **Poverty depends on the line.** On BPS's national line it fell from 9.22% (Sep 2019) to 8.07% (Mar 2026). On the World Bank's $8.30 (2021 PPP) line it was 64.1% in 2025. On 10 Sep 2026 BPS and the World Bank issued a joint statement saying each measure fits its own purpose.
5. **Surveys miss the top.** WID puts the top 1%'s share of pre-tax national income at 17.85% (2018) and the top 10%'s at 46.86%. The ILO's modelled labour share of GDP fell from 61.4% (2014) to 58.4% (2025).
6. **Wages roughly kept pace with prices, no more.** BPS's average employee wage was Rp2.91m (Aug 2019) and Rp3.33m (Aug 2025), +14% nominal over six years. From Aug 2024 to Aug 2025 wages rose 1.94% against 2.31% inflation. Informal employment was 57.8% in 2025.
7. **Regions: little change for Java, big growth in the nickel provinces.**
   - Java's share of GRDP was 57.3% in 2010 and 56.9% in 2025. Sulawesi rose from 5.2% to 7.2% on nickel.
   - North Maluku grew 34.17% in 2025, and poverty fell fastest in the nickel regencies (Halmahera Tengah 14.12% → 9.16%, 2019–2025).
   - Poverty in Halmahera Tengah, Halmahera Timur and Morowali is still above the national 8.47% (Mar 2025).
8. **Business: the official MSME shares lack a documented method.** The claims (64.2m units, 61.07% of GDP, 97% of jobs) come from the SME ministry via the economic coordinating ministry. BPS's 2016 economic census counted 26.71m non-farm businesses, 98.33% of them micro or small. No source we read documents how the 61% GDP share is computed.
9. **Wealth is concentrated on every measure we found.**
   - Forbes' top 50 held $306bn in 2025, about 21% of 2025 GDP [our computation].
   - Accounts above Rp5bn hold 57.80% of bank deposits (Aug 2026), while 98.93% of accounts hold Rp100m or less.
   - UBS (end-2022, via Wikipedia): wealth Gini 78.0, median wealth $4,819 per adult.
   - Smallholder (<0.5 ha) households rose to 16.89m in 2023.
   - CELIOS (2026): the top 50 own as much as 55m people.
10. **Biggest gaps:**
    - why the Gini fell 0.012 in one semester (Mar → Sep 2025);
    - UBS's 2026 figures from the primary report;
    - WID after 2018;
    - share-market concentration data from IDX;
    - the MSME GDP method;
    - any BPS middle-class update after 2024.

---

## 2. Question 1: Is growth broad-based, or carried by a few?

### 2.1 Gini index over time (BPS, consumption-based)

Source: BPS, table "Gini Ratio Menurut Provinsi dan Daerah" (WebAPI var 98), retrieved 2026-10-25.
- Table page: `https://www.bps.go.id/id/statistics-table/2/OTgjMg==/gini-ratio-menurut-provinsi-dan-daerah.html`
- WebAPI: `https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/98/th/{year-1900}/key/{KEY}/`

The table note says (verbatim): "Tahun 2002, Susenas Modul Konsumsi reguler … Tahun 2006-2010, Susenas Panel
(Maret) … Tahun 2011-2016, Susenas Modul Konsumsi (Maret dan September)".

National Gini, urban + rural (the cell values are exactly as served by the API):

| Period | Gini | Period | Gini |
|---|---|---|---|
| 2002 (annual) | 0.341 | 2019 Sep | 0.38 |
| 2005 (annual) | 0.355 | 2020 Sep | 0.385 |
| 2007 (annual) | 0.376 | 2021 Sep | 0.381 |
| 2010 Mar | 0.378 | 2022 Sep | 0.381 |
| 2011 Mar | 0.41 | 2023 Mar | 0.388 (no Sep 2023 release) |
| 2014 Sep | 0.414 (peak) | 2024 Mar / Sep | 0.379 / 0.381 |
| 2015 Mar | 0.408 | 2025 Mar / Sep | 0.375 / 0.363 |
| 2017 Sep | 0.391 | 2026 Mar | 0.368 |

Verbatim from the BPS press releases (BRS). The abstract text comes from the WebAPI pressrelease endpoint:
`https://webapi.bps.go.id/v1/api/view/model/pressrelease/lang/ind/domain/0000/id/{brs_id}/key/{KEY}/`.

- **0.363, Sep 2025.** BRS 167899, released 2026-02-05: "Pada September 2025, tingkat ketimpangan pengeluaran penduduk Indonesia yang diukur menggunakan gini ratio adalah sebesar 0,363."
  - Same release: "Gini ratio di daerah perkotaan pada September 2025 tercatat sebesar 0,383; turun dibanding gini ratio Maret 2025 yang sebesar 0,395 dan gini ratio September 2024 yang sebesar 0,402."
  - Same release: "Gini ratio di daerah perdesaan pada September 2025 tercatat sebesar 0,295; …"
- **0.368, Mar 2026.** BRS 167934, released 2026-08-05: "Pada Maret 2026, tingkat ketimpangan pengeluaran penduduk Indonesia yang diukur menggunakan gini ratio adalah sebesar 0,368."
- **0.375, Mar 2025.** BRS 149612, released 2025-07-25: "Pada Maret 2025, tingkat ketimpangan pengeluaran penduduk Indonesia yang diukur menggunakan gini ratio adalah sebesar 0,375."
- **0.381, Sep 2024.** BRS 149577, released 2025-01-15: "Pada September 2024, tingkat ketimpangan pengeluaran penduduk Indonesia yang diukur menggunakan gini ratio adalah sebesar 0,381."

BPS also reports the bottom 40% share of total spending (the World Bank inequality measure):

| Period | Bottom 40% share | BRS | Verbatim quote |
|---|---|---|---|
| Sep 2024 | 18.41% | 149577 | "Berdasarkan ukuran ketimpangan Bank Dunia, pada September 2024, distribusi pengeluaran pada kelompok penduduk 40 persen terbawah adalah sebesar 18,41 persen." |
| Mar 2025 | 18.65% | 149612 | "… pada Maret 2025, distribusi pengeluaran pada kelompok penduduk 40 persen terbawah adalah sebesar 18,65 persen." |
| Sep 2025 | 19.28% | 167899 | "Berdasarkan ukuran ketimpangan Bank Dunia, pada September 2025, distribusi pengeluaran pada kelompok penduduk 40 persen terbawah adalah sebesar 19,28 persen." |
| Mar 2026 | 19.22% | 167934 | "Berdasarkan ukuran ketimpangan Bank Dunia, pada Maret 2026, distribusi pengeluaran pada kelompok penduduk 40 persen terbawah adalah sebesar 19,22 persen." |

**Caveats, each from its source:**

- **Method break before 2010.** Yusuf, Sumner & Rum (2014), "Twenty Years of Expenditure Inequality in Indonesia, 1993–2013", *Bulletin of Indonesian Economic Studies* 50(2), https://doi.org/10.1080/00074918.2014.939937. Abstract (via OpenAlex): "In doing so, we note that the central statistics agency, Badan Pusat Statistik (BPS), used grouped data for its estimates of inequality until 2009 and that this underestimated inequality up to then."
  - So part of the 2010 → 2011 jump (0.378 → 0.41) reflects a change of method, not only a change in inequality.
- **Under-coverage of the rich.** World Bank (2015/2016), *Indonesia's Rising Divide*, http://documents.worldbank.org/curated/en/267671467991932516/pdf/106070-WP-PUBLIC-Indonesias-Rising-Divide-English.pdf. Text layer: "Even this elevated … level, however, is likely to be underestimated" **[reconstructed]**.
- **The Sep 2025 fall is unexplained.** The fall from 0.375 to 0.363 is the largest one-semester drop since 2011 (Mar → Sep 2011: 0.41 → 0.388), on our reading of var 98. We found no BPS explanation of what drove it. See Open questions.

### 2.2 Growth incidence by decile, 2000s–2020s

**Source.** World Bank, Poverty and Inequality Platform (PIP) API, version `20260922_2021_01_02_PROD`
(release of 22 Sep 2026, 2021 PPPs). These are Indonesia national rows, survey SUSENAS, welfare type
consumption, mostly microdata.
- Query: `https://api.worldbank.org/pip/v1/pip?country=IDN&year=all&povline=3&fill_gaps=false&format=csv`
- Licence: CC BY 4.0.

**Inputs.** Verbatim cells for the 2025 row: `mean=8.754792557633` (2021 PPP $ per person per day),
`decile1=0.035132904345`, `decile10=0.286814625123`, `gini=0.344346887635`. For 2019:
`mean=7.508056773292`, `decile1=0.032078319756`, `decile10=0.278449472287`.

**Method [our computation].**
- Mean consumption of decile *d* in year *t* = mean_t × share_{d,t} × 10.
- Annualised growth = (m_{d,b}/m_{d,a})^(1/(b−a)) − 1.
- PIP flags comparability spells (2002–2004, 2005–2010, 2011–2014, 2015–2025). The table uses only periods inside one spell.

Annualised real consumption growth, % per year:

| Period (spell) | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | D9 | D10 | Overall mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2005–2010 | 1.33 | 1.22 | 1.28 | 1.70 | 2.23 | 2.96 | 3.74 | 4.34 | 5.08 | **6.09** | 3.94 |
| 2011–2014 | 3.20 | 3.02 | 2.79 | 2.77 | 3.11 | 3.26 | 3.63 | 3.76 | 4.15 | 4.39 | 3.76 |
| 2015–2019 | 5.22 | 5.58 | 5.92 | 5.87 | 5.83 | 6.18 | 6.62 | 6.63 | 5.76 | **1.46** | 4.68 |
| 2019–2022 | 2.80 | 2.70 | 2.41 | 2.12 | 1.67 | 1.09 | 0.44 | **0.09** | 0.89 | 3.18 | 1.77 |
| 2019–2025 | **4.16** | 3.83 | 3.45 | 3.05 | 2.71 | 2.38 | 1.97 | 1.61 | 1.67 | 3.10 | 2.59 |
| 2022–2025 | **5.54** | 4.97 | 4.50 | 3.99 | 3.77 | 3.68 | 3.52 | 3.15 | 2.45 | 3.02 | 3.43 |

What the table says, in plain words:

- **2005–2010.** The richer the decile, the faster it grew.
- **2011–2014.** Growth was still mildly top-heavy.
- **2015–2019.** Every decile except the richest grew about 5–6.6% a year. The richest grew 1.5%.
- **2019–2025.** The pattern is a U: the poorest and the richest deciles grew faster than deciles 6–9.
- **2019–2022.** This includes the pandemic. Deciles 7–9 barely grew in real terms (0.1–0.9%/yr).

**Corroboration.**
- World Bank, *Indonesia's Rising Divide* (report dated March 2016 in the World Bank repository; launched December 2015), same URL as above. Verbatim: "Between 2003 and 2010, consumption per person for the richest 10 percent of Indonesians grew at over 6 percent per year after adjusting for inflation, but grew at less than 2 percent per year for the poorest 40 percent."
- World Bank (May 2023), *Indonesia Poverty Assessment: Pathways Towards Economic Security*, http://documents.worldbank.org/curated/en/099041923101015385/pdf/P17567409bd69f01809b940840b40608e56.pdf. Figure ES3 title: "Annualized consumption growth (by percentile) became more pro-poor from 2011 onwards" **[reconstructed: the text layer interleaves two columns]**.

**Caveats.**
- PIP deflates consumption with consumer prices, a spatial price adjustment and PPPs. Its Gini (0.344 in 2025) is therefore lower than BPS's nominal Gini (0.375, Mar 2025).
- PIP uses only the March survey.
- Susenas under-records the richest households, so "D10" is the richest *surveyed* tenth.
- These are snapshots of different households each year (not a panel). "Decile 1 grew 4%" means the poorest tenth in 2025 consumed 4%/yr more than the poorest tenth in 2019. It does not mean the same people did.

### 2.3 The World Bank's "Indonesia's Rising Divide" (2015) and "Aspiring Indonesia" (2019)

**Rising Divide.** World Bank; working-paper record dated 2015-11-01 (executive summary) and 2016-03-01 (full
report).
- Full report: http://documents.worldbank.org/curated/en/267671467991932516/pdf/106070-WP-PUBLIC-Indonesias-Rising-Divide-English.pdf
- Text: http://documents.worldbank.org/curated/en/267671467991932516/text/106070-WP-PUBLIC-Indonesias-Rising-Divide-English.txt

Quotes:
- **Who benefited:** "However, growth over the past decade has primarily benefited the richest 20 percent and left the remaining 80 percent of the population—about 205 million people—behind." **[reconstructed]**
- **The Gini rise:** "In Indonesia, the Gini coefficient increased from 30 points in 2000—relatively moderate by international standards—to 41 points in 2014, a fairly sharp increase over that period of time." **[reconstructed]**
- **Method:** the report uses Susenas consumption. It argues that inequality is driven by unequal opportunity, unequal jobs, wealth concentration and weak shock protection. That is a paraphrase; its section titles include "inequality of opportunity".

**Aspiring Indonesia — Expanding the Middle Class.** World Bank, September 2019 (web page dated 30 January
2020).
- PDF: http://documents.worldbank.org/curated/en/519991580138621024/pdf/Aspiring-Indonesia-Expanding-the-Middle-Class.pdf

Quotes:
- **52 million:** "The middle class has been growing faster than other groups; there are now at least 52 million economically secure Indonesians, or one Indonesian in every five." The text layer breaks the word as "Indone- sians".
- **115 million:** "… the aspiring middle class that includes the 115 million Indonesians – 45 percent of the population – who are no longer considered poor or vulnerable but have not yet been able to reach …" **[reconstructed]**
- **Definition, verbatim from the annex:**
  - "The 2008-10 panel data indicated a greater than 10 percent chance of being poor next year if this year’s consumption was below 1.5 times the poverty line (Rp 530,000)."
  - "Similarly, households above the vulnerability line but below 3.5 times the poverty line (Rp 1.2 million) had a greater than 10 percent chance of being below the vulnerability line next year."
- **The classes that follow.** By this definition:

  | Class | Spending per person, as a multiple of the poverty line |
  |---|---|
  | Poor | below 1× |
  | Vulnerable | 1–1.5× |
  | Aspiring middle class | 1.5–3.5× |
  | Middle class | 3.5–17× |
  | Upper class | above 17× |

  The 3.5–17× band is given verbatim in LPEM's Table A (below), which cites the World Bank.

### 2.4 The shrinking middle class, 2019–2024 (BPS and LPEM UI)

#### BPS

BPS presented these figures in late August 2024. We read them via detik.com, 30 Aug 2024 21:15 WIB, "Siapa Saja
Kelas Menengah di Indonesia? Ini Datanya",
https://finance.detik.com/berita-ekonomi-bisnis/d-7517424/siapa-saja-kelas-menengah-di-indonesia-ini-datanya/amp.
We found no primary BPS document.

- **47.85m middle-class people in 2024, 17.13% of the population.** Verbatim: "Badan Pusat Statistik (BPS) mencatat jumlah kelas menengah di Indonesia mencapai 47,85 juta jiwa pada 2024 atau setara dengan 17,13% proporsi masyarakat di Tanah Air."
- **Down 9.48m from 57.33m in 2019.** Verbatim: "Namun jumlah kelas menengah tersebut turun sebesar 9,48 juta jiwa selama periode 2019-2024, dari sebelumnya 57,33 juta jiwa."
- **Definition.** Verbatim:
  - "Pengelompokannya didasarkan pada kelas pengeluaran dengan garis kemiskinan Rp 582.932 per kapita."
  - "Untuk kelas menengah, ukurannya ialah pengeluarannya 3,5-17 kali garis kemiskinan atau pengeluarannya sekitar Rp 2,04 juta sampai Rp 9,90 juta per kapita per bulan."
- **Aspiring middle class and vulnerable [unverified].** The aspiring middle class rose from 128.85m to 137.50m, and the vulnerable group from 54.97m to 67.69m, 2019–2024. These appear in Bisnis.com, 29 Aug 2024, "Selama Periode Kedua Jokowi, 9,4 Juta Orang Kelas Menengah Turun Kasta", https://ekonomi.bisnis.com/read/20240829/9/1795180/selama-periode-kedua-jokowi-94-juta-orang-kelas-menengah-turun-kasta. That site refused automated reading, so we saw these numbers only in a search summary.
- **A detik slip.** Detik's second paragraph repeats 57.33m → 47.85m as "pekerja di sektor formal pada kelompok kelas menengah". That looks like a mislabel by the outlet; don't reuse it.
- **The two sides, as reported.**
  - The government side, as a headline: "9,4 Juta Kelas Menengah Turun Kasta, Jokowi: Terjadi di Semua Negara" (Bisnis.com/kabar24, 30 Aug 2024, https://kabar24.bisnis.com/read/20240830/15/1795592/94-juta-kelas-menengah-turun-kasta-jokowi-terjadi-di-semua-negara).
  - BPS's explanation: it pointed to the pandemic's scarring effect (search summary of Bisnis/ANTARA reporting) **[unverified wording]**.

#### LPEM FEB UI

Source: *Indonesia Economic Outlook Q3-2024*, chapter "Squeezed in the Middle", August 2024,
https://lpem.org/wp-content/uploads/2024/08/IEO-Q3-2024-EN.pdf.

- **Definition.** Verbatim: "The definition by the World Bank (2019) is based on economic vulnerability, wherein the middle class comprises those with less than a 10% chance of being poor or vulnerable in the future, given their current consumption."
  - Table A gives "(3.5-17 PL)" for the middle class and "(1.5-3.5xPL)" for the aspiring middle class.
  - Note: "LPEM FEB UI calculated class defition [*sic*] by classifying per-capita consumption according to city/regency level poverty line on each year".
  - LPEM therefore uses district poverty lines, while BPS (per detik) used one national line. This is one reason the two counts differ.
- **Size.** Verbatim:
  - "As of 2023, Indonesia's middle class includes approximately 52 million people, representing 18.8% of the total population."
  - "Between 2014 and 2018, the middle class expanded by over 21 million, rising from 39 million to 60 million people."
  - "During this period, the middle class's population share increased from 15.6% to 23.0%."
  - "Since then, the middle class has contracted by more than 8.5 million, bringing its current size to around 52 million and its share back to approximately 18.8%."
- **Consumption share.** Verbatim:
  - "In 2023, the combined consumption of the aspiring middle class and middle class groups accounted for a substantial 82.3% of total household consumption in Indonesia, with the aspiring middle class contributing 45.5% and the middle class 36.8%."
  - "In contrast, the middle class's share of consumption has decreased from 41.9% during the same period." (that is, 2018 → 2023)
- **Aspiring middle class.** Verbatim:
  - "In 2014, this group represented approximately 45.8% of the population or around 115 million people."
  - "By 2023, their numbers had risen to 53.4%, equivalent to about 144 million people, meaning that over half of Indonesia's population now falls into this category."

**Where BPS and LPEM differ:** start year (2019 vs 2018), end year (2024 vs 2023), poverty line (national vs
district), and level (47.85m vs 52m). They agree on direction: the middle class shrank and the aspiring middle
class grew. Our growth-incidence table points the same way. Deciles 7–9, roughly where the middle class
sits, had the slowest consumption growth, 2019–2025.

### 2.5 Top income shares (WID) and the labour share of GDP

#### World Inequality Database (WID)

We read the WID series through Our World in Data (OWID). The metadata citation reads verbatim: "World
Inequality Database (WID.world) (2026) – with major processing by Our World in Data." OWID last updated the
data on 2026-06-18.
- Top 1%: https://ourworldindata.org/grapher/income-share-top-1-before-tax-wid.csv?country=IDN&csvType=full (redirects to `incomes-of-the-richest.csv?quantile=richest_1pct&welfare_type=before_tax…`)
- Top 10%: https://ourworldindata.org/grapher/income-share-top-10-before-tax-wid.csv?country=IDN&csvType=full

The measure is the share of pre-tax national income.

| Year | Top 1% share | Verbatim CSV row (column "Share (richest 1%, before tax)") | Top 10% share | Verbatim CSV row (column "Share (richest decile, before tax)") |
|---|---|---|---|---|
| 2000 | 13.70% | `Indonesia,IDN,2000,13.7` | 38.84% | `Indonesia,IDN,2000,38.84` |
| 2010 | 16.36% | `Indonesia,IDN,2010,16.36` | 42.96% | `Indonesia,IDN,2010,42.96` |
| 2018 | 17.85% | `Indonesia,IDN,2018,17.85` | 46.86% | `Indonesia,IDN,2018,46.86` |

(The 1996 peak before the crisis was 19.51% for the top 1% and 48.23% for the top 10%.)

**Method and caveats.**
- WID combines household surveys, tax data and national accounts, so its income shares include income that surveys miss. In Indonesia's case much of the top share is imputed.
- The OWID extract stops at 2018. WID's own site may show later, extrapolated years [unverified].
- Peer-reviewed background: Leigh & van der Eng, "Top Incomes in Indonesia, 1920–2004" (SSRN 2007; https://doi.org/10.2139/ssrn.963537). Abstract (via OpenAlex), verbatim with its typo: "Where comparable data are available, top in come [*sic*] shares in Indonesia are generally higher than in other countries, a finding that is at odds with the view that Indonesia is a relatively egalitarian society."

#### Labour share of GDP

Source: ILO modelled estimates (May 2025), SDG indicator 10.4.1, via OWID,
https://ourworldindata.org/grapher/labor-share-of-gdp.csv?country=IDN&csvType=full. The metadata citation
reads verbatim: "International Labour Organization – with minor processing by Our World in Data. “10.4.1 -
Labour share of GDP (%) - SL_EMP_GTOTL” [dataset]. International Labour Organization, “ILO modelled estimates,
May 2025” [original data]."

| Year | Labour share of GDP | Verbatim row |
|---|---|---|
| 2014 | 61.4% | `Indonesia,IDN,2014,61.4` |
| 2019 | 58.4% | `Indonesia,IDN,2019,58.4` |
| 2022 | 58.1% | `Indonesia,IDN,2022,58.1` |
| 2025 | 58.4% | `Indonesia,IDN,2025,58.4` |

**Caveat.** The ILO adds an imputed wage for the self-employed, who are a very large group in Indonesia. That
makes the figure model-dependent. BPS does not publish an income-side GDP split each year; the input-output
tables carry one but were not fetched.

### 2.6 Real wages, minimum wages, informality (Sakernas)

#### Average net wage of employees ("rata-rata upah buruh")

Source: BPS *Keadaan Ketenagakerjaan* releases, abstracts from the WebAPI.

| Period | Rp million per month | BRS (date) | Verbatim |
|---|---|---|---|
| Aug 2019 → Aug 2020 | 2.91 → 2.76 | 910 (2020-11-05) | "Rata-rata Upah Buruh setahun terakhir turun 5,20 persen dari 2,91 juta menjadi 2,76 juta rupiah." |
| Aug 2022 → Aug 2023 | 3.07 → 3.18 | 65953 (2023-11-06) | "Rata-rata upah buruh dari Agustus 2022 ke Agustus 2023 naik 3,50 persen dari 3,07 juta rupiah menjadi 3,18 juta rupiah." |
| Aug 2024 → Aug 2025 | 3.27 → 3.33 | 152696 (2025-11-05) | "Rata-rata upah buruh dari Agustus 2024 ke Agustus 2025 tumbuh 1,94 persen dari 3,27 juta rupiah menjadi 3,33 juta rupiah." |
| May 2026 | 3.39 | 169926 (2026-08-05) | "Rata-rata upah buruh pada Mei 2026 sebesar 3,39 juta rupiah." |

- **Inflation over the same year.** BRS 151723 (2025-09-01): "Pada Agustus 2025 terjadi inflasi year-on-year ( y-on-y ) sebesar 2,31 persen dengan Indeks Harga Konsumen (IHK) sebesar 108,51."
  - So the average real wage fell by about 0.4% from Aug 2024 to Aug 2025 [our computation: 1.0194/1.0231 − 1].
- **Aug 2019 → Aug 2025.** The nominal wage rose 14.4% [our computation: 3.33/2.91 − 1].
  - Cumulative consumer-price inflation over those six years was roughly 16% **[unverified: from memory of annual August rates; recompute from the BPS CPI series]**. If confirmed, the average real wage was slightly lower in 2025 than in 2019.
- **Caveats.**
  - BRS 910 says the Aug 2019 figure was revised for new population weights (SUPAS 2015).
  - These are employees only. The self-employed and casual workers are not in this average.
- **Gender gap, Aug 2024 (BRS 68333):** "Rata-rata upah buruh laki-laki sebesar 3,54 juta rupiah sedangkan rata-rata upah buruh perempuan sebesar 2,77 juta rupiah."

#### Minimum wages

- **National average provincial minimum wage (UMP), BPS var 220** (source note: Kementerian Ketenagakerjaan): Rp1,790,342 (2015) → Rp2,455,662 (2019) → Rp2,672,371 (2020). The national row stops at 2020 in this table.
- **UMP 2025: +6.5%.** CNN Indonesia, 17 Dec 2025, https://www.cnnindonesia.com/ekonomi/20251217055355-92-1307613/prabowo-teken-pp-pengupahan-ini-formula-ump-2026. Verbatim: "Nilai kenaikan UMP 2025 yang ditetapkan adalah sebesar 6,5 persen." (citing Permenaker 16/2024)
- **UMP 2026 formula.** Same article, verbatim: "Dalam beleid teranyar, Prabowo memutuskan formula kenaikan upah sebesar Inflasi + (Pertumbuhan Ekonomi x Alfa) dengan rentang koefisien Alfa 0,5-0,9."
  - The realised average 2026 increase was not found. See Open questions.

#### Informality

Source: BPS var 2153, "Proporsi Lapangan Kerja Informal Menurut Provinsi" (Sakernas, SDG 8.3.1). National cells:

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| 56.98 | 55.88 | 60.47 | 59.45 | 59.31 | 59.11 | 57.95 | 57.8 |

BRS 68333 (2024-11-05), verbatim: "Pada Agustus 2024 sebanyak 60,81 juta orang (42,05 persen) bekerja pada
kegiatan formal, naik sebesar 1,16 persen poin dibanding Agustus 2023."

### 2.7 Poverty: national line and World Bank lines

#### National line

Source: BPS var 192, "Persentase Penduduk Miskin (P0) Menurut Provinsi dan Daerah"; national row, urban +
rural:

| Period | 2007 | 2010 | 2014 Sep | 2019 Sep | 2020 Sep | 2022 Sep | 2023 Mar | 2024 Mar | 2024 Sep | 2025 Mar | 2025 Sep | 2026 Mar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Poverty rate, % | 16.58 | 13.33 | 10.96 | 9.22 | 10.19 | 9.57 | 9.36 | 9.03 | 8.57 | 8.47 | 8.25 | 8.07 |

- **BRS 167857 (2026-08-05):**
  - "Persentase penduduk miskin pada Maret 2026 sebesar 8,07 persen, menurun 0,18 persen poin terhadap September 2025 dan menurun 0,40 persen poin terhadap Maret 2025."
  - "Jumlah penduduk miskin pada Maret 2026 sebesar 22,93 juta orang, menurun 0,43 juta orang terhadap September 2025 dan menurun 0,92 juta orang terhadap Maret 2025."
- **BRS 167822 (2026-02-05):** "Persentase penduduk miskin pada September 2025 sebesar 8,25 persen, menurun 0,22 persen poin terhadap Maret 2025 dan menurun 0,32 persen poin terhadap September 2024."
- **Extreme poverty, first published July 2025.** BPS news 731 (2025-07-25), "Tingkat Kemiskinan Kembali Menurun":
  - "Kemiskinan ekstrem Indonesia pada Maret 2025 tercatat sebesar 0,85 persen atau 2,38 juta orang."
  - "Kondisi ini lebih baik dibanding Maret 2024, dimana kemiskinan ekstrem tercatat 1,26 persen atau sekitar 3,56 juta orang."
  - Reports say BPS used the World Bank's new $3.00 line for this **[unverified]**.

#### World Bank lines

Source: PIP API (above), poverty headcount by line, 2021 PPPs.

| Year | $3.00/day | $4.20/day | $8.30/day | Verbatim cells (`headcount`) |
|---|---|---|---|---|
| 2019 | 10.85% | 28.25% | 70.40% | 0.108502119087 / 0.282537328767 / 0.703987495852 |
| 2024 | 5.39% | 19.75% | 68.12% | 0.053940584543 / 0.197538032206 / 0.681167111458 |
| 2025 | 3.69% | 15.53% | 64.09% | 0.036915572334 / 0.155250530447 / 0.640888414443 |

#### How the 2025 line revision was received

1. **April 2025, old lines.** The World Bank's *Macro Poverty Outlook* used $6.85 (2017 PPP). BPS's explainer (BPS news 702, 2025-05-02, "Memahami Perbedaan Angka Kemiskinan versi Bank Dunia dan BPS") says:
   - "Awal April 2025, Bank Dunia melalui Macro Poverty Outlook menyebutkan bahwa pada tahun 2024 lebih dari 60,3 persen penduduk Indonesia atau setara dengan 171,8 juta jiwa hidup di bawah garis kemiskinan."
   - "Angka kemiskinan Indonesia sebesar 60,3 persen, diperoleh dari estimasi tingkat kemiskinan dengan menggunakan standar sebesar US$6,85 PPP yang disusun berdasarkan median garis kemiskinan 37 negara berpendapatan menengah atas, bukan berdasarkan kebutuhan dasar penduduk Indonesia secara spesifik."
2. **June 2025, new lines.** The update to 2021 PPPs gave 68.3% for 2024. CNBC Indonesia, 17 Jun 2025, https://www.cnbcindonesia.com/news/20250617060743-4-641522/soal-angka-kemiskinan-bank-dunia-sarankan-ri-tetap-pakai-data-bps:
   - "… Bank Dunia mencatat bahwa tingkat kemiskinan Indonesia yang masuk kategori negara berpendapatan tinggi ialah sebesar 68,3% dari total jumlah penduduk pada 2024 sebanyak 285,1 juta jiwa." Note that CNBC wrote "tinggi"; the $8.30 line is the *upper-middle-income* line.
   - The World Bank's own words, as quoted: "\"Tentang kebijakan nasional di Indonesia, garis kemiskinan nasional dan statistik kemiskinan yang diterbitkan oleh Badan Pusat Statistik (BPS) adalah yang paling tepat,\" tegas Bank Dunia, dikutip Selasa (17/6/2025)."
   - The current PIP release has revised 2024 to 68.12% (table above).
3. **The government considered a new national line [unverified, headlines only].**
   - CNBC Indonesia, 10 Jun 2025, "Sstt! RI Tengah Susun Perhitungan Garis Kemiskinan Baru" (URL slug `20250610150209-4-639747`).
   - Investortrust: "Pemerintah Belum Berniat Revisi Standar Garis Kemiskinan Nasional".
   - The joint statement below still uses BPS's existing cost-of-basic-needs line for Mar 2026.
4. **Joint statement, 10 Sep 2026.** BPS news 940 (2026-09-11), "Garis Kemiskinan Nasional dan Internasional", "Pernyataan Bersama Badan Pusat Statistik (BPS) Indonesia - Bank Dunia". API: `…/view/model/news/lang/ind/domain/0000/id/940/key/{KEY}/`.
   - "Di sisi lain, berdasarkan pengelompokan negara berpenghasilan menengah atas ( Upper-Middle-Income Country ), Bank Dunia memperkirakan 64,1% penduduk Indonesia hidup di bawah garis kemiskinan dengan standar sebesar US$8,30 PPP atau sekitar Rp. 51.087 per orang per hari."
   - "Pada bulan Maret 2026, ambang batas tersebut tercatat sebesar Rp669.235 per orang per bulan, atau sekitar US$3,60 per hari."
   - "Definisi kemiskinan nasional dan internasional sengaja dibuat berbeda karena keduanya memiliki tujuan yang berbeda, dan keduanya tepat untuk kegunaan masing-masing."
   - "Untuk memantau kemajuan Indonesia serta merumuskan kebijakan ekonomi dan pembangunan nasional, ukuran yang ditetapkan oleh BPS adalah yang paling relevan."
   - "Untuk gambaran global, estimasi Bank Dunia tahun 2025 menunjukkan bahwa 3,7% penduduk Indonesia berada dalam kondisi kemiskinan ekstrem, atau 15,5% di bawah garis kemiskinan untuk negara berpendapatan menengah bawah, atau 64,1% di bawah garis kemiskinan untuk negara berpendapatan menengah atas."

**Caveat.** Both measures use the same Susenas data. The gap comes from where the line is drawn: about
Rp22,300 a day nationally [our computation: 669,235/30] against Rp51,087 a day for $8.30 PPP. It does not come
from different data.

### 2.8 Who gained, 2022–2025

This section puts the evidence side by side. It draws no conclusion.

| Group | What the evidence shows, 2022–2025 | Source (above) |
|---|---|---|
| Poorest 10–40% (surveyed) | Fastest consumption growth: decile 1 5.5%/yr, decile 4 4.0%/yr [our computation]. The bottom 40% share rose to 19.28% (Sep 2025). National poverty fell from 9.57% to 8.25%. | PIP; BPS BRS |
| Upper-middle deciles (7–9) | Decile 9 grew slowest of all in 2022–2025 (2.45%/yr); deciles 7–8 grew 3.2–3.5%/yr. That followed near-zero growth for deciles 7–9 in 2019–2022. Middle-class headcount down on BPS and LPEM definitions. | PIP; BPS via detik; LPEM |
| Employees | Average wage roughly flat in real terms (Aug 2024 → Aug 2025: −0.4% real). | BPS Sakernas |
| Richest surveyed decile | 3.0%/yr, a little below the overall mean (3.4%/yr). | PIP |
| Very top (outside surveys) | Forbes top-50 wealth: $263bn (2024) → $306bn (2025). CELIOS: top-50 wealth Rp2,508T (2019) → Rp4,651T (2026). Bank deposits above Rp5bn: 57.80% of all deposits. Headline: "Tabungan Warga RI di Atas Rp5 Miliar Melonjak 15,44, LPS Beberkan Rinciannya" (Sindonews via RCTI+, mid-2026) [headline only]. | Section 5 |
| Nickel provinces | Output per person up 2.5× in North Maluku, 2019–2025 (constant prices). Poverty fell faster than nationally but stays above it in nickel regencies. | Section 3 |

**Each side, in its own words.**
- **BPS and the government.** "Berdasarkan tolok ukur tersebut, tingkat kemiskinan turun dari 8,47% pada Maret 2025 menjadi 8,07% pada Maret 2026." (joint statement, above). Separately, BPS reports a Gini of 0.363, the lowest national reading in our series since 2005 (0.355).
- **Critics.**
  - CELIOS's 2026 report title calls Indonesia a "Republik Oligarki" (section 5.5).
  - Oxfam/INFID (2017): "The four richest men in Indonesia now have more wealth than the poorest 100 million people."
  - LPEM's chapter is titled "Squeezed in the Middle".

---

## 3. Question 2: Region-wise

### 3.1 GRDP shares by island and province

Source: BPS var 289, "[Seri 2010] Distribusi PDRB Terhadap Seluruh Provinsi Indonesia Atas Dasar Harga
Berlaku Menurut Provinsi" (%), 2010–2025.
- Table page: `https://www.bps.go.id/id/statistics-table/2/Mjg5IzI=/…`
- Table note (verbatim): "Perbedaan antara jumlah PDRB 34 Provinsi dan PDB Indonesia antara lain disebabkan oleh diskrepansi statistik"; "Data 2024: Angka sementara"; "Data 2025: Angka sangat sementara".

Shares by island, % of the sum of provinces at current prices [our computation: island sums of the province
cells, grouped by BPS province code]:

| Island group | 2010 | 2014 | 2019 | 2022 | 2024 | 2025 |
|---|---|---|---|---|---|---|
| Java | 57.27 | 57.39 | 58.89 | 56.49 | 57.02 | 56.93 |
| Sumatra | 22.38 | 23.02 | 21.27 | 22.03 | 22.11 | 22.22 |
| Kalimantan | 9.40 | 8.77 | 8.06 | 9.22 | 8.24 | 8.12 |
| Sulawesi | 5.19 | 5.65 | 6.47 | 7.03 | 7.12 | 7.23 |
| Bali–Nusa Tenggara | 3.03 | 2.86 | 3.07 | 2.72 | 2.81 | 2.82 |
| Maluku–Papua | 2.70 | 2.32 | 2.25 | 2.50 | 2.69 | 2.70 |

Province cells:
- **2025:** DKI Jakarta 16.61; East Java 14.4; West Java 12.86; Central Java 8.22; North Sumatra 5.23.
- **Central Sulawesi:** 0.75 (2010) → 1.16 (2019) → 1.76 (2025).
- **North Maluku:** 0.22 (2010) → 0.25 (2019) → 0.57 (2025).

The cross-check against BPS's own figure is under Open questions.

### 3.2 Spread of GRDP per person across provinces

Source: BPS var 288, "[Seri 2010] Produk Domestik Regional Bruto Per Kapita" (thousand rupiah), at constant 2010
prices [our computation of the ratio and the coefficient of variation]. The coefficient of variation is the
standard deviation divided by the mean; it is unweighted here.

| Year | Highest | Lowest | Highest ÷ lowest | Coefficient of variation | Provinces |
|---|---|---|---|---|---|
| 2010 | East Kalimantan 116,946.31 | NTT 9,316.79 | 12.6 | 0.814 | 33 |
| 2019 | DKI Jakarta 174,812.51 | NTT 12,761.98 | 13.7 | 0.749 | 34 |
| 2022 | DKI Jakarta 183,598.47 | NTT 13,264.15 | 13.8 | 0.741 | 34 |
| 2025 | DKI Jakarta 211,953.77 | Papua Pegunungan 9,641.04 | 22.0 | 0.733 | 38 |

How to read it:
- The highest-to-lowest gap widened. From 2024 that is mostly because Papua was split into new provinces, which created a very poor highland province.
- The overall dispersion (the coefficient of variation) narrowed slightly.
- GRDP per person counts output, not residents' income. In mining and smelting provinces it overstates local living standards.

### 3.3 Provincial growth: the nickel provinces against local welfare

**Growth.**
- **North Maluku:** BRS 169733, BPS Maluku Utara (2026-02-05):
  - "Ekonomi Maluku Utara Tahun 2025 mengalami pertumbuhan sebesar 34,17 persen."
  - "Dari sisi produksi, Lapangan Usaha Industri Pengolahan mengalami pertumbuhan tertinggi sebesar 62,64 persen."
  - "… PDRB per kapita Maluku Utara mencapai Rp97,26 juta atau 5.827,54 US$."
- **Central Sulawesi:** BRS 169706, BPS Sulawesi Tengah (2026-02-05):
  - "Perekonomian Provinsi Sulawesi Tengah pada tahun 2025 tumbuh sebesar 8,47 persen."
  - "Produk Domestik Regional Bruto (PDRB) atas dasar harga berlaku mencapai Rp415.477,22 miliar dengan PDRB per kapita sebesar Rp131,64 juta."
- **National, for comparison:** BRS 169697 (2026-02-05):
  - "Ekonomi Indonesia tahun 2025 tumbuh sebesar 5,11 persen, …"
  - "… PDB per kapita mencapai Rp83,7 juta atau USD 5.083,4."
- **GRDP per person at constant 2010 prices, 2019 → 2025 (var 288):** North Maluku 21,524.99 → 54,439.49 (×2.53); Central Sulawesi 42,054.5 → 72,958.74 (×1.73); Indonesia 41,021.61 → 47,744.98 (×1.16).

**Welfare.**

Poverty (P0, %), from BPS var 192 (provinces) and var 621 (regencies, annual March figures):

| Area | 2019 | 2025 | Change, points |
|---|---|---|---|
| Indonesia (Mar) | 9.41 | 8.47 | −0.94 |
| North Maluku (Mar) | 6.77 | 5.81 | −0.96 |
| — Halmahera Tengah (Weda Bay / IWIP nickel park) | 14.12 | 9.16 | −4.96 |
| — Halmahera Timur | 15.39 | 10.54 | −4.85 |
| — Halmahera Selatan (Obi smelters) | 5.03 | 4.81 | −0.22 |
| Central Sulawesi (Mar) | 13.48 | 10.92 | −2.56 |
| — Morowali (IMIP nickel park) | 13.75 | 10.38 | −3.37 |
| — Morowali Utara | 15.08 | 10.38 | −4.70 |

Data flag: Morowali and Morowali Utara show the identical value 10.38 in 2025. Check this against the BPS
regency table before use.

Other welfare measures:
- **Gini (Sep):** North Maluku 0.31 (2019) → 0.275 (2025); Central Sulawesi 0.33 → 0.277 (var 98).
- **Informal employment, 2025 (var 2153):** North Maluku 64.51%, Central Sulawesi 64.57%, Indonesia 57.8%, DKI Jakarta 36.63%.

What the data show, side by side:
- Output in the nickel areas grew several times faster than national output. Poverty there fell faster than nationally in percentage points.
- Halmahera Tengah and Halmahera Timur still have poverty well above North Maluku's average (5.81%) and the national 8.47%.
- Morowali (10.38%) is slightly below Central Sulawesi's average (10.92%) but above the national rate.
- Halmahera Selatan (Obi smelters) is below both, and its poverty barely moved (−0.22 points).
- Informality is higher than the national rate.
- GRDP per person (Rp97m in North Maluku) far exceeds what households there spend.

**Statements found but not read in full [unverified]:**
- Fortune IDN reported a Halmahera Timur DPRD chair saying the regency gets little back from nickel: "Purbaya Sarankan Ketua DPRD Halmahera Timur Protes ke Bahlil", https://www.fortuneidn.com/news/purbaya-sarankan-ketua-dprd-halmahera-timur-protes-ke-bahlil-00-my5jv-bgdg33.
- GNFI quoted IWIP/WBN saying about 75% of their workers are from North Maluku. That is a company claim.
- Peer-reviewed regency-level studies of nickel and welfare were thin in our search. One 2025 student journal (Holqi et al., *Graduate Review of Political Science and Public Administration Journal*) is low-weight and not cited for figures.

### 3.4 Regional Gini

Source: BPS var 98, provinces, Sep 2025.

- **Highest:**
  - Papua Selatan 0.426
  - DKI Jakarta 0.423
  - DI Yogyakarta 0.414
  - Papua 0.397
  - West Java 0.397
  - Riau Islands 0.385
- **Lowest:**
  - Bangka Belitung 0.214
  - North Kalimantan 0.251
  - Maluku 0.273
  - Aceh 0.274

Provincial poverty, Sep 2025, for context: highest Papua Tengah 29.45% and Papua Pegunungan 27.21%; lowest Bali 3.42%.

### 3.5 Studies of convergence or divergence

- **Vidyattama (2013).** "Regional convergence and the role of the neighbourhood effect in decentralised Indonesia", *BIES* 49(2), https://doi.org/10.1080/00074918.2013.809841. Abstract, verbatim:
  - "The results suggest that the inequality of gross regional domestic product per capita, as indicated by the Williamson index of regional inequality, may increase slightly in times of insignificant estimated speeds of convergence – especially because of the growth of Jakarta."
  - "In contrast, changes in the Human Development Index numbers for Indonesia indicate that regional convergence is taking place, although its speed is decreasing."
- **Yusuf, Sumner & Rum (2014)**, above. Abstract, verbatim: "We argue that Indonesia experienced divergence and convergence at the same time: the magnitude of the rise in inequality was significant (divergence), but the rise was greatest in provinces or districts with low initial levels of inequality (convergence)."
- **World Bank (2023)**, *Poverty Assessment*. Text layer: "… but slower convergence occurred between regions." It names Nusa Tenggara and Papua as lagging **[reconstructed]**.
- **Imaduddin & Kharisma (2024).** "Convergence of Regional Income Among Provinces in Kalimantan", *Ekonomi dan Bisnis*, https://doi.org/10.35590/jeb.v11i1.7697. Verbatim: "The per capita income dispersion level from 2000-2021 has improved, or sigma convergence has occurred." This covers Kalimantan only.
- **Not found by our search:** Hill, Resosudarmo & Vidyattama (2008), "Indonesia's changing economic geography", *BIES*. Cited from memory; **[unverified]**.

---

## 4. Question 3: Business-wise

### 4.1 Firm sizes: what is officially claimed, and how it is computed

**The official claims.** The economic coordinating ministry (Kemenko Perekonomian), "UMKM Menjadi Pilar
Penting dalam Perekonomian Indonesia",
https://ekon.go.id/publikasi/detail/2969/umkm-menjadi-pilar-penting-%20dalam-perekonomian-indonesia (page date
not captured; the data are likely 2019–2021):
- "Berdasarkan data Kementerian Koperasi dan UKM, jumlah UMKM saat ini mencapai 64,2 juta dengan kontribusi terhadap PDB sebesar 61,07% atau senilai 8.573,89 triliun rupiah."
- "Kontribusi UMKM terhadap perekonomian Indonesia meliputi kemampuan menyerap 97% dari total tenaga kerja yang ada serta dapat menghimpun sampai 60,4% dari total investasi."

The same ministry, https://www.ekon.go.id/publikasi/detail/4136/pengembangan-umkm-menjadi-necessary-condition-untuk-mendorong-pertumbuhan-ekonomi:
"Kontribusi UMKM tercatat mencapai kisaran 61 persen terhadap PDB nasional dan menyerap 97 persen dari total
tenaga kerja."

**BPS's census count of firms.** BRS 30744 (2017-04-27), *Sensus Ekonomi 2016*, listing results. Verbatim from
the API abstract, which has missing spaces:
- "Hasilpendaftaran Sensus Ekonomi 2016 (SE2016) menunjukkan ada 26,71 jutausaha/perusahaan non pertanian …"
- "Bila dibedakan menurut skalausaha, 26,26 juta usaha/perusahaan (98,33 persen) berskala Usaha Mikro Kecil(UMK) dan 0,45 juta usaha/perusahaan (1,67 persen) berskala Usaha MenengahBesar (UMB)."

**How the claims are computed, and the caveats.**
- The 64–65 million count is the ministry's own figure, not a BPS census count. BPS's 2016 census counted 26.71m *non-farm* businesses.
- The gap suggests the ministry adds farm businesses and household or own-account activities, and projects forward. **We found no document that sets out the method**, including how value added is split by firm size to reach "61.07% of GDP".
- MSMEs are defined by assets and turnover. The law is UU 20/2008, revised by PP 7/2021 (cited from memory).
- A 97% employment share means almost every non-government worker, farmers and the self-employed included, is counted as working in an MSME.
- The ministry itself said the data were weak:
  - Republika, 9 Mar 2022, https://ekonomi.republika.co.id/berita/r8h3p9383/kemenkop-ukm-gandeng-bps-perbarui-data-umkm-dan-koperasi: "Data yang dimiliki pemerintah saat ini ada 65 juta pelalu [*sic*] UMKM di Indonesia." The article reports a ministry–BPS agreement to build a single MSME database by 2024.
  - Bisnis.com headline, 22 Apr 2020: "Data UMKM Tak Mendukung, Teten Masduki Akui Sulit Ambil Kebijakan" (https://ekonomi.bisnis.com/read/20200422/9/1230754/data-umkm-tak-mendukung-teten-masduki-akui-sulit-ambil-kebijakan) [headline only].
- The original ministry table ("Perkembangan Data UMKM dan Usaha Besar 2018–2019", kemenkopukm.go.id) failed to download; the server dropped the connection.

### 4.2 Concentration in large firms and conglomerates

- **Free float and index exclusion.** Databoks (Katadata), 3 Feb 2026, "Not All of Prajogo's Issuer Stocks Meet the 15% Free Float Requirement", https://databoks.katadata.co.id/en/market/statistics/6981a9abc033f/not-all-of-prajogos-issuer-stocks-meet-the-15-free-float-requirement:
  - "Several stocks of companies affiliated with Indonesian tycoon Prajogo Pangestu are observed to have not yet met the minimum public shareholding (free float) requirement set by the Indonesia Stock Exchange (IDX) as of January 29, 2026."
  - "As background, the IDX’s decision aligns with the Financial Services Authority (OJK) and other self-regulatory organizations (SROs), which raised the minimum free float requirement from 7.5% to 15%."
  - Secondary reports say MSCI removed Barito Renewables and Chandra Asri from its Indonesia Standard index in May 2026 over ownership concentration, and that S&P DJI put Indonesia on a downgrade watchlist: Caproasia, 22 Apr 2026; SCMP, "Indonesia force billionaires sell shares, loosen control or lose market status". **[unverified: check MSCI's index review notices.]**
- **Wealth concentration (Forbes).** See section 5.4.
- **Land held by companies.**
  - KPPU, as reported by Kontan, "KPPU usul pembatasan HGU perkebunan kelapa sawit", https://nasional.kontan.co.id/news/kppu-usul-pembatasan-hgu-perkebunan-kelapa-sawit (date not captured): "… pada tahun 2019 menyebutkan gini rasio (ketimpangan) tanah HGU di Indonesia sebesar 0,77 (ketimpangan tinggi)." The source is the ATR/BPN research centre.
  - Same article: "Selain itu, berdasarkan data BPS dan Kementerian Pertanian tahun 2019, jumlah pekebun rakyat mencapai 99,92% dari total pelaku usaha perkebunan sawit tetapi hanya menguasai 41,35% lahan."
  - Same article: "Sedangkan, jumlah perusahaan perkebunan swasta hanya 0,07% dari total pelaku usaha perkebunan sawit tetapi menguasai lahan seluas 54,42%."
- **Market capitalisation and sector concentration ratios** (for example IDX top-10 share, or the top four firms' share of each sector) were **not obtained**. See Open questions.

### 4.3 Productivity gaps by firm size

- **Hsieh & Olken (2014).** "The Missing 'Missing Middle'", *Journal of Economic Perspectives* 28(3), https://doi.org/10.1257/jep.28.3.89. It uses manufacturing microdata for India, Indonesia and Mexico. Abstract, verbatim: "Second, we show that the distribution of average products of capital and labor is unimodal, and that large firms, not small firms, have higher average products."
- **Indonesia-specific productivity by size class** was not found in a primary source within budget. The OECD's *SME and Entrepreneurship Policy in Indonesia 2018* refused automated access.
  - It can be computed from BPS: value added per worker in large and medium manufacturing (IBS survey) against micro and small manufacturing (IMK survey). The case already loads both series.

### 4.4 The split of income between labour and capital

The ILO's modelled labour share was 58.4% of GDP in 2025, down from 61.4% in 2014 (section 2.5). The rest,
about 41.6%, is the capital share by construction, subject to the self-employment caveat.
- BPS's input-output tables (wages and salaries against operating surplus) would give an official split for benchmark years. They were not fetched.
- Penn World Table (`labsh`) is an alternative. It was not fetched.

---

## 5. Question 4: Wealth

### 5.1 UBS Global Wealth Report

- **What we have [secondary, needs a check against the primary].** These figures come from Wikipedia's transcription of the UBS **Global Wealth Databook 2023** ("2023 publication, end-2022 data"), https://en.wikipedia.org/wiki/List_of_countries_by_wealth_per_adult, accessed 2026-10-25. Indonesia row, verbatim: `Indonesia 186,544,000 17,457 4,819 67.7 30.4 1.9 0.1 78.0`. The columns are:

  | Measure, end-2022 | Value |
  |---|---|
  | Adults | 186,544,000 |
  | Mean wealth per adult | $17,457 |
  | Median wealth per adult | $4,819 |
  | Adults under $10k | 67.7% |
  | Adults with $10k–100k | 30.4% |
  | Adults with $100k–1m | 1.9% |
  | Adults over $1m | 0.1% |
  | Wealth Gini | 78.0 |

- **What we lack.**
  - UBS's *Global Wealth Report 2026* (published 30 June 2026; end-2025 data). The UBS site refused automated access (HTTP 403), so its Indonesia figures are not here.
  - The top 1%'s share of wealth for Indonesia, which UBS publishes, was not obtained.
- **Method caveat.** For countries without household balance-sheet surveys, Indonesia included, UBS (formerly Credit Suisse) models wealth from regressions and imputes the top tail using rich lists. The figures are estimates with wide error margins. The mean far above the median ($17,457 against $4,819) is itself a sign of concentration.

### 5.2 Bank deposits by account size (LPS)

Source: LPS (the Deposit Insurance Corporation), monthly *Distribusi Simpanan Bank Umum*, as reported by Kontan,
3 Oct 2026, "Deposito Paling Besar, Simpanan Bank Umum Capai Rp 10.368 Triliun per Agustus 2026",
https://keuangan.kontan.co.id/news/deposito-paling-besar-simpanan-bank-umum-capai-rp-10368-triliun-per-agustus-2026.

| Measure, Aug 2026 | Value | Verbatim |
|---|---|---|
| Share of deposit value in accounts above Rp5bn | 57.80% | "Jika dilihat berdasarkan tier nominal, simpanan dengan nilai di atas Rp 5 miliar masih mendominasi total nominal simpanan bank umum. Porsi simpanan pada tier tersebut mencapai 57,80% dari total nominal simpanan." |
| Share of accounts holding Rp100m or less | 98.93% | "Berdasarkan tier nominal, rekening dengan simpanan hingga Rp 100 juta mendominasi jumlah rekening bank umum. Porsinya mencapai 98,93% dari total rekening simpanan." |
| Number of accounts | 706.93m | "Dari sisi jumlah rekening, LPS mencatat total rekening simpanan bank umum mencapai 706,93 juta rekening pada Agustus 2026." |

Caveats:
- These count accounts, not people; one person or firm can hold many accounts.
- The above-Rp5bn tier includes corporate and government-entity deposits. It measures where deposit money sits, not personal wealth.
- The primary LPS PDF was not fetched; use it for the next draft.

### 5.3 Concentration of land ownership

- **Smallholders, Agricultural Census 2023 (BPS), as reported by Kontan,** 5 Dec 2023, https://nasional.kontan.co.id/news/petani-gurem-meningkat-orang-miskin-dari-sektor-pertanian-bertambah:
  - "Jumlah petani gurem bertambah 18,49% menjadi 16,89 juta dibandingkan 2013."
  - Quoting the analyst Khudori (AEPI): "Ia menyebutkan, jumlah petani gurem atau yang mengusahakan lahan kurang dari 0,5 hektare di Indonesia bertambah dari 14,25 juta rumah tangga pada 2013 menjadi 16,89 juta rumah tangga pada 2023."
  - Khudori's share calculation: "Artinya, proporsi rumah tangga petani gurem terhadap total rumah tangga petani di Indonesia meningkat dari 55,33% pada 2013 menjadi 60,84% pada 2023." His denominator is unclear: 16.89/28.42 gives 59.4%. Other outlets give the rise as 18.54%. Confirm both against the BPS table.
- **Total farm households.** BPS BRS 66473 (2023-12-04), verbatim: "Jumlah Rumah Tangga Usaha Pertanian (RTUP) sebanyak 28.419.398 rumah tangga, naik 8,74 persen dari tahun 2013 yang sebanyak 26.135.469 rumah tangga."
- **Land Gini.**
  - **0.68 for 2013**, "according to BPS data", is cited by the Koalisi Tenure (https://rmibogor.id/wp-content/uploads/2024/11/Layout-Koalisi-Tenure-New-Layout-Part-2-VER2.pdf) and by KPA via Mongabay **[unverified: no BPS primary found]**.
  - **0.77 for HGU plantation land** (ATR/BPN, 2019; section 4.2).
  - One 2026 paper computes provincial land Ginis from the 2023 census: Situmorang, *Agricultural Power Journal*, https://doi.org/10.70076/apj.v3i1.145 (low-weight journal).
- **Caveat.** The census measures land *operated*, not land *owned*. No official survey of land ownership by size exists, so land concentration is inferred.

### 5.4 Billionaire wealth against GDP (Forbes)

- **The figure.** Forbes Asia, *Indonesia's 50 Richest 2025*, published around 10 Dec 2025. We read it via the Forbes España republication (Forbes Ricos), https://forbes.es/forbes-ricos/844095/indonesia-2025-la-riqueza-de-sus-50-mayores-fortunas-rebasa-los-300-000-millones-y-los-magnates-de-centros-de-datos-irrumpen-en-el-top-10/. Verbatim, Spanish: "En un año marcado por la volatilidad, el índice bursátil de referencia de Indonesia subió un 17%, lo que ayudó a que la riqueza colectiva alcanzara un récord de 306.000 millones de dólares , frente a los 263.000 millones del año pasado."
  - The forbes.com list refused automated access.
- **Against GDP [our computation].**
  1. BPS GDP 2025 = Rp23,821.1 trillion, and GDP per person = Rp83.7m = US$5,083.4 (BRS 169697, quoted above).
  2. The implied exchange rate is ≈ Rp16,465 per dollar, so GDP ≈ US$1.45 trillion.
  3. Top-50 wealth of $306bn is therefore ≈ 21% of one year's GDP.
- **Caveats.**
  - Wealth is a stock and GDP is a yearly flow, so the ratio is a scale comparison, not a share.
  - Forbes values listed holdings at market prices. Low free float can inflate those prices (section 4.2).
  - The Forbes date (late 2025) and calendar-2025 GDP do not align exactly.

### 5.5 CELIOS and Oxfam reports

- **CELIOS 2024**, *Laporan Ketimpangan Ekonomi Indonesia 2024: Pesawat Jet untuk si Kaya, Sepeda untuk si Miskin*, as reported by Kompas.com, 4 Oct 2024, https://lestari.kompas.com/read/2024/10/04/130000786/studi-ketimpangan-celios--harta-50-orang-terkaya-ri-setara-50-juta-penduduk:
  - "Celios menemukan kekayaan 50 hartawan terkaya di negeri ini setara dengan kekayaan 50 juta masyarakat Indonesia."
  - Bisnis.com reports that CELIOS used the Forbes top-50 list and ministers' wealth declarations [search summary].
- **CELIOS 2026**, *Ketimpangan Ekonomi Indonesia 2026: Republik Oligarki*, as reported by NU Online, https://nu.or.id/nasional/celios-50-orang-terkaya-kuasai-kekayaan-setara-55-juta-rakyat-indonesia-menuju-republik-oligarki-a6tOG. RMOL covered it on 22 Apr 2026.
  - "Dalam studi bertajuk Ketimpangan Ekonomi Indonesia 2026: Republik Oligarki, disebutkan bahwa kekayaan 50 orang terkaya di Indonesia setara dengan kekayaan 55 juta masyarakat."
  - "Pada periode 2019–2026, total kekayaan 50 orang terkaya bahkan meningkat hampir dua kali lipat, dari sekitar Rp2.508 triliun menjadi Rp4.651 triliun."
- **CELIOS method caveat.** The "equal to N million people" comparison needs an estimate of ordinary people's wealth, probably UBS mean or median wealth or a household survey. We did not read the method section; the PDF was not found. CELIOS is a policy-advocacy think tank. It proposes a 2% wealth tax, which it says could raise Rp93 trillion (IKPI, search summary).
- **Oxfam/INFID**, *Towards a More Equal Indonesia*, 23 Feb 2017, https://www.oxfam.org/en/node/8246. Verbatim: "The four richest men in Indonesia now have more wealth than the poorest 100 million people."
  - The Oxfam briefing explains (secondary summary, **[unverified]**) that the four richest held $25bn in 2016, more than the bottom 40%.
  - The method combines Credit Suisse wealth estimates with Forbes. Comparisons with the bottom 40% are sensitive to net debt at the bottom.

---

## 6. Data we could use

| Dataset | Publisher | Coverage | Access | Licence / terms |
|---|---|---|---|---|
| **Susenas microdata** (consumption per person, household) | BPS | Annual March, some Septembers, 1993– | By application through BPS's microdata service (Silastik). Fee-based (PNBP), free for some users. Usage agreement; no redistribution. | BPS microdata terms (confirm current) |
| BPS WebAPI tables: var 98 (Gini), 192 (poverty), 621 (regency poverty), 195 (poverty line), 583/582 (wages), 220 (UMP), 2153 (informality), 289 (GRDP shares), 288 (GRDP per person), 296 (GRDP per person growth); press releases and news | BPS | 2002–2026 depending on table | Free API key (in `demo-lab/.env`) | BPS terms of use: free with attribution (confirm wording) |
| Sakernas microdata (wages, informality) | BPS | Quarterly | As for Susenas | As for Susenas |
| **PIP API** (decile shares, means, Gini, poverty at $3.00/$4.20/$8.30) | World Bank | Indonesia 1984–2025; release 20260922 | Open API, no key | CC BY 4.0 |
| Rising Divide; Aspiring Indonesia; Poverty Assessment 2023 | World Bank | Reports | Open (documents.worldbank.org PDF and text) | CC BY 3.0 IGO |
| WID top income shares (via OWID CSV) | WID / OWID | 1984–2018 in OWID's extract | Open CSV | OWID: CC BY 4.0; WID: free with citation (confirm licence) |
| Labour share (SDG 10.4.1, ILO modelled) | ILO / OWID | 2014–2025 | Open CSV | ILO terms with attribution; OWID CC BY 4.0 |
| Penn World Table `labsh` (labour share) | Groningen GGDC | to 2019 (PWT 10.01) | Open | CC BY 4.0 |
| IEO Q3-2024 (middle class) | LPEM FEB UI | 2014–2023 | Open PDF | Copyright LPEM; quote with attribution |
| *Distribusi Simpanan Bank Umum* | LPS | Monthly | Open PDFs on lps.go.id (not fetched) | Terms not stated; quote with attribution |
| Global Wealth Report / Databook | UBS | Annual | Report free to download; Databook availability varies | Copyright UBS; quote figures only |
| Indonesia's 50 Richest | Forbes Asia | Annual (December) | Web | Copyright Forbes; quote figures only |
| Agricultural Census 2023 (ST2023), 2013 (ST2013) | BPS | Census years | Tables at sensus.bps.go.id | BPS terms |
| Economic Census 2016 (SE2016) | BPS | 2016 | BPS tables | BPS terms |
| IBS (large/medium manufacturing) and IMK (micro/small) surveys | BPS | Annual and quarterly | Aggregates via API; microdata via Silastik | BPS terms |
| UMKM data ("Perkembangan Data UMKM") | Kementerian UMKM (formerly Kemenkop UKM) | 2010s–2019 published tables | PDF (server unreachable 2026-10-25) | Not stated |
| IDX Fact Book (market cap by stock); OJK banking statistics | IDX; OJK | Annual / monthly | Open PDFs | IDX/OJK terms |
| CELIOS 2024 and 2026 inequality reports | CELIOS | 2019–2026 | PDF (not located) | Not stated |

**A suggestion for the case.** The case already holds Susenas spending per person by province as *nominal*
growth.
- Adding the PIP decile series would turn it into a growth-incidence chart in real terms. It is a small open download.
- Adding BPS's bottom-40% share and Gini, from the same Susenas, would let the page show *who* the growth reached. That needs no new microdata.

---

## 7. Open questions

1. **Sep 2025 Gini.** Why did the national Gini fall from 0.375 (Mar 2025) to 0.363 (Sep 2025), urban from 0.395 to 0.383? Did BPS change anything in the September Susenas, such as sample frame, weights or a questionnaire change? We found no BPS explanation. The Mar 2026 reading (0.368) partly reversed it.
2. **BPS middle class after 2024.** Is there a primary BPS document behind the 57.33m → 47.85m figures? Has BPS updated them for 2025 or 2026? The aspiring and vulnerable counts (137.50m, 67.69m) are unverified.
3. **The national poverty line.** Has the 2025 plan for a new line been dropped or postponed? The Sep 2026 joint statement still uses the existing line (Rp669,235 a month, Mar 2026). Which line does BPS use for "extreme poverty"?
4. **UBS 2026.** Indonesia's median wealth, mean wealth, wealth Gini and top-1% share from the primary *Global Wealth Report 2026*. The UBS site refused automated access; read it in a browser.
5. **WID after 2018.** Are later Indonesian years on wid.world, and are they extrapolations? What data does WID use for Indonesia's top tail?
6. **The MSME GDP share.** Get the ministry's method: data sources, the farm and own-account treatment, and how value added is split by size. Also check whether BPS endorses the 61% figure.
7. **Concentration.** IDX market capitalisation share of the top 10 and top 20 stocks, and of conglomerate groups, 2019–2026. Sector concentration ratios (KPPU or BPS IBS). MSCI's actual index notices.
8. **Productivity by size.** Compute value added per worker for IBS (large/medium) against IMK (micro/small) manufacturing from BPS series the case already loads.
9. **Nickel regencies.**
   - Confirm the identical 2025 poverty values for Morowali and Morowali Utara.
   - Get regency GRDP growth (Halmahera Tengah, Morowali).
   - Get household consumption per person for those regencies to show the output-versus-welfare gap directly.
10. **LPS primary tables.** Download the August 2026 *Distribusi Simpanan* PDF and confirm 57.80% and 98.93%. Look for the 2019–2026 trend in the above-Rp5bn share.
11. **Land Gini 0.68 (2013).** Find the BPS primary, likely the ST2013 analysis. Check whether BPS has published a land Gini from ST2023.
12. **UMP 2026.** The average realised provincial minimum-wage increase for 2026 under the alpha 0.5–0.9 formula.
13. **Real wages.** Recompute the Aug 2019 → Aug 2025 real wage change with the official CPI series, not our memory-based ~16%.
14. **GRDP island shares.** Cross-check our island grouping against BPS's own "struktur perekonomian secara spasial" paragraph in the full Q4-2025 GDP release. The API abstract we read was truncated before it.
