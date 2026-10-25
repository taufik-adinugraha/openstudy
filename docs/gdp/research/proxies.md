# Independent proxies for checking Indonesia's GDP growth

Research notes for the GDP case revamp ("Is Indonesia's 5% growth real?"). Part: PROXIES.
Compiled 2026-10-25. Research only: nothing here has been run against our data.

**Wording rule for everything below.** When a proxy and the official figure move apart, we say
the evidence *agrees* or *disagrees* with the official figure. We never say the figure is wrong.
Every proxy has its own blind spots, and they are listed next to it.

**How to read the sources.** Each figure carries a source code in square brackets, such as [L4].
Section 7 lists every source with its publisher, title, date and URL, followed by the exact
verbatim quotes. Quote lines there start with `> ` and contain the source text unchanged, so a
script can find them (after collapsing runs of spaces and line breaks into a single space).
"[unverified]" marks anything we did not open or check in this session.

**Terms used (defined once).**
- *Proxy*: a series that is not GDP but moves with some part of it, such as electricity sold.
- *Elasticity*: the percentage change in one series that goes with a 1% change in another.
  Direction matters. "GDP on lights" (used by Henderson et al.) answers "how much more GDP for 1%
  more light?". "Lights on GDP" (used by Beyer et al.) answers the reverse question.
- *Nowcast*: an estimate of GDP for the current or just-finished quarter, made before the
  statistics office publishes it.
- *Dynamic factor model (DFM)*: a model that pulls one common "activity" signal out of many
  monthly series and maps it onto quarterly GDP.
- *RMSE (root mean squared error)*: the typical size of a model's miss, in the units of the
  target. Here that is percentage points of year-on-year GDP growth (our reading; the tables do not
  state the unit).
- *R² (R-squared)*: the share of the variation in the target that a model explains (0 to 1).
- *DMSP and VIIRS*: two generations of night-light satellite sensors. DMSP data run 1992–2013, are
  coarse, blurred and capped at a maximum value ("top-coded"). VIIRS data run from 2012, are
  calibrated, and are available monthly.
- *Mirror trade*: a partner country's records of trade with Indonesia, compiled by that partner
  and not by BPS.
- *Wholesales / retail sales (vehicles)*: wholesales are factory-to-dealer shipments. Retail sales
  are dealer-to-buyer sales.
- *Gross vs net tax receipts*: gross receipts are before refunds to taxpayers ("restitusi"). Net
  receipts are after refunds.

---

## 1. Summary (10 lines)

1. Night lights are the best-studied independent proxy. Across countries, a 1% rise in light goes with about 0.3% more GDP (annual DMSP data, 1992–2008) [L1]. For emerging economies, a 1% rise in quarterly GDP goes with a 1.55% rise in VIIRS light [L8].
2. In Indonesia, lights track city output well and rural output poorly. Across 497 districts (GRDP 2011–2016), the VIIRS elasticity is 0.93–0.95 for cities (kota) but only 0.08–0.09, imprecisely estimated, for regencies (kabupaten) [L4]. A BPS staff test on provinces found lights significant but with an adjusted R² of 0.10, and not significant in 2020 [L9].
3. Martinez (JPE 2022) used lights to estimate that autocracies overstate yearly growth by about 35% [L2]. The method is cross-country and says nothing about Indonesia unless someone applies it, so we should not quote it as a finding about Indonesia.
4. Published Indonesian nowcasts already use most proxies on our list. One dynamic factor model with 11 indicators (exports, imports by use, cement, car sales, PMI, …) missed GDP growth by 0.30 points at the end of the quarter, against 0.455 for a simple autoregressive benchmark (28 quarters, 2002–2014) [N1]. Bank Indonesia staff nowcast consumption and investment from vehicle sales, cement, electricity and loans [N2].
5. We found no public Indonesia-specific nowcast from the IMF, the World Bank or the BIS. The World Bank/IMF contribution is the quarterly lights elasticity [L8]. Bank Indonesia's big-data and payment-data papers in BIS (IFC) bulletins could not be retrieved [unverified].
6. Tax data are a noisy consumption signal. Fiscal series correlate weakly with GDP, though they still improved a nowcast [N3]. Domestic VAT receipts jumped 53.9% in January–August 2026, which the finance minister put down to how refunds were managed, not to spending [M5].
7. The closest model for an independent "shadow" check is the San Francisco Fed's work on China. It used partner-reported imports as the benchmark and an index of eight non-GDP indicators. It found that official GDP growth was unusually smooth after 2013 while the other measures were not [N8]. That is the same "too stable" question people ask about Indonesia's ~5%.
8. Recommended shadow index: a national monthly-to-quarterly factor index built from 8–12 series that BPS does not produce, compared with official growth out of sample, with uncertainty bands. A provincial version would be annual, would rely on city-heavy proxies, and would be labelled weak for rural provinces.
9. New proxies that would add the most beyond the current case: car and motorbike sales, cement sales, bank credit and gross VAT (consumption and investment, monthly, long histories); TROPOMI NO₂ (industry, daily, by province; Indonesia was in the Banque de France test sample [N7]); and partners' exports *to* Indonesia of capital goods (an independent reading on investment).
10. Main gaps: nearly every proxy is weak for agriculture and the informal sector; smelters' own (captive) power stations fall outside PLN sales; tax, credit and import values are in money terms and need price deflators; TROPOMI data start in 2018; and the association data (Gaikindo, AISI, Asperssi) carry no stated licence.

---

## 2. Question 1: Which independent proxies can estimate or check GDP growth?

The case already uses electricity distributed by province, port cargo at the five main ports and
IMF PortWatch, the large/medium manufacturing production index, coal and nickel-ore tonnage, Susenas
household spending by province, and mirror trade (partners' recorded imports from Indonesia). The
site's night-lights case already processes VIIRS Black Marble monthly data for Indonesia.

**Why this matters now.** In August 2025 the research group CELIOS wrote to the UN Statistics
Division and the UN Statistical Commission. It asked for a review of the Q2 2025 growth figure of
5.12% year on year. It cited manufacturing growth that did not line up with a contracting
manufacturing PMI [M7]. This is CELIOS's claim, reported as a claim. Proxies are the tool for
testing such claims either way.

### 2.1 Night lights

- **The framework (Henderson, Storeygard & Weil).** Lights growth can be combined with official
  growth. Where national accounts are good, lights add little. Where they are worst, the best
  estimate gives "roughly equal weights" to the two [L1]. Among poor-data countries the combined
  estimate differs from official growth by up to 3 percentage points a year [L1].
  - Their prediction slope, a regression of GDP growth on lights growth, is 0.275 in the
    fixed-effects panel. It is 0.32 in long differences from 1992/93 to 2005/06. It stays "around
    0.3" for low- and middle-income countries [L1]. The panel covers about 177 countries a year,
    ending in 2008 [L1].
  - Indonesia is their worked example. From 1997 to 1998, lights fell 6% while real GDP fell 13%
    [L1].
  - In the same paper, electricity consumption had "essentially the same predictive power for GDP
    and the same elasticity as does lights" [L1].
  - Caveat: these numbers come from the working paper revised in December 2010. The published
    version (AER 2012) may differ slightly [unverified].
- **Chen & Nordhaus (PNAS 2011)** compared output and light for 1992–2008. Light has informational
  value mainly for countries with low-quality statistical systems [L6]. In other words, the better
  a country's statistics, the less lights add.
- **Martinez (JPE 2022).** The same growth in night light translates into higher *reported* GDP
  growth in authoritarian regimes [L2]. His main estimate is that autocracies overstate yearly
  growth by about 35%, so a true 2% is reported as 2.7% [L3]. The data are DMSP lights for
  1992–2013 [L3].
  - Relevance to Indonesia: this is a test of a *gradient across regime types*. Using it for one
    country needs a regime classification and a comparison group. We have not checked where
    Indonesia falls in his classification (see Open questions).
- **DMSP vs VIIRS.**
  - DMSP values are digital numbers from 0 to 63 "and have no interpretation in terms of radiance
    values" [L4]. The sensor blurs light and caps the brightest values (top-coding).
  - VIIRS (the Day/Night Band) "covers April 2012 to the present at monthly frequency" [L8].
  - For Indonesia, the noise in the city lights–GDP relationship is twice as large with DMSP: 64%
    of the variation is unexplained, against 32% with VIIRS [L4].
- **Quarterly elasticity (World Bank / IMF staff).** Beyer, Hu & Yao estimate that in emerging and
  developing economies "a 1 percent change in GDP is associated with a 1.55 percent change in
  nighttime lights" [L8]. Note the direction: this is lights on GDP. Inverting it gives about 0.65%
  of GDP per 1% of light (our arithmetic), which is not directly comparable with the ~0.3 above.
  The Henderson slope is pulled toward zero by noise in the light data [L1].
- **Indonesia, district level (Gibson, Olivia & Boe-Gibson).** They used 497 district units with
  GRDP for 2011–2016 [L4].
  - DMSP shows no significant relationship (elasticity −0.059). VIIRS gives 0.17–0.18 [L4].
  - Split by type, VIIRS gives 0.93–0.95 for cities (kota) but only 0.08–0.09, imprecisely
    estimated, for regencies (kabupaten) [L4].
  - Their conclusion is that lights do "not appear to be a suitable source of data to proxy for GDP
    in non-urban areas in developing countries like Indonesia" [L4].
  - They also find that lights are a better proxy "in the cross-section than for time-series
    changes" [L4]. That matters for growth checks, which are time-series questions.
  - The published version (JDE 2021) adds China and South Africa and keeps the conclusion that
    DMSP is "a poor proxy for GDP outside of cities" [L5].
- **Indonesia, province level (BPS staff, ISI World Statistics Congress 2021).** A quarterly
  random-effects panel of log GRDP on log VIIRS light gives a coefficient of 0.0201 and an adjusted
  R² of 0.1015 [L9].
  - Light "was not significant" in 2020, a result the authors attribute to the large informal
    sector [L9].
  - Predicted GRDP matched observed GRDP in some provinces (West Sumatra, Riau, Jambi, Bengkulu,
    North Sulawesi) but "does not reveal a promising result" elsewhere [L9].
  - The sample years are not in the extract we read [unverified].
- **Critiques for rural and farming areas.**
  - Keola, Andersson & Hall: "nighttime lights alone may not explain value-added by agriculture and
    forestry" [L7]. As summarised by Gibson et al., they find the light–GDP elasticity is positive
    where agriculture is under 20% of GDP and negative where it is above 20% [L4].
  - Other known confounders, not sourced here [unverified]: gas flares, lights from fishing boats,
    electrification that adds light without adding output, LED switching that changes light per
    unit of activity, and cloud and moon effects on monthly composites.
- **Our own earlier attempt (internal, not independent evidence).** The site's night-lights case
  calibrated quarterly year-on-year growth on lights growth. The slope was 0.002–0.007, with
  R² ≤ 0.01: lights "locate activity" (levels R² ~0.7) "but barely time it". Its out-of-sample
  province test won only 44% of the time and is displayed as a FAIL [I1].

### 2.2 Electricity consumption (PLN sales by customer group)

- PLN sold 317.69 TWh in 2025, up 3.75% from 306.22 TWh in 2024 [M4]. Sales are reported by
  customer group (household, business, industry, public/social). The case uses the provincial
  total; the split by group is not yet used.
- In cross-country data, electricity predicts GDP about as well as lights [L1]. Bank Indonesia
  staff used electricity consumption to nowcast investment [N2].
- BPS provincial offices republish PLN sales by distribution unit. For example, East Java has a
  table "Jumlah Listrik Terjual Menurut UP3 PLN" (electricity sold by PLN unit) [D4].

### 2.3 Cement consumption

- Domestic cement sales were 63.9 million tonnes in 2025, down about 1.5% from 64.9 million
  tonnes. National production fell about 4.5%, from 67.8 to 64.7 million tonnes [M1]. The
  association that publishes these figures, ASI, was renamed Asperssi in December 2025 [M1].
- Luciani et al. added domestic cement consumption to their nowcast "to capture information
  regarding the increasing role of construction activity" [N1]. Bank Indonesia staff used cement
  sales for investment [N2].

### 2.4 Vehicle sales (Gaikindo cars, AISI motorbikes)

- Car wholesales were 803,687 units in 2025, down from 865,723 in 2024. Retail sales fell 6.3% to
  833,692 [M2].
  - One outlet's own table totals 833,702, while its text says 833,692 [M3]. We use the text figure
    and flag the conflict.
- Motorbike (two-wheeler) sales were 6.4 million in 2025, up 1.3% [M2]. This comes from a news
  report citing AISI; we did not open AISI's own figure [unverified].
- Car sales (from PT Astra) were one of the 11 nowcast indicators [N1]. Motor-vehicle sales were the
  first consumption indicator in Bank Indonesia staff's nowcast [N2].

### 2.5 Retail sales and consumer confidence (Bank Indonesia surveys)

- **Retail Sales Survey (Survei Penjualan Eceran, SPE).**
  - It is monthly since September 1999. Its stated aim is early information on the direction of
    GDP from the consumption side [D2].
  - Since January 2015 it has polled about 700 retailers, chosen purposively (not at random), in
    10 cities [D2].
  - The Real Sales Index (IPR) for July 2026 was 224.9, up 1.1% year on year [D2].
- **Consumer Survey (Survei Konsumen).**
  - It is monthly since October 1999 and polls about 4,600 households in 18 cities [D1].
  - The Consumer Confidence Index (IKK) for September 2026 was 118.1. Above 100 means optimism
    [D1].
- **Track record.** Luciani et al. dropped Bank Indonesia's consumer confidence index because it
  showed a trend "difficult to reconcile with the state of the economy" [N1].

### 2.6 Credit growth (OJK / Bank Indonesia)

- Bank Indonesia staff used outstanding loans to nowcast investment, and the consumer-loan interest
  rate and deposits to nowcast consumption [N2].
- Bank lending is one of the three "Li Keqiang" indicators (see 2.14).
- We found no published Indonesia-specific credit–GDP elasticity in this session.

### 2.7 Tax receipts (VAT)

- Domestic VAT (PPN dalam negeri) rose 53.9% to Rp314.8 trillion in January–August 2026. The
  finance minister attributed this to the management of refunds in wholesale fuel trade [M5].
- Gross VAT plus luxury-goods tax grew 7.7% in January 2026, to Rp82.6 trillion. The government
  read this as a sign that household consumption was holding up [M6].
- So *net* VAT can move for administrative reasons. *Gross* VAT is the better consumption signal.
- Indonesian researchers, one from the Finance Ministry's Fiscal Policy Agency, found fiscal data
  have "low correlation coefficients to GDP" but still improved early estimates of GDP growth [N3].

### 2.8 Imports of capital goods and raw materials

- BPS publishes imports by use (consumption goods, raw materials, capital goods) monthly. In the
  Luciani et al. nowcast, the series start in March 2001 and are released 34 days after the month
  [N1].
- Exports were the single most informative release [N1]. Imports were also among the relevant
  ones.
- Independent version: partners' records of their exports *to* Indonesia. This is the same
  mirror-trade logic the case already uses for Indonesia's exports, and the logic of the San
  Francisco Fed's China benchmark [N8].

### 2.9 Freight, port and shipping data

- The case already has port cargo at five ports and IMF PortWatch.
- BPS also publishes domestic sea, rail and air freight monthly, and provincial offices publish
  passengers and cargo by port [D4]. National freight series were not opened this session
  [unverified].

### 2.10 Air passengers

- BPS national tables cover passengers at the main airports: domestic at 5 main airports,
  international at 4 [D4].
- Provincial tables exist by departure airport. Examples: East Kalimantan, and flights and
  passengers in Bali [D4].
- No published GDP correlation for Indonesia was found.

### 2.11 NO₂ from TROPOMI (Sentinel-5P)

- Nitrogen dioxide (NO₂) comes mostly from burning fuel in industry, power plants and traffic.
- Banque de France researchers found that daily NO₂ data significantly improve nowcasts of monthly
  industrial production, compared with benchmarks using PMIs and past values [N7].
  - Their panel covers 17 emerging and 16 advanced countries [N7], and Indonesia is among the
    emerging economies [N7].
  - The data must first be adjusted for weather [N7].
  - The link between NO₂ and industrial production depends on each country's manufacturing share
    (paraphrased from the abstract, which writes NO₂ with a subscript).
- The data are "Available daily, free-to-use, granular and covering all countries including those
  with limited statistics" [N7].
- Indonesian NO₂ studies we saw in search results deal with COVID-era Jakarta and air quality, not
  output [unverified].

### 2.12 Mobile and payment data

- **Mobile positioning data.** BPS already uses mobile positioning data (MPD) for its domestic
  tourism statistics [D3].
- **Social-media mobility.** A CSIS/Tenggara team found the daily Facebook Mobility Index "a
  considerably reliable predictor" of provincial GRDP in Java and Bali during COVID [N6]. Google's
  and Facebook's public mobility series have since stopped [unverified].
- **Payments.** Bank Indonesia publishes payment-system statistics such as QRIS, cards, e-money and
  BI-FAST [unverified: tables not opened]. Bank Mandiri's research unit publishes a
  transaction-based "Mandiri Spending Index" in press briefings. No method note was found
  [unverified].

### 2.13 Google Trends

- Indonesian provincial GRDP has been nowcast with macroeconomic, financial and Google Trends
  variables. The models "captured several economic expansions and contractions", and accuracy fell
  slightly when the pandemic was included [N5].
- The OECD Weekly Tracker turns Google Trends into weekly GDP estimates for 46 countries. We did not
  check whether Indonesia is one of them, and the page reportedly says new data are paused for
  revision [unverified; the OECD page blocked automated access].

### 2.14 Composite indices (the "Li Keqiang index" and its successors)

- **Origin.** In 2007 the future premier Li Keqiang was reported as saying that his province
  watched "alternative indicators" rather than official GDP. These were electricity consumption,
  rail cargo volume and, per the same passage, bank loans (the third item was not captured
  verbatim) [N8].
- **The rigorous successor.** Fernald, Hsu & Spiegel (San Francisco Fed) treat partner-reported
  imports as an outside benchmark. They build an eight-indicator China Cyclical Activity Tracker
  (C-CAT) [N8]. They find that "GDP adds little information relative to combinations of other
  indicators". They also find Chinese GDP growth showed little volatility after 2013, while "the
  C-CAT and imports, do not show this reduction in volatility" [N8].
- No Indonesian version of the Li Keqiang index was found in this session.

### 2.15 Nowcasting models for Indonesia

| Who | Method and inputs | Period | Result |
|---|---|---|---|
| Luciani, Pundit, Ramayandi, Veronese (Federal Reserve Board, ADB, Banca d'Italia; FEDS 2015-100) | DFM, 11 indicators | 2002–2014 | Beat simple benchmarks; end-of-quarter RMSE 0.298 against 0.455 for AR(2); careful indicator choice matters when data are weak [N1] |
| Tarsidin, Idham, Rakhman (Bank Indonesia journal, 2018) | DFM for consumption (vehicle sales, deposits, consumer-loan rate, M1, exchange rate) and investment (cement, vehicle production, electricity, loans, M1) | not captured | Consumption model "sound"; investment error larger but below the benchmark [N2] |
| Alifatussaadah et al. (IPB and Fiscal Policy Agency, 2019) | Fiscal plus 61 non-fiscal variables | not captured | Fiscal data weakly correlated with GDP but helpful [N3] |
| Tamara et al. (2020) | Six machine-learning models, 18 variables | 2013Q3–2019Q4 | Random forest best single model [N4] |
| Siringo Ringo & Monika (Bank Indonesia journal, 2022) | DFM and MIDAS by province, with Google Trends | not captured | Caught expansions and contractions; slightly worse with the pandemic included [N5] |
| Damuri et al. (ERIA, 2021) | Facebook mobility, MIDAS | COVID period | Reliable for provinces in Java and Bali [N6] |
| World Bank / IMF staff (Beyer, Hu, Yao, 2022) | Quarterly VIIRS–GDP elasticity | 2012 onward | 1.55 for emerging and developing economies [L8] |
| IMF, World Bank, BIS (Indonesia-specific) | — | — | No public Indonesia nowcast found in this session [unverified] |

---

## 3. Question 2: What each proxy tracks, how well, its pitfalls, access and provinces

Pitfalls that apply to most proxies:
- *Energy efficiency*: less electricity, light or NO₂ per unit of output over time.
- *Structural change*: a shift toward services, which use less energy and give off less light.
- *The informal sector*: largely absent from tax, credit and survey frames.
- *Price vs volume*: money values need price deflators; tonnes, units, kWh and passengers do not.

| Proxy | Tracks (part of GDP) | Indonesian track record (figure, period, source) | Main pitfalls | Access: frequency, coverage, licence, URL | Provinces? |
|---|---|---|---|---|---|
| Night lights (VIIRS) | Urban, non-farm activity; electrified population | District VIIRS elasticity 0.17–0.18 overall; cities 0.93–0.95; regencies 0.08–0.09, imprecise (GRDP 2011–2016) [L4]. Provinces: coefficient 0.0201, adjusted R² 0.1015; not significant in 2020 [L9]. Own quarterly test R² ≤ 0.01 [I1] | Rural, farming and informal activity invisible [L4][L7][L9]; better for levels than growth [L4]; flares, boats, LEDs, clouds [unverified] | Monthly from April 2012 [L8]; NASA Black Marble; NASA open data policy [unverified]; https://blackmarble.gsfc.nasa.gov/ (not opened this session) | Yes, gridded; already processed by the site's night-lights case |
| Electricity sales by customer group | Industry (industrial customers), services (business), household consumption | Cross-country: same predictive power as lights [L1]. Used for investment nowcast [N2]. 2025 sales +3.75% [M4]. No published Indonesian elasticity found | Captive power at smelters and industrial estates is outside PLN sales [unverified here; see the site's energy case]; new connections add sales without output; weather; tariff discounts; rooftop solar | Annual Statistik PLN (PDF); monthly series not found public [unverified]; licence not stated; https://web.pln.co.id/stakeholder/laporan-statistik (not opened) | Yes: BPS provincial tables by PLN unit [D4] |
| Cement (domestic sales) | Construction, i.e. investment in buildings and structures | In the 2002–2014 nowcast. Its release changed the nowcast RMSE little: 0.460 → 0.456 [N1]. Used for investment [N2]. 2025 domestic sales −1.5% [M1] | Lumpy government projects (bulk vs bagged cement); stockpiling; exports excluded; covers only one input to construction | Monthly, from Asperssi (formerly ASI) [M1]; Luciani et al. list BPS as their source [N1]; no open data page found; licence not stated [unverified] | Asperssi reports by region in the press [unverified] |
| Car sales (Gaikindo) | Household durable consumption; commercial vehicles are investment | In the 2002–2014 nowcast (release RMSE 0.442 → 0.440) [N1]. 2025 wholesales −7.2% vs 2024 [M2] | Tax incentives shift timing; wholesale vs retail stock swings; exports mixed in | Monthly; https://www.gaikindo.or.id/ (not opened); no stated licence [unverified] | Not confirmed [unverified]; vehicle registrations by province are an alternative [unverified] |
| Motorbike sales (AISI) | Mass-market durable consumption, credit-financed | Luciani et al. could not obtain the series [N1]. 2025: 6.4 million, +1.3% [M2] | Driven by multifinance credit terms | Monthly; https://www.aisi.or.id/ (not opened); no stated licence [unverified] | Not confirmed [unverified] |
| BI Retail Sales Survey (IPR) | Household consumption of goods | Designed to give early signals of consumption-side GDP [D2]. No published correlation found | Purposive sample of about 700 retailers in 10 cities [D2] | Monthly PDF from Bank Indonesia; terms not checked; example: https://www.bi.go.id/id/publikasi/laporan/Documents/SPE-Juli-2026.pdf | City level only (10 cities) [D2] |
| BI Consumer Confidence (IKK) | Sentiment about consumption | Dropped from a nowcast for an unexplained trend [N1] | Sentiment is not spending; level drifts | Monthly PDF; about 4,600 households in 18 cities [D1]; https://www.bi.go.id/id/publikasi/laporan/Documents/SK-September-2026.pdf | City level only (18 cities) [D1] |
| Bank credit | Financing of investment and consumption (money values) | Used for investment nowcast [N2]. No published elasticity found | Nominal (needs deflating); offshore, bond and fintech finance missed; credit cycles | Monthly: OJK Indonesian Banking Statistics; BI SEKI and SEKDA tables; licence not stated [unverified, pages not opened] | Yes, regional tables [unverified] |
| VAT receipts (gross, domestic) | Consumption and business purchases (money values) | Fiscal data weakly correlated with GDP [N3]. Net VAT +53.9% in Jan–Aug 2026, attributed to refund management [M5] | Refund timing; rate and administration changes; informal sector outside VAT | Monthly APBN KiTa releases from the Finance Ministry; gross figures appear only in some releases [M6]; licence not stated [unverified] | Regional fiscal reports exist [unverified] |
| Imports of capital goods and raw materials | Investment (machinery) and factory inputs | Imports among the most informative releases; series from March 2001 [N1] | US-dollar values (need deflators); lumpy single purchases; produced by BPS, so less independent | Monthly BPS release and WebAPI; BPS terms [unverified]. Independent alternative: partner exports to Indonesia via UN Comtrade (https://comtradeplus.un.org/, not opened) | Only by unloading port [unverified] |
| Freight and ports | Trade, transport, goods production | Case already tests ports; no other Indonesian figure found | Dominated by coal; transshipment double counting | BPS monthly; IMF PortWatch (already in case) | By port [D4] |
| Air passengers | Transport and tourism services; business travel | None found | Fare caps, aircraft shortages, Lebaran timing, switch to toll roads and high-speed rail [unverified] | BPS monthly; national tables [D4] | Yes, by airport [D4] |
| NO₂ (TROPOMI) | Industry, power generation, traffic | Improves industrial-production nowcasts in a 33-country panel that includes Indonesia [N7] | Weather adjustment needed [N7]; fires and coal plants also emit; wet-season cloud gaps; data only from 2018 [unverified] | Daily, free [N7]; Copernicus Sentinel-5P via https://dataspace.copernicus.eu/ or Earth Engine (not opened) | Yes, gridded |
| Mobile positioning data | Travel and tourism; mobility | BPS uses it for domestic tourism [D3]. Facebook mobility tracked Java–Bali GRDP in COVID [N6] | Owned by operators; access through BPS only [unverified]; public mobility series stopped [unverified] | BPS publications [D3] | Yes (BPS publishes by province) [unverified] |
| Payment data | Household spending | No published Indonesian correlation retrieved | Shift from cash to digital payments inflates growth | Bank Indonesia payment statistics, monthly [unverified]; bank indices (Mandiri) without a method note [unverified] | Unknown [unverified] |
| Google Trends | Consumer intent, job search | Provincial nowcasts work in direction, weaker in level [N5] | Sampling noise; 0–100 rescaling; changing search habits | Free; Google terms of service; https://trends.google.com/ (not opened) | Yes (province = "region") [unverified] |

Notes on independence:
- Imports, air passengers, freight and the manufacturing index are compiled by BPS. They are
  independent of the GDP *calculation* only in part.
- Data from PLN, Gaikindo, AISI, Asperssi, Bank Indonesia, OJK, the Finance Ministry, partner
  customs offices, NASA and Copernicus are compiled outside BPS.

---

## 4. Question 3: A "shadow" growth index

### 4.1 What a shadow index can and cannot show

- Any index calibrated to official GDP inherits official GDP's level and trend over the calibration
  period. It can show that the *relationship* between official growth and independent evidence
  changed (agrees / disagrees). It cannot show the "true" growth rate.
- The San Francisco Fed's design avoids part of this problem. It uses an outside benchmark,
  partner-reported imports [N8].
- A second, simpler test needs no calibration: compare the *volatility* of official growth with
  the volatility of the proxies. The San Francisco Fed found Chinese GDP smooth after 2013 while
  the C-CAT and imports were not [N8]. The same test fits the "5% every quarter" question. A smooth
  series is not evidence of error: stable economies and benchmark revisions can also produce one.

### 4.2 Proposed national index (quarterly, built from monthly series)

| Component | GDP part | Why |
|---|---|---|
| Mirror trade: partners' imports from Indonesia (already in case) | Exports | Outside benchmark [N8] |
| Partners' exports to Indonesia, capital goods and raw materials (new) | Investment, inputs | Independent of BPS |
| Electricity sales, industrial vs household (split is new) | Industry, consumption | Long history; works as well as lights [L1] |
| Cement domestic sales (new) | Construction | In the published nowcasts [N1][N2] |
| Car and motorbike sales (new) | Durable consumption | In the published nowcasts [N1][N2] |
| Bank credit, deflated (new) | Investment, consumption | In the published nowcasts [N2] |
| Gross domestic VAT, deflated (new) | Consumption | Outside BPS; use gross, not net [M5][M6] |
| TROPOMI NO₂, weather-adjusted (new) | Industry | Daily; Indonesia in test sample [N7] |
| Air passengers (new) | Services | Monthly, provincial [D4] |
| Port cargo / PortWatch (already in case) | Trade, goods | — |
| VIIRS lights (already on site) | Urban activity | Use for location and long runs, not quarter-to-quarter timing [L4][I1] |

**Method.** Extract one common factor, either by principal components or by a dynamic factor
model, as in [N1] and [N8]. Then:
1. Fix the series list and the pass marks before looking at results. The case already does this
   for its checks.
2. Calibrate the factor to official growth on a training window.
3. Report the out-of-sample gap with an uncertainty band. Report the volatility comparison
   separately.

Expect a typical miss of roughly a third of a percentage point *even when nothing is wrong*. The
best published Indonesian nowcast had an end-of-quarter RMSE of 0.298 over 28 quarters [N1]. Any
gap smaller than the band should be described as agreement.

### 4.3 Proposed provincial index (annual first)

- Candidate inputs:
  - electricity sold by PLN unit [D4]
  - credit by province [unverified]
  - VIIRS lights, weighted toward cities [L4]
  - NO₂ in industrial provinces
  - air passengers by airport [D4]
  - Susenas spending (already in case)
  - cement and vehicle sales by province, if the associations release them [unverified]
- Label rural and agricultural provinces as low-confidence. The night-light evidence from
  Indonesia is consistently weak there [L4][L9][I1].

### 4.4 How published attempts did

| Attempt | Level | Outcome |
|---|---|---|
| Henderson et al., lights + official, cross-country | National | Combined estimates differ from official growth by up to 3 points a year in poor-data countries; Indonesia 1997–98: lights −6%, GDP −13% [L1] |
| Gibson et al., VIIRS vs DMSP, 497 districts | District | Good for cities (0.93–0.95), poor for regencies (0.08–0.09) [L4] |
| BPS staff, provincial panel | Province, quarterly | Significant on average; adjusted R² 0.10; not significant in 2020 [L9] |
| Beyer, Hu & Yao (World Bank / IMF) | Cross-country, quarterly | Elasticity 1.55 for emerging and developing economies [L8] |
| Luciani et al., DFM | National, quarterly | RMSE 0.298 vs AR 0.455 at end of quarter; 28 quarters [N1] |
| Tamara et al., machine learning | National | Random forest best, 2013Q3–2019Q4 [N4] |
| Siringo Ringo & Monika, DFM/MIDAS + Google Trends | Province | Caught turning points; slightly worse including the pandemic [N5] |
| Damuri et al., Facebook mobility | Java–Bali provinces | Reliable during COVID [N6] |
| Our night-lights case (internal) | Regency → province | Quarterly timing R² ≤ 0.01; province test 44% → FAIL [I1] |
| IMF / World Bank / BIS Indonesia-specific nowcast | — | None public found [unverified] |

### 4.5 Which new proxies add the most (ranked)

1. **Vehicle sales (cars and motorbikes).** Monthly; long history; consumption of durables. Used in
   both Indonesian nowcasts [N1][N2]. Fills the case's biggest hole: high-frequency household
   consumption from outside BPS.
2. **Cement domestic sales.** Monthly; construction and investment [N1][N2]. Possibly provincial.
3. **Partners' exports to Indonesia (capital goods, raw materials).** Mirrors the case's export
   check on the import side. The San Francisco Fed treats this kind of benchmark as robust to
   domestic manipulation [N8].
4. **Bank credit by province and sector.** Monthly and provincial. Must be deflated.
5. **TROPOMI NO₂.** Daily, provincial, free; tested with Indonesia in the sample [N7]. Needs weather
   adjustment and fire-season masking.
6. **Gross domestic VAT.** Consumption from outside BPS. Net receipts are distorted by refunds
   [M5].
7. **Electricity split by customer group.** A cheap upgrade of an indicator the case already has.
8. **Air passengers.** Services, monthly, provincial [D4].
9. **BI retail sales and consumer surveys.** Monthly, but city-only and purposive [D1][D2]. Better
   as context than as a test.
10. **Google Trends and payment indices.** Experimental; weak access or method transparency.

---

## 5. Data we could use

"Opened" means the item was fetched in this session. Licences marked [unverified] were not read.

| Dataset | Publisher | Coverage | Frequency | Access | Licence |
|---|---|---|---|---|---|
| VIIRS Black Marble (monthly) | NASA | Global grid, April 2012 onward [L8] | Monthly | Earthdata download; already in the site's night-lights case | NASA open data [unverified] |
| Sentinel-5P TROPOMI NO₂ | ESA / Copernicus | Global grid, about 2018 onward [unverified] | Daily | Copernicus Data Space, Earth Engine | "free-to-use" [N7]; Copernicus terms [unverified] |
| Statistik PLN (sales by customer group) | PLN | National; by PLN unit | Annual | PDF | Not stated [unverified] |
| BPS provincial tables of PLN sales by unit | BPS provincial offices | Province (East Java checked) [D4] | Annual | BPS WebAPI | BPS terms [unverified] |
| Cement production and domestic sales | Asperssi (formerly ASI) | National; regional in press | Monthly | Press releases; no open data page found | Not stated [unverified] |
| Car wholesales and retail | Gaikindo | National | Monthly | Website | Not stated [unverified] |
| Motorbike sales | AISI | National | Monthly | Website | Not stated [unverified] |
| Retail Sales Survey (IPR) | Bank Indonesia | 10 cities; current design from January 2015 [D2] | Monthly | PDF (opened) | Not checked |
| Consumer Survey (IKK) | Bank Indonesia | 18 cities, ~4,600 households [D1] | Monthly | PDF (opened) | Not checked |
| Bank credit by sector and region | OJK (Indonesian Banking Statistics); BI (SEKI, SEKDA) | National, province | Monthly | Excel/PDF [unverified] | Not stated [unverified] |
| Tax receipts incl. VAT (APBN KiTa) | Ministry of Finance | National | Monthly | PDF / press conference | Not stated [unverified] |
| Imports by use (BEC) | BPS | National | Monthly | Press release, WebAPI | BPS terms [unverified] |
| Partner-reported trade with Indonesia | UN Comtrade / partner customs | National, by product | Monthly / annual | API | Comtrade terms [unverified] |
| Air passengers (main airports; by airport in provinces) | BPS | National + provinces [D4] | Monthly | WebAPI (opened: variables 66, 2349, 2350; provincial examples) | BPS terms [unverified] |
| Port and shipping activity | IMF PortWatch; BPS | Ports | Daily / monthly | Already in case | As recorded in the case |
| Domestic tourism from mobile positioning data | BPS | National, provinces [unverified] | Annual publication [D3] | Publication (opened) | BPS terms [unverified] |
| Payment-system statistics | Bank Indonesia | National | Monthly | Website [unverified] | Not stated [unverified] |
| Google Trends | Google | National, province | Weekly / monthly | Web; no official API for bulk use [unverified] | Google terms [unverified] |
| OECD Weekly Tracker | OECD | 46 countries (Indonesia not confirmed) | Weekly | Page blocked automated access | OECD terms [unverified] |
| Manufacturing PMI | S&P Global | National | Monthly | Headline in press; series proprietary [unverified] | Proprietary [unverified] |

---

## 6. Open questions

1. **Martinez and Indonesia.** Which regime category does Indonesia fall in, in the classification
   Martinez uses, and for which years? Without that, the 35% result cannot be connected to
   Indonesia.
2. **IMF view of the data.** The IMF's 2025 Article IV report for Indonesia (Country Report 26/10,
   January 2026) should contain a data adequacy rating for the national accounts. The PDF blocked
   automated download, so the rating is unread.
3. **Bank Indonesia's own nowcasts.** Papers in the BIS Irving Fisher Committee bulletins (big
   data; payment data for household consumption) could not be retrieved. bis.org returned an
   overview page to automated fetches. They need a manual read.
4. **The published Henderson et al. version.** Do the AER 2012 tables match the working-paper
   numbers quoted here (0.275, 0.32, ~0.3)?
5. **PLN data granularity.** Does Statistik PLN publish sales by customer group *by province* for
   2015–2025, and is any monthly series public?
6. **Captive power.** How much industrial electricity, especially at nickel smelters, is generated
   off the PLN grid? The site's energy case may already have sourced figures.
7. **Association data.** What are the access terms and licences for Gaikindo, AISI and Asperssi?
   Do they publish by province?
8. **The informal sector and agriculture by province.** These are needed to weight proxies and to
   label low-confidence provinces.
9. **Mobility and payment series.** Are any still public? Can BPS's mobile positioning series, or
   Bank Indonesia payment data by province, be used under the site's non-commercial terms?
10. **The OECD Weekly Tracker.** Is Indonesia covered, and is the tracker still published?
11. **Independence of our own result.** The night-lights calibration result [I1] is ours. It
    should be presented as the site's own test, not as outside evidence.
12. **Units of nowcast RMSE.** The tables in [N1] do not state units. We read them as percentage
    points of year-on-year growth; confirm before quoting on a page.

---

## 7. Sources and verbatim quotes

Quote lines start with `> `. Indonesian quotes are followed by an English translation that is not
part of the quote.

### L1 — Henderson, Storeygard & Weil, "Measuring Economic Growth from Outer Space"
NBER Working Paper 15199, July 2009, revised December 2010. Published as American Economic Review
102(2): 994–1028 (2012), doi:10.1257/aer.102.2.994; quotes are from the working paper.
URL: https://www.nber.org/system/files/working_papers/w15199/w15199.pdf
> For countries with good national income accounts data, information on growth of lights is of marginal value in estimating the true growth rate of income, while for countries with the worst national income accounts, the optimal estimate of true income growth is a composite with roughly equal weights.
> Among poor-data countries, our new estimate of average annual growth differs by as much as 3 percentage points from official data.
> for predictive purposes, we want a regression of growth of income on growth of lights
> Column 1 shows the fixed effect results, with an estimate of ψ of 0.275.
> On average, 177 countries appear in each year.
> The smallest number in any year is 163 in 2008
> The long difference estimate of ψ is 0.32, a little higher than the fixed effect value of 0.27, but close and also highly significant.
> the value of ψ remains around 0.3 with or without country specific time trends.
> Overall for Indonesia the digital number declined by 6% from 1997 to 1998 and real GDP declined by 13%.
> In column (6), electricity consumption has essentially the same predictive power for GDP and the same elasticity as does lights.

### L2 — Martínez, "How Much Should We Trust the Dictator's GDP Growth Estimates?"
Journal of Political Economy 130(10): 2731–2769 (2022), doi:10.1086/720458. Abstract as reproduced
by RePEc/IDEAS (the journal page blocked automated access).
URL: https://ideas.repec.org/a/ucp/jpolec/doi10.1086-720458.html
> I show that the night-time-light elasticity of GDP is larger in authoritarian regimes, even accounting for differences in multiple country characteristics.
> The results suggest that autocracies overstate yearly GDP growth by approximately 35%.

### L3 — Becker Friedman Institute, research brief on Martínez's paper
University of Chicago, 15 July 2021.
URL: https://bfi.uchicago.edu/insight/research-summary/how-much-should-we-trust-the-dictators-gdp-growth-estimates/
> His main estimates suggest that autocracies overstate yearly GDP growth by approximately 35% (for example, a true growth rate of 2% is reported as 2.7%).
> for the period 1992-2013, along with GDP data from the World Bank

### L4 — Gibson, Olivia & Boe-Gibson, "Which Night Lights Data Should we Use in Economics, and Where?"
MPRA Paper 97582, posted 19 December 2019 (Indonesia-only working-paper version).
URL: https://mpra.ub.uni-muenchen.de/97582/1/MPRA_paper_97582.pdf
> We compare these two data sources for predicting Indonesian GDP at the second sub-national level.
> DMSP data are a bad proxy for GDP outside of cities.
> The DMSP data are digital numbers, ranging from 0-63, and have no interpretation in terms of radiance values.
> For the purpose of this paper, we utilize the GRDP data from 2011-2016
> There is no statistically significant relationship between DMSP data on night lights and real GDP for the 497 regions at Indonesia’s second sub-national level, with an elasticity of -0.059 from the pooled regression that is surrounded by a wide standard error (Table 1).
> In contrast, VIIRS data give precisely estimated elasticities of between 0.17 and 0.18 when using night lights to predict real regional GDP.
> However, for the Kabupaten, the elasticities are only about 0.08 to 0.09, and are imprecisely estimated.
> In contrast, for the urban Kota, the elasticities are from 0.93 to 0.95, and are very precisely estimated.
> does not appear to be a suitable source of data to proxy for GDP in non-urban areas in developing countries like Indonesia.
> The unexplained share of the variation in real GDP is twice as large when using DMSP to predict GDP, at 64%, compared to using VIIRS where it is only 32% (for the overall R2 values).
> the idea that lights better proxy for economic activity in the cross-section than for time-series changes
> Keola et al (2015) find positive elasticities of light with respect to GDP for countries where the agricultural share of GDP is less than 20% but negative relationships when the agricultural share of GDP exceeds 20%.

### L5 — Gibson, Olivia, Boe-Gibson & Li, "Which night lights data should we use in economics, and where?"
Journal of Development Economics 149: 102602 (2021). Abstract via RePEc/IDEAS.
URL: https://ideas.repec.org/a/eee/deveco/v149y2021ics0304387820301772.html
> We compare these two data sources for predicting GDP, especially at the second subnational level, for Indonesia, China and South Africa.
> The DMSP data are a poor proxy for GDP outside of cities.

### L6 — Chen & Nordhaus, "Using luminosity data as a proxy for economic statistics"
PNAS 108(21) (2011), doi:10.1073/pnas.1017031108, PMC3102367. Abstract via Europe PMC.
URL: https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Using%20luminosity%20data%20as%20a%20proxy%20for%20economic%20statistics%22&resultType=core&format=json
> We compare output and luminosity at the country level and at the 1° latitude × 1° longitude grid-cell level for the period 1992-2008.
> We find that luminosity has informational value for countries with low-quality statistical systems, particularly for those countries with no recent population or economic censuses.

### L7 — Keola, Andersson & Hall, "Monitoring Economic Development from Space"
World Development 66: 322–334 (2015), doi:10.1016/j.worlddev.2014.08.017. Abstract via RePEc/IDEAS.
URL: https://ideas.repec.org/a/eee/wdevel/v66y2015icp322-334.html
> The study argues that nighttime lights alone may not explain value-added by agriculture and forestry.

### L8 — Beyer, Hu & Yao, "Measuring Quarterly Economic Growth from Outer Space"
World Bank Policy Research Working Paper 9893, January 2022 (also issued as an IMF Working Paper,
June 2022).
URL: https://documents1.worldbank.org/curated/en/692011641480491613/pdf/Measuring-Quarterly-Economic-Growth-from-Outer-Space.pdf
> In emerging markets and developing economies (EMDEs), a 1 percent change in GDP is associated with a 1.55 percent change in nighttime lights.
> covers April 2012 to the present at monthly frequency.

### L9 — Andiojaya, Nefriana, Rizka & Lestari (Badan Pusat Statistik), "Utilizing Nighttime-light (NTL) Data to Measure Indonesia's Gross Domestic Regional Product (GDRP)"
Proceedings, 63rd ISI World Statistics Congress, 11–16 July 2021 (virtual).
URL: https://www.isi-web.org/sites/default/files/import/pdf/300-unknown-session-3.pdf
> The analysis results based on panel data model with random effect show that on average, NTL data is statistically significant in describing the GDRP in various Indonesian provinces.
> However, during the pandemic (2020), NTL was not significant in describing the GDRP and showed movements that were not in line with the GDRP.
> The different results of the analysis in 2020 are likely due to Indonesian economics, which tends to be dominated by the informal sector rather than the formal sector.
> Log_NTL 0.0201 0.0032 3.379e-10 ***
> Adjusted R2 0.1015
> As for other provinces, the predicted value of GDRP generated by the model does not reveal a promising result.

### N1 — Luciani, Pundit, Ramayandi & Veronese, "Nowcasting Indonesia"
Finance and Economics Discussion Series 2015-100, Federal Reserve Board, September 2015
(doi:10.17016/FEDS.2015.100; later in Empirical Economics, doi:10.1007/s00181-017-1288-4).
URL: https://www.federalreserve.gov/econresdata/feds/2015/files/2015100pap.pdf
> We produce predictions of the current state of the Indonesian economy by estimating a dynamic factor model on a dataset of eleven indicators (also followed closely by market operators) over the time period 2002 to 2014.
> Finally, we show that when quality of data is low, a careful selection of indicators is crucial for better forecast performance.
> up to a maximum reduction at the end of the first month after the reference month of 39% compared to the Autoregressive model, and of 15% compared to the Bridge model.
> Nowcast 1 0.441 0.609 0.666 0.494
> 3 0.298 0.455 0.430 0.361
> Among these, the most important one is Exports, which accounts for the largest reduction in RMSE when the data is released.
> 4 PMI 0.612 0.460 0.300
> 10 Cement 0.611 0.456 0.296
> 15 Exports 0.595 0.442 0.280
> 16 Car sales 0.594 0.440 0.277
> since we are able to produce predictions for just 28 quarters, we are averaging over only 28 prediction errors to produce the RMSE.
> capture information regarding the increasing role of construction activity for the Indonesian economy we include domestic cement consumption.
> The latter however displays trending pattern which appears difficult to reconcile with the state of the economy, and we hence discarded it.
> Danareksa Consumer Confidence and Motorcycle Sales for which we were not able to retrieve data.
> Imports: Capital Goods M Statistics Indonesia Mar-01 34 yoy
> Cement, domestic consumption M Statistics Indonesia Jan-94 10 yoy
> Car sales M PT Astra Jan-93 16 yoy

Table rows read as: columns DFM, AR(2), random walk, bridge model (Table 3); and forecast, nowcast,
backcast RMSE after each data release (Table 4).

### N2 — Tarsidin, Idham & Rakhman, "Nowcasting Household Consumption and Investment in Indonesia"
Bulletin of Monetary Economics and Banking (Bank Indonesia) 20(3): 375–403 (2018),
doi:10.21098/bemp.v20i3.858. Abstract via RePEc/IDEAS.
URL: https://ideas.repec.org/a/idn/journl/v20y2018i3fp375-403.html
> motor vehicle sales, total deposits, the lending rate on consumer loans, M1 and the rupiah exchange rate (NEER)
> the indicators used for nowcasting investment included: cement sales, motor vehicle production, electric energy consumption, outstanding loans and M1.
> Accuracy testing showed that the nowcasting model for household consumption using DFM was sound, while the forecast error for nowcasting investment was significant but remained below the benchmark.

### N3 — Alifatussaadah, Primariesty, Soleh & Andriansyah, "Nowcasting Indonesia's GDP Growth: Are Fiscal Data Useful?"
MPRA Paper 105252, dated 5 August 2019 (IPB University; Fiscal Policy Agency, Ministry of Finance).
URL: https://mpra.ub.uni-muenchen.de/105252/1/MPRA_paper_105252.pdf
> in addition to 61 non-fiscal variables, in nowcasting Indonesia GDP.
> The results show, even though based on the fact that fiscal data have low correlation coefficients to GDP, the inclusion of fiscal data may help to produce a better early estimate of GDP growth.

### N4 — Tamara, Dwi Muchisha, Andriansyah & Soleh, "Nowcasting Indonesia's GDP Growth Using Machine Learning Algorithms"
MPRA Paper 105235 (2020). Abstract via RePEc/IDEAS.
URL: https://ideas.repec.org/p/pra/mprapa/105235.html
> We have evaluated the performance of six popular ML algorithms, such as Random Forest, LASSO, Ridge, Elastic Net, Neural Networks, and Support Vector Machines, in doing real-time forecast on GDP growth from 2013:Q3 to 2019:Q4 period.
> The individual model that showed the best performance is random forest.

### N5 — Siringo Ringo & Monika, "Nowcasting Regional Economic Growth in Indonesia"
Bulletin of Monetary Economics and Banking (Bank Indonesia) 25(3): 291–322 (November 2022),
doi:10.21098/bemp.v25i3.1815. Abstract via RePEc/IDEAS.
URL: https://ideas.repec.org/a/idn/journl/v25y2022i3bp291-322.html
> This study aims to nowcast gross regional domestic product at the provincial level for Indonesia.
> We find that both methods captured several economic expansions and contractions, including the recent downturn during the COVID-19 pandemic.
> By including the pandemic period, accuracy across the same set of variables and provinces was slightly reduced.

### N6 — Damuri, Tyas, Aswicahyono, Priyadi, Kusumawardhani & Yazid, "Tracking the Ups and Downs in Indonesia's Economic Activity During COVID-19 Using Mobility Index"
ERIA Discussion Paper 2021-18 (No. 385), July 2021 (CSIS Indonesia; Tenggara Strategics).
URL: https://www.eria.org/uploads/media/discussion-papers/ERIA-Research-on-COVID-19/Tracking-the-Ups-and-Downs-in-Indonesia%E2%80%99s-Economic-Activity-During-COVID-19-Using-Mobility-Index.pdf
> Our results suggested that the daily Facebook Mobility Index was a considerably reliable predictor for projecting economic activities on time.

### N7 — Bricongne, Meunier & Pical, "Can satellite data on air pollution predict industrial production?"
Banque de France Working Paper 847, November 2021.
URL: https://www.banque-france.fr/system/files/2023-01/wp847.pdf
> We then find evidence that nowcasting performances for monthly industrial production are significantly improved when relying on daily NO2 data compared to benchmark models based on PMIs and auto-regressive (AR) terms.
> panel regression over 17 emerging and 16 advanced countries
> Emerging economies: Brazil, China, Colombia, Czech Republic, India, Indonesia, Kazakhstan, Korea, Malaysia,
> Available daily, free-to-use, granular and covering all countries including those with limited statistics

### N8 — Fernald, Hsu & Spiegel, "Is China Fudging Its GDP Figures? Evidence from Trading Partner Data"
Federal Reserve Bank of San Francisco Working Paper 2019-19.
URL: https://www.frbsf.org/wp-content/uploads/wp2019-19.pdf
> We propose using imports, measured as reported exports of trading partners, as an alternative benchmark to gauge the accuracy of alternative Chinese indicators (including GDP) of fluctuations in economic activity.
> We choose a preferred index of eight non-GDP indicators (which we call the China Cyclical Activity Tracker, or C-CAT).
> However, GDP adds little information relative to combinations of other indicators.
> Moreover, since 2013, Chinese GDP growth has shown little volatility around a gradually slowing trend.
> Other measures, including the C-CAT and imports, do not show this reduction in volatility.
> in 2007 current Premier Li Keqiang, was reported as saying that his province’s government focused on “alternative indicators,” rather than official GDP data
> Li mentioned three indicators: 1) electricity consumption; 2) the volume of rail cargo

### D1 — Bank Indonesia, "Survei Konsumen September 2026"
Bank Indonesia, October 2026.
URL: https://www.bi.go.id/id/publikasi/laporan/Documents/SK-September-2026.pdf
> Hal ini tecermin dari Indeks Keyakinan Konsumen (IKK) September 2026 yang berada pada level optimis (indeks >100) sebesar 118,1.
> Survei Konsumen merupakan survei bulanan yang dilaksanakan sejak Oktober 1999.
> dilaksanakan terhadap kurang lebih 4.600 rumah tangga sebagai responden
> di 18 kota
> Indeks per kota dihitung dengan metode balance score (net balance + 100)

Translations:
- "This is reflected in the Consumer Confidence Index (IKK) for September 2026, which is at an
  optimistic level (index >100) of 118.1."
- "The Consumer Survey is a monthly survey conducted since October 1999."
- "conducted on approximately 4,600 households as respondents … in 18 cities."
- "The index for each city is calculated with the balance-score method (net balance + 100)."

### D2 — Bank Indonesia, "Survei Penjualan Eceran Juli 2026"
Bank Indonesia, September 2026.
URL: https://www.bi.go.id/id/publikasi/laporan/Documents/SPE-Juli-2026.pdf
> Secara tahunan, Indeks Penjualan Riil (IPR) Juli 2026 tercatat sebesar 224,9 atau 1,1% (yoy)
> Survei penjualan eceran (SPE) merupakan survei bulanan yang dilaksanakan sejak September 1999 dan bertujuan untuk memperoleh informasi dini mengenai arah pergerakan PDB dari sisi konsumsi.
> Sejak Januari 2015 survei dilakukan terhadap ± 700 pengecer sebagai responden dengan metode purposive sampling di 10 kota yaitu Jakarta, Semarang, Bandung, Surabaya, Medan, Purwokerto, Makassar, Manado, Banjarmasin, dan Denpasar.

Translations:
- "Year on year, the Real Sales Index (IPR) for July 2026 was 224.9, or 1.1% (yoy)."
- "The retail sales survey (SPE) is a monthly survey conducted since September 1999 that aims to
  obtain early information on the direction of GDP from the consumption side."
- "Since January 2015 the survey has covered about 700 retailers, chosen by purposive sampling, in
  10 cities: …"

### D3 — BPS, "Statistik Wisatawan Nusantara 2025" (publication page)
Badan Pusat Statistik, 30 April 2026.
URL: https://www.bps.go.id/id/publication/2026/04/30/06948320ebe75b7678b09c56/statistik-wisatawan-nusantara-2025.html
> Data yang disajikan dalam publikasi ini berbasis Mobile Positioning Data (MPD)

Translation: "The data presented in this publication are based on Mobile Positioning Data (MPD)."

### D4 — BPS WebAPI, variable lists (queried 2026-10-25)
Badan Pusat Statistik WebAPI, endpoint `list/model/var` with a keyword search, at
https://webapi.bps.go.id/v1/api/list/model/var/lang/ind/domain/{domain}/keyword/{keyword}/key/{key}
(a key is required). Results: national (domain 0000), Bali (5100), East Java (3500), East
Kalimantan (6400). The titles below are table names returned by the API.
> Jumlah Penumpang Pesawat di Bandara Utama
> Jumlah Penumpang Pesawat (Angkutan Udara) Domestik di 5 Bandara Utama
> Jumlah Penumpang Pesawat (Angkutan Udara) Internasional di 4 Bandara Utama
> Banyaknya Penerbangan dan Penumpang di Provinsi Bali
> Jumlah Listrik Terjual Menurut UP3 PLN
> Jumlah Penumpang Angkutan Udara Domestik Menurut Bandara Keberangkatan

Translations, in order:
- "Number of aircraft passengers at the main airports" (national, variable 66).
- "… domestic, at 5 main airports" (variable 2349).
- "… international, at 4 main airports" (variable 2350).
- "Number of flights and passengers in Bali Province" (Bali, variable 259).
- "Electricity sold by PLN unit (UP3)" (East Java, variable 566).
- "Domestic air passengers by departure airport" (East Kalimantan, variable 1010).

### M1 — Kontan, "Asperssi Ungkap Volume Produksi & Penjualan Semen di 2025 dan Proyeksi untuk 2026"
Kontan.co.id, 15 January 2026.
URL: https://industri.kontan.co.id/news/asperssi-ungkap-volume-produksi-penjualan-semen-di-2025-dan-proyeksi-untuk-2026
> Sebagai informasi, Asperssi merupakan nama baru dari Asosiasi Semen Indonesia (ASI).
> Asperssi mencatat sepanjang tahun 2025, volume produksi semen nasional menyusut sekitar 4,5% secara tahunan atau year on year (yoy) dari 67,8 juta ton menjadi 64,7 juta ton.
> Menurut data Asperssi, penjualan domestik semen menurun sekitar 1,5% (yoy) dari 64,9 juta ton menjadi 63,9 juta ton pada 2025.

Translations:
- "For information, Asperssi is the new name of the Indonesian Cement Association (ASI)."
- "Asperssi recorded that over 2025 national cement production shrank about 4.5% year on year,
  from 67.8 million tonnes to 64.7 million tonnes."
- "According to Asperssi data, domestic cement sales fell about 1.5% (yoy) from 64.9 million
  tonnes to 63.9 million tonnes in 2025."

### M2 — Asia News Network, "Indonesia car sales slide 7.2% in 2025 as weak demand persists"
Asia News Network, 13 January 2026.
URL: https://asianews.network/indonesia-car-sales-slide-7-2-in-2025-as-weak-demand-persists
> Wholesale car sales, which measure shipments from factories to dealers, totaled 803,687 units last year, down from 865,723 units in 2024, according to the latest data from the Association of Indonesian Automotive Manufacturers (Gaikindo).
> Retail sales, or dealer-to-consumer transactions, also fell 6.3 percent yoy to 833,692 units.
> Two-wheeler sales, meanwhile, reached 6.4 million units last year, marking a 1.3 percent rise from the year before.

### M3 — Katadata, "Car Sales 2025 Exceeded Target, December Record High"
Katadata (auto section), 10 January 2026. The article's text and its own table give different
retail totals.
URL: https://auto.katadata.co.id/car/car-sales-2025-exceeded-target-december-record-high-22844
> Retail sales (distribution from dealers to consumers) reached 833,692 units.
> Total: 833,702 units

### M4 — Republika, "PLN Catat Penjualan 317,69 TWh di 2025"
Republika Online, 1 February 2026.
URL: https://ekonomi.republika.co.id/berita/t9re7p522/pln-catat-penjualan-31769-twh-di-2025
> PT PLN (Persero) mencatat penjualan listrik mencapai 317,69 terawatt hour (TWh), tumbuh 3,75 persen secara year on year (YoY) dibandingkan 2024 yang sebesar 306,22 TWh.

Translation: "PLN recorded electricity sales of 317.69 TWh, up 3.75% year on year compared with
306.22 TWh in 2024."

### M5 — DDTCNews, "Ada Manajemen Restitusi, Kinerja PPN Dalam Negeri Lompat 53,9%"
DDTCNews. The exact date was not captured; the article reports January–August 2026 data.
URL: https://news.ddtc.co.id/berita/nasional/1822583/ada-manajemen-restitusi-kinerja-ppn-dalam-negeri-lompat-539
> Penerimaan PPN dalam negeri tercatat melonjak sebesar 53,9% dengan realisasi senilai Rp314,8 triliun pada periode Januari hingga Agustus 2026.
> Menurut Menteri Keuangan Suahasil Nazara, lonjakan dimaksud disebabkan oleh manajemen restitusi pada sektor perdagangan besar BBM.

Translations:
- "Domestic VAT receipts jumped 53.9% to Rp314.8 trillion in January–August 2026."
- "According to Finance Minister Suahasil Nazara, the jump was caused by the management of refunds
  in the wholesale fuel trade sector."

### M6 — Suara Surabaya, "Penerimaan Pajak Januari 2026 Ditopang PPN dan Penurunan Restitusi"
Suarasurabaya.net, 23 February 2026.
URL: https://www.suarasurabaya.net/ekonomibisnis/2026/penerimaan-pajak-januari-2026-ditopang-ppn-dan-penurunan-restitusi/
> Dengan detail penerimaan PPN dan Pajak Penjualan atas Barang Mewah (PPnBM) secara bruto tumbuh 7,7 persen dengan realisasi Rp82,6 triliun.
> Angka pertumbuhan tersebut menunjukkan sinyal pertahanan konsumsi rumah tangga dalam negeri terjaga.

Translations:
- "Gross receipts of VAT and luxury-goods sales tax grew 7.7% to Rp82.6 trillion."
- "That growth signals that domestic household consumption is holding up." (This is the
  government's reading, as reported.)

### M7 — Kontan, "CELIOS Minta PBB Investigasi Kejanggalan Data Pertumbuhan Ekonomi BPS"
Kontan.co.id, 8 August 2025.
URL: https://nasional.kontan.co.id/news/celios-minta-pbb-investigasi-kejanggalan-data-pertumbuhan-ekonomi-bps?page=all
> surat yang dikirimkan ke PBB memuat permintaan untuk meninjau ulang data pertumbuhan ekonomi pada kuartal ke-II 2025 yang sebesar 5,12% secara tahunan atau year-on-year (yoy).
> Pasalnya, CELIOS coba melihat ulang seluruh indikator yang disampaikan BPS, dan menemukan industri manufaktur tumbuh tinggi, padahal PMI Manufaktur tercatat kontraksi pada periode yang sama.

Translations:
- "the letter sent to the UN asks for a review of the economic growth figure for Q2 2025 of 5.12%
  year on year."
- "CELIOS re-examined all the indicators BPS presented and found manufacturing growing strongly,
  while the manufacturing PMI recorded contraction in the same period." (CELIOS's claim, reported
  as a claim.)

### I1 — Internal: the site's night-lights case (not independent evidence)
File: `demo-lab/cases/nightlights-pulse/README.md` (read 2026-10-25).
> The honest finding: β ≈ 0.002–0.007 (R² ≤ 0.01) — lights locate activity (levels R² ~0.7) but barely time it
> 44% province win rate → **FAIL, displayed**.
