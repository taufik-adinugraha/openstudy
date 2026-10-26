# Can satellites watch the rice crop, and when will the rains reach my regency?

Research notes for the revamp of the case "El Niño is back. Will Indonesia's rice harvest shrink, or just
arrive late?". They cover the owner's questions **Q8** (satellites and rice) and **Q4** (rain onset per regency).
Researched on 26 October 2026. This is research only: no case pipeline was run.

**How to check the quotes.** Each figure carries a quote in the form `Quote [S#]: "..."`, where `S#` is a source
in the list at the end; `C#` marks one of the case's own files. Every quote is copied exactly. To match one by
script: replace HTML tags with a space, unescape HTML entities, then collapse all whitespace (PDF line breaks
included) to single spaces. Indonesian quotes are left untranslated, with a gloss in brackets. Figures from
the case's JSON files are given as `Value [C#]: key.path = value`. **UNVERIFIED** marks anything seen only
in a search summary or a news story, without a checked quote.

## 1. Summary

1. Radar can map rice in Southeast Asia, given training data and field-scale cells. It reached 85–95% area accuracy at 13 RIICE sites (2012–14). The 10 m Open-SEA-Rice-10 map tracks Indonesian district statistics (R² 0.85) but always sits below them.
2. Growth stages are harder. In Java, Sentinel-1 scored 71.7% on its own and 78.3% fused with MODIS. With BPS survey points as labels, Sentinel-1 plus Sentinel-2 reached 75.9% on test data.
3. Optical satellites lose the wet season to cloud. In our six regencies (2023–25), 53% of Sentinel-2 scenes were usable in the dry season and 7% in the wet season.
4. Our radar attempt found 25–35% of BPS's harvested area and put harvests about a month late. About three-quarters of the gap is fields it never found. Its own data point to three causes: 100 m cells, a 12-day revisit after Sentinel-1B failed on 23 Dec 2021, and no ground labels.
5. To work, it needs field-scale cells, BPS's survey points as labels, the denser revisit that Sentinel-1C and 1D now give, and several seasons of record after 2025. Yield must still come from BPS or a crop model.
6. BMKG says a season zone (ZOM) has started its rainy season with the first 10-day period (dasarian) of at least 50 mm, followed by two more. A ZOM is not a regency.
7. BMKG's 2026/27 outlook (briefed 22 Sep, posted 2 Oct 2026) puts onset later than normal in 529 ZOM (61.08% of land), mostly in November (185 ZOM) or December (266 ZOM). By 20 Oct only 58 ZOM (8.3%) had started; in Java, only "a small part of Bogor".
8. We found no published check of BMKG's onset forecasts against what happened, and no public archive of observed onsets per ZOM, so the case's check G-K0 still cannot be run. The case's own outlook (25 Sep) puts Java's 96 regencies a median 52 days later than normal.
9. Over Indonesia, rain measured from space is fair month by month (r about 0.6–0.8) but weak day by day (IMERG r 0.39–0.44, GSMaP 0.33–0.45). It tends to overstate light rain, which makes a 50 mm rule fire early unless corrected.
10. A public daily check should keep CHIRPS v3 preliminary dasarian totals for the onset call, fetched once per release from an unblocked machine after asking CHC. It should add IMERG Late (open, 12–14 h, our Earthdata token) as the daily layer and fallback. GSMaP needs registration, and BMKG's site forbids scraping, so its numbers must be entered by hand.

---

## 2. Q8. Can satellites watch the rice crop?

### 2.1 Words used here

- **Backscatter** is the share of a radar pulse that bounces back to the satellite, measured in **decibels (dB)**, a log scale where −3 dB is half the power. **VV** and **VH** are two polarisations: sent vertical, received vertical or horizontal.
- **Revisit** is the number of days between two images of the same spot from the same viewing geometry.
- **Paddy extent** is the land under rice (a stock). **Harvested area** counts each harvest, so a field cropped twice counts twice (a flow). **Cropping intensity** is harvests per year.
- **KSA** (Kerangka Sampel Area, area sampling frame) is BPS's monthly field survey behind Indonesia's official harvested area since 2018.
- **Overall accuracy** is the share of test points labelled correctly. It looks high when most test points are obviously not rice. **Kappa** and the **F1 score** correct for that.
- **R²** is the share of variation in one series explained by another (1 is perfect). **r**, or **CC**, is the correlation (1 is perfect, 0 is none).

### 2.2 Radar (Sentinel-1) rice mapping: what works

Flooded paddy before transplanting reflects the pulse away, giving a deep VV minimum. The growing canopy then
raises VH by several dB until heading. That sequence is how radar finds rice through cloud.

The state of the art has three strands:
- rule-based reading of this time series (RIICE / MAPscape-RICE);
- machine learning on time-series features (JAXA's INAHOR, Random Forest);
- deep sequence models, often fused with optical data (LSTM networks; LUCK-PALM).

| What | Where, when | Result | Evidence |
|---|---|---|---|
| Rule-based SAR rice area (X-band) | 13 sites, 6 Asian countries, Oct 2012–Apr 2014 | 85–95% classification accuracy; 1.6 million ha mapped | Quote [S21]: "Some 1.6 m ha of rice were mapped with classification accuracies from 85% to 95% based on the parameters that were closely related to the observed temporal feature descriptors derived for each site." |
| Open-SEA-Rice-10: 10 m cropping-intensity map (Sentinel-1A + Sentinel-2) | 9 SE Asian countries incl. Indonesia, 2020–2021 | Overall accuracy 0.98, kappa 0.870, F1 0.879 (58,885 pixels) | Quote [S22]: "Validation at the pixel level (n = 58,885) shows an overall accuracy of 0.98, a kappa coefficient of 0.870, and an F1 score of 0.879 in identifying rice areas." |
| Same map against Indonesian statistics | Indonesian districts and provinces | R² 0.85, but always lower than the statistics; mean error 6.46 thousand ha, RMSE 11.44 thousand ha (superscripts dropped from the quote) | Quote [S22]: "The correlation was relatively high for Indonesia" … Quote [S22]: "but our prediction was consistently lower than the statistical data" … Quote [S22]: "The underestimation of rice extent in this study may stem from the limitations of remote sensing in detecting fragmented or smallholder fields." |
| NESEA-Rice10: 10 m annual maps (Sentinel-1 + MODIS) | NE and SE Asia, 2017–2019 | R² 0.80–0.97 against subnational statistics; misses rice where flooding is weak | Quote [S23]: "between our paddy rice maps and agricultural statistics ranged from 0.80 to 0.97" … Quote [S23]: "The paddy rice planting area may have been underestimated in the region in which the flooding signal was not strong." |
| The two maps compared | Indonesia | NESEA-Rice10's Indonesian rice area is 70% of Open-SEA-Rice-10's; it undercounts Java | Quote [S22]: "The total paddy rice area reported by NESEA-Rice10 data represented only 16% in Thailand, 20% in Laos, and 70% in Indonesia compared to our data." |
| Growth stages: deep learning (LSTM) on Sentinel-1 + Sentinel-2, trained on BPS KSA points (one author from BPS) | West Java, Nov 2018–Apr 2019, 21,696 points | 79.6% training, 75.9% testing; non-deep classifiers up to 63.3% | Quote [S24]: "A recurrent neural network (RNN) with long short term memory (LSTM) nodes provided optimal performance with classification accuracies of 79.6% and 75.9% for model training and testing, respectively, and reduced computational effort." |
| Growth stages: Sentinel-2 vs MODIS/Sentinel-1 fusion | Two Java areas, 1 Jun–29 Sep 2018 | Sentinel-2 90.6%; MOD13Q1/Sentinel-1 fusion 78.3% | Quote [S25]: "The result indicates that the Sentinel-2 based model classification gives a high overall accuracy of 90.6% and the fusion model MOD13Q1/Sentinel-1 shows 78.3%." |
| Growth stages: PROBA-V vs Sentinel-1, against sub-district statistics | Java, Jan 2017–Sep 2018 | PROBA-V 83.87%, Sentinel-1 71.74%; vegetative area vs harvested area r 0.50 at an 89.5-day lag | Quote [S26]: "The overall accuracy of the rice growth-stage model of PROBA-V was 83.87%, and the Sentinel-1 model was 71.74% with the Support Vector Machine classifier." … Quote [S26]: "with an average correlation between the vegetative area (remote sensing) and harvested area (local statistics) is 0.50, and lag time 89.5 days (n = 91)." |

**Indonesian programmes.**

- **Asia-RiCE** is GEOGLAM's rice activity, led by JAXA since 2013. Its 2020 slides list radar time series for Indonesia's ten main rice regions, run with the agriculture ministry (MOA). They also list a capacity-building project led by LAPAN and MOA.
  - Quote [S34]: "Asia-RiCE (Asia Rice Crop Estimation & Monitoring) program led by JAXA with CNES and more than 20 Asian Space agencies and Ministries of Agriculture with International organization such as ASEAN/AFSIS, UN/FAO, IRRI from 2013"
  - Quote [S34]: "Time series observation by SAR for top 10 Indonesia main rice regions by ALOS-2 with MOA"
  - Quote [S34]: "By Japan ASEAN integrated trust fund (JAIF) led by LAPAN and MOA, rice crop outlook capacity building to ASEAN member states has been implemented from May, 2018"
- **BRIN** (LAPAN's successor) hosted JAXA's training on INAHOR, its radar rice-area software, on 18 Sep 2023.
  - Quote [S35]: "September 18th, 2023 at Indonesia National Research and Innovation Agency (BRIN) and online"
  - Quote [S35]: "This training utilizes a software package “INAHOR” which has developed to identify and estimate rice-planted area using machine learning technology with Synthetic Aperture Radar (SAR) data."
- **Gap.** We found no recent BRIN or ministry accuracy figures for an operational Indonesian radar rice product. **UNVERIFIED** leads to chase: the ministry's planting-monitoring systems and BRIN's "fase tumbuh padi" (growth-phase) maps.

**Reading the numbers.** Accuracy for mapping rice area is high: 85–98%. It drops to 72–80% for growth stages, and to an R² of about 0.85 against statistics, with a steady undercount of small fields. Those four kinds of number measure different things and cannot be ranked against each other.

### 2.3 Optical satellites and the cloud problem

Optical satellites such as Sentinel-2 and Landsat see crops well, but only through a clear sky. Java's rice
grows through the monsoon.

- The case counted Sentinel-2 scenes over its six regencies, 2023–2025.
  - Quote [C2]: "over these six regencies, 2023–2025, **53 %** of Sentinel-2 scenes come back under 30 % cloud in the dry season and **7 %** in the wet season — 4.2 % in November, 2.3 % in January."
  - That count covers 6,205 scenes from the anonymous Earth Search catalogue.
- The RIICE paper states the same problem in general terms.
  - Quote [S21]: "where pervasive cloud cover in the rainy seasons precludes the use of optical imagery"
- When cloud-free scenes do exist, optical data beat radar for growth stages: 90.6% for Sentinel-2 against 78.3% for the MODIS/Sentinel-1 fusion [S25]. So the best published Java work fuses the two.

### 2.4 Area, production and yield

**Production = harvested area × yield.** Satellites see area and timing. Yield (tonnes per hectare) needs either
crop-cut surveys or a crop model.

- **BPS's KSA.** Since 2018 BPS surveys a fixed sample of points each month.
  - Quote [S24]: "At the end of each month, Indonesia now deploys 4778 crop surveyors and 1608 supervisors to collect data and classify conditions at these sampling locations"
  - Those locations number more than 200,000 nationwide. Quote [S24]: "to statistically identify more than 200,000 sampling locations for ground-based agricultural surveys"
  - BPS's yield comes from its own crop-cut survey. We did not fetch a BPS method note in this round.
- **Yield from radar plus a crop model (RIICE, ORYZA).**
  - Red River Delta, Vietnam, 2016: district-level error of 0.30 and 0.46 t/ha, or 5% and 8% (NRMSE). Quote [S27]: "(normalized root mean square error, NRMSE of 5% and 8%) for the 2016 spring and summer seasons, respectively, in the Red River Delta of Vietnam"
  - Across tropical Asian sites: rice area above 85% accuracy and yields within 81–93% of district figures. Quote [S28]: "The resulting cultivated rice area maps had classification accuracies above 85% and yield estimates were within 81-93% agreement against district level reported yields."
  - The 2019 paper validated in the Philippines, Vietnam, Cambodia, Thailand and Tamil Nadu. Indonesia is not on the list, and we found no Indonesian validation. Quote [S29]: "comprehensive validation of yield forecast and estimates in the Philippines, Vietnam, Cambodia, Thailand, and Tamil Nadu, India"
- **The case's rule.** Production is reported as our area × BPS's published productivity, labelled as such. Quote [C2]: "**Yield is not modelled.**"

### 2.5 Why our radar attempt failed (read from its own summary)

Setup:
- six regencies: Indramayu, Karawang, Subang, Bojonegoro, Lamongan and Grobogan;
- 1,226,885 analysis cells of 100 m;
- Sentinel-1 radar from 1 Jul 2022 to 31 Aug 2026, from Microsoft Planetary Computer's terrain-corrected collection at 10 m, averaged into 100 m cells;
- thresholds taken from the literature, not fitted.
- Value [C1]: scope.cell_m = 100; scope.cells = 1226885; scope.sar_window = ["2022-07-01","2026-08-31"]

**The five checks, all failed** (`Value [C1]: gates_passed = 0`):

| Check | Pass mark | Result | Value [C1] |
|---|---|---|---|
| G-I1 Area against KSA (uncalibrated) | within 10% each year; regency R² ≥ 0.75; MAPE ≤ 20% | 74.65%, 69.70% and 64.99% below KSA in 2023, 2024 and 2025; regency R² −11.09; MAPE 72.7% | gates[0].variants.uncalibrated.aggregate_by_year[*].diff_pct = −74.65, −69.7, −64.99; kabupaten_r2 = −11.0889 |
| G-I2 Harvest timing | median error ≤ 2 weeks; no regency biased > 3 weeks | median 5.02 weeks; Lamongan +10.02 weeks | gates[1].median_abs_error_weeks = 5.02; worst_unit_bias_weeks = 10.02 |
| G-I3 Crops per year | irrigated 1.5–2.5 | Indramayu 1.44, Bojonegoro 1.13, Lamongan 1.09 fail; Karawang 1.58, Subang 1.56 pass | gates[2].units.*.cycles_per_year |
| G-I4 Agreement with Open-SEA-Rice-10 | ≥ 70% of its rice found | 51.2% found; 82.6% of what we found is inside their map | gates[3].agreement_on_prior = 0.5118; agreement_on_ours = 0.8262 |
| G-I5 Held-out season 2025/26 | — | 62.1% below KSA; timing error 4.54 weeks | gates[4].uncalibrated.diff_pct = −62.05; timing.median_abs_error_weeks = 4.54 |

**What went wrong.** Points 1–5 restate the case's own findings; point 6 is ours and marked as such.

1. **Scale: thresholds made for single plots, used on 100 m cells.**
   - A 100 m cell holds many plots of 0.3–0.5 ha, transplanted on different days, so the cell never darkens as much as one flooded plot. Quote [C2]: "Javanese sawah plots are 0.3–0.5 ha"
   - In Indramayu the deepest radar reading (VV) in the whole record had a median of −13.1 dB, against the literature's −17 dB flooding mark. Quote [C1]: "over Indramayu's rice-prior cells the deepest VV the whole record reaches has a median of -13.1 dB and only 2.4 % ever cross -17 dB"
   - With the literature's rule left unchanged, the detector found 15,161 ha instead of 744,218 ha, 98% less. Value [C1]: threshold_sensitivity_ha."literature -17 dB absolute, unchanged" = 15161.0; _baseline_two_units_ha = 744218.0
   - The case instead used a 3 dB fall below each cell's own baseline. It reasoned that about half of a cell is transplanted together, so the drop halves. Where fields are smaller or less in step, the drop is shallower still, and those fields are missed. That would show up as **extent** missed, which is what was observed.
2. **Revisit: one satellite after Sentinel-1B was lost.**
   - Quote [S19]: "On 23 December 2021, Copernicus Sentinel-1B experienced an anomaly related to the instrument electronics power supply provided by the satellite platform, leaving it unable to deliver radar data."
   - The whole record sits after that failure.
   - Thinning Karawang's record from a 6-day to a 12-day gap lost 92% of crop cycles and 72% of fields. Value [C1]: review.thinning.cycles_lost = 0.9204; extent_lost = 0.7179
   - When Lamongan's median gap fell from 12 to 8 days, its recall rose 4.36 times (3.7% to 16.3%). Value [C1]: review.best_revisit_gain.gain = 4.36
3. **The benchmark: KSA counts every harvest; the detector missed whole fields.**
   - In 2025 the detector found 47% of fields (extent) and 79% of the crops on fields it did find (intensity). About 76% of the gap is fields never found. Value [C1]: review.recall_extent = 0.4695; recall_intensity = 0.7924; share_of_deficit_extent = 0.7647
   - Calibrating to KSA made the yearly totals pass (R² 0.82). But at the regency-month level R² was 0.06, and the satellite contributed only 5.0% of the calibrated hectares. Value [C1]: review.r2_monthly_calibrated = 0.0605; review.satellite_share_of_calibrated = 0.0498
4. **Seasons and timing.**
   - Harvests came out about one month late. Shifting by that month raises the correlation with KSA's monthly curve from 0.11 to 0.77. Value [C1]: review.timing_lag_months = 1.0; timing_corr_at_zero = 0.1057; timing_corr_at_lag = 0.7658
   - In 4 of 15 regency-years the detector locked onto the wrong one of two harvest peaks [C2]. The wet-season and dry-season harvests were recovered about equally (26% and 28%), so the shortfall is not tied to one season. Value [C1]: review.lobes.rendeng = 0.2617; review.lobes.gadu = 0.2779
5. **No labels.** The thresholds were never trained on ground observations. Such observations exist: BPS's KSA records each point's crop stage monthly. Publicly, BPS releases that only for Jakarta. Quote [C2]: "BPS publishes it through the WebAPI for **DKI Jakarta only, 2018–2021**"
6. **Our own reading (a hypothesis, not tested): revisit is not the whole story.**
   - Bojonegoro had 189 acquisitions but 0.30 crop cycles per cell. Indramayu had 180 acquisitions and 1.85 cycles. Value [C1]: kabupaten[Bojonegoro].acquisitions = 189, cycles_per_cell = 0.298; kabupaten[Indramayu].acquisitions = 180, cycles_per_cell = 1.847
   - The East Java and rainfed regencies all sit at 0.25–0.30 cycles per cell. That points to field size, how much of a cell is transplanted at once, or the dry-season crop mix, alongside revisit.

### 2.6 What it would take to work

1. **Labels.** Ask BPS for KSA point data by month and growth phase for the six regencies. The West Java study used 21,696 such points. Quote [S24]: "Monthly paddy rice survey data at 21,696 locations across West Java from November 2018 through April 2019 were used for model training and testing." The case's README reached the same view. Quote [C2]: "**A direct data request to BPS is the highest-value action available to this case and costs nothing but a letter.**"
2. **Cells at field scale.** Work at 10–20 m, or per field, instead of 100 m. Then fit thresholds or a classifier to the labels instead of carrying single-plot values over.
3. **A denser, longer record.** Sentinel-1D launched on 4 Nov 2025 and flies 180° apart from Sentinel-1C. Quote [S20]: "The Sentinel-1D and Sentinel-1C satellites will work in tandem, orbiting on opposite sides of the globe, 180° apart, to optimise global coverage and data delivery." We did not check here the date Sentinel-1C entered service, or the revisit Java now gets. A fair test needs at least three seasons after both satellites are working, with one season held out, as G-I5 planned.
4. **A narrower job.** Take a published extent (Open-SEA-Rice-10) as given and estimate only timing and crops per year inside it. Make the harvest **date** the main product, since it works once the one-month bias is removed.
5. **Production.** Keep area × BPS yield. An independent yield (radar plus ORYZA) is untested in Indonesia.

### 2.7 Rainfall from space: CHIRPS, IMERG, GSMaP

| Product | What it is | Latency | Accuracy over Indonesia (period) | Evidence |
|---|---|---|---|---|
| **CHIRPS v3** (UC Santa Barbara Climate Hazards Center, CHC) | Infrared satellite estimate blended with rain gauges; 0.05° (about 5.5 km); 1981 to now; land only, 60°N–60°S | Preliminary: 2 days after each pentad (5-day period) ends. Final: third week of the following month | No published check of v3 over Indonesia found. For v2 in North Sumatra (4 BMKG stations): 62% of days right on rain or no rain; dry-season onset came earlier than at the gauges | Quote [S8]: "CHIRPS v3 Preliminary incorporates rapidly updated station observations and is available 2 days after the end of a pentad (on the 2nd, 7th, 12th, 17th, 22nd and 27th day of each month)" … Quote [S10]: "CHIRPS Final data is typically complete during the third week of the following month." … Quote [S32]: "While the Proportion Correct (PC) of daily rainfall averages 62%, the highest value is at Binaka Meteorological Station." … Quote [S32]: "Determining dry season onset with CHIRPS data tends to be more advanced than dry season onset using the observation data." |
| **IMERG V07** (NASA GPM) | Microwave and infrared estimates merged; 0.1° (about 11 km); half-hourly; from 1998 | Early about 4 h; Late 14 h nominal, nearer 12 h lately; Final about 3.5 months | IMERG V06, 2016–2020: daily r 0.39–0.44; monthly r 0.62–0.79; more than 0.8 of rain days detected (POD); overestimates; Final best, Early and Late close behind | Quote [S13]: "rapid-response applications (Early Run, 4-h latency), same/next-day applications (Late Run, 14-h latency), and post-real-time research (Final Run, 3.5-month latency)" … Quote [S12]: "The nominal latency stated in the documentation is 14 hours, but it's more like 12 in recent data." … Quote [S30]: "For the daily assessment, the CC value was in the range of 0.39 to 0.44 and about 40% of stations had a correlation of 0.5–0.7." … Quote [S30]: "For all assessments, IMERG generally overestimated rainfall in comparison with rain gauge." |
| **GSMaP v8** (JAXA) | Microwave and infrared merged; 0.1°; hourly | Near real time (NRT): 4 h. Standard (MVK): about 3 days | Dec 2021–Jun 2022, 586 gauges: r 0.14–0.29 hourly, 0.33–0.45 daily, 0.72–0.75 monthly; overestimates light rain; the standard product is best | Quote [S17]: "Data latency: 4 hours after observation" … Quote [S31]: "low (CC = 0.14–0.29), moderate (CC = 0.33–0.45), and good correlation (CC = 0.72–0.75), for the hourly, daily, and monthly scales with a tendency to overestimate" … Quote [S31]: "However, the GSMaP overestimates light rainfall" |

What this means for a 50 mm-per-dasarian onset rule:
- **All three overstate rain in places.**
  - For Southeast Asia's monthly totals (2001–2017), even the best product carries systematic bias. Quote [S33]: "However, all products exhibit systematic biases, such as overestimation in high-rainfall regions and seasonal discrepancies."
  - Overstated light rain fills a dasarian faster, so an uncorrected satellite series will call onset early.
- **Ten-day totals behave better than daily values.** The North Sumatra study found its 10-day totals more accurate on the west coast than the east. Quote [S32]: "Calculating decade (10-day) and monthly rainfall results in the West Coast region is more accurate than the East Coast of North Sumatra." That is where a dasarian rule operates.
- **CHIRPS's daily product leans on IMERG.** CHIRPS v3's daily "sat" product splits each pentad's total into days using IMERG Late. Quote [S8]: "The 'sat' uses daily precipitation from the NASA IMERG Late V07 data product (IMERG) to partition pentadal CHIRPS v3 precipitation totals into daily amounts."
- **CHIRPS's preliminary gauges reach Indonesia only through global feeds.** Quote [S10]: "The preliminary CHIRPS v3.0 uses readily available in situ station observations, including reports from the World Meteorological Organization (WMO) Global Telecommunications System (GTS), NOAA’s Global Historical Climatology Network (GHCN), Synoptic Summary of the Day (SSOD), and from Mexico’s National Water Commission (CONAGUA)." These preliminary inputs also get lighter quality control. Quote [S10]: "In the preliminary CHIRPS these inputs do not undergo the same rigorous quality control screening that is used for the final CHIRPS."

---

## 3. Q4. When will the rains reach my regency this season?

### 3.1 BMKG's method

- **Season zone (ZOM, zona musim).** BMKG defines it as an area whose average rainfall shows a clear wet season and dry season. Quote [S7]: "Zona Musim (ZOM) adalah daerah yang pola hujan rata-ratanya memiliki perbedaan yang jelas antara periode musim hujan dan periode musim kemarau."
- **A ZOM is not a regency.** One zone can span several regencies, and one regency can hold several zones, so "my regency's onset" has no single official date. Quote [S7]: "Luas suatu wilayah ZOM tidak selalu sama dengan luas suatu wilayah administrasi pemerintahan. Dengan demikian, satu wilayah ZOM dapat terdiri dari beberapa kabupaten, dan sebaliknya satu wilayah kabupaten dapat terdiri dari beberapa ZOM."
- **Onset (awal musim hujan).** It is the first dasarian with at least 50 mm, followed by the next two. Quote [S7]: "Awal musim hujan ditetapkan berdasarkan jumlah curah hujan selama satu dasarian (10 hari) yang mencapai atau melebihi 50 milimeter, dan diikuti oleh dua dasarian berikutnya." The wording does not say outright that the next two must each reach 50 mm. The case reads it that way (§3.4); that reading is an interpretation, worth confirming with BMKG.
- **Dasarian.** Days 1–10, 11–20, and 21 to the month's end. Quote [S7]: "Dasarian I : tanggal 1 sampai dengan 10." … Quote [S7]: "Dasarian III : tanggal 21 sampai dengan akhir bulan."
- **Normals and zones from 1991–2020.** Each forecast is labelled earlier (MAJU), same (SAMA) or later (MUNDUR) against the 1991–2020 normal.
  - Quote [S7]: "Dengan menggunakan data rata-rata curah hujan periode tahun 1991-2020, BMKG memutakhirkan zonasi musim sebelumnya dengan Zonasi Musim baru (ZOM9120)."
  - Quote [S7]: "Masing-masing parameter prediksi tersebut dibandingkan dengan normal musim periode 1991-2020."
- **Number of zones.** **UNVERIFIED:** media coverage of the 2025/26 outlook gives 699 ZOM. We did not confirm it in a BMKG document.

### 3.2 BMKG's 2026/27 outlook: dates and content

- **Published.** BMKG briefed the press on **22 Sep 2026**. Quote [S2]: "Jakarta, 22 September 2026 — Badan Meteorologi, Klimatologi, dan Geofisika (BMKG) memprediksi awal musim hujan periode 2026-2027 di 529 Zona Musim (ZOM)"
  - The outlook page and its full book are dated **2 Oct 2026**. Quote [S1]: "Prediksi Musim Hujan 2026/2027 di Indonesia 2 October 2026" The book is an 88,305,173-byte PDF whose server copy was last modified 2 Oct 2026 02:00 GMT [S3]. It was too big for this round's 50 MB cap, so its per-ZOM tables were **not read**.
- **When most areas start.** November 2026 (185 ZOM, 24.66% of land) and December 2026 (266 ZOM, 17.31%), beginning in northern Sumatra. Quote [S1]: "Sebagian besar wilayah Indonesia diprediksi masuk musim hujan pada periode November 2026 (185 ZOM; 24,66% luas daratan Indonesia) dan Desember 2026 (266 ZOM; 17,31% luas daratan Indonesia)"
- **Against normal.** Later in 529 ZOM (61.08% of land), same in 26 ZOM (2.15%), earlier in 11 ZOM (1.12%).
  - Quote [S1]: "Awal musim hujan di sebagian besar wilayah Indonesia diprediksi datang lebih lambat atau MUNDUR (529 ZOM; 61,08% luas daratan Indonesia) dan SAMA dengan normalnya (26 ZOM; 2,15% luas daratan Indonesia)."
  - Quote [S2]: "Hanya 11 ZOM (1,12% luas daratan) mengalami musim hujan lebih cepat dan 26 ZOM (2,15% luas daratan) memasuki musim hujan sama dengan normalnya."
- **Peak.** December 2026 (155 ZOM), January 2027 (162 ZOM) or February 2027 (190 ZOM); later than normal in 332 ZOM (50.76%).
  - Quote [S1]: "Sebagian besar wilayah Indonesia diprediksi mengalami puncak musim hujan pada bulan Desember 2026 (155 ZOM; 36,94% luas daratan Indonesia), Januari 2027 (162 ZOM; 25,68% luas daratan Indonesia), dan Februari 2027 (190 ZOM; 16,79% luas daratan Indonesia)."
  - Quote [S1]: "Puncak musim hujan di sebagian besar Indonesia diprediksi terjadi lebih lambat atau MUNDUR (332 ZOM; 50,76% luas daratan Indonesia)"
- **Shorter season, normal amount.** Shorter than normal in 482 ZOM (51.90%); normal total rain in 510 ZOM (69.76%).
  - Quote [S1]: "Sebagian besar wilayah Indonesia (482 ZOM; 51,90% luas daratan Indonesia) diprediksi mengalami musim hujan 2026/2027 yang LEBIH PENDEK dari normalnya."
  - Quote [S1]: "(510 ZOM; 69,76% luas daratan Indonesia) diprediksi berada pada kategori NORMAL"
- **Cause.** A very strong El Niño, expected to last into early 2027. The two documents cite different index periods; both are quoted.
  - Quote [S1]: "indeks ENSO (El Niño Southern Oscillation) pada periode Juni- Juli Agustus 2026 menunjukkan nilai sebesar +2,20" (June–August index +2.20)
  - Quote [S2]: "dengan nilai indeks ENSO periode Juli-Agustus-September (JAS) sebesar +2,63 yang mengindikasikan El Nino sangat kuat" (July–September index +2.63, though dated 22 Sep)
  - Quote [S1]: "Kondisi ENSO diprediksi akan bertahan pada fase El Niño hingga awal tahun 2027."
- **What has happened so far (observed, by dasarian).**
  - **By 10 Oct:** 53 ZOM (7.6%) in the rainy season. Quote [S4]: "Berdasarkan jumlah ZOM, sebanyak 7.6% wilayah Indonesia (53 ZOM) masuk Musim Hujan."
  - **By 20 Oct** (page dated 23 Oct 2026): 58 ZOM (8.3%). In Java, only a small part of Bogor.
    - Quote [S5]: "Berdasarkan jumlah ZOM, sebanyak 8.3% wilayah Indonesia (58 ZOM) masuk Musim Hujan."
    - Quote [S5]: "Wilayah yang sedang mengalami musim hujan meliputi Aceh, Sumatera Utara, sebagian Sumatera Barat, Riau bagian utara, sebagian Kep. Riau, Bengkulu bagian utara, dan sebagian kecil Bogor."
  - **Forecast for 11–20 Oct:** under 50 mm per dasarian over most of Java. Quote [S4]: "Wilayah yang diprediksi mengalami hujan kategori Rendah (<50 mm/dasarian): OKT II 2026: meliputi sebagian Pulau Sumatera bagian selatan, sebagian besar Pulau Jawa"
  - **Latest index:** August–October +3.05. Quote [S5]: "Indeks ENSO (3 bulanan) untuk ASO (Agustus-September-Oktober) sebesar +3.05, menunjukkan El Nino event dengan intensitas sangat kuat."

### 3.3 BMKG's accuracy record

- **No published check found.** We found no BMKG or peer-reviewed report scoring past onset forecasts against observed onsets per ZOM. Three searches turned up only forecasts and news.
- **A caveat on station data.** BMKG's bulletins carry one, here from the South Sumatra station. Quote [S7]: "Mengingat masih banyak kendala dalam hal pengumpulan data, baik yang menyangkut keaktifan stasiun kerja sama maupun keterbatasan yang ada" (the forecast depends on partner stations, and data collection still faces many problems).
- **One headline claim.** **UNVERIFIED:** Tempo reported in May 2025 that BMKG's head said seasons can be forecast six months ahead with 85% accuracy. Tempo answered our fetch with 403, so we have no quote, and no method or definition of "accuracy" was found. URL: https://www.tempo.co/lingkungan/prediksi-musim-bmkg-bisa-akurat-hingga-85-persen-berkat-ai-1364551

### 3.4 The case's method against BMKG's

- **The rule.** The case applies BMKG's rule to CHIRPS rainfall averaged over each regency's paddy, as BMKG applies it to a zone's mean.
  - Quote [C6]: "a dasarian (10-day period) with >= 50 mm, followed by the next two dasarian each >= 50 mm;"
  - Quote [C6]: "area_mean the rule on the unit's paddy-weighted mean rainfall (series.py), as BMKG applies its rule to a season zone's mean."
- **The registered check, still blocked.** G-K0 asks that CHIRPS onset fall within one dasarian of BMKG's published onset in at least 60% of zone-seasons. It is pending for lack of BMKG's observed onsets.
  - Quote [C3]: "CHIRPS onset within one dasarian of BMKG's published onset in ≥ 60% of zone-seasons"
  - Quote [C4]: "not evaluable as written: we found no public archive of BMKG's observed onsets per season zone for past seasons"
  - This research found no such archive either. BMKG's dasarian pages (§3.2) give national counts and place names, not a table of onset dates per zone.
- **The case's 2026/27 outlook** (issued 25 Sep 2026; the second issue that day, 19:44 UTC, under freeze 244e1420, is current):
  - Covers 96 Java regencies.
  - Central onset dates run from 17 Nov 2026 to 25 Feb 2027 (median 30 Dec 2026).
  - Median 51.85 days later than the regency's normal (range 9.6–80.5).
  - Every row is flagged as outside the record and not an official forecast; the range is labelled "80% range if the straight line holds".
  - Value [C5]: outlook_2026_27.csv: 96 rows; days_later_than_normal median = 51.85; beyond_record = true and not_official_forecast = true on all rows; outlook_onset_issues.json issued = ["2026-09-25T14:54:38Z", "2026-09-25T19:44:11Z"]
- **The case's six study regencies** (normal → central, 80% range):
  - Indramayu: 27 Nov → 12 Jan (8 Dec–20 Feb)
  - Karawang: 25 Nov → 16 Jan
  - Subang: 17 Nov → 19 Jan
  - Bojonegoro: 18 Nov → 24 Jan
  - Lamongan: 2 Dec → 26 Jan
  - Grobogan: 30 Oct → 24 Dec
  - Bogor, for comparison with BMKG's report above: 6 Oct → 17 Nov, range 22 Sep–1 Jan. BMKG's report that "a small part of Bogor" had started by 20 Oct falls inside that range.
  - Value [C5]: outlook_2026_27.csv rows by regency.
- **Do the case and BMKG agree?** Both say late, and both put most of the start in November–December. A like-for-like test needs two things we lack:
  - BMKG's per-ZOM tables for Java, which sit in the unread 88 MB book;
  - the ZOM boundaries, to map zones onto regencies.

  A test that could run once we have them: compare normals (BMKG's 1991–2020 normal per ZOM against the case's CHIRPS 1991–2020 normal for the regencies inside it), then this season's observed onsets as BMKG reports them.

### 3.5 Data sources for a daily or dekadal onset check, and their terms

**CHIRPS v3 preliminary (CHC).**
- **What is published.**
  - Pentads, dekads (10-day periods, the same as BMKG's dasarian) and months, plus the daily "sat" product. The preliminary folder lists `dekads/`, `monthly/` and `pentads/` [S11].
  - Pentads and months are also offered as COGs (Cloud-Optimised GeoTIFFs, which let a program read just one window of the file). Quote [S10]: "pentads_global Global pentadal fields. BILs, COGs, TIFFs and NetCDFs."
  - We did not check whether the *preliminary* files are COGs.
- **Release days.** The 2nd, 7th, 12th, 17th, 22nd and 27th of each month. That implies pentads ending on days 5, 10, 15, 20, 25 and the last day, so two pentads make one dasarian. That alignment is inferred from the release days; CHC does not state it.
- **Terms: two statements on one page.**
  - Quote [S8]: "CHIRPS3 is in the public domain, as registered with Creative Commons, and is licensed under a Creative Commons Attribution 4.0 International License"
  - Quote [S8]: "the Climate Hazards Center has waived all copyright and related or neighboring rights to CHIRPS3"
  - Read together: cite CHC (the citation is on the page), and use is otherwise free.
  - Quote [S9]: "Production of CHIRPS v2 will end after December 2026."
- **The block and a respectful way to fetch.** CHC publishes no download limit that we could find; the CHIRPS FAQ host refused our connection. To stay within its tolerance:
  - fetch only new preliminary dekads or pentads, once per release day (3–6 files a month);
  - read only Java's window where the file format allows;
  - put a contact address in the User-Agent;
  - never re-download a file, and use final files only once they are complete.
  - Before the VM runs again, the owner could write to `chc-help@geog.ucsb.edu` to explain the 22 Oct bulk download and ask whether that pattern is acceptable from the VM's address.
  - Other routes CHC lists:
    - Google Earth Engine, which needs an account;
    - the Early Warning Explorer (EWX), a web map;
    - ClimateSERV, whose terms we have not checked.

**IMERG Early and Late (NASA GES DISC).**
- **Products and latency.** Daily V07 products: `GPM_3IMERGDE` (Early, about 4 h) and `GPM_3IMERGDL` (Late, 12–14 h).
- **Access.**
  - NASA's metadata lists an OPeNDAP service, which can cut out just the Java box server-side. Quote [S13]: "OPENDAP DATA"
  - Access needs Earthdata Login. The site holds an Earthdata token, so this needs no new registration.
- **Terms.** NASA's data are open.
  - Quote [S14]: "NASA promotes the full and open sharing of data with the research and applications communities, private industry, academia, and the general public."
  - Citation follows GES DISC guidance. Quote [S13]: "The Earth Observing System Data and Information System (EOSDIS) data use and citation guidance for NASA data can be accessed at https://earthdata.nasa.gov/engage/open-data-services-software-policies/data-use-guidance."
- **Caveats.** Late uses only a climatological gauge adjustment, and NASA advises Final for research.
  - Quote [S12]: "The Late Run uses a climatological adjustment that incorporates gauge data."
  - Quote [S12]: "We always advise people to use the Final Run for research."
  - Quote [S13]: "satellite estimates of precipitation are expected to have lower skill over frozen surfaces, complex terrain, and coastal zones"

**GSMaP NRT (JAXA): we cannot use it.** It needs registration, so it is out of reach under this project's rules.
- Quote [S15]: "To get binary data of near-real-time version (GSMaP_NRT) and/or realtime version (GSMaP_NOW), please fill following items"
- Quote [S16]: "GSMaP data in binary/csv format is freely available from password-protected ftp site."
- **Terms, if registered.** Use is free, commercial use included. Quote [S15]: "You can use data free of charge not only for research, education and personal use, but also for commercial and business within"
- Publications must credit JAXA. Quote [S16]: "anyone wishing to publish any results using the data from the JAXA Global Rainfall Watch System should clearly acknowledge the ownership of the data in the publication"
- **Retention.** NRT files are deleted once the standard product arrives. Quote [S17]: "File will be removed when reanalysis data (GSMaP_MVK) is uploaded (about 3days)."
- Through Earth Engine it would also need an account.

**BMKG's own products.**
- **What exists.**
  - the seasonal outlook ([S1], [S3]);
  - dasarian analyses of how the rainy season is progressing ([S4], [S5]), posted about three days after each dasarian ends. Dasarian II of October ended 20 Oct, and its page is dated 23 Oct. Quote [S5]: "23 Oct 2026 Analisis Dinamika Atmosfer Dasarian II Oktober 2026"
  - monthly and dasarian rain forecasts and a dry-spell monitor, listed on BMKG's menu. Quote [S1]: "Prediksi Hujan Bulanan / Dasarian" … Quote [S1]: "Hari Tanpa Hujan"
  - **UNVERIFIED:** station data through BMKG Data Online, which needs registration.
- **Terms: these decide how BMKG data may be used.**
  - **No scraping.** Quote [S6]: "Dilarang menggunakan program, skrip, agen pengumpul data, atau “robot” untuk tujuan pengambilan data otomatis, pemindaian, atau Scraping pada antarmuka situs web dan/atau aplikasi khusus layanan publik ini."
  - **Personal, non-commercial use only.** Quote [S6]: "Hak ini diberikan hanya untuk penggunaan pribadi dan nonkomersial."
  - **Repackaging or building into a third-party app needs written permission.** Quote [S6]: "Pengemasan ulang, integrasi ke aplikasi pihak ketiga, atau penggunaan data untuk tujuan komersial wajib melalui izin tertulis resmi dari BMKG."
  - **Attribution.** Quote [S6]: "mencantumkan atribusi secara jelas: “Sumber: BMKG”"
- **Consequence.** A public automated check must not pull from bmkg.go.id. A person can transcribe BMKG's dasarian figures, credited "Sumber: BMKG" with a link. Showing BMKG data inside our own page's interactive views is arguably "integration into a third-party application" and is safest with BMKG's written permission.

### 3.6 Which source should a public daily check use?

**Latency is not what decides this.** Under BMKG's rule the onset is confirmed only when the two dasarian after it
are also known, about 20 days after the onset dasarian ends. Example: rain from 1 Dec is confirmed only once
21–31 Dec is in. CHIRPS preliminary then arrives on 2 Jan; IMERG Late about a day earlier. A one-day gain on
a 30-day wait is not worth much. What matters is reliable, allowed access and comparability with the normals
(CHIRPS-based) and the registered check G-R10 (CHIRPS preliminary).

- Quote [C7]: "When final CHIRPS covers the called date + 30 days, it is compared with the onset on final data."
- Quote [C7]: "Agrees if at least 80% of called regencies are within 10 days; disagrees if fewer than 60%; else"

**Recommendation.**

1. **The onset call: keep CHIRPS v3 preliminary,** dekads if available, otherwise pairs of pentads, both of which line up with BMKG's dasarian. This keeps G-R10 as registered.
   - Fetch each new file once per release day (3–6 files a month), window-read where possible, from a machine CHC has not blocked.
   - Ask CHC before running from the VM again.
2. **The daily layer and fallback: IMERG Late daily (V07)** through GES DISC, cut to Java's box, run on the VM (no block, our existing token).
   - Show it as "rain so far this dasarian", a satellite estimate, not as the onset call.
   - Before any IMERG-based call, adjust IMERG to CHIRPS cell by cell and dasarian by dasarian over a shared period, then publish a backtest of IMERG-called onsets against CHIRPS final.
   - If CHC access cannot be restored, moving the call to IMERG would change G-R10 as registered. That is the owner's decision, and the change would need to be disclosed.
3. **The official comparison: BMKG's dasarian figures,** entered by hand with "Sumber: BMKG" and a link.
   - The owner could write to BMKG for observed onsets per ZOM in past seasons, the ZOM boundaries, and permission to display them. That one letter would also unblock G-K0.
4. **Not GSMaP,** because it needs registration.

---

## 4. Data we could use

| Dataset | Publisher | Coverage | Latency | Access | Licence |
|---|---|---|---|---|---|
| Sentinel-1 RTC (`sentinel-1-rtc`) | ESA data, processed by Catalyst, hosted by Microsoft Planetary Computer | Global land, 10 m; the case used Jul 2022–Aug 2026 | Not checked | Anonymous; reads parts of files (as the case did) | CC BY 4.0, per the case: Value [C1]: licences[0] = "Contains modified Copernicus Sentinel data 2022-2026, radiometrically terrain-corrected by Catalyst and hosted by Microsoft Planetary Computer (collection sentinel-1-rtc, CC BY 4.0)" |
| Sentinel-1 GRD | ESA Copernicus | Global; 1C and 1D now flying, 1A until replaced [S20] | Hours to days | Copernicus Data Space (account), or an anonymous AWS bucket per the case [C2] | Copernicus free and open (terms not quoted here) |
| OPERA RTC-S1 (30 m) | NASA JPL / ASF | Includes Java (per [C2]) | — | Earthdata, but blocked until the owner accepts a licence by hand [C2] | NASA open |
| Open-SEA-Rice-10 | Ginting et al. 2025 [S22]; Zenodo 10.5281/zenodo.14627003 | 9 SE Asian countries, 10 m, 2020–2021 | Fixed | Zenodo | CC BY 4.0 on the Zenodo record; the article page shows CC BY-NC-ND [C2] |
| NESEA-Rice10 | Han et al. 2021 [S23]; Zenodo 10.5281/zenodo.5645344 | NE and SE Asia, 10 m, 2017–2019 | Fixed | Zenodo | CC BY 4.0 (per [C2]) |
| KSA harvested area | BPS | Indonesia, monthly; regency tables in West and East Java, annual only in Central Java [C1] | Monthly | BPS WebAPI with key (the case holds one) | Citation required; the API is for non-commercial use (per [C2]) |
| KSA point and phase records | BPS | Publicly, DKI Jakarta 2018–2021 only [C2] | — | Data request | To be agreed |
| CHIRPS v3 final | CHC (UC Santa Barbara) | 60°N–60°S land, 0.05°, 1981 on; daily to annual | Third week of next month [S10] | HTTPS files; COGs for pentads and months; Earth Engine (account) | Public domain, also stated as CC BY 4.0 [S8] |
| CHIRPS v3 preliminary | CHC | Same; pentads, dekads, months; daily "sat" | 2 days after each pentad [S8] | HTTPS; the VM's IP refused since 22 Oct 2026 | Same |
| IMERG V07 Early / Late / Final | NASA GES DISC | 0.1°, from 1998, half-hourly and daily | 4 h / 14 h (about 12) / 3.5 months [S12][S13] | Earthdata Login (token held); OPeNDAP subsetting | NASA open data; cite per GES DISC [S13][S14] |
| GSMaP NRT and Gauge-NRT v8 | JAXA EORC | 60°N–60°S, 0.1°, hourly; archive back to 1998 per the FAQ [S18] | 4 h [S17] | Registration and password FTP (**we cannot register**) | Free, commercial use included, within JAXA's terms; credit required [S15][S16] |
| BMKG 2026/27 rainy-season outlook | BMKG | Every ZOM in Indonesia | Issued 22 Sep and 2 Oct 2026 | Web page; 88 MB PDF | BMKG terms: "Sumber: BMKG", personal and non-commercial, no scraping, repackaging needs written permission [S6] |
| BMKG dasarian season-progress analyses | BMKG | National counts of ZOM, with place names | About 3 days after each dasarian [S5] | Web page or PDF, read by a person | Same |
| Sentinel-2 L2A | ESA, via Element84 Earth Search | Global land; the case counted 6,205 scenes over its six regencies, 2023–2025 [C2] | Days (not checked) | Anonymous catalogue (STAC) | Copernicus open (not quoted here) |

---

## 5. Open questions

1. **BMKG's per-ZOM tables for 2026/27.** They sit in the 88 MB book, over this round's 50 MB cap. Download it whole with the owner's agreement, or find the smaller bulletins from the Java climatology stations. We also need ZOM boundaries and their licence, to map zones onto regencies.
2. **BMKG's observed onsets per ZOM** for past seasons, and any verification of its forecasts. Neither is public, as far as we could find. Asking BMKG would unblock G-K0.
3. **The rule's wording.** BMKG says "diikuti oleh dua dasarian berikutnya" (followed by the next two dasarian). Does that mean each must reach 50 mm, as the case assumes? Confirm with BMKG.
4. **How many zones** (699?) and **the 85% accuracy claim.** Both are **UNVERIFIED**.
5. **CHC access.**
   - What rate does CHC accept?
   - Are the preliminary dekads and pentads COGs?
   - Will CHC unblock the VM?
   - Which CHIRPS licence statement governs (the public-domain waiver or CC BY 4.0)?
6. **IMERG V07 over Java for onset.** The Indonesian checks used V06. Before IMERG makes any onset call, backtest it: onset from bias-adjusted IMERG Late against onset from CHIRPS final, over past seasons.
7. **G-R10.** If CHIRPS preliminary stays out of reach from the VM, does the owner keep G-R10 and run it from another machine, or amend it?
8. **Sentinel-1C** service date and the revisit Java gets now, from ESA's operations pages. Not checked here.
9. **Radar rice in Indonesia.**
   - A BPS request for KSA point and phase data for the six regencies.
   - Whether BRIN or the ministry run an operational radar rice product with published accuracy.
   - Whether NISAR (NASA–ISRO, L-band radar) helps for rice. Not researched here.
10. **Indonesian validation of independent yield estimates** (radar plus a crop model). None found.

---

## Sources

Accessed 26 Oct 2026 unless stated. Cached copies are in the scratchpad folder
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/rice-research/satellites/`.

| ID | Publisher, title, date | URL |
|---|---|---|
| S1 | BMKG, "Prediksi Musim Hujan 2026/2027 di Indonesia" (web page), 2 Oct 2026 | https://www.bmkg.go.id/iklim/prediksi-musim/prediksi-musim-hujan-2026-2027-di-indonesia |
| S2 | BMKG, press release "BMKG: El Niño Sangat Kuat sedang Terjadi, Musim Hujan 2026/2027 Diprediksi Datang Lebih Lambat", 22 Sep 2026 | https://www.bmkg.go.id/siaran-pers/bmkg-el-nino-sangat-kuat-sedang-terjadi-musim-hujan-2026-2027-diprediksi-datang-lebih-lambat |
| S3 | BMKG, Buku Prediksi Musim Hujan 2026/2027 (PDF, 88,305,173 bytes, server last-modified 2 Oct 2026; not read) | https://content.bmkg.go.id/wp-content/uploads/00_Buku-PMH2026-27_fullver_ttd.pdf |
| S4 | BMKG, "Analisis Dinamika Atmosfer Dasarian I Oktober 2026", Oct 2026 | https://www.bmkg.go.id/iklim/analisis-dinamika-atmosfer-dasarian-i-oktober-2026 |
| S5 | BMKG, "Analisis Dinamika Atmosfer Dasarian II Oktober 2026", 23 Oct 2026 | https://www.bmkg.go.id/iklim/analisis-dinamika-atmosfer-dasarian-ii-oktober-2026 |
| S6 | BMKG, "Ketentuan Penggunaan" (terms of use), undated | https://www.bmkg.go.id/ketentuan-penggunaan |
| S7 | BMKG Stasiun Klimatologi Sumatera Selatan, "Buletin Prediksi Musim Hujan 2025/2026" (PDF, server last-modified 1 Oct 2025) | https://staklim-sumsel.bmkg.go.id/wp-content/uploads/2023/09/Buletin-PMH-2025-2026.pdf |
| S8 | UCSB Climate Hazards Center, "CHIRPS v3" data page, undated | https://www.chc.ucsb.edu/data/chirps3 |
| S9 | UCSB Climate Hazards Center, "CHIRPS" (v2) data page, undated | https://www.chc.ucsb.edu/data/chirps |
| S10 | UCSB Climate Hazards Center, README-CHIRPSv3.0.txt (v3.0 released 2025-01-01) | https://data.chc.ucsb.edu/products/CHIRPS/v3.0/README-CHIRPSv3.0.txt |
| S11 | UCSB Climate Hazards Center, directory listing of `/products/CHIRPS/v3.0/prelim/` | https://data.chc.ucsb.edu/products/CHIRPS/v3.0/prelim/ |
| S12 | NASA GPM, "IMERG" data page and FAQ, undated | https://gpm.nasa.gov/data/imerg |
| S13 | NASA CMR / GES DISC collection records GPM_3IMERGDE, GPM_3IMERGDL, GPM_3IMERGDF V07 | https://cmr.earthdata.nasa.gov/search/collections.json?short_name=GPM_3IMERGDL&version=07 (landing page https://disc.gsfc.nasa.gov/datacollection/GPM_3IMERGDL_07.html) |
| S14 | NASA Earthdata, "Data and Information Guidance" (data policy) | https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-information-policy |
| S15 | JAXA EORC, "JAXA Global Rainfall Watch – User Registration" | https://sharaku.eorc.jaxa.jp/GSMaP/registration.html |
| S16 | JAXA EORC, "JAXA Global Rainfall Watch – Users Guide" | https://sharaku.eorc.jaxa.jp/GSMaP/guide.html |
| S17 | JAXA EORC, "Global Rainfall Map in Near Real Time (GSMaP_NRT) … Data Format Description", updated 25 Jul 2017 | https://sharaku.eorc.jaxa.jp/GSMaP/document/DataFormatDescription.pdf |
| S18 | JAXA EORC, GSMaP FAQ (product types and periods) | https://sharaku.eorc.jaxa.jp/GSMaP/faq/GSMaP_faq01.html |
| S19 | ESA, "Mission ends for Copernicus Sentinel-1B satellite", 3 Aug 2022 | https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Mission_ends_for_Copernicus_Sentinel-1B_satellite |
| S20 | ESA, "Sentinel-1D reaches orbit on Ariane 6", Nov 2025 | https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Sentinel-1D_reaches_orbit_on_Ariane_6 |
| S21 | Nelson et al., "Towards an Operational SAR-Based Rice Monitoring System in Asia: Examples from 13 Demonstration Sites across Asia in the RIICE Project", Remote Sensing 6(11):10773, 6 Nov 2014 (abstract via Crossref) | https://doi.org/10.3390/rs61110773 |
| S22 | Ginting et al., "High-resolution maps of rice cropping intensity across Southeast Asia", Scientific Data 12:1408, 12 Aug 2025 | https://www.nature.com/articles/s41597-025-05722-1 |
| S23 | Han et al., "NESEA-Rice10: high-resolution annual paddy rice maps for Northeast and Southeast Asia from 2017 to 2019", ESSD 13:5969–5986, 23 Dec 2021 | https://essd.copernicus.org/articles/13/5969/2021/ |
| S24 | Thorp & Drajat, "Deep machine learning with Sentinel satellite data to map paddy rice production stages across West Java, Indonesia", Remote Sensing of Environment 265:112679, 2021 (USDA ARS copy) | https://www.ars.usda.gov/ARSUserFiles/57795/Thorp2021%20-%20rice%20Indonesia.pdf |
| S25 | Ramadhani et al., "Automatic Mapping of Rice Growth Stages Using the Integration of SENTINEL-2, MOD13Q1, and SENTINEL-1", Remote Sensing 12(21):3613, 3 Nov 2020 (abstract via Crossref) | https://doi.org/10.3390/rs12213613 |
| S26 | Ramadhani et al., "Mapping a Cloud-Free Rice Growth Stages Using the Integration of PROBA-V and Sentinel-1 and Its Temporal Correlation with Sub-District Statistics", Remote Sensing 13(8):1498, 13 Apr 2021 (abstract via Crossref) | https://doi.org/10.3390/rs13081498 |
| S27 | Setiyono et al., "Spatial Rice Yield Estimation Based on MODIS and Sentinel-1 SAR Data and ORYZA Crop Growth Model", Remote Sensing 10(2):293, 14 Feb 2018 (abstract via Crossref) | https://doi.org/10.3390/rs10020293 |
| S28 | Setiyono et al., "Synthetic Aperture Radar (SAR)-based paddy rice monitoring system: Development and application in key rice producing areas in Tropical Asia", IOP Conf. Ser.: Earth Environ. Sci. 54:012015, 2017 (abstract via OpenAlex) | https://doi.org/10.1088/1755-1315/54/1/012015 |
| S29 | Setiyono et al., "Rice yield estimation using synthetic aperture radar (SAR) and the ORYZA crop growth model: development and application of the system in South and South-east Asian countries", Int. J. Remote Sensing, online 11 Dec 2018 (abstract via OpenAlex) | https://doi.org/10.1080/01431161.2018.1547457 |
| S30 | Ramadhan et al., "Evaluation of GPM IMERG Performance Using Gauge Data over Indonesian Maritime Continent at Different Time Scales", Remote Sensing 14(5):1172, 27 Feb 2022 (abstract via Crossref) | https://doi.org/10.3390/rs14051172 |
| S31 | Ramadhan et al., "A Preliminary Assessment of the GSMaP Version 08 Products over Indonesian Maritime Continent against Gauge Data", Remote Sensing 15(4):1115, 18 Feb 2023 (abstract via Crossref) | https://doi.org/10.3390/rs15041115 |
| S32 | "Accuracy of CHIRPS rainfall data and its utilization in determining the onset of the wet and dry seasons in North Sumatra", MAUSAM 75(3), 28 Jun 2024 (abstract via OpenAlex; authors not recorded here) | https://doi.org/10.54302/mausam.v75i3.6262 |
| S33 | "Assessing the monthly performance of daily precipitation products over Southeast Asia using the gauge-based analysis", PLOS ONE, 25 Mar 2025 (abstract via Europe PMC) | https://doi.org/10.1371/journal.pone.0319477 |
| S34 | Asia-RiCE team, "Asia-RiCE – GEOGLAM Regional Activity for rice crop monitoring and outlook" (slides, AOGEO, 26 Oct 2020) | http://asia-rice.org/wp-content/uploads/2021/03/aogeo-20201026-asiarice.pdf |
| S35 | JAXA EORC / APRSAF SAFE, "Rice Monitoring" project page | https://www.eorc.jaxa.jp/SAFE/project/ricemonitoring/ |
| C1 | Case file `cases/rice-security/web/public/data/summary.json` (generated 2026-08-30T17:39:14Z) | local |
| C2 | Case file `cases/rice-security/README.md` | local |
| C3 | Case file `cases/el-nino-rice/README.md` | local |
| C4 | Case file `cases/el-nino-rice/web/public/data/stats.json` (freeze 244e1420, 2026-09-25) | local |
| C5 | Case files `cases/el-nino-rice/web/public/data/outlook_2026_27.csv` and `outlook_onset_issues.json` | local |
| C6 | Case file `cases/rice-asean/pipeline/onset_rules.py` | local |
| C7 | Case file `cases/rice-asean/pipeline/config.py` (G-R10) | local |
