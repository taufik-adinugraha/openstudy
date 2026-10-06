# ASEAN Flood Early Warning and Prevention: data sources and how reliable they are

*Checked 6 October 2026. Eight checkers opened every official page and paper that day and matched each quote word for word against the raw page text, using curl with no logins. Where a publisher page had a bot check, they read the abstract through Crossref, OpenAlex or Semantic Scholar; the quote's source line says so. I re-checked 23 key quotes on the live pages: 22 matched, and the 23rd, a DesInventar error message, had gone because the server had recovered.*

*Every claim in the table carries a quote ID. The quotes behind the summary follow the table; all others are in the checker reports under the same ID (see the end). Bold opening phrases in the Reliability column are my judgement. "Checker's count" marks a number a checker computed from an official file.*

## What matters for the proposal

1. **The satellite fleet changed in 2025–26.** Sentinel-1A retired on 29 June 2026; radar now comes from Sentinel-1C and 1D [S1-1]. MODIS ends around August 2026 (Aqua) and January 2027 (Terra) [LAN-9]. S-NPP products stop on 1–2 November 2026 [VFM-17]. SSMIS, about a quarter of IMERG's microwave data [IMERG-29], was due to end around September 2026 [IMERG-30]. Landsat 7 was decommissioned in 2025 [LS-6].
2. **Core datasets are between versions.** IMERG V07 Final stops at September 2025, with V08 expected in fall 2026 [IMERG-10][IMERG-14]. CHIRPS v2 ends after December 2026 [CHIRPS-9]. GSMaP v7 stopped in 2026 [GSMaP-15]. GloFAS released a v5 reanalysis in July 2026 [GLOFAS-3]. WorldCover's successor is not fully operational until 2028 [WC-8b]. Models must be re-scored after each switch.
3. **Forecasts are now open.** ECMWF's real-time catalogue has been CC BY 4.0 since 1 October 2025, with a free 0.25° subset that includes the ensemble and AIFS [OD-1][OD-2]. The Copernicus data stores moved to CC BY on 2 July 2025 [C3S-19]. NOAA data "can be used as desired" [GFS-10].
4. **Heavy mountain rain is the weakest link.** No satellite product caught 100 mm/day rain well in northern Viet Nam [V-VNM-2]. IMERG's hourly correlation with Indonesian gauges is 0.03–0.28 [V-IDN-1]. NASA advises adjusting with regional gauges [IMERG-24], and gauge data are hard to get (section 11).
5. **GloFAS looks skilful mainly against itself.** "Skilful in over 93 %" of catchments is scored against its own reanalysis [GLOFAS-36][GLOFAS-37]. Over Myanmar its probabilities were "significantly overconfident" [GLOFAS-39]. Its v4 calibration used 250 gauges in all of Asia [GLOFAS-24]. Most Southeast Asian GRDC records end between 1988 and 2011 [GRDC-5].
6. **Radar flood maps are accurate where they look, but miss much of the region.** GFM excludes 71.1 % of Asia's land [GFM-35] and urban floods "by design" [GFM-36]. With one satellite in 2022–24 it detected 14 of 20 Asian flood events [GFM-34]. Where it maps, CSI reached 87.3 % in northern Thailand [GFM-26]. VIIRS flood maps need clear daytime skies [VFM-4].
7. **River condition can be seen from space, within limits.** Studies have mapped Mekong bank erosion [EA-3], Mekong sandbars [EB-1] and Saigon water hyacinth at 91 % accuracy [EC-1]. But Southeast Asia is among the cloudiest regions [CL-1]; the Chao Phraya had five Sentinel-2 images in July–December 2024 [CL-5]. Landsat cannot reliably measure width change on rivers under 90 m [GL-3]. No satellite study of narrowing on the Ciliwung or Citarum was found.
8. **Forest-loss layers need care.** Hansen "loss" is not deforestation [GFC-13]. RADD covers only insular Southeast Asia [RADD-2]. GLAD-L caught 15.4 % of disturbance in Sumatra [GLAD-10]. JRC TMF is 89.0 % accurate in Asia [TMF-9].
9. **Licences restrict some sources.** CC BY-NC: Global Flood Database [GFD-3], FABDEM (also share-alike) [FAB-6], MSWEP [MSWEP-5], part of the S2S archive [S2S-3]. MERIT Hydro: CC BY-NC or ODbL [MH-8]. EM-DAT: no derivative databases [EM-5]. GRDC: no redistribution [GRDC-1]. ASEAN Specialised Meteorological Centre outlooks need written permission to republish [ASMC-6]. Mekong River Commission datasets are priced [MRC-2].

## The table

| Source | What it gives | Resolution and latency | Period | Licence | Reliability, with the evidence |
|---|---|---|---|---|---|
| **1. Satellite rainfall** | | | | | |
| **NASA GPM IMERG Early and Late** (V07B; a V07/V08 "hybrid" in 2026) | Merged microwave–infrared rain. Early extrapolates (forward morphing only); Late also interpolates [IMERG-18]. Global, all of Southeast Asia [IMERG-21] | 0.1°, 30 min [IMERG-4]. About 4 h (Early) and 14 h (Late) [IMERG-20] | 1998 to present; Jan 1998–May 2000 may be inconsistent [IMERG-6][IMERG-7] | NASA open data; acknowledge the source [IMERG-16] | **Good at spotting rain days; poor at hourly amounts.** Singapore: daily POD 0.95, CSI 0.69; hourly r 0.41, FAR 0.57 [V-SGP-1]. Indonesia: hourly CC 0.03–0.28, worse at altitude [V-IDN-1]. Indonesian extremes: KGE 0–0.4, Late marginally best [V-IDN-2]. Kelantan: Early and Late underestimate streamflow by 27.6 % and 36.3 % [V-MYS-1]. Hybrid inputs may cause "discontinuities" [IMERG-11] |
| **IMERG Final** (V07B; V08 pending) | Satellite rain scaled to monthly GPCC gauge analyses [IMERG-2][IMERG-3] | 0.1°, 30 min; about 3.5–4 months after the month [IMERG-2][IMERG-20] | V07: Jan 1998 to Sep 2025, frozen [IMERG-10]. V08 "more likely" in fall 2026 [IMERG-14] | As above | **The best reference for training, after gauge checks.** Indonesia, monthly: bias +9.68 %, CC 0.78 [V-IDN-3]. Viet Nam basins: "the best performance overall, especially when simulating flood peaks" [V-VNM-3]. Thailand (1,779 gauges): among the top four products; skill falls above 800 m [V-THA-1]. Underestimates in mountains [IMERG-22]. Do not mix versions [IMERG-33] |
| **JAXA GSMaP_NOW and GSMaP_NRT** (v8; with Gauge versions) | Hourly rain. NOW pushes data received within 30 min another 30 min ahead [GSMaP-4]. Gauge_NRT corrects with past-30-day parameters (method documented for v6) [GSMaP-12]. 60°N–60°S [GSMaP-3] | 0.1°, hourly. NOW 0 h latency [GSMaP-3]; NRT about 4 h [GSMaP-7] | NOW from Mar 2017 [GSMaP-3]. NRT v8 back to 1998 [GSMaP-7] | Free, including commercial use; commercial users must notify JAXA in advance; registration [GSMaP-17][GSMaP-21] | **Fastest products; weakest in tests.** JAXA: NOW accuracy "tends to be worse" than NRT [GSMaP-5]. Philippine typhoon rain: NRT CC 0.63, the lowest of five products [V-PHL-1]. Myanmar: GSMaP lowest accuracy [V-MMR-1] |
| **GSMaP_MVK standard and GSMaP_Gauge** (v8) | All microwave data. The Gauge version is adjusted over land to NOAA's CPC daily gauges [GSMaP-9][GSMaP-11] | 0.1°, hourly; 3 days [GSMaP-9] | 1998 to present; v7 ended 31 May 2026 [GSMaP-9][GSMaP-15] | As above | **Gauge version strong where gauges report.** Philippines: Gauge CC 0.79, the best of five [V-PHL-1]. Kalimantan: MVK best daily RMSE, 14.31 mm/day [V-IDN-4]. Viet Nam: MVK daily r 0.23, the lowest of five [V-VNM-4] |
| **CHIRPS v2.0 and v3.0** (Climate Hazards Center, UCSB) | Land rain from infrared cold-cloud duration, climatology and stations. Daily values are disaggregated pentads (v3 uses ERA5 or IMERG Late); no daily station blending [CHIRPS-4][CHIRPS-23] | 0.05°. Preliminary 2 days after each pentad; final in the 3rd week of the next month [CHIRPS-2] | 1981 to present; v3 covers 60°N–60°S [CHIRPS-1]. v2 ends after Dec 2026 [CHIRPS-9] | Public domain; v3 also labelled CC BY 4.0 [CHIRPS-6][CHIRPS-11] | **Good for rainy-season onset at pentad scale; poor for storms.** Underestimates extremes [CHIRPS-21]. Lower Mekong: rain/no-rain right on 66.8 % of days [V-MEK-1]. Thailand: CHIRPS-Preliminary recommended [V-THA-1]. v3's best-gauged test regions lie outside Southeast Asia [CHIRPS-25]. Only 111 of 14,009 v3 stations in Aug 2026 were in Southeast Asia (checker's count) |
| **MSWEP V3** (GloH2O; considered, not recommended) | Machine-learning merge of gauges, satellites and models [MSWEP-3] | 0.1°, hourly; "less than 2 hours" [MSWEP-1] | 1979 to present [MSWEP-1] | CC BY-NC 4.0; by request [MSWEP-5] | **Not clearly better here.** Its lead over IMERG is the developer's own ranking, "(in prep)" [MSWEP-4]. In Viet Nam, IMERG Final ranked best [V-VNM-3] |
| **2. Rainfall forecasts** | | | | | |
| **ECMWF IFS ensemble (ENS)** (Cycle 50r1 since 12 May 2026) | 51 members [ENS-3]. Total precipitation and 24-h probabilities for at least 1 to 100 mm [OD-12][OD-13]. Global | About 9 km; open data at 0.25° [ENS-3][OD-5]. 15 days from 00 and 12 UTC [ENS-5]. 00 UTC data out by 07:40 UTC [ENS-10] | Re-forecasts: 20 years, 11 members [ENS-11][ENS-12]. The portal keeps 12 runs [OD-6] | CC BY 4.0 plus ECMWF terms; commercial use allowed [OD-2][OD-23]. Service charges outside the free subset [OD-3] | **Best global input; needs calibration for the tropics.** ECMWF scores precipitation only in the extratropics [ENS-16]. Mountain rain and rain shadows underestimated [ENS-22]; local extremes off by up to tenfold [ENS-23]. Raw tropical ensembles are often worse than climatology (Africa) [TRP-4]. Viet Nam: least skill in the north [TRP-8] |
| **ECMWF sub-seasonal ENS** | 101 members to day 46 [SUBS-2] | About 36 km; daily [SUBS-1][SUBS-2] | Re-forecasts: 20 years [ENS-11] | CC BY 4.0 catalogue [OD-1]; S2S copy 48 h late [S2S-1] | **Useful for weeks 1–3 and for onset.** MJO predicted 2–4 weeks ahead [SUB-1]. Maritime Continent rain correlation 0.6 in week 1, 0.2 or less by week 3 [SUB-6]. **Viet Nam onset dates: r 0.60–0.99 up to 40 days ahead; better than climatology to about 28–35 days** [ONS-1][ONS-2] |
| **ECMWF AIFS Single and AIFS ENS v2** (machine learning) | Deterministic and 51-member forecasts; total and convective precipitation [AIFS-6][OD-15] | About 31 km, 0.25°; 4 runs a day to 15 days [AIFS-5][AIFS-8]. No open-data delay [AIFS-21] | Single from Feb 2025, ENS from Jul 2025; v2 since 12 May 2026 [AIFS-1][AIFS-2][AIFS-3] | As ECMWF open data [OD-2] | **Good for timing rain belts, not flood peaks.** Precipitation about 10 % better than the physics model [AIFS-12]. Under-forecasts amounts above 10 mm [AIFS-14]. "Cannot and should not" represent local extremes [AIFS-15]. No tropical verification found |
| **NOAA GFS v16 and GEFS v12** | GFS deterministic; GEFS 31 members [GFS-1][GEFS-1] | GFS about 13 km, 4 runs a day to 16 days [GFS-1]. GEFS about 25 km; 35 days from 00 UTC [GEFS-1] | GEFS re-forecasts 1989–2019 [GEFS-2] | Open: "can be used as desired"; attribution requested [GFS-10] | **A second opinion.** GEFS rainfall gains were verified over the continental US only [GEFS-9]. No Southeast Asian validation found. GFS v17 (9 km) is proposed for Oct 2026 [GFS-4] |
| **NOAA AIGFS, AIGEFS and HGEFS** (machine learning) | Built on GraphCast; 31 and 62 members [AIG-2] | 0.25°, 6-hourly to 16 days [AIG-3] | Since 17 Dec 2025 [AIG-1] | NWS public domain [GFS-12] | **Unproven.** No precipitation verification found |
| **DWD ICON and ICON-EPS** | Global deterministic and ensemble forecasts [ICON-1] | About 13 km and 26 km; to 180 h [ICON-1][ICON-2] | Latest run only on the open server (checker's check) | CC BY 4.0 [ICON-5] | **An independent member for a consensus.** No Southeast Asian validation found |
| **ECMWF SEAS5** | 51 members, 7 months; SEAS6 still "TBA" [S5-1][S5-3] | About 36 km; 1° in C3S [S5-1][C3S-4]. Issued on the 5th [S5-7] | Hindcasts 1981–2016 [S5-6] | CC BY via the Climate Data Store [C3S-17] | **Useful in ENSO years and transition seasons; weak in the core monsoon.** Rain skill is "much noisier", even in the tropics [S5-8]. Mainland Southeast Asia: skill only in month 1, low in Jun–Aug [SEA-1]. The size of the 2025–26 El Niño was underestimated at first [S5-14] |
| **C3S multi-system seasonal** | 9 centres [C3S-2] | 1°; released on the 6th and 10th of the month [C3S-1][C3S-4] | Hindcasts from 1981 or 1993 [C3S-7][C3S-9] | CC BY; extra conditions for non-European centres [C3S-17][C3S-18] | **The honest seasonal baseline.** Indonesia: the wet season is "inherently unpredictable" [SEA-6]. **Onset predicted from July sea temperatures: anomaly correlation about 0.80** [ONS-3] |
| **ASEAN Specialised Meteorological Centre outlooks** | Qualitative tercile outlooks, multi-model [ASMC-2] | Monthly; updated 5 Oct 2026 [ASMC-1] | n/a | Not open: republishing needs written permission [ASMC-6] | **A benchmark, not an input.** Its own skill: "good" for below-normal rain in the southern Maritime Continent, "low to moderate elsewhere" [ASMC-3] |
| **3. River discharge and levels** | | | | | |
| **GloFAS forecasts** (Copernicus EMS; release v4.5, hydrology v4.0) | Daily river-flow ensemble and flood probabilities, plus sub-seasonal and seasonal anomaly forecasts. For "large trans-national river basins" [GLOFAS-13][GLOFAS-23] | 0.05° [GLOFAS-46]. 51 members [GLOFAS-6]. 15 days on the web, 30 in the data store [GLOFAS-10][GLOFAS-11]. The data store is "not ... time-critical" [GLOFAS-18] | Since Nov 2019; re-forecasts 1999–2023 [GLOFAS-16][GLOFAS-44] | Free reuse with attribution; "some data" restricted; not a flood warning [GLOFAS-20][GLOFAS-21][GLOFAS-22] | **The best open regional flow forecast, unverified against Southeast Asian gauges.** Skill is scored against its own reanalysis [GLOFAS-36][GLOFAS-37]. No real-time gauges for the global domain [GLOFAS-41]. Myanmar probabilities "significantly overconfident" [GLOFAS-39]. Only catchments of 250 km² or more [GLOFAS-12]. Seasonal skill is also self-scored [GLOFAS-38] |
| **GloFAS reanalysis v4 and v5** | Daily river flow, soil wetness and runoff from LISFLOOD, driven by ERA5 [GLOFAS-14] | 0.05°; daily updates, about 4 days behind (checker's check) [GLOFAS-14][GLOFAS-44] | v4 1979 to now; v5 1980–2025, released Jul 2026 [GLOFAS-3][GLOFAS-28] | As above | **Good on large rivers; weak in small, dammed and delta rivers.** v4: median KGE′ 0.70 [GLOFAS-25], with 250 gauges in Asia [GLOFAS-24]. v5: 1,314 gauges in Asia, median KGE′ 0.716 [GLOFAS-26][GLOFAS-27]. Worst in regulated rivers [GLOFAS-25]. No channel splits; unstable on low slopes [GLOFAS-28]. Upper Citarum mean flow about 68 % too high (checker's calculation) [GLOFAS-40] |
| **GRDC Global Runoff Database** | Checked river discharge from national services. Last year of data by country: Thailand 2021 (127 stations), Philippines 1988, Malaysia 2011, Lao PDR 1994, Viet Nam 1994, Indonesia 2010, Cambodia 1994, Myanmar 2023 [GRDC-5]. Jun 2026: 235 Thai stations, data to 2025 [GRDC-4] | Gauges; years behind | 1924–2025 | Free; identified access; no commercial use; no redistribution [GRDC-1][GRDC-2] | **The calibration reference, but old outside Thailand.** Its open subset holds no Asian data [GRDC-6] |
| **SWOT river product (RiverSP, Version D) and SWORD** | Water-surface height, slope, width and area per reach (about 10 km) and node (200 m) [SWOT-8]. SWORD covers rivers 30 m wide or more [SWORD-1] | 21-day repeat; about 11-day average revisit at low latitudes [SWOT-5]. Products "typically less than 5 days" [SWOT-9] | From 30 Mar 2023 [SWOT-11] | NASA open [SWOT-15]. SWORD CC BY 4.0 [SWORD-L] | **Good on big rivers; poor in tidal city channels.** Designed for rivers wider than 100 m [SWOT-1]; height within 10 cm over 1 km² [SWOT-2]. India, 419 gauges: 18 cm error on rivers over 100 m [SVAL-3]. Saigon: RMSE 0.26 m, errors up to 7.99 m [SVAL-4]. Over-detects water near cities [SWOT-13] |
| **SWOT discharge (L4, v3)** | Discharge per overpass from six algorithms plus a consensus [SOS-1] | One-off release, Jan 2026 [SOS-2] | Mar 2023 to May 2025 (catalogue, checker's check) | NASA open [SWOT-15] | **Experimental.** 65 gauged reaches: median r 0.73, median bias 50 % [SVAL-1]. South America: median KGE 0.43 [SVAL-2]. No Southeast Asian test with real data [SVAL-8] |
| **Satellite altimetry: DAHITI, Copernicus Land River Water Level, Hydroweb.next** | Water levels at virtual stations: DAHITI 30,252 series [ALT-3]; Copernicus Land 22,829 stations [ALT-7] | DAHITI real-time series 1–2 days late [ALT-1]. Copernicus Land "within 3 days" [ALT-5] | Copernicus Land from 2002 [ALT-5]; Hydroweb 1992–2023 [ALT-9] | DAHITI non-commercial [ALT-2]. Copernicus Land full, open and free [ALT-6]. Hydroweb needs a Theia account [ALT-9] | **A useful check where no gauge reports.** "Few decimeters for small rivers" [ALT-1]; precision 10–25 cm [ALT-7]. Indonesian rivers: RMSE 0.21–0.69 m [ALT-10]. Mekong: r 0.89–0.98 [ALT-11] |
| **4. Flood extent** | | | | | |
| **Copernicus Global Flood Monitoring (GFM)** | A flood map for every Sentinel-1 scene, from three algorithms [GFM-1]. Global | 20 m [GFM-7]. Within 8 h, "typically ... within five hours" [GFM-8][GFM-33] | Since 1 Jan 2015 [GFM-10] | Free, full and open; credit required; not an early warning [GFM-20] | **Accurate where it maps, blind elsewhere.** Northern Thailand: CSI 87.3 %, omission 2.5 % [GFM-26], but the reference came from the same scenes and masked pixels were not scored [GFM-29]. Asia 2022–24: 14 of 20 events detected [GFM-34]. Misses floods in towns and dense vegetation, and in wind and heavy rain [GFM-13][GFM-36]. Short floods fall between passes [GFM-41]. Flooded vegetation underestimated [GFM-43] |
| **GFM masks** (reference water, exclusion, flags, likelihood) | Permanent and monthly seasonal water [GFM-3]. The exclusion mask marks areas radar cannot read [GFM-4] | 20 m; masks updated yearly [GFM-3] | Reference years given both as 2017–2021 and 2018–2022 [GFM-2][GFM-3] | As GFM | **Decides what Southeast Asia gets.** Excludes 71.1 % of Asia's land [GFM-35]. Northern Thailand permanent water: CSI 38.9 % [GFM-27] |
| **Sentinel-1** (C-band radar) | Day and night, through cloud. 1C and 1D have flown 180° apart since 1A retired [S1-1][S1-2] | 5 × 20 m (IW mode) [S1-13]. 12-day repeat per satellite, 6 days with two [S1-10]. Mostly 12-day over Southeast Asia on the Jul 2025 map [S1-20] | From Apr 2014 [S1-4]. 1D operational 1 May 2026 [S1-3] | Free, full and open [S1-18] | **Assume a 6–12-day revisit.** With two satellites, most land outside priority regions was seen every 6–12 days [GFM-46]. "3 days at the equator" is only potential coverage [S1-11] |
| **NOAA VIIRS flood maps** (and the GMU/SSEC Himawari demonstration) | Floodwater fraction. Global near-real-time granules; daily and 5-day composites [VFM-1]. Himawari daily composites [VFM-16] | 375 m [VFM-15]; 3 h after the overpass [VFM-3]. Himawari about 2 h [VFM-16] | From Jul 2022; S-NPP input ends Nov 2026 [VFM-15][VFM-17] | Free downloads, no warranty [VFM-15] | **Daily, but blind under cloud.** Daytime, clear sky only [VFM-4][VFM-5]. Cloud shadow is the main error [VFM-6]. Rice paddies not separated [VFM-8]. Fails under rain cloud [VFM-9]. No Southeast Asian validation |
| **Global Flood Database** (Tellman et al. 2021) | 913 large floods [GFD-1]; 155 involve an ASEAN country (checker's count) | 250 m; static [GFD-2] | 2000–2018 [GFD-2] | CC BY-NC 4.0 [GFD-3] | **A training archive with large gaps.** Checked on 123 events [GFD-5]. Unmapped: 495 floods for cloud, 300 too fast, 44 in forest or towns [GFD-9] |
| **NASA LANCE flood products** (MODIS; VIIRS since Apr 2025) | Daily flood maps [LAN-1] | About 250 m; within 3 h [LAN-1][LAN-2] | MODIS archive 2003–2025 [LAN-7] | Free; Earthdata login [LAN-10] | **MODIS ending; VIIRS not yet evaluated.** Aqua and Terra end in 2026–27 [LAN-9]. Flash floods "usually not detected" [LAN-5]. VIIRS expected to be "somewhat lower quality" [LAN-8] |
| **NASA OPERA surface water** (DSWx-HLS, DSWx-S1) | Water extent, not flood versus normal water [OPE-1][OPE-2] | 30 m. The radar version maps water bodies over 3 ha and 200 m wide [OPE-2] | From Apr 2023 (HLS) and Sep 2024 (S1) [OPE-1][OPE-2] | NASA open (not separately quoted) | **Extra water layers.** Accuracy not verified |
| **Copernicus EMS rapid mapping, Sentinel Asia, UNOSAT** | Event maps on request, e.g. Bangkok, 26 Sep 2026 [SA-1] | "within hours or days" [CEMS-1] | Per event | Free; activation through authorised users [CEMS-1][CEMS-2] | **Event checks, not monitoring.** Water may drain before the first image [CEMS-3] |
| **5. River channel and condition** | | | | | |
| **Sentinel-2** | 13 optical bands; analysis-ready L2A [S2-1][S2-18]. All land [S2-13] | 10, 20 and 60 m [S2-1]. Revisit 5 days [S2-2]; extra Sentinel-2A passes until 31 Dec 2026 [S2-7] | From Jun 2015 [S2-22] | Free, full and open [S2-24] | **The main channel sensor when skies clear.** Southeast Asia is among the cloudiest regions [CL-1]. The Chao Phraya had five images in Jul–Dec 2024 [CL-5]. Bank lines within 4.12–6.00 m [EA-2] |
| **Landsat 4–9** (Collection 2) | Optical images; surface reflectance since 1982 [LS-10] | 30 m; 8-day revisit with Landsat 8 and 9 [LS-4][LS-5] | 1982 to present; Landsat 7 retired 2025 [LS-6] | "No restrictions" [LS-15] | **The 40-year record of channel change.** Landsat 7 images lose about 22 % after 2003 [LS-8]. Width change cannot be measured reliably below 90 m [GL-3] |
| **JRC Global Surface Water v1.5** | Water occurrence, change, seasonality and history [GSW-10] | 30 m [GSW-16]. 1984–2024 data released in 2026 [GSW-1] | Mar 1984 to Dec 2024 [GSW-10] | Free, "without restriction of use" [GSW-2] | **Reliable for open water, with wet-season gaps.** Under 1 % false water and under 5 % missed [GSW-13], validated for 1984–2015 [GSW-9]. Fewer clear views in the wet season [GSW-11]. Open water only [GSW-15] |
| **River width datasets: GRWL, GLOW, RivWidthCloud** | GRWL: widths at mean annual flow, rivers 30 m wide or more [GR-4][GR-5]. GLOW: 1.2 billion widths [GL-1]. RivWidthCloud: a width tool [RWC-1] | 30 m. GRWL and GLOW are static [GR-3][GL-8] | GLOW 1984–2020 [GL-1] | GRWL and GLOW CC BY 4.0 [GR-3][GL-8]; RivWidthCloud MIT [RWC-5] | **Baselines and trends, not monitors.** The GRWL mask is "not explicitly validated" [GR-2]. 37 % of segments changed width [GL-2]. GLOW's classifier was not validated in the humid tropics [GL-6]. RivWidthCloud RMSE 99 m [RWC-2] |
| **Evidence: bank erosion and narrowing** | Mekong banks in Cambodia from Landsat and Sentinel-2 [EA-1]. Global bank erosion [EA-6] | Bank-line RMSE 4–6 m [EA-2] | 1990–2021 | Papers | **Demonstrated.** Mekong banks eroded over 1 km in 30 years [EA-3]. Global erosion: 42 % normalised error against 25 independent estimates [EA-6]. No Ciliwung or Citarum narrowing study found |
| **Evidence: sandbars** | Mekong sandbar area and volume from Sentinel-2 [EB-1]. Sand-mining barges seen by radar [EB-3] | 10 m; sub-pixel methods [EB-2] | 2018–2022 | Papers | **Demonstrated on the Mekong.** Sandbar area fell 9.62 % in one reach in 2018–19 [EB-1]. Sub-pixel error 10–20 % [EB-2] |
| **Evidence: water hyacinth** | Saigon and Chao Phraya mapping with Sentinel-2 [EC-1][EC-2] | 10 m [EC-2] | 2018–2025 | Papers | **Demonstrated, but biased by patch size and cloud.** Saigon accuracy 91 % [EC-1]. On the Chao Phraya, cameras saw 1.3–7 times the satellite cover upstream; cloud is a "serious limitation" [EC-2]. Confused with other floating plants [EC-3] |
| **Evidence: encroachment** | Settlement growth into flood zones [ED-1]. Ciliwung corridor green loss from Landsat, 1990–2020 [ED-3] | 30 m | 1985–2020 | Papers | **Trends yes, single houses no.** East Asian high-hazard settlements grew 60 % faster [ED-1] |
| **6. Forest loss and land cover** | | | | | |
| **Hansen/UMD Global Forest Change v1.13** (with WRI drivers) | Yearly tree-cover loss [GFC-3]. "Loss" is not deforestation [GFC-13]. The drivers layer gives the cause per 1 km cell [GFC-38] | 30 m [GFC-2]; yearly | 2001–2025 [GFC-1] | CC BY 4.0 [GFC-5][GFC-39] | **Where trees went, not why.** Commission 13 %, omission 12 % (2000–12) [GFC-14]. No accuracy check after 2012 [GFC-23]. Years before 2011 inconsistent [GFC-9]. Sumatra: producer's accuracy 54.3 % [GFC-29b]. Drivers in Southeast Asia: 82.8 % accurate [GFC-27] |
| **GLAD-L alerts** (GLAD-S2 covers the Amazon only) | Near-real-time loss alerts, 30°N–30°S [GLAD-1] | 30 m; daily updates, 8-day revisit [GLAD-5]. Cloud can delay alerts by weeks [GLAD-7] | From 1 Jan 2021 [GLAD-4] | CC BY 4.0 [GLAD-5b] | **Misses most loss under cloud.** Sumatra: producer's accuracy 15.4 % [GLAD-10]. Flags oil-palm replanting as loss [GLAD-12]. GLAD-S2 has no Southeast Asian coverage [GLAD-11] |
| **RADD radar alerts** (Wageningen University) | Sentinel-1 alerts in primary humid tropical forest, insular Southeast Asia [RADD-1][RADD-2] | 10 m; 0.1 ha minimum [RADD-3]. Weekly [RADD-7b] | From Jan 2020 [RADD-7] | CC BY 4.0 [RADD-6] | **Best through cloud, but validated only in Africa.** Congo: user's accuracy 97.6 %, producer's 95.0 % [RADD-8]. Sumatra (same method): producer's 63.3 % [RADD-11]. Misses loss on wet peat; false alarms on steep slopes [RADD-12] |
| **Integrated alerts and DIST-ALERT** (Global Forest Watch, now Global Nature Watch) | GLAD, RADD and DIST-ALERT merged [GNW-3][GNW-1]. DIST-ALERT covers all vegetation [DIST-13] | 10 m daily (merged); 30 m (DIST) [INT-2][DIST-9]. DIST mean lag 9.9 days [DIST-10] | DIST since 2023 [DIST-2] | CC BY 4.0 [INT-1] | **Convenient; untested here.** Confirmation by several systems "effectively eliminated false detections" [GNW-5], in 10 Amazon sites only [GNW-7]. DIST: 94.2 % user's accuracy worldwide [DIST-4]; cloud lengthens the lag [DIST-5] |
| **JRC Tropical Moist Forests** | Deforestation versus degradation, and regrowth [TMF-2]. Closed humid forest only [TMF-10] | 30 m; yearly [TMF-2][TMF-5] | 1990–2025 [TMF-1] | Free, "without restriction of use" [TMF-7] | **The best long record of catchment forest change.** Accuracy 91.4 % [TMF-8]; Asia 89.0 % [TMF-9]. New versions revise history [TMF-15] |
| **ESA WorldCover** (successor: Copernicus LCFM) | 11 land-cover classes [WC-7] | 10 m [WC-1]. Ended; LCFM fully operational by 2028 [WC-8b] | 2020 and 2021 [WC-2] | CC BY 4.0 [WC-3] | **A good base map, weak on wetlands.** Accuracy 76.7 % (2021) [WC-5]; Asia 82.1 % [WC-5b]. Asian herbaceous wetland: producer's accuracy 12.9 % [WC-11c] |
| **Dynamic World** (Google/WRI) | Land cover per image, 9 classes including flooded vegetation [DW-1] | 10 m; only scenes up to 35 % cloud [DW-2] | Jun 2015 to present [DW-1] | CC BY 4.0 [DW-4] | **Fast but rough.** 73.8 % agreement with experts [DW-5]. Weaker for flooded vegetation [DW-6] |
| **MapBiomas Indonesia** (Collection 4.1) | Indonesia only; 13 classes including oil palm [MBI-4b] | 30 m [MBI-2] | 1990–2024 [MBI-4b] | CC BY-SA [MBI-3], but the FAQ says non-commercial [MBI-3b] | **No accuracy for current collections** [MBI-4b] |
| **Plantation maps: Nusantara Atlas and Descals et al. (2021)** | Oil palm and pulpwood in Indonesia, Malaysian Borneo and Brunei [NA-1]. Global oil palm, 2019 [OP-1] | Yearly [NA-6]; 10 m, single year [OP-1] | 2001 to present; 2019 | Nusantara Atlas by subscription [NA-3]; Descals CC BY 4.0 [OP-4] | **Accurate for industrial plantations.** Atlas 95.6 % [NA-4]. Smallholder oil palm: user's accuracy 76.56 % [OP-2] |
| **7. Terrain and river networks** | | | | | |
| **Copernicus DEM GLO-30 and GLO-90** | A surface model that includes buildings and trees [GLO30-1] | 30 m and 90 m [GLO30-4]; static | 2011–2015 [GLO30-2] | Free, worldwide; © notice required [GLO30-12][GLO30-14][GLO30-15] | **Not ground level under trees or in towns.** Spec: LE90 under 4 m [GLO30-5], checked only on flat, open points [GLO30-26]. Forest error 5.15 m [FAB-3] |
| **FABDEM V1-2** | GLO-30 with trees and buildings removed [FAB-4] | 30 m; static [FAB-10] | 2011–2015 surface | CC BY-NC-SA 4.0 [FAB-6] | **The best open bare-earth model, still metres off.** Forest error 5.15 → 2.88 m [FAB-3]. Philippines: RMSE 4.74 m [FAB-16]; best below 100 m elevation and on slopes under 2° [FAB-17] |
| **MERIT Hydro v1.0.1** | Flow direction, upstream area, river width, height above nearest drainage [MH-1] | About 90 m [MH-2]; static | 2019 release [MH-7] | CC BY-NC 4.0 or ODbL [MH-8][MH-9] | **A good network with no channel splits** [MH-12]. Drainage area within 5 % at 90 % of gauges [MH-5] |
| **HydroSHEDS v1 (HydroRIVERS, HydroBASINS) and v2** | Flow grids, rivers and nested basins [HS-1][HS-4][HS-7]. v2 at 30 m [HS-14] | 3″ to 6′ grids [HS-2]; static | SRTM, 2000 [HS-15] | v1 free including commercial use, custom licence [HS-3][HS-22]. v2 CC BY 4.0 [HS-13] | **The standard framework, on 2000 terrain.** No global quality check [HS-16]. Errors in vegetated floodplains and deltas [HS-17][HS-20]. v2 covers the Americas only [HS-11] |
| **8. Soil moisture** | | | | | |
| **NASA SMAP** (L3 36 and 9 km; L4 9 km) | Surface moisture (L3); surface and root zone from a model (L4) [SMAP-2][SMAP-7] | L3 daily, about 1.2 days late [SMAP-12]. L4 3-hourly, about 2.7 days late [SMAP-9][SMAP-14] | Mar 2015 to present [SMAP-3] | Free Earthdata login; citation required [SMAP-4][SMAP-5] | **Weak under rainforest.** The accuracy target excludes vegetation above 5 kg/m², mountains and towns [SMAP-25]. Higher uncertainty over Southeast Asian rainforest [SMAP-34]. L4 root zone 0.027 m³/m³ at core sites [SMAP-29]. Geolocation error May–Jul 2026 [SMAP-1] |
| **ERA5-Land** | Soil moisture in 4 layers, runoff, ERA5 rain [E5L-2][E5L-7] | 0.1°, hourly; about 5 days behind [E5L-1][E5L-11] | 1950 to present [E5L-3] | CC BY 4.0 [E5L-9][E5L-10] | **A long, consistent background with tropical rain bias.** No rain correction [E5L-16]. "Large precipitation biases, especially in tropical regions" [E5L-17] |
| **ASCAT soil moisture** (EUMETSAT H SAF) | Wetness of the top 5 cm [ASC-3] | 6.25 and 12.5 km [ASC-8][ASC-17] | Record 2007–2024 [ASC-18] | CC BY 4.0 [ASC-1] | **Not usable under tropical forest.** "Inaccurate or impossible" under dense forest [ASC-12][ASC-13]. Met its target at 46.3 % of tested locations [ASC-16] |
| **C3S satellite soil moisture and ESA CCI** | Surface moisture, 2–5 cm; root zone [C3SSM-5][C3SSM-11] | 0.25°, daily; about 10–15 days late [C3SSM-1][C3SSM-3][C3SSM-4] | From 1978 [C3SSM-2] | CC BY 4.0 [E5L-9]; CCI free for any purpose [CCI-6] | **A long record with gaps under forest.** Correlation 0.4 to above 0.8 [C3SSM-12], but equatorial regions were not tested [C3SSM-14]. Dense vegetation left empty [C3SSM-6] |
| **9. People and assets exposed** | | | | | |
| **WorldPop** (Global2 R2025A; Global1 archived) | Population by age and sex, all of ASEAN [WP-1] | 100 m and 1 km, yearly; an "alpha" release [WP-2][WP-3] | 2015–2030 (Global1 2000–2020) [WP-1][WP-4] | CC BY 4.0 [WP-7] | **Good totals, uneven detail, no published accuracy.** Accuracy varies by country [WP-8]. Projection inputs "bring substantial uncertainties" [WP-9]. Thailand, Lao PDR and Myanmar use projections [WP-13]. Older maps overstate rural flood exposure [WP-21] |
| **GHS-POP R2023A** (JRC) | Residential population [GH-1] | 100 m and 1 km; 5-year steps [GH-1] | 1975–2030 [GH-9] | CC BY 4.0 [GH-7] | **Consistent over time; untested here.** 83 % allocation accuracy [GH-13], tested in no Southeast Asian country [GH-14]. Night-time population only [GH-16] |
| **GHS-BUILT and GHS-SMOD R2023A** | Built-up surface, volume and height; degree of urbanisation [GH-2][GH-4][GH-5] | 10 m (2018) and 100 m [GH-2] | 1975–2030 [GH-2] | CC BY 4.0 [GH-7] | **An accurate built-up map for Southeast Asia.** South-Eastern Asia: 94.8 % accuracy [GH-10]. Cannot show flood destruction [GH-16] |
| **Google Open Buildings v3 and 2.5D Temporal** | 1.8 billion outlines [GO-1], not Myanmar [GO-3]. Yearly building presence and height [GT-1] | Polygons; temporal about 4 m [GT-2] | 2023 snapshot; 2016–2023 [GO-2][GT-1] | CC BY 4.0 or ODbL [GO-4] | **Good coverage; use the confidence score.** Omission and commission errors [GO-5]. Heights checked only in North America, Europe and Japan [GT-2] |
| **Microsoft Global ML Building Footprints** | 1.4 billion outlines [MS-1], including Myanmar (checker's tile count) | Refreshed Aug 2026 [MS-6] | Imagery 2014–2024 [MS-1] | CDLA Permissive 2.0 since Mar 2026 [MS-1][MS-2] | **Fills gaps.** Philippines–Indonesia–Malaysia: precision 88.64 %, recall 77.53 % [MS-4] |
| **10. Flood impacts for validation** | | | | | |
| **EM-DAT** (CRED) | Disasters with 10 deaths, 100 affected, or an appeal [EM-1]. 631 ASEAN floods 2000–2025 (checker's count) | Country level only [EM-7]; weekly [EM-3] | 1900 on; pre-2000 not for trends [EM-9] | Non-commercial, after registration; no derivative databases [EM-4][EM-5] | **Large events, by country.** Small events missing; losses under-reported [EM-9]. Damage missing for 41.5 % of events [EM-11] |
| **DIBI** (BNPB, Indonesia) | Over 50,000 events since 1815 [DI-1]; low thresholds, e.g. 1 death [DI-2] | District level [DI-7]; final around February [DI-3] | Official from 2008 [DI-4] | Not stated; CSV/Excel export [DI-6] | **The best sub-national record in ASEAN, still incomplete.** Q1 2025: 409 of 1,223 events unreported before checks [DI-5] |
| **Other national records: Viet Nam VDDMA, Philippines DROMIC** | Yearly damage tables [VN-1]; situation reports [PHL-1] | National PDFs; per incident | 2012–2025; 2014–2026 [VN-1][PHL-1] | Not stated | **Not assessed.** The Philippine disaster council's site blocked scripted access [PHL-2] |
| **DesInventar Sendai** (UNDRR) | Losses per event, municipal level [DE-5]. Cambodia, Indonesia, Lao PDR, Myanmar, Timor-Leste and Viet Nam [DE-LIVE] | Irregular updates | Mostly ends 2016–2020 [DE-LIVE] | Data licence not stated [DE-7] | **Records small events, but ageing.** Agencies skip small disasters [DE-6]. Being replaced [DE-4]. Server errors earlier on 6 Oct [DE-2] |
| **ADINet** (AHA Centre) | ASEAN event reports [AD-1]; 6,529 floods [AD-3] | Per event | 2012 on [AD-2] | "© AHA Centre" [AD-4] | **A useful list; no export found** |
| **11. National rain and river gauges** | | | | | |
| **Mekong River Commission Data Portal** | Lower Mekong hydro-meteorological datasets [MRC-1] | Not verified | Not verified | Priced datasets; non-commercial licence [MRC-2][MRC-3] | **Official, but paid** |
| **BMKG Data Online** (Indonesia) | Climate station data, including rain | Online: monthly values, 2 stations, last 2 years [BMKG-1][BMKG-2] | Last 2 years [BMKG-3] | Fees; free for students [BMKG-5][BMKG-6] | **Needs a formal agreement** |
| **ThaiWater** (Thailand) and **Public Infobanjir** (Malaysia) | Real-time water levels: 806 Thai stations [TH-1]; Malaysian levels with data export [MY-1] | Real time [TH-1][MY-1] | Not checked | No Thai licence found; Malaysia "All Rights Reserved" [MY-1] | **Open to view; permission needed to reuse** |
| **SACA&D station series** (BMKG) | Daily station series across Southeast Asia [SACAD-1] | Stations | To Dec 2025 [SACAD-2] | Partly free, non-commercial [SACAD-1] | **An independent check for satellite rain** |

## Quotes

*These are the quotes behind the summary, grouped by the page they come from. All pages were opened on 6 October 2026. "…" marks an omission, and "(excerpt)" marks a shortened quote. Notes in parentheses describe a quote; they are not part of it. Every other ID in the table is quoted in the checker reports (see "Where the other quotes are" at the end).*


### 1. Satellite rainfall


**IMERG V08 Transition Schedule (28 Apr 2026), https://gpm.nasa.gov/data/news/imerg-v08-transition-schedule**

- [IMERG-10] "For the Final Run, the V07 record ends in September 2025 because the parent products feeding into the IMERG algorithm (CORRA and GPROF) are being upgraded to V08."

**Update to the IMERG V08 Transition Schedule, Aug. 2026 (6 Aug 2026), https://gpm.nasa.gov/data/news/update-imerg-v08-transition-schedule-aug-2026**

- [IMERG-14] "it seems more likely that IMERG V08 Final Run will be released in the fall of 2026" (excerpt)

**FAQ for IMERG V07 Applications Users (24 Feb 2025), https://gpm.nasa.gov/sites/default/files/2025-02/FAQ%20for%20IMERG%20V07%20Applications%20Users_202502.pdf**

- [IMERG-24] "Users should consider a “fine-tune” bias adjustment with regional gauges if possible."

**Huffman et al., Impacts of the Transition from DMSP SSMIS to WSF-M MWI on IMERG (8 Aug 2025), https://gpm.nasa.gov/sites/default/files/2025-08/SSMIS-MWI_transition.pdf**

- [IMERG-29] "SSMIS provides roughly 25% of the available PMW data in IMERG" … "the complete loss of SSMIS resulting in a drop in skill roughly equivalent to the loss of backward propagation" (excerpt)

**GPM news, SSMIS Data Collection to Continue into 2026 (30 Jul 2025), https://gpm.nasa.gov/data/news/ssmis-data-collection-continue-2026**

- [IMERG-30] "until the program formally ends (currently planned for September 2026)" (excerpt)

**JAXA EORC GPM site, What's New (16 Jun 2026, updated 29 Jul), https://www.eorc.jaxa.jp/GPM/en/index.html**

- [GSMaP-15] "algorithm version 7 (v7), which have been provided via the FTP site, were terminated on May 31, 2026." … "updates for the v7 near-real-time products were terminated on Jun 29, 2026." (excerpt)

**CHC, CHIRPS (v2) page, https://www.chc.ucsb.edu/data/chirps**

- [CHIRPS-9] "Production of CHIRPS v2 will end after December 2026." (excerpt)

**Ramadhan et al. (2022), Remote Sensing 14(5) 1172, https://doi.org/10.3390/rs14051172 (abstract via Crossref)**

- [V-IDN-1] "For the daily assessment, the CC value was in the range of 0.39 to 0.44" … "For hourly data, IMERG’s performance was still poor with CC around 0.03–0.28." … "The CC value decreased with higher altitude" (excerpt)

**Noi et al. (2026), northern Viet Nam, https://doi.org/10.3390/w18151922 (abstract via Crossref)**

- [V-VNM-2] "At the 100 mm/day threshold, the probability of detection ranged from 0.024 to 0.276, whereas the false alarm ratio ranged from 0.781 to 0.916." (excerpt)

**GloH2O, MSWEP page, https://www.gloh2o.org/mswep/**

- [MSWEP-5] "MSWEP is released under the CC BY-NC 4.0 license" (excerpt)

### 2. Rainfall forecasts


**Open Data Roadmap, https://www.ecmwf.int/node/29013**

- [OD-1] "ECMWF achieved a fully open data status on 01 October 2025. All products in the ECMWF Real-time Catalogue are now under a CC-BY-4.0 licence with no Information Cost." (excerpt)

**Open data, https://www.ecmwf.int/en/forecasts/datasets/open-data**

- [OD-2] "A subset of ECMWF real-time forecast data from the IFS and AIFS models is made available to the public free of charge. Their use is governed by the Creative Commons CC-BY-4.0 licence and the ECMWF Terms of Use."

**NOAA Global Forecast System (GFS), Registry of Open Data on AWS, https://registry.opendata.aws/noaa-gfs-bdp-pds/**

- [GFS-10] "NOAA data disseminated through NODD are open to the public and can be used as desired." … "NOAA requests attribution for the use or dissemination of unaltered NOAA data." (excerpt)

**CC-BY licence to replace Licence to use Copernicus Products on 02 July 2025 (ECMWF Forum), https://forum.ecmwf.int/t/cc-by-licence-to-replace-licence-to-use-copernicus-products-on-02-july-2025/13464**

- [C3S-19] "on Wednesday 2nd July 2025, the License to use Copernicus Products in the Climate Data Store (CDS), Atmosphere Data Store (ADS) and the CEMS Early Warning Data Store (EWDS) will be replaced with the Creative Commons Attribution License (CC-BY)." (excerpt)

**S2S licence (rev. 5), https://cds.climate.copernicus.eu/licences/s2s-licence**

- [S2S-3] "BoM, CMA, CNR-ISAC, CNRM, CPTEC, IAP-CAS, JMA data from S2S dataset are published under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)" (excerpt)

**ASMC Terms of Use, https://asmc.asean.org/terms-of-use/**

- [ASMC-6] "shall not be reproduced, republished, uploaded, posted, transmitted or otherwise distributed in any way, without the prior written permission of MSS." (excerpt)

### 3. River discharge and levels


**Copernicus GloFAS news, The new Copernicus GloFAS v5.0 hydrological reanalysis has been released (text read from the site's feed, https://global-flood.emergency.copernicus.eu/api/news/?page=1), https://global-flood.emergency.copernicus.eu/news/252-the-new-copernicus-glofas-v50-hydrological-reanalysis-has-been-released/**

- [GLOFAS-3] "an updated historical dataset tracking daily global river flows and other hydrological variables from 1980 until 2025" … "will run in parallel with the current operational version, GloFAS v4.3." (excerpt)

**GloFAS v4 calibration data, https://confluence.ecmwf.int/spaces/CEMS/pages/340755424/GloFAS+v4+calibration+data**

- [GLOFAS-24] "211 calibration points were in Europe, 250 in Asia, 61 in Oceania, 420 in Africa, 617 in Centre-North America, and 436 in South America."

**Harrigan et al. (2023), https://hess.copernicus.org/articles/27/1/2023/**

- [GLOFAS-36] "GloFAS is skilful in over 93 % of catchments in the short (1 to 3 d) and medium range (5 to 15 d)" (excerpt)
- [GLOFAS-37] "verified against GloFAS-ERA5 river discharge reanalysis used as proxy observations (following Alfieri et al., 2014) at each of the 5997 GloFAS diagnostic river points."

**MacLeod et al. (2021), abstract on the University of Twente portal (publisher PDFs had bot checks), https://research.utwente.nl/en/publications/924e1e64-db12-41f4-a8f2-8d8e37b42e9b**

- [GLOFAS-39] "GloFAS reforecasts show significantly overconfident probabilities over Myanmar where discharge observations are available" (excerpt)

**Policy guidelines for the dissemination of data, https://grdc.bafg.de/about/data_policy/**

- [GRDC-1] "No commercial use of the data" … "No redistribution of the data by the user" (excerpt)

**Summary Statistics by Country (XLSX, file metadata dated 2026-01-21), https://grdc.bafg.de/downloads/summary_stats_country.xlsx**

- [GRDC-5] Spreadsheet cells, not prose (country | stations | earliest | latest): THAILAND 127, 1924, 2021; PHILIPPINES 46, 1946, 1988; MALAYSIA 41, 1949, 2011; LAO PEOPLE'S DEMOCRATIC REP. 40, 1960, 1994; VIET NAM 27, 1960, 1994; INDONESIA 26, 1951, 2010; CAMBODIA 18, 1960, 1994; MYANMAR 10, 1977, 2023; SINGAPORE 1, 1978, 1988. No Brunei or Timor-Leste rows.

**SWOT River Database (SWORD) v17c, Zenodo, https://zenodo.org/api/records/22259077**

- [SWORD-L] Zenodo record metadata, read through its API: license id "cc-by-4.0"; version "v17c"; publication_date "2026-09-02" (my check, 6 Oct 2026)

### 4. Flood extent


**GFM Annual Quality Assessment Report 2025, doi:10.2760/9393706, PDF via https://op.europa.eu/o/opportal-service/download-handler?identifier=fba5e43a-8009-11f1-bf5e-01aa75ed71a1&format=pdf&language=en&productionSystem=cellar&part=**

- [GFM-26] Table 11 (columns: CSI %, bias, OA %, commission %, omission %): "9 Northern Thailand (24.07.2025) 87.3 1.091 98.5 10.7 2.5" (excerpt)

**Wagner et al. (2026), open-access copy (ScienceDirect blocked curl), https://repositum.tuwien.at/bitstream/20.500.12708/221230/1/Wagner%20Wolfgang%20-%202026-01-15%20-%20The%20fully-automatic%20Sentinel-1%20Global%20Flood...pdf**

- [GFM-34] "the GFM service detected 70.2% of the selected flood events (73 out of 104), while 21 events (20.2%) were not detected" … "Note that during this period only Sentinel-1A was operational." … Table 5 (events, detected, missed, no data): "Asia 20 14 3 3" (excerpt)
- [GFM-35] Table 4 (AF AS EU NA OC SA Global): "Combined Exclusion mask 71.6 71.1 70.3 66.0 58.8 81.7 69.9"; Asia: "Non-sensitive areas … 26.9", "Low-backscatter areas … 14.5", "Topographic distortions … 54.6"
- [GFM-36] "the largest contribution to the global GFM exclusion mask comes from the HAND index that is used for creating the topographic distortions sub-mask." / "Consequently, urban floods are excluded by design."

**ESA, Time to say goodbye to Sentinel-1A, https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Time_to_say_goodbye_to_Sentinel-1A**

- [S1-1] "ESA’s Operations Centre in Germany confirmed that Sentinel-1A's operational duties ended on 29 June 2026."

**ATBD v1.0 (Li & Sun 2021), https://www.star.nesdis.noaa.gov/jpss/documents/ATBD/ATBD_VIIRS_Flood_Mapping_v1.0.pdf**

- [VFM-4] "the VFM algorithm can only be used to detect flood under clear-sky coverage" (excerpt)

**NOAA OSPO notice (3 Aug 2026), https://www.ospo.noaa.gov/data/messages/2026/08/MSG_20260803_1600.html ; NOAA NESDIS news, https://www.nesdis.noaa.gov/news/cessation-of-suomi-national-polar-orbiting-partnership-s-npp-data-users-onafter-november-2-2026**

- [VFM-17] "NOAA will end delivery of all remaining science products from the Suomi National Polar-Orbiting Partnership (S-NPP) satellite at 13:00 UTC (8:00 AM EST) on November 1, 2026" … NESDIS gives "…on November 2, 2026" (excerpt)

**Google Earth Engine catalogue, Global Flood Database v1 (2000-2018), https://developers.google.com/earth-engine/datasets/catalog/GLOBAL_FLOOD_DB_MODIS_EVENTS_V1**

- [GFD-3] "This work is licensed under the Creative Commons Attribution Non Commercial 4.0 International license."

**NASA LAADS DAAC, MODIS to VIIRS transition (Apr 2025), https://ladsweb.modaps.eosdis.nasa.gov/learn/modis-to-viirs-transition/MODIS-VIIRS_Transition.pdf**

- [LAN-9] "Due to power limitations, NASA plans to stop science data collection from the Aqua MODIS instrument around August 2026 and from the Terra MODIS instrument around January 2027."

### 5. River channel and condition


**Wilson & Jetz (2016), https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002415**

- [CL-1] "Southeast Asia as the cloudiest regions of the world, with annual cloud frequencies (proportion of days with a positive cloud flag) ≥80%" (excerpt)

**Hagenbeek et al. (2026), https://pmc.ncbi.nlm.nih.gov/articles/PMC13266208/**

- [CL-5] "In the Chao Phraya, only five images are available between July and December 2024."

**"A Final Farewell to Landsat 7", https://science.nasa.gov/missions/landsat/a-final-farewell-to-landsat-7/**

- [LS-6] "The mission was decommissioned on June 4, 2025." (excerpt)

**Feng et al. (2022), https://pmc.ncbi.nlm.nih.gov/articles/PMC9541693/**

- [GL-3] "with a resolution of 30 m, Landsat imagery cannot reliably measure changing widths on rivers narrower than 90 m (Allen & Pavelsky, 2018)"

**Tha et al. (2022), Crossref abstract, https://api.crossref.org/works/10.3390/w14131981**

- [EA-3] "the riverbank eroded more than 1 km in a direction perpendicular to the river in some segments of the Mekong River in Cambodia" (excerpt)

**Li, Fan & Yang (2024), Crossref abstract, https://api.crossref.org/works/10.1002/esp.5918**

- [EB-1] "abnormal erosion with a change rate of −9.62% in area and −8.95% in volume was observed in the sub‐reach between Vientiane and Khong Chiam hydrological stations between 2018 and 2019" (excerpt)

**Janssens et al. (2022), Crossref abstract, https://api.crossref.org/works/10.1088/1748-9326/ac52ca (iopscience returned a bot-manager page)**

- [EC-1] "hyacinth coverage was mapped in Sentinel-2 imagery with an accuracy of 91%." … "The percentage of Saigon river covered by hyacinths over the entire study area peaked at 14% and reached as much as 24% for the upstream section." (excerpt)

### 6. Forest loss and land cover


**GNW/GFW Data API metadata, umd_tree_cover_loss, https://data-api.globalforestwatch.org/dataset/umd_tree_cover_loss**

- [GFC-13] "“loss” does not equate to deforestation." (excerpt)

**Balling et al. 2024, https://edepot.wur.nl/662576; PDF hyphenation "de- tections" repaired**

- [GLAD-10] "GLAD-L exhibited severe omission errors (PA: 15.4 ± 2.7 %), which were much larger than those in all of the SAR-based detections"

**WUR, "RADD Forest Disturbance Alert", https://www.wur.nl/en/research/products-services/radd-forest-disturbance-alert**

- [RADD-2] "insular Southeast Asia (5 countries)" (excerpt)

**JRC Tropical Moist Forests, Resources/FAQ, https://forobs.jrc.ec.europa.eu/TMF/resources**

- [TMF-9] "At continental level, overall accuracy is higher for Africa (94.6%) than for Latin America (91.0%) or Asia (89.0%)."

**ESA WorldCover news, "Copernicus LCFM operational successor for ESA WorldCover", https://esa-worldcover.org/en/copernicus-lcfm-operational-successor-esa-worldcover**

- [WC-8b] "Consistent annual land cover maps for 2021 and subsequent years are planned for release, with the service expected to become fully operational by 2028."

### 7. Terrain and river networks


**FABDEM V1-2 readme, https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/readme.txt**

- [FAB-6] "This is a non-commercial and ShareAlike license." (excerpt)

**MERIT Hydro, https://global-hydrodynamics.github.io/MERIT_Hydro/**

- [MH-8] "MERIT Hydro is licensed under either of the following licenses:" ... "Creative Commons Attribution–NonCommercial 4.0 International (CC BY-NC 4.0)" ... "Open Data Commons Open Database License (ODbL 1.0)"

### 10. Flood impacts for validation


**Use of EM-DAT Database Data and Derived Products (UCLouvain 2025), https://doc.emdat.be/docs/legal/terms-of-use/**

- [EM-5] "Create substitute or derivative databases of EM-DAT." (excerpt)

**DesInventar Sendai, database list, https://www.desinventar.net/DesInventar/**

- [DE-LIVE] "Cambodia Query Map 1996 - 2020 Profile" … "Indonesia Query Map 1815 - 2019 Profile" … "Lao HistoricalDB Query Map 1990 - 2016 Profile" … "Myanmar Query Map 1952 - 2020 Profile" … "Timor Leste Query Map 1992 - 2025 Profile" … "Vietnam Query Map 1989 - 2019 Profile" (my check at 14:14 WIB, 6 Oct 2026; the list has no entry for Brunei, Malaysia, the Philippines, Singapore or Thailand)

### 11. National rain and river gauges


**MRC Data Fees, https://portal.mrcmekong.org/about/data-fees (content: …/assets/cms/about/data-fees.html)**

- [MRC-2] "priceCategory-040 HydroMeteorology datasets 2.5 USD 2.5 USD 2.5 USD 2.5 USD 2.5 USD" … "priceCategory-995 General data handling fee 15.0 USD"

## References (APA 7)

*Peer-reviewed papers, datasets and reports with DOIs behind the quotes above. Web pages are cited in full, with their URLs, beside each quote. The checkers confirmed that every DOI resolves.*

- Balling, J., Slagter, B., van der Woude, S., Herold, M., & Reiche, J. (2024). ALOS-2 PALSAR-2 ScanSAR and Sentinel-1 data for timely tropical forest disturbance mapping: A case study for Sumatra, Indonesia. *International Journal of Applied Earth Observation and Geoinformation, 132*, 103994. https://doi.org/10.1016/j.jag.2024.103994
- Feng, D., Gleason, C. J., Yang, X., Allen, G. H., & Pavelsky, T. M. (2022). How have global river widths changed over time? *Water Resources Research, 58*(8), e2021WR031712. https://doi.org/10.1029/2021WR031712
- Hagenbeek, G. W. A., van Emmerik, T. H. M., Jia, T., Khamdahsag, P., Boonma, K., Taormina, R., Mani, T., & Rußwurm, M. (2026). Exploring transferability of plastic-water hyacinth interaction and detection in rivers. *iScience, 29*(6), 116238. https://doi.org/10.1016/j.isci.2026.116238
- Harrigan, S., Zsoter, E., Cloke, H., Salamon, P., & Prudhomme, C. (2023). Daily ensemble river discharge reforecasts and real-time forecasts from the operational Global Flood Awareness System. *Hydrology and Earth System Sciences, 27*(1), 1–19. https://doi.org/10.5194/hess-27-1-2023
- Janssens, N., Schreyers, L., Biermann, L., van der Ploeg, M., Bui, T.-K. L., & van Emmerik, T. (2022). Rivers running green: Water hyacinth invasion monitored from space. *Environmental Research Letters, 17*(4), 044069. https://doi.org/10.1088/1748-9326/ac52ca
- Li, X., Fan, H., & Yang, T. (2024). Detecting the three-dimensional dynamics of post-dam sandbars from Sentinel-2 time-series images: A case study in the lower Lancang–Mekong River. *Earth Surface Processes and Landforms, 49*(11), 3489–3509. https://doi.org/10.1002/esp.5918
- MacLeod, D., Easton-Calabria, E., Coughlan de Perez, E., & Jaime, C. (2021). Verification of forecasts for extreme rainfall, tropical cyclones, flood and storm surge over Myanmar and the Philippines. *Weather and Climate Extremes, 33*, 100325. https://doi.org/10.1016/j.wace.2021.100325
- Noi, D. T., Son, N. H., Thuy, D. T., Nga, N. T., & Phuong, T. T. (2026). Long-term evaluation of satellite precipitation products for extreme rainfall and water-related hazard assessment along a mountainous corridor in northern Vietnam. *Water, 18*(15), 1922. https://doi.org/10.3390/w18151922
- Ramadhan, R., Yusnaini, H., Marzuki, M., Muharsyah, R., Suryanto, W., Sholihun, S., Vonnisa, M., Harmadi, H., Ningsih, A. P., Battaglia, A., Hashiguchi, H., & Tokay, A. (2022). Evaluation of GPM IMERG performance using gauge data over Indonesian Maritime Continent at different time scales. *Remote Sensing, 14*(5), 1172. https://doi.org/10.3390/rs14051172
- Scherf, N., Pasik, A., Gruber, C., Innerbichler, F., Riffler, M., Reimer, C., Stachl, T., Kidd, R., McCormick, N., & Salamon, P. (2026). *Global Flood Monitoring — Annual product and service quality assessment report 2025* (EUR 40765, JRC146857). Publications Office of the European Union. https://doi.org/10.2760/9393706
- Tellman, B., Sullivan, J. A., Kuhn, C., Kettner, A. J., Doyle, C. S., Brakenridge, G. R., Erickson, T. A., & Slayback, D. A. (2021). Satellite imaging reveals increased proportion of population exposed to floods. *Nature, 596*, 80–86. https://doi.org/10.1038/s41586-021-03695-w
- Tha, T., Piman, T., Bhatpuria, D., & Ruangrassamee, P. (2022). Assessment of riverbank erosion hotspots along the Mekong River in Cambodia using remote sensing and hazard exposure mapping. *Water, 14*(13), 1981. https://doi.org/10.3390/w14131981
- Wagner, W., Bauer-Marschallinger, B., Roth, F., Raiger-Stachl, T., Reimer, C., McCormick, N., Matgen, P., Chini, M., Li, Y., Martinis, S., Wieland, M., Kraft, F., Festa, D., Hassaan, M., Tupas, M. E., Zhao, J., Seewald, M., Riffler, M., Molini, L., . . . Salamon, P. (2026). The fully-automatic Sentinel-1 Global Flood Monitoring service: Scientific challenges and future directions. *Remote Sensing of Environment, 333*, 115108. https://doi.org/10.1016/j.rse.2025.115108 (open-access copy: https://repositum.tuwien.at/handle/20.500.12708/221230)
- Wilson, A. M., & Jetz, W. (2016). Remotely sensed high-resolution global cloud dynamics for predicting ecosystem and biodiversity distributions. *PLOS Biology, 14*(3), e1002415. https://doi.org/10.1371/journal.pbio.1002415

## Where the other quotes are

Every ID in the table that is not quoted above is quoted in full, with its URL and the date it was opened, in the checker reports in `docs/flood-proposal/research/checkers/` (1,156 quotes in all):
- satellite_rain.md: IMERG, GSMaP, CHIRPS, V-, MSWEP, SACAD.
- rain_forecast.md: ENS, SUBS, AIFS, OD, GFS, GEFS, AIG, S5, C3S, S2S, SUB, ONS, TRP, SEA, ICON, CFS, NMME, ASMC.
- discharge.md: GLOFAS, GRDC, SWOT, SWORD, SOS, SVAL, ALT, MRC, BMKG, TH, MY, and PAG (numbered PH- there).
- flood_extent.md: GFM, S1, VFM, GFD, LAN, OPE, CEMS, SA.
- channel.md: S2, CL, LS, GSW, GR, RWC, GL, EA, EB, EC, ED.
- forest.md: GFC, GLAD, RADD, GNW, INT, DIST, TMF, WC, DW, MBI, NA, OP.
- terrain_soil.md: GLO30, FAB, MH, HS, SMAP, E5L, ASC, CCI, and C3SSM (numbered C3S- there).
- exposure.md: WP, GH, GO, GT, MS, OV, EM, DI, VN, DE, AD, and PHL (numbered PH- there).

SWORD-L and DE-LIVE are my own checks, quoted above.

## Gaps, contradictions and blocked pages

**Not found:**
- Southeast Asian validations of GSMaP_NOW, CHIRPS v3, MSWEP V3, GFS/GEFS, the machine-learning forecast models, ICON, operational RADD, DIST-ALERT, Dynamic World and SWOT discharge.
- The actual Sentinel-1C/1D revisit over Southeast Asia; new maps "will follow" [S1-9].
- Whether SSMIS stopped in September 2026.
- The WMO data policy's wording on hydrological data (the WMO e-Library did not load).
- Viet Nam's hydro-meteorological data rules.
- Licences for DIBI, ThaiWater, VDDMA, DROMIC and the DesInventar data.
- Any satellite study of channel narrowing on the Ciliwung or Citarum.

**Contradictions in official sources:**
- IMERG Final latency: 2.5, 3.5 or 4 months [IMERG-19][IMERG-20][IMERG-2].
- GFM reference years [GFM-2][GFM-3] and GFM timeliness [GFM-8][GFM-9].
- GloFAS v5: called "operational" [GLOFAS-15] and "pre-operational" [GLOFAS-5].
- ECMWF open-data control steps [OD-8][OD-27].
- Copernicus DEM validation point counts [GLO30-17][GLO30-18].
- MapBiomas Indonesia licence wording [MBI-3][MBI-3b].

**Blocked, and not bypassed:**
- **Publishers:** ScienceDirect, MDPI, AMS, Wiley/AGU, IOPscience, Taylor & Francis and science.org returned bot checks or HTTP 403. Abstracts were read through Crossref, OpenAlex or Semantic Scholar, or from open repository copies, as each source line says.
- **Unreachable:** Hydroweb.next, the Philippine NDRRMC site, the WMO e-Library and www.usgs.gov.
