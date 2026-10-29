# Exposure: how much smoke people breathed, who breathed it, and whether satellites and models can measure it

Research track "exposure" for the case "The smoke is back. How many people does it make sick?" (questions 1, 2 and 6).
Researched 29 October 2026. Blind: nothing below answers a question. No smoke exposure, season comparison, correlation
or model score was computed; probes read metadata, counts of records, or one small slice of an unrelated date.

**How to read the tags.**
- **[V]** the quote was copied from a saved copy and is confirmed by `scripts/check_quotes.py`: **179 [V] quotes, 179 found, 0 missing** (run 29 Oct 2026). Saved copies and scripts are in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/haze-health-research/exposure/` (`src/` for the copies, `src/manifest.tsv` for URLs and fetch times, `scripts/quotes.py` for every quote). The scratchpad lasts only for this session: copy it into the case's git-ignored data folder before it goes.
- **[V\*]** read by eye from a saved page image (the ISPU tables are images in the official gazette). Not counted above.
- **[F]** fetch summary; **[S]** search snippet; **[T]** headline only. None of these may go on a page until re-checked.
- **Internal** our own repo files or probes.
- Quote IDs (CAMS1, LIT12, ...) point to the source register at the end, which gives each URL and saved file.

---

## Summary

1. **No open product measured 2026 the same way it measured 2015, 2019 and 2023.** CAMS added VIIRS fires to its fire emissions on 4 December 2025 and changed model cycle in May 2026 (planned for 12 May); its consistent reanalysis (EAC4) ends 31 December 2025. NASA's GEOS-CF record switches to a new version (v2) from August 2025. MERRA-2 is the only product that runs from 1997 to 2026 in one system, but for 1997 it uses monthly fire emissions and has no satellite aerosol over land. So season comparisons (question 1) must be made inside each product and reported as a range. A ranking claim should stand only where every eligible product agrees.
2. **There is more ground truth than the fire case found, but almost none in the fire belt for 2026.**
   - Singapore's historical hourly PM2.5 (NEA, data.gov.sg) now starts 1 April 2014, so 2015 is covered. The fire case had assumed March 2016.
   - AERONET sun photometers ran at Palangkaraya, Jambi and Pontianak in 2015, 2019 and 2026. They measure smoke through the whole column, not at nose height.
   - A calibrated 10-sensor network in Palangka Raya for August to October 2019 is open (CC BY 4.0).
   - OpenAQ (29 Oct 2026): eight low-cost sites in Sumatra, none reporting in Kalimantan or Papua. 37 AirGradient units are registered in Palangka Raya, 33 of them named "indoor", and none has data yet.
   - Malaysia's open air data are national monthly means only. BMKG's page shows only the current day's hourly readings (a university note, GND15 [S]). The national ISPU portal has no open download.
3. **Do models miss smouldering peat? Published evidence points both ways, so it must be tested per product.**
   - Pointing to "too low": studies scaled fire emissions up by 1.36–3.00 to match observations. Field emission factors for peat PM2.5 (28 g/kg) are about three times what GFED4 assumes (9.1). GEOS-CF under-read aerosol over Indonesia in 2019.
   - Pointing to "too high": CAMS EAC4 read 35% high on days above 100 µg/m³ in Palangka Raya in 2019, and a wider evaluation found CAMS 24% high on average in fire-affected areas.
4. **Satellites go blind under the thickest smoke.** In 2015, MODIS's main aerosol retrieval took heavy smoke for cloud and missed up to AOD 3.0 per 0.5° box, and its look-up table stops at AOD 5. Carbon monoxide (TROPOMI) and the UV aerosol index (OMI) still see the smoke, but they measure the whole column of air, not the air people breathe.
5. **Separating smoke from ordinary pollution.** Published studies ran their models with and without fire emissions, or subtracted the observed level of months or weeks without fire. Open products publish no no-fire run. The practical routes with open data are:
   - the anomaly against the same calendar days of quiet years, inside each product;
   - the smoke species (organic and black carbon) where a product carries them;
   - carbon monoxide as a tracer.
6. **Standards.**
   - Indonesia's 24-hour PM2.5 standard is 55 µg/m³ (PP 22/2021, Lampiran VII).
   - WHO's 2021 24-hour guideline is 15 µg/m³, as a 99th percentile (3–4 days a year above it are allowed).
   - ISPU's PM2.5 breakpoints are 15.5 / 55.4 / 150.4 / 250.4 µg/m³ (P.14/2020) [V\*]. So "above 55" means "Tidak Sehat" or worse.
   - Permen LH 5/2026 reportedly keeps 55/15 and sets its first emergency level at 255 µg/m³ over 24 hours. The source is an opinion piece; the regulation itself was not read.
7. **People.**
   - WorldPop R2025A gives age rasters for 2015–2030 at 1 km (CC BY 4.0, 5.2 MB per file): under-fives = bands 00 + 01; over-65s = bands 65 to 90+.
   - The repo's regency polygons are HDX COD-AB 2020 (CC BY-IGO): 522 units including lakes, with South Papua still under the old Papua code.
   - 1997 is outside WorldPop's range.
8. **VM.** About 20–27 GB of downloads for the core set, or 35–55 GB with satellite aerosol. Less than 3 GB stays after reducing to daily regency values. The waits are downloads and the Atmosphere Data Store queue, not computing.

---

## 1. What is known

### 1.1 How much smoke people breathed in past seasons (published)

All of these are model estimates unless marked as measurements. Several use WHO's **2005** 24-hour guideline of 25 µg/m³, not today's 15.

| Season | What was measured or modelled | Figure | Source |
|---|---|---|---|
| 2015 | People exposed to "unhealthy" PSI on at least half the days, Sep–Oct (WRF-Chem with FINN v2) | 69 million | LIT6 [V] |
| 2015 | People above WHO's then 24-hour guideline (25) on at least half the days, Sep–Oct | 217 million (PM2.5); 185 million (PM10) | LIT7 [V] |
| 2015 | People exposed per day, on average, to daily PM2.5 above 150 µg/m³ (WRF-Chem, fire run) | 20 million | LIT24 [V] |
| 2015 | People above 25 µg/m³ on at least one in two days, Aug–Oct | 66.5 million | LIT25 [V] |
| 2015 | Population-weighted smoke PM2.5, Indonesia, Malaysia and Singapore (GEOS-Chem adjoint, GFAS +50%) | ~60 µg/m³ | LIT5 [V] |
| 2015 | Singapore, measured mean PM2.5, Sep–Nov | 52 µg/m³ (model 45) | LIT8 [V] |
| 1997 | Fire-derived PM2.5 over Sumatra and Borneo (two models) | +50–200 µg/m³; +50–150 days over WHO interim target 2 (50 µg/m³) | LIT37 [V] |
| 1997 vs 2015 | Fire carbon emitted, Sep–Oct | 2015 was "only a quarter" of the 866 Tg C estimate for 1997 | LIT34 [V] |
| 1997 | Measured daily PM10 maxima, Malaysia | 458 (Kuala Lumpur), 852 (Kuching), 148 (Kota Bharu) µg/m³ | LIT39 [V] |
| 1960–2015 | Airport visibility, Sumatra and Kalimantan | 2015 "among the worst episodes on record" | LIT38 [V] |
| 2019 | Palangka Raya, calibrated sensor network, Aug–Oct | AQI above 500 on several days; one "good" day | GRO10 [V] |
| 2019 | Palangka Raya, CAMS EAC4 | "amongst the highest since ... 2015" | GRO6 [V] |
| 2023 | — | Nothing published found in this pass | gap |

Quotes:
- LIT6 [V] "We calculate that high particulate matter concentrations from fires during Fall 2015 were responsible for persistent exposure of 69 million people to unhealthy air quality conditions."
- LIT7 [V] "We find that 185 million people were persistently exposed to [PM10] higher than the WHO 24-hr guidelines and 217 million people exposed to [PM2.5] higher than the WHO 24-hr guidelines (Figure S4)."
- LIT24 [V] "In 2015 fires resulted in an average of 20 million people being exposed to a daily PM2.5 concentration > 150 µg m−3"
- LIT25 [V] "66.5 million people being exposed to daily PM2.5 concentrations > 25 µg m−3 for at least one in two days during August–October"
- LIT5 [V] "we estimate ∼60 μg m−3 of population-weighted smoke PM2.5 exposure and 100 300 premature deaths across Indonesia, Malaysia, and Singapore due to extreme haze in 2015."
- LIT37 [V] "In 1997, both models show two distinct areas of fire-derived PM2.5 over Sumatra and Borneo with concentrations elevated by 50–200 μg/m3 and with increases of 50–150 days over the WHO interim targets."
- LIT34 [V] (Huijnen et al. 2016) "represents only a quarter of the most recently reported11 estimate of 866 Tg C calculated for the extreme Sept-Oct 1997 fires in the same region"
- LIT39 [V] "Mean daily particulate matter less than 10 microns (PM 1 0) levels reached 458µglm3, 852µg/m3, and 148µg/m3 in Kuala Lumpur, Kuching and Kota Bharu respectively."
- LIT38 [V] (Field et al. 2016, PNAS significance statement) "Longer-term records of airport visibility in Sumatra and Kalimantan show that 2015 ranked among the worst episodes on record."
- GRO10 [V] "There are several days where the AQI for Palangka Raya exceeds even the maximum ‘extreme’ value of 500, and only for 1 day during the August to October 2019 fire season was Palangka Raya classified as having ‘good’ air quality."
- GRO6 [V] "Despite the El Niño itself being relatively weak, the modelled data shown in Fig. 1 suggests that the surface level PM2.5 concentration around Palangka Raya was amongst the highest since the strong El Niño year of 2015."

### 1.2 2026: dated readings already published

These are what the news reported, with the reported date and hour. Most are **one hour's reading**, not a 24-hour mean, so they cannot be set against the 24-hour standard. News reports pick extremes. Several mix up the ISPU index with µg/m³.

| Place | When (as reported) | Reading | Reported source | ID |
|---|---|---|---|---|
| Palangka Raya | Sun 11 Oct, 18:00 WIB | ISPU 414, "berbahaya" | ISPUnet (KLH) | NEWS2 [V] |
| Palangka Raya | Wed 14 Oct, 12:00 WIB | 2,512 µg/m³; "37 hari berturut-turut" hazardous | BMKG, via Polri news citing CNN Indonesia | NEWS25, NEWS7, NEWS8 [V] |
| Palangka Raya | Thu 15 Oct, 07:00 WIB | 844.6 µg/m³ | BMKG | NEWS1, NEWS23 [V] |
| Palangka Raya | Tue 20 Oct, 10:00 WIB | 1,907 (µg/m³ implied) | BMKG Tjilik Riwut forecaster | NEWS3, NEWS4 [V] |
| Palangka Raya | 25 Oct (article 11:18 WIB) | 976 µg/m³ | BMKG | NEWS6 [V] |
| Palangka Raya | Forecast for 26–27 Oct | mean 1,021.8 µg/m³ (Banjarmasin 152.0; Samarinda 29.4) | BMKG forecast | NEWS5 [V] |
| Pekanbaru | Tue 6 Oct, 00:00–06:00 WIB | 212.5 to 298.7 µg/m³ | BMKG | NEWS26, NEWS13 [V] |
| Pekanbaru | Sun 25 Oct, 13:00 WIB | 8.5 µg/m³ (after rain) | BMKG | NEWS14 [V] |
| Jambi city / Palembang | Tue 20 Oct, 04:00 WIB | 462.1 (Kota Jambi); 349.7 (Musi 2, Palembang); 279.9 (Talang Betutu) µg/m³ | BMKG page | NEWS27, NEWS9, NEWS10 [V] |
| Palembang / PALI | Sat 24 Oct (morning) | 380 / 405 µg/m³ | DLH Sumsel ISPU report | NEWS28, NEWS11 [V] |
| Kota Jambi | Sat 24 Oct, 08:00 WIB | "ISPU 423", "PM2.5 sebesar 423" (an index value reported as a concentration) | City screen | NEWS12, NEWS24 [V] |
| Pontianak | Tue 13 Oct, 22:00 | 374 µg/m³ (US AQI 597) | IQAir; its terms forbid reuse, so quote only as reported | NEWS15 [V] |
| South Sulawesi | 13 Oct | Merauke's smoke carried to South Sulawesi | BMKG forecaster | NEWS16 [V] |
| South Papua | 13 Oct | Schools online in Boven Digoel, Mappi and Asmat | CNN Indonesia | NEWS17 [V] |

Quotes:
- NEWS1 [V] (Kompas.com, 15 Oct 2026) "Berdasarkan data Badan Meteorologi, Klimatologi, dan Geofisika (BMKG) pada pengamatan pukul 07.00 WIB, konsentrasi partikel terhirup (PM2.5) di Kota Palangka Raya menyentuh angka 844,6 µg/m³."
- NEWS2 [V] "berdasarkan pantauan Indeks Standar Pencemaran Udara (ISPUnet) kualitas udara di Palangka Raya pada Minggu (11/10) pukul 18.00 WIB masuk dalam kategori berbahaya dengan indeks standar pencemaran udara mencapai mencapai 414."
- NEWS3 [V] (Prokalteng, 20 Oct 2026) "“Benar, kualitas udara hari ini tertinggi pada pukul 10.00 WIB,” kata Chandra saat dikonfirmasi, Selasa (20/10/2026)." NEWS4 [V] "Pada waktu tersebut, konsentrasi PM 2.5 melonjak drastis hingga mencapai angka 1.907."
- NEWS25 [V] (Tribrata News) "Berdasarkan pantauan Badan Meteorologi, Klimatologi, dan Geofisika (BMKG) hari Rabu (14/10/26) pada pukul 12.00 WIB, kualitas udara di Palangka Raya masuk dalam kategori hitam atau berbahaya." NEWS7 [V] "Ini menandai 37 hari berturut-turut masyarakat Palangka Raya menjalani kegiatannya dengan kualitas udara berbahaya." NEWS8 [V] "Hal ini ditunjukkan dengan angka konsentrasi partikulat PM2.5 yang berada pada 2.512 µg/m3."
- NEWS5 [V] (Kompas TV) "Nilai prakiraannya mencapai rata-rata 1.021,8 mikrogram per meter kubik."
- NEWS6 [V] (Beritasatu, 25 Oct 2026) "Berdasarkan data Badan Meteorologi, Klimatologi, dan Geofisika (BMKG), konsentrasi partikulat halus PM2.5 di Palangka Raya mencapai 976 mikrogram per meter kubik."
- NEWS26 [V] (Riau Aktual) "Kualitas udara di Kota Pekanbaru kembali memburuk pada Selasa (6/10/2026) pagi." NEWS13 [V] "Berdasarkan pemantauan BMKG, konsentrasi PM2.5 di Pekanbaru sejak pukul 00.00 hingga 06.00 WIB berada pada rentang 212,5 hingga 298,7 µg/m³."
- NEWS14 [V] (Riau News, 25 Oct 2026) "konsentrasi Particulate Matter 2.5 (PM2.5) di Pekanbaru tercatat sebesar 8,5 mikrogram per meter kubik (µg/m³) pada pukul 13.00 WIB."
- NEWS27 [V] (Sumeks; the typo "Jamb" is the source's) "Kualitas udara di PALEMBANG dan Jamb masih masuk kategori berbahaya berdasarkan data konsentrasi partikulat PM2.5 pada Selasa, 20 Oktober 2026, pukul 04.00 WIB." NEWS9 [V] "Kota Jambi mencatat konsentrasi tertinggi sebesar 462,1 mikrogram per meter kubik (µg/m³), sedangkan Musi 2 Palembang mencapai 349,7 µg/m³." NEWS10 [V] "Musi 2 mencapai 349,7 µg/m³, sementara Talang Betutu mencatat 279,9 µg/m³."
- NEWS28 [V] (IDN Times) "Kualitas udara di sejumlah wilayah Sumatra Selatan (Sumsel) masih berada pada kategori tidak sehat hingga berbahaya, Sabtu (24/10/2026) pagi." NEWS11 [V] "Konsentrasi PM2,5 di Palembang tercatat sebesar 380 mikrogram per meter kubik, sedangkan di PALI mencapai 405."
- NEWS12 [V] (Halojambi, 24 Oct 2026) "Data yang sama memperlihatkan konsentrasi PM2.5 sebesar 423, sementara PM10 tercatat 287."
- NEWS15 [V] (Pontianak Post) "Data IQAir AirVisual pada Selasa (13/10) pukul 22.00 waktu setempat mencatat indeks kualitas udara (AQI⁺ US) mencapai 597, dengan konsentrasi polutan utama PM2.5 sebesar 374 mikrogram per meter kubik (µg/m³)."
- NEWS16 [V] (Kompas.com, 13 Oct 2026) "Prakirawan Badan Meteorologi, Klimatologi, dan Geofisika (BMKG) Rizky Yuda mengatakan, asap kebakaran hutan dan lahan (karhutla) di Merauke, Papua Selatan, terbawa angin hingga Sulawesi Selatan (Sulsel)."
- NEWS17 [V] (CNN Indonesia, 13 Oct 2026) "Kegiatan belajar mengajar di tiga kabupaten yakni Kabupaten Boven Digoel, Mappi, dan Asmat, dilakukan secara daring akibat kabut asap karhutla."

**Across borders in 2026 (question 2).**
- ASMC, September review: GND11 [V] "Moderate to dense transboundary smoke plumes were seen originating from hotspots in large part of Kalimantan, with plumes drifting into Malaysia, Singapore and the Philippines (Figures 6, 7 and 8)." and GND12 [V] "Notably, Sumatra, Kalimantan and Viet Nam each recorded their highest September hotspot counts in five years (Figures 2 and 3)." ASMC maps "Number of days with moderate to dense smoke haze" per month (GND13 [V]), but only as an image.
- Indonesian Wikipedia (a secondary source; its primary sources must be checked before any page use):
  - Singapore, NEWS18 [V]: "Pada 4 September 2026 pukul 07.00, Wilayah Tengah mencatat PSI sebesar 101 ... Ini adalah pertama kalinya sejak Oktober 2023 angka PSI menyentuh kategori 'Tidak Sehat'."
  - Brunei, 1 Sep 16:00, NEWS19 [V]: "Brunei-Muara mencatat 215 PSI, 168 di Tutong, 211 di Belait, dan 164 di Temburong."
  - Sarawak, 21 Aug, NEWS20 [V]: "Serian mencatat Indeks Pencemaran Udara (IPU) tertinggi di Sarawak yaitu sebesar 242 pada pukul 6 pagi ini".
  - Papua New Guinea as a second source, NEWS21 [V]: "Negara Papua Nugini juga mengalami bencana karhutla hingga menjadi sumber kabut asap yang menyelimuti beberapa provinsi di Indonesia bagian timur seperti Maluku, Sulawesi dan Papua."
- Singapore's highest hour in 2015 (English Wikipedia; NEA's historical file can confirm it): NEWS22 [V] "On 19 October 2015, the 1-hour PM2.5 concentration reached a record high of 471μg/m3 for the West region at 11 p.m."

**Internal context (the fire case, not this track's result).**
- `docs/fire-haze/story.md` counts about 304,000 VIIRS detections from 1 August to 16 October 2026 on Indonesian land west of 119°E, against about 429,000 in 2015.
- The case's study area excludes Papua ("Papua is not in the study").
- Detections east of 119°E for 2015, 2019, 2023 and 2026 are on the laptop in `cases/fire-haze/data/season-2026-scan/east/`. They come from the 17 October scan and are unpublished.

### 1.3 How published studies separated smoke from ordinary pollution

**With and without fire emissions (model runs).**
- Crippa et al. 2016, LIT10 [V]: "We quantify the contribution of wildfires in degrading air quality by comparing simulations including fire emissions and an analogous run without fires."
- Kiely et al. 2020, LIT19 [V]: "The contribution of fires to PM concentrations is calculated as the difference between the simulations with and without fire." Kiely also filled the rest of the year with the no-fire run, LIT28 [V]: "PM2.5 from August from the simulation with no fires was used to represent January to July and November to December."
- Without fires, the 2015 model still had 73 million city people above WHO's guidelines (LIT11 [V]). That is why counts against WHO's level need a smoke-only version (section 3).

**Adjoint sensitivities times emissions.** Koplitz et al. 2016 multiplied GEOS-Chem adjoint sensitivities by GFAS emissions, which they scaled up by 50%. LIT2 [V]: "Somewhat arbitrarily, we instead scale the GFAS emissions up by 50%, which produces model results that better match surface observations during 2015 (section 2.2)."

**Anomaly against a fire-free period (observations).**
- Koplitz at Singapore, LIT42 [V]: "Time series of observed daily smoke PM2.5 concentrations in Singapore from the National Environment Agency (NEA; www.nea.org) for 1 July–31 October 2015." With LIT3 [V]: "Non-smoke PM2.5 has been removed from the time series by subtracting the average observed PM2.5 concentrations during June, before the onset of the haze event."
- Kiely 2020 at every monitor, LIT20 [V]: "To estimate the PM concentrations from fire at each measurement location we subtract the background PM concentration during months with little fire (months when PM2.5 fire emissions are <0.1 Tg month−1 across Indonesia)."
- Liu et al. 2020 extended observed smoke PM2.5 at Singapore back to 2003. LIT31 [V]: they converted NEA's PSI to PM2.5 "from the Singapore National Environment Agency (NEA) to 2010 by converting Pollution Standards Index (PSI) observations to PM2.5." LIT32 [V]: "To further extend the record back to 2003, we train a multi-variate regression model of monthly mean NEA PM2.5 observations using visibility, air temperature, wind speed, and rainfall observations from the Singapore Changi airport, available from NOAA Global Summary of the Day (GSOD)."

**Carbon monoxide as a tracer.**
- Huijnen et al. 2016, SAT12 [V]: CO offers "a much stronger contrast with the undisturbed atmosphere compared to CO2".
- Nechita-Banda et al. 2018, SAT10 [V]: "CO is converted to CO2 with a lifetime of one to three months in the atmosphere, which makes it very suitable for detecting emissions from widespread fires." SAT11 [V]: "CO emitted over typically cloudy areas, such as Indonesia and Papua, is likely to be observed while it is transported away from the emission location."
- CAMS's own 2015 evaluation found its CO columns agreed with IASI and MOPITT (CAMS20 [V]), while it located errors in GFAS's emissions by province (CAMS18 [V]): "Figure 4.1.4 suggests a net positive bias in GFAS CO emissions over Indonesia, mostly attributed to Sumatra, while there negative biases in emissions appear over Borneo and West Papua."

**What can be done with open data and no model runs of our own.** No open product publishes a no-fire run. That leaves four routes:
1. **Anomaly inside each product.** Smoke excess = the day's PM2.5 minus the median of the same calendar days (±7) in quiet years, from the same product. This is the model version of Koplitz's and Kiely's observation method.
2. **Smoke species.** MERRA-2 carries organic and black carbon at the surface (OCSMASS, BCSMASS). GEOS-CF v2 carries PM2.5 from primary organic, secondary organic and black carbon. GEOS-CF v1 carries only total PM2.5, plus organic and black-carbon AOD. CAMS publishes total PM2.5 at the surface, and organic and black-carbon AOD as separate fields.
3. **Carbon monoxide anomaly** (TROPOMI, from 30 April 2018). It identifies smoke days and checks the other two routes. Converting it to µg/m³ at the surface is too uncertain for a headline number.
4. **The observed anomaly at Singapore** (NEA, from April 2014) and at Palangka Raya in 2019 (the sensor network). These are the only places where any method can be scored against measurements.

### 1.4 Smouldering peat and fire-radiative-power emissions

**Why peat is under-counted.**
- Koplitz, LIT4 [V]: "Peat fires can smolder in the subsurface for weeks to months after ignition, often at temperatures too low to be detected accurately from space (Tansey et al 2008)."
- Nechita-Banda, LIT36 [V]: "Most importantly, the degree to which fires consume peat challenges the emission models as the depth of burning cannot be easily estimated using remote sensing data." And LIT35 [V]: "Over Indonesia and elsewhere, estimated emissions are affected by substantial errors due to frequent cloud cover inhibiting detection, and limited knowledge of biome distribution and emission factors."
- Kiely 2019, LIT18 [V]: "Burned area may be underestimated in Southeast Asia due to extensive cloud cover (Ge et al., 2014)." Kiely 2020 cites Liu et al. 2020, LIT26 [V]: "Liu et al (2020) suggest thick haze in Indonesia in 2015 prevented detection of fires and that MODIS burned area may be underestimated by 93%."

**Published corrections.**
- Kaiser et al. 2012 recommended ×3.4 for GFAS organic and black carbon, and Koplitz chose ×1.5 instead. LIT1 [V]: "Based on comparisons with satellite AOD, Kaiser et al (2012) recommended scaling GFAS OC and BC emissions by a global factor of 3.4."
- Across studies, LIT12 [V]: "Previous studies underestimate measured and aerosol optical depth (AOD) or PM and scale particulate fire emissions from global fire emissions inventories or simulated fire-derived aerosol by a factor of 1.36–3.00 in order to match observations"
- Emission factors, LIT14 [V]: "found that EFs for tropical peat fires could be underestimated by a factor of three". Wooster et al. 2018, LIT33 [V]: "our mean in situ derived EFPM2.5 for these extreme tropical peatland fires (28 ± 6 g·kg−1) is far higher than current emissions inventories assume, resulting in our total PM2.5 emissions estimate (9.1 ± 3.5 Tg) being many times higher than GFEDv4.1s, GFASv1.2 and FINNv2, despite our lower fuel consumption."
- Kiely 2019, LIT13 [V]: "We estimate primary PM2.5 ... emissions from fires across Sumatra and Borneo during September–October 2015 were 7.33 Tg, a factor 3.5 greater than those in the Fire Inventory from NCAR (FINNv1.5), which does not include peat burning." Their model still read low, LIT17 [V]: "The WRF-chem model underestimated PM concentrations measured in Indonesia and Malaysia during August–October 2015, both with FINNv1.5 emissions (fractional bias = −0.7) and with a combination of FINN vegetation emissions and GFED4s peat emissions (fractional bias = −0.35)."

**Which inventory fits best.** Liu et al. 2020, LIT30 [V]: "Indeed, we find that modeled smoke PM2.5 using GFASv1.2, which adjusts for fires obscured by clouds and thick haze and accounts for peatland emissions, is most consistent with observations in Singapore, as well as in Malaysia and Indonesia."

**The products this case would use.**
- GEOS-CF (QFED fires): Keller et al. 2021, GCF1 [V]: "GEOS‐CF tends to underestimate AOD related to strong wildfires events, such as over Canada during the summers of 2018 and 2019, the US in 2018, or Indonesia in 2019 (Figure 15)." GCF2 [V]: "This points to a potential underestimation of severe wildfire emissions by QFED, possibly due to the thick smoke obscuring fires from satellite detection (Eck et al., 2019; Liu et al., 2020)." Globally, GCF4 [V]: "GEOS‐CF v1.0 generally overestimates aerosols by 20%–50% due to known issues in GEOS‐Chem v12.0.1 that have been addressed in later versions."
- CAMS (GFAS fires), near the fires: Grosvenor et al. 2024, GRO2 [V]: "For days when city-wide means exceed 100 µg.m-3 according to the PA data, the CAMS EAC4 model provides higher values by a mean of 35%, whilst for days when the measured concentration was <100 µg . m−3 they are far closer (on average 5% lower)." GRO3 [V]: "Roberts and Wooster41 focusing more on fire affected areas found that CAMS data both over and underestimated PM2.5 concentrations depending on the year, by up to 56% and 38% respectively, and overall overestimated surface level PM2.5 mass concentrations by on average by 24%."
- CAMS in 2015, aerosol against AERONET, CAMS17 [V]: "Note low bias in tropical regions and especially South East Asia in October (missing fire plumes?)."

**Reading.** "Models miss smouldering peat" holds for some inventories and some years, not for CAMS EAC4 near Palangka Raya in 2019. The case should test the direction for each product it uses (checks S-2 and S-3 below), and not assume it.

### 1.5 Where satellite retrievals go blank

**AOD (aerosol optical depth: how much the haze dims sunlight through the whole column).**
- Shi et al. 2019, on MODIS in 2015, SAT3 [V]: the errors came from "an overly zealous set of masks that mistook heavy smoke plumes for clouds and/or inland water". SAT4 [V]: "The final results show that the operational DT algorithm had missed approximately 0.22 of the regional mean AOD, but as much as AOD = 3.0 for individual 0.5◦ grid boxes." SAT5 [V]: "The pre-calculated LUT only extends to AOD of 5.0 (at 0.55 µm)." SAT6 [V]: "both aerosol products (DT and DB) from MODIS have problems retrieving a complete image of AOD when optically thick smoke exist."
- MAIAC (1 km MODIS), SAT1 [V]: "At 1 km resolution, brightness and spatial contrasts of smoke plumes can be high, leading to competition between smoke and cloud detection." It claims, SAT2 [V]: "MAIAC provides aerosol retrievals for most smoke plumes with minimal cloud leak."
- CAMS's 2015 evaluation flagged the same risk for its satellite checks, CAMS19 [V]: "satellite retrieved values, if smoke plumes are incorrectly classified as clouds".

**What still sees the smoke.**
- UV, SAT7 [V]: "Although optically thick smoke looks very similar to clouds throughout most of the visible spectrum, smoke and clouds appear very different at both shorter (ultraviolet, UV) and longer (near-IR, NIR) wavelengths."
- CO (TROPOMI), SAT8 [V]: "These measurements provide carbon monoxide (CO) total column densities over land, which for clear sky conditions are highly sensitive to the tropospheric boundary layer." SAT9 [V]: "For cloudy atmospheres over land and ocean, the column sensitivity changes according to the light path through the atmosphere."
- Fires themselves, ASMC's hotspot page, GND14 [V]: "Hotspots may go undetected due to cloudy conditions or partial satellite pass."

**1997.** The satellite record is the Earth Probe TOMS aerosol index, used by Jayachandran for the 1997 health study.
- SAT13 [V]: "The measure of air pollution is the aerosol index from the Earth Probe Total Ozone Mapping Spectrometer (TOMS), a satellite-based monitoring instrument."
- SAT14 [V]: "The TOMS index has been found to quite closely track particulate levels measured by ground-based pollution monitors (Hsu et al. 1999)."

### 1.6 How closely models have matched the ground

| Where, when | Model | Daily match | Bias | Source |
|---|---|---|---|---|
| Singapore, Sep–Nov 2015 | WRF-Chem + FINN v2 | R = 0.55 (daily), 0.45 (hourly) | NMBF −0.15 | LIT8, LIT9 [V] |
| Singapore (and Pekanbaru PM10), 2015 | WRF-Chem, four fire inventories | r = 0.47–0.73 at Singapore; 0.60–0.73 at Pekanbaru | FB −0.7 to −0.35 across sites | LIT41, LIT43, LIT17 [V] |
| Singapore, 2003–2016, monthly smoke PM2.5 | GEOS-Chem adjoint, five inventories | r = 0.64–0.84 | — | LIT29 [V] |
| Malaysia and Indonesia, 2004–2015 | WRF-Chem, fire-derived PM against observed anomaly | r = 0.43 | NMBF 0.14 | LIT23 [V] |
| Malaysia, 2018–2020, hourly | CAMS global forecast | CSI 31%, R² 0.36 | — | LIT40 [S] (full text blocked to our downloader) |
| Palangka Raya, Aug–Oct 2019, sensor network | CAMS EAC4 | — | +35% on days above 100; −5% below | GRO2 [V] |

Quotes not given above:
- LIT9 [V] "During this period, the temporal variability of PM2.5 shows a correlation coefficient (R) of 0.45 between hourly observations and simulated values (R = 0.55 for daily mean concentrations, Table S3 and Fig. 2b)."
- LIT41 [V] "The Pearson’s correlation (r) for panel (a) is 0.47, 0.73, 0.52 and 0.50 and for panel (b) is 0.63, 0.60, 0.65 and 0.73 for FINN, FINN+GFEDpeat, FINNpeat and FINNpeatSM, respectively." (panel a: PM2.5 in Singapore; panel b: PM10 in Pekanbaru, LIT43 [V].)
- LIT29 [V] "modeled monthly smoke PM2.5 in Singapore from 2003-2016 correlates with observed smoke PM2.5, with r ranging from 0.64-0.84 depending on the inventory."
- LIT23 [V] "Across all years, the simulation of fire-derived PM is unbiased (NMBF = 0.14) and the model has reasonable skill in simulating the temporal variability at each site (r = 0.43)"
- LIT40 [S] (Tan, Latif & Ashfold 2023, AAQR) "Performance was generally weaker (CSI = 31%, R2 = 0.36) than reported in other studies focused on other countries"
- The gap, in Grosvenor's words, GRO1 [V]: "Limited in-situ data often necessitates reliance on air quality models, like that of the Copernicus Atmosphere Monitoring Service, whose accuracy in extreme conditions is not fully understood."
- CAMS's own routine checks do not cover this region.
  - Its autumn 2019 report scores aerosol optical depth "based on daily AOD comparison (Aeronet V3 level 1.5 data) in four world regions [East-Asia (blue); Europe (red); North Africa (green); North America (purple)] for the o-suite." (CAMS23 [V]). Southeast Asia is not among them.
  - Its 2015 report scored PM2.5 against European stations only (Airbase).
  - For CO in 2019, CAMS22 [V]: "The o-suite run shows a growing positive bias on the 4th forecast day over the fire active areas in Indonesia and Central Africa".

---

## 2. The data

### 2.1 Modelled and satellite products

"Box" means Indonesia plus its neighbours: 94.5–141.5°E, 11.5°S–7.5°N. "Season" means 1 July to 31 October (123 days; see 3.1). Sizes are raw transfers for one season over the box, then what stays after reducing to daily values.

| Product | What it is | Grid, time step | Years | 2026? | Access | Size per season (raw → kept) | Licence | Questions |
|---|---|---|---|---|---|---|---|---|
| **CAMS global forecasts** (analysis = lead 0) | ECMWF IFS composition model; assimilates satellite data, incl. MODIS AOD (CAMS26 [V]: "fading impact of the initial assimilation of MODIS AOD and MODIS fire info on model performance"); fires from GFAS | 0.4° on the ADS grid; surface fields hourly; runs at 00 and 12 UTC, leads 0–120 h | 2015 → today | yes | ADS (terms accepted on the account); queued requests | ~344 MB (5 variables) → ~14 MB | CC BY 4.0 (CAMS10 [V]) | 1, 2, 6 |
| **CAMS EAC4** reanalysis | Same family, one fixed version | 0.75°, 3-hourly | 2003-01-01 → 2025-12-31 | no (updates twice a year, 4–6 months behind, CAMS8 [V]) | ADS | ~33 MB → ~4 MB; all 23 years ~0.8 GB | CC BY 4.0 (CAMS9 [V]) | 1 (2015/2019/2023), 6 |
| **CAMS GFAS** | Fire emissions from FRP; plume heights | 0.1°, daily (v1.4.2 also hourly) | v1.2: 2003 → 2025-12-31 (MODIS); v1.4.2: 2026-01-01 → (VIIRS + MODIS) | yes, new version | ADS | small | CC BY 4.0 | context; the seam check S-5 |
| **NASA GEOS-CF** replay | GEOS model + GEOS-Chem chemistry; fires from QFED (MODIS FRP) | 0.25°, hourly | v1: 2018-01-01 →; v2: 2025-08-04 → | yes (v2) | Anonymous S3 zarr `smce-geos-cf-public` (v1 `geos-cf-rpl.zarr`, v2 `geos-cf-v2-rpl.zarr`); chunks 663–744 h × 50 × 50 cells | ~0.7 GB raw (4 variables), ~1.2 GB read in whole chunks → ~29 MB | NASA open data (Internal: air-asean config "NASA GMAO, open, anonymous S3") | 1, 2, 6 |
| **MERRA-2** M2T1NXAER | GEOS aerosol reanalysis; assimilates MODIS AOD from 2000 | 0.5° × 0.625°, hourly | 1980 → (latest granule 2026-10-01 at probe time) | yes, about 4 weeks behind | Earthdata cloud OPeNDAP (works with our token); global daily file ~480 MB, subset ~1.7 MB/day for the box (6 variables) | ~210 MB (6 variables) → ~9 MB | NASA open data | 1 (incl. 1997), 2, 6 |
| **WashU ACAG** V6.GL.02.04 | Satellite AOD + GEOS-Chem, calibrated to monitors with a neural network | 0.01° and 0.1°, monthly and annual | 1998–2023 | no | Box links (browser); the AWS registry page now returns 404 | ~1 GB for the needed months at 0.1° | CC BY 4.0 (SAT17 [V]) | 6 (monthly check), context |
| **MODIS MAIAC** MCD19A2 v061 | AOD from Terra and Aqua MODIS | 1 km, per overpass; 17 tiles cover the box | 2000-02-24 → | yes (MODIS ends 2027) | LP DAAC (Earthdata) | 100 MB/day for the box; ~30 MB/day for 5 receptor tiles | NASA open data | 6 (blind spots) |
| **MCD19A2CMG** | MAIAC on a 0.05° grid | 0.05°, daily, global file | 2000 → | yes | LP DAAC | 53 MB/day global | NASA open data | 6 (optional) |
| **VIIRS Deep Blue** AERDB L2 / D3 | AOD from VIIRS (S-NPP from 2012, NOAA-20 from 2018) | L2 6 km swaths (~62 MB/day for the box); D3 1° daily (3.6 MB/day) | 2012-03-01 → | yes | LAADS (Earthdata) | D3: ~0.45 GB → small | NASA open data | 6 |
| **Sentinel-5P TROPOMI CO** | Total CO column, 5.5 × 7 km | per orbit, ~3 orbits a day over the box | 2018-04-30 → | yes | GES DISC L2 (~230 MB per orbit) or anonymous S3 `meeo-s5p` COGs (15–19 MB per orbit, range reads) | ~0.4–1 GB windowed → ~15 MB | Copernicus Sentinel data, free and open [S] | 6, smoke-day definition |
| **Sentinel-5P aerosol index** | UV absorbing aerosol index | same | 2018-04-30 → | yes | GES DISC L2 (~200 MB per orbit) | as CO | as above | 6 |
| **OMI UV aerosol index** OMAERUVd | UV aerosol index, AOD and SSA | 1°, daily | 2004-10-01 → (latest 2026-10-25) | yes | GES DISC | 0.6 MB/day | NASA open data | 6 (one instrument across 2015–2026) |
| **AIRS CO** (AIRS3STD v7) | Mid-troposphere CO | 1°, daily | 2002-08-31 → (latest 2026-10-26) | yes | GES DISC | 181 MB per daily file | NASA open data | 6 (optional, one instrument across 2015–2026) |
| **MOPITT CO** MOP03J V010 | CO | 1°, daily | 2000-03-03 → 2025-02-01 | **no** | LaRC ASDC | small | NASA open data | 2015 only |
| **TOMS Earth Probe AI** TOMSEPL3 | UV aerosol index | 1° × 1.25°, daily | 1996-07-22 → 2005-12-14 | no | GES DISC | tiny | NASA open data | 1997 |
| **ASMC** haze maps, reviews, hotspots | Monthly reviews since 2018; daily NOAA-20 hotspot coordinates; smoke-day maps as images | image maps | 2018 → (reviews) | yes | Website only. **Terms forbid robots** (GND9 [V]); personal and non-commercial informational use allowed (GND10 [V]) | — | NEA copyright | 2 (quoted by hand) |

Notes on the products:

**CAMS forecasts.** The system changes about once a year. CAMS2 [V]: "The CAMS global forecasting system is upgraded about once a year resulting in technical and scientific changes. The horizontal or vertical resolution can change, new species can be added, and more generally the accuracy of the forecasts can be improved." CAMS3 [V]: "Users looking for a more consistent long-term data set should consider using the CAMS Global Reanalysis instead". Further details:
- Upgrades are listed for April and November 2016, July 2017, April 2018, July 2019, October 2020, May and October 2021, June 2023, November 2024 and May 2026 (CAMS11 [V]).
- Model levels changed on 7 July 2019 (CAMS7 [V]). Surface fields are hourly (CAMS6 [V]).
- The request form offers only `type = forecast`, runs at 00 and 12 UTC, and leads 0–120 h. The variable names include `particulate_matter_2.5um`, `organic_matter_aerosol_optical_depth_550nm` and `black_carbon_aerosol_optical_depth_550nm` (probe 5.1-4).

**2026 is a different CAMS.**
- GFAS gained VIIRS. CAMS15 [V]: "Beginning on 4 December 2025, CAMS has added observations of active fires from the Visible Infrared Imaging Radiometer Suite (VIIRS) in its Global Fire Assimilation System (GFAS), marking the start of a gradual shift towards the post-MODIS era." CAMS4 and CAMS5 [V] give the archive split: v1.2 (MODIS) to 31 December 2025, v1.4.2 (VIIRS and MODIS) from 1 January 2026.
- Cycle 50R1 was timetabled for the 12 UTC run of 12 May 2026 (CAMS24 [V] "12 May 2026 12 50r1"; the page, last modified on 12 May (CAMS14 [V]), adds CAMS25 [V] "The timetable represents current expectations and may change in light of actual progress made."). A search snippet dates the switch to 12–13 May [S]. Among its changes: CAMS12 [V] "New GFAS emissions 1.4.2 (MODIS and VIIRS-based)" and CAMS13 [V] "Revision of hydrophilic growth of OM, SOA and fine mode nitrate". The second changes how smoke particles (organic matter) take up water, which affects modelled PM2.5 and AOD.
- MODIS is ending, CAMS16 [V]: "NASA plans to end data collection for Terra MODIS in January 2027 and for Aqua MODIS around September 2027".
- The fire case also found that GFAS's injection height is absent for 2015 (Internal: `cases/fire-haze/pipeline/ingest_cams.py`).

**EAC4.**
- It starts in 2003, so it cannot reach 1997. CAMS1 [V]: "For this reason, EAC4 is only available from 2003 onwards."
- The fire case's EAC4 parts (2012–2025) cover only 95–119°E and 9°S–6°N, and they are archived on GCS (do not restore). Papua needs a new pull.

**GEOS-CF.**
- The v2 time axis starts "hours since 2025-08-04 09:30:00" (GCF5 [V]); v1 starts "hours since 2018-01-01 00:30:00" (GCF6 [V]).
- v1 stores only total PM2.5 (`pm25_rh35_gcc`). v2 adds species: `pm25oc_rh35`, `pm25bc_rh35`, `pm25soa_rh35` and others.
- PM2.5 includes particle water at 35% relative humidity, GCF7 [V]: "Particulate matter with diameter less than 2.5 um mass at RH 35% (includes water) mass concentration in dry air".
- v2 changed physics, chemistry and emissions, GCF8 [V]: "GEOS-CF v2 includes improved atmospheric physics and chemistry, more recent emissions data, direct assimilation of satellite ozone data, and the addition of carbon dioxide (CO2) and methane (CH4) forecasts." Earth Engine's catalogue advises users "to treat the outputs of these two systems separately in their analyses" [S].
- Fires come from QFED, GCF3 [V]: "near real‐time MODIS observations of fire radiative power are used to constrain fire emissions, as produced by the Quick Fire Emissions Dataset (QFED) (Darmenov and Da Silva, 2015)."

**MERRA-2.**
- The PM2.5 formula, M2-1 [V]: "PM2.5 = DUSMASS25 + OCSMASS+ BCSMASS + SSSMASS25 + SO4SMASS* (132.14/96.06)". It has no nitrate, M2-2 [V]: "MERRA-2 does not include nitrate aerosol".
- Fire emissions change in 2010. M2-3 [V]: "From 2010, daily emissions of biomass burning OC, BC, and SO2 derive from the Quick Fire Emissions Dataset (QFED) version 2.4-r6 (Darmenov and da Silva 2015)." Before that, M2-4 [V]: "Between 1997 and 2009 we employ a scaled version of the MODIS burned-area based Global Fire Emission Dataset (GFED) version 3.1 monthly biomass burning emissions".
- There was no satellite aerosol over land before 2000. M2-5 [V]: "Note that AVHRR only provided AOD retrievals over the oceans." M2-6 [V]: "After 2000, we assimilate bias-corrected AOD derived from MODIS level-2 radiances, first from the Terra spacecraft (10:30 local solar time equator crossing) and after 2002 also from the Aqua spacecraft (13:30 local solar time equator crossing)."
- So **1997 in MERRA-2 is a model driven by monthly fire totals**. Its day-to-day smoke comes from the weather alone.

**WashU ACAG.**
- SAT16 [V]: "V6.GL.02.04 is recommended for users interested in our most state of the science global algorithm, and is available for 1998-2023".
- SAT18 [V]: "Note that these estimates are primarily intended to aid in large-scale studies."
- It is calibrated to ground monitors, which are very few in Indonesia. In haze months it rests on AOD, which goes blank under thick smoke (1.5), and on GEOS-Chem.

### 2.2 Which product reaches which season

"yes\*" means covered, with the change noted in the last column.

| Product | 1997 | 2015 | 2019 | 2023 | 2026 | Consistent across the years it covers? |
|---|---|---|---|---|---|---|
| CAMS forecasts (analysis) | — | yes\* (an older model cycle) | yes | yes | yes\* (VIIRS fires, cycle 50R1) | No: 11 upgrades listed from 2016 to 2026 |
| CAMS EAC4 | — | yes | yes | yes | — (expected around mid-2027) | Yes |
| GEOS-CF | — | — | yes (v1) | yes (v1) | yes (v2) | No: v1 → v2 in Aug 2025 |
| MERRA-2 | yes\* (monthly fires, no land AOD) | yes | yes | yes | yes (to ~1 Oct at probe time) | Mostly; fire inputs change in 2010 |
| ACAG (monthly) | — (starts 1998) | yes | yes | yes | — | Yes, within V6.GL.02.04 |
| MAIAC / VIIRS DB AOD | — / — | yes / yes | yes / yes | yes / yes | yes / yes | MODIS orbits drift; VIIRS from 2012 |
| OMI UV AI | — | yes | yes | yes | yes | One instrument; row anomaly reduces coverage |
| TOMS AI | yes | — | — | — | — | — |
| TROPOMI CO / AI | — | — | yes (RPRO v02.04) | yes | yes (OFFL v02.09.01) | Processor versions differ |
| MOPITT CO | — | yes | yes | yes | — (ends 2025-02-01) | Yes |
| AIRS CO | — | yes | yes | yes | yes | One instrument |
| Singapore NEA hourly PM2.5 | — | yes (from 2014-04) | yes | yes | yes (file to 30 Sep; API after) | Same network |
| AERONET Palangkaraya / Jambi / Pontianak | — | 85 / 48 / 78 days | 87 / 71 / 70 | 0 / 81 / 16 | 60 / 84 / 83 (to 21–27 Oct) | Daily L1.5 rows, Aug–Oct; see 5.1-23 |
| Palangka Raya sensor network | — | — | yes | — | — | One season |
| NOAA airport visibility (ISD/GSOD) | yes | yes | expected (not probed) | expected (not probed) | — (no 2026 files found) | Same stations |

### 2.3 Ground monitors to check against

| Source | Where | Years | Access | Licence | Use |
|---|---|---|---|---|---|
| **Singapore NEA, "Historical 1-hr PM2.5"** (data.gov.sg `d_6c0d5fc34838b12472475fdb73c0af29`) | 5 regions | 2014-04-01 → 2026-09-30 (GND2, GND3 [V]); updated 2026-10-20 (GND4 [V]); 109,584 rows, 3.3 MB | One CSV; the v1 API (`api.data.gov.sg/v1/environment/pm25?date=`) gives later days, one call per day | Singapore Open Data Licence v1.0 (Internal: fire case config) | **Pass/fail**: the clean site (S-1, S-3, S-4) and the cross-border measure (W-3) |
| **AERONET** (Palangkaraya, Jambi, Pontianak, Singapore, Sorong, Palu GAW, Makassar, Kupang ...) | Sun photometers; AOD through the whole column | 2015, 2019, 2026 at the fire-belt sites (2.2) | Web service, no login | Public domain, PI to be informed (SAT19, SAT20 [V]) | **Pass/fail** for satellite AOD and its blind spots (S-4); reported for models |
| **Palangka Raya sensor network** (King's College London, DOI 10.18742/25533376) | 10 PurpleAir sensors, with co-location and filter (MiniVol) data | Aug–Oct 2019 | figshare, 82 MB | CC BY 4.0 (GRO9 [V]) | **Pass/fail** near the fires for MERRA-2, GEOS-CF and CAMS forecasts (S-2). CAMS EAC4 against it is already published (GRO2), so it is not blind |
| **OpenAQ**, Indonesia (29 Oct 2026) | Sumatra: 8 low-cost sites (Palembang schools via Kopernik/AirGradient, Medan USU, a Clarity unit in West Sumatra labelled "Jakarta", two short HabitatMap sessions in Lampung); Kalimantan: 37 AirGradient units registered in Palangka Raya, 33 named "indoor", no data yet; Papua: none | Palembang 2025-10 → 2026-09/10 | API v3 (key in .env) | CC BY 4.0 (AirGradient, Kopernik, USU/BLES); CC0 (Clarity) | **Reported only**: low-cost sensors, short records, and indoor units are not ambient |
| **Malaysia** (DOSM/DOE on data.gov.my, `air_pollution`) | National monthly means of six pollutants | 2017-01 → 2024-12; PM2.5 empty in early months | API, no key | CC BY 4.0 (GND7 [V]) | **Not usable as a daily clean test**: monthly and national (GND5, GND6 [V]). Hourly APIMS data only by request [S] |
| **Brunei** (Department of Environment, Parks and Recreation) | 4 stations (per IQAir [S]) | — | No open archive found | — | Not usable; one AirGradient unit in Belait since 2026-09-11 (OpenAQ) |
| **BMKG** PM2.5 (Palangka Raya Tjilik Riwut, Pekanbaru, Kubu Raya, Palembang Musi 2 and Talang Betutu, Jambi, Palu GAW ...) | Reference-type monitors | Live only: the page shows the current day, 00:00–23:00 (GND15 [S]) | BMKG's terms forbid scraping (repo rule); figures quoted by hand with dates | Not open | **Reported** (dated readings, 1.2). A formal data request is the only route to history |
| **KLH ISPU** (ISPUnet) | National network, incl. Palangka Raya (NEWS2) | — | `ispu.kemenlh.go.id` is a script-rendered page with no data in its HTML (probe 5.1-20) | Not stated | **Reported** (quoted by hand) |
| **NOAA airport visibility** (ISD hourly, GSOD daily): Pekanbaru 96109, Palangkaraya 96655, Pontianak 96581, Jambi 96195, Palembang 96221, Banjarmasin 96685 | Airports | 1997, 2015 files exist (~80 KB a year in GSOD); ISD hourly to 2025; **no 2026** | Anonymous | NOAA open data (WMO Resolution 40 limits on commercial reuse do not apply to this non-commercial site) | **Reported**: the only observation that reaches 1997 (LIT38 used it) |
| **Bukit Kototabang GAW** (BMKG, West Sumatra highlands) | Aerosol optics (CATCOS since 2012); a BAM PM2.5 record from 2021 is mentioned [S] | — | WDCA/EBAS (unverified) | — | Not pursued in this pass |

### 2.4 Standards

| Standard | 24-hour PM2.5 | Annual PM2.5 | Source |
|---|---|---|---|
| Indonesia, PP 22/2021, Lampiran VII | **55 µg/m³** | 15 µg/m³ | STD1–STD3 [V] |
| WHO 2021 guideline | **15 µg/m³** (99th percentile: 3–4 days a year above it are allowed) | 5 µg/m³ | STD4–STD6 [V] |
| WHO interim targets 1–4 | 75 / 50 / 37.5 / 25 | 35 / 25 / 15 / 10 | STD5 [V] |
| ISPU (PermenLHK P.14/2020), 24-hour PM2.5 breakpoints | ISPU 50 = 15.5; 100 = 55.4; 200 = 150.4; 300 = 250.4; >300 up to 500 | — | [V\*] page 10 of the gazette |
| ISPU categories | Baik 1–50 (green); Sedang 51–100 (blue); Tidak Sehat 101–200 (yellow); Sangat Tidak Sehat 201–300 (red); Berbahaya ≥301 (black) | — | [V\*] page 14; category names STD7 [V] |
| Permen LH/BPLH 5/2026 (set 12 May, public 4 June 2026) | Keeps PP 22/2021's 55 and 15; the first emergency level ("peringatan dini") at **255 µg/m³ over 24 h** | — | STD10, STD11 [V], from an opinion piece; the regulation itself not read |

Quotes:
- STD1 [V] (the scanned annex; "pglm3" is µg/m³ in a poor text layer) "Partikulat debu .2,5 24 jam 55 pglm3 aktif kontinu". STD2 [V] "1 tahun 15 uglms aktif kontinu". STD3 [V] "pglms = konsentrasi dalam mikrogram per meter kubik".
- STD4 [V] "Table 0.1. Recommended AQG levels and interim targets". STD5 [V] "PM2.5, µg/m3 Annual 35 25 15 10 5 24-houra 75 50 37.5 25 15". STD6 [V] "99th percentile (i.e. 3–4 exceedance days per year)."
- STD7 [V] "a. kategori baik; b. kategori sedang; c. kategori tidak sehat; d. kategori sangat tidak sehat; atau e. kategori berbahaya."
- STD8 [V] "setiap jam selama 24 (dua puluh empat) jam untuk parameter partikulat (PM2,5); dan" (PM2.5 ISPU is published every hour). STD13 [V] (OCR of the annex) "Hasil perhitungan ISPU parameter partikulat (PM25) disampaikan tiap jam selama 24 jam."
- STD9 [V] "Dalam hal hasil penjaminan mutu menunjukkan data valid sebesar ≥75% (lebih besar atau sama dengan tujuh puluh lima persen), data digunakan sebagai dasar penentuan kategori ISPU." This 75% rule is the basis proposed for daily completeness (3.1).
- STD10 [V] "Pasal demi pasal dalam Permen LH 5/2026 terus merujuk baku mutu pada Lampiran VII Peraturan Pemerintah Nomor 22 Tahun 2021 : 55 mikrogram per meter kubik untuk PM2,5 harian, 15 mikrogram per meter kubik untuk tahunan."
- STD11 [V] "Status peringatan dini, tingkatan paling ringan dari tiga jenjang darurat, baru ditetapkan ketika PM2,5 di satu atau lebih stasiun pemantauan mencapai 255 mikrogram per meter kubik dalam 24 jam"
- STD12 [V] "Indeks Standar Pencemar Udara (ISPU)—indeks komunikasi risiko yang sudah dipakai pemerintah sejak Permen LHK Nomor 14 Tahun 2020—membagi kualitas udara dalam lima kategori". P.14/2020 is therefore taken as still in force. A search found no repeal, but the new regulation's closing clauses were not read.

**For the page.** "Above Indonesia's daily standard (55 µg/m³)" is the same as an ISPU day of "Tidak Sehat" or worse, if the day's mean were reported. "Berbahaya" begins above 250.4 µg/m³.

### 2.5 People and boundaries

**WorldPop R2025A age and sex structures** (DOI 10.5258/SOTON/WP00842, POP2 [V]).
- POP1 [V]: "Estimates of total number of people per grid square broken down by gender and age groupings (including 0-1 and by 5-year up to 90+) in 2026 for Indonesia, R2025A version v1."
- Licence, POP3 [V]: "WorldPop datasets are licensed under the Creative Commons Attribution 4.0 International License".
- Files: `idn_{f,m,t}_{age}_{year}_CN_1km_R2025A_UA_v1.tif` at 5.2 MB each; `t` = both sexes.
  - Under-fives = `t_00` (0–12 months) + `t_01` (1–4 years).
  - Over-65s = `t_65` + `t_70` + `t_75` + `t_80` + `t_85` + `t_90` (90 and over).
  - That is 8 files a year, ~42 MB a year, ~170 MB for 2015, 2019, 2023 and 2026.
- The 100 m version is 8.6 GB per year for Indonesia (too big, and not needed at regency level).
- Years: 2015–2030. 2021–2030 are projections from the 2020 census round. **1997 is not covered.**
- The meaning of "UA" in the 1 km file names (probably "UN-adjusted") was not confirmed.

**BPS** (WebAPI; key in .env; our descriptive User-Agent was accepted).
- Regency populations are in provincial tables. Variable IDs differ by province. In Central Kalimantan (6200):
  - var 809: "Jumlah Penduduk Menurut Kabupaten/Kota dan Jenis Kelamin";
  - var 915: census and SUPAS counts by regency, a route to 1995/2000 for 1997;
  - var 998: provincial age groups (projection from SP2020).
- Terms:
  - POP8 [V]: "(i) using the data for both commercial and non-commercial purposes"; POP9 [V]: "provide proper citation or credit to BPS-Statistics Indonesia."
  - The WebAPI requires the line POP10 [V]: "Layanan ini menggunakan API Badan Pusat Statistik (BPS)."
  - Commercial use needs agreement, POP11 [V]. openstudy.id is non-commercial.

**Regency boundaries already in the repo.**
- `cases/poverty-map/data/boundaries/adm2.parquet` (55 MB; poverty and El Niño cases): HDX COD-AB, source BPS.
  - POP5 [V]: "Admin 2: 522 city, district, regency (kota, kabupaten)"; POP7 [V]: "08 April 2020: boundaries created by the source"; POP6 [V]: "30 October 2025: dataset reviewed for accuracy and completeness".
  - Licence, POP4 [V]: "Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO)".
  - The 522 units include water bodies ("Danau" ×4, "Danau Toba", "Waduk Cirata"). A crosswalk to BPS codes is in `cases/poverty-map/data/adm2_recode.csv`.
- `cases/air-quality/data/boundaries/geoBoundaries-IDN-ADM2_simplified.geojson`: geoBoundaries gbOpen, CC BY 3.0 IGO (Internal: `revamp_population.py`).
- **South Papua**: the 2022 split created provinces, not regencies, so the polygons still hold. The codes do not.
  - COD-AB and BPS's WebAPI domain list (October 2026) still file Merauke (9401), Boven Digoel (9413), Mappi (9414) and Asmat (9415) under Papua (94).
  - Kemenkes reports "Papua Selatan" as a province.
  - Join by regency name, and keep a four-row table for South Papua.

**1997 people.** Options: GHSL GHS-POP epochs 1995 and 2000 (CC BY 4.0; the poverty case lists its tiles), interpolated, with BPS's 1995 SUPAS or 2000 census regency totals (var 915-type tables). No age structure is proposed for 1997 (decision D4).

### 2.6 What the VM will need

| Pull | Seasons | Transfer | Kept after daily reduction | Wall-clock (2 vCPU, 3.8 GB RAM) |
|---|---|---|---|---|
| CAMS forecasts (PM2.5, CO column, total, organic and black-carbon AOD; leads 0–11 from both runs = hourly) | 2015, 2019, 2023, 2026 + 5 quiet years | ~3 GB | ~130 MB | ADS queue: ~36 monthly requests; hours to a day of waiting; minutes of work |
| CAMS EAC4 (same variables, 3-hourly) | 2003–2025, Jul–Oct | ~0.8 GB | ~95 MB | ~23 yearly requests (the fire case's split) |
| MERRA-2 (OPeNDAP subset, 6 variables) | 1997, 2015, 2019, 2023, 2026 + ~10 quiet years | ~3 GB | ~130 MB | ~1,850 day requests, 1–3 h |
| GEOS-CF v1 + v2 (PM2.5, species, CO, AOD) | 2018–2026 | ~6–10 GB | ~260 MB | S3 → Singapore, minutes; decompression CPU ~30 min |
| TROPOMI CO (COG windows) | 2019, 2023, 2026 + 3 quiet years | ~4–7 GB | ~100 MB | 30–60 min |
| OMI UV AI (L3) | 2005–2026, Jul–Oct | ~1.6 GB | ~20 MB | ~30 min |
| VIIRS Deep Blue D3 (and L2 near receptors if needed) | 2012–2026, Jul–Oct (or the four seasons + quiet years) | ~6.6 GB (or ~2 GB) | ~30 MB | 0.5–2 h |
| MAIAC tiles near 6 receptors (optional; decision D7) | 2015, 2019, 2023, 2026 | ~15 GB | ~50 MB | 1–2 h; process and delete per day |
| TOMS EP AI | 1996–2000 | <0.2 GB | small | minutes |
| NEA, AERONET, OpenAQ, sensor network 2019, NOAA ISD | all | <0.5 GB | same | minutes |
| WorldPop 1 km (8 age bands × 4 years + totals); GHSL for 1997 | — | ~0.7 GB | — | minutes |
| ACAG monthly 0.1° (by hand from Box, optional) | 2015, 2019, 2023 + quiet | ~1 GB | small | by hand |

- **Totals.** ~20–27 GB transfer for the core set (CAMS, EAC4, MERRA-2, GEOS-CF, TROPOMI, OMI, ground data, people), or ~35–55 GB with VIIRS Deep Blue and MAIAC. **Under 3 GB kept.**
- **Disk.** The VM had ~20 GB free on 28 October (Internal: the research VM's last recorded state). Stream: download a month, reduce it to daily cell values, delete the raw, and never hold more than ~5 GB at once.
- **Compute.** Regency exposure is a sparse product: a regency × cell weight matrix (area share × WorldPop people, built once per product grid) times a daily field. That takes under a minute for all regencies and days, with a peak RAM of ~1–2 GB when chunked by month. Bootstraps on a few hundred days are trivial.
- **Keys and status.** EARTHDATA_TOKEN on the VM is valid to 21 Dec 2026 (Internal). The ADS terms are accepted on the account. GEOS-CF, the S3 COGs, AERONET, NEA and NOAA need no key.
- **Laptop instead.** Everything except MAIAC fits on the laptop too. The repo rule says heavy pulls go to the VM.

---

## 3. Proposed measures and candidate checks

Written so the spec can fix them before any result is seen.

### 3.1 Fixed definitions (proposed)

- **Season window**: 1 July to 31 October in every year. It covers 2015's October peak, 2026's late-August peak and South Papua's rise through October. For 2026 the window ends on the last day every product used has, recorded as the data window. A 1 July to 30 November variant is reported for past years only.
- **Day**: the local calendar day of each regency (WIB, WITA or WIT). For Singapore, Malaysia and Brunei it is UTC+8. A daily mean from a monitor needs at least 18 valid hours, the ≥75% rule of P.14/2020 (STD9).
- **Regency exposure on day d**: the population-weighted mean of the product's daily mean PM2.5 over the cells in the regency. Weights are WorldPop people in the matching year. Water-body polygons are dropped.
- **Thresholds**: 55 µg/m³ (PP 22/2021) and 15 µg/m³ (WHO 2021). 250.4 µg/m³ ("Berbahaya") is reported, not used to decide anything.
- **Quiet years**: the five years in 2003–2025 with the fewest Jul–Oct satellite fire detections in the box (MODIS, the same rule for every product), excluding 2020 (COVID). They are chosen from fire counts before any PM2.5 is read. For 1997 in MERRA-2, the quiet years are the five lowest in 1990–2002 by GFED3.1 emissions as MERRA-2 uses them (decision D3).
- **Smoke excess** (per cell and day): the product's PM2.5 minus the median of the same product on the same calendar day ±7 in the quiet years.
- **Smoke-driven exceedance day**: PM2.5 > threshold, while the quiet-year median for that day is ≤ threshold.
- **Eligible product for comparing seasons a and b**: it covers both, it passed gate G-2 in both (where it can be tested), and no unresolved seam lies between them (S-5).

### 3.2 Measures (no pass mark; they become the page's numbers)

- **M-1. Person-days above 55 and above 15**, by regency, province and country, for each season and eligible product. Shown as the range across products, with each product named. Also as smoke-driven exceedance days (3.1).
- **M-2. Under-five and over-65 person-days** above 55 and 15. These come from the WorldPop age rasters, for 2015, 2019, 2023 and 2026.
- **M-3. Smoke excess, µg/m³ × days**, population-weighted, by regency and season. This is what question 7 needs for deaths, and question 4 needs the daily series for the regencies Kemenkes lists (68 regencies and cities, list from the health-counts track).
- **M-4. Reach**: the number of provinces and regencies with at least 5 smoke-driven days above 55, per season and product. Plus the farthest regency (in km from the nearest fire cluster that day) with such a day.
- **M-5. Across borders**: person-days above 55 in Malaysia and Brunei (models only, labelled as models). For Singapore, the measured days above 55, 37.5 and 15 from NEA (observation) for 2015, 2019, 2023 and 2026.
- **M-6. Blind days**: for each satellite AOD product, the share of window days with no valid retrieval within 25 km of Singapore, Palangkaraya, Jambi and Pontianak. Also the share of AERONET days missing.
- **M-7. 1997 in MERRA-2 only**: person-days above 55 and 15, labelled "model, no satellite aerosol over land, monthly fire emissions", beside the published 1997 figures (LIT37, LIT39, LIT34).
- **M-8. Airport visibility**: days with visibility under 2 km at 13:00 local, with no rain recorded, at the six fire-belt airports, Jul–Oct of 1997, 2015, 2019 and 2023 (no 2026 file found).

### 3.3 Checks

**Gates (data fit for use; a failure removes the product or season from the comparison and is reported).**

- **G-1. Ground completeness.** NEA: a season counts if at least 80% of window days meet the 18-hour rule. AERONET: a site-season counts if it has at least 30 daily L1.5 values.
  - *Reason:* below this, a missing-days pattern can decide the result. 80% of 123 days is about 100 days.
- **G-2. Clean-site fitness, per product and season (Singapore, NEA).** Spearman ρ between the product's daily PM2.5 over Singapore and NEA's five-region daily mean is at least 0.4 over the window.
  - *Reason:* published daily skill at Singapore is 0.47–0.73 (LIT41) and 0.55 (LIT9). A product below 0.4 does not follow the smoke well enough to compare seasons with.
  - *Fails or undecidable:* undecidable if G-1 fails for that season.
- **G-3. Population check.** WorldPop regency totals for 2026 are within ±10% of BPS's 2026 regency figure in at least 90% of regencies. If not, WorldPop is rescaled to BPS totals within each regency, and that is stated.
  - *Reason:* WorldPop is a model; BPS is the official count. Both start from the 2020 census round, so a gap above the stated 10% tolerance points to a mismatch of year or geography.

**Question 6: can satellites and models measure the smoke people breathe?**

- **S-1. Models follow day-to-day smoke at the clean site.** For each eligible product and each season it covers (2015, 2019, 2023, 2026): Spearman ρ between daily product PM2.5 at Singapore and NEA.
  - *Pass:* "follows the smoke" if ρ ≥ 0.6. *Fail:* if ρ < 0.4. *Otherwise:* "partly".
  - *Reason:* 0.6 sits inside the published range of tuned models (0.47–0.73) and above Crippa's 0.55. Reaching it with an operational product is a real result; 0.4 is the gate.
  - *Undecidable:* if G-1 fails, or if NEA has fewer than 10 days above 37.5 µg/m³ in that season. With so few smoke days, ρ measures ordinary weather, not smoke.
- **S-2. Models read the bad days right, near the fires and far from them.** On "smoke days" — NEA daily mean above 37.5 µg/m³ at Singapore, and city-wide sensor mean above 100 µg/m³ at Palangka Raya in 2019 — compute the median of model ÷ ground with a 7-day block bootstrap (seed fixed in the spec).
  - *Pass ("reads low"):* the upper 95% bound is below 0.8. *Pass ("reads high"):* the lower bound is above 1.25. *Otherwise:* "within about a quarter".
  - *Reason:* the published disagreements are of this size: fractional bias −0.35 to −0.7 for WRF-Chem in 2015 (LIT17), which means the model was roughly 30–50% below the measurements; +35% for CAMS EAC4 on Palangka Raya's worst days (GRO2); +24% on average and −38% to +56% by year for CAMS in fire areas (GRO3). A 25% band separates real under- or over-reading from noise.
  - *Not blind:* CAMS EAC4 at Palangka Raya in 2019 is already published (GRO2). It is quoted, not tested. The check runs for MERRA-2, GEOS-CF v1 and the CAMS forecasts.
  - *Undecidable:* if fewer than 10 smoke days. At Palangka Raya, sensor saturation (GRO4: "optimally below ~500 µg.m−3, with a maximum upper range of ~1000 µg.m−3") can bias it, so the check is run with and without days that have any sensor above 500. If the two verdicts differ, it is undecidable.
- **S-3. Carbon monoxide from space tracks the smoke people breathe.** The TROPOMI CO column anomaly (against quiet years, QA ≥ 0.5, within 50 km) against ground daily PM2.5. Singapore: 2019, 2023, 2026. Palangka Raya: 2019.
  - *Pass:* ρ ≥ 0.5. *Fail:* ρ < 0.3. *Otherwise:* partial.
  - *Reason:* CO lives for weeks (SAT10) and builds up regionally, and the column is not the air at nose height (SAT9). The fire case set the same 0.5 bar for its trajectory model at Singapore (Internal: `config.GATE_RHO = 0.50`).
  - *Undecidable:* fewer than 30 days with a valid overpass.
- **S-4. Satellites go blind on the worst days.** For MAIAC and VIIRS Deep Blue: the share of smoke days (as in S-2) with no valid AOD within 25 km at overpass, against the same share on the window's other days. At the AERONET fire-belt sites the smoke days are those with AERONET daily AOD (500 nm) above 2.
  - *Pass:* the missing share on smoke days is at least 1.5 times the share on other days, and the 95% interval of the difference excludes zero.
  - *Reason:* MODIS's own team documented this mechanism in 2015 (SAT3, SAT4); a 1.5× ratio is a plain "blind more often on bad days".
  - *Undecidable:* fewer than 15 smoke days with an overpass. Also reported: smoke days on which AERONET itself has no value, since it also screens out the thickest smoke.
- **S-5. Version seams.** Two seams, two tests.
  - **CAMS, 2026.** The ratio of CAMS smoke excess to MERRA-2 smoke excess, as a box total for the season, is computed for 2015, 2019, 2023 and 2026. *Comparable:* the 2026 ratio lies within the range of the earlier three. *Not comparable:* otherwise, and then the CAMS forecasts are not used to compare 2026 with earlier seasons. *Reason:* VIIRS fires and the May 2026 model cycle (CAMS12, CAMS13, CAMS15) may change smoke PM2.5 by an unknown amount. MERRA-2's fire input is MODIS-based in all four years.
  - **GEOS-CF, v1 to v2.** Over the overlap (2025-08-04 → end of v1), regency daily PM2.5 from v1 and v2 must agree within ±15% on average, with ρ ≥ 0.9, for v2's 2026 to be compared with v1's 2019 and 2023. Otherwise GEOS-CF 2026 stands alone. *Undecidable:* if the overlap has fewer than 10 regency-days with smoke excess above 15 µg/m³ (2025 may have been a quiet season).

**Question 1: how much smoke did people breathe in 2026, against 2015, 2019, 2023 and 1997?**

- **C-1 to C-3. 2026 against 2015 (C-1), 2019 (C-2) and 2023 (C-3)**, nationally and for the six fire provinces plus South Papua. The measure is person-days above 55 (M-1) in every eligible product.
  - *"2026 was worse":* every eligible product gives a ratio above 1.10.
  - *"2026 was milder":* every eligible product gives a ratio below 0.90.
  - *Undecidable, otherwise:* the page says the products disagree, and shows the range.
  - *Undecidable, also:* if fewer than two products are eligible.
  - *Reason:* published studies had to scale fire emissions by 1.36–3.00 to match observations (LIT12), and no single product is consistent across 2015–2026 (2.2). Only a direction that survives every eligible product is a finding. The ±10% band stops "worse" being claimed from a near-tie.
  - The same rule applies to person-days above 15 when counted as smoke-driven days only.
- **C-4. 1997.** Reported only (M-7, M-8, published figures). No pass mark. MERRA-2 is the only product. Its 1997 smoke rests on monthly fire totals with no land aerosol observations (M2-4, M2-5), and TOMS and OMI are not cross-calibrated.
  - If the owner wants a decision: "1997 was worse than 2015" if MERRA-2's ratio is above 1.10 **and** the airport visibility days (M-8) are higher in 1997 than in 2015 at at least 4 of the 6 airports with complete records. Otherwise undecidable.

**Question 2: who breathed the most?**

- **W-1. Stable list of most-exposed regencies.** The top 10 regencies by 2026 person-days above 55 must share at least 7 of 10 between any two eligible products before the page names them. Otherwise it names provinces only.
  - *Reason:* product cells (0.25°–0.75°, ~28–80 km across) are as big as or bigger than many regencies, and a city is often smaller than one cell. A list that changes with the product would mislead.
  - *Undecidable:* fewer than two eligible products for 2026.
- **W-2. Children and older people.** Under-fives' share of person-days above 55, against their share of the population of the regencies included, per product.
  - *Reported as:* "under-fives over-represented among the most exposed" only if the gap is at least 1 percentage point in every eligible product. Otherwise "in proportion".
  - *Reason:* the age mix differs between the fire-belt regencies and the rest of the country. For an age group that is a small share of the population, 1 point is a large relative difference. This compares exposure with population; it is not a ratio of health counts.
- **W-3. Across borders, measured.** Singapore's NEA days above 55, 37.5 and 15 in 2026, against 2015, 2019 and 2023 (observation, no model).
  - *Reported:* the counts. *Decided:* "more days than 2019" if the 2026 count is higher and the 2026 window is complete (G-1).
  - Malaysia and Brunei: model person-days only (M-5), labelled as models. There is no measured comparison, because no open daily data exist.

**What would make a check fail or be undecidable (common to all).** A product missing for a season; a gate failing; the 2026 window still incomplete at build time (MERRA-2 runs about four weeks behind, so a build before late November cannot use it to 31 October); fewer than the stated number of days; the ADS queue not returning in time.

### 3.4 Decisions for the owner (each with a default)

- **D1. Malaysia.** Its open data are national monthly means only (2017–2024), so it cannot be the daily clean test.
  - Default: Singapore alone for the clean test; Malaysia reported from models plus quoted news readings.
  - Alternative: write to DOE Malaysia for hourly APIMS data, slower and not open.
- **D2. Which products.**
  - Default: MERRA-2 (the only one spanning 1997–2026), CAMS (EAC4 for 2015–2023, forecasts for 2026, subject to S-5) and GEOS-CF (2019–2026, subject to S-5).
  - The page shows ranges and never one "true" map. The map's colours could come from the product with the best S-1 result for 2026.
- **D3. Season window and quiet years.**
  - Default: 1 July to 31 October.
  - Quiet years: the five lowest-fire years by the rule in 3.1, excluding 2020.
- **D4. 1997.**
  - Default: reported with published figures, MERRA-2 and airport visibility; no pass mark; no age groups.
  - Alternative: C-4 as written.
- **D5. Thresholds.**
  - Default: 55 and 15 decide.
  - Reported: 250.4 ("Berbahaya") and 255 (the 2026 emergency level, once the regulation text is read).
- **D6. Ground data letters.**
  - Default: one letter to BMKG for the hourly PM2.5 history of its fire-belt monitors (2015–2026). It is the only reference-grade near-fire record, and without it no 2026 near-fire check can be pass/fail.
  - Optional: a note to KLH for ISPUnet station history. If the owner prefers no letters, near-fire checks for 2026 stay "reported".
- **D7. MAIAC.**
  - Default: VIIRS Deep Blue (L3 everywhere, L2 near receptors) for S-4.
  - Add MAIAC tiles near six receptors (~15 GB of transfer, processed and deleted) only if the owner wants MODIS's 1 km product in the test.
- **D8. AERONET.** Its policy asks that site PIs be informed (SAT20).
  - Default: a short note to the PIs of Palangkaraya, Jambi, Pontianak and Singapore, and the acknowledgement on the page.
- **D9. The 2019 Palangka Raya sensor network** (CC BY 4.0).
  - Default: use it for S-2 and S-3, and quote Grosvenor's published CAMS EAC4 result instead of re-testing it.
- **D10. ACAG monthly satellite PM2.5.**
  - Default: skip. It needs browser downloads, ends in 2023 and is calibrated with few local monitors.
  - Alternative: download by hand for a monthly check against NEA.

---

## 4. Risks and traps

1. **Seasons measured by different instruments.**
   - CAMS 2026 uses VIIRS fires and a new model cycle.
   - GEOS-CF's record switches from v1 to v2 in August 2025.
   - TROPOMI's 2019 data are reprocessed (v02.04); 2026 is v02.09.
   - MODIS orbits drift and data collection ends in 2027.
   - Any "2026 vs 2015" number taken from one product without the seam checks may be partly a product change.
2. **1997 is a model on monthly fire totals.** It has no land aerosol observations (M2-4, M2-5) and no monitor in Indonesia. TOMS (1997) and OMI (2004–) are different instruments. Districts were also different: 324 kabupaten in Jayachandran's 1997 sample (SAT15 [V]), against 522 polygons in today's boundary file (water bodies included). Any 1997 regency table must use today's boundaries.
3. **Hourly peaks against a 24-hour standard.** BMKG's reported numbers (e.g. 1,907 at 10:00 on 20 Oct) are single hours, not daily means. Never count them as days above 55.
4. **The ISPU index reported as µg/m³.** "PM2.5 sebesar 423" (NEWS12) is an index value. By P.14/2020's straight-line rule between ISPU 300 (250.4 µg/m³) and 500 (500 µg/m³), ISPU 423 is about 404 µg/m³, not 423. Readings quoted in news must say which they are.
5. **Selective news readings.** The news reports extremes, so dated readings cannot score a model. They are reported, not tested.
6. **Third-party apps.** IQAir figures appear in the news (NEWS15). IQAir forbids reuse (Internal: air-quality research). Quote them only as the news reported them.
7. **Scraping bans.**
   - BMKG's terms forbid scraping (repo rule).
   - ASMC's terms forbid robots and automated copying (GND9). Its reviews are read by hand.
   - AAQR blocks downloads, so the CAMS-Malaysia paper is [S] only.
8. **Low-cost and indoor sensors.**
   - The 37 AirGradient units in Palangka Raya are mostly indoor and have no data yet. Indoor readings are not ambient exposure (they may matter to the protection track).
   - Low-cost sensors saturate near 500–1,000 µg/m³ (GRO4) and read high in humid air.
9. **Singapore is far downwind.** It tests transport, not the air near the fires. Its own background is not zero, so NEA "smoke days" need the anomaly or a fixed threshold, chosen in the spec.
10. **Grid cells against cities.** A 0.4°–0.75° cell spreads a city's peak over peatland and countryside, and the reverse. Grosvenor attributes part of CAMS's +35% to this, GRO11 [V]: "the CAMS dataset covers a much wider area than just the city of Palangka Raya where the Purple Air sensors were located, and indeed includes the surrounding peatlands where fires were burning at this time right on the edge of the city". Regency rankings among neighbours can flip (W-1).
11. **WHO's 15 µg/m³ is exceeded without smoke** in big cities. Crippa's no-fire run left 73 million city dwellers above WHO's (older, 25) guideline (LIT11). Counts against 15 must be shown as smoke-driven days, or Java's cities will dominate the "smoke" total.
12. **Quiet-year baselines.** Small fires happen every year, 2020 had COVID, and urban emissions trend. The baseline must be chosen by a fire rule fixed in advance (3.1). A sensitivity with a different set of quiet years should be reported.
13. **PM2.5 means different things in each product.** GEOS-CF includes water at 35% RH (GCF7). MERRA-2 is dry and has no nitrate (M2-2). Reference monitors usually condition (dry) the sample. Our own estimate, not a published figure: definitions alone could move a product by 10–30%.
14. **Daytime satellites against 24-hour exposure.** Polar orbiters pass at about 10:30 and 13:30 local time, and a daily exposure needs all 24 hours. The reported readings span the night as well as the day (02:00–12:00 in 1.2). AOD and CO are column measures, not the air at nose height.
15. **South Papua.** It is outside the fire case's study box (95–119°E). It is coded under Papua (94xx) in the boundary file and in BPS's WebAPI, but listed as Papua Selatan by Kemenkes. Some smoke over eastern Indonesia may come from Papua New Guinea's fires (NEWS21, secondary source). Models cannot say which country's fires produced a regency's smoke without runs of our own.
16. **2026 is not finished.** MERRA-2 runs about four weeks behind. NEA's historical file ends on 30 September (the API covers October). The spec must fix the end date before results.
17. **EAC4 2026 will arrive around mid-2027** (twice-yearly updates, CAMS8). Any page built now uses the CAMS forecast stream for 2026.
18. **Two sets of numbers, one season.** Kemenkes's ISPA counts cover 68 regencies (health-counts track). Exposure must be computed for all regencies, then subset to Kemenkes's list once it is known, or the regions will not match.
19. **Disk and queue.** The VM has ~20 GB free. Raw pulls must be reduced and deleted month by month. ADS jobs expire if left uncollected (Internal: an EWDS job expired while the VM was off, 2026-10-26). Collect promptly.
20. **Slow publisher servers.** Copernicus publication servers delivered ~20 KB/s during this research. Large evaluation reports took tens of minutes, and one 51 MB report was abandoned. The CAMS 2026 upgrade evaluation PDF was not read (its content is covered by the ECMWF page, CAMS12–CAMS14).
21. **Wording.** "Breathed" here means outdoor (ambient) air at home, estimated by models and satellites. It is not a personal dose. Health outcomes are not part of this track; "caused by the smoke" appears only inside quotes.

---

## 5. Seen

### 5.1 Probes run (29 October 2026, ~12:30–14:30 UTC) and what they returned

1. **ADS catalogue** (3 collections, metadata only):
   - forecasts extent 2015-01-01 → 2026-10-29; EAC4 2003-01-01 → 2025-12-31 (updated 2026-08-24); GFAS 2003-01-01 → 2026-10-29 with v1.2/v1.4.2 split;
   - licence link CC-BY-4.0 on all three.
2. **ADS layout pages**: forecasts 0.4°, 1-hourly single level, 60 → 137 model levels on 7 Jul 2019; EAC4 0.75°, 3-hourly, "Twice a year with 4-6 month delay".
3. **ADS messages**: one GFAS notice (false Aqua MODIS detections over the Arctic, 9–14 Aug 2024; CAMS21 [V]); none for the forecasts or EAC4.
4. **ADS request form (forecasts)**: `type` = forecast only; `time` 00:00, 12:00; `leadtime_hour` 0–120; variable names as in 2.1. No job was submitted.
5. **CAMS system-evolution page**: upgrade evaluations listed from 2015 to May 2026.
6. **OpenAQ v3** `/locations?parameters_id=2` (PM2.5) in three boxes, about 13:00 UTC:
   - **Sumatra and the Peninsula** (95–106.5°E, 6°S–6°N): 115 locations. Indonesia has 8, none a reference monitor; two reported since 15 Oct (USU Medan, last 29 Oct; one Palembang school, last 24 Oct). Other Indonesian last dates: Palembang schools 9 Sep; West Sumatra Clarity 31 Aug; Lampung sessions 6–10 Sep. Malaysia has 32 (2 flagged as monitors, incl. AirNow's Kuala Lumpur monitor, which ended 2024-10-29). Singapore has 74 (incl. five Singapore regions via AirNow, 2022-10-22 → 2025-01-07, and SPARTAN at NUS, 2016–2020).
   - **Borneo** (108.5–119.5°E, 4.5°S–7.5°N): 39 locations. Indonesia has 37, all AirGradient in Palangka Raya, 33 named "indoor", none with any measurement time. Malaysia (Sabah) and Brunei (Belait) have one each.
   - **Papua** (130.5–141.5°E, 9.5°S–0°): 0 locations.
7. **data.gov.sg dataset metadata** "Historical 1-hr PM2.5":
   - coverage 2014-04-01 → 2026-09-30, last updated 2026-10-20, 3,259,589 bytes, 109,584 rows;
   - columns `1hr_pm25` (time stamp), north, south, east, west, central;
   - the first three rows (1 April 2014, 01:00–03:00; time format d/m/yyyy H:MM) were seen as a format probe.
8. **data.gov.my** `air_pollution`: rows 2017-01 to 2024-12, monthly national means of six pollutants, PM2.5 null in early months; catalogue search finds only `air_pollution` and `water_pollution_basin`.
9. **NASA CMR**, collections and one day (2019-09-15) of granules over the box:
   - **MERRA-2 and MAIAC**: M2T1NXAER 1 file (479 MB global); MCD19A2 17 tiles (100 MB); MCD19A2CMG 53 MB per day.
   - **VIIRS Deep Blue**: AERDB_L2_VIIRS_SNPP 6 granules (62 MB); AERDB_D3 daily 1° (3.6 MB).
   - **TROPOMI**: S5P_L2__CO_____HiR 3 orbits (633 MB); S5P_L2__AER_AI_HiR 3 orbits (614 MB).
   - **Other**: OMAERUVd 0.7 MB; TOMSEPL3 1996-07-22 → 2005-12-14; MOP03J V010 2000-03-03 → 2025-02-01; AIRS3STD v7.0 from 2002-08-31.
10. **CMR latest granules**: OMAERUVd 2026-10-25; AIRS3STD 2026-10-26; MCD19A2CMG 2026-10-27; M2T1NXAER 2026-10-01; AERDB_D3_VIIRS_SNPP 2026-10-25; S5P CO OFFL 2026-10-25 (231 MB).
11. **GEOS-CF public S3**:
   - stores `geos-cf-rpl.zarr`, `geos-cf-v2-rpl.zarr`, their `-cols` versions and the latest analysis and forecast stores;
   - v1 time axis from 2018-01-01 00:30 with 85,668 hourly steps allocated (beyond the present); v2 from 2025-08-04 09:30 with 10,863 steps (to about 30 Oct 2026);
   - chunks 663 or 744 hours × 50 × 50 cells, blosc-lz4.
12. **MERRA-2 OPeNDAP**: the on-premises server `goldsmr4` returned **410 Gone**. The Earthdata cloud OPeNDAP returned DDS metadata for 1997-09-15 and 2026-09-15 with our token: 24 × 361 × 576 for DUSMASS25, OCSMASS, BCSMASS, SSSMASS25, SO4SMASS and TOTEXTTAU.
13. **`meeo-s5p` S3 listing, 2026-09-15**: CO total-column COGs 14.7–18.7 MB per orbit plus a ~1 MB QA layer (processor 02.09.01); prefixes NRTI, OFFL and RPRO.
14. **WorldPop**: the R2025A age-sex directory for IDN 2026 has `1km_ua/constrained` files of 5.2 MB each (f, m, t × 00, 01, 05 … 90) and a 100 m zip of 8.6 GB; hub metadata gives DOI 10.5258/SOTON/WP00842 and a CC BY 4.0 licence.
15. **BPS WebAPI**:
   - variable search in 6200 (Central Kalimantan) for "kelompok umur" and "jumlah penduduk" found vars 28, 998, 915, 809 and others;
   - the domain list has 549 domains, with Papua's regencies still under 94xx;
   - HTTP 200 with our descriptive User-Agent.
16. **HDX COD-AB IDN**: CC BY-IGO; 34 provinces, 522 ADM2; boundaries of 8 April 2020, reviewed 30 October 2025; resources re-uploaded 23 June 2026 (gdb 219 MB).
17. **Repo boundary file** `cases/poverty-map/data/boundaries/adm2.parquet`: 522 rows; columns pcode, name, adm2_code, prov_code, bps_code, geometry; lake polygons present; Merauke ID9401 under province 94; Kota Palangka Raya 6271, Kota Pekanbaru 1471, Kubu Raya 6112.
18. **ACAG page**: V6.GL.02.04 for 1998–2023, CC BY 4.0, Box links; `registry.opendata.aws/surface-pm2-5-v6gl/` returned 404.
19. **ASMC**:
   - pages fetched once each: home, terms, the September 2026 review and the hotspot page; `/asmc-haze-air-quality/` returned 404;
   - monthly reviews are listed from 2018; the hotspot page links daily NOAA-20 hotspot coordinates per region (not downloaded);
   - no further ASMC requests after reading the terms.
20. **`ispu.kemenlh.go.id`** (one request): 57 KB script-rendered page with no data in its HTML; no API seen.
21. **NOAA**:
   - GSOD daily files exist for 1997 and 2015 at the six airports (78–90 KB a year; Jambi 1997 only 29 KB); 2026 returns 404, also for Singapore Changi;
   - the GSOD 2025 Pekanbaru file was last modified 2025-08-29;
   - the ISD hourly mirror on AWS has years to 2025 (Pekanbaru 2025 last modified 2025-10-04) and no 2026 prefix; guessed GHCNh file names returned 404.
22. **DataCite record** for DOI 10.18742/25533376: "Particulate Matter (PM2.5) data from Purple Air sensors in Palangka Raya, Indonesia, 2019 with calibration and co-location data", King's College London, CC BY 4.0, 82,265,634 bytes.
23. **AERONET**:
   - the site list (generated 29 Oct 2026) has 36 sites in the box;
   - number of daily L1.5 AOD rows, 1 Aug–31 Oct, from the web service (counts only, no values read):

| Site | 1997 | 2015 | 2019 | 2023 | 2026 (to 28 Oct) |
|---|---|---|---|---|---|
| Palangkaraya | 0 | 85 | 87 | 0 | 60 (last 21 Oct) |
| Jambi | 0 | 48 | 71 | 81 | 84 |
| Pontianak | 0 | 78 | 70 | 16 | 83 |
| Singapore | 0 | 86 | 82 | 83 | 82 |
| Kuching | — | — | — | — | 0 |
| Palu GAW (BMKG) | — | — | — | — | 20 |
| Sorong | — | — | — | — | 79 |

24. **Other lookups**: OpenAlex, Crossref and DataCite APIs to find open copies of papers (metadata only). data.gov.sg's v2 dataset search returned an unfiltered list, and its old CKAN search returned `{}`; the Singapore dataset was found by web search. A BPS `domain/type/kabbyprov` call with province 9300 or 9400 returned Yogyakarta's regencies (the parameter was not honoured); the full domain list was used instead.
25. **Downloads that failed** (recorded in `manifest.tsv`): IOP (bot captcha), MDPI (403), AAQR (403, also to WebFetch), Tempo (403), rm.id (403), UIN Suska (523), the Europe PMC full text of Field et al. 2016 (500), mdsoar (400).

### 5.2 Published figures that bear directly on a question

These are the ones the spec may name. All are quoted in sections 1 and 2.
- **Question 1, past seasons:** LIT5, LIT6, LIT7, LIT8, LIT24, LIT25 (2015); LIT34, LIT37, LIT39 (1997); LIT38 (visibility); GRO6, GRO10 (2019).
- **Question 1, 2026:** NEWS1–NEWS15, NEWS23–NEWS28 (dated hourly readings and one forecast); internal fire counts (story.md).
- **Question 2:** GND11–GND13 (ASMC, September 2026); NEWS16, NEWS17 (Papua smoke reach, school closures); NEWS18–NEWS21 (Singapore, Brunei, Sarawak readings; Papua New Guinea); NEWS22 (Singapore 2015 record hour); LIT11 (no-fire exposure in cities).
- **Question 6:** LIT9, LIT41, LIT29, LIT23, LIT17, LIT40 [S], GRO1–GRO3 (model-ground agreement); GCF1, GCF2, GCF4 (GEOS-CF); CAMS17–CAMS20, CAMS22, CAMS23 (CAMS evaluations, 2015 and 2019); SAT1–SAT9 (blind spots, CO, UV); LIT1, LIT2, LIT12–LIT14, LIT30, LIT33 (peat and corrections).
- **Question 7, for the harm track:** GRO5 [V] "Health impacts are substantial with estimates of over 1200 excess deaths in the Palangka Raya region, over 3200 across Central Kalimantan and more than 87,000 nationwide in 2019 due to fire-induced PM2.5 exposure." LIT5 also gives 100,300 deaths for 2015.

---

## Source register

All saved copies are under `.../haze-health-research/exposure/src/`. Fetch times are in `src/manifest.tsv`. Every [V] quote's exact text is in `scripts/quotes.py`.

| IDs | Source | URL | Saved copy |
|---|---|---|---|
| CAMS1, CAMS9 | ADS catalogue, CAMS global reanalysis (EAC4) | https://ads.atmosphere.copernicus.eu/api/catalogue/v1/collections/cams-global-reanalysis-eac4 | ads_cams-global-reanalysis-eac4.json/.txt |
| CAMS2, CAMS3, CAMS10 | ADS catalogue, CAMS global atmospheric composition forecasts | https://ads.atmosphere.copernicus.eu/api/catalogue/v1/collections/cams-global-atmospheric-composition-forecasts | ads_cams-global-atmospheric-composition-forecasts.json/.txt |
| CAMS4, CAMS5 | ADS catalogue, CAMS GFAS | https://ads.atmosphere.copernicus.eu/api/catalogue/v1/collections/cams-global-fire-emissions-gfas | ads_cams-global-fire-emissions-gfas.json/.txt |
| CAMS6, CAMS7 | ADS documentation layout, forecasts | https://object-store.os-api.cci2.ecmwf.int:443/cci2-prod-catalogue/resources/cams-global-atmospheric-composition-forecasts/layout_78182955184bf96d2322eb5363d50c940d2fcc5cce7b040aa811f1e66bccddfb.json | ads_fc_layout.json/.txt |
| CAMS8 | ADS documentation layout, EAC4 | https://object-store.os-api.cci2.ecmwf.int:443/cci2-prod-catalogue/resources/cams-global-reanalysis-eac4/layout_7960ddb4fc72348b7704c1e30e59617824488d9700486f5d61df4fd8835df674.json | ads_eac4_layout.json/.txt |
| CAMS21 | ADS messages, GFAS | https://ads.atmosphere.copernicus.eu/api/catalogue/v1/collections/cams-global-fire-emissions-gfas/messages | ads_msg_cams-global-fire-emissions-gfas.json |
| CAMS11 | CAMS, global system evolution and evaluation reports | https://atmosphere.copernicus.eu/node/325 | cams_global_system_evolution.html/.txt |
| CAMS12–CAMS14, CAMS24, CAMS25 | ECMWF Confluence, "Implementation of IFS cycle 50R1 for CAMS" (last modified 12 May 2026) | https://confluence.ecmwf.int/spaces/CKB/pages/621050847/Implementation+of+IFS+cycle+50R1+for+CAMS | ecmwf_cy50r1_cams.html/.txt |
| CAMS15, CAMS16 | CAMS news, "Drifting away from MODIS: CAMS Global Fire Assimilation System" | https://atmosphere.copernicus.eu/drifting-away-modis-cams-global-fire-assimilation-system | cams_news_drifting_away_modis.html/.txt |
| CAMS17–CAMS20 | CAMS84 EQA report for global forecasts, Sep–Nov 2015 | https://atmosphere.copernicus.eu/sites/default/files/custom-uploads/EQC-global/CAMS84_2015SC1_D.84.1.2-2015SON_201602_APPROVED_Ver1.pdf | cams_eqa_2015SON.pdf/.txt |
| CAMS22, CAMS23, CAMS26 | CAMS84 EQA report for global forecasts, Sep–Nov 2019 | https://atmosphere.copernicus.eu/sites/default/files/2020-04/20_CAMS84_2018SC2_D1.1.1_SON2019_compressed.pdf | cams_eqa_2019SON.pdf/.txt |
| GCF1–GCF4 | Keller et al. 2021, JAMES, GEOS-CF v1.0 (Europe PMC PMC8244029) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8244029/fullTextXML | keller2021_geoscf_pmc.xml/.txt |
| GCF5, GCF7 | GEOS-CF v2 replay zarr metadata | https://smce-geos-cf-public.s3.amazonaws.com/geos-cf-v2-rpl.zarr/.zmetadata | geoscf_v2_zmetadata.json |
| GCF6 | GEOS-CF v1 replay zarr metadata | https://smce-geos-cf-public.s3.amazonaws.com/geos-cf-rpl.zarr/.zmetadata | geoscf_v1_zmetadata.json |
| GCF8 | GMAO science snapshot, GEOS-CF version 2 | https://gmao.gsfc.nasa.gov/science-snapshots/improved-atmospheric-composition-forecasting-in-geos-cf-version-2/ | gmao_geoscf_v2_snapshot.html/.txt |
| (GEOS-CF [S]) | Google Earth Engine catalogue, GEOS-CF v2 ("treat the outputs ... separately") | https://developers.google.com/earth-engine/datasets/catalog/NASA_GEOS-CF_v2_fcst_htf | search snippet only |
| M2-1, M2-2 | GMAO MERRA-2 FAQ | https://gs6101-gmao.gsfc.nasa.gov/gmao-products/merra-2/faq_merra-2 | merra2_faq.html/.txt |
| M2-3–M2-6 | Randles et al. 2017, J. Climate, MERRA-2 aerosol reanalysis part I (OSTI) | https://www.osti.gov/servlets/purl/1373844 | randles2017_merra2_osti.pdf/.txt |
| SAT1, SAT2 | Lyapustin et al. 2018, AMT, MAIAC (copied from the air-quality research copy) | https://amt.copernicus.org/articles/11/5741/2018/amt-11-5741-2018.pdf | lyapustin2018_maiac.pdf/.txt |
| SAT3–SAT7 | Shi et al. 2019, ACP 19:259, MODIS in the 2015 fires | https://acp.copernicus.org/articles/19/259/2019/acp-19-259-2019.pdf | shi2019_acp_modis2015.pdf/.txt |
| SAT8, SAT9 | Landgraf et al. 2016, AMT 9:4955, TROPOMI CO | https://amt.copernicus.org/articles/9/4955/2016/amt-9-4955-2016.pdf | landgraf2016_tropomi_co.pdf/.txt |
| SAT10, SAT11, LIT35, LIT36 | Nechita-Banda et al. 2018, Phil. Trans. B (PMC6178426) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6178426/fullTextXML | nechitabanda2018_pmc.xml/.txt |
| SAT12, LIT34 | Huijnen et al. 2016, Sci. Rep. 6:26886 (PMC4886261) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4886261/fullTextXML | huijnen2016_pmc.xml/.txt |
| SAT13–SAT15 | Jayachandran, NBER Working Paper 14011 (2008) | https://www.nber.org/papers/w14011.pdf | jayachandran2008_nber.pdf/.txt |
| SAT16–SAT18 | WashU ACAG, Surface PM2.5 datasets page | https://sites.wustl.edu/acag/datasets/surface-pm2-5/ | acag_surface_pm25.html/.txt |
| SAT19, SAT20 | AERONET data usage policy | https://aeronet.gsfc.nasa.gov/new_web/data_usage.html | aeronet_data_usage.html/.txt |
| LIT1–LIT5, LIT42 | Koplitz et al. 2016, ERL 11:094023 (Columbia Academic Commons copy) | https://academiccommons.columbia.edu/doi/10.7916/D84T6WDZ/download | koplitz2016_b.pdf/.txt |
| LIT6–LIT11 | Crippa et al. 2016, Sci. Rep. 6:37074 (PMC5111049) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5111049/fullTextXML | crippa2016_pmc.xml/.txt |
| LIT12–LIT18, LIT41, LIT43 | Kiely et al. 2019, ACP 19:11105 | https://acp.copernicus.org/articles/19/11105/2019/acp-19-11105-2019.pdf | kiely2019_acp.pdf/.txt |
| LIT19–LIT28 | Kiely et al. 2020, ERL 15:094054 (White Rose copy) | https://eprints.whiterose.ac.uk/168411/1/Kiely_2020_Environ._Res._Lett._15_094054.pdf | kiely2020_erl.pdf/.txt |
| LIT29–LIT32 | Liu et al. 2020, RSE 237:111557 (EarthArXiv postprint) | https://eartharxiv.org/repository/object/1014/download/2253/ | liu2020_rse_preprint.pdf/.txt |
| LIT33 | Wooster et al. 2018, Remote Sensing 10:495, abstract as deposited at Crossref | https://api.crossref.org/works/10.3390/rs10040495 | wooster2018_crossref.json/.txt |
| LIT37 | Marlier et al. 2013, Nature Climate Change (PMC4219417) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4219417/fullTextXML | marlier2013_pmc.xml/.txt |
| LIT38 | Field et al. 2016, PNAS, significance statement as deposited at Crossref | https://api.crossref.org/works/10.1073/pnas.1524888113 | field2016_crossref.json/.txt |
| LIT39 | International Medical Research Journal 5(2), "Particulate air pollution haze due to the 1997 forest fires and effects on deaths in Malaysia" | https://imrj.nih.gov.my/images/Journal%20Articles/Volume%205/Volume%205_issue%202/VOL5_2_5.%20Particulate%20air%20pollution%20haze%20due%20to%20the%201997%20forest%20fires%20and%20effects%20on%20deaths%20in%20Malaysia.pdf | imrj_1997_malaysia_pm10.pdf/.txt |
| LIT40 [S] | Tan, Latif & Ashfold 2023, AAQR, "Assessment of Malaysia-wide PM2.5 Forecasts from a Global Model" (doi 10.4209/aaqr.220444) | https://aaqr.org/articles/aaqr-22-12-oa-0444 | blocked (403); snippet only |
| GRO1–GRO7, GRO10, GRO11 | Grosvenor et al. 2024, Communications Earth & Environment (PMC11531407) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11531407/fullTextXML | grosvenor2024_pmc.xml/.txt |
| GRO8, GRO9 | DataCite record of the Palangka Raya 2019 sensor data (doi 10.18742/25533376) | https://api.datacite.org/dois/10.18742/25533376 | datacite_grosvenor2019_purpleair.json |
| STD1–STD3 | PP 22/2021, Lampiran VII (JDIH Setkab; Wayback capture of 2023-04-01; copied from the air-quality research) | https://jdih.setkab.go.id/PUUdoc/176367/Lampiran_VII_Salinan_PP_Nomor_22_Tahun_2021.pdf | aq_pp22_2021_lampiran_VII.pdf/.txt |
| STD4–STD6 | WHO global air quality guidelines 2021 (Wayback capture of 2024-12-26; copied from the air-quality research) | https://iris.who.int/bitstream/handle/10665/345329/9789240034228-eng.pdf | aq_who_aqg_2021.pdf/.txt |
| STD7–STD9, STD13, [V\*] tables | PermenLHK P.14/MENLHK/SETJEN/KUM.1/7/2020 (BN 2020 No. 774); page images p-10 and p-14 read by eye | https://peraturan.go.id/files/bn774-2020.pdf | aq_permenlhk-14-2020-bn774.pdf/.txt, aq_permenlhk-14-2020-bn774-annex-ocr.txt, aq_permenlhk14_p-10.png |
| STD10–STD12 | Green Network Asia (Indonesia), opinion, 22 Jun 2026, on Permen LH 5/2026 (copied from the air-quality research) | https://greennetwork.id/?p=12504 | aq_greennetwork_permen_lh_5_2026.html/.txt |
| GND1–GND4 | data.gov.sg, "Historical 1-hr PM2.5" metadata | https://api-production.data.gov.sg/v2/public/api/datasets/d_6c0d5fc34838b12472475fdb73c0af29/metadata | sg_hist_1hr_pm25_meta.json |
| GND5–GND8 | data.gov.my, "Monthly Air Pollution" | https://data.gov.my/data-catalogue/air_pollution | my_datagov_air_pollution.html/.txt |
| GND9, GND10 | ASMC terms of use | https://asmc.asean.org/terms-of-use/ | asmc_terms.html/.txt |
| GND11–GND13 | ASMC, Review of Regional Haze Situation for September 2026 | https://asmc.asean.org/review-of-regional-haze-situation-for-september-2026/ | asmc_review_2026_09.html/.txt |
| GND14 | ASMC hotspot information page | https://asmc.asean.org/asmc-hotspot/ | asmc_hotspot.html/.txt |
| GND15 [S] | UIN Suska Riau, "Udara Pekanbaru jauh lebih tidak sehat dibandingkan data resmi", 14 Oct 2026 | https://satyasustainability.uin-suska.ac.id/index.php/2026/10/14/udara-pekanbaru-jauh-lebih-tidak-sehat-dibandingkan-data-resmi/ | not saved (HTTP 523); snippet only |
| NEWS1, NEWS2, NEWS23 | Kompas.com, 15 Oct 2026 | https://regional.kompas.com/read/2026/10/15/094202478/kualitas-udara-palangka-raya-masih-berbahaya-pm-25-tembus-8446-g-m-dan-ispa | news_kompas_20261015_palangkaraya.html/.txt |
| NEWS3, NEWS4 | Prokalteng (Jawa Pos), 20 Oct 2026 | https://prokalteng.jawapos.com/prohukrim/pro-kalteng/20/10/2026/kualitas-udara-palangka-raya-berbahaya-pm-2-5-sentuh-1-907/ | news_prokalteng_20261020_palangkaraya.html/.txt |
| NEWS5 | Kompas TV, BMKG forecast for 26–27 Oct 2026 | https://www.kompas.tv/regional/697946/bmkg-rilis-prakiraan-kualitas-udara-kalimantan-26-27-oktober-palangka-raya-potensi-berbahaya | news_kompastv_bmkg_forecast_2627oct.html/.txt |
| NEWS6 | Beritasatu, 25 Oct 2026 | https://www.beritasatu.com/nusantara/3036330/udara-palangka-raya-masuk-level-berbahaya-akibat-kabut-asap-karhutla | news_beritasatu_palangkaraya.html/.txt |
| NEWS7, NEWS8, NEWS25 | Tribrata News (Polri), 14 Oct 2026 | https://tribratanews.polri.go.id/blog/nasional-3/sudah-37-hari-kualitas-udara-di-palangka-raya-berada-di-tingkat-berbahaya-107217 | news_tribrata_37hari_palangkaraya.html/.txt |
| NEWS9, NEWS10, NEWS27 | Sumeks (Disway), 20 Oct 2026 | https://sumeks.disway.id/palembang-update/read/799067/udara-palembang-dan-jambi-berbahaya-pagi-20-oktober-2026-pm25-tembus-4621-%C2%B5gm%C2%B3 | news_sumeks_20261020_palembang_jambi.html/.txt |
| NEWS11, NEWS28 | IDN Times Sumsel, 24 Oct 2026 | https://sumsel.idntimes.com/news/sumatra-selatan/tak-ramah-balita-dan-lansia-ispu-palembang-dan-pali-masih-berbahaya-00-pbgds-584pm9 | news_idntimes_palembang_pali.html/.txt |
| NEWS12, NEWS24 | Halojambi, 24 Oct 2026 | https://halojambi.com/detail/47287/ispu-kota-jambi-tembus-423-pada-sabtu-pagi-kualitas-udara-masuk-kategori-berbahaya | news_halojambi_ispu423.html/.txt |
| NEWS13, NEWS26 | Riau Aktual, 6 Oct 2026 | https://riauaktual.com/news/detail/122844/kabut-asap-makin-pekat-udara-pekanbaru-tembus-level-berbahaya | news_riauaktual_pekanbaru_berbahaya.html/.txt |
| NEWS14 | Riau News, 25 Oct 2026 | https://www.riaunews.com/2026/10/25/kualitas-udara-pekanbaru-membaik-usai-diguyur-hujan-pm2-5-turun-ke-angka-85-%C2%B5g-m%C2%B3/ | news_riaunews_20261025_pekanbaru.html/.txt |
| NEWS15 | Pontianak Post, 13–14 Oct 2026 | https://pontianakpost.jawapos.com/amp/metropolis/2610130106/kualitas-udara-pontianak-kembali-berbahaya-hotspot-kalteng-tembus-1561-titik | news_pontianakpost_20261013.html/.txt |
| NEWS16 | Kompas.com (Makassar), 13 Oct 2026 | https://makassar.kompas.com/read/2026/10/13/063333478/asap-karhutla-papua-sampai-ke-sulsel-kualitas-udara-memburuk-sejak | news_kompas_20261013_papua_sulsel.html/.txt |
| NEWS17 | CNN Indonesia, 13 Oct 2026 | https://www.cnnindonesia.com/nasional/20261013140931-20-1414808/sekolah-di-asmat-hingga-sorong-perpanjang-pjj-imbas-karhutla-papua | news_cnnid_20261013_papua_pjj.html/.txt |
| NEWS18–NEWS21 | Wikipedia bahasa Indonesia, "Kabut asap Asia Tenggara 2026" (fetched 29 Oct 2026; secondary) | https://id.wikipedia.org/wiki/Kabut_asap_Asia_Tenggara_2026 | wiki_id_kabut_asap_2026.html/.txt |
| NEWS22 | English Wikipedia, "2015 Southeast Asian haze" (secondary) | https://en.wikipedia.org/wiki/2015_Southeast_Asian_haze | wiki_en_haze_2015.html/.txt |
| POP1, POP2 | WorldPop hub REST, age structures R2025A 1 km, IDN | https://hub.worldpop.org/rest/data/age_structures/G2_CN_Age_R25A_1km?iso3=IDN | worldpop_rest_G2_CN_Age_R25A_1km_IDN.json |
| POP3 | WorldPop licence | https://hub.worldpop.org/data/licence.txt | worldpop_licence.txt |
| POP4–POP7 | HDX, COD-AB Indonesia (package metadata) | https://data.humdata.org/api/3/action/package_show?id=cod-ab-idn | hdx_cod_ab_idn.json |
| POP8, POP9 | BPS, Term of Use | https://www.bps.go.id/en/term-of-use | bps_term_of_use.html/.txt |
| POP10, POP11 | BPS WebAPI developer page (Ketentuan Penggunaan) | https://webapi.bps.go.id/developer/ | bps_webapi_developer.html/.txt |

Other [S] items, not page-ready:
- Brunei's 4 stations: IQAir's Brunei page, https://www.iqair.com/as/brunei.
- Malaysia's APIMS "data request portal": MASTIC listing, https://mastic.mosti.gov.my/services/radars/datasetpublic_view.php?editid1=84.
- Bukit Kototabang aerosol records: CATCOS, https://www.psi.ch/catcos/.
- Copernicus Sentinel data licence: the Sentinel data legal notice, not fetched in this pass.
