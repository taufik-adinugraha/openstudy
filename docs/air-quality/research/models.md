# Forecasts, models and satellites (Q7, Q8)

Research for the revamp "Your air app says the air is fine. Who measured it?".
Scope: Q7 (can tomorrow's air in Jakarta be forecast?) and Q8 (how well do satellites and global models estimate PM2.5 in Indonesia and Southeast Asia?).
Researched 2026-10-27. Research only: nothing was run, no accounts were made, nothing was fetched from antaranews.com or scraped from BMKG.

**How to read the tags.**
- **[V]** means the quote was copied from a saved copy. The register at the end gives each source's file path. Line breaks in the saved text are shown here as single spaces, so a checker should collapse whitespace before matching. Only [V] quotes can go on a page.
- **[F]** means the text came from a fetch tool's summary.
- **[S]** means a search snippet or a search tool's summary. It is not verbatim and must be checked before use.
- **[T]** means a headline only.
- **Internal** means our own case files.

**Terms used below:**
- **PM2.5:** particles 2.5 micrometres across or smaller, measured in µg/m³.
- **Persistence ("same as now"):** a forecast that tomorrow equals the latest reading.
- **Skill:** the percentage by which a forecast's error is smaller than a baseline's error.
- **MAE / RMSE:** mean absolute error and root-mean-square error. RMSE punishes big misses more.
- **R / R²:** correlation, and the share of variation explained. 1 is perfect for both.
- **CSI (critical success index):** for "bad day" alarms, hits ÷ (hits + misses + false alarms).
- **AOD (aerosol optical depth):** how much haze dims sunlight through the whole air column. Satellites measure AOD, not PM2.5 at nose height.
- **Expected error (EE):** the band a satellite product promises to fall inside, usually for about two-thirds of matches.
- **Prediction interval coverage:** how often an "80% range" actually contains the measured value. It should be about 80%.
- **Reanalysis:** a model run that is corrected with past observations.
- **Bias correction:** learning, from local monitors, how far a model is off and removing that offset.

---

## 1. Summary (10 lines)

1. In July 2026, BMKG and the Jakarta government announced a public 3-day forecast for each of Jakarta's 44 districts (kecamatan). It uses the SILAM Urban model and is to be shown in the JAKI app. We found no published accuracy for it, or for the Google (96 h) or IQAir (72 h) forecasts. Google says only that it checks against government stations by leave-one-out [V/S].
2. The one published check of a global forecast in the region is CAMS over Malaysia, 2018–2020. It was weak at local scale (CSI 31%, R² 0.36), and the authors advise bias correction [S: paper blocked to our downloader]. NASA says GEOS-CF v1.0 overestimated aerosols by 20–50% worldwide [V].
3. The Jakarta forecasting papers we found are single-station or daily. None reports skill against "same as now", so none can be set beside our numbers [V/S].
4. Our 24 h skill of +17.7% (MAE) is almost the same as a 2026 Beijing preprint's +17.6% (RMSE) against persistence [V]. Our fairer-baseline figure (+11.6%) is lower. That preprint also finds interval coverage falling at 6 h and 24 h. We found no tropical study that reports interval coverage at all.
5. Verification is limited by the monitors, not the models. In Thailand's 69-station network, PM2.5 data were available for between 25% and 99% of the time in 2018–2021 [V]. Our own Jakarta network had 0 stations at 80% completeness [Internal].
6. Clouds are the main limit for satellites. In Thailand in 2017–2021, MAIAC and Himawari AOD existed for only 5–45% of the data, and haze can be mistaken for cloud. The best hourly 1 km PM2.5 map there scored R² 0.64 with RMSE 10.33 µg/m³ [V].
7. Himawari-8 AOD correlates at R 0.79 with ground sun-photometers in Southeast Asia and tends to read low [V]. MAIAC puts 66% of retrievals within its expected error worldwide, but its authors say true performance is "inherently regional and local" [V].
8. We found no Southeast-Asia validation of PM2.5 from ACAG V6.GL, CAMS EAC4 or MERRA-2. Elsewhere, CAMS reads high (China) and MERRA-2 reads low (India) [S]. In our own data, GEOS-CF read 3.4× the measured value in Hanoi [Internal].
9. ASEAN table: the official monitor averages in WHO's June 2026 database are already dated (2019–2021). Examples: Jakarta 33.8 (2021), Hanoi 35.7 (2020), Bangkok 23.4 (2021). Singapore's own 2025 figure is 12 µg/m³. IQAir puts Hanoi at 45.9 for 2025 [V]. City-level model values were not collected; see the open questions.
10. Our air-asean method, a global model corrected with monitors, is what NASA and the Malaysia CAMS study recommend. Testing the correction in other countries and publishing interval coverage is rare, and we did both, including the failures.

---

## 2. Q7 — Can tomorrow's air in Jakarta be forecast?

### 2.1 Who forecasts Jakarta's air today, and what skill each publishes

| Forecaster | What is forecast | Horizon / detail | Published skill for Jakarta | Evidence |
|---|---|---|---|---|
| **BMKG with DKI Jakarta (DLH)**: early-warning system, "SILAM Urban" | Six pollutants incl. PM2.5, ISPU trend, per kecamatan | 3 days ahead; about 1 km; all 44 kecamatan; in an app linked to JAKI. Reported 3 July 2026; the article says both "meluncurkan" (launched) and "menyiapkan" (preparing), so whether it is live is unconfirmed | **None found** | (S1) [V] |
| **KLHK** (environment ministry; since 2024 split into KLH/BPLH and Forestry, which is general knowledge and not sourced here) | ISPU, the national air-quality index, from its monitors | **No public forecast found** | None found | Gap: not checked on its own site in this pass |
| **CAMS global forecast** (Copernicus/ECMWF) | Global aerosol and gas forecasts, incl. PM2.5 | Several days ahead (exact horizon not checked in a saved source) | **None for Jakarta.** Malaysia 2018–2020: CSI 31%, R² 0.36 | (S2) [S] |
| **GEOS-CF** (NASA GMAO) | Global 0.25° composition forecasts incl. PM2.5 | 5-day forecasts | Global only: aerosols over-predicted by 20–50% in v1.0 | (S3) [V] |
| **Google** (Air Quality API, Maps) | Hourly AQI and pollutants | Up to 96 h, "500M granular street level" | **No numbers published.** It says outputs are checked against government stations by leave-one-out | (S4, S5) [V] |
| **IQAir** (AirVisual) | AQI forecasts | 72 h hourly and 7 days daily (API tiers) | **No numbers found.** It describes a deep-learning engine that relies on GFS weather forecasts | (S6) [S] |

Quotes:

- (S1) Suara.com, 3 July 2026: [V] "Sistem berbasis teknologi SILAM Urban ini memberikan prediksi polusi udara selama tiga hari ke depan di seluruh kecamatan." ("This SILAM Urban-based system gives air-pollution predictions for the next three days in every kecamatan.")
- (S1) [V] "Teknologi ini mampu memetakan kondisi polusi secara rinci hingga radius satu kilometer dengan cakupan seluruh 44 kecamatan di Jakarta." ("The technology can map pollution in detail down to a one-kilometre radius, covering all 44 kecamatan in Jakarta.")
- (S1) [V] "Koordinator Sub Bidang Informatif Gas Rumah Kaca BMKG, Albert C Nahas, menerangkan bahwa SILAM Urban dibangun menggunakan data inventori emisi lokal, mulai dari emisi sektoral hingga emisi polutan." ("…SILAM Urban is built on local emission-inventory data.") SILAM is a dispersion model from the Finnish Meteorological Institute. That link is from general knowledge and is unverified here.
- (S3) NASA NTRS record of Keller et al. 2021, JAMES: [V] "to provide analyses and 5-day forecasts of atmospheric constituents including ozone (O3), carbon monoxide (CO), nitrogen dioxide (NO2), and fine particulate matter (PM2.5)." and [V] "GEOS-CFv1.0 generally overestimates aerosols by 20-50% due to known issues in GEOS-Chem v12.0.1 that have been addressed in later versions."
- (S4) Google Maps Platform blog, 24 June 2024: [V] "Our Air Quality Forecast model uses AI models to calculate conditions for several pollutants and predict hourly air quality up to a 500M granular street level for up to 96 hours."
- (S5) Google Air Quality API FAQ: [V] "The overall accuracy of the model is validated and monitored by comparing the model outputs to government monitoring stations (these stations represent the ground truth regarding air quality at their precise location)." and [V] "continuous cross-validation process using the Leave One Out Method". No error figures are given on the page.
- (S2) Tan, Latif & Ashfold 2023, *Aerosol and Air Quality Research*. Its title, journal, year and authors were confirmed through Crossref and saved. Snippet only: [S] "Performance was generally weaker (CSI = 31%, R2 = 0.36) than reported in other studies focused on other countries". The snippet also says it uses CAMS cycle 46r1 against hourly station data for 2018–2020, misses local and diurnal variation, does better on the regional 2019 haze, and recommends bias correction for local early warning. The full text is blocked to curl and WebFetch (HTTP 403), so all of this is unverified.
- (S6) IQAir pages, snippets only: [S] "data scientists use a deep learning algorithm"; forecasts "rely on Numerical Weather Prediction (NWP) models, especially the Global Forecast System (GFS)". The forecast article returned 404 to our downloader, so this is unverified.

**What this means for the page.** Every forecast a Jakarta resident can see today comes without a published local error. The one independent regional check we found, CAMS over Malaysia, says a raw global model misses the local pattern.

### 2.2 Published PM2.5 forecasting studies for Jakarta and similar cities

| Study | Place / data | Method | Horizon | Reported accuracy | Baseline "same as now"? | Tag |
|---|---|---|---|---|---|---|
| Safira, Kuswanto & Ahsan, *Atmosphere* 16(1):23, published 28 Dec 2024 (S7) | One station (DKI4 Lubang Buaya), **daily** PM2.5, Jan 2022–Nov 2023 | SETAR-Tree vs LSTM | One step (next day) | Out-of-sample RMSE 0.2159 and MAPE 2.98%, on a transformed scale (Box–Cox is checked), so not in µg/m³ | **No.** It is compared only with LSTM | [V] |
| IPB University repository, CNN-LSTM (S8) | Jakarta stations, hourly; 72 h look-back | CNN-LSTM, with and without precursor gases | 1 h and 24 h | Model without precursor gases better at nearly all stations; weaker on episodes | Not visible in snippet | [S] |
| Wang & Du, arXiv 2607.07279 v3, 25 Aug 2026, **preprint, Beijing** (S9) | 12 stations, 420,768 hourly observations, Mar 2013–Feb 2017 | Ridge, Elastic Net, XGBoost | 1, 6, 24 h | 24 h: Elastic Net RMSE 80.83, **+17.6% vs persistence** | **Yes** | [V] |
| Tan, Latif & Ashfold 2023 (S2) | Malaysia, hourly stations, 2018–2020 | CAMS global forecast, raw | Days | CSI 31%, R² 0.36 | n/a | [S] |

Quotes:

- (S7) [V] "Air quality data were obtained from the DKI4 (Lubang Buaya) monitoring station in Jakarta, focusing on daily PM2.5 concentrations from January 2022 to November 2023."
- (S7) [V] "SETAR-Tree outperformed LSTM, achieving lower RMSE (0.1691 in-sample, 0.2159 out-sample) and MAPE (2.83% in-sample, 2.98% out-sample)". The paper never mentions persistence; the saved text was searched for "persisten" and "naive" and has no hits.
- (S9) [V] "Ridge attains RMSE 20.15 at one hour, XGBoost 54.13 at six hours, and Elastic Net 80.83 at 24 hours, improving on persistence by 5.7%, 11.8%, and 17.6%, respectively."

Search snippets only point to more Jakarta studies, all unverified: an hour-ahead univariate CNN-LSTM (JAIC, Polibatam), a daily 7-day CNN-LSTM for Central Jakarta (ittelkom-pwt), and a WRF-Chem simulation of a 2019 Jakarta episode (BMKG's journal) [S]. None of them reports skill against persistence in the snippets.

**Pattern.** Jakarta papers report RMSE and MAPE (mean absolute percentage error) on one station, often on transformed or daily data, and compare models with each other. Without a "same as now" baseline you cannot tell whether a forecast adds anything. That gap is itself worth stating.

### 2.3 Why forecasts are hard to verify where monitors are sparse

- **Few monitors, far apart.** Martin et al. 2019 ("No one knows which city has the highest concentration of fine particulate matter", *Atmospheric Environment: X* 3, 100040; metadata confirmed via Crossref) [S]: the snippet says only 24 of 234 countries have more than 3 monitors per million people, and the average person lives about 220 km from the nearest monitor. It also says satellite, model and statistical estimates can be badly wrong at individual sites. Elsevier blocked our download, so these are not verbatim.
- **Monitors with gaps.** (S10) Punpukdee et al. 2024, for Thailand's official network: [V] "PM2.5 concentration data obtained from air quality monitoring stations is available between 25% and 99% from 69 stations during 2018–2021".
- **Satellite checks are local too.** (S11) Lyapustin et al. 2018, MAIAC: [V] "While the global assessment may serve as a useful indicator of accuracy, the true performance of any algorithm is inherently regional and local".
- **Countries with no reference data at all.** A 2026 EGUsphere supplement (CMAQ, Southeast Asia) says, per the snippet, that ground monitoring data "were not available in Indonesia, Laos, Myanmar, and East Timor due to the limited observation coverage and data availability" [S]. That is unverified, and the exact paper is not identified.
- **Our own evidence (Internal, air-quality README E5b–E5c).**
  - "0 stations reach 80% completeness over the trailing 90 days."
  - Four stations that have since stopped reporting carry 84.6% of the held-out hours.
  - Two co-located instruments diverged (9.9 vs 63.0 µg/m³) before one went silent.
  - Two registrations 43 m apart agree only to MAE 6.85 µg/m³. That is close to the forecast's 1 h error, so the instrument sets the error floor.

**Plain reading.** To score a forecast you need a trusted measurement at the same place and hour, for long enough to include bad days. Jakarta's public record rarely has that.

### 2.4 Context for our own numbers

| Our number (Internal) | Comparable published figure | Reading |
|---|---|---|
| 24 h MAE 16.04 vs persistence 19.49 → **+17.7%** (RMSE +20.8%) | Beijing preprint, 24 h: **+17.6% RMSE** vs persistence (S9) [V] | Typical size of gain at 24 h. The Beijing figure is a preprint, from a different city and on a different metric |
| Against the trailing 24 h mean: **+11.6% [+9.4, +13.7]** | No published Jakarta comparison against a mean-of-yesterday baseline found | The fairer baseline is the one to headline |
| 80% intervals cover **57–74%** (63% at 24 h) | Beijing preprint (S9): [V] "Split-conformal intervals have empirical coverage near their nominal levels for h = 0 and h = 1, but coverage decreases and intervals widen at six and 24 hours." | Under-coverage at longer leads is reported elsewhere. No tropical PM2.5 study reporting interval coverage was found |
| Episode recall 0.489; **zero** of 247 "very unhealthy" hours predicted | Malaysia CAMS: CSI 31% for raw global forecasts (S2) [S] | Calling bad episodes is where every system reported here is weakest |
| air-asean: 80% ranges held ~**50%** of days | No regional comparison found | Not unusual for a model moved to new places; still a fail |

**Bottom line for Q7.** A day-ahead forecast in Jakarta can beat "same as now" by roughly 10–20%, and that is about what is reported elsewhere. But nobody who publishes a Jakarta forecast publishes how often it is right. The monitoring record is too gappy to check them independently, and bad-day alarms are the weak point.

---

## 3. Q8 — How well do satellites and global models estimate PM2.5 in Indonesia and Southeast Asia?

### 3.1 Satellite AOD turned into PM2.5

**Clouds, haze and humidity are the core problem in the tropics.**

- (S12) Tsay et al. 2013, *Atmospheric Environment* 78: 20–34: [V] "clouds often obstruct the view of satellites over the region, making meaningful trend analysis" difficult. The region is Southeast Asia.
- (S10) Punpukdee et al., *Front. Environ. Sci.* 11:1303152, published 10 Jan 2024, Thailand:
  - [V] "AOD data from MAIAC and Himawari were available between 5% and 45% of the total data during 2017–2021 due to cloud cover."
  - [V] "the current AOD inversion algorithm struggles with cloud recognition, often mistaking haze for clouds, potentially resulting in the absence of aerosol products under heavy pollution conditions". So the worst days are the ones most likely to be missing.
  - It names humidity as one of the factors the AOD–PM2.5 link is sensitive to (aerosol concentration, relative humidity, cloud cover, boundary-layer height).

**Published accuracy.**

| Product | Validation | Number | Period | Tag |
|---|---|---|---|---|
| **MAIAC** (MODIS, 1 km), Lyapustin et al., *AMT* 11:5741, 2018 (S11) | Global, against AERONET sun-photometers | 66% of retrievals within expected error | 2000–2016 | [V] |
| MAIAC by climate zone (Qin et al.; snippet) | 332 AERONET sites | 87.49% within EE in tropical rainforest climates; 83.15% in tropical open forest | 2000–2019 | [S] |
| **Himawari-8 AHI** Level 3 AOD v3.0, Zhang, Xu & Zhang, *Remote Sensing* 11:1108, published 9 May 2019 (S13) | 58 AERONET sites | All sites: R 0.82, slope 0.69, RMSE 0.16. Southeast Asia: **R 0.79**. Tends to read low | May 2016–Dec 2018 | [V] |
| **Himawari-8 + MAIAC → hourly 1 km PM2.5**, Thailand, Punpukdee et al. 2024 (S10) | Against Thai PCD (Pollution Control Department) monitors | **R² 0.64, RMSE 10.33 µg/m³**. Reads high in the March–April burning season | 2018–2021 (monitors) | [V] |

Quotes:

- (S11) [V] "66 % of retrievals (grey area) agree with AERONET within ±0.05 ± 0.1 AOD". This is pdftotext's rendering of the expected-error formula; read it as about ±(0.05 + 0.1×AOD) and check the PDF before quoting.
- (S11) [V] "we computed RMSE and bias binned to retrieved AOD for different world regions"
- (S13) [V] "which yielded a correlation coefficient (R) of 0.82, a slope of 0.69, and a root mean square error (RMSE) of 0.16."
- (S13) [V] "revealing that the AHI aerosol retrieval algorithm tends to underestimate the atmospheric aerosol load."
- (S13) [V] "The best performance is reported over East Asia (R 0.86), followed by Southeast Asia (R 0.79) and Australia (R 0.35)." A symbol between "R" and the number is lost in extraction.
- (S13) [V] "In addition, the expected uncertainty of AHI Level 3 AOD (Version 3.0) is ± (0.1 + 0.3 × AOD)."
- (S10) [V] "The model’s performance shows R2 value of 0.64 and an RMSE of 10.33 μg/m³."
- (S10) [V] "the estimated PM2.5 concentration from March to April was higher than the monitoring data"

No Himawari or MAIAC PM2.5 validation for Indonesia or Jakarta was found in this pass.

### 3.2 Global products and their validation in Southeast Asia

| Product | What it is | Southeast Asia / Jakarta validation found | Tag |
|---|---|---|---|
| **ACAG V6.GL.02.04** (Washington University) | Satellite AOD plus the GEOS-Chem model, calibrated to ground monitors with a convolutional neural network (CNN). Annual and monthly, 0.01°, 1998–2023 | **None specific found.** Global cross-validated R² 0.81 for an older version (van Donkelaar 2016) [S]. The authors say the estimates are for large-scale studies | (S14) [V]; [S] |
| **CAMS EAC4** reanalysis | ECMWF reanalysis with assimilated satellite AOD | **None found for SE Asia.** Over China (1,675 stations, 2014–2020), CAMS "significantly overestimates PM2.5 and PM10 over most regions" (Ali et al. 2022) [S] | [S] |
| **CAMS global forecast** | As above, forecast mode | Malaysia 2018–2020: CSI 31%, R² 0.36 (S2) | [S] |
| **GEOS-CF** (NASA) | GEOS weather model plus GEOS-Chem chemistry, 0.25° | Global: aerosols over-predicted 20–50% in v1.0 (S3) [V]. **Ours:** reads 3.4× measured in Hanoi on average, 2.7–4.1× in every month [Internal] | [V]; Internal |
| **MERRA-2** (NASA reanalysis) | Aerosol reanalysis; PM2.5 rebuilt from species | **None found for SE Asia.** India: biased low, annual mean about 27 µg/m³ under (Navinya et al. 2020) [S]. A Thai study regressed MERRA-2 on PCD stations, implying calibration was needed [S] | [S] |

Quotes:

- (S14) ACAG dataset page: [V] "V6.GL.02.04 is recommended for users interested in our most state of the science global algorithm, and is available for 1998-2023"
- (S14) [V] "subsequently calibrating to global ground-based observations using a residual Convolutional Neural Network (CNN)"
- (S14) [V] "Note that these estimates are primarily intended to aid in large-scale studies."
- (S3) [V] "GEOS-CFv1.0 generally overestimates aerosols by 20-50% due to known issues in GEOS-Chem v12.0.1 that have been addressed in later versions."
- (Internal) `cases/air-asean/web/src/data/summary.json`: [V] "GEOS-CF reads 3.4 times the measured value in Hanoi on average, and between 2.7 and 4.1 times in every month; the simple correction scales it down."

**Plain reading.** Global models and satellite products are built and tested mostly where monitors are dense: the US, Europe, China and India. Southeast Asia, and Jakarta in particular, is barely in their published validation. Where they have been checked nearby, raw outputs miss the local level by a lot. They read high for CAMS and GEOS-CF and low for MERRA-2 in India, so the direction depends on product and place.

### 3.3 Calibrating low-cost sensors in Southeast Asia

- (S15) Dejchanchaiwong et al., *Atmosphere* 14:496, 2023, Thailand. Plantower PMS7003 sensors were placed next to a reference (FEM) monitor at three sites.
  - [V] "More than 1500 LCS have been installed in Thailand to increase public awareness of air quality."
  - [V] "Low PM concentration and high humidity levels had a significant impact on performance."
  - [V] "In the congested area in Bangkok (BKK), they underestimated concentrations of small particles."
  - After calibration, the acceptable sites reached [V] "R2: 0.880–0.934 and RMSE: 4.3–5.1 µg/m3". Those were Chiang Mai (dry season) and Ubon Ratchathani (dry and wet seasons). Bangkok's site was not acceptable.
- Ho Chi Minh City (Science & Technology Development Journal), snippet: linear regression against a beta-attenuation monitor and gravimetric samples removed the bias of 24 h means. The authors call for humidity and temperature effects to be studied [S].
- **Ours (Internal, air-asean G-A9 FAIL):** "A low-cost sensor correction learned in Bangkok works elsewhere". It lowered error at 3 of 10 sensors outside Bangkok.
- **Ours (Internal, air-quality E5c):** consumer-grade stations read 39% above the reference-grade ones (52.8 vs 38.0 µg/m³).
- **Gap:** no peer-reviewed calibration study for Jakarta, Hanoi or Kuala Lumpur sensors was found in this pass.

**Plain reading.** Cheap sensors need a local, season-specific correction against a reference monitor. Humidity and traffic smoke change the correction, and a fix learned in one city did not carry to others in our test.

### 3.4 The ASEAN comparison

Every value below comes from **monitors**. The WHO database compiles official national data, and for Hanoi, Ho Chi Minh City and Vientiane it also uses US embassy monitors. IQAir's report mixes government and low-cost monitors. **No city-level model values were collected** (see the open questions). The WHO values were read from the saved Excel file of the WHO Ambient Air Quality Database v8, dated 30 June 2026 (S16).

| City | Latest official / compiled monitor value | Year | Monitors (temporal coverage) | Source within WHO DB | Newer monitor-based value | Notes |
|---|---|---|---|---|---|---|
| Jakarta | **33.84** µg/m³ | 2021 | 1 (100%) | Ministry of Environment | IQAir 2025: Jakarta "improved", number not obtained (S17) | Earlier WHO rows: 41.76 (2018, 63% coverage), 37.66 (2019), 28.63 (2020). Ours: reference-grade subset 38.0 (Internal) |
| Bangkok | **23.42** | 2021 | 12 (99%) | Pollution Control Department | — | 2019: 23.14 (18 monitors) |
| Hanoi | **35.74** | 2020 | 2 (100%) | "Report of Current Situation of PM2.5 in Vietnam…" | **45.9** (2025, IQAir) (S17) [V] | 2019, US embassy: 52.09 (59% coverage). GEOS-CF reads 3.4× measured (Internal) |
| Ho Chi Minh City | **23.5** | 2020 | 1 (n/a) | Same Vietnam report | — | 2019, US embassy: 26.62 |
| Metro Manila | Manila **15.43**; Quezon City **67.08** | 2020; 2017 | 2 (50%); 2 (n/a) | Philippine Statistics Authority | Quezon City **24.3**, Pasay **42** (2025, IQAir) (S17) [V] | Stations disagree widely; IQAir's 2025 national rise is partly new monitors |
| Kuala Lumpur | **28.27** | 2019 | 2 (n/a) | not stated | — | 2010: 21 |
| Singapore | **12** | 2025 | national network | data.gov.sg (official) (S18) [V] | — | 2023: 11; 2024: 12. WHO DB 2021: 12 |
| Yangon | **28** | 2021 | 1 (n/a) | Ministry of Health and Sports | — | 2018–2020: 20–22 |
| Vientiane | **25.77** | 2019 | 1 (44%) | US embassy (AirNow) | — | Single monitor, under half the year |

Quotes:

- (S16) WHO page: [V] "These measurements aim to represent an average for the city or town, rather than for individual monitoring stations." and [V] "Primary Sources: Official national and subnational datasets provided by countries upon request, official reports, and government websites."
- (S17) Eco-Business, 24 March 2026, reporting IQAir's 2025 World Air Quality Report:
  - [V] "Hanoi recorded its sixth consecutive year of rising air pollution, with an annual average of 45.9 µg/m³ in 2025."
  - [V] "Pasay (42 µg/m³, most polluted city), Quezon City (24.3 µg/m³, third most polluted city)"
  - [V] "concentrations climbing from 14 µg/m³ in 2024 to 19 µg/m³ in 2025". This is the Philippines nationally.
  - [V] "Indonesia remained the worst country for air pollution in the region, despite having shown improvements across several key cities including capital Jakarta."
- (S17) [V] "For the first time, every country in Southeast Asia met the WHO’s target for maintaining annual PM2.5 concentrations below 35 micrograms per cubic metre (µg/m³), said air pollution monitoring group IQAir." Note: 35 µg/m³ is WHO's *interim target 1*. The 2021 WHO *guideline* is 5 µg/m³, which is general knowledge and not saved here. A page should not call 35 "the WHO limit".
- (S18) data.gov.sg table, series [V] "Particulate Matter (PM2.5) (Annual Mean)": 2023 = 11, 2024 = 12, 2025 = 12. Units are µg/m³ per the dataset description [S].

**Cautions for the page.**
- Years differ, from 2017 to 2025.
- Several cities rest on **one monitor**, and some on under half a year.
- Bangkok has 12 monitors while Jakarta's WHO row has 1.
- The same network-size problem that Q2 covers makes this table uneven. Say so beside it.

### 3.5 Our air-asean result in context

**How others correct global models with local monitors.**

- **NASA, for GEOS-CF itself** (S3): [V] "Model skills can be improved significantly by applying a bias-correction to the surface model output using a machine-learning approach."
- **CAMS in Malaysia** (S2) [S]: the authors recommend bias correction before CAMS is used for local early warning.
- **CAMS in China and the US** (*Remote Sensing* 12:3813, 2020) [S]: raw forecasts had large, spatially varying biases, and a random-forest correction was applied.
- **ECMWF Code4Earth "aq-biascorrection"** (GitHub, esowc) [S]: ML bias correction of CAMS forecasts with OpenAQ stations.
- **ACAG** (S14) [V]: the same idea at annual scale. A physics-plus-satellite estimate is calibrated to ground monitors with a CNN.

**How others report uncertainty.**

| Source | Method | Tag |
|---|---|---|
| Himawari | A fixed expected-error envelope, ± (0.1 + 0.3 × AOD) | (S13) [V] |
| MAIAC | Regional error curves (RMSE and bias binned by AOD for each world region) | (S11) [V] |
| ACAG | Gridded uncertainty maps for its V5.GL product: "Annual and monthly mean PM 2.5 Uncertainty [ug/m 3 ] at 0.01° × 0.01°:" | (S14) [V] |
| Beijing preprint | Interval coverage at each horizon | (S9) [V] |

We did not find a Southeast Asian study that reports how often its uncertainty ranges contain the measured value at places held out of training.

**Where air-asean stands (Internal).**
- Trained only on Thai reference monitors, the simple correction cut GEOS-CF's daily PM2.5 error in **7 of 8** cities outside Thailand, with a median cut of **38%**.
- The boosted trees did not beat the simple correction (G-A2 fail).
- 80% ranges held about **50%** of days (G-A4 fail).
- On days above Thailand's 24 h standard (37.5 µg/m³), the estimate caught **30%**, against 92% for raw GEOS-CF. CSI was 0.27 for the corrected estimate and 0.43 for raw GEOS-CF.

These fit the literature in three ways:
1. Most of the gain is a level correction, which matches the published over-prediction of aerosols by GEOS-CF (S3).
2. Correction helps averages more than extremes, as the Malaysia CAMS finding shows (S2).
3. Interval coverage is rarely published, and where it is, coverage falls when conditions shift (S9).

What is unusual is testing the correction across borders and publishing the failed checks.

---

## 4. Data we could use

Licences marked "unverified" were not read from a saved copy in this pass.

| Dataset | Publisher | Coverage | Access | Licence / terms |
|---|---|---|---|---|
| ACAG satellite PM2.5 V6.GL.02.04 | Washington University (ACAG) | Global, 0.01° and 0.1°, annual + monthly, 1998–2023 | wustl.box.com links on the dataset page; also AWS Open Data (registry slug not found in this pass) | **CC BY 4.0** (S14) [V] |
| ACAG V5.GL.05.02 + uncertainty grids | Washington University | Global, 1998–2023 | Box | CC BY 4.0 (S14) [V] |
| GEOS-CF v1/v2 (replay, forecasts) | NASA GMAO | Global 0.25°, hourly, 2018– | NASA portals; Google Earth Engine catalogue (NASA/GEOS-CF/v1) [S]; already used by air-asean | NASA open data (unverified) |
| CAMS global forecasts; CAMS EAC4 reanalysis | ECMWF / Copernicus | Global; EAC4 from 2003 | Atmosphere Data Store; **needs an account**, so the owner must register | Copernicus licence (unverified) |
| MERRA-2 aerosol | NASA GES DISC | Global, ~0.5°, 1980– | Earthdata login (the owner has one) | NASA open data (unverified) |
| MAIAC MCD19A2 (1 km daily AOD) | NASA LP DAAC | Global, 2000– | Earthdata login | NASA open data (unverified) |
| Himawari-8/9 AHI AOD (10-min, L2/L3) | JAXA P-Tree | Asia-Pacific disk, 2015– | **Requires free JAXA registration** by the owner | JAXA terms (unverified) |
| WHO Ambient Air Quality Database v8 | WHO | City annual means, many years | Excel, 1.9 MB (S16) | WHO terms (unverified) |
| Singapore annual air-quality statistics | Singapore Government (data.gov.sg) | National, 2007–2025 | Open API (S18) | Singapore Open Data Licence (unverified) |
| US embassy monitors via AirNow | US Department of State / EPA | Jakarta, Hanoi, HCMC, Vientiane and others | AirNow; already ingested | US Government data (unverified). **Strip the 985 µg/m³ fault value** (Internal, air-asean) |
| OpenAQ | OpenAQ | Aggregator; Jakarta stations used in the air-quality case | API; already ingested | Per-provider licences (unverified) |
| Thai PCD reference monitors (Air4Thai) | Pollution Control Department, Thailand | 69+ stations | Already used by air-asean | Unverified |
| BMKG/DLH SILAM Urban forecasts | BMKG with DKI Jakarta | 44 kecamatan, 3 days | JAKI app only; **no open archive found** | n/a; BMKG terms forbid scraping |
| IQAir World Air Quality Report 2025 | IQAir (company) | City annual means incl. low-cost sensors | PDF; our downloader got HTTP 429 | Report terms (unverified) |

---

## 5. Open questions

1. **SILAM Urban skill.** Does BMKG or DLH publish verification for the July 2026 Jakarta forecast? Are past forecasts archived? A fixed-window study needs an archive to score them. Ask BMKG by letter, not by scraping.
2. **KLH (formerly KLHK).** Does ISPUNet or ispu.menlhk.go.id issue any forecast? Not checked on its own site.
3. **CAMS's own validation reports** (CAMS2_82 series). The 2026 report is over 50 MB and was not downloaded, so we do not know whether it scores PM2.5 anywhere in Southeast Asia. Check its contents page.
4. **Tan, Latif & Ashfold 2023 (Malaysia CAMS)** and **Martin et al. 2019**: full texts are blocked to curl (Cloudflare and Elsevier). The owner could save the PDFs by hand so the [S] figures can become [V].
5. **Model column for the ASEAN table.** Read ACAG V6.GL.02.04 annual 2023 at the nine city points. The 0.1° annual file's size needs checking first; stay under 50 MB. Set beside them the air-asean GEOS-CF replay means for the same window.
6. **Recent official values.** Get 2023–2025 values for Jakarta (KLH/DLH), Bangkok (PCD), Kuala Lumpur (DOE), Hanoi (MONRE) and Metro Manila (EMB). The WHO database stops at 2019–2021 for these cities. IQAir's 2025 city values for Jakarta and Bangkok were not obtained.
7. **Jakarta satellite checks.** Is there an AERONET sun-photometer in or near Jakarta with recent data? Without one, MAIAC and Himawari accuracy for Jakarta itself cannot be quoted.
8. **Low-cost sensor calibration in Jakarta.** No published co-location study was found. Ask the network operators whether one exists, and do not name individuals.
9. **Google's inputs in Jakarta.** Which stations feed Google's model there? Google's FAQ gives no list or error figures. Its validation method (leave-one-out) depends on the same sparse stations.
10. **Saved copies are in the session scratchpad** (see the register). If the [V] quotes are to be re-checked later, move them into the repo or the GCS archive before the scratchpad is cleared.

---

## Appendix — source register

Every saved file lives under the session scratchpad. Each [V] quote above can be checked against the file listed for its source (S-number). For PDFs, use `paper.raw.txt` (reading order); `paper.txt` is the `-layout` version.

| ID | Publisher, title, date | URL | Saved copy | Tag |
|---|---|---|---|---|
| S1 | Suara.com, "Warga Jakarta Kini Bisa Intip Prediksi Polusi 3 Hari ke Depan Lewat Aplikasi JAKI", 3 Jul 2026 | https://www.suara.com/news/2026/07/03/110414/warga-jakarta-kini-bisa-intip-prediksi-polusi-3-hari-ke-depan-lewat-aplikasi-jaki | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/news_suara_jaki/page.txt (HTML: page.html) | V |
| S2 | Tan, Latif & Ashfold, "Assessment of Malaysia-wide PM2.5 Forecasts from a Global Model", *Aerosol and Air Quality Research*, 2023, doi:10.4209/aaqr.220444 | https://aaqr.org/articles/aaqr-22-12-oa-0444.pdf | Metadata only: /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/crossref/aaqr220444.json (full text blocked, HTTP 403) | S |
| S3 | NASA NTRS record of Keller et al., "Description of the NASA GEOS Composition Forecast Modeling System GEOS-CF v1.0", *JAMES* 13(4), Apr 2021, doi:10.1029/2020MS002413 | https://ntrs.nasa.gov/citations/20210011082 | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/keller2021_geoscf/abstract.txt (from ntrs.json) | V |
| S4 | Google Maps Platform blog, "Introducing Air Quality Forecast to support healthier lifestyle choices", 24 Jun 2024 | https://mapsplatform.google.com/resources/blog/introducing-air-quality-forecast-to-support-healthier-lifestyle-choices/ | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/google_aq_blog/page.txt | V |
| S5 | Google for Developers, Air Quality API FAQ (accessed 27 Oct 2026) | https://developers.google.com/maps/documentation/air-quality/faq?hl=en | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/google_aq_faq/page.txt | V |
| S6 | IQAir, "Air quality forecast" (blog) and AirVisual API pages | https://shop-ca.iqair.com/blogs/news/air-quality-forecast ; https://www.iqair.com/air-pollution-data-api | none (connection failed / 404) | S |
| S7 | Safira, Kuswanto & Ahsan, "Improving the Forecast Accuracy of PM2.5 Using SETAR-Tree Method: Case Study in Jakarta, Indonesia", *Atmosphere* 16(1):23, 28 Dec 2024 | https://www.mdpi.com/2073-4433/16/1/23 | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/mdpi_jakarta_forecast/paper.raw.txt | V |
| S8 | IPB University repository, CNN-LSTM PM2.5 Jakarta | https://repository.ipb.ac.id/handle/123456789/176339 | none | S |
| S9 | Wang & Du, "Same-Hour Estimation and Multi-Horizon Forecasting of PM2.5 in Beijing…", arXiv:2607.07279v3, 25 Aug 2026 (preprint) | https://arxiv.org/pdf/2607.07279 | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/arxiv_beijing/paper.raw.txt | V |
| S10 | Punpukdee et al., "Estimation of hourly one square kilometer fine particulate matter concentration over Thailand using aerosol optical depth", *Front. Environ. Sci.* 11:1303152, 10 Jan 2024 | https://www.frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2023.1303152/pdf | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/frontiers_thai_himawari/paper.raw.txt | V |
| S11 | Lyapustin et al., "MODIS Collection 6 MAIAC algorithm", *Atmos. Meas. Tech.* 11:5741, 2018 | https://amt.copernicus.org/articles/11/5741/2018/amt-11-5741-2018.pdf | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/lyapustin2018_maiac/paper.raw.txt | V |
| S12 | Tsay et al., "From BASE-ASIA toward 7-SEAS: A satellite-surface perspective of boreal spring biomass-burning aerosols and clouds in Southeast Asia", *Atmospheric Environment* 78:20–34, 2013 (via NASA NTRS 20140010897) | https://ntrs.nasa.gov/api/citations/20140010897/downloads/20140010897.pdf | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/tsay2013_7seas/paper.raw.txt | V |
| S13 | Zhang, Xu & Zhang, "Assessment of Himawari-8 AHI Aerosol Optical Depth Over Land", *Remote Sensing* 11:1108, 9 May 2019 | https://www.mdpi.com/2072-4292/11/9/1108 | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/mdpi_himawari_aod/paper.raw.txt | V |
| S14 | Atmospheric Composition Analysis Group (WashU), "Surface PM2.5" dataset page (accessed 27 Oct 2026); refs van Donkelaar et al. 2021 *ES&T* doi:10.1021/acs.est.1c05309, Shen et al. 2024 *ACS ES&T Air* doi:10.1021/acsestair.3c00054 | https://sites.wustl.edu/acag/datasets/surface-pm2-5/ | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/acag_dataset/page.txt | V |
| S15 | Dejchanchaiwong et al., "Seasonal Field Calibration of Low-Cost PM2.5 Sensors in Different Locations with Different Sources in Thailand", *Atmosphere* 14:496, 2023 | https://www.mdpi.com/2073-4433/14/3/496 | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/mdpi_thai_lcs/paper.raw.txt | V |
| S16 | WHO, "WHO Ambient Air Quality Database (Update Jun 2026)", Excel v8, 30 Jun 2026 | https://www.who.int/publications/m/item/who-ambient-air-quality-database-(update-jun-2026) | Page: /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/who_aqdb/page.txt ; data: /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/who_aqdb/db_v8.xlsx ; city rows: /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/who_aqdb/asean_rows.csv | V |
| S17 | Eco-Business, "'Milestone' improvement in Southeast Asia's 2025 air quality, but still short of WHO limit", 24 Mar 2026 (reports IQAir's 2025 World Air Quality Report) | https://www.eco-business.com/news/milestone-improvement-in-southeast-asias-2025-air-quality-but-still-short-of-who-limit/ | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/news_ecobusiness_iqair2025/page.txt | V |
| S18 | data.gov.sg, air-quality annual statistics table (resource d_8f5fa022cbda68494fa70e788600505b) | https://data.gov.sg/datasets/d_8f5fa022cbda68494fa70e788600505b/view | /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/sg_datagov/d_8f5f.json | V |
| Internal | air-quality README E4–E5c; air-asean summary.json and stats.json | — | ~/Documents/MyWork/Demo/demo-lab/cases/air-quality/README.md ; ~/Documents/MyWork/Demo/demo-lab/cases/air-asean/web/src/data/summary.json ; ~/Documents/MyWork/Demo/demo-lab/cases/air-asean/web/public/data/stats.json | Internal |

**[S] sources mentioned without saved copies (search snippets, unverified):**
- Martin et al. 2019, *Atmos. Environ. X* 3:100040. Metadata saved at /tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/models/crossref/martin2019.json.
- Qin et al., MAIAC global validation by climate zone (*Atmospheric Environment*).
- van Donkelaar et al. 2016, *ES&T* (R² 0.81).
- Ali et al. 2022, CAMS and MERRA-2 over China (*Atmospheric Environment*).
- Navinya et al. 2020, MERRA-2 over India (*AAQR*).
- *Remote Sensing* 12:3813 (2020), CAMS calibration in China and the US.
- ECMWF Code4Earth `aq-biascorrection` (github.com/esowc/aq-biascorrection).
- EGUsphere-2026-2148 supplement.
- STDJ (Ho Chi Minh City sensors).
- TEEJ (MERRA-2 in Thailand).
