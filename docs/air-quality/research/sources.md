# Weather, sources and the 2023 measures (Q4, Q5, Q6)

Research notes for the revamp "Your air app says the air is fine. Who measured it?"
Compiled 2026-10-27. Research only: nothing here has been computed from our own data yet.

## How to read this file

- **Tags.** [V] = copied word for word from a saved copy (only these can go on a page). [F] = from a fetch tool's summary. [S] = from a search-engine snippet or summary. [T] = a headline only.
- **Saved copies.** Every [V] quote names the saved text file it was copied from. All saved copies sit under `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/`, one folder per source, each with a `SOURCE` file giving the URL and fetch time. PDFs are kept next to their `pdftotext -layout` text (`name.txt`); for two-column PDFs a reading-order text (`name.plain.txt`, plain `pdftotext`) is also kept, and the quote names whichever file it was taken from. HTML pages are kept next to a tag-stripped text (`name.txt`). Abstracts marked "S2 record" are the publisher's abstract as returned by the Semantic Scholar API, saved as JSON.
- **Checking a quote.** A quote matches its file after collapsing white space, Unicode NFKC normalisation (µ/μ, ³/3), straightening curly quote marks, and re-joining words hyphenated across a line break. A script that did exactly this passed every [V] quote on 2026-10-27 (see the end of this file).
- **Indonesian quotes** keep the original words, followed by an English translation (EN).

### Terms used (defined once)

- **PM2.5**: particles smaller than 2.5 micrometres, measured in micrograms per cubic metre (µg/m³).
- **NO2**: nitrogen dioxide, a gas mostly from burning fuel (traffic, power plants, industry). It lives for hours, so it stays close to its source; that makes it a good tracer of traffic and plants.
- **Boundary layer** (or mixing layer, PBL): the lowest layer of air, which the sun's heating stirs; pollution emitted at the ground is diluted through its depth. Shallow at night, deep in the afternoon.
- **Inversion**: a layer where air gets warmer with height, which acts as a lid and traps pollution below it.
- **Monsoon**: the seasonal reversal of the prevailing wind. Over Java the west (wet) monsoon blows roughly December to March, the east (dry) monsoon roughly June to September.
- **Source apportionment**: estimating what share of the pollution people breathe comes from each source. A **receptor model** (CMB, PMF) does it from the chemistry of particles caught on filters. An **emission inventory** instead adds up what each sector emits, from fuel use; it says what is released, not what is breathed. A **dispersion or trajectory model** (HYSPLIT, CALPUFF) follows emissions downwind.
- **Deweathering** (meteorological normalisation): removing the effect of weather from a pollution series, usually with a machine-learning model, so that changes in emissions can be seen.
- **TROPOMI**: the instrument on the Sentinel-5P satellite that maps NO2 once a day, around 13:30 local time.

---

## 1. Summary

1. Bad air in Jakarta is a dry-season problem: PM2.5 runs high from about May to September, when the east monsoon brings east and north-east winds, little rain and slack air; a study of 2024 data finds wet-season PM2.5 about 40% lower.
2. Within a day the worst hours are night to morning: a 2024 radiosonde study finds PM2.5 strongly anti-correlated with mixing height in Jakarta, and BMKG pointed to an inversion at 1,500–2,000 m on the morning of 15 August 2023; the afternoon sea breeze and deeper mixing thin the air.
3. Fire smoke is not shown to drive Jakarta's bad days: no Jakarta-specific attribution was found for 2015, 2019 or 2023, and one regional model (2002–2008) attributes only 5% of Jakarta's PM2.5 deaths to fire emissions.
4. The only multi-site chemical source study (Vital Strategies with ITB, 88 filter-days, Oct 2018–Sep 2019, three sites) found vehicle exhaust 32–57% of PM2.5, plus coal combustion (14%, one site, wet season), open burning (9–11%), construction (13%, one site), road dust, soil and sea salt; it cannot separate local from regional sources.
5. Government emission inventories give bigger traffic shares (DKI: transport 67% of PM2.5 emissions, 2018 data; KLHK: transport 44% of "sources"), because they count what is emitted inside the city, not what is breathed.
6. In August 2023 officials gave three different numbers for the second-largest source (industry 31%, energy industry 25.17%, "34% PLTU"), and KLHK used Sentinel-5P NO2 maps to argue Suralaya's plume blows to the Sunda Strait; CREA's trajectory model put coal power at 5–31% (mean 9%) of daily PM2.5 in Central Jakarta in July–August 2023, mostly from plants east of the city.
7. Six utility coal plants within about 115 km total about 11.2 GW today (Global Energy Monitor, CC BY 4.0), including Suralaya (6,025 MW, 94 km west; 4,025 MW in 2023), Jawa-7 (1,982 MW, 83 km west), Lontar (1,260 MW, 42 km west) and Babelan (280 MW, 26 km east, upwind in the dry season).
8. The 2023 response came within three weeks: cabinet meeting 14 Aug; cloud seeding from 19 Aug; half of DKI civil servants working from home 21 Aug–21 Oct; Home Affairs instruction 2/2023 on 22 Aug; KLHK halted four firms 23 Aug; Suralaya units 1–4 cut from 28 Aug; emission-test fines 1–11 Sep; rooftop water mist; odd–even NOT extended.
9. No published evaluation corrects for weather. Officials themselves said the Suralaya cut did not lower pollution, and parliament's researchers said WFH eased traffic but not pollution.
10. A fair test needs deweathering, control years and a control area. The COVID-19 precedent: Jakarta's satellite NO2 fell about 28–40% in raw comparisons and more than weather explains, while PM2.5 showed no clear drop; so expect NO2 to respond and PM2.5 to barely move.

---

## 2. Q4. What makes a bad day in Jakarta

### 2.1 Season and monsoon winds

The dry season is the bad season, and its winds come from the east.

- **Vital Strategies and ITB (technical brief, published by DKI's portal 11 Oct 2021).** Filters at three sites, October 2018–March 2019 (wet) and July–September 2019 (dry).
  - [V] “In general, daily PM2.5 levels were higher in the dry season than the wet season, but the variability in pollution levels across the city was greater in the wet season than the dry season (Figure 2), possibly due to more influence of transported PM2.5 during the dry season. The prevailing wind for the wet season came from West and Southwest of Jakarta, whereas that for the dry season was from East and Northeast of Jakarta.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.txt`
  - URL: https://www.vitalstrategies.org/wp-content/uploads/Air-Pollution-in-Jakarta-A-Source-Apportionment-Study_Technical-Brief_ENG.pdf
- **Istiqomah, Santikayasa & Turyanti (2025), "Transboundary Trajectory Patterns of PM2.5 in The Lower Troposphere of Jakarta Region", Agromet 39(2):107–119, doi:10.29244/j.agromet.39.2.107-119 (CC BY).** Five monitoring stations, 2024, dry periods only, HYSPLIT trajectories.
  - [V] “Our results show PM2.5 concentrations during the wet season were ~40% lower than dry season, with an average concentration of 27.11 μg/m3 and were strongly influenced by monsoonal wind patterns in both seasons.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/agromet-hysplit-2025/agromet-hysplit-2025.plain.txt`
  - [V] “In the wet season, PM2.5 primarily originated from western regions of Jakarta, while in the dry season sources were predominantly from the east, which is consistent with prevailing monsoonal winds.” — same file.
  - URL: https://journal.ipb.ac.id/agromet/article/download/67371/32428/382159. Note: the 27.11 µg/m³ reads as the wet-season mean; the abstract does not say so outright.
- **Cholianawati et al. (2024), "Diurnal and Daily Variations of PM2.5 and its Multiple-Wavelet Coherence with Meteorological Variables in Indonesia", Aerosol and Air Quality Research 24:230158, doi:10.4209/aaqr.230158.** Seven cities, 2021 (S2 record of the abstract; the journal site refused our download).
  - [V] “Wavelet analysis also observes distinct scale periods that represent higher haze concentrations in Jakarta and Surabaya from May to September.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-cholianawati-2024/s2-cholianawati-2024.json`
- **CREA, "Work From Home (WFH) and other gimmicks cannot clear Jakarta's air", 25 Aug 2023.** US Embassy monitors (AirNow), 2020–2023.
  - [V] “The PM2.5 trend over the past five years shows a repeating pattern of high pollution periods, from May to September.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-wfh-gimmicks/crea-wfh-gimmicks.txt`
  - [V] “at around 40 μg/m3 in high pollution months (May to September)” and [V] “at 30 μg/m3 in the remaining months (October to April)” — same file. (Monthly means, January 2020–August 2023.)
  - URL: https://energyandcleanair.org/work-from-home-wfh-and-other-gimmicks-cannot-clear-jakartas-air/
- **KLHK (Ministry of Environment and Forestry), via Kontan, 16 Aug 2023.** Luckmi Purwandari, KLHK:
  - [V] “Luckmi menambahkan bahwa selama tiga bulan terakhir, riset menunjukkan bahwa setiap periode Juni-Agustus atau pada musim kemarau di mana angin muson timur bertiup, risiko kualitas udara yang buruk meningkat dibanding periode lain.” (EN: Luckmi added that over the last three months, research shows that every June–August period, the dry season when the east monsoon blows, the risk of poor air quality rises compared with other periods.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/kontan-klhk-bantah-pltu/kontan-klhk-bantah-pltu.txt`
  - URL: https://nasional.kontan.co.id/news/klhk-bantah-informasi-polusi-udara-di-jakarta-berasal-dari-pltu
- **President Joko Widodo, cabinet meeting 14 Aug 2023 (Kementerian Sekretariat Negara).**
  - [V] “antara lain kemarau panjang selama tiga bulan terakhir yang menyebabkan peningkatan konsentrasi polutan tinggi” (EN: among others, a long dry season over the last three months, which raised pollutant concentrations) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/setneg-ratas-20230814/setneg-ratas-20230814.txt`
  - URL: https://setneg.go.id/baca/index/bahas_kualitas_udara_jabodetabek_presiden_instruksikan_penanganan_jangka_pendek_hingga_panjang
- **Kusumaningtyas et al. (2018)**, Aerosol and Air Quality Research 18:2343–2354, is widely cited for a June–September peak: [S] "the maximum concentration of particulate matter occurs from June to September and then decreases from December to February" (a citing paper's wording, seen only in a search snippet). Its own abstract (below) does not give the months. Not verified.

**Plain reading:** the bad season lines up with the east monsoon (about May/June to September). In those months the wind comes from the east and north-east, over the industrial belt of Bekasi–Karawang, and rain is scarce.

### 2.2 The daily cycle: boundary layer and morning inversions

The worst hours are from late night to morning. A shallow mixing layer and inversions hold pollution near the ground; afternoon heating lifts it.

- **Cholianawati et al. (2024)** (S2 record), PM2.5 measured every half hour, mixing height from radiosondes:
  - [V] “in Jakarta, Surabaya, and Pontianak, the diurnals have a unimodal pattern with one peak at night until morning.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-cholianawati-2024/s2-cholianawati-2024.json`
  - [V] “The relationship between PM2.5 concentration and PBLH shows Jakarta, Surabaya, Padang, and Pontianak have a strong anti-correlation for different seasons” — same file. The abstract gives no correlation value; the full paper must be read for the number.
- **BMKG (national weather agency), statement to CNN Indonesia, published 29 Aug 2023.** Fachri Radjab, head of BMKG's climate-change information centre:
  - [V] “Dalam siklus harian, konsentrasi PM2.5 cenderung lebih tinggi lepas malam hari hingga menjelang pagi hari, dikarenakan saat malam hari udara lebih rapat karena massa udara yg turun dan membawa serta polutannya” (EN: In the daily cycle, PM2.5 tends to be higher from late night until morning, because at night the air is denser as the air mass sinks and carries its pollutants with it) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-bmkg-siklus/cnn-bmkg-siklus.txt`
  - [V] “Fachri mencontohkannya dengan data radiosonde pada 15 Agustus 2023 pukul 07.00 WIB. Saat itu, terlihat lapisan inversi sekitar ketinggian 1500-2.000 meter di Jakarta.” (EN: Fachri gave the example of radiosonde data on 15 August 2023 at 07:00 WIB, which showed an inversion layer at about 1,500–2,000 m over Jakarta.) — same file.
  - [V] “Di ketinggian tersebut, angin juga lemah, hanya 10 knot (5m/detik)” (EN: at that height the wind was also weak, only 10 knots, 5 m/s) — same file.
  - [V] “Pada sore hari, kondisi atmosfer sudah hangat, polutan lebih terangkat ke atas” (EN: in the afternoon the atmosphere is warm, and pollutants are lifted higher) — same file.
  - URL: https://www.cnnindonesia.com/teknologi/20230829050844-199-991623/bmkg-jelaskan-siklus-polusi-udara-dini-hari-pagi-tinggi-sore-turun. BMKG's own pages were not fetched (its terms forbid scraping); the sounding itself can be checked in NOAA's radiosonde archive (Section 6).
- **Batubara, Pratama & Nurlatifah (April 2026), "Tracing the Sources and Transport Pathways of Particulate in Jakarta Using the WRF-HYSPLIT Model During the July 2023 Pollution Episode", Jurnal Reka Lingkungan 14(1):13–26, doi:10.26760/rekalingkungan.v14i1.13-26.**
  - [V] “The presence of the southeast monsoon contributed to reduced atmospheric dispersion, resulting in prolonged pollutant residence times over the urban area.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/itenas-wrf-hysplit-2023/itenas-wrf-hysplit-2023.plain.txt`
  - [V] “Figure 3 highlights explicitly the peak of pollution on 6 July 2023, with PM2.5 levels reaching 139 µg/m³ in Central Jakarta” — same file (US Embassy monitor, hourly).
  - Caution: the same paper says 139 µg/m³ is [V] “more than 27 times the WHO-recommended daily limit of 5 µg/m³” — wrong: WHO's 24-hour guideline is 15 µg/m³; 5 µg/m³ is the annual one. Do not repeat the "27 times".
  - URL: https://ejurnal.itenas.ac.id/index.php/lingkungan/article/download/14334/4368

**Gap:** no peer-reviewed study found gives Jakarta's typical morning and afternoon mixing heights in metres. The radiosonde archive can supply them (Section 6).

### 2.3 Land–sea breeze

- **Hadi, Tsuda, Hashiguchi & Fukao (2000), "Tropical sea-breeze circulation and related atmospheric phenomena observed with L-band boundary layer radar in Indonesia", Journal of the Meteorological Society of Japan 78(2):123–140.** Boundary-layer radar at Serpong, 1992 onwards.
  - [V] “situated about 35 km inland south of the Java Sea coastline in the vicinity of Jakarta” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/jmsj-hadi-2000/jmsj-hadi-2000.plain.txt`
  - [V] “northerly wind (sea-breeze flow) which starts to reach the radar site around noon” — same file.
  - [V] “sea-breeze flow intensity was maximum around 1800 LT and sea-breeze circulation had ceased before 2100 LT” — same file.
  - [V] “The sea-breeze flow represented by northerly wind which became dominant below 1km and the southerly wind returning towards the sea in the upper layer constitute a complete sea-breeze circulation.” — same file.
  - [V] “the case of 11 October 1993 represents the general behavior of observed sea-breeze and PBL evolution in dry season periods” — same file.
  - URL: https://www.jstage.jst.go.jp/article/jmsj1965/78/2/78_2_123/_pdf
- The climatology paper by the same group, Hadi et al. (2002), "Sea-breeze circulation over Jakarta, Indonesia: a climatology based on boundary layer radar observations", Monthly Weather Review 130:2153–2166, was not retrieved.

**Plain reading:** on dry-season days a sea breeze from the north reaches 35 km inland by about noon, peaks around 18:00 and dies before 21:00; its inflow is less than 1 km deep. At night the flow reverses (land breeze) and the air near the ground is calm. Whether the sea breeze cleans the city or pushes harbour and coastal-plant emissions inland was not found in any Jakarta study. Note that Suralaya, Jawa-7 and Lontar all sit on the north-west coast.

### 2.4 Rain and washout

- **Kusumaningtyas, Aldrian, Wati, Atmoko & Sunaryo (2018), "The Recent State of Ambient Air Quality in Jakarta", Aerosol and Air Quality Research 18:2343–2354, doi:10.4209/aaqr.2017.10.0391** (S2 record; BMKG authors):
  - [V] “Based on the observational data, the ambient air quality in Jakarta improved during the period of our study (2000–2016).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-kusumaningtyas-2018/s2-kusumaningtyas-2018.json`
  - [V] “The causes of these favorable trends are climatic conditions—namely, an increasing trend of rainfall—and policy intervention.” — same file.
- **Cloud seeding, August 2023 (rain on purpose).** BRIN, via CNN Indonesia, 21 Aug 2023:
  - [V] “untuk pertama kali, Pemerintah menerapkan TMC (Teknologi Modifikasi Cuaca) mengurangi polusi udara di wilayah Jabodetabek.” (EN: for the first time, the government used weather modification to reduce air pollution in Jabodetabek.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-tmc-20230821/cnn-tmc-20230821.txt`
  - detikINET, 28 Aug 2023: [V] “Curah hujan paling deras adalah hujan pada Minggu (27/8) sore.” (EN: the heaviest rain fell on Sunday 27 August in the afternoon.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/detik-tmc-efektif/detik-tmc-efektif.txt`
- A sampling caveat that matters for Section 3: the Vital Strategies–ITB study took no samples on rainy days. [V] “with the exception of rainy days when no sampling was conducted.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.txt`

**Gap:** no Jakarta study found that measures how much one rainy day lowers PM2.5 (a washout coefficient). ERA5 rainfall against the monitors would answer it. The case's forecast model already has hourly ERA5 precipitation.

### 2.5 Fire smoke: did it reach Jakarta in 2015, 2019 or 2023?

Short answer: not shown. No study found attributes a measured share of Jakarta's PM2.5 to the 2015, 2019 or 2023 fires.

- **Lee et al. (2018), "Impacts of air pollutants from fire and non-fire emissions on the regional air quality in Southeast Asia", Atmospheric Chemistry and Physics 18:6141–6156 (CC BY).** A regional model, not measurements.
  - [V] “These simulations cover a time period from 2002 to 2008 and are driven by emissions from (a) fossil fuel burning only, (b) biomass burning only, and (c) both fossil fuel and biomass burning.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/acp-lee-2018/acp-lee-2018.plain.txt`
  - [V] “The premature mortality in Jakarta is mainly due to exposure to PM2.5 particles emitted from non-fire emissions (95 %), the same situation as in Hanoi (80 %).” — same file.
  - URL: https://acp.copernicus.org/articles/18/6141/2018/acp-18-6141-2018.pdf
- **Santoso, Lestiani, Kurniawati et al. (2020), "Assessment of Urban Air Quality in Indonesia", Aerosol and Air Quality Research, doi:10.4209/aaqr.2019.09.0451** (BATAN/BRIN; S2 record). It names the fire-hit cities in 2015, and Jakarta is not among them:
  - [V] “During the forest fire episodes of 2015, the average daily PM2.5 concentrations in Pekanbaru and Palangka Raya rose above the national daily ambient standard (65 µg m–3).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-santoso-2020/s2-santoso-2020.json`
- **Batubara et al. (2026)**, July 2023 episode:
  - [V] “The results indicate that PM2.5 transport into Jakarta was predominantly influenced by air masses originating from the east and southeast, associated with industrial activities, power plants, and local fire events in surrounding regions.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/itenas-wrf-hysplit-2023/itenas-wrf-hysplit-2023.plain.txt` (no share given).
- **CREA (25 Aug 2023)**, a claim without a number: [V] “In addition, forest fires even further away from Jakarta occasionally contribute in a very significant way.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-wfh-gimmicks/crea-wfh-gimmicks.txt`
- Note on geography: in the dry season Jakarta's wind comes from the east and north-east (2.1), while the big peat fires are to the north-west (Sumatra) and north (Kalimantan). That fits the small fire share, but it is a reading, not a finding. The case's FIRMS fire table (95–119°E, 9°S–6°N) plus back-trajectories could test 2015, 2019 and 2023 directly.

### 2.6 What this means for the study

- Weather alone moves PM2.5 by tens of percent between seasons, and by more between night and afternoon. Any comparison of "before" and "after" a measure must hold weather fixed (Section 4.3).
- The variables that matter, in published Jakarta work: wind direction and speed (monsoon), mixing height and inversions (night and morning), rain, and the sea breeze. ERA5 carries all except the inversion, which needs the radiosonde.

---

## 3. Q5. Where the pollution comes from

### 3.1 Two kinds of evidence, and why they disagree

- A **receptor study** measures the particles people breathe at a site and asks which sources' chemical fingerprints add up to them. It counts pollution blown in from outside the city and particles formed in the air from gases.
- An **emission inventory** adds up what each sector emits inside a boundary, from fuel use. It is not what anyone breathes, and it misses sources outside the boundary (such as coal plants in Banten and West Java).
- **Dispersion and trajectory models** (CREA's HYSPLIT and CALPUFF) follow a named source downwind. Their results depend on assumed emissions and chemistry.
- So "transport is 67%" (inventory), "vehicle exhaust is 32–57%" (receptor) and "coal power is 9% on average" (trajectory) answer three different questions. A page should say which question each number answers.

### 3.2 Vital Strategies with ITB: the receptor study (sampling 2018–2019)

- **Publisher, title, date:** Vital Strategies, "Main Sources of Air Pollution in DKI Jakarta: Technical Brief" (no date printed). DKI's Jakarta Rendah Emisi portal posted it on 11 Oct 2021 (page metadata). Companion summary and policy brief (English and Indonesian) saved too.
- **Method, sites, sample size:**
  - [V] “ITB collected 24-hour filter samples of PM2.5 at three urban background sampling sites that were interspersed in different districts of Jakarta: Gelora Bung Karno (GBK), Kebon Jeruk and Lubang Buaya (Figure 1).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.txt`
  - [V] “There were two sampling periods: one wet season (October 2018 to March 2019) and one dry season (July to September 2019).” — same file.
  - Samples per site (Figure 1): west residential site [V] “Wet: 12 samples; Dry: 10 samples”, central mixed site [V] “Wet: 32* samples; Dry: 9 samples”, east mixed site [V] “Wet: 9 samples; Dry: 16† samples” — same file. Total 88 filter-days.
  - [V] “In this study, the U.S. Environmental Protection Agency’s Chemical Mass Balance (CMB), version 8.2” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.plain.txt`. A PMF run on one site's wet-season samples was used as a check.
- **Results (shares of PM2.5 mass):**
  - [V] “The leading primary sources of ambient PM2.5 pollution in Jakarta were vehicle exhaust (32%–57%), non-vehicular emissions (17%–46% including those with natural origins such as sea salt), and secondary formation of particles (1%–16%; secondary aerosols)” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.txt`
  - Wet season: [V] “During the wet season, exhaust from gasoline and diesel vehicles was a leading source of air pollution, contributing to 32% to 41% of ambient particulate level across the city.” — same file.
  - Coal: [V] “coal combustion (14%) was observed to be the second leading source in Lubang Buaya after vehicle exhaust” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.plain.txt` (wet season).
  - Dry season: [V] “Contribution from exhaust from gasoline and diesel vehicles across the city was higher in the dry season (42%–57%) than in the wet season (Figure 4). Sea salt was another major source of ambient PM2.5 level, contributing 19% to 22%” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.txt`
  - [V] “Open burning (9%) remains a major source of polluted air in east Jakarta (Lubang Buaya). Secondary aerosols accounted for 1–7% of ambient PM2.5 level.” — same file.
  - Summary sheet figures (not quoted, read from `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-summary/vs-summary.txt`): vehicles 32–41% wet, 42–57% dry; open burning 11% wet, 9% dry; secondary aerosol 6–16% wet, 1–7% dry; paved road dust 1–6% wet, 9% dry; coal combustion 14% wet; resuspended soil 10–18% dry; construction 13% wet; sea salt 1–10% wet, 19–22% dry. Unidentified mass: 22–31% in the wet season, under 1% to 17% in the dry season (technical brief).
- **Limits, in the authors' words:**
  - [V] “This study cannot pinpoint the exact place of emission of these pollution sources, nor can it determine the relative contributions from local and regional sources.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.txt`
  - [V] “Results from this study should be interpreted with caution given the small sample size, and limited data on scarcity in known source profiles for CMB analysis.” — same file.
  - On coal plants: [V] “Although there is no CFPP located within Jakarta’s city boundary, there are clusters of CFPP units east (~20km) and west (~55km) of Jakarta.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.plain.txt` (CFPP = coal-fired power plant).
- **Inconsistencies inside the source (flag before use):**
  - Lubang Buaya is labelled the "East mixed site" in Figure 1, but the results text calls it [V] “56 µg/m3 in west of Jakarta (Lubang Buaya)” (`vs-tech-brief.txt`, same folder as above). It is in East Jakarta.
  - Figure 1 puts the 32 TCAP-funded wet-season samples at the central site (GBK), while a footnote says the PMF check used [V] “the 32 samples collected at Kebon Jeruk site during the wet season” (`vs-tech-brief.plain.txt`).
  - DKI's portal says the work ran [V] “Sepanjang tahun 2019 hingga 2020” (EN: through 2019 to 2020) and that [V] “Dua metode statistik (model reseptor) digunakan” (EN: two statistical methods, receptor models, were used) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/dki-rendahemisi-sa/dki-rendahemisi-sa.txt`. The brief itself gives sampling from October 2018 to September 2019.
  - Mean PM2.5 over the sampling days: 39 µg/m³ (GBK), 41 (Kebon Jeruk), 56 (Lubang Buaya). Rainy days were skipped (2.4).

### 3.3 BRIN / ex-BATAN receptor work (Santoso, Lestiani and colleagues)

- **Santoso, Lestiani & Markwitz (2013), "Characterization of airborne particulate matter collected at Jakarta roadside of an arterial road", Journal of Radioanalytical and Nuclear Chemistry 297(2):165–169, doi:10.1007/s10967-012-2350-5.** A roadside site, so not representative of what most people breathe. Shares seen only in a search summary: [S] "soil (9.2 %), construction mixed with road dust (20.9 %), motor vehicles (31.5 %), biomass burning mixed with seasalt (30.9 %), and industry (7.5 %)", by PMF, Pondok Indah intersection, 2008–2009. The publisher page blocked our download, and the S2 record has no abstract. **Unverified; needs the paper.**
  - Vital Strategies describes this as the only earlier receptor study: [V] “results of the only receptor-based source apportionment study for Jakarta, published in 2008, are quite dated now, and likely biased, as the study estimated the contributing PM2.5 sources near a roadside monitor in the city.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/vs-tech-brief/vs-tech-brief.plain.txt`. Its own footnote cites the 2013 paper, so "2008" may refer to the sampling or be a slip.
- **Santoso et al. (2020)**, 16 cities, 2010–2017, weekly 24-hour filters (S2 record):
  - [V] “This study assessed the urban air quality in 16 large Indonesian cities on the islands of Java, Sumatra, Kalimantan, Sulawesi, Maluku, and Papua from 2010 till 2017.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-santoso-2020/s2-santoso-2020.json`
  - [V] “The percentage of BC, which is associated with traffic emission and biomass burning, averaged between 15% and 26% (a significant fraction) in the PM2.5.” — same file (BC = black carbon, soot). This study reports composition, not a source split for Jakarta.
- **Gap:** no BRIN/BATAN PMF source split for an urban-background Jakarta site was found in this pass. The 2008 Santoso, Hopke et al. PMF paper (Science of the Total Environment 397:229–237) covers Bandung and Lembang, not Jakarta.

### 3.4 Emission inventories (what is emitted, not what is breathed)

- **DKI Jakarta Environment Agency (DLH) with Vital Strategies, inventory study done in 2020 on 2018 data; posted on the Jakarta Rendah Emisi portal 11 Oct 2021.**
  - [V] “Kajian yang menggunakan data tahun 2018 ini secara keseluruhan mencakup sektor transportasi, industri pengolahan, industri energi, residensial, dan konstruksi.” (EN: The study, using 2018 data, covers transport, manufacturing, energy industry, residential and construction.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/dki-rendahemisi-inventory/dki-rendahemisi-inventory.txt`
  - [V] “terutama untuk polutan NOx (72,40%), CO (96,36%), PM10 (57,99%), dan PM2.5 (67,03%).” (EN: transport is the main source especially of NOx 72.40%, CO 96.36%, PM10 57.99% and PM2.5 67.03%.) — same file.
  - [V] “Sementara itu sektor industri pengolahan menjadi sumber polusi terbesar untuk polutan SO2 (61,96%) dan merupakan kontributor terbesar kedua untuk NOx (11,49%), PM10 (33,9%), dan PMs2.5 (26,81%).” (EN: Manufacturing is the biggest source of SO2, 61.96%, and second for NOx 11.49%, PM10 33.9% and PM2.5 26.81%.) — same file.
  - URL: https://rendahemisi.jakarta.go.id/en/article/41/transportation-and-processing-industry-become-the-biggest-contributor-of-air-pollution-in-jakarta
  - Small conflict: BPK's (Audit Board) 2021 news digest gives CO as [V] “CO 92,36 persen” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/bpk-catber-2021/bpk-catber-2021.plain.txt`; CNN Indonesia lists PM2.5 transport as [V] “1. Transportasi (67,04 persen)” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-daerah-penyumbang-20230830/cnn-daerah-penyumbang-20230830.txt`. Use the DKI portal's 67.03%.
- **ITB inventory (Puji Lestari, 2019), as reported by DKI's portal:** [V] “Puji Lestari dari Insitut Teknologi Bandung (ITB) di tahun 2019 yang mengungkapkan bahwa sektor transportasi menjadi kontributor terbesar untuk polutan CO (93%), NOx (57%), dan PM2.5 (46%).” (EN: ITB's 2019 study found transport the biggest contributor of CO 93%, NOx 57% and PM2.5 46%.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/dki-rendahemisi-inventory/dki-rendahemisi-inventory.txt`. Peer-reviewed version: Lestari et al. (2022), "Emissions and spatial distribution of air pollutants from anthropogenic sources in Jakarta", Atmospheric Pollution Research, doi:10.1016/j.apr.2022.101521 (not read).
- **CREA's wider-area inventory (CEDS, 2019, 200 km around Jakarta):**
  - [V] “The power sector is the dominant source of SO2 emissions, while transportation is the largest source of NOx emissions, followed by the power and industrial sectors.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-wfh-gimmicks/crea-wfh-gimmicks.txt`
  - CNN Indonesia gives CREA's shares: [V] “CREA mengungkap sektor ketenagalistrikan (PLTU) menjadi sumber emisi SO2 yang dominan (93 persen), dan transportasi menjadi sumber emisi NOx terbesar (56 persen), disusul oleh sektor ketenagalistrikan dan industri.” (EN: power plants are the dominant SO2 source, 93%; transport the largest NOx source, 56%.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-daerah-penyumbang-20230830/cnn-daerah-penyumbang-20230830.txt`

### 3.5 KLHK's statements in August 2023 (three numbers for one slice)

- **13 Aug 2023 media briefing, Sigit Reliantoro (Director General of Pollution Control), reported by Kompas, 17 Aug 2023:**
  - [V] “Sigit menjelaskan, berdasarkan hasil inventarisasi dari beberapa kajian, sumber pencemar udara Jakarta didominasi oleh sumber pencemar lokal.” (EN: Sigit explained that, according to inventories from several studies, Jakarta's pollution sources are dominated by local sources.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/kompas-sigit-20230817/kompas-sigit-20230817.txt`
  - [V] “Sektor transportasi menjadi penyumbang 44 persen sumber pencemar, diikuti sektor industri 31 persen, manufaktur 10 persen, perumahan 14 persen, dan komersial satu persen.” (EN: Transport contributes 44% of pollution sources, followed by industry 31%, manufacturing 10%, housing 14% and commercial 1%.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/kompas-sigit-20230817/kompas-sigit-20230817.txt`
  - Parliament's research service (DPR Puslit, "Isu Sepekan", third week of Aug 2023) repeats the same split: [V] “Kementerian Lingkungan Hidup dan Kehutanan (KLHK) menyatakan bahwa sektor transportasi menjadi penyumbang polusi udara terbesar dengan 44 persen, diikuti oleh sektor industri (31 persen), manufaktur (10 persen), perumahan (14 persen), dan komersial (1 persen).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/dpr-isu-sepekan-aug2023-III/dpr-isu-sepekan-aug2023-III.plain.txt`
- **The same briefing as reported by CNN Indonesia (30 Aug 2023, updated 11 Sep):**
  - [V] “Dalam data yang dipaparkannya, penyumbang emisi terbanyak yakni 44 persen dari transportasi. Kemudian, Sektor industri energi 25,17 persen, manufaktur industri 10 persen, perumahan 14 persen dan komersial 1 persen.” (EN: In the data he presented, the largest contributor is transport at 44%; then energy industry 25.17%, manufacturing 10%, housing 14% and commercial 1%.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-daerah-penyumbang-20230830/cnn-daerah-penyumbang-20230830.txt`
  - On Suralaya: [V] “Sudah terkonfirmasi, bahwa sebagian besar masuk ke Selat Sunda, tidak ke arah ke Jakarta” (EN: It is confirmed that most of it goes into the Sunda Strait, not towards Jakarta.) — same file.
  - Evidence offered: [V] “Dirjen Pengendalian Pencemaran dan Kerusakan Lingkungan (PPKL) KLHK Sigit Reliantoro mengklaim hal tersebut dibuktikan dengan hasil satelit Sentinel-5P yang memuat informasi sebaran tropospheric column density untuk beberapa gas termasuk gas nitrogen dioksida (NO2).” (EN: Sigit claimed this was proven by Sentinel-5P satellite results on the tropospheric column of gases including NO2.) — same file.
- **Minister Siti Nurbaya, at the palace, 28 Aug 2023 (CNBC Indonesia, 4 Sep 2023):**
  - [V] “Jadi, dikonfirmasi kembali bahwa angka-angka yang dilihat sebagai sumber pencemaran atau penurunan kualitas udara yaitu 44% kendaraan, 34% PLTU, dan sisanya adalah lain-lain, termasuk rumah tangga, dari pembakaran dan lain-lain” (EN: So it is reconfirmed that the figures for the sources are 44% vehicles, 34% coal power plants, and the rest other, including households and burning.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnbc-pltu-20230904/cnbc-pltu-20230904.txt`
- **KLHK, 16 Aug 2023 (Kontan):** [V] “Namun, data yang ada menunjukkan arah angin bukan menuju Jakarta, berbeda dengan gambar simulasi yang beredar di masyarakat” (EN: But the data show the wind is not blowing towards Jakarta, unlike the simulated images circulating among the public.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/kontan-klhk-bantah-pltu/kontan-klhk-bantah-pltu.txt`
- **Reading:** 44% is constant; the second slice is "industry 31%", "energy industry 25.17%" or "34% PLTU", depending on the report. These look like shares of an emission inventory (sector fuel use), not of PM2.5 breathed, and no KLHK document behind them was found. KLHK's own press release was not found (its enforcement site did not resolve). **Treat all three as statements, not findings.**

### 3.6 CREA's 2023 analyses of coal plants around Jakarta

- **"Work From Home (WFH) and other gimmicks cannot clear Jakarta's air", Lauri Myllyvirta, Hubert Thieriot, Katherine Hasan, 25 Aug 2023.** Method: HYSPLIT trajectories with 1° GDAS weather, plant emissions from CREA–IESR work, compared with the US Embassy Central Jakarta monitor, July–August 2023.
  - [V] “Jakarta is surrounded by a dozen large coal power plants within a distance of 100 kilometres.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-wfh-gimmicks/crea-wfh-gimmicks.txt`
  - [V] “The estimated contribution of coal power emissions to daily PM2.5 concentrations measured in Central Jakarta between July and August 2023 has varied between 2 to 12 µg/m3, at an average of 4 µg/m3. The share of coal power in total PM2.5 levels can be estimated at 5 to 31%, with an average contribution of 9%. Individual coal power plants with the largest average contribution to pollution levels in Jakarta over this period were Indramayu, Cilacap, and Cikarang Babelan.” — same file.
  - Model fit and assumptions: [V] “p-value < 1e-15, R-squared 30%. HYSPLIT was run with 1-degree GDAS meteorological data.” and [V] “The contribution SO2 and NOx emissions to PM2.5 concentrations was calculated using a conversion rate of 20% and 30%, respectively” — same file.
  - Its critique of KLHK: [V] “For instance, in a recent media briefing, an analysis of a single coal power plant that is downwind of Jakarta during the dry season was presented by the Ministry’s representative, to make the case that coal power does not have much contribution to the air pollution problem.” — same file.
  - CNN Indonesia lists the 11 plants in CREA's run: Cikarang Babelan, Indramayu, Cilacap, Lontar, Cirebon, Fajar, Pindo Deli II, Purwakarta Indorama, DSS Serang, Pelabuhan Ratu, Labuan (`cnn-daerah-penyumbang-20230830.txt`). **Suralaya is not on that list**, which agrees with KLHK on that one plant but not on coal in general. Indramayu (~180 km) and Cilacap (~300 km) are far beyond 100 km.
- **"Air quality impacts of the Banten-Suralaya complex", Jamie Kelly, Lauri Myllyvirta, Vera Tattari, Katherine Hasan, 12 Sep 2023.** Method: CALPUFF dispersion model (Exponent, 2015) with a health impact assessment.
  - [V] “More specifically, the research in this health impact assessment (HIA) shows that the 6 GW Banten-Suralaya complex leads to annual mean PM2.5 concentrations of 0.2-0.4 μg m-3 in Jakarta” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-suralaya-page/crea-suralaya-page.txt`
  - URL: https://energyandcleanair.org/publication/air-quality-impacts-of-the-banten-suralaya-complex/
- **Reading:** CREA's own numbers make Suralaya a small annual contributor to Jakarta (0.2–0.4 µg/m³), while coal plants east of the city, upwind in the dry season, matter more on bad days. Both CREA results are models; neither is peer-reviewed.

### 3.7 Coal power plants within about 100 km (Global Energy Monitor)

Source: Global Energy Monitor (GEM) wiki pages, part of the Global Coal Plant Tracker (GCPT). Licence:
- [V] “© Global Energy Monitor. Global Coal Plant Tracker, January 2026 release. Distributed under a Creative Commons Attribution 4.0 International License.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-api-metadata/gem-api-metadata.json` (from https://api.globalenergymonitor.org/catalog/metadata). The full spreadsheet sits behind a download form (not used: no registration). GEM's download form also mentions a commercial exemption; we are non-commercial.

Distances are great-circle distances we computed from Monas (6.1754°S, 106.8272°E) to GEM's coordinates. Capacities are GEM's "at least" figures as of the January 2026 pages.

| Plant (GEM name) | Capacity, MW | Where | GEM coordinates | Distance, direction from Monas | Dry-season position |
|---|---|---|---|---|---|
| Cikarang Babelan | 280 | Muara Bakti, Babelan, Bekasi | 6.11607°S, 107.05197°E | 26 km, east | upwind |
| Banten Lontar | 1,260 | Kemiri, Tangerang Regency | 6.058874°S, 106.4643°E | 42 km, west | downwind |
| Jawa-7 | 1,982 | Desa Terate, Kramatwatu, Serang | 5.991694°S, 106.1008°E | 83 km, west | downwind |
| Banten Suralaya | 6,025 (4,025 in Aug 2023) | Pulomerak, Cilegon | 5.8919073°S, 106.0302341°E | 94 km, west-north-west | downwind |
| Pelabuhan Ratu | 1,050 | Pelabuhan Ratu, Sukabumi | 7.0242°S, 106.5464°E | 99 km, south-south-west | across the hills |
| Banten Labuan | 600 | Labuan, Pandeglang | 6.392179°S, 105.82778°E | 113 km, west | downwind |

- [V] quotes for the capacities (first sentence of each GEM page):
  - “Banten Suralaya power station is an operating power station of at least 6025-megawatts (MW) in Pulomerak, Cilegon, Jawa, Indonesia.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-banten-suralaya/gem-banten-suralaya.txt`
  - “Jawa-7 power station is an operating power station of at least 1982-megawatts (MW) in Desa Terate, Kramatwatu, Serang, Jawa, Indonesia.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-jawa7/gem-jawa7.txt`
  - “Banten Lontar power station is an operating power station of at least 1260-megawatts (MW) in Kemiri, Tangerang Regency, Jawa, Indonesia.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-banten-lontar/gem-banten-lontar.txt`
  - “Cikarang Babelan power station is an operating power station of at least 280-megawatts (MW) in Muara Bakti, Babelan, Bekasi, Jawa, Indonesia.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-cikarang-babelan/gem-cikarang-babelan.txt`
  - “Banten Labuan power station is an operating power station of at least 600-megawatts (MW) in Labuan, Pandeglang, Jawa, Indonesia.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-banten-labuan/gem-banten-labuan.txt`
  - “Pelabuhan Ratu power station is an operating power station of at least 1050-megawatts (MW) in Pelabuhan Ratu, Sukabumi, Jawa, Indonesia.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-pelabuhan-ratu/gem-pelabuhan-ratu.txt`
- Suralaya's 6,025 MW includes Jawa-9 and Jawa-10 (2 × 1,000 MW), which GEM says were still being finished in 2025: [V] “As of April 2025, Jawa-9 and Jawa-10 were expected to begin operating by the end of the year.” — `gem-banten-suralaya.txt` (path above). So in August 2023 the complex was about 4,025 MW (units 1–8); units 1–4 are 4 × 400 MW (3.6 below).
- Total of the six: 11,197 MW today, about 9.2 GW in August 2023.
- Captive (industrial) coal plants listed in GEM's Indonesia category that sit in the same belt, not yet looked up: Banten Serang, Bojonegara Serang, Cilegon PTIP, Indah Kiat Serang, Merak, Pindo-Deli-II (Karawang), Purwakarta Indorama (`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/gem-category-id-coal/gem-category-id-coal.txt`). Parliament's researchers counted [V] “(10 PLTU berada di Banten dan 6 PLTU berlokasi di Jawa Barat)” (EN: 10 coal plants in Banten and 6 in West Java) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/dpr-isu-sepekan-aug2023-III/dpr-isu-sepekan-aug2023-III.plain.txt`.
- Large non-power industry within 100 km (steel in Cilegon, cement, the Bekasi–Karawang estates, paper at Karawang) was not tabulated in this pass; GEM's steel and cement trackers would be the next stop.

### 3.8 What published satellite NO2 studies show over Jakarta

- **Cooper et al. (2022), "Global fine-scale changes in ambient NO2 during COVID-19 lockdowns", Nature 601:380–387 (open access).** TROPOMI, 215 cities, weather effect estimated with the GEOS-Chem model:
  - [V] “Jakarta, Manila, Istanbul, Los Angeles and Buenos Aires among others had decreased NO2, despite similarly unfavourable meteorological conditions.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/nature-cooper-2022/nature-cooper-2022.txt`
  - [V] “Consistent analysis of individual cities as enabled by this dataset reveals a mean observed decrease of 32 ± 2% for these 215 cities.” — same file. Jakarta's own percentage is not in the main text (likely in the supplementary data; not retrieved).
  - URL: https://www.nature.com/articles/s41586-021-04229-0
- **Prasetyo, Bashit, Yusuf & Rassarandi (2023), "Analysis The Effect of Large-Scale Social Restrictions on Air Quality in DKI Jakarta", Journal of Applied Geospatial Information 7(2).** Sentinel-5P in Google Earth Engine, no weather correction:
  - [V] “The results showed that the ratio of the average concentrations of NO2, CO and SO2 gases in DKI Jakarta decreased respectively to 27.70%; 10.20%; 42.06%.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/jagi-psbb-no2/jagi-psbb-no2.plain.txt`. The wording is ambiguous ("decreased ... to"); it most likely means "by". Low-tier journal; use only as a supporting figure.
- **CREA (25 Aug 2023), Sentinel-5P, 12 Mar–5 May 2020 against the same dates in 2019, no weather correction:**
  - [V] “With the WFH in place, Jakarta saw approximately a 40% drop in NO2 levels in comparison to 2019 levels, indicating a dramatic fall in urban emissions as economic and social activities in the city were reduced.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-wfh-gimmicks/crea-wfh-gimmicks.txt`
- **KLHK (August 2023)** used Sentinel-5P NO2 maps to argue Suralaya's plume drifts to the Sunda Strait (3.5). The maps were shown at a briefing and not published as a study.
- **Beirle et al. (2021), "Catalog of NOx emissions from point sources as derived from the divergence of the NO2 flux for TROPOMI", Earth System Science Data 13:2995–3012.** A global catalogue of NOx point sources from TROPOMI: [V] “The catalog of NOx emissions from point sources is freely available at” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/essd-beirle-2021/essd-beirle-2021.plain.txt` (doi:10.26050/WDCC/Quant_NOx_TROPOMI). The paper's text does not name Suralaya or Jakarta; **whether the catalogue lists Suralaya, Jawa-7 or Lontar is unchecked.**
- A 2023 Natural Hazards Research paper on Jakarta NO2 (Sentinel-5P with Google mobility, 2020–2021) appeared in search results but could not be downloaded; not used.

### 3.9 Where the source numbers disagree

| Claim | Number | Method | Who, when | What it measures |
|---|---|---|---|---|
| Vehicles | 32–57% of PM2.5 | receptor (CMB), 3 sites, 88 filter-days | Vital Strategies–ITB, sampling 2018–19 | particles breathed |
| Transport | 67.03% of PM2.5 emitted | inventory, 2018 data | DKI DLH with Vital Strategies, 2020 study | emitted inside DKI |
| Transport | 46% of PM2.5 emitted | inventory | ITB (Lestari), 2019 | emitted inside DKI |
| Transport / vehicles | 44% | not stated (reads as inventory) | KLHK, Aug 2023 | unclear |
| Industry / energy industry / PLTU | 31% / 25.17% / 34% | not stated | KLHK, Aug 2023 (three reports) | unclear |
| Coal combustion | 14% (one site, wet season) | receptor | Vital Strategies–ITB | particles breathed |
| Coal power | 5–31% of daily PM2.5, mean 9% (2–12 µg/m³) | trajectory model vs one monitor | CREA, Jul–Aug 2023 | particles breathed, modelled |
| Suralaya complex | 0.2–0.4 µg/m³ annual mean | dispersion model (CALPUFF) | CREA, Sep 2023 | particles breathed, modelled |
| Fire emissions | ~5% of PM2.5 deaths | regional model, 2002–2008 | Lee et al. 2018 | modelled |

---

## 4. Q6. Did the August 2023 emergency measures work?

### 4.1 What was ordered, by whom, and when

**The trigger: the President's cabinet meeting, Monday 14 Aug 2023** (Kementerian Sekretariat Negara)
- [V] “Rapat tersebut digelar di Istana Merdeka, Jakarta, pada Senin, 14 Agustus 2023.” (EN: The meeting was held at Merdeka Palace, Jakarta, on Monday 14 August 2023.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/setneg-ratas-20230814/setneg-ratas-20230814.txt`
- [V] “tanggal 13 Agustus 2023 kemarin indeks kualitas udara di DKI Jakarta di angka 156 dengan keterangan tidak sehat” (EN: yesterday, 13 August 2023, Jakarta's air quality index stood at 156, "unhealthy") — same file.
- Short-term orders: [V] “Kemudian juga rekayasa cuaca untuk memancing hujan di kawasan Jabodetabek, dan menerapkan regulasi untuk percepatan penerapan batas emisi EURO 5 dan EURO 6, khususnya di Jabodetabek” (EN: then weather engineering to induce rain over Jabodetabek, and regulation to speed up Euro 5 and Euro 6 emission limits, especially in Jabodetabek) — same file.
- [V] “Dan jika diperlukan, kita harus berani mendorong banyak kantor melaksanakan hybrid working, work from office, work from home” (EN: and if needed, we must dare to push many offices into hybrid working) — same file.
- Long term: [V] “Presiden juga meminta jajarannya melakukan pengawasan terhadap sektor industri dan pembangkit listrik, terutama di sekitar Jabodetabek.” (EN: The President also asked for supervision of industry and power plants, especially around Jabodetabek.) — same file.
- setkab.go.id carries the same story but blocked our download (bot challenge).

**Working from home for civil servants**
- Decided after the Coordinating Minister's meeting of Friday 18 Aug 2023 (Liputan6, 20 Aug 2023): [V] “Pada Jumat 18 Agustus 2023, Menteri Koordinator Bidang Kemaritiman dan Investasi (Menko Marves) Luhut Binsar Pandjaitan memimpin rapat koordinasi (rakor) permasalahan pencemaran udara di Jakarta, Bogor, Depok, Tangerang, dan Bekasi (Jabodetabek).” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/liputan6-rakor-luhut/liputan6-rakor-luhut.txt`
- DKI's terms (detikNews, 21 Aug 2023, quoting DKI's communications office statement of 18 Aug): [V] “Pelaksanaan uji coba WFH dilakukan dengan persentase kehadiran 50 persen di lingkungan Pemprov DKI Jakarta, berlaku pada 21 Agustus-21 Oktober 2023 bagi ASN yang melakukan fungsi staf atau pendukung” (EN: the WFH trial sets office attendance at 50% in the DKI administration, 21 August–21 October 2023, for civil servants in staff or support roles) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/detik-wfh-20230821/detik-wfh-20230821.txt`
- During the ASEAN summit (4–7 Sep), near the venues: [V] “Rinciannya pegawai yang WFH sebanyak 75 persen dan bekerja dari kantor sebanyak 25 persen.” (EN: 75% working from home, 25% in the office) — same file.
- Legal form, per Acting Governor Heru Budi Hartono: [V] “Mekanismenya surat edaran dari Pak Sekda, work from home dilakukan oleh Pemda DKI 21 Agustus-21 Oktober dan diikuti oleh pemda-pemda se-Jabodetabek” (EN: the mechanism is a circular from the Regional Secretary; DKI works from home 21 August–21 October, followed by the other Jabodetabek governments) — same file. The circular's number is given as "SE Sekda No. 34/2023" only in a search summary [S]; unverified.
- Scale (The Jakarta Post / AFP, 22 Aug 2023): [V] “Jakarta employed around 50,000 civil servants as of July, according to the regional civil service agency.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/jp-wfh-20230822/jp-wfh-20230822.txt`. So about 25,000 people, in a metro area of about 30 million.
- Conflict: Liputan6 gives the end as 7 September: [V] “bakal menerapkan uji coba WFH dengan kapasitas 50 persen selama tiga bulan mulai 21 Agustus 2023 sampai 7 September 2023” (`liputan6-rakor-luhut.txt`). It contradicts itself ("three months"); detik, the Jakarta Post and Heru all say 21 October.

**Home Affairs Minister's Instruction No. 2 of 2023 (Inmendagri 2/2023), signed Tuesday 22 Aug 2023**
- [V] “Hal itu tertuang dalam Instruksi Menteri Dalam Negeri (Inmendagri) Nomor 2 Tahun 2023 tentang Pengendalian Pencemaran Udara pada Wilayah Jabodetabek.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/medcom-inmendagri/medcom-inmendagri.txt` (Medcom, 23 Aug 2023)
- [V] “Beleid itu diteken Tito pada Selasa, 22 Agustus 2023.” (EN: Minister Tito signed it on Tuesday 22 August 2023.) — same file.
- Contents (Warta Ekonomi, 23 Aug 2023): [V] “Arahan itu meliputi penerapan sistem kerja hybrid, pembatasan kendaraan bermotor, peningkatan pelayanan transportasi publik, pengetatan uji emisi, optimalisasi penggunaan masker, pengendalian emisi lingkungan dan penerapan solusi hijau, serta pengendalian pengelolaan limbah industri.” (EN: hybrid working, limits on motor vehicles, better public transport, stricter emission testing, masks, emission control and green solutions, and control of industrial waste.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/wartaekonomi-inmendagri/wartaekonomi-inmendagri.txt`
- [V] “dengan sedapat mungkin melakukan penerapan Work From Home (WFH) dan Work From Office (WFO) masing-masing sebanyak 50 persen bagi ASN di lingkungan perangkat daerah, karyawan BUMN, dan BUMD” (EN: as far as possible 50% WFH and 50% WFO for regional civil servants and staff of state and regional enterprises) — same file.
- Road watering (CNBC Indonesia, 23 Aug 2023): [V] “Ada beberapa poin yang diatur seperti meminta 50% bekerja dari rumah (WFH) hingga meminta Pemda melakukan penyiraman jalan untuk mengurangi debu.” (EN: points include 50% WFH and asking local governments to water the roads to reduce dust.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnbc-siram-jalan-20230823/cnbc-siram-jalan-20230823.txt`
- The instruction's own text (JDIH Kemendagri) was not retrieved.

**Weather modification (cloud seeding to make rain), from Saturday 19 Aug 2023**
- BRIN's coordinator, speaking Sunday 20 Aug (CNN Indonesia, 21 Aug 2023): [V] “Sabtu kemarin sudah dilaksanakan satu sorti penerbangan dengan target penyemaian di wilayah Kabupaten Cianjur, Depok, Jakarta Selatan dan Jakarta Pusat” (EN: yesterday, Saturday, one seeding flight was flown targeting Cianjur, Depok, South and Central Jakarta) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-tmc-20230821/cnn-tmc-20230821.txt`
- Later phases (24 Aug–2 Sep, through 10 Sep, 800 kg of salt): [S] only.

**Emission tests and fines (tilang uji emisi)**
- Started 1 Sep 2023; stopped 11 Sep (detikNews, 3 Nov 2023):
  - [V] “Sebelumnya, polisi juga sempat meniadakan tilang uji emisi yang digelar pertama kali pada 1 September 2023.” (EN: police had earlier dropped the emission-test fines first held on 1 September 2023.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/detik-tilang-202311/detik-tilang-202311.txt`
  - [V] “Tilang uji emisi kemudian dihentikan pada 11 September 2023.” — same file.
  - [V] “Pemprov DKI Jakarta bersama kepolisian pun kemudian menggelar kembali tilang uji emisi pada 1 November. Akan tetapi, baru sehari digelar, polisi menyatakan tilang uji emisi dihentikan.” (EN: DKI and the police restarted the fines on 1 November, but after one day the police stopped them.) — same file.
- Fines and reason (detikOto, 13 Sep 2023, police statement of Tuesday 12 Sep):
  - [V] “pelanggar uji emisi dikenakan denda tilang Rp 200 ribu untuk roda dua dan Rp 500 ribu untuk roda empat.” (EN: fines of Rp 200,000 for motorcycles and Rp 500,000 for cars.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/detik-tilang-stop-202309/detik-tilang-stop-202309.txt`
  - [V] “Ternyata memang banyak negatifnya, jadi kita evaluasi maka kita lebih kepada persuasif edukatif” (EN: it turned out mostly negative, so after evaluation we shifted to persuasion and education) — same file.
- KLHK's test results (Metro TV, 8 Sep 2023): [V] “Sudah ada 2.700 kendaraan bermotor yang diuji. 33 persen roda dua, 12 persen roda empat dan 16 persen bus tidak lolos” (EN: 2,700 vehicles tested; 33% of motorcycles, 12% of cars and 16% of buses failed) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/metrotv-satgas-32/metrotv-satgas-32.txt`

**Water spraying and misting**
- Roads: requested in Inmendagri 2/2023 (above). [T] Republika headline "DKI Intensifkan Siram Jalan dan Perbanyak Kabut Air untuk Tekan Polusi"; [T] CNN Indonesia headline "Deret Kritik Ahli terhadap Semprot Air ke Jalan Buat Tekan Polusi" (experts' criticism).
- Rooftop water mist (Republika, 23 Sep 2023):
  - [V] “Pemasangan alat water mist tersebut telah diminta oleh Pemprov DKI Jakarta sejak akhir Agustus 2023 lalu sebagai upaya untuk menekan polusi udara.” (EN: DKI has asked buildings to install water mist since late August 2023 to reduce pollution.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/republika-watermist-20230923/republika-watermist-20230923.txt`
  - [V] “Gedung swasta yang sudah terpasang water mist tercatat sebanyak 79 gedung” (EN: 79 private buildings have installed water mist) — same file.
  - Whether it was mandatory, and under which instrument, is unclear: [T] Bisnis headline (31 Aug 2023) "Polusi Udara Jakarta, Gedung Wajib Pasang Water Mist Bertambah Jadi 1.300" ("buildings required to install water mist rise to 1,300"); no circular or regulation found.

**Industry inspections and closures (KLHK)**
- Republika, 23 Aug 2023: [V] “Kementerian Lingkungan Hidup dan Kehutanan (KLHK) menegaskan telah menghentikan kegiatan empat perusahaan yang terindikasi menyebabkan polusi udara di wilayah Jakarta, Bogor, Depok, Tangerang, Bekasi atau Jabodetabek.” (EN: KLHK halted four companies suspected of causing air pollution in Jabodetabek.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/republika-klhk-20230823/republika-klhk-20230823.txt`. The four: two stockpile firms in KBN Marunda (North Jakarta), one in Cakung (East Jakarta), and fly-ash dumping and a stack at PT Pindo Deli 3 (Karawang).
- [V] “Sejak 21 Agustus 2023 KLHK menurunkan 100 personel pejabat pengawasan dan pengendalian dampak lingkungan ke enam titik lokasi yaitu Marunda, Cakung, Kelapa Gading, Pulo Gadung, Bekasi, dan Karawang.” (EN: Since 21 August 2023 KLHK deployed 100 inspectors to six places.) — same file.
- Hukumonline, 1 Sep 2023: [V] “Sebanyak 11 entitas usaha dijatuhi sanksi terkait pencemaran udara.” (EN: 11 businesses sanctioned over air pollution.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/hukumonline-20230828/hukumonline-20230828.txt`
- Metro TV, 8 Sep 2023: [V] “Sebanyak delapan perusahaan sudah mendapatkan sanksi administritif, dan sembilan perusahaan dalam tahap proses sanksi.” (EN: eight companies had administrative sanctions and nine were in process; 32 businesses supervised in all.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/metrotv-satgas-32/metrotv-satgas-32.txt`
- The KLHK task force decree number, SK.929/MENLHK/SETJEN/KUM.1/8/2023, is [S] only.
- DKI's own task force: [V] “Penetapan tersebut berdasarkan Keputusan Gubernur (Kepgub) Nomor 593 Tahun 2023 tentang Satuan Tugas Pengendalian Pencemaran Udara yang diteken pada 4 September 2023.” (EN: set up by Governor's Decree 593/2023 on the Air Pollution Control Task Force, signed 4 September 2023.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnn-satgas-20230905/cnn-satgas-20230905.txt`

**Statements and actions on the coal plants**
- KLHK: Suralaya's plume goes to the Sunda Strait (3.5); Minister: "34% PLTU" (28 Aug, 3.5).
- PLN cut Suralaya units 1–4 from 28 Aug (CNBC Indonesia, 4 Sep 2023):
  - [V] “Adapun yang saat ini sudah dimatikan adalah PLTU batu bara Suralaya unit 1, 2, 3 dan 4 dengan kapasitas mencapai 4 x 400 Mega Watt (MW) atau 1.600 MW yang berlokasi di Cilegon, Banten.” (EN: Suralaya coal units 1–4, 4 × 400 MW or 1,600 MW, in Cilegon, Banten, have been switched off.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/cnbc-pltu-20230904/cnbc-pltu-20230904.txt`
  - PLN Indonesia Power's president director: [V] “Sejak 28 Agustus, PLN mengurangi operasional PLTU Suralaya sebanyak 4 unit atau sebesar 1.600 MW tapi kita ketahui polusi di Jakarta justru semakin tinggi” (EN: Since 28 August PLN has cut Suralaya by 4 units or 1,600 MW, but pollution in Jakarta actually rose.) — same file.
- When the units restarted was not found.

**Odd–even road rules**
- Proposed, not extended. Luhut, 18 Aug 2023, as reported by Heru: [V] “mengusulkan pengetatan kebijakan ganjil genap hingga disinsentif tarif parkir demi menekan buruknya polusi udara di wilayah Jabodetabek” (EN: proposed tightening the odd–even rule and parking-fee disincentives) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/liputan6-rakor-luhut/liputan6-rakor-luhut.txt`
- Heru, Sunday 27 Aug 2023 (IDX Channel): [V] “Gini, saya tidak akan menambah ganjil genap untuk 24 jam. Itu perlu kajian.” (EN: Look, I will not extend odd–even to 24 hours. That needs study.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/idx-ganjilgenap-2023/idx-ganjilgenap-2023.txt`
- [V] “Lebih lanjut, mantan Wali Kota Jakarta Utara itu menyebutkan pihaknya hanya akan memaksimalkan aturan ganjil genap yang sudah ada.” (EN: He said the city would only make the most of the existing odd–even rule.) — same file. So the existing scheme (since 2019, under Ingub 66/2019) ran unchanged.

**Regulations issued**
- Inmendagri 2/2023 (22 Aug 2023), above.
- Kepgub DKI 593/2023, task force (4 Sep 2023), above.
- Kepgub DKI 576/2023, Air Pollution Control Strategy (SPPU), Mongabay, 31 May 2024: [V] “Pemerintah DKI Jakarta telah mengeluarkan Keputusan Gubernur Nomor 576 Tahun 2023 tentang Strategi Pengendalian Pencemaran Udara (SPPU).” and [V] “Dalam dokumen itu telah tercantum road map isu penyelesaian masalah udara di Jakarta hingga 2030.” (EN: DKI issued Governor's Decree 576/2023 on the Air Pollution Control Strategy; it contains a roadmap to 2030.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/mongabay-kepgub576-2024/mongabay-kepgub576-2024.txt`. **Signing date not found**; check JDIH Jakarta by hand.
- KLHK task-force decree (SK.929, [S]). Earlier context: Ingub 66/2019 on air-quality control and Pergub 66/2020 on vehicle emission tests (named in BPK's 2021 digest, `bpk-catber-2021.plain.txt`).

### 4.2 Published evaluations of the effect

No peer-reviewed, weather-corrected evaluation of the August 2023 measures was found. What exists:

- **Officials, on the Suralaya cut.** Minister of State-Owned Enterprises Erick Thohir to parliament, Thursday 31 Aug 2023 (Okezone, 1 Sep 2023): [V] “Okelah, PLTU ini disalahkan. kita matikan suralaya 1,2,3,4, tetapi apa? data terakhir tidak mengurangi polusi ternyata, tapi tetap kita matikan, karena ini komitmen sama-sama kita menjaga polusi” (EN: OK, the coal plant gets the blame. We switched off Suralaya 1–4, and then what? The latest data show it did not reduce pollution, but we keep them off, as a shared commitment.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/okezone-suralaya-20230901/okezone-suralaya-20230901.txt`. PLN said the same (4.1). Neither corrected for weather, and four days is far too short.
- **Parliament's research service (DPR Puslit, third week of Aug 2023):** [V] “WFH dinilai cukup berhasil mengurai kemacetan, tapi tidak serta merta mengurangi polusi.” (EN: WFH is judged fairly successful at easing congestion, but does not necessarily reduce pollution.) — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/dpr-isu-sepekan-aug2023-III/dpr-isu-sepekan-aug2023-III.plain.txt`
- **CREA, before the fact (25 Aug 2023):** argues WFH cannot work, from two observations:
  - [V] “Jakarta’s congestion falls by an average of 45% from Saturday to Sunday, but PM2.5 pollution levels only fall by 4%.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/crea-wfh-gimmicks/crea-wfh-gimmicks.txt`
  - [V] “Analysis of the data shows that there was no detectable drop in air pollution levels during COVID-19 lockdowns.” — same file (PM2.5, US Embassy monitors).
- **Academic, not retrieved:** Winata & Wicaksono (Dec 2023), Universitas Sultan Ageng Tirtayasa's public-administration journal, reportedly tests "up to 7 policies" issued 11–31 Aug 2023 [S]; the site refused our download, so its method and result are unknown.
- **Later context:** a CREA review (April 2024) reportedly calls 2023 a setback year after improvement in 2020–2022 [S]. A Republika headline (10 Sep 2023) claims air improved during the ASEAN summit [T].

### 4.3 What a fair before/after test needs

**The core problem.** The measures landed at the peak of a dry El Niño season and overlapped each other and the ASEAN summit (4–7 Sep), with its own traffic controls. Weather alone moves PM2.5 by tens of percent (Section 2), and rain was being made on purpose from 19 August. A raw "before vs after" mostly measures weather.

**Published weather-normalisation (deweathering) methods**
- **Grange, Carslaw, Lewis, Boleti & Hueglin (2018), "Random forest meteorological normalisation models for Swiss PM10 trend analysis", Atmospheric Chemistry and Physics 18:6223–6239 (CC BY 4.0).**
  - [V] “Meteorological normalisation is a technique which accounts for changes in meteorology over time in an air quality time series.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/acp-grange-2018/acp-grange-2018.plain.txt`
  - [V] “Predictive random forest models (RF; a decision tree machine learning technique) were grown for 31 air quality monitoring sites in Switzerland using surface meteorological, synoptic scale, boundary layer height, and time variables to explain daily PM10 concentrations.” — same file. (R package: rmweather.)
- **Grange & Carslaw (2019), "Using meteorological normalisation to detect interventions in air quality time series", Science of the Total Environment 653:578–588, doi:10.1016/j.scitotenv.2018.10.344** (S2 record):
  - [V] “The clear features in the time series were illuminated by the meteorological normalisation procedure and were not observable in the raw concentration data alone.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-grange-2019/s2-grange-2019.json`
- **Vu et al. (2019), "Assessing the impact of clean air action on air quality trends in Beijing using a machine learning technique", Atmospheric Chemistry and Physics 19:11303–11314 (CC BY 4.0).**
  - [V] “Here, we applied a machine-learning-based random forest technique to quantify the effectiveness of Beijing’s action plan by decoupling the impact of meteorology on ambient air quality.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/acp-vu-2019/acp-vu-2019.plain.txt`
  - Result for 2013–2017 (PM2.5, PM10, NO2, SO2, CO): [V] “of approximately 34 %, 24 %, 17 %, 68 %, and 33 %, respectively, after meteorological correction.” — same file.
- **Shi et al. (2021), "Abrupt but smaller than expected changes in surface air quality attributable to COVID-19 lockdowns", Science Advances 7:eabd6696** (S2 record; 11 cities, not Jakarta):
  - [V] “However, the decline in NO2 concentrations attributable to the lockdowns was not as large as expected, at reductions of 10 to 50%.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-shi-2021/s2-shi-2021.json`
  - [V] “Our results demonstrate the need for a sophisticated analysis to quantify air quality impacts of interventions and indicate that true air quality improvements were notably more limited than some earlier reports or observational data suggested.” — same file.
- **Satellite version (Cooper et al. 2022):** [V] “Meteorological differences are calculated with the GEOS-Chem chemical transport model using emission inventories that do not include changes that occurred owing to COVID-19 lockdown policies but do reflect meteorological changes.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/nature-cooper-2022/nature-cooper-2022.txt`

**The COVID-19 precedent over Jakarta (how big, how measured)**

| Study | Data | Window | Weather handled? | Result |
|---|---|---|---|---|
| CREA (2023) | Sentinel-5P NO2 | 12 Mar–5 May 2020 vs same dates 2019 | no | ~40% drop |
| Prasetyo et al. (2023) | Sentinel-5P NO2 (Earth Engine) | before, during and after PSBB | no | 27.70% (wording ambiguous) |
| Cooper et al. (2022) | TROPOMI NO2 | spring 2020 vs 2019 | yes (GEOS-Chem) | Jakarta fell despite unfavourable weather; city value not in main text |
| CREA (2023) | US Embassy PM2.5 | 2020 lockdowns | no | "no detectable drop" |
| Kusumaningtyas et al. (2018) | PM2.5, Kemayoran | Eid al-Fitr 2016, 2017 | no | marked drop when inner-city traffic fell |

- The Eid natural experiment (S2 record): [V] “Additionally, an assessment during the feast of Ied Al Fitr in 2016 and 2017 indicated a further decrease in PM2.5 due to highly reduced inner-city traffic.” — `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/sources/s2-kusumaningtyas-2018/s2-kusumaningtyas-2018.json`. This partly contradicts CREA's "no detectable drop" for 2020; the two used different monitors, years and windows.
- CREA's start date for Jakarta's 2020 WFH ([V] “On 12 March 2020, the WFH mandate was declared in Jakarta.”, `crea-wfh-gimmicks.txt`) should be checked against the official dates; PSBB began in April 2020 (not verified here).

**A design that would be fair (proposal, for the spec)**
1. **Pollutants.** NO2 from TROPOMI (the transport case's daily table, Dec 2018–Oct 2026, DKI and a control box) answers "did traffic and plants emit less?". PM2.5 from the US Embassy monitors (and any ground station that reported then) answers "did people breathe less?". Expect NO2 to respond more than PM2.5 (the COVID precedent).
2. **Windows, fixed before looking.** Before: 1 Jul–20 Aug 2023. During: 21 Aug–21 Oct 2023 (WFH), with sub-windows for 19 Aug–10 Sep (cloud seeding), 28 Aug onward (Suralaya 1–4 cut), 1–11 Sep (fines) and 4–7 Sep (ASEAN summit). The measures overlap, so only the bundle can be judged, not each one.
3. **Counterfactual.** Train a random-forest deweathering model (Grange et al. 2018) on the same calendar windows of other years (2019, 2021, 2022, 2024, 2025; 2020 kept out as the COVID year), with ERA5 wind u/v, boundary-layer height, rain, temperature, humidity and solar radiation, plus day-of-year, weekday and trend. Predict 2023 and compare.
4. **Control area.** Difference-in-differences against the control box and against another Java city with the same weather regime, so that regional haze, El Niño and fire smoke (FIRMS counts) cancel.
5. **Uncertainty.** Block bootstrap by week; TROPOMI noise and cloud gaps (one overpass a day, about 13:30) call for multi-day means and a QA filter.
6. **Size check before testing.** About 25,000 civil servants at home in a metro area of about 30 million, and four of Suralaya's then-eight units, which sit downwind in the dry season. The expected effect is small, possibly below what the data can detect. Say so in advance, with pass marks.

---

## 5. Timeline of the 2023 measures

All dates 2023 unless stated. Tag shows the best evidence held.

| Date | What | Who | Evidence |
|---|---|---|---|
| 2019 | Ingub 66/2019 on air-quality control (odd–even widened, emission tests) | DKI Governor | [V] BPK digest |
| 6 Jul | Hourly PM2.5 reaches 139 µg/m³ in Central Jakarta (US Embassy) | — | [V] Batubara et al. 2026 |
| 13 Aug (Sun) | KLHK briefing: sources "local"; transport 44% | KLHK (Sigit Reliantoro) | [V] Kompas 17 Aug; date [S] |
| 13 Aug | Jakarta AQI 156, "unhealthy" | cited by the President | [V] Setneg |
| 14 Aug (Mon) | Cabinet meeting: cloud seeding, Euro 5/6, green space, hybrid work, supervise industry and power plants | President Joko Widodo | [V] Setneg |
| 16 Aug (Wed) | KLHK: wind not blowing towards Jakarta from Suralaya | KLHK (Luckmi Purwandari) | [V] Kontan |
| 18 Aug (Fri) | Coordination meeting: ministries to WFH; tighter odd–even and parking fees proposed | Coordinating Minister Luhut Pandjaitan | [V] Liputan6 |
| 18 Aug | DKI announces 50% WFH trial, 21 Aug–21 Oct | DKI communications office | [V] detikNews |
| 19 Aug (Sat) | First cloud-seeding flight (Cianjur, Depok, South and Central Jakarta) | BRIN, BMKG, air force | [V] CNN Indonesia |
| 21 Aug (Mon) | 50% of DKI civil servants (staff roles) start WFH, by circular of the Regional Secretary | Acting Governor Heru Budi Hartono | [V] detikNews, Jakarta Post |
| 21 Aug | KLHK sends 100 inspectors to Marunda, Cakung, Kelapa Gading, Pulo Gadung, Bekasi, Karawang | KLHK | [V] Republika |
| 22 Aug (Tue) | Inmendagri 2/2023 signed: 50/50 WFH–WFO, vehicle limits, emission tests, masks, road watering, industrial waste | Home Affairs Minister Tito Karnavian | [V] Medcom, Warta Ekonomi, CNBC |
| 23 Aug (Wed) | KLHK halts four companies (KBN Marunda ×2, Cakung, Pindo Deli 3 Karawang) | KLHK (Rasio Ridho Sani) | [V] Republika |
| 24 Aug–10 Sep | Further cloud-seeding phases | BRIN, BNPB, BMKG | [S] |
| 25 Aug (Fri) | CREA: coal power 5–31% of daily PM2.5 (Jul–Aug); WFH "gimmick" | CREA | [V] |
| 27 Aug (Sun) | Heru: no 24-hour odd–even. Heaviest seeded-period rain that afternoon | DKI | [V] IDX Channel, detikINET |
| 28 Aug (Mon) | Suralaya units 1–4 (1,600 MW) cut, per PLN "since 28 August" | PLN Indonesia Power | [V] CNBC |
| 28 Aug | Follow-up at the palace; Minister: 44% vehicles, 34% PLTU | Environment Minister Siti Nurbaya | [V] CNBC |
| late Aug | Private buildings asked to install rooftop water mist | DKI | [V] Republika 23 Sep |
| 29 Aug | BMKG explains the night-to-morning peak and inversion (radiosonde 15 Aug, 07:00 WIB) | BMKG | [V] CNN Indonesia |
| 31 Aug (Thu) | "Shutting Suralaya 1–4 did not reduce pollution" | SOE Minister Erick Thohir | [V] Okezone |
| 1 Sep (Fri) | Emission-test fines start (Rp 200k motorcycles, Rp 500k cars) | Polda Metro Jaya with DKI | [V] detik |
| by 1 Sep | 11 businesses sanctioned | KLHK | [V] Hukumonline |
| 4 Sep (Mon) | Kepgub 593/2023: DKI air-pollution task force | Acting Governor | [V] CNN Indonesia |
| 4–7 Sep | ASEAN Summit; WFH 75% at offices near venues | DKI | [V] detikNews |
| 8 Sep (Fri) | KLHK task force: 32 businesses supervised, 8 sanctioned, 9 in process; 2,700 vehicles tested | KLHK | [V] Metro TV |
| 11 Sep (Mon) | Emission-test fines stopped (police statement 12 Sep) | Polda Metro Jaya | [V] detik (3 Nov, 13 Sep) |
| 12 Sep | CREA Suralaya health study: 0.2–0.4 µg/m³ annual in Jakarta | CREA | [V] |
| 23 Sep | 79 private buildings with water mist | DKI task force | [V] Republika |
| 21 Oct | Planned end of the WFH trial | DKI | [V] detikNews |
| 1–2 Nov | Emission-test fines restarted, then dropped after one day | Polda Metro Jaya | [V] detik |
| 2023, date unknown | Kepgub 576/2023, Air Pollution Control Strategy to 2030 | Governor | [V] Mongabay (May 2024); date open |

---

## 6. Data we could use

| Dataset | Publisher | Coverage | Access | Licence or terms |
|---|---|---|---|---|
| TROPOMI NO2 (Sentinel-5P L2) | ESA / Copernicus | daily, ~5.5 × 3.5 km, May 2018 on | already in `cases/transport` as a daily DKI + control-box table, Dec 2018–Oct 2026 | Copernicus Sentinel data: free, full and open, with attribution |
| ERA5 hourly single levels (wind, boundary-layer height, rain, T, RH, radiation) | ECMWF / Copernicus C3S | hourly, 0.25°, 1940 on | `cdsapi` (already used by the air-quality case; transport fetch in progress) | CC BY 4.0 (accepted 2026-08-30, per the case README) |
| IGRA v2 radiosondes, Jakarta/Soekarno-Hatta (WMO 96749 — check the ID) | NOAA NCEI | 00 and 12 UTC (07:00 and 19:00 WIB) soundings | free download, no key | US government data, public domain (check the station's WMO terms) |
| ISD / ISD-Lite surface weather (Soekarno-Hatta, Halim, Kemayoran) | NOAA NCEI | hourly, decades | free download | NOAA; some non-US station data carry WMO Resolution 40 limits on redistribution: check |
| US Embassy Jakarta Central and South PM2.5 | US Department of State (AirNow) | hourly, 2015 to date (gaps) | AirNow files or via OpenAQ | US government, public domain; flagged as not fully verified |
| OpenAQ v3 (ground sensors) | OpenAQ | varies by station | API key (in repo .env) | CC BY 4.0 plus each provider's terms |
| NASA FIRMS VIIRS / MODIS fires | NASA LANCE | 2000 / 2012 on | map key (already used) | NASA open data, cite |
| CAMS global reanalysis (EAC4) and forecasts | ECMWF / Copernicus CAMS | 3-hourly, 0.75°, 2003 on | ADS API | Copernicus licence (check whether now CC BY 4.0) |
| MERRA-2 aerosols | NASA GMAO / GES DISC | hourly, 0.5°, 1980 on | Earthdata login (we have one) | NASA open data |
| Global Coal Plant Tracker | Global Energy Monitor | unit level, global, Jan 2026 release | wiki pages free; spreadsheet behind a download form | CC BY 4.0 (verified, Section 3.7) |
| TROPOMI NOx point-source catalogue (Beirle et al.) | WDCC / MPI Chemistry | ~450 sources worldwide, 2018–2019 | doi:10.26050/WDCC/Quant_NOx_TROPOMI | check (ESSD paper is CC BY 4.0) |
| CEDS emission inventory | JGCRI / PNNL | gridded, by sector, to 2019 or later | Zenodo | check (CC BY 4.0 expected) |
| HYSPLIT with GDAS1 | NOAA ARL | trajectories | free download / READY | NOAA terms (free for research) |
| Google COVID-19 Community Mobility Reports | Google | Feb 2020–Oct 2022 | archived CSV | Google terms, attribution |
| DKI ISPU (SPKU stations) | DLH DKI, Satu Data Jakarta | daily index by station | data.jakarta.go.id | check the portal licence |
| KLHK ISPU | KLHK | hourly index | ispu.menlhk.go.id | terms unclear: check |
| BMKG observations and soundings | BMKG | — | read pages by hand only | terms forbid scraping: use NOAA copies instead |

---

## 7. Open questions

1. **Kepgub 576/2023**: signing date and full text (JDIH Jakarta, by hand).
2. **WFH circular**: the Regional Secretary's circular number ("SE Sekda 34/2023" is [S] only).
3. **KLHK's 44% and the second slice (31%, 25.17% or 34% PLTU)**: which study, which pollutant, which year? Ask KLHK or find the briefing slides.
4. **KLHK's Sentinel-5P images of the Suralaya plume**: unpublished; our TROPOMI table could redo this check per wind regime.
5. **Emission-ticket stop date**: 11 Sep (detik, November) or 12 Sep (date of the police statement).
6. **Suralaya units 1–4**: cut from 28 Aug (PLN) or 29 Aug ([S]); restart date unknown.
7. **Water mist**: legal basis, number of buildings (79 by 23 Sep vs a target of 1,300 [T]), and any measured effect.
8. **Fire smoke in Jakarta in 2015, 2019 and 2023**: no Jakarta-specific attribution found; FIRMS plus back-trajectories plus the US Embassy record could settle it.
9. **Cooper et al. (2022)**: Jakarta's own percentage in the supplementary data.
10. **Beirle et al. catalogue**: are Suralaya, Jawa-7, Lontar or Babelan listed, with what NOx emission?
11. **Santoso et al. (2013)** roadside PMF shares, and any later BRIN PMF study of an urban-background Jakarta site: need the papers ([S] only so far).
12. **Vital Strategies–ITB inconsistencies**: which site had the 32 TCAP samples; Lubang Buaya "west"; sampling dates (brief: Oct 2018–Sep 2019; DKI portal: 2019–2020).
13. **Puji Lestari's August 2023 dispersion study** (1–22 Aug 2023, reportedly finding Suralaya's plume did not reach Jakarta) was cited by a parliamentarian ([S]); was it ever published?
14. **Winata & Wicaksono (2023)** evaluation of the August policies: method and result unknown (download refused).
15. **Morning mixing heights in metres**: no Jakarta paper found; derive from IGRA soundings (e.g., the 15 Aug 2023 07:00 WIB inversion BMKG cited).
16. **Cholianawati et al. (2024)** full text: the correlation values between PM2.5 and mixing height in Jakarta.
17. **Captive coal plants and heavy industry within 100 km** (Cilegon steel, Karawang paper, Bekasi estates): not yet tabulated.

---

## Quote check

On 2026-10-27 a script extracted every [V] quote in this file with its cited path, normalised both sides (white space collapsed, NFKC, curly quotes straightened, words hyphenated across line breaks re-joined; JSON files read as their string values) and searched for each quote. Result: see the line below.

QUOTE-CHECK-RESULT (2026-10-27): ok=141 fail=0, using `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/scripts/check_quotes.py`.
