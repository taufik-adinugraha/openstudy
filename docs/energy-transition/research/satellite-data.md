# Satellite indicators for Indonesia's energy transition: research report (to 8 Oct 2026)

*Research report, 8 October 2026, from one of three research tracks for the planned energy transition
study (existing studies, satellite data, open data). Written by a research agent and not yet
reviewed. Items marked [unverified] were not confirmed; the agent ran out of web searches near the
end. Saved verbatim when the work was paused.*

## The answer

1. **The strongest independent measure is TROPOMI NO2 converted to NOx emissions at large combustion sources.** CREA applied the Beirle flux-divergence method to Indonesia in August 2026. It found 29 point sources, against 9 in Beirle et al. (2023). Six are nickel-processing hubs in Sulawesi and North Maluku running on captive coal. Five are open-pit coal-mining areas in Kalimantan.
2. **Night-time lights and the land footprint of mines are the next most usable.** Utility-scale solar maps, gas-flare volumes, oil-palm maps and PM2.5 can be used, with clear caveats.
3. **Cloud is the main constraint in Indonesia.** Every optical or UV product needs averaging over months or years. CREA had to relax Beirle's coverage rule to a minimum of 7 valid observations per pixel.
4. **Three popular sources are not independent measurements for Indonesia:**
   - **Climate TRACE plant CO2:** its machine-learning estimate needs a visible cooling-tower or wet flue-gas-desulphurisation plume. Other plants get national capacity factors. A US test found a mean error of -50% for those plants.
   - **OCO-2 and OCO-3:** no point-source CO2 estimate was found for any Indonesian facility.
   - **VIIRS Nightfire raw data:** under licence since January 2025.
5. **Methane gives isolated events only.** Detections are the Bantar Gebang landfill (12–15 t/h), palm-oil mills, and one reported plume from an open-pit coal mine. These suit case studies, not a province index.
6. **Licences:** everything below can be published on a non-commercial site with attribution. Three exceptions need care:
   - Nightfire raw data is licensed, and free only to academics.
   - The Maus mining polygons (CC BY-SA), MARS (CC BY-NC-SA) and Carbon Mapper (non-commercial, share-alike) attach share-alike terms to any data we republish.
   - IMF PortWatch has no explicit licence that the agent could find.

---

## Specification, licence and access table

| Dataset (provider) | Measures | Resolution / revisit | Years | Latency | Licence for publishing derived results | Access |
|---|---|---|---|---|---|---|
| EOG VIIRS Nighttime Lights monthly (Colorado School of Mines) | Night radiance; `cf_cvg` count of cloud-free observations | 15″ (~464 m); monthly | GEE stray-light version Jan 2014 – Aug 2026 | About 1–2 months (Aug 2026 already in GEE) | CC BY 4.0 per EOG; GEE calls it public domain, "no restrictions" | EOG (a free account is reported to be needed [unverified]); GEE |
| EOG VIIRS Nighttime Lights annual V2.1/V2.2 | Radiance with fires and outliers removed (12-month median) | 15″; annual | 2012–2024 in GEE | Months | Same as monthly | Same as monthly |
| NASA Black Marble VNP46A1–A4 (S-NPP), VJ146 (NOAA-20) | Radiance corrected for moonlight and atmosphere; daily product gap-filled | 15″ grid from 750 m Day/Night Band; daily, monthly, yearly | S-NPP from 19 Jan 2012; NOAA-20 from 5 Jan 2018; Collection 2 since 25 Aug 2025 | Near-real-time within 3 h | NASA open data [wording not re-checked] | LAADS DAAC, LANCE, GEE (`NASA/VIIRS/002/VNP46A2`) |
| VIIRS Nightfire v4.0 (EOG) | Hot-source temperature, area, radiant heat (MW) | 750 m bands; nightly; 3 satellites | 2012– | Near-real-time | Licensed since 10 Jan 2025: free 1-year academic licence; non-profit annual subscription; commercial paid | EOG licence portal |
| World Bank GFMR flare volumes | Flared gas (bcm) by country and by flare site | Site level; annual | 2012–2025 | Annual report each June/July | CC BY 4.0 on World Bank Data Catalog (2017–21 files); 2012–25 Excel has no stated licence | World Bank GFMR data page |
| Sentinel-5P TROPOMI NO2 and SO2 | Tropospheric NO2 column; SO2 column | 3.5×5.5 km since 6 Aug 2019 (3.5×7 km before); daily | May 2018– | Near-real-time ≤3 h; offline product a few days | Copernicus "free, full and open"; credit "Contains modified Copernicus Sentinel data [year]" | Copernicus Data Space, NASA GES DISC, GEE (gridded to ~1.1 km, QA ≥ 0.75) |
| Beirle et al. 2023 NOx catalogue v2 | NOx emission per point source (1,139 worldwide) | Point; multi-year mean | May 2018 – Nov 2021 | Static | CC BY 4.0 | WDCC (DKRZ) |
| Fioletov et al. 2023 SO2 catalogue v2 (NASA MEaSUREs) | SO2 emission per source (759) | Point; annual | 2005–2021 | Static | CC BY 4.0 | so2.gsfc.nasa.gov |
| CREA Indonesia NOx hotspots v1.0 | NOx at 29 Indonesian sources | Point; 1–4-year and 2018–25 means | 2018–2025 | Released Aug 2026 | Dataset licence not stated [unverified] | CREA |
| TROPOMI CH4 | Column methane (XCH4) | 7×5.5 km; daily | 2018– | Days | Copernicus | Copernicus Data Space, GEE |
| EMIT CH4 plume complexes (NASA JPL, on the ISS) | Plume raster plus outline; manually reviewed | 60 m; ~75 km swath; irregular | Since 2022 [not re-checked] | [unverified] | NASA open [not re-checked] | LP DAAC, GEE (`NASA/EMIT/L2B/CH4PLM`) |
| Carbon Mapper (Tanager-1 satellite, airborne) | CH4 and CO2 plumes with rates | ~30 m (claimed); tasked | Tanager-1 launched Aug 2024; routine portal data since Feb 2025 | [unverified] | Non-commercial only; attribution; share-alike on redistribution | data.carbonmapper.org |
| GHGSat | CH4 plumes | 25 m; tasked | Commercial | — | Commercial; free research access on accepted proposals through ESA Third Party Missions | ESA |
| UNEP IMEO MARS | Methane plumes and alerts | Several satellites | [unverified] | Public 30 days after detection | CC BY-NC-SA 4.0 (seen in search snippet) | Eye on Methane portal |
| OCO-2 / OCO-3 (NASA) | Column CO2 | Footprints of a few km², narrow swath; OCO-3 "snapshot area maps" ~80×80 km | 2014– / 2019– [not re-checked] | — | NASA open [not re-checked] | GES DISC |
| Climate TRACE | Asset-level CO2e and pollutants | Asset; monthly | Assets 2021–; countries 2015– | 2-month lag | CC BY 4.0 (some embedded third-party data differ) | climatetrace.org, Zenodo |
| TransitionZero Solar Asset Mapper (TZ-SAM) | PV polygons, estimated capacity, build date | Sentinel-2 10 m; quarterly | To Q4 2024 (later releases [unverified]) | Quarterly | CC BY-NC 4.0 | Zenodo; GEE community catalogue |
| Global Renewables Watch (Microsoft, Planet, TNC) | PV polygons; onshore wind turbines | PlanetScope 4.7 m; quarterly | Q4 2017 – Q2 2024 | No later update found | CC BY 4.0 | Microsoft / GitHub |
| Kruitwagen et al. 2021 | PV facilities >10 kW | Sentinel-2 + SPOT 6/7 | To end-2018 | Static | CC BY 4.0 | Zenodo 10.5281/zenodo.5005868 |
| GonshoreWT2024 (ESSD 2026) | 416,532 onshore wind turbines | OSM + Google Earth + Sentinel-1/2 | To 2024 | Static | Not checked | Zenodo 10.5281/zenodo.18984175 |
| JRC Global Surface Water v1.4 | Water occurrence and change | 30 m Landsat | 1984–2021 | Static | Free, no restriction; credit "Source: EC JRC/Google" | GEE, JRC |
| GDAT; GRanD v1.3 | Dam and reservoir inventories | — | — | Static | GDAT CC BY 4.0; GRanD non-commercial only | Zenodo; McGill |
| SWOT (NASA/CNES) | Lake and reservoir level and extent | Lakes ≥250×250 m (detected down to ~0.012 km²); 21-day repeat | Since 2023 [not re-checked] | — | NASA open [not re-checked] | PO.DAAC |
| Maus et al. 2022 mining polygons v2 | 44,929 mine polygons, 101,583 km² | Sentinel-2 2019 mosaic | 2019 | Static | CC BY-SA 4.0 | PANGAEA |
| Tang & Werner 2023 | 74,548 mine polygons, ~65,600 km², hand-drawn | Very-high-resolution imagery | One snapshot | Static | CC BY 4.0 | Zenodo 10.5281/zenodo.7894216 |
| Xu et al. 2026 | Mining and reclamation time series, 74,726 polygons | 30 m; annual | 1985–2022 | Static | CC BY 4.0 | Zenodo 10.5281/zenodo.17085099 |
| WRI / Google DeepMind drivers of forest loss v1.2 | Main driver of loss, including "hard commodities" (mining and energy) | 1 km; annual | 2001–2024 | Annual | CC BY 4.0 | GEE, Global Forest Watch |
| Landsat 8/9 thermal (TIRS) | Surface temperature | 100 m thermal, delivered at 30 m; 8-day for both satellites [not re-checked] | 2013– | Days | USGS open [not re-checked] | USGS, GEE |
| ECOSTRESS (ISS) | Land surface temperature, day and night | 70 m; irregular | 2018–; extended mission, end of life ≥2026 (WMO OSCAR) | [unverified] | NASA open | LP DAAC |
| IMF PortWatch | Port calls and import/export tonnes by vessel type | Port; daily | 2019– | Daily to weekly | Openly downloadable; no explicit licence found | portwatch.imf.org, HDX |
| Descals et al. 2024 | Oil-palm extent (10 m) and planting year (30 m) | — | 1990–2021 | Static | CC BY 4.0 | Zenodo 10.5281/zenodo.13379129 |
| Forest Data Partnership palm probability (Google) | Probability that a pixel contains palms | 10 m; annual | 2020–2024 (models 2025a and 2025b) | Annual | CC BY-NC 4.0 for non-commercial Earth Engine users | GEE |
| Gaveau et al. 2022 / Nusantara Atlas | Indonesian industrial and smallholder palm | Landsat; annual | 2001–2019 | — | Not stated | nusantara-atlas.org |
| WashU ACAG V6.GL.02.04 | Surface PM2.5 | 0.01° and 0.1°; monthly and annual | 1998–2023 | 2–3-year lag | CC BY 4.0 | Box, AWS Open Data |

---

## 1. Night-time lights (EOG VIIRS Nighttime Lights; NASA Black Marble)

**Validation**
- Black Marble has reached "Stage 1" validation. It detects a daily change of 0.45 nW cm⁻² sr⁻¹ at a stable test light in Puerto Rico (Román et al. 2018, *Remote Sensing of Environment* 210:113–143).
- The documented error sources include the cloud mask, aerosols, vegetation and moonlight. NOAA-20 reads about 6% lower than S-NPP for LED light, and the sensors' spectral responses differ by light-source type.
- EOG's annual V2 removes fires and outliers. The monthly product does not, so use the `cf_cvg` band to find months with too few clear nights.

**Indonesian studies**
- **Gibson, Olivia & Boe-Gibson (2021), *J. Development Economics* 149:102602**, regency/city level. VIIRS beats the older DMSP data. DMSP is "a bad proxy for GDP outside of cities", and its city lights–GDP relationship is twice as noisy as VIIRS's.
- **Ramdani & Setiani (2017), *Environ. Monit. Assess.* 189:249.** DMSP brightness at 67,021 settlement points in 1993, 2003 and 2013, across PLN's three service regions. Brightness gains correlated with population density (R² 0.70) and urban change (R² 0.79). This measures electrification progress, not electricity consumption.
- **Swardika & Santiary (2023), *MATRIX* 13(3):166–175** model electricity consumption from radiance and find a polynomial relationship. Their study area and statistics are [unverified].
- ITS student theses map "electricity availability" in South Sumatra, Jambi and the Riau Islands. They are not peer-reviewed.
- **Gap:** no peer-reviewed comparison of VIIRS radiance with PLN electricity sales by province was found. That comparison would be a validation openstudy could contribute.

**Electrification-specific dataset.** HREA (University of Michigan) gives annual electricity-access estimates for 2013–2020 in 115 countries. Whether Indonesia is included is [unverified]; the UNDP GeoHub copy is licensed "Other (Non-Commercial)". The World Bank "Light Every Night" archive holds all nightly VIIRS scenes for 2012–2020 under the World Bank Open Database Licence (ODbL), on AWS.

**Limits in Indonesia**
- Many wet-season months have few clear nights.
- Lit fishing boats contaminate coasts. EOG's boat-detection product was first built for Indonesia and the Philippines.
- Peat fires and gas flares also show up as light.
- Switching to LEDs changes radiance without changing the service delivered.
- Dim rural lighting and solar home systems fall below detection.
- Lights measure lighting, not kWh, and mix homes, streets and industry.
- Upside: industrial parks such as IMIP and IWIP are bright, so their growth is visible. Daily Black Marble can show outages.

## 2. Gas flaring (VIIRS Nightfire; World Bank GGFR/GFMR)

**Method change in the January 2026 GFMR webinar**
- 2025 estimates use three VIIRS satellites.
- A multi-year flare catalogue (2012–2025) replaces annual catalogues and doubles the number of flares captured.
- Calibration now comes from metered test flares at the John Zink facility: 36 flares of 0.004–0.4 bcm/yr, R² = 0.92. This replaces the earlier calibration to Cedigaz country totals.
- The smallest reliably detected flare is about 0.008 million m³/day.
- Large flares are revised up and small flares down. The global series shifts by up to about 12%.
- Global flaring in 2025 was 167 bcm, the highest since 2019.

**Indonesia**
- Values could only be read approximately from charts. The 2024 tracker (Fig. 30) shows roughly 1.5–2 bcm/yr in 2019–2023, with flaring intensity of about 7 m³ per barrel.
- The January 2026 slide, under the new calibration, shows about 1 bcm or less for 2020–2024.
- Expect a break in the series; take exact values from the Excel.
- Offshore flaring in 2025 was 292.16 million m³, with Belida the largest offshore flare at 30.84 million m³. This comes from a secondary source.
- Indonesia is in the GFMR 17-country work programme.

**Validation and Indonesian studies.** No meter-based flare validation in Indonesia was found. One Indonesian study validated Nightfire for forest fires in Riau (84.31% accuracy), not flares.

**Limits**
- Unlit flares and venting are invisible.
- Peat fires can confuse detection, which the persistence-based catalogue mitigates.
- Coverage is upstream and LNG only; refineries are excluded.
- Offshore flares need a rule for assigning them to provinces.
- Nightfire raw data needs a licence; GGFR's derived volumes are the open route.

## 3. TROPOMI NO2 and SO2

**Validation**
- Ground validation (Verhoelst et al. 2021, *AMT* 14:481) found TROPOMI tropospheric NO2 biased low at polluted sites. A later processor upgrade cut the average tropospheric bias from about −32% to −23%; which paper reports this figure is [unverified].
- CREA quotes single-observation uncertainty of 25–60% (Lange et al. 2023, 2024).
- No TROPOMI NO2 validation site in Indonesia was found [unverified].

**Detecting coal plants and smelters (IMIP, IWIP)**
- **CREA (13 Aug 2026)** found 29 NOx point sources in four groups:
  - 9 urban;
  - 9 large plants near small towns (Java coal and cement; Sumatra pulp mills);
  - 6 nickel-processing hubs in Sulawesi and North Maluku;
  - 5 open-pit coal-mining areas in Kalimantan, driven by diesel fleets.
- North Jakarta and outer Bekasi rank first and second. **Suralaya is third**, and West Karawang–Cikampek sixth.
- CREA says the nickel hubs' NOx exceeds that of all of Greater Jakarta. Captive coal in nickel provinces grew from about 3 GW (2019) to 16 GW (2025).
- A secondary article gives 43.5 kt for the Sulawesi/Maluku nickel hubs against 37.7 kt for Greater Jakarta [secondary, unverified].
- **University of Maryland Center for Global Sustainability** (seminar, May 2026; not peer-reviewed): nickel industrial parks show the largest rise in NO2 between 2019 and 2023, 3–6 times higher since they started operating. Peak columns sit downwind of the parks.
- **Limit:** NO2 cannot separate captive-coal power from smelter furnaces, trucks or ships.

**SO2**
- **Fioletov et al. 2023** (*ESSD* 15:75) catalogue 759 sources. With the improved COBRA retrieval, TROPOMI detects sources from about 8 kt/yr. Uncertainty is about 50%. Only clear-sky data are used.
- Whether the catalogue includes Indonesian sources is [unverified].
- **No published TROPOMI SO2 estimate for IMIP or IWIP** was found.
- **Confounder:** Dukono volcano, also on Halmahera, emits about 290 kt/yr of SO2 and ranks among the world's top ten volcanic SO2 sources (Bani et al. 2018, *Bull. Volcanol.*).
- The standard GEE SO2 product is noisy.

**Trends near Suralaya.** No published TROPOMI trend exists. There is a natural experiment: output was cut by 1,600 MW from 29 August 2023 during Jakarta's smog. Reports later in September said it was restored (headline only). Whether TROPOMI resolves such a change is an open test.

**Emission estimation in Indonesia (Beirle divergence method)**
- CREA's method document (v1.0, August 2026):
  - TROPOMI NO2 "collection 03", 1 May 2018 – 31 Dec 2025;
  - ERA5 winds at 500 m;
  - CAMS ozone;
  - quality flag above 0.75 and solar zenith angle below 65°;
  - a noise filter;
  - a minimum of only 7 valid observations per pixel, relaxed because of Indonesian clouds;
  - 15 km integration radius;
  - a reporting threshold of 0.11 kg/s, about 3.5 kt NOx/yr (agent's conversion).
- Checked against US stack measurements, n = 151: r = 0.51, mean relative error +3.5%. Beirle's own method gave r = 0.57 and +9.6%.
- At Indonesian latitudes the assumed NOx lifetime works out to about 1.3–1.5 h (agent's calculation from their formula).
- Beirle et al. 2023 report uncertainties of 20–40%. Their catalogue found 9 Indonesian sources over 2018–21.

**Limits.** Clouds, daytime-only overpasses, fire-season NO2, volcanic SO2, and multi-year averaging needed for a stable signal.

## 4. Methane

**TROPOMI**
- Bias against ground reference stations (TCCON) is −3.4 ± 5.6 ppb (Lorente et al. 2021).
- Plumes detected in 2021 ranged from 8 to 122 t/h (5th–95th percentile), mean 44 t/h (Schuit et al. 2023, *ACP*).
- Observational coverage over tropical regions can fall to 0% (*Sci. Rep.* 2023).
- National inversions exist (Shen et al. 2023, *Nat. Commun.*); the Indonesia figure is [unverified].

**What has actually been detected in Indonesia**
- **Bantar Gebang landfill:** GHGSat on 8 Jul 2024 measured 15.1 ± 5.3 t/h; PRISMA on 18 Jul 2024 measured 12.3 ± 4.6 t/h (Zhang et al., SRON/GHGSat, IWGGMS-22 presentation).
- **Palm-oil mills:** GHGSat saw three plumes in Indonesia, one about 515 ± 303 kg/h. PRISMA, EnMAP and EMIT found more than 20 candidate plumes across Indonesia, Malaysia and Colombia (Valverde et al. 2024, *ERL*).
- **Coal:** Carbon Mapper's Tanager-1 reportedly saw about a 784 kg/h plume over an open-pit mine on 17 Apr 2026. The primary pages were blocked, so this is [unverified].
- Ember (March 2024) put Indonesia's coal-mine methane at up to 875 kt, against an official 128 kt (2019). Ember notes 15 companies mining underground were left out. Coverage of that report (BenarNews) mentions no satellite plume detections.
- **MARS and EMIT detections over Indonesia:** [unverified]; the portal was blocked. MARS has issued more than 3,500 alerts across 33 countries.

**Limits.** Surface coal-mine emissions are diffuse. Tasked sensors revisit sporadically. These sources yield an event log, not a province series.

## 5. CO2

**OCO-2 and OCO-3.** Nassar et al. 2021 (*RSE* 264:112579) estimated 20 facilities in the US, India, South Africa, Poland, Russia and South Korea; none are in Indonesia. No Indonesian OCO-3 snapshot-map targets were found [unverified].

**Climate TRACE**
- Machine learning on Landsat 8, Sentinel-2 and PlanetScope imagery applies only to plants with natural-draft cooling towers or wet flue-gas desulphurisation stacks. Other plants get average capacity factors by region and fuel.
- Asset-level error is 1.25 MtCO2 on average across 7,163 assets, tested only in the US, Europe, Australia and India (Lancellotti et al., arXiv 2511.19277).
- Gurney et al. 2024 (*ERL* 19(11)), US test:
  - satellite-ML plants (3.7%): mean relative difference −1.1% (SD 46%);
  - the rest (96.3%): −50% (SD 118%), with only 8.7% within ±20%.
- Many Indonesian coal plants are coastal with seawater discharge (Paiton, Batang). The agent infers that most fall to the capacity-factor fallback; check Climate TRACE's per-plant method and confidence fields.
- For comparison, an NGO estimate ("Toxic Twenty": Trend Asia, CELIOS, CREA, 2025): Suralaya 28.30, Paiton 23.53, Tanjung Jati B 19.50 MtCO2/yr. Their method was not checked.

## 6. Solar PV detection

**Accuracy (global)**
- **TZ-SAM:** about 1% false positives; build dates for more than 80% of assets. Capacity comes from country-typical panel density, so plant-level capacity may be off.
- **Global Renewables Watch:** solar pixel precision 57.7% and recall 80.3%, but object-level recall only 19.6%; minimum size 10,000 m².
- **Kruitwagen et al. 2021:** 98.6% precision and 90% recall for sites over 10,000 m² (about 600 kW).

**Indonesian accuracy.** None of these datasets publishes Indonesia-specific accuracy. Whether TZ-SAM or Global Renewables Watch includes Cirata or rooftop arrays is [unverified]. Kruitwagen ends before Cirata was built.

**Indonesian ground truth**
- ESDM's 2025 solar capacity is 1,534 MW. By province: West Java 630.85 MW, East Java 177.12, Central Java 108.61, Banten 91.53, East Kalimantan 80.47.
- MEMR/IESR: 1.49 GW cumulative at end-2025, with +546 MW added in 2025, mostly commercial and industrial rooftops. PLN commissioned only 75 MW of utility-scale solar in 2025.
- Rooftop solar reached 538 MWp by July 2025.
- **A large share of Indonesian PV is therefore rooftop and mostly below sensor resolution.**

**Floating solar.** Cirata is 145 MWac / 192 MWp on about 250 ha. ESA's Global Development Assistance programme, with ADB and UNOPS (Dec 2025), used Sentinel-2 and JRC surface-water history to assess more than 80 reservoirs for floating PV.

**Licence note.** TZ-SAM's CC BY-NC licence is fine for openstudy.

## 7. Other renewables

- **Wind:**
  - Sidrap: 75 MW, 30 Gamesa G114 2.5 MW turbines, built 2015–2018.
  - Tolo-1 (Jeneponto): 72 MW, 20 Siemens 3.6 MW turbines, due online November 2019.
  - Global Renewables Watch wind detection: precision 90.8%, recall 81.6%, for rotors of 47 m or more. These turbines should be detectable (agent's inference); whether they appear in the datasets is [unverified].
- **Hydropower reservoirs:**
  - JRC Global Surface Water history ends in 2021.
  - SWOT gives water levels.
  - Reservoir area and level are not generation, and run-of-river plants are invisible.
  - The ESA study found reservoir figures that differed by up to 75% from previously available numbers.
- **Geothermal:** only exploration-type Landsat heat-flux studies exist, for example Peut Sagoe volcano (Isa et al. 2023, *IJRED*). There is no satellite measure of geothermal output.

## 8. Mining footprints

- **Global polygons:**
  - Maus v2 dates from 2019.
  - Tang & Werner (*Commun. Earth Environ.* 4:134): Indonesia is among the 13 countries holding 79% of mapped mine polygons.
  - Xu et al. 2026 give a time series. Temporal accuracy is 67% within ±5 years; spatial accuracy is 81–91%.
- **Global Forest Watch drivers of forest loss:** overall accuracy 90.5%, but the 1 km pixels are coarse for mines.
- **Auriga Nusantara:**
  - deforestation of 261,575 ha in 2024 and 433,751 ha in 2025, mapped down to 0.25 ha;
  - nickel expansion deforested about 25,000 ha (Kompas, 2023, headline);
  - around smelters, deforestation doubled from an average of 33 to 63 km² per smelter;
  - more than 75,000 ha has been lost to nickel overall.
  - The last two figures come via AP and Mighty Earth and may mix analyses [unverified attribution].
- **Climate Rights International and UC Berkeley (2024):** at least 5,331 ha of forest cut inside nickel concessions on Halmahera since 2018.
- **University of Queensland (2024):** satellite time series of IMIP growth from 2009 to 2023.
- **Limits:** clouds (use annual composites, or the Sentinel-1 radar-based RADD alerts); concession boundaries are not footprints; reclaimed land gets confused with active mines; the 2019 polygons need updating.

## 9. Power-plant activity, stockpiles and shipping

- **Landsat thermal plumes in Indonesia:**
  - Paiton: sea-surface temperature near the outlet rose from 33°C (2013) to 36°C (2015), against 29°C ambient (Saptarini et al. 2017, *AMM* 862:78).
  - A split-window method gave RMSE 0.406 (Cahyono et al. 2017, *AMM* 862:90).
  - These are case studies, not an activity series.
- **ECOSTRESS** adds 70 m imaging at night.
- **Industrial heat:** VIIRS Nightfire can classify industrial heat sources with about 77% accuracy (Liu et al. 2018). The licence limits its use.
- **Coal stockpiles:** stockpile area can be mapped with a Sentinel-2 shortwave-infrared coal index. Volume needs commercial stereo imagery such as SkySat. No open Indonesian dataset was found.
- **IMF PortWatch:**
  - fields such as `portcalls_dry_bulk` and `import_dry_bulk`, daily since 2019;
  - it does not separate coal from other dry bulk;
  - whether Kalimantan barge-loading anchorages count as "ports" is [unverified].
- **Kpler and AXSMarine** are commercial.

## 10. Oil palm (biodiesel feedstock for B35/B40)

- **Descals et al. 2024**
  - Extent: overall accuracy 98.8%; industrial producer/user accuracy 91.0/91.8%; smallholder 71.4/72.4%.
  - Planting year: RMSE 2.65 years overall (2.02 industrial, 4.89 smallholder).
- **Gaveau et al. 2022 (Indonesia, 2001–2019)**
  - 16.24 Mha mapped in 2019, against an official 14.72 Mha.
  - Smallholder producer accuracy 63.9%.
  - Industrial plantings replaced 2.13 Mha of forest.
- **Mandate context:** B40 started in 2025. Claims that B50 risks more than 1.5 Mha of deforestation come from secondary sources [unverified].
- **Limit:** maps cannot tell biodiesel feedstock from food or export use.

## 11. PM2.5 and the health side of coal

- The ACAG product calibrates to ground monitors with a neural network.
- **Indonesian checks**
  - An ICFEE 2026 paper reportedly finds R² = 0.63 against 15 BMKG stations for 2022–23 (search snippet only; full text blocked).
  - CREA's tracker (September 2026) finds Indonesian monitors read about 1.2× the TAP PM2.5 product for non-fire PM2.5 and 2.3× for fire PM2.5. TAP is another satellite-based PM2.5 product; satellite-model products run low here.
  - Monitor networks: KLHK about 117 stations, BMKG about 26, Jakarta's DLH 12 reference-grade sites.
- **Coal health estimates are model-based, not satellite PM2.5:**
  - Koplitz et al. 2017 (*ES&T*), GEOS-Chem: about 20,000 Southeast Asian deaths/yr, rising to 70,000 by 2030;
  - Harvard/Greenpeace 2015: about 7,100 deaths/yr from existing Indonesian coal plants.
- **Limit:** annual 1 km PM2.5 cannot isolate one plant's contribution.

---

## What cannot be measured from space

- The generation mix and dispatch (MWh by fuel), and the split between captive power and PLN.
- Electricity consumption itself; lights are only a proxy.
- Output of plants with no plume signal.
- Most rooftop PV (below 10,000 m²) and solar home systems.
- Biomass co-firing shares and biodiesel blend rates.
- EV uptake, prices and subsidies.
- Coal quality and production tonnes; only footprint and NO2 proxies exist.
- Diffuse surface-mine methane and small flares.
- CO2 from individual Indonesian plants.
- Anything that happens under persistent cloud, or outside the single daytime overpass.

---

## Ranked shortlist for a province/regency index

1. **Large-source NOx emissions (kt/yr), assigned to the regency where each source sits**, using TROPOMI with the CREA/Beirle method. It is independent, measures fossil combustion directly, works in Indonesia, and captures the growth of captive coal and the nickel hubs. Only sources above about 3.5 kt/yr are seen; use rolling 2–4-year windows.
2. **Night-time lights (annual Nighttime Lights V2.2; Black Marble for outages).** Complete coverage, open, validated against Indonesian district data, and tracks electrification and industrial growth. Caveats: lights are not kWh, and boats and flares must be masked.
3. **Coal and nickel mine footprint expansion (ha/yr).** Start from Xu, Maus and Tang & Werner polygons, add Sentinel-2/Landsat updates, and attribute forest loss with Global Forest Watch. This is the supply side of the transition and directly observable.
4. **Utility-scale solar and wind area and estimated MW (TZ-SAM, Global Renewables Watch, GonshoreWT), checked against ESDM provincial capacity.** State the rooftop gap explicitly.
5. **Flare volume by province from GGFR flare-site data.** Calibrated and annual, but watch the 2025/26 method break and the offshore assignment rule.
6. **Oil-palm area and new planting (Descals; Forest Data Partnership), linked to forest loss.** This measures feedstock pressure, not biodiesel use.
7. **Population-weighted PM2.5 (ACAG), corrected with KLHK and BMKG monitors.** Health context only, not attribution to plants.
8. **Hydropower reservoir extent and level (Sentinel-1/2, SWOT).** A stress signal for hydro, not generation.

**Case-study layers only:** methane super-emitter events (Carbon Mapper, GHGSat, MARS) and thermal plumes at individual coal plants.

**Do not use as independent measurements:** Climate TRACE plant CO2 for Indonesia, OCO-2/OCO-3, and Nightfire raw data.

---

## Unverified or open

- Whether HREA covers Indonesia.
- Whether EOG requires an account for downloads.
- Indonesian entries in the Fioletov SO2 catalogue, and which 9 sources Beirle 2023 lists for Indonesia.
- Exact flare volumes (only charts were read).
- The Tanager coal-mine plume.
- MARS and EMIT detections over Indonesia.
- Climate TRACE values for Indonesian plants.
- TZ-SAM releases after Q4 2024, and whether Cirata, Sidrap and Tolo are captured.
- Licences for PortWatch, CREA's dataset and GonshoreWT.
- The ICFEE PM2.5 result.
- OCO, Landsat, EMIT and SWOT specifications marked "not re-checked".
- The secondary-source figures (tanahair.net, Mighty Earth/AP, the B50 projections).

---

## Key sources

- **Lights:** [EOG VNL](https://eogdata.mines.edu/products/vnl/) · [GEE annual V2.2](https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_ANNUAL_V22) · [GEE monthly](https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_MONTHLY_V1_VCMSLCFG) · [Black Marble](https://www.earthdata.nasa.gov/data/projects/black-marble) · [Black Marble validation](https://viirsland.gsfc.nasa.gov/Val/BM_Val.html) · [Gibson et al.](https://mpra.ub.uni-muenchen.de/97582/) · [Ramdani & Setiani](https://link.springer.com/article/10.1007/s10661-017-5949-8)
- **Flaring:** [Nightfire licensing](https://payneinstitute.mines.edu/viirs-nightfire-licensing/) · [GFMR data](https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data) · [GFMR methodology deck (Jan 2026)](https://thedocs.worldbank.org/en/doc/43de8569fc1177910d45ebe22fa126bc-0400022026/original/MASTER-Deck.pdf) · [World Bank Data Catalog licence](https://datacatalog.worldbank.org/search/dataset/0037743)
- **NO2/SO2:** [CREA press release](https://energyandcleanair.org/wp/wp-content/uploads/2026/08/EN-CREA_Press-release_First-of-its-kind-satellite-based-analysis-reveals-29-hazardous-NOx-hotspots-across-Indonesia.docx.pdf) · [CREA methodology](https://energyandcleanair.org/wp/wp-content/uploads/2026/08/EN-IDN-NOx-hotspots-Methodology.pdf) · [UMD seminar](https://dgi.umd.edu/node/14982) · [Beirle 2023](https://essd.copernicus.org/articles/15/3051/2023/) · [Fioletov 2023](https://essd.copernicus.org/articles/15/75/2023/) · [TROPOMI NO2](https://www.tropomi.eu/data-products/nitrogen-dioxide) · [Copernicus licence](https://ads.atmosphere.copernicus.eu/licences/ec-sentinel) · [Suralaya output cut](https://www.malaymail.com/news/world/2023/09/06/indonesia-halves-output-at-coal-power-plant-as-pollution-spikes/89360)
- **Methane:** [Bantar Gebang slides](https://atmosphere.copernicus.eu/sites/default/files/custom-uploads/IWGGMS%2022%20event/Day4/6.06_Zhang.pdf) · [Valverde 2024](https://iopscience.iop.org/article/10.1088/1748-9326/ad8806) · [Schuit 2023](https://acp.copernicus.org/articles/23/9071/2023/) · [Carbon Mapper terms](https://carbonmapper.org/terms) · [Ember via BenarNews](https://www.benarnews.org/english/news/indonesian/coal-plant-methane-emissions-much-higher-than-reported-03122024130348.html)
- **CO2:** [Lancellotti et al.](https://arxiv.org/abs/2511.19277) · [Gurney 2024](https://experts.nau.edu/en/publications/assessment-of-the-climate-trace-global-powerplant-cosub2sub-emiss/) · [Climate TRACE on Bełchatów](https://climatetrace.org/news/views-from-above-belchatow-power-station-poland)
- **Solar and wind:** [TZ-SAM](https://zenodo.org/records/11368204) · [Global Renewables Watch](https://arxiv.org/html/2503.14860v1) · [ESDM provincial capacity](https://databoks.katadata.co.id/en/utilities/statistics/6aa363ffc969f/installed-solar-power-plants-capacity-in-indonesias-38-provinces-in-2025) · [ESA floating-PV study](https://gda.esa.int/story/understanding-the-planning-challenges-for-floating-solar-pv-in-indonesia/) · [GonshoreWT2024](https://essd.copernicus.org/articles/18/4523/2026/)
- **Mining:** [Maus v2](https://doi.pangaea.de/10.1594/PANGAEA.942325) · [Xu 2026](https://essd.copernicus.org/articles/18/6293/2026/) · [GFW drivers](https://developers.google.com/earth-engine/datasets/catalog/projects_landandcarbon_assets_wri_gdm_drivers_forest_loss_1km_v1_2_2001_2024) · [Auriga 2025 via Mongabay](https://news.mongabay.com/2026/04/indonesias-deforestation-surges-66-in-2025-reversing-years-of-decline/) · [Climate Rights International](https://cri.org/reports/nickel-unearthed/)
- **Oil palm and PM2.5:** [Descals 2024](https://essd.copernicus.org/articles/16/5111/2024/) · [Gaveau 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8963565/) · [ACAG PM2.5](https://sites.wustl.edu/acag/datasets/surface-pm2-5/) · [CREA tracker methodology](https://energyandcleanair.org/wp/wp-content/uploads/2026/09/Indonesia-Tracker-Data-methodology.pdf)
