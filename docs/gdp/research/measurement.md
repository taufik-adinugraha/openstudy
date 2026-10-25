# Is Indonesia's 5% growth real? Measurement research

Compiled 25 October 2026 for the revamp of `cases/gdp-crosscheck`. Sources are dated 2008 to May 2026. BPS first releases run from 2014 Q4 to 2026 Q2. Next BPS release (2026 Q3) is expected on or about 5 November 2026; this date is inferred from the release pattern and is not confirmed.

**How to read the quotes.** Text in French quotation marks (guillemets) is verbatim. The tag after it, such as [IMF26], names the source in section 7. Each source is marked:
- **(local)**: downloaded, and the quote was checked by script against the extracted text. Whitespace was collapsed and line-end hyphens joined. Two BPS publications carry a web-address watermark that breaks lines; there, the check allows stray watermark fragments between words.
- **(web)**: read through a fetch tool. These need a re-fetch to verify. Some arrive as fragments, because the tool cuts long sentences.
- **(snippet)**: the words come from a search-engine summary and are not verified.

Figures we computed are marked "our arithmetic".

Indonesian terms used below:
- PDB: Produk Domestik Bruto, gross domestic product (GDP).
- PDRB: regional GDP.
- BRS: Berita Resmi Statistik, the official statistical release.
- Triw: triwulan, quarter.
- PK-RT: household consumption.
- PK-P: government consumption.
- PMTB: gross fixed capital formation (investment).
- Perubahan inventori: change in inventories.
- Diskrepansi statistik: statistical discrepancy.

---

## 1. Summary

1. **The standard.** The world standard is the 2008 SNA. The UN Statistical Commission adopted the 2025 SNA in March 2025, and countries will move to it over several years. Both treat real GDP as a volume measure and recommend annually chain-linked volumes.
2. **BPS method.** BPS still measures real GDP at fixed 2010 prices. That base year was introduced in February 2015, together with the 2008 SNA. BPS does not chain-link, and it publishes no seasonally adjusted quarterly figures.
3. **IMF rating.** The IMF's 2025 Article IV (Country Report 26/10) calls Indonesia's data "broadly adequate for surveillance". It still rates national-accounts coverage "C" because of the 2010 base year. It also notes that quarterly accounts lack a public/private investment split and a seasonally adjusted series.
4. **Rebasing.** A rebased series with a 2025 base year is in preparation; the IMF expects first publication in early 2027. A 2024 BPS training deck had discussed 2022, which is unconfirmed.
5. **Sources and the discrepancy.** BPS builds quarterly GDP from production indicators for 17 industries:
   - ministry output data;
   - the IBS/IMK factory surveys;
   - company accounts;
   - budget realisation;
   - Susenas, the household survey.

   It builds an expenditure split as well. The gap between the two is published as the statistical discrepancy, and the headline equals the production-side total.
6. **Steadiness.** First-release year-on-year growth has been unusually steady (our arithmetic from BPS releases):
   - 20 quarters, 2015–2019: standard deviation 0.16 points, range 4.67–5.27%;
   - 11 quarters, 2023 Q1–2025 Q3: standard deviation 0.08 points, range 4.87–5.17%.
7. **Recent quarters.** Growth has moved more since mid-2025:

   | Quarter | Growth |
   |---|---|
   | 2025 Q2 | 5.12% |
   | 2025 Q3 | 5.04% |
   | 2025 Q4 | 5.39% |
   | 2026 Q1 | 5.61% |
   | 2026 Q2 | 5.29% |

8. **Critics and responses.** CELIOS, INDEF, CORE, the Indonesian Economists Alliance and LPEM FEB UI point to gaps with:
   - the purchasing managers' index (PMI);
   - electricity;
   - company earnings;
   - inventories and the discrepancy.

   BPS says it follows international standards and cites regional field data, mobility, investment and BI's Prompt Manufacturing Index. The government's communications agency calls one critique "too mechanical".
9. **Inventories and the discrepancy.** In 2026 Q1, the rise in inventories plus the rise in the discrepancy account for about 0.69 of the 5.61 points of growth. This is our arithmetic from BPS's own Table 4. In 2024, by the IMF's own table, stock changes contributed 1.0 point of the 5.0% growth.
10. **A fair test.** The tests used on China's statistics compare official growth with evidence the office does not compile:
    - trading-partner records;
    - night lights;
    - VAT (value-added tax) data;
    - a check for excess smoothness.

    The existing case already does this. The revamp can add chain-linking, seasonal adjustment and contribution checks built from BPS's own tables.

---

## 2. Question 1: how growth should be computed, by the world standard

### 2.1 The System of National Accounts: 2008 SNA and 2025 SNA

The **System of National Accounts (SNA)** is the UN-agreed rulebook for GDP and related accounts. It is published jointly by the UN, IMF, World Bank, OECD and European Commission.

- **2008 SNA.** «At its fortieth session, the Statistical Commission unanimously adopted the 2008 SNA as the international statistical standard for national accounts.» [SNA08] The session dates are given in the same document: «Volume 2 was adopted by the United Nations Statistical Commission at its fortieth session held in New York from 24-27 February 2009» [SNA08].
- **2025 SNA.** At its 56th session in March 2025 (decision 56/101), the Commission:
  - «(a) Adopted the 2025 SNA as the updated international statistical standard for national accounts statistics;» [UNSC56]
  - «Endorsed the implementation strategy for the 2025 SNA;» [UNSC56]
  - and «Noted the concerns of some Member States regarding resource constraints in implementing the 2025 SNA» [UNSC56].

  ECOSOC followed with resolution E/RES/2025/12, "System of National Accounts 2025" (snippet).
- **What the 2025 SNA changes.** This list was *not quote-verified in this pass*. It is from general knowledge; to verify, use the pre-edit text [SNA25]. The update targets:
  - digitalisation, for example data as a produced asset and digital platforms;
  - globalisation, for example multinational production arrangements;
  - well-being and sustainability, for example the depletion of natural resources recorded as a cost;
  - financial innovation, for example crypto assets.

  It is aligned with the IMF's 7th Balance of Payments Manual (BPM7). For growth measurement, the core rules carry over: GDP is a volume measure, chain-linking is recommended, and there are three approaches with a discrepancy if they do not reconcile. Check the 2025 SNA chapter on price and volume measures before citing this.
- **Indonesia's plan.** The IMF reports Indonesia's «plans to adopt the newest statistical standards in national accounts and balance of payments over the medium term (SNA 2025 and BPM7),» [IMF26].

### 2.2 Real GDP is a volume measure: constant prices versus chain-linked volumes

**Nominal GDP** (current prices) values output at each year's prices. **Real GDP** removes price change, so growth reflects quantities and quality: the "volume". There are two ways to build it.

- **Constant prices (fixed base).** Every year's quantities are valued at the prices of one base year (BPS: 2010).
  - Advantage: the parts add up to the total.
  - Problem: the base year's price pattern grows stale. «The pattern of relative prices in the base year, however, is less representative of economic conditions for periods farther away from the base year.» [QNA8]
  - When the base is finally moved, history is re-weighted at once: «Chaining also avoids the need for re-weighting price and volume series when the base year is updated every five or ten years, which usually generates large revisions in the history of price and volume developments.» [QNA8]
- **Chain-linked volumes.** Each year's growth uses the previous year's prices, and the yearly links are multiplied together.
  - The SNA's recommendation: «It is recommended that annual chain indices should be used where possible.» [SNA08]
  - For quarters: «Although it is recommended that volume indices be chained, for quarterly accounts it is recommended that volume indices should be chained on only an annual basis to avoid spurious results that could be caused by seasonal effects.» [SNA08]
  - The cost: parts no longer add to the total. «The reason for non-additivity is that different weights are used for different annual periods, and therefore, will not yield the same results unless there have been no shifts in the weights.» [QNA8]
- **Common practice.** Fixed bases are still common: «Many countries, however, are still compiling traditional constant price estimates in both the ANA and QNA and are far from implementing chain-linked measures.» [QNA8] Here ANA means annual national accounts and QNA quarterly national accounts.

**Why the base year matters for the 5% question.** At fixed 2010 prices, an industry whose relative price has fallen since 2010 still counts at its higher 2010 price. Fast-growing digital and telecom services are one possible case. Such an industry's fast volume growth then gets more weight than its current share of the economy, and the reverse holds for industries whose relative prices rose. The direction and size of this "base-year drift" for Indonesia is an empirical question. It can be computed from BPS's own current- and constant-price tables by industry (section 2.8, item 6). Nothing found in this pass has published that computation for Indonesia.

### 2.3 Deflators and double deflation

A **deflator** is a price index that turns current-price values into volumes. The **implicit deflator** is current-price GDP divided by constant-price GDP.

**Double deflation** deflates output and intermediate inputs separately, then subtracts:
- «In particular, gross value added can be measured in real terms by subtracting intermediate consumption in volume terms from output in volume terms, the so-called “double deflation” method.» [SNA08]
- It is the preferred method, but the SNA warns: «While the double deflation method is theoretically sound, the resulting estimates are subject to the errors of measurement in the volume estimates of both output and intermediate consumption.» [SNA08]
- The common alternative moves value added with a single output or volume indicator.

BPS's quarterly method sheet describes, for each industry, a production indicator and a price indicator (section 3.3). That reads as single-indicator extrapolation each quarter. Whether the annual accounts use double deflation is *not stated in the text captured* (see open questions).

**One deflator point raised by the IMF.** Its assessment notes «the remaining differential between the household consumption expenditure deflator and inflation» [IMF26]. The authorities' answer, in the IMF's words: «Authorities clarified that the remaining gap between the household consumption deflator and inflation (that explains the "B" assessment in the coverage category of Prices data) is imputable to the difference in the coverage of goods considered for both price indices (broader for the household consumption deflator).» [IMF26]

This matters for growth. If the consumption deflator rises more slowly than the consumer price index (CPI), measured real consumption grows faster than CPI-deflated spending would.

### 2.4 Three approaches and the statistical discrepancy

GDP can be measured three ways:
- **Production.** The sum of value added by industry.
- **Expenditure.** Household consumption + government consumption + investment (fixed capital formation + change in inventories) + exports − imports.
- **Income.** Wages + operating surplus + taxes on production less subsidies.

They are equal in theory but not in practice. The SNA's guidance:
- «The first is to be open about the problem and publish a statistical discrepancy.» [SNA08]
- «The lesson for users looking at accounts with no statistical discrepancy is to be sure to understand how it was eliminated.» [SNA08]

BPS publishes the discrepancy and defines it in its releases as «Catatan: 1Selisih PDB Lapangan Usaha dan PDB Pengeluaran» [BRS25Q2] ("Note: difference between GDP by industry and GDP by expenditure"). Because of this definition, the headline GDP equals the production-side total. Expenditure components plus the discrepancy add up to it, so the expenditure split does not set the headline (our reading of the BRS tables).

### 2.5 Quarterly national accounts (IMF Quarterly National Accounts Manual, 2017 edition)

**What quarterly accounts (QNA) are for.**
- «Quarterly national accounts (QNA) constitute a system of integrated quarterly time series coordinated through an accounting framework.» [QNA1]
- «The main purpose of QNA is to provide a picture of current economic developments that is more timely than that provided by the ANA and more comprehensive than that provided by individual short-term indicators.» [QNA1]

**Benchmarking** ties quarterly indicator movements to annual totals:
- «Benchmarking deals with the problem of combining a series of high-frequency data (e.g., quarterly data) with a series of low-frequency data (e.g., annual data) for the same variable into a consistent time series.» [QNA6]
- The simplest method creates artificial steps between years: «The pro rata method, which is a simple method of benchmarking, should be avoided.» [QNA6]
- Benchmarking and indicator extrapolation also shape how smooth a quarterly series looks. This is one reason "smoothness" alone is not evidence of anything (section 4.1).

**Seasonal adjustment and growth rates.**
- **Year-on-year (y-o-y)** growth compares a quarter with the same quarter a year earlier. It removes most seasonality but lags: «A common solution to deal with seasonal patterns is to look at annual rates of change: that is, compare the current quarter to the same quarter of the previous year.» [QNA7]
  - «Over-the-year comparisons present the disadvantage, however, of giving signals of outdated events.» [QNA7]
  - «For quarterly series, this corresponds to a delay of almost two quarters.» [QNA7]
- **Quarter-on-quarter (q-o-q)** growth is only meaningful on seasonally adjusted data. **Annualised** q-o-q growth is (1 + g)^4 − 1, which magnifies noise: «Annualizing growth rates, however, also means that the irregular effects are compounded.» [QNA7]
- Seasonally adjusted series complement the raw data:
  - «Seasonally adjusted data should not replace the original QNA data.» [QNA7]
  - «Seasonally adjusted data are subject to revisions as future data become available, even when the original data are not revised.» [QNA7]
  - The SNA: «quarterly estimates should be presented on both a seasonally adjusted and an unadjusted basis.» [SNA08]

**Revisions and vintages.** A *vintage* is the version of a series as published on a given date. Estimates are revised as fuller data arrive: «Consequently, the transparency and application of the national accounts revision policy is important, since revisions will be necessary.» [QNA11] A careful reader keeps every vintage, especially the first release, and measures how far later vintages move.

### 2.6 Per-capita growth, real gross domestic income, GNI versus GDP

- **Per-capita growth.** This is roughly (1 + GDP growth) / (1 + population growth) − 1. Indonesia's population is «Population (2025): 284 million» [IMF26]. The population growth rate needed here was *not sourced in this pass*; use BPS projections.
- **Real gross domestic income (real GDI) and terms of trade.**
  - «Real gross domestic income (real GDI) measures the purchasing power of the total incomes generated by domestic production.» [SNA08]
  - «The SNA also recognizes that the growth in the volume of GDP and the growth of an economy’s real income are not the same because of trading gains or losses resulting from changes in international terms of trade.» [SNA08]
  - For a commodity exporter this gap is large in boom and bust years. Indonesia's export mix: «Main exports (percent of total, 2024): base metal (18), coal (14), palm oil (8), oil and gas (8), textile and products (4)» [IMF26].
- **GNI versus GDP.** «GNI is equal to GDP less primary incomes payable to non-resident units plus primary incomes receivable from non-resident units.» [SNA08] Indonesia pays out more primary income than it receives: profits on foreign direct investment and interest. So GNI is below GDP, and the gap can grow when foreign-owned output grows, for example nickel smelting. The size of the gap was *not sourced in this pass*; use BI's balance of payments.

### 2.7 The IMF's data-quality frameworks

- **SDDS (1996)**, the Special Data Dissemination Standard. It sets coverage, frequency and timeliness, and requires an advance release calendar and a national summary data page. «Indonesia subscribes to the Special Data Dissemination Standard (SDDS) since September 1996 and publishes the data on its National Summary Data Page.» [IMF26]
- **SDDS Plus (2012)** is a higher tier. We found no evidence that Indonesia adheres to it (*unverified*).
- **DQAF**, the Data Quality Assessment Framework, is the IMF's checklist for a dataset. It covers integrity, methodological soundness, accuracy and reliability, serviceability (timeliness, consistency, revision policy) and accessibility (*description not quote-verified*). It underpinned the data modules of the ROSC (Report on the Observance of Standards and Codes).
- **Indonesia's ROSC data module** (IMF Country Report 05/255, July 2005): «This report on the Observance of Standards and Codes on Data Module for Indonesia highlights that the Indonesian statistical system is undergoing fundamental transition.» [ROSC05] No later ROSC data module for Indonesia was found.
- **Data adequacy rating in Article IV reports.** The rating scale runs:
  - «The data provided to the Fund are adequate for surveillance.» (A)
  - «The data provided to the Fund have some shortcomings but are broadly adequate for surveillance.» (B) [IMF26]
  - C and D are lower grades.

  Indonesia's 2025 result is in section 3.8.

### 2.8 What a careful reader should compute to judge growth

1. **Use real values.** Use y-o-y growth of constant-price GDP for the headline, and note that it lags turning points.
2. **Build a seasonally adjusted series and its q-o-q growth.** Do this yourself, since BPS publishes none. Use a standard method such as X-13ARIMA-SEATS on constant-price GDP. Report both q-o-q and annualised rates.
3. **Compute contributions to y-o-y growth by expenditure component, including inventories and the discrepancy.** Under a fixed base, a component's contribution is (component this quarter − same quarter last year) ÷ GDP same quarter last year. Flag quarters where inventories plus the discrepancy carry a large share.
4. **Compare production-side and expenditure-side growth.** Their gap is the change in the discrepancy.
5. **Compare the household consumption deflator with the CPI.** A persistent gap moves real consumption growth (section 2.3).
6. **Measure base-year drift.** From BPS's 17-industry current- and constant-price tables, build an annually chain-linked volume index (annual-overlap method) and compare its growth with the official fixed-2010 growth.
7. **Track vintages.** Compare first releases (Appendix A) with the latest series.
8. **Compute per-capita growth, real GDI (terms-of-trade adjusted) and GNI growth** next to GDP.
9. **Compare variability, not just levels.** Is official growth smoother than a combination of independent indicators? This is the "excess smoothness" test of [FHS21]; the case's check G-G8 covers part of it.
10. **Cross-check with evidence the statistics office does not compile.** Examples: partner-country trade records, ship and port data, electricity (including captive power), tax receipts and night lights. Fix the pass marks in advance, as the case already does.

---

## 3. Question 2: how BPS computes growth, and from what data

### 3.1 Base year and rebasing

- **2000 to 2010 (in 2015).** The switch is visible in BPS's own press-release abstracts:
  - the 2014 Q3 release (5 Nov 2014) still reported «PDB atas dasar harga konstan 2000 mencapai Rp745,6 triliun» [BPSAPI];
  - the 2015 Q1 release (5 May 2015) reported GDP «atas dasar harga konstan 2010 mencapai Rp2.157,5 triliun» [BPSAPI].

  A BPS regional page from December 2014 says «BPS will release official GDP base year 2010 on February, 2015 at the time of the release of quarterly GDP (the 4th Quarter of GDP 2014).» [JATIM14] (snippet). The rebasing came with the move to the 2008 SNA, per that page's title, "Perubahan tahun dasar PDB Indonesia berbasis SNA 2008".
- **Current base.** «Saat ini tahun dasar yang digunakan BPS-RI dalam penghitungan PDB adalah tahun dasar 2010.» [PDBQ21] ("The base year currently used by BPS in computing GDP is 2010.")
- **Next rebasing: 2025 base year, first publication expected early 2027.**
  - «Beyond progress underlined above, they are working on the GDP rebasing, with first publication of the rebased GDP expected in early 2027 (with a 2025 base year).» [IMF26]
  - «These welcome initiatives include preparations for a GDP rebasing (expected in early 2027), plans to adopt the newest statistical standards in national accounts and balance of payments over the medium term (SNA 2025 and BPM7),» [IMF26]
- **Conflict to resolve.** A BPS training deck on SlideShare, dated March 2024, discusses rebasing to a 2022 base and cites the UN Statistical Commission's advice to rebase every 5–10 years [SLIDE24] (snippet). The IMF text from December 2025 says 2025. Treat 2025 as the latest stated plan, and confirm with BPS.

### 3.2 Fixed base, not chain-linked

BPS's real GDP is "harga konstan 2010": constant 2010 prices with fixed 2010 weights. For example, «atas dasar harga konstan 2010 mencapai Rp3.396,3 triliun» for 2025 Q2 [BPSAPI]. The IMF's "C" rating on national-accounts coverage «reflects the need for an updated base year (currently 2010)» [IMF26].

No BPS statement was found on whether the 2025 rebasing will bring annual chain-linking (open question).

### 3.3 Production approach: 17 industries and their main data sources

GDP by industry uses the 17 KBLI categories (KBLI is Indonesia's standard industrial classification): «Dalam penyusunan PDB menurut lapangan usaha, klasifikasi yang digunakan mencakup tujuh belas kategori lapangan usaha» [PDBQ21]. BPS states the three approaches and says which one the quarterly book uses:
- «GDP is compiled using three standard approaches:» [PDBQ21]
- «This publication presents GDP compiled according to the production approach (GDP by industry) on a quarterly basis.» [PDBQ21]

The table below gives BPS's own English description of quarterly data sources, from *Produk Domestik Bruto Indonesia Triwulanan 2021–2025* (released 16 October 2025). For rows marked †, the category was inferred from page order, because the text interleaves English and Indonesian columns.

| Category | Main source (verbatim) |
|---|---|
| A Agriculture, forestry, fishing | «Production data for this category are sourced from the Directorate of Food Crops, Horticulture, and Plantation Statistics, and the Directorate of Forestry, Livestock Farming, and Fisheries Statistics, Statistics Indonesia (BPS);» [PDBQ21]. Prices: «Price data and price indicators such as producer prices and farmer price indices are obtained from the Directorate of Price Statistics, Statistics Indonesia (BPS).» [PDBQ21] |
| B Mining and quarrying | «Mining commodity production data are are obtained from the Directorate General of Oil and Gas and the Directorate General of Mineral and Coal at the Ministry of Energy and Mineral Resources (MEMR); the Directorate of Industrial Statistics, Statistics Indonesia (BPS); and from specialized surveys conducted by the Directorate of Production Accounts, Statistics Indonesia.» [PDBQ21] (the doubled "are are" is in the original) |
| C Manufacturing | Oil and gas: «Production data for the Coal and Oil & Gas Refineries are provided by the Directorate General of Oil and Gas, Ministry of Energy and Mineral Resources and the Directorate of Industrial Statistics, Statistics Indonesia.» Non-oil: «Meanwhile, production indicators for the Non-Oil and Gas Manufacturing subsector, ranging from food and beverage to other manufacturing, repair services and installation of machinery and equipment are derived from the Large and Medium Industry Survey (IBS) and the Small Manufacturing Industry Survey (IMK) conducted by the Directorate of Industrial Statistics, Statistics Indonesia.» [PDBQ21] |
| D Electricity and gas † | «Production and price data are obtained from PT. PLN and PT. PGN.» «Meanwhile, electricity subsidies data are sourced from the Ministry of Finance.» [PDBQ21] |
| E Water, waste | «Production data are sourced from the Directorate of Industrial Statistics, Statistics Indonesia; from special surveys conducted by the Directorate of Production Accounts, Statistics Indonesia; and from Regional Revenue and Expenditure Budget (APBD) records via the Ministry of Finance.» [PDBQ21] |
| F Construction | «Production indicators for construction-input commodities are obtained from the Indonesian Cement Association (ASI), the Directorate of Industrial Statistics, the Directorate of Production Accounts, and the Directorate of Distribution Statistics, Statistics Indonesia.» [PDBQ21] |
| G Trade, motor-vehicle repair † | «Repair estimates utilize transportation statistics from the Directorate of Distribution Statistics, Statistics Indonesia, the Association of Indonesian Automotive Industries (Gaikindo), and the Indonesian Motorcycle Industry Association (AISI).» «Calculations for car and motorcycle trade employ output data from the automotive, motorcycle, and spare-part industries obtained from the Directorate of Production Accounts, Statistics Indonesia.» [PDBQ21]. The method for other wholesale and retail trade was *not captured* (open question). |
| H Transport and storage | «Production indicator data are obtained from the Directorate of Distribution Statistics, Statistics Indonesia; PT ASDP Indonesia Ferry; financial statements of warehousing and support-service companies listed on the Indonesia Stock Exchange (IDX); and financial reports of PT Transgasindo.» [PDBQ21] |
| I Accommodation and food † | «Production indicators are sourced from the Directorate of Financial, Information Technology, and Tourism Statistics (KTIP), Statistics Indonesia, and from the National Socio-Economic Survey (Susenas).» [PDBQ21] |
| J Information and communication | «Telecommunications data are drawn from the financial statements of publicly listed telecommunication companies such as PT Telekomunikasi Selular (Telkomsel), PT Indosat and subsidiaries, XL Axiata, PT Bakrie Telecom, and PT Smartfren Telecom.» [PDBQ21] |
| K Finance and insurance | «Data sources include Bank Indonesia (BI); the Financial Services Authority (OJK); the Indonesia Stock Exchange (IDX); the Indonesian Clearing and Guarantee Corporation (KPEI); the Indonesian Central Securities Depository (KSEI); and the Directorate of Financial, Information Technology, and Tourism Statistics, Statistics Indonesia.» [PDBQ21] |
| L Real estate † | «Production indicator data are derived from Bank Indonesia; the Directorate of Population Statistics and Employment; and the Directorate of Social Welfare Statistics, Statistics Indonesia.» [PDBQ21] |
| M, N Business services † | «Production indicator data are obtained from the Directorate of Population Statistics, Statistics Indonesia.» [PDBQ21] |
| O Public administration, defence † | «Data on the state budget realizations are obtained from the Directorate General of Budget Financing, Ministry of Finance.» [PDBQ21] |
| P Education † | «Quarterly data for this category are obtained from multiple sources, such as the state budget realization data (APBN/ APBD) and various specialized surveys conducted by the Directorate of Production Accounts and the Directorate of Expenditure Accounts, Statistics Indonesia.» [PDBQ21] |
| Q Health and social work † | «Quarterly data for this category are obtained from various sources, including state budget realization data (APBN/ APBD), the National Socio-Economic Survey (Susenas), and specialized surveys conducted by the Directorate of Production Accounts and the Directorate of Expenditure Accounts, Statistics Indonesia.» [PDBQ21] |
| R, S, T, U Other services † | «Quarterly data for this category are obtained from special surveys conducted by the Directorate of Production Accounts, Statistics Indonesia.» [PDBQ21] |

**Points that matter for the case.**
1. **Manufacturing.** Non-oil manufacturing moves with BPS's own IBS/IMK surveys, the same family as the case's check G-G1 (large/medium factory output index).
2. **Electricity.** Electricity comes from PLN and PGN, the state power and gas companies. Industrial "captive" generation inside smelter parks is not mentioned. Whether it sits in category C or D is an open question that matters for the electricity-versus-manufacturing critique (section 4.4).
3. **Services.** Several service industries rely on employment-based indicators (population and employment directorates), company accounts or "special surveys" whose design is not published in this text.

### 3.4 Expenditure approach: components and sources

Sources are from *PDB Indonesia Menurut Pengeluaran 2014–2018* (BPS, 30 May 2019), the most recent expenditure-method text read in this pass. The 2021–2025 edition, released 29 May 2026 at 17 MB, was not downloaded; methods may have been updated.

| Component | What BPS says |
|---|---|
| Household consumption (PK-RT) | Sources listed: «Pengeluaran konsumsi per kapita hasil Survei Sosial Ekonomi Nasional (Susenas).» «Pengeluaran konsumsi rumah tangga hasil Survei Biaya Hidup (SBH) 2012;» «Data-data sekunder lainnya, termasuk data administratif Kementerian/Lembaga dan data asosiasi;» «Indeks Harga Konsumen (IHK).» Method, step 1: «Pengeluaran konsumsi per kapita menurut komoditas konsumsi Susenas dikalikan dengan proyeksi jumlah penduduk, sehingga diperoleh nilai estimasi awal PK-RT menurut komoditas konsumsi Susenas;» Step 2: «Bridging hasil estimasi awal PK-RT menurut komoditas konsumsi Susenas ke dalam COICOP hingga level subkelas (5 digit COICOP)» [PDBX19]. In plain English: Susenas per-person spending × projected population, mapped to the international consumption classification (COICOP), plus the 2012 cost-of-living survey (SBH), administrative and association data, and the CPI. |
| Government consumption (PK-P) | The expenditure-side text was *not captured*. The production side of public administration uses state budget realisation data from the Ministry of Finance (section 3.3). Budget realisation (APBN/APBD) is the likely source (*unverified for this component*). |
| Investment (PMTB) | «Penghitungan PMTB dengan cara tidak langsung, disebut sebagai pendekatan arus komoditas (commodity flow approach).» «Sedangkan pendekatan “tidak langsung” adalah dengan menghitung berdasarkan alokasi dari total penyediaan produk (barang/jasa) yang menjadi barang modal di berbagai industri, atau disebut sebagai pendekatan “arus komoditas”.» [PDBX19]. This means: the total supply of capital goods (domestic output plus imports) allocated to investment. For quarterly construction, the production side uses cement and construction-input data (3.3). |
| Change in inventories | «Secara umum, komponen perubahan inventori dihitung berdasarkan» … «nilai persediaan (konsep stok)» [PDBX19] (the sentence is broken by the page layout): in general, from the value of stocks at two points in time. LPEM FEB UI describes the 2026 Q1 inventory figure as an «SUT inventory residual» [LPEM26]. SUT means supply-and-use table; a residual is what is left after the other items are estimated. BPS's quarterly inventory method was *not found* (open question). |
| Exports and imports | «Ekspor impor menggunakan prinsip pencatatan dengan basis akrual di mana» goods are recorded at change of ownership, using «waktu pencatatan pada dokumen kepabeanan» (customs documents), and «data ekspor dan impor dari dokumen kepabeanan perlu dikonversi terlebih dahulu dengan kurs transaksi rata-rata» [PDBX19]. Services trade comes from the balance of payments, BI's domain (*not quote-verified*). The IMF notes «the remaining (albeit declining) inconsistencies between the national accounts and BOP trade data,» [IMF26]. |
| Statistical discrepancy | «karena perbedaan dalam pendekatan estimasi, sumber data maupun metoda pengukuran,» «terjadinya selisih atau diskrepansi statistik merupakan hal yang wajar.» [PDBX19] ("because of differences in estimation approach, data sources and measurement methods, a difference or statistical discrepancy is normal"). |

### 3.5 How the quarterly figures are estimated

- **Same concepts as the annual accounts.** «The concepts and definitions applied to quarterly GDP are consistent with those used in the annual GDP compilation and other BPS publications.» [PDBQ21]
- **Three growth rates.** BPS publishes:
  - q-to-q: «The chain quarterly growth rates (q-to-q) for quarters I, II, III, and IV of year t (previous quarter = 100), are:» [PDBQ21];
  - y-on-y: «The quarterly growth rates against the same quarter of the previous year (y-on-y) for quarters I, II, III, and IV of year t (same quarter in previous year = 100), are:» [PDBQ21];
  - c-to-c: the year to date against the same period a year earlier.
- **Q-to-q is not seasonally adjusted.** For example, 2025 Q2 grew «4,04 persen (q-to-q)» [BPSAPI] and 2026 Q1 «terkontraksi sebesar 0,77 persen ( q-to-q )» [BPSAPI]. Unadjusted q-to-q rates mix seasonal swings with genuine change; BPS itself notes that quarterly GDP shows changes «that may result from seasonal effects, trends, and business cycles» [PDBQ21].
- **Method.** As 3.3 shows, the quarterly estimates move with production and price indicators per industry. A description of how BPS benchmarks quarters to annual totals (for example, the Denton method or pro rata) was *not found in the captured text* (open question).

### 3.6 Regional GDP (PDRB) and the national total

- BPS publishes quarterly PDRB for 38 provinces, by industry and by expenditure. The press release reports a spatial split; for 2025 Q2: «Pada triwulan II-2025, provinsi-provinsi di Pulau Jawa masih menjadi motor utama perekonomian Indonesia secara spasial, dengan kontribusi sebesar 56,94 persen terhadap PDB nasional dan pertumbuhan ekonomi sebesar 5,24 persen (y-on-y).» [BPSAPI]
- How provincial totals are reconciled with the national figure was *not found in this pass*: whether the provinces sum to national GDP, and what any residual is called or how big it is. BPS's yearly *PDRB Provinsi-Provinsi di Indonesia Menurut Lapangan Usaha 2021–2025* (13 April 2026, 21.6 MB) is the place to look. The case's check G-G5 (provincial GDP vs electricity) depends on this.

### 3.7 Publication calendar, revisions, seasonal adjustment

- **Calendar.** Quarterly GDP comes out about five weeks after the quarter ends, on the 5th of February, May, August and November, or the next working day. The release dates come from the BPS press-release list [BPSAPI]:

  | Year | Releases |
  |---|---|
  | 2024 | 5 Feb, 6 May, 5 Aug, 5 Nov |
  | 2025 | 5 Feb, 5 May, 5 Aug, 5 Nov |
  | 2026 | 5 Feb, 5 May, 5 Aug |

  The February release also gives the full-year figure; for example, «Ekonomi Indonesia tahun 2025 tumbuh sebesar 5,11 persen, lebih tinggi dibandingkan capaian tahun 2024 yang mengalami pertumbuhan sebesar 5,03 persen ( c-to-c ).» [BPSAPI] Indonesia's advance release calendar is posted on the IMF's Dissemination Standards Bulletin Board under the SDDS (*not read in this pass*).
- **Revision labels.** Recent years are flagged as provisional in tables: «* Angka sementara/ preliminary figures», «** Angka sangat sementara/very preliminary figures;» [PDBQ21], plus a third level, "very very preliminary". A written BPS revision policy was *not found* (open question).
- **What revisions look like.** The case's proposal found y-o-y growth barely changes after first release [PROP]. Two vintages of 2025 Q1 show the pattern: the total holds while components and the discrepancy shift.
  - Total at constant prices: «3.264,5» in the 2025 Q2 release [BRS25Q2] and «3.264,6» in the 2026 Q1 release [BRS26Q1].
  - Discrepancy at constant prices: 71,1 → 69,9.
  - Imports at constant prices: 622,3 → 621,3.
  - Government consumption at constant prices: 187,9 → 188,2.

  These figures are our reading of the two Table 4s. This is one quarter and two vintages only; the pattern should be checked over all vintages.
- **Seasonal adjustment.** BPS publishes no seasonally adjusted quarterly accounts. The IMF lists «the absence of seasonally adjusted quarterly national accounts» among the national-accounts shortcomings [IMF26].

### 3.8 SDDS status and IMF assessments

- **SDDS.** Indonesia has subscribed since September 1996 [IMF26].
- **ROSC data module.** July 2005. It found the system «undergoing fundamental transition» [ROSC05]. No later data ROSC was found.
- **2025 Article IV** (Country Report 26/10; staff report dated December 2025, Board discussion January 2026):
  - «Indonesia’s data is broadly adequate for surveillance, though it could be strengthened further in some areas (Annex IV).» [IMF26]
  - «Data provision is broadly adequate for surveillance.» [IMF26]
  - «However, some shortcomings remain on the areas of national accounts, external, price and fiscal statistics.» [IMF26]
  - «The "C" assessment on coverage of National Accounts data reflects the need for an updated base year (currently 2010), while the lack of granularity resides in absence of a breakdown of investment data in national accounts between public and private and the absence of seasonally adjusted quarterly national accounts.» [IMF26]
  - The IMF's own table attributes much of recent growth to stocks: «2023 2024 Real GDP (percent change) 5.0 5.0» and «Change in stocks 2/ 0.5 1.0 Net exports 2/ 0.7 0.0 Statistical discrepancy 2/ -0.2 -0.6», where «2/ Contribution to GDP growth (percentage points).» [IMF26] So, in the IMF's table, stock changes contributed 1.0 point of 2024's 5.0% growth, and the discrepancy −0.6 point.

---

## 4. Question 3: critiques and debates, set out neutrally

The case reports where evidence agrees or disagrees with official figures. Below, critics' claims and official responses appear side by side in their own words. Inclusion is not endorsement.

### 4.1 The "smooth 5%"

**The pattern.** These are BPS first releases of y-o-y growth; Appendix A gives the verbatim sentence for every quarter. The statistics are our arithmetic, using the population standard deviation.

| Period | Quarters | Mean | Standard deviation | Range |
|---|---|---|---|---|
| 2015 Q1–2019 Q4 | 20 | 5.01% | 0.16 pt | 4.67–5.27% |
| 2023 Q1–2025 Q3 | 11 | 5.03% | 0.08 pt | 4.87–5.17% |
| 2022 Q1–2026 Q2 | 18 | 5.16% | 0.23 pt | 4.87–5.72% |

Bloomberg's summary: «headline growth has consistently come in around 5%, outside of the pandemic.» [BBG26]

**Readings, both ways.** Steadiness by itself proves nothing.

*Reasons it could be genuine:*
- a large, consumption-led economy with stable demand;
- y-o-y rates average over four quarters (section 2.5).

*Reasons it could be partly a product of method:*
- indicator extrapolation and benchmarking smooth quarterly paths (2.5);
- fixed 2010 weights (2.2);
- residual items that can absorb shocks (4.2).

*The comparison from China:* Fernald, Hsu and Spiegel found China's «measured GDP has been excessively smooth since 2013, and adds little information relative to combinations of other indicators.» [FHS21] They also found that «Chinese statistics have broadly become more reliable in measuring cyclical fluctuations over time.» [FHS21]

The fair test compares the volatility of official growth with that of independent indicators, as the case's check G-G8 does; G-G8 found **agrees**. A second fair test compares the volatility of Indonesia's growth with peers', using the same data source for all (open question).

### 4.2 The statistical discrepancy and inventories

**BPS's own expenditure tables**, in trillion rupiah:

| Item | 2025 Q1 | 2025 Q2 | Source |
|---|---|---|---|
| Inventories, current prices | 175,0 | 154,9 | [BRS25Q2] |
| Inventories, constant 2010 prices | 85,2 | 75,2 | [BRS25Q2] |
| Discrepancy, current prices | 262,9 | 322,1 | [BRS25Q2] |
| Discrepancy, constant 2010 prices | 71,1 | 102,4 | [BRS25Q2] |
| GDP, constant 2010 prices | 3.264,5 | 3.396,3 | [BRS25Q2] |

- **2025 Q2 release** (BRS No. 74/08/Th. XXVIII, 5 August 2025), Table 4. The columns are «Triw I-2025 Triw II-2025 Triw I-2025 Triw II-2025», current prices first, then constant 2010 prices. The rows:
  - «5. Perubahan Inventori 175,0 154,9 85,2 75,2»
  - «Diskrepansi Statistik1 262,9 322,1 71,1 102,4»
  - «Produk Domestik Bruto (PDB) 5.665,9 5.947,0 3.264,5 3.396,3» [BRS25Q2]
- **The discrepancy as a share of GDP at current prices**, 2024 Q1, 2024 Q2, 2025 Q1, 2025 Q2: «Diskrepansi Statistik1 3,92 4,62 4,64 5,42» [BRS25Q2]. So it rose from 4.62% of GDP in 2024 Q2 to 5.42% in 2025 Q2. At constant prices it was 102.4 of 3,396.3 trillion, about 3.0% of GDP (our arithmetic).
- **2026 Q1 release** (BRS No. 48/05/Th. XXIX, 5 May 2026), Table 4. The columns are «Triw I-2025 Triw IV-2025 Triw I-2026 Triw I-2025 Triw IV-2025 Triw I-2026», current then constant. The rows:
  - «5. Perubahan Inventori 175,0 8,7 216,3 85,2 4,2 104,0»
  - «Diskrepansi Statistik1 260,8 198,0 297,3 69,9 15,6 73,5»
  - «Produk Domestik Bruto (PDB) 5.665,9 6.147,2 6.187,2 3.264,6 3.474,5 3.447,7» [BRS26Q1]
- **Our arithmetic on 2026 Q1.**
  - Y-o-y growth at constant prices: 3,447.7 / 3,264.6 = +5.61%, which matches the headline.
  - Inventories rose 85.2 → 104.0, which contributes **0.58 point**.
  - The discrepancy rose 69.9 → 73.5, which contributes **0.11 point**.
  - Together, **about 0.69 of the 5.61 points**.
  - The "25-fold jump" critics cite is the quarter-on-quarter move from 2025 Q4 to 2026 Q1: 8.7 → 216.3 trillion at current prices (×24.9), or 4.2 → 104.0 at constant prices (×24.8). Against a year earlier, the rise is +22% (85.2 → 104.0). Both comparisons are arithmetically correct, but they answer different questions. Inventories were unusually low in 2025 Q4: 0.14% of GDP, against 3.09% in 2025 Q1 and 1.85% for 2025 as a whole, per «5. Perubahan Inventori 1,85 3,09 0,14 3,50» [BRS26Q1].
- **The IMF's annual view** (section 3.8): stock changes contributed 0.5 point of growth in 2023 and 1.0 point in 2024; the discrepancy contributed −0.2 and −0.6 point [IMF26].
- **BPS's position on the discrepancy in general**: a discrepancy is «hal yang wajar» (normal) given different sources and methods [PDBX19].
- **The critics' position**: LPEM FEB UI calls the 2026 Q1 inventory move an «SUT inventory residual» and writes that the «Rp100T surge is questionable» [LPEM26]. Bloomberg reports the UI note's view that the inventory jump «almost certainly does not reflect rational economic behavior.» [BBG26]

### 4.3 The 2025 Q2 figure of 5.12%

**The figure.**
- «Ekonomi Indonesia triwulan II-2025 terhadap triwulan II-2024 mengalami pertumbuhan sebesar 5,12 persen (y-on-y).» [BPSAPI]
- Reuters: «The pace was higher than the 4.8% median forecast of 26 analysts polled by Reuters.» [REUT25]

| Critics, in their words | BPS and government, in their words |
|---|---|
| **CELIOS** wrote to the UN Statistics Division and the UN Statistical Commission on 8 August 2025 with «a request to review the 5.12 percent year-on-year economic growth data.» [TEMPO25]. Executive director Bhima Yudhistira: «So, on what basis can the manufacturing industry grow by 5.68 percent year-on-year?» and «Transparent answers are needed for conflicting data.» Policy director Media Wahyudi Askar: «Inaccurate economic data, especially if growth is exaggerated, can mislead policy-making.» [TEMPO25]. Per Tempo's account, CELIOS also asked for an investigation of the GDP calculation, a peer review by independent experts and more transparency at BPS [TEMPO25]. Reuters, reporting not quoting: Bhima «alleged that the government was» «politicising data to make it more likely that economic growth would reach Prabowo's 8% target by 2029.» [REUT25] | **BPS (Deputy Moh. Edy Mahmud, release day, 5 Aug 2025)**: «this quarter’s growth was primarily driven by robust household consumption.», citing «the extended national holidays that boosted population mobility.» and noting that «exports of goods and services surged by 10.67 percent» [BPSEN25]. On manufacturing: «This growth in the manufacturing sector was mainly driven by rising domestic and international demand,» [BPSEN25]. On investment: «Termasuk juga proyek nasional program 3 juta rumah,» (the national 3-million-homes programme) [ITRUST25]. |
| **Manufacturing data point.** BPS's own table shows manufacturing growth in the row «C. Industri Pengolahan -0,67 1,38 4,55 5,68 5,12 1,13», where 5,68 is 2025 Q2 y-on-y. Manufacturing's share of GDP is in «C. Industri Pengolahan 19,28 18,52 19,25 18,67» (2024 Q1, 2024 Q2, 2025 Q1, 2025 Q2) [BRS25Q2]. CELIOS contrasted this with the Purchasing Managers' Index (PMI), which showed contraction [TEMPO25]. Tempo does not name the PMI's publisher; the widely cited Indonesian manufacturing PMI is S&P Global's. | **BPS head Amalia Adininggar Widyasanti (interview, 11 Aug 2025)**: «Data-data kami kumpulkan juga dari daerah oleh BPS se-Indonesia,» (we also collect data from the regions through BPS offices across Indonesia), and on manufacturing: «Ini sejalan dengan data Prompt Manufacturing Index (PMI) Bank Indonesia (BI) ...» [ITRUST25]. Note: BPS points to **Bank Indonesia's** Prompt Manufacturing Index, a different survey from the purchasing managers' index the critics cite. |
| **INDEF** (Andry Satrio Nugroho): «Inaccuracy and transparency problems are crucial.» [REUT25] **CORE** (Mohammad Faisal), reported: Q2 «diverged significantly from all the leading indicators,» «particularly on household consumption and investment.» [REUT25] **LPEM FEB UI** (Jahen Rezki), reported: company earnings «showed declining revenues, contrasting with the GDP report.» [REUT25] **APINDO** (Sutrisno Iwantono): «I'm not saying the data is wrong,» [REUT25] | **BPS on standards**, as reported by Reuters: «Indonesia's statistics bureau upholds international standards in its work, its chief Amalia Adininggar Widyasanti told» reporters [REUT25]. **Government**: Coordinating Minister Airlangga Hartarto, asked about data massaging: «There's no such thing.» [REUT25]. The Coordinating Ministry said the government trusts BPS whether results are favourable or not (snippet, [TEMPO25c]). |
| **The UN's handling.** CELIOS said «The UN Statistical Commission responded that they will discuss the matter internally within the UN» (snippet, [TEMPO25b]). Voi reported a reply from the Commission's chair, Georges-Simon Ulrich, forwarding the letter to UNSD (snippet, [VOI25]). No outcome was found. | **BPS's engagement.** Bloomberg reports: «Last August, after quarterly data showed the country grew the fastest in two years, the statistics office invited a number of local economists to provide clarification.» [BBG26]. A search summary says the BPS head said on 19 August 2025 that BPS had not changed its method and had used more complete data (snippet, unverified). |

### 4.4 The 2026 Q1 figure of 5.61%

**The figure.**
- «Ekonomi Indonesia triwulan I-2026 terhadap triwulan I-2025 mengalami pertumbuhan sebesar 5,61 persen ( y-on-y ).» [BPSAPI]
- BPS's industry table: «C. Industri Pengolahan -1,01 5,04 1,03» and «D. Pengadaan Listrik dan Gas -5,23 -0,99 -0,01» (q-to-q, y-on-y, source of growth) [BRS26Q1].
- BPS's text: «serta Pengadaan Listrik dan Gas yang masing-masing terkontraksi sebesar 2,14 persen dan 0,99 persen.» [BRS26Q1] Here mining contracted 2.14% and electricity and gas 0.99%.

| Critics, in their words | Government and BPS, in their words |
|---|---|
| **Indonesian Economists Alliance (AEI)**: «As one example, AEI highlighted that the electricity sector recorded a contraction of 0.99%» «while the manufacturing sector reportedly expanded 5.04%,» and «If those inconsistencies are corrected, a more reasonable growth estimate would likely range between 4.4% and 5.2%.» [JG26] | **Government Communications Agency** (emailed to Bloomberg): «Scrutiny is welcome, but it should be based on careful reading of data,». The Q1 data «is supported by a broader set of real-sector signals.» It called the economists' reading «too mechanical.» and said «It is normal and healthy for statistical authorities to engage with economists, analysts, and market participants» [BBG26]. A search summary adds that it cited a year-on-year base effect and industry's growing use of its own power supply, not captured in official statistics (snippet). |
| **LPEM FEB UI** note "Indonesia GDP Growth — First Quarter 2026: Behind the 5.61% Headline": «Strikingly, BPS's own data reveals an internal inconsistency: the Electricity, Gas & Water sector recorded negative value-added growth (−0.99%), while Manufacturing is reported at +5.04%.» «This correction, based on internal inconsistencies, yields a more realistic Q1-2026 GDP estimate of 4.6–4.9%.» «Preliminary conclusion: the 5.61% headline is largely explained by temporary factors, and an inconsistency within BPS's own production-side data indicates this figure is likely overstated.» [LPEM26] The same note states its own caveat: «This creates what we term a composition effect: aggregate electricity growth does not directly reflect industrial electricity consumption growth.» [LPEM26] | **BPS**: Bloomberg reports that BPS «didn't respond to requests for comment.» [BBG26]. No BPS statement on the AEI or LPEM points was found (open question). The Finance Minister was reported as saying BPS data are independent of government intervention (snippet, [BINDO26]). |

**Measurement note for the case.** The case's check G-G3 (electricity value added vs electricity distributed) found **agrees**. The 2026 Q1 dispute turns on whether captive power in smelter parks and industrial estates sits outside category D. If it does, then both the "electricity vs manufacturing" critique and the GCA's reply depend on coverage, not arithmetic. This can be tested with energy-ministry data on captive capacity (open question).

### 4.5 Academic critiques

- **Peer-reviewed, Indonesia-specific.** No peer-reviewed paper was found that tests the accuracy of Indonesia's national GDP growth. The nearest are:
  - The *Bulletin of Indonesian Economic Studies* (BIES) survey "Is This Time Different? Indonesia's Response to Uncertainty" (vol. 61, no. 3, 2025). It cites the CELIOS letter of 8 August and, per a search summary, notes that the BPS head did not present the Q2 2025 release and that BPS should act to regain public trust (snippet, [BIES25]; full text blocked, 403).
  - A 2026 BIES article, "Prabowonomics: Can Indonesia Really Grow at 8%?" [BIES26]. Only its title was seen.
- **University research notes.** LPEM FEB UI's 2026 Q1 note [LPEM26], above. It is an institutional working note, not peer-reviewed.
- **Night-lights literature using Indonesia.** These studies test the satellite proxy, not BPS:
  - Gibson and co-authors (Journal of Development Economics, 2021) use Indonesian data. Per a search summary, they find the lights–GDP relation is close to proportional in cities but poor in rural areas with the older DMSP satellite data, and better with VIIRS (snippet, [GIB21]).
  - A 2025 National Economic Council working paper finds a significant but small correlation between Black Marble lights and national and provincial GDP (snippet, [DEN25]).

  Lesson: night lights are a weak check on Indonesia-wide growth, and better for urban and provincial patterns.
- **Cross-country.** Martinez (2022): «I study the overstatement of economic growth in autocracies by comparing self-reported GDP figures to night-time light recorded by satellites from outer space.» «The results suggest that autocracies overstate yearly GDP growth by approximately 35%.» [MART22] This is a cross-country method. It says nothing specific about Indonesia, and its classification of Indonesia was not checked.

### 4.6 How other countries' statistics were questioned and then tested: a model for a fair test

China is the main precedent. The studies disagree with one another, which is itself the lesson: a fair test can find over- or under-statement, or neither.

- **Trading-partner data** (Fernald, Hsu and Spiegel, 2021, *Journal of International Money and Finance*): «Externally-reported imports are likely to be relatively well-measured and free from domestic manipulation.» They find statistics «have broadly become more reliable» but GDP «excessively smooth since 2013» [FHS21]. The case's G-G7 (exports vs partners' imports) uses the same idea.
- **Night lights as a referee** (Clark, Pinkovskiy and Sala-i-Martin, NBER WP 23323; later *China Economic Review*): «We use data on satellite-recorded nighttime lights as an independent benchmark for comparing various published indicators of the state of the Chinese economy.» Their result was the opposite of the usual suspicion: growth estimates «are consistent with the rate of Chinese growth being higher than is reported in the official statistics.» [CPS]
- **Forensic re-estimation from tax data** (Chen, Chen, Hsieh and Song, *Brookings Papers on Economic Activity* 2019):
  - «China’s national accounts are based on data collected by local governments.»
  - «The adjustments made by the NBS average 5% of GDP since the mid-2000s.»
  - «Relative to the official numbers, we estimate that GDP growth from 2010-2016 is 1.8 percentage points lower and the investment and savings rate in 2016 is 7 percentage points lower.» [CHEN19]
  - The parallel for Indonesia is the provincial-to-national reconciliation (3.6).
- **Not verified in this pass.** Rawski's (2001) critique of China's late-1990s growth, and the "Li Keqiang index" (electricity, rail freight and bank loans). Both are often cited.

**Principles the case can adopt from these studies.** These are our synthesis, not quotes.
1. **Independent evidence.** Use evidence the statistics office does not produce: partner trade, satellites, tax receipts, utility data.
2. **Movement and volatility, not levels.** Compare co-movement and volatility, as well as levels.
3. **Pre-registration.** Fix tests and pass marks before looking. The case already does this.
4. **Honest explanations first.** List them before calling a gap: coverage (captive power), base year, seasonal timing, revisions.
5. **Both directions.** Report results either way, with ranges.
6. **Responses side by side.** Ask the statistics office for its response and publish it next to the result.

---

## 5. Data we could use

| Dataset | Publisher | Coverage | Access | Licence |
|---|---|---|---|---|
| Quarterly GDP by industry and by expenditure, current and constant 2010 prices (vars 65, 1955, 1956, per [PROP]) | BPS | 2010 Q1–2026 Q2 | WebAPI, free key (in `.env`) | BPS terms of use; attribution (*licence not checked in this pass*) |
| First-release growth sentences (press-release abstracts) | BPS | 2009–2026, 61 releases | WebAPI `model/pressrelease`, keyword "Ekonomi Indonesia Triwulan" | as above |
| Quarterly BRS PDFs with inventory and discrepancy rows, current and constant prices | BPS | one per quarter; each has the current and previous quarter | PDF links in the WebAPI release records | as above |
| Provincial GDP, quarterly (vars 2267, 2268, 533, 534) | BPS | 38 provinces | WebAPI | as above |
| *PDB Indonesia Triwulanan 2022–2026* (methods and tables) | BPS | 2022–2026 | PDF, 24.8 MB, released 16 Oct 2026 | as above |
| *PDB Indonesia Menurut Pengeluaran 2021–2025* (expenditure methods) | BPS | 2021–2025 | PDF, 17.0 MB, released 29 May 2026 | as above |
| *PDRB Provinsi-Provinsi ... 2021–2025* (regional methods, reconciliation) | BPS | 2021–2025 | PDF, 21.6 MB, released 13 Apr 2026 | as above |
| Supply-and-use and input-output tables (weights, inventory residual) | BPS | 2016 (inter-regional), 2020 | publications | as above |
| Export and import price or unit-value indices (for real GDI) | BPS | monthly or quarterly | WebAPI | as above |
| Population projections (for per-capita growth) | BPS | annual | WebAPI | as above |
| Primary income in the balance of payments (for GNI) | Bank Indonesia (SEKI) | quarterly | Excel | BI terms (*not checked*) |
| BI Prompt Manufacturing Index | Bank Indonesia | quarterly | web or PDF | BI terms (*not checked*) |
| S&P Global Indonesia Manufacturing PMI | S&P Global | monthly | headline only, via press | proprietary; cite headlines only |
| National Summary Data Page (SDDS) | Bank Indonesia / IMF | latest quarters | web; vintages via web archives | BI/IMF terms (*not checked*) |
| 2025 Article IV, data adequacy annex | IMF | 2025 | PDF (Country Report 26/10) | IMF copyright; quotation with attribution |
| GDP, GNI, terms-of-trade adjustment, population | World Bank WDI | annual | API | CC BY 4.0 (*not re-checked*) |
| Seasonally adjusted Indonesian GDP, if any | OECD quarterly accounts or IMF IFS | ? | API | *existence for Indonesia unverified* |
| Partner-country trade (mirror data) | UN Comtrade | annual or monthly | public preview API | in use by G-G7 |
| Ship calls and cargo | IMF PortWatch | daily, 2019– | open API | in use |
| VIIRS Black Marble night lights | NASA | daily and monthly, 2012– | Earthdata (token held) | NASA open data (*terms not re-checked*) |
| Electricity sales; captive power capacity | PLN statistics; Ministry of Energy (ESDM) | annual | PDF | *not checked* |
| Tax receipts (APBN KiTa) | Ministry of Finance | monthly | PDF | in use |

---

## 6. Open questions

1. **Rebasing plan.** The IMF says a 2025 base year, first published in early 2027; a 2024 BPS training deck discussed 2022. Confirm with BPS:
   - the base year;
   - whether annual chain-linking will be adopted;
   - how the back series will be linked;
   - whether seasonally adjusted quarterly accounts and a public/private investment split will come with it.
2. **Inventory method.** How BPS estimates quarterly change in inventories. Is it a residual from supply-and-use balancing, as LPEM says? Why was it near zero in 2025 Q4 (0.14% of GDP), and is that a regular Q4 pattern?
3. **Contributions for every quarter.** Compute y-o-y contributions of inventories and the discrepancy for every quarter from vars 1955/1956. Only 2026 Q1 (our arithmetic) and the IMF's 2023–2024 annual figures are in this note.
4. **Captive power.** Is captive or off-grid power generation in industrial parks (for example nickel smelters) recorded in category D (electricity) or inside C (manufacturing)? This decides how to read both the 2026 Q1 electricity/manufacturing dispute and check G-G3.
5. **PDRB reconciliation.** Do provincial GDPs sum to national GDP? If not, how big is the gap and what is it called? Check the regional publication.
6. **Benchmarking and deflation.** How BPS benchmarks quarters to annual totals (pro rata or Denton-type), and whether annual value added uses double deflation.
7. **Wholesale and retail trade.** The method beyond motor vehicles was not captured; this is about 13% of GDP (*share not verified here*).
8. **Revision policy.** No written BPS revision policy was found. Build a vintage table: first releases are in Appendix A, and later vintages could be pulled from archived BRS PDFs.
9. **BPS's response to the 2026 Q1 critiques.** BPS did not comment to Bloomberg. Check DPR hearing records from May–June 2026.
10. **The CELIOS letter and the UN.** Find the letter's full text (the CELIOS page now returns 404; a Scribd copy exists) and any UN outcome.
11. **PMI comparison.** BPS cites BI's Prompt Manufacturing Index; critics cite a purchasing managers' index, most likely S&P Global's. Put both against IBS output for 2025 Q2 and 2026 Q1.
12. **Consumption deflator vs CPI.** The IMF flags a gap. Measure it from BPS current and constant household consumption against the CPI, by year.
13. **Peer volatility.** Compare the volatility of y-o-y growth with ASEAN peers (Philippines, Malaysia, Thailand, Viet Nam) from one consistent source.
14. **Unverified items.** The following need a primary-source quote before publication:
    - the content of the 2025 SNA changes;
    - the DQAF description;
    - SDDS Plus status;
    - the 2025 Article IV staff report dates;
    - Rawski (2001) and the Li Keqiang index.

---

## 7. Sources

Fetched or read on 25 October 2026. The tag in brackets is used above.

| Tag | Publisher, title, date | URL | How read |
|---|---|---|---|
| SNA08 | UN, EC, IMF, OECD, World Bank, *System of National Accounts 2008* (2009) | https://unstats.un.org/unsd/nationalaccount/docs/SNA2008.pdf | local |
| UNSC56 | UN Statistical Commission, *Report on the fifty-sixth session* (March 2025), E/2025/24–E/CN.3/2025/37 | https://unstats.un.org/UNSDWebsite/statcom/session_56/documents/2025-37-FinalReport-EE.pdf | local |
| SNA25 | UN et al., *2025 SNA*, pre-edited version | https://unstats.un.org/unsD/nationalaccount/docs/2025_SNA_Pre-edit.pdf | not read |
| QNA1, QNA6, QNA7, QNA8, QNA11 | IMF, *Quarterly National Accounts Manual, 2017 Edition*, chapters 1, 6, 7, 8 and 11 | https://www.imf.org/external/pubs/ft/qna/pdf/2017/chapter1.pdf (and chapter6, 7, 8, 11) | local |
| IMF26 | IMF, *Indonesia: 2025 Article IV Consultation—Press Release; Staff Report; and Statement by the Executive Director*, Country Report No. 26/10 (January 2026) | https://www.imf.org/-/media/files/publications/cr/2026/english/1idnea2026001-source-pdf.pdf | local |
| ROSC05 | IMF, *Indonesia: Report on the Observance of Standards and Codes—Data Module*, Country Report No. 05/255 (July 2005), abstract | https://ideas.repec.org/p/imf/imfscr/2005-255.html | local |
| BPSAPI | BPS WebAPI press-release list, keyword "Ekonomi Indonesia Triwulan", pages 1–7 (61 releases) | https://webapi.bps.go.id/v1/api/list/model/pressrelease/lang/ind/domain/0000/keyword/Ekonomi%20Indonesia%20Triwulan/page/1/key/{KEY}/ | local |
| BRS25Q2 | BPS, BRS "Pertumbuhan Ekonomi Indonesia Triwulan II-2025", No. 74/08/Th. XXVIII, 5 Aug 2025 (brs_id 150773) | PDF link in the BPSAPI record | local |
| BRS26Q1 | BPS, BRS "Pertumbuhan Ekonomi Indonesia Triwulan I-2026", No. 48/05/Th. XXIX, 5 May 2026 (brs_id 169698) | PDF link in the BPSAPI record | local |
| PDBQ21 | BPS, *Produk Domestik Bruto Indonesia Triwulanan 2021–2025 / Quarterly GDP of Indonesia 2021–2025*, 16 Oct 2025 (pub_id 04bf932a1a65d15545e6de15) | via BPS WebAPI publication list | local |
| PDBX19 | BPS, *Produk Domestik Bruto Indonesia Menurut Pengeluaran 2014–2018*, 30 May 2019 (pub_id f64addf76895ec4999c04f57) | via BPS WebAPI publication list | local |
| BPSEN25 | BPS, "Indonesia's Economic Growth Reaches 5.12 Percent in Q2-2025", 5 Aug 2025 | https://www.bps.go.id/en/news/2025/08/05/741/indonesia-s-economic-growth-reaches-5-12-percent-in-q2-2025.html | web |
| REUT25 | Reuters, "Indonesian economic researchers question upside surprise in Q2 GDP growth", 6 Aug 2025 (via Investing.com) | https://www.investing.com/news/economy-news/indonesian-economic-researchers-question-upside-surprise-in-q2-gdp-growth-4172209 | web |
| TEMPO25 | Tempo English (Ilona Estherina), "Celios Requests UN Audit on Indonesia's Economic Growth Q2 2025 Report", 8 Aug 2025 | https://en.tempo.co/read/2037514/celios-requests-un-audit-on-indonesias-economic-growth-q2-2025-report (read via the repost at https://www.asia-pacific-solidarity.net/news/2025-08-08/celios-requests-un-audit-indonesias-economic-growth-q2-2025-report.html) | web |
| TEMPO25b | Tempo English, "Celios Says UN Has Responded to Audit Request for BPS Economic Growth Data", Aug 2025 | https://en.tempo.co/read/2038668/celios-says-un-has-responded-to-audit-request-for-bps-economic-growth-data | snippet |
| TEMPO25c | Tempo English, "Gov't Reacts to Call for UN Audit on Q2 2025 Economic Growth Data", Aug 2025 | https://en.tempo.co/read/2037709/govt-reacts-to-call-for-un-audit-on-q2-2025-economic-growth-data | snippet (fetch returned 403) |
| VOI25 | VOI, "UN Statistics Commission Responds To Celios Report On Anomaly Data On Indonesia's Economic Growth 5.12 Percent", Aug 2025 | https://voi.id/en/economy/505384 | snippet |
| CELIOS25 | CELIOS, "CELIOS Sends Letter to UN Over Suspected Irregularities in Indonesia's Economic Growth Data" | https://celios.co.id/celios-sends-letter-to-un-over-suspected-irregularities-in-indonesias-economic-growth-data/ (404 on 25 Oct 2026); letter on Scribd: https://www.scribd.com/document/899330242/ | not read |
| ITRUST25 | Investortrust.id (Maulana Kautsar Rahmad), "Kepala BPS Jawab Keraguan Publik Soal Pertumbuhan Ekonomi 5,12%", 11 Aug 2025 | https://investortrust.id/macro/75321/kepala-bps-jawab-keraguan-publik-soal-pertumbuhan-ekonomi-5-12 | web |
| JG26 | Jakarta Globe (Natasha Khairunisa), "Indonesian Economists Question Validity of Reported 5.61% Q1 Growth", 24 May 2026 | https://jakartaglobe.id/business/indonesian-economists-question-validity-of-reported-561-q1-growth | web |
| BBG26 | Bloomberg (Harry Suhartono, Grace Sihombing), "Indonesia's Surprisingly Good GDP Has Analysts Doubting the Data", 29 May 2026 | https://www.bloomberg.com/news/articles/2026-05-29/indonesia-s-surprisingly-good-gdp-has-analysts-doubting-the-data (read via the BusinessMirror repost, 31 May 2026: https://businessmirror.com.ph/2026/05/31/indonesias-robust-growth-narrative-faces-credibility-test-over-gdp-data/) | web |
| LPEM26 | LPEM FEB UI, "Indonesia GDP Growth — First Quarter 2026: Behind the 5.61% Headline" (2026; exact date not captured; authors named in coverage as Mohammad Ikhsan and Teuku Riefky, per snippet) | https://lpem.org/?sdm_process_download=1&download_id=21117 | local |
| BINDO26 | Business Indonesia, "BPS Records Indonesia's Economic Growth at 5.11% in 2025" | https://business-indonesia.org/news/bps-records-indonesia-s-economic-growth-at-5-11-in-2025 | snippet |
| BIES25 | *Bulletin of Indonesian Economic Studies* 61(3), "Is This Time Different? Indonesia's Response to Uncertainty" (2025), doi 10.1080/00074918.2025.2588819 | https://www.tandfonline.com/doi/full/10.1080/00074918.2025.2588819 | snippet (fetch returned 403) |
| BIES26 | *Bulletin of Indonesian Economic Studies*, "Prabowonomics: Can Indonesia Really Grow at 8%?" (2026), doi 10.1080/00074918.2026.2638632 | https://www.tandfonline.com/doi/pdf/10.1080/00074918.2026.2638632 | title only |
| FHS21 | Fernald, Hsu, Spiegel, "Is China fudging its GDP figures? Evidence from trading partner data", *Journal of International Money and Finance* 110 (2021), abstract | https://ideas.repec.org/a/eee/jimfin/v110y2021ics0261560620302187.html (working paper: https://www.frbsf.org/wp-content/uploads/wp2019-19.pdf) | local |
| CPS | Clark, Pinkovskiy, Sala-i-Martin, "China's GDP Growth May be Understated", NBER WP 23323 (2017), abstract | https://www.nber.org/papers/w23323 | local |
| CHEN19 | Chen, Chen, Hsieh, Song, "A Forensic Examination of China's National Accounts", NBER WP 25754 (2019); *BPEA* 2019(1), abstract | https://www.nber.org/papers/w25754 | local |
| MART22 | Martinez, "How Much Should We Trust the Dictator's GDP Growth Estimates?", *Journal of Political Economy* (2022), abstract | https://ideas.repec.org/a/ucp/jpolec/doi10.1086-720458.html | local |
| GIB21 | Gibson et al., "Which night lights data should we use in economics, and where?", *Journal of Development Economics* (2021) | https://www.sciencedirect.com/science/article/abs/pii/S0304387820301772 | snippet |
| DEN25 | Dewan Ekonomi Nasional, "Forecasting Indonesian National and Provincial GDP using Nighttime Light Index" (2025) | https://dewanekonomi.go.id/en/publications/forecasting-indonesian-national-and-provincial-gdp-using-nighttime-light-index-en | snippet |
| JATIM14 | BPS Jawa Timur, "Perubahan Tahun Dasar PDB Indonesia Berbasis SNA 2008", 31 Dec 2014 | https://jatim.bps.go.id/en/news/2014/12/31/2/perubahan-tahun-dasar-pdb-indonesia-berbasis-sna-2008.html | snippet |
| SLIDE24 | "Materi Rebasing Tahun Dasar PDB-PDRB" (BPS training material, March 2024, SlideShare) | https://www.slideshare.net/slideshow/materi-rebasing-tahun-dasar-pdb-pdrb-pptx/283392142 | snippet |
| PROP | openstudy, `docs/proposal-gdp-crosscheck.md` (draft 2, 25 Sep 2026) | local file | local |

<!-- APPENDIX A -->
## Appendix A. BPS first-release year-on-year growth, 2014 Q4 to 2026 Q2

Generated by script from the BPS WebAPI press-release abstracts [BPSAPI], fetched 25 October 2026. Each row is the first release of that quarter. The sentence is verbatim from the abstract; HTML was stripped and whitespace collapsed. The 2014 Q4 figure is the first release on the 2010 base, per [JATIM14] (snippet). Statistics in section 4.1 use these values.

| Quarter | y-o-y growth (%) | Release date | brs_id | Verbatim sentence |
|---|---|---|---|---|
| 2014 Q4 | 5.01 | 2015-02-05 | 41862 | Ekonomi Indonesia triwulan IV-2014 bila dibandingkan triwulan IV-2013 (y-on-y) tumbuh sebesar 5,01 persen melambat bila dibandingkan periode yang sama tahun sebelumnya sebesar 5,61 persen. |
| 2015 Q1 | 4.71 | 2015-05-05 | 40574 | Ekonomi Indonesia triwulan I-2015 terhadap triwulan I-2014 tumbuh 4,71 persen (y-on-y) melambat dibanding periode yang sama pada tahun 2014 sebesar 5,14 persen. |
| 2015 Q2 | 4.67 | 2015-08-05 | 39316 | Ekonomi Indonesia triwulan II-2015 terhadap triwulan II-2014 (y-on-y) tumbuh 4,67 persen, melambat dibanding capaian triwulan II-2014 yang tumbuh 5,03 persen dan triwulan I-2015 yang tumbuh 4,72 persen. |
| 2015 Q3 | 4.73 | 2015-11-05 | 37954 | Ekonomi Indonesia triwulan III-2015 terhadap triwulan III-2014 (y-on-y) tumbuh 4,73 persen meningkat dibanding triwulan II-2015 yang tumbuh 4,67 persen, namun melambat dibanding capaian triwulan III-2014 yang tumbuh 4,92 persen. |
| 2015 Q4 | 5.04 | 2016-02-05 | 36710 | Ekonomi Indonesia triwulan IV-2015 bila dibandingkan triwulan IV-2014 (y-on-y) tumbuh sebesar 5,04 persen tertinggi dibanding triwulan-triwulan sebelumnya tahun 2015, yaitu masing-masing sebesar 4,73 persen (triwulan I); 4,66 persen (triwulan II) dan 4,74 persen (triwulan III). |
| 2016 Q1 | 4.92 | 2016-05-04 | 35428 | Ekonomi Indonesia triwulan I-2016 terhadap triwulan I-2015 tumbuh 4,92 persen (y-on-y) meningkat dibanding periode yang sama pada tahun 2015 sebesar 4,73 persen. |
| 2016 Q2 | 5.18 | 2016-08-05 | 34014 | Ekonomi Indonesia triwulan II-2016 terhadap triwulan II-2015 (y-on-y) tumbuh 5,18 persen, meningkat dibanding triwulan II-2015 sebesar 4,66 persen dan triwulan I-2016 sebesar 4,91 persen. |
| 2016 Q3 | 5.02 | 2016-11-07 | 32708 | Ekonomi Indonesia triwulan III-2016 terhadap triwulan III-2015 (y-on-y) tumbuh 5,02 persen, melambat dibanding triwulan II-2016 yang tumbuh 5,19 persen. |
| 2016 Q4 | 4.94 | 2017-02-06 | 31798 | Ekonomi Indonesia triwulan IV-2016 bila dibandingkan triwulan IV-2015 (y-on-y) tumbuh 4,94 persen. |
| 2017 Q1 | 5.01 | 2017-05-05 | 30132 | Ekonomi Indonesia triwulan I-2017 terhadap triwulan I-2016 tumbuh 5,01 persen (y-on-y) meningkat dibanding capaian triwulan I-2016 sebesar 4,92 persen. |
| 2017 Q2 | 5.01 | 2017-08-07 | 28836 | Ekonomi Indonesia triwulan II-2017 terhadap triwulan II-2016 tumbuh 5,01 persen (y-on-y). |
| 2017 Q3 | 5.06 | 2017-11-06 | 27094 | Ekonomi Indonesia triwulan III-2017 terhadap triwulan III-2016(y-on-y) tumbuh 5,06 persen. |
| 2017 Q4 | 5.19 | 2018-02-05 | 448 | Ekonomi Indonesia triwulan IV-2017 bila dibandingkan triwulan IV-2016 (y-on-y) tumbuh 5,19 persen. |
| 2018 Q1 | 5.06 | 2018-05-07 | 450 | Ekonomi Indonesia triwulan I-2018 terhadap triwulan I-2017 tumbuh 5,06 persen (y-on-y) meningkat dibanding capaian triwulan I-2017 sebesar 5,01 persen. |
| 2018 Q2 | 5.27 | 2018-08-06 | 452 | Ekonomi Indonesia triwulan II-2018 terhadap triwulan II-2017 tumbuh 5,27 persen (y-on-y). |
| 2018 Q3 | 5.17 | 2018-11-05 | 454 | Ekonomi Indonesia triwulan III-2018 terhadap triwulan III-2017tumbuh 5,17 persen (y-on-y). |
| 2018 Q4 | 5.18 | 2019-02-06 | 648 | Ekonomi Indonesia triwulan IV-2018 dibanding triwulan IV-2017 tumbuh 5,18 persen (y-on-y). |
| 2019 Q1 | 5.07 | 2019-05-06 | 650 | Ekonomi Indonesia triwulan I-2019 terhadap triwulan I-2018tumbuh 5,07 persen (y-on-y), meningkat dibanding capaiantriwulan I-2018 yang sebesar 5,06 persen. |
| 2019 Q2 | 5.05 | 2019-08-05 | 652 | Ekonomi Indonesia triwulan II-2019 dibanding triwulan II-2018 tumbuh 5,05 persen (y-on-y). |
| 2019 Q3 | 5.02 | 2019-11-05 | 654 | Ekonomi Indonesia triwulan III-2019 terhadap triwulan III-2018 tumbuh 5,02 persen (y-on-y). |
| 2019 Q4 | 4.97 | 2020-02-05 | 900 | Ekonomi Indonesia triwulan IV-2019 dibanding triwulan IV-2018 tumbuh 4,97 persen (y-on-y). |
| 2020 Q1 | 2.97 | 2020-05-05 | 902 | Ekonomi Indonesia triwulan I-2020 terhadap triwulan I-2019 tumbuh sebesar 2,97 persen (y-on-y), melambat dibanding capaian triwulan I-2019 yang sebesar 5,07 persen. |
| 2020 Q2 | -5.32 | 2020-08-05 | 904 | Ekonomi Indonesia triwulan II-2020 terhadap triwulan II-2019 mengalami kontraksi pertumbuhan sebesar 5,32 persen (y-on-y). |
| 2020 Q3 | -3.49 | 2020-11-05 | 906 | Ekonomi Indonesia triwulan III-2020 terhadap triwulan III-2019 mengalami kontraksi pertumbuhan sebesar 3,49 persen (y-on-y). |
| 2020 Q4 | -2.19 | 2021-02-05 | 936 | Ekonomi Indonesia triwulan IV-2020 terhadap triwulan IV-2019 mengalami kontraksi pertumbuhan sebesar 2,19 persen (y-on-y). |
| 2021 Q1 | -0.74 | 2021-05-05 | 938 | Ekonomi Indonesia triwulan I-2021 terhadap triwulan I-2020 mengalami kontraksi pertumbuhan sebesar 0,74 persen (y-on-y). |
| 2021 Q2 | 7.07 | 2021-08-05 | 940 | Ekonomi Indonesia triwulan II-2021 terhadap triwulan II-2020 mengalami pertumbuhan sebesar 7,07 persen (y-on-y). |
| 2021 Q3 | 3.51 | 2021-11-05 | 32 | Ekonomi Indonesia triwulan III-2021 terhadap triwulan III-2020 mengalami pertumbuhan sebesar 3,51 persen (y-on-y). |
| 2021 Q4 | 5.02 | 2022-02-07 | 88 | Ekonomi Indonesia triwulan IV-2021 terhadap triwulan IV-2020 mengalami pertumbuhan sebesar 5,02 persen (y-on-y). |
| 2022 Q1 | 5.01 | 2022-05-09 | 134 | Ekonomi Indonesia triwulan I-2022 terhadap triwulan I-2021 tumbuh sebesar 5,01 persen (y-on-y). |
| 2022 Q2 | 5.44 | 2022-08-05 | 190 | Ekonomi Indonesia triwulan II-2022 terhadap triwulan II-2021 tumbuh sebesar 5,44 persen (y-on-y). |
| 2022 Q3 | 5.72 | 2022-11-07 | 238 | Ekonomi Indonesia triwulan III-2022 terhadap triwulan III-2021 mengalami pertumbuhan sebesar 5,72 persen (y-on-y). |
| 2022 Q4 | 5.01 | 2023-02-06 | 63086 | Ekonomi Indonesia triwulan IV-2022 terhadap triwulan IV-2021 mengalami pertumbuhan sebesar 5,01 persen (y-on-y). |
| 2023 Q1 | 5.03 | 2023-05-05 | 63084 | Ekonomi Indonesia triwulan I-2023 terhadap triwulan I-2022 tumbuh sebesar 5,03 persen (y-on-y). |
| 2023 Q2 | 5.17 | 2023-08-07 | 65915 | Ekonomi Indonesia triwulan II-2023 terhadap triwulan II-2022 tumbuh sebesar 5,17 persen(y-on-y). |
| 2023 Q3 | 4.94 | 2023-11-06 | 65955 | Ekonomi Indonesia triwulan III-2023 terhadap triwulan III-2022 mengalami pertumbuhan sebesar 4,94 persen (y-on-y). |
| 2023 Q4 | 5.04 | 2024-02-05 | 67718 | Ekonomi Indonesia triwulan IV-2023 terhadap triwulan IV-2022 mengalami pertumbuhan sebesar 5,04 persen ( y-on-y ). |
| 2024 Q1 | 5.11 | 2024-05-06 | 67757 | Ekonomi Indonesia triwulan I-2024 terhadap triwulan I-2023 tumbuh sebesar 5,11 persen ( y-on-y ). |
| 2024 Q2 | 5.05 | 2024-08-05 | 67796 | Ekonomi Indonesia triwulan II-2024 terhadap triwulan II-2023 tumbuh sebesar 5,05 persen ( y-on-y ). |
| 2024 Q3 | 4.95 | 2024-11-05 | 67835 | Ekonomi Indonesia triwulan III-2024 terhadap triwulan III-2023 tumbuh sebesar 4,95 persen ( y-on-y ). |
| 2024 Q4 | 5.02 | 2025-02-05 | 150703 | Ekonomi Indonesia triwulan IV-2024 terhadap triwulan IV-2023 mengalami pertumbuhan sebesar 5,02 persen ( y-on-y ). |
| 2025 Q1 | 4.87 | 2025-05-05 | 150738 | Ekonomi Indonesia triwulan I-2025 terhadap triwulan I-2024 mengalami pertumbuhan sebesar 4,87 persen ( y-on-y ). |
| 2025 Q2 | 5.12 | 2025-08-05 | 150773 | Ekonomi Indonesia triwulan II-2025 terhadap triwulan II-2024 mengalami pertumbuhan sebesar 5,12 persen (y-on-y). |
| 2025 Q3 | 5.04 | 2025-11-05 | 150808 | Ekonomi Indonesia triwulan III-2025 terhadap triwulan III-2024 mengalami pertumbuhan sebesar 5,04 persen ( y-on-y ). |
| 2025 Q4 | 5.39 | 2026-02-05 | 169697 | Ekonomi Indonesia triwulan IV-2025 terhadap triwulan IV-2024 mengalami pertumbuhan sebesar 5,39 persen ( y-on-y ). |
| 2026 Q1 | 5.61 | 2026-05-05 | 169698 | Ekonomi Indonesia triwulan I-2026 terhadap triwulan I-2025 mengalami pertumbuhan sebesar 5,61 persen ( y-on-y ). |
| 2026 Q2 | 5.29 | 2026-08-05 | 169699 | Ekonomi Indonesia triwulan II-2026 tumbuh sebesar 5,29 persen dibanding triwulan II-2025 ( y-on-y ). |
