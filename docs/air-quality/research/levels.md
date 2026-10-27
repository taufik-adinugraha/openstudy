# Q1 · How bad is Jakarta's air, and what does breathing it cost?

Research note for the Jakarta air-quality revamp ("Your air app says the air is fine. Who measured it?"). Scope: levels, standards, trend and health. Researched 2026-10-27.

## Summary

1. Jakarta's fine-particle pollution (PM2.5) averages about 27–41 µg/m³ a year at the US Embassy monitors in 2016–2023. That is 5–8 times WHO's 2021 guideline of 5 µg/m³, and above Indonesia's own annual standard of 15 µg/m³ in every year we found.
2. Other annual figures: DKI's five stations, 40.3 µg/m³ in 2023 (reported by Greenpeace); a Vital Strategies study, 52 µg/m³ in 2019 from DKI station data; IQAir, 43.8 µg/m³ in 2023; satellite estimates (AQLI), 29–33 µg/m³ in 2023 for Jakarta's five cities.
3. Days: at the Central Jakarta embassy monitor in 2016–2018, the daily mean was above WHO's 24-hour guideline (15 µg/m³) on 88–98% of measured days. It was above Indonesia's 24-hour standard (55 µg/m³) on 11–60 days a year (3–17%). We calculated these from the archived hourly files.
4. Season: the dry months (May–September) are worst, with monthly means of about 40–46 µg/m³. December–February is cleanest, at about 22–27 µg/m³.
5. August 2023:
   - IQAir's live ranking put Jakarta first in the world on 9 August, and on four days in one week (CNN; The Jakarta Post).
   - IQAir's worst daily mean that month was 81.6 µg/m³, on 6 August (Mongabay Indonesia).
   - President Jokowi quoted an index of 156 for 13 August.
   - The embassy monitors averaged 54.75 µg/m³ for the month (Firdaus & Permadi 2024).
6. Trend: no clear improvement. CREA found that monthly averages from January 2020 to August 2023 "do not show meaningful improvements". An older study by BMKG authors found PM10 falling slightly between 2000 and 2016. AQLI says Indonesians breathe 61.7% more PM2.5 than in 1998.
7. Health:
   - AQLI 2025: Jakarta residents would live 2.6 years longer if the air met WHO's guideline (Indonesia as a whole: 1.3 years).
   - Vital Strategies (Syuhada et al. 2023): more than 10,000 deaths and US$2.94 billion (2.2% of the province's economic output) a year, for 2019.
   - GBD 2019: 5,054 air-pollution deaths in Jakarta.
   - State of Global Air 2024: 221,600 air-pollution deaths in Indonesia in 2021.
   - CREA 2020: coal plants within 100 km cause about 2,450 deaths a year in Greater Jakarta.
8. Lawsuit:
   - Central Jakarta District Court ruled on 16 September 2021 that the President and other officials were negligent, and ordered tighter national air standards.
   - The High Court upheld the ruling in October 2022, and the Supreme Court rejected the government's appeal on 13 November 2023.
   - A June 2026 opinion piece by one of the plaintiffs says the new Permen LH 5/2026 leaves the national standards unchanged.
9. The embassy record is at risk. The State Department stopped publishing embassy data on 4 March 2025, and the archive site no longer resolves. Only the Central Jakarta files for 2016–2018 survive in the Wayback Machine. The case README says the embassy monitors "died in 2016", but two studies used their data up to 2023.
10. Not obtained:
    - The KLHK/KLH ISPU portal, the national data catalogue and JDIH Setkab did not resolve from here.
    - DKI's daily station files were not downloaded.
    - WHO's country death estimates did not load (server error 500).
    - GBD 2023 country figures were not found.

---

## How to read this note

**Terms, defined once**
- **PM2.5**: particles 2.5 micrometres across or smaller. They reach deep into the lungs and blood.
- **PM10**: particles 10 micrometres across or smaller (this includes PM2.5).
- **µg/m³**: micrograms of particles per cubic metre of air.
- **24-hour mean**: the average over one day.
- **Annual mean**: the average over a year.
- **Exceedance day**: a day whose 24-hour mean is above a limit.
- **Interim target**: WHO's intermediate step towards its guideline value.
- **ISPU**: *Indeks Standar Pencemar Udara*, Indonesia's 0–500 air-quality index. It is an index, not a concentration.
- **AQI**: the US Air Quality Index, also an index. Apps such as IQAir show it.
- **Reanalysis**: a model run that is corrected with observations to rebuild past conditions.

**Tags**
- **[V]**: copied word for word from a saved copy. The path is given.
- **[C]**: calculated by us from a saved official data file. The script path is given.
- **[F]**: taken only from a fetch tool's summary. None are used here.
- **[S]**: a search-engine snippet. Not checked against the source.
- **[T]**: a headline only.

**Saved copies**

All saved copies are under `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/`. That folder is session scratch space. Copy it to the repo or the backup bucket if the quotes need checking later.

Each quote is written between « and ». The check script `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/scripts/check_quotes.py` looks for each quote in its saved file. Before comparing, it:
- collapses whitespace;
- treats µ and μ as the same;
- treats curly and straight quotes as the same;
- treats the dash characters as the same.

For PDFs it reads the `pdftotext -layout` text. For HTML it reads the text made by `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/scripts/html2txt.py`.

---

## 1. Levels

### 1.1 US Embassy monitors (AirNow, US Department of State)

**What they are.** Two reference PM2.5 monitors, "Jakarta Central" and "Jakarta South", published hourly through AirNow and the State Department's `dosairnowdata.org` archive.

**Years of operation (what we can show)**
- **Start: before 1 January 2016.** The 2016 Central file begins with valid hours on 2016-01-01. The often-quoted start year of 2015 is **unverified**.
- **Still running in October 2023.** Firdaus & Permadi used both monitors from January 2021 to October 2023. CREA used both from January 2020 to August 2023. Both are quoted below.
- **Publishing ended on 4 March 2025** (State Department, quoted below). Whether the monitors still run, and where their 2019–2025 data now sit, is an open question.

**The archive is gone**
- `dosairnowdata.org` does not resolve (DNS failure on 2026-10-27).
- The Wayback Machine holds only:
  - the Central PM2.5 year files for 2016, 2017 and 2018;
  - one South month (August 2018).

Saved copies:
- `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/JakartaCentral_PM2.5_2016_YTD.csv`
- `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/JakartaCentral_PM2.5_2017_YTD.csv`
- `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/JakartaCentral_PM2.5_2018_YTD.csv`
- The capture lists:
  - `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/cdx_JakartaCentral.txt`
  - `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/cdx_JakartaSouth.txt`

Source quotes:
- File layout. Source: US Department of State via AirNow, Jakarta Central PM2.5 2016 file. URL: `https://www.dosairnowdata.org/dos/historical/JakartaCentral/2016/JakartaCentral_PM2.5_2016_YTD.csv` (Wayback capture 2024-10-04).
  - Quote [V]: «Site,Parameter,Date (LT),Year,Month,Day,Hour,NowCast Conc.,AQI,AQI Category,Raw Conc.,Conc. Unit,Duration,QC Name»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/JakartaCentral_PM2.5_2016_YTD.csv`
  - Quote [V]: «Jakarta Central,PM2.5 - Principal,2016-01-01 01:00 AM,2016,01,01,01,256.6,307,Hazardous,412.0,UG/M3,1 Hr,Valid»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/JakartaCentral_PM2.5_2016_YTD.csv`
- Jakarta South capture. Source: Internet Archive capture list, 2023-11-16 capture.
  - Quote [V]: «https://www.dosairnowdata.org/dos/historical/JakartaSouth/2018/JakartaSouth_PM2.5_2018_08_MTD.csv»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/cdx_JakartaSouth.txt`
- End of publishing. Source: *State Department halts global monitoring of air pollution*, Washington Post story, Anchorage Daily News, 2025-03-05. URL: https://www.adn.com/nation-world/2025/03/05/state-department-halts-global-monitoring-of-air-pollution
  - Quote [V]: «The State Department on Tuesday halted efforts to monitor air quality levels around the world, ending a program that had provided data about a major global health risk.»
  - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/embassy/ap_adn_20250305_halt.txt`
  - Quote [V]: «will no longer be able to transmit air pollution data from our embassies and consulates»
  - Saved: same file.
  - Quote [V]: «The program had used air quality sensors at more than 80 U.S. embassies and consulates - mostly in countries where such data was otherwise limited or unreliable.»
  - Saved: same file.

**Our calculation [C] (Jakarta Central, 2016–2018)**

Method:
- Hourly "Raw Conc." values flagged `Valid` and not negative.
- A day counts only if it has at least 18 valid hours.
- Annual figure = mean of the daily means.
- "Above X" means the daily mean is strictly greater than X.
- 25,381 valid hours out of 26,304 rows.
- Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/scripts/embassy_stats.py`

| Year | Days with ≥18 h | Annual mean (µg/m³) | Days > 15 (WHO 24 h) | Days > 35 (US 24 h) | Days > 55 (Indonesia 24 h) | Days > 75 (WHO interim target 1) | Highest daily mean |
|---|---|---|---|---|---|---|---|
| 2016 | 353 | **40.7** | 347 (98%) | 226 (64%) | **52 (15%)** | 10 | 146.3 |
| 2017 | 340 | **28.7** | 299 (88%) | 91 (27%) | **11 (3%)** | 0 | 65.4 |
| 2018 | 349 | **38.1** | 314 (90%) | 212 (61%) | **60 (17%)** | 3 | 82.1 |

Monthly means over 2016–2018, in µg/m³ [C]:

| Month | Mean | Share of days above 55 |
|---|---|---|
| Jan | 26.6 | 6% |
| Feb | 27.2 | 2% |
| Mar | 29.5 | 2% |
| Apr | 33.3 | 8% |
| May | 45.8 | 27% |
| Jun | 43.4 | 24% |
| Jul | 45.9 | 32% |
| Aug | 41.0 | 7% |
| Sep | 38.7 | 7% |
| Oct | 39.1 | 12% |
| Nov | 37.3 | 9% |
| Dec | 21.8 | 3% |

**Caveats**
- The WHO 24-hour guideline is set as a 99th percentile: about 3–4 days a year above 15 µg/m³ are allowed.
- The US 24-hour standard is a 98th percentile averaged over three years.
- Counting exceedance days is therefore a plain-language comparison, not a legal compliance test.
- 2017 is clearly lower than 2016 and 2018. We have not checked why (weather is the likely candidate; that belongs to Q4).

**2021–2023 (published).** Firdaus & Permadi, *Determination of Fine Particulate Matter Episode Periods in Jakarta by Incorporating Meteorological Conditions*, Jurnal Presipitasi 21(2), 2024, pp. 586–597. URL: https://ejournal.undip.ac.id/index.php/presipitasi/article/download/61553/pdf

| Year | Central Jakarta (µg/m³) | South Jakarta (µg/m³) | Data completeness |
|---|---|---|---|
| 2021 | 33.60 | 36.36 | Central 98.08%, South 97.29% |
| 2022 | 26.77 | 35.34 | Central 93.29%, South 93.93% |
| 2023 (January–October only) | 37.16 | 33.59 | Central 82.25%, South **53.94%** |

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/trend/firdaus_permadi_2024_presipitasi.txt` (all quotes below)

- Quote [V]: «The analysis of observed fine particulate matter (PM2.5) in Jakarta, Indonesia, was conducted from January 2021 to October 2023 using hourly monitoring data from AirNow, managed by the U.S. Environmental Protection Agency. Data were collected from two air quality monitoring stations in Central and South Jakarta.»
- Quote [V]: «2021 33.60 36.36 15 μg/m3 2022 26.77 35.34 15 μg/m3 2023 37.16 33.59 15 μg/m3»
- Quote [V]: «The data completeness at the Central Jakarta station for 2021, 2022, and 2023 were 98.08%, 93.29%, and 82.25%, respectively.»
- Quote [V]: «completeness for 2021, 2022, and 2023 in South Jakarta were calculated to be 97.29%, 93.93%, and 53.94%»
- Note: the paper's Figure 2 caption calls one panel "north jakarta station". The text and table say Central. Treat the label as a typo.

**2020–August 2023 (published).** CREA, *Work From Home (WFH) and other gimmicks cannot clear Jakarta's air*, briefing, August 2023 (file name `CREA_Jakarta AQ WFH_08.2023_EN`). URL: https://energyandcleanair.org/wp/wp-content/uploads/2023/08/CREA_Jakarta-AQ-WFH_08.2023_EN.pdf

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/crea_jakarta_wfh_082023_EN.txt` (all quotes below)

- Quote [V]: «Source: AirNow. Value represents the average of Jakarta South and Jakarta Central stations»
- Quote [V]: «at around 40 μg/m3 in high pollution months (May to September)»
- Quote [V]: «at 30 μg/m3 in the remaining months (October to April).»

**Conflict with our own case.** The case README says the two embassy monitors "died in 2016". The two studies above used them up to 2023. Most likely OpenAQ's copy of these monitors ends in 2016, not the monitors themselves. This needs checking: see Open questions.
- Quote [V]: «the two US-Embassy monitors died in 2016»
- Saved: `~/Documents/MyWork/Demo/demo-lab/cases/air-quality/README.md`

### 1.2 DKI Jakarta environment agency (Dinas Lingkungan Hidup, DLH): five stations (SPKU)

**2023 annual mean: 40.3 µg/m³, from DLH data, as reported by Greenpeace Indonesia.** We did not find a DLH document stating it (secondary source). Source: Greenpeace Indonesia press release, *Laporan Kualitas Udara Dunia IQAir 2023: Indonesia terburuk se-Asia Tenggara*, 19 March 2024. URL: https://www.greenpeace.org/indonesia/siaran-pers/58036/laporan-kualitas-udara-dunia-iqair-2023-indonesia-terburuk-se-asia-tenggara/

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/dki/greenpeace_iqair2023_dlh.txt` (both quotes)

- Quote [V]: «Berdasarkan data DLH DKI Jakarta, konsentrasi PM2,5 di tahun 2023 melebihi baku mutu udara ambien berdasarkan PP 21/ 2021. Konsentrasi PM2,5 2023 mencapai 40,3 ug/m3, sementara BMUA per tahun adalah 15 ug/m3. Peningkatan konsentrasi PM2,5 terjadi pada rentang waktu Juli hingga Oktober 2023.»
  - English: "According to DKI Jakarta DLH data, PM2.5 concentrations in 2023 exceeded the ambient air quality standard under PP 21/2021. The 2023 PM2.5 concentration reached 40.3 µg/m³, while the annual standard (BMUA) is 15 µg/m³. The rise in PM2.5 occurred from July to October 2023."
  - "PP 21/2021" is the source's error for PP 22/2021.
- Quote [V]: «Hasil analisis dari 5 stasiun pengukuran kualitas udara (SPKU) DKI Jakarta, kondisi status mutu udara Jakarta ‘tercemar’, dengan parameter utama PM 2,5 dan PM 10.»
  - English: "Analysis of DKI Jakarta's 5 air-quality monitoring stations (SPKU) puts Jakarta's air-quality status at 'polluted', with PM2.5 and PM10 as the main parameters."

**2019 annual mean: 52 µg/m³, from DLH station data, used in the Vital Strategies health study.** Two of the five stations measured only PM10 before late 2020. Their PM2.5 was estimated from a PM2.5/PM10 ratio. Source: Syuhada et al., *Impacts of Air Pollution on Health and Cost of Illness in Jakarta, Indonesia*, Int. J. Environ. Res. Public Health 20(4):2916, February 2023, CC BY. URL: https://doi.org/10.3390/ijerph20042916 (full text from Europe PMC, PMC9963985).

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/syuhada2023_PMC9963985.txt` (all quotes below)

- Quote [V]: «We collected air pollution data for 2018 and 2019 from the Environmental Agency of Jakarta Province.»
- Quote [V]: «Data on PM 2.5 in West and East Jakarta were unavailable until late 2020; prior to that, only PM 10 was monitored.»
- Quote [V]: «PM 2.5 (annual mean: 52 µg/m 3 )»
- Quote [V]: «As shown in Figure 3 , the annual level of PM 2.5 in Jakarta in 2019 was three times higher than the NAAQS.»

**Daily station data (not downloaded)**
- Satu Data Jakarta publishes daily ISPU per station for the five SPKU stations.
- A Kaggle mirror describes coverage from January 2010 to February 2025, skipping 2022 [S].
- The portal is a JavaScript app; this pass found no data API.
- The national catalogue (`katalog.data.go.id`) did not resolve.
- The values are **ISPU index values, not µg/m³**. The Kaggle mirror's claim that the `pm25` column is in µg/m³ is doubtful [S, unverified].
- Under PermenLHK 14/2020, ISPU 100 corresponds to about 55 µg/m³ of PM2.5 (24 h). So "days with PM2.5 ISPU > 100" would roughly match "days above Indonesia's 24-hour standard". The breakpoint is from memory and **unverified**: check the regulation's annex.
- DLH added nine stations for 2024 (Tempo English [S]), so 2024 means may not be comparable with 2023.

### 1.3 KLHK / KLH national network (ISPU)

**Not reached.** These hosts did not resolve from this network on 2026-10-27:
- the ISPU portal, `ispu.menlhk.go.id`;
- `www.menlhk.go.id` and `ppid.menlhk.go.id`;
- the national data catalogue.

The ministry split in October 2024: the environment side is now KLH/BPLH at `kemenlh.go.id`, which does resolve. We found no KLHK/KLH document with Jakarta annual PM2.5. Q2 covers the station network itself.

### 1.4 OpenAQ archive (our own case)

Our case's July 2026 analysis:
- the usable Greater Jakarta OpenAQ record starts in 2023;
- consumer-grade sensors read 39% above the reference monitors;
- 94.3% of complete days were reported as exceedances (the threshold is not stated in that line; check chapter 01).

Saved: `~/Documents/MyWork/Demo/demo-lab/cases/air-quality/README.md` (both quotes)

- Quote [V]: «Consumer-grade stations read 39% above the two reference-grade ones (52.8 vs 38.0 µg/m³); the reference subset matches published Jakarta means, the pooled panel mean does not.»
- Quote [V]: «chapter 01 reports exceedance on a daily basis (94.3% of complete days)»

### 1.5 Apps and rankings (IQAir)

IQAir blends many networks: government stations, the embassy monitors, its own sensors and low-cost sensors. Its city means are not official. They are useful here as "what the app says".

**2023: 43.8 µg/m³, Jakarta ranked 7th most polluted city in the world.**
- Quote [V]: «Kota Jakarta sendiri menempati peringkat ketujuh untuk kota paling berpolusi di seluruh dunia. Angka PM 2,5 tahunan 8 kali melampaui standar pedoman WHO yaitu sebesar 43,8 ug/m3.»
  - English: "Jakarta itself ranks seventh among the world's most polluted cities. Its annual PM2.5 figure is 8 times the WHO guideline, at 43.8 µg/m³."
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/dki/greenpeace_iqair2023_dlh.txt`

**Other years, from search snippets only (unverified)**
- 2024: 41.7 µg/m³ (Katadata Databoks, citing IQAir) [S].
- 2017: 29.7 µg/m³ and 2018: 45.3 µg/m³ (The Jakarta Post 2019, citing AirVisual) [S].
- Indonesia as a whole: about 30 µg/m³ in 2025, ranked 17th (Kompas, March 2026) [S].

### 1.6 Comparing the 2023 figures (where sources disagree)

| Source | What it measures | 2023 PM2.5 (µg/m³) |
|---|---|---|
| DLH DKI, 5 stations (via Greenpeace) | official stations, full year | 40.3 |
| IQAir (via Greenpeace) | blended networks | 43.8 |
| Embassy, Central (Firdaus & Permadi) | reference monitor, January–October, 82% complete | 37.16 |
| Embassy, South (Firdaus & Permadi) | reference monitor, January–October, 54% complete | 33.59 |
| AQLI / ACAG satellite estimate | population-weighted, per city (see 3.3) | 29.2 (North) to 32.6 (South, East) |

The satellite estimate sits lowest. That is expected: it smooths over 1 km cells and is calibrated to sparse ground data. The two ground series differ by up to 7 µg/m³. That spread is itself part of the story the page tells.

### 1.7 PM10 (briefly)
- DLH names PM10, with PM2.5, as a main pollutant in 2023 (quoted in 1.2).
- We did not retrieve PM10 annual values. Before late 2020, two DKI stations measured only PM10 (quoted in 1.2).
- The standards are in section 2.

### 1.8 The August 2023 episode: who reported what, and when

| Date (2023) | What was reported | By whom | Source |
|---|---|---|---|
| 6 August | Highest daily mean of the month: index 164 ("unhealthy"), PM2.5 81.6 µg/m³ (written "mg/m3", a typo). Data from 20 contributors, including BMKG, IQAir, PurpleAir and AirNow | IQAir, as reported by Mongabay Indonesia, 19 August | Quote 1 below |
| 7–11 August | Jakarta topped IQAir's live ranking on four days that week | IQAir, as reported by The Jakarta Post, 11 August | Quote 2 below |
| 9 August | IQAir ranked Jakarta the world's most polluted city | CNN, 21 August | Quote 3 below |
| 13 August | "indeks kualitas udara di DKI Jakarta di angka 156" ("Jakarta's air-quality index stood at 156"). Which index is not stated, probably the US AQI from an app | President Jokowi, opening a cabinet meeting on 14 August | Quote 4 below |
| 27 July–9 August | KLHK said atmospheric conditions showed Jakarta's emission sources were local, with no contribution from Suralaya | KLHK (Director-General Sigit Reliantoro), via Mongabay Indonesia | Quote 5 below |
| August, monthly | Embassy monitors averaged 54.75 µg/m³ for August, the highest month of 2023 | Firdaus & Permadi 2024 (AirNow data) | Quote 6 below |
| July–October | DLH's stations showed the 2023 rise falls in July to October | DLH, via Greenpeace | Quoted in 1.2 |
| 21 August | Response: half of Jakarta's civil servants worked from home, rising to 75% from September to 21 October | Acting Governor Heru Budi Hartono's order, via CNN | Quote 7 below |
| 18 August | Jakarta PM2.5 of 125 µg/m³ | DPR research note | [S]; the PDF returned 403, **unverified** |

Quotes (Indonesian ones with English below):

1. Mongabay Indonesia, *Udara Jabodetabek buruk, pemerintah bentuk satgas pengendalian pencemaran*, 2023-08-19. URL: https://mongabay.co.id/2023/08/19/udara-jabodetabek-buruk-pemerintah-bentuk-satgas-pengendalian-pencemaran/
   - Quote [V]: «Menurut IQAir , pada Agustus, nilai rata-rata harian tertinggi tercatat pada 6 Agustus 2023 di angka 164 (tidak sehat) dan PM2,5 sebesar 81,6 mg/m 3 atau 16 kali lebih tinggi dari ambang batas WHO. Data itu mereka dapat dari 20 kontributor termasuk BMKG, IQAir, PurpleAir dan Air Now.»
   - English: "According to IQAir, the highest daily average in August was on 6 August 2023, at 164 (unhealthy), with PM2.5 at 81.6 [µg/m³], 16 times the WHO threshold. They drew the data from 20 contributors including BMKG, IQAir, PurpleAir and AirNow."
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/mongabayid_20230819.txt`
2. The Jakarta Post, *Jakarta hit by major pollution spike: Air quality monitor*, Fri 11 August 2023. URL: https://www.thejakartapost.com/paper/2023/08/11/jakarta-hit-by-major-pollution-spike-air-quality-monitor
   - Quote [V]: «has been the world’s most polluted city on four days this week, according to air quality monitor IQAir»
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/jakpost_20230811.txt`
   - Quote [V]: «It has topped IQAir’s live ranking of pollution data, which only tracks major cities»
   - Saved: same file.
3. CNN, *Jakarta orders civil servants to work from home to fight soaring pollution*, 2023-08-21, via KRDO. URL: https://krdo.com/news/2023/08/21/jakarta-orders-civil-servants-to-work-from-home-to-fight-soaring-pollution/
   - Quote [V]: «with Swiss technology company IQAir ranking it as the world’s most polluted city on August 9.»
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/krdo_20230821.txt`
4. Kontan, 14 August 2023, 14:34 WIB. URL: https://nasional.kontan.co.id/news/jokowi-selama-satu-pekan-terakhir-kualitas-udara-di-jabodetabek-sangat-buruk
   - Quote [V]: «tanggal 13 Agustus 2023 kemarin indeks kualitas udara di DKI Jakarta di angka 156 dengan keterangan ‘tidak sehat’»
   - English: "yesterday, 13 August 2023, the air-quality index in DKI Jakarta stood at 156, labelled 'unhealthy'."
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/kontan_20230814.txt`
5. Mongabay Indonesia, as in 1.
   - Quote [V]: «kondisi atmosfer sepanjang 27 Juli sampai 9 Agustus 2023, menunjukkan sumber emisi di Jakarta bersifat lokal.»
   - English: "atmospheric conditions from 27 July to 9 August 2023 show that Jakarta's emission sources were local."
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/mongabayid_20230819.txt`
6. Firdaus & Permadi 2024.
   - Quote [V]: «while in 2023, it was observed in August with an average value of 54.75 μg/m3.»
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/trend/firdaus_permadi_2024_presipitasi.txt`
7. CNN, as in 3.
   - Quote [V]: «Half the civil service will work from home starting Monday, according to an order issued by interim Jakarta Gov. Heru Budi Hartono, and will gradually increase to 75% of the workforce from September until October 21.»
   - Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/krdo_20230821.txt`

Also relevant:
- BMKG press release *Perkembangan terakhir kondisi kualitas udara di wilayah Jakarta dan sekitarnya* [T]. URL: https://www.bmkg.go.id/siaran-pers/perkembangan-terakhir-kondisi-kualitas-udara-di-wilayah-jakarta-dan-sekitarnya. **Not fetched**, because BMKG's terms forbid scraping. Read it by hand for BMKG's own August 2023 concentrations.
- CREA's August 2023 briefing (quoted in 1.1) gives the embassy daily series for 2023 in its Figure 3. The numbers are not in the text.

---

## 2. Standards

| Body | PM2.5 annual | PM2.5 24-hour | PM10 annual | PM10 24-hour |
|---|---|---|---|---|
| **WHO 2021 guideline** | **5** | **15** (99th percentile, about 3–4 days a year allowed) | 15 | 45 |
| WHO interim targets 1 / 2 / 3 / 4 | 35 / 25 / 15 / 10 | 75 / 50 / 37.5 / 25 | 70 / 50 / 30 / 20 | 150 / 100 / 75 / 50 |
| **Indonesia, PP 22/2021, Lampiran VII** | **15** | **55** | 40 | 75 |
| **US EPA NAAQS** (primary standard) | **9.0** (3-year average) | **35** (98th percentile, 3-year average) | none | 150 |

All values in µg/m³.

- Indonesia's annual PM2.5 standard equals WHO interim target 3.
- Its 24-hour standard of 55 lies between WHO interim target 1 (75) and target 2 (50).
- The previous standard, PP 41/1999, set 65 µg/m³ for 24 hours (Mongabay via Eco-Business, quoted in section 5).

**WHO.** *WHO global air quality guidelines: particulate matter (PM2.5 and PM10), ozone, nitrogen dioxide, sulfur dioxide and carbon monoxide*, 2021 (ISBN 9789240034228). URL: https://iris.who.int/bitstream/handle/10665/345329/9789240034228-eng.pdf (saved from the Wayback capture of 2024-12-26).

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/standards/who_aqg_2021.txt` (all three quotes)

- Quote [V]: «Table 0.1. Recommended AQG levels and interim targets»
- Quote [V]: «PM2.5, µg/m3 Annual 35 25 15 10 5 24-houra 75 50 37.5 25 15 PM10, µg/m3 Annual 70 50 30 20 15 24-houra 150 100 75 50 45»
- Quote [V]: «99th percentile (i.e. 3–4 exceedance days per year).»
- Note: in the PDF's text layer the dash is a private-use font character (U+E089). The check script reads it as a dash.

**Indonesia.** *Lampiran VII, Peraturan Pemerintah Nomor 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup: Baku Mutu Udara Ambien*. JDIH Sekretariat Kabinet. URL: https://jdih.setkab.go.id/PUUdoc/176367/Lampiran_VII_Salinan_PP_Nomor_22_Tahun_2021.pdf (saved from the Wayback capture of 2023-04-01; the live host did not resolve).

The PDF is a scan with a poor text layer: "pglm3", "uglms" and "uglm3" all mean µg/m³, "PMz,s" is PM2,5 and "PMro" is PM10. The values are legible.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/standards/pp22_2021_lampiran_VII.txt` (all three quotes)

- Quote [V]: «Partikulat debu .2,5 24 jam 55 pglm3 aktif kontinu pm (PMz,s) aktif manual 1 tahun 15 uglms aktif kontinu»
  - English: "Particulate dust 2.5 µm (PM2.5): 24 hours, 55 µg/m³, continuous or manual active sampling; 1 year, 15 µg/m³, continuous."
- Quote [V]: «Partikulat debu < 10 pm 24 jam 75 pglm3 aktif kontinu (PMro) aktif manual 1 tahun 40 pglm3 aktif kontinu»
  - English: "Particulate dust < 10 µm (PM10): 24 hours, 75 µg/m³; 1 year, 40 µg/m³."
- Quote [V]: «pglms = konsentrasi dalam mikrogram per meter kubik»
  - English: "µg/m³ = concentration in micrograms per cubic metre."

**United States.** US EPA, *NAAQS Table*, page last updated 21 October 2026. URL: https://www.epa.gov/criteria-air-pollutants/naaqs-table

The annual 9.0 µg/m³ standard dates from 2024. In 2025 EPA moved to reconsider it [unverified here]. The page still shows 9.0 as of 21 October 2026.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/standards/epa_naaqs_table.txt` (both quotes)

- Quote [V]: «PM 2.5 primary 1 year 9.0 μg/m 3 annual mean, averaged over 3 years secondary 1 year 15.0 μg/m 3 annual mean, averaged over 3 years primary and secondary 24 hours 35 μg/m 3 98th percentile, averaged over 3 years»
- Quote [V]: «Last updated on October 21, 2026»

**What changed in 2026 (opinion source).** A June 2026 opinion piece by one of the 32 plaintiffs makes three points:
- the Environment Ministry's new regulation, Permen LH/BPLH 5/2026 (set 12 May 2026, published 4 June 2026), **did not change the national ambient standards**;
- that is despite the court's order;
- the regulation's first emergency level only starts at a 24-hour PM2.5 of 255 µg/m³.

We did not read the regulation itself; get it from KLH's legal database (JDIH). Source: Green Network Asia (Indonesia), *Apakah Aturan Mutu Udara Terbaru Menjawab Putusan Pengadilan yang Dimenangkan Warga?*, 22 June 2026. URL: https://greennetwork.id/?p=12504

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/standards/greennetwork_permen_lh_5_2026.txt` (all three quotes)

- Quote [V]: «Peraturan Menteri Lingkungan Hidup/Badan Pengendalian Lingkungan Hidup Nomor 5 Tahun 2026 tentang Perencanaan Perlindungan dan Pengelolaan Mutu Udara, ditetapkan 12 Mei 2026, namun baru pada tanggal 4 Juni ditayangkan untuk publik.»
  - English: "Environment Minister/Environmental Control Agency Regulation No. 5 of 2026 on Planning the Protection and Management of Air Quality, set on 12 May 2026 but only made public on 4 June."
- Quote [V]: «baku mutu udara ambien nasional—angka yang diperintahkan pengadilan untuk diperketat—sama sekali tidak disentuh.»
  - English: "the national ambient air quality standard, the number the court ordered tightened, was not touched at all."
- Quote [V]: «Status peringatan dini, tingkatan paling ringan dari tiga jenjang darurat, baru ditetapkan ketika PM2,5 di satu atau lebih stasiun pemantauan mencapai 255 mikrogram per meter kubik dalam 24 jam»
  - English: "Early-warning status, the mildest of three emergency levels, is only declared when PM2.5 at one or more monitoring stations reaches 255 µg/m³ over 24 hours."

---

## 3. Trend

### 3.1 Ground measurements: no clear improvement since 2016

Embassy Central annual means:
- 2016: 40.7 µg/m³ [C]
- 2017: 28.7 [C]
- 2018: 38.1 [C]
- 2021: 33.60 (Firdaus & Permadi)
- 2022: 26.77 (Firdaus & Permadi)
- 2023: 37.16, January–October only (Firdaus & Permadi)

The years go up and down with no steady fall. 2017 and 2022 are low years; 2016, 2018 and 2023 are high. 2019, 2020 and the whole of 2024–2025 are missing from the embassy record we hold.

**CREA, August 2023 (embassy data, January 2020–August 2023).**
- Quote [V]: «Monthly averages of PM2.5 levels from January 2020 to August 2023 do not show meaningful improvements.»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/aug2023/crea_jakarta_wfh_082023_EN.txt`

**Season (Firdaus & Permadi 2024).**
- Quote [V]: «During the dry season (May to August), there was a notable increase in PM2.5»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/trend/firdaus_permadi_2024_presipitasi.txt`

### 3.2 Longer record (PM10 and SPM, 2000–2016): slight improvement

Kusumaningtyas, Aldrian, Wati, Atmoko & Sunaryo (BMKG authors), *The Recent State of Ambient Air Quality in Jakarta*, Aerosol and Air Quality Research 18, 2018. DOI: 10.4209/aaqr.2017.10.0391. The journal site returned 403. The abstract was saved from the Semantic Scholar API, and the metadata from Crossref.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/trend/s2_recent_state_jakarta.json` (both quotes)

- Quote [V]: «Based on the observational data, the ambient air quality in Jakarta improved during the period of our study (2000–2016).»
- Quote [V]: «Moreover, the PM10 and SPM concentrations also decreased slightly. The causes of these favorable trends are climatic conditions—namely, an increasing trend of rainfall—and policy intervention.»

This is about PM10 and SPM (suspended particulate matter, all airborne particles), not PM2.5. It ends in 2016.

### 3.3 Satellite-derived PM2.5 (ACAG / van Donkelaar) and AQLI

**The dataset.** Washington University in St. Louis, Atmospheric Composition Analysis Group (ACAG), *Surface PM2.5* datasets page. URL: https://sites.wustl.edu/acag/datasets/surface-pm2-5/
- Latest global version: **V6.GL.02.04**.
- Annual and monthly means on a 0.01° grid (about 1 km), also at 0.1°.
- NetCDF files, through WashU Box and the AWS Open Data registry.
- Licence: **CC BY 4.0**.
- Coverage conflicts on the page itself: "1998-2023" in the version list, "2000-2019" in the description paragraph. Check the files.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/datasets/acag_surface_pm25.txt` (all quotes below)

- Quote [V]: «V6.GL.02.04 is recommended for users interested in our most state of the science global algorithm, and is available for 1998-2023»
- Quote [V]: «We estimate annual and monthly ground-level fine particulate matter (PM 2.5 ) for 2000-2019 by combining Aerosol Optical Depth (AOD) retrievals»
- Quote [V]: «Annual and monthly mean PM 2.5 [ug/m 3 ] at 0.01° × 0.01°:»
- Quote [V]: «[https://registry.opendata.aws/surface-pm2-5-v6gl/]»
- Quote [V]: «SatPM 2.5 data V6.GL.02.04 are licensed under CC BY 4.0»
- Quote [V]: «Note that these estimates are primarily intended to aid in large-scale studies.»

**What AQLI derives from it (2023 data).** AQLI, *Indonesia Fact Sheet* (2025 annual update). URL: https://aqli.epic.uchicago.edu/hi/files/Indonesia%20FactSheet_2025.pdf

The table columns are:
- population (in 100,000);
- annual average PM2.5 in 2023 (µg/m³);
- potential gain in life expectancy (years) if PM2.5 fell to WHO's 5 µg/m³;
- the same if it fell to Indonesia's 15 µg/m³.

Population-weighted 2023 PM2.5:

| City | PM2.5 (µg/m³) | Years gained at WHO level | Years gained at national standard |
|---|---|---|---|
| Jakarta Selatan | 32.6 | 2.7 | 1.7 |
| Jakarta Timur | 32.6 | 2.7 | 1.7 |
| Jakarta Pusat | 32.5 | 2.7 | 1.7 |
| Jakarta Barat | 32.1 | 2.7 | 1.7 |
| Jakarta Utara | 29.2 | 2.4 | 1.4 |
| Tangerang (Banten) | 28 | 2.3 | 1.3 |

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/aqli_indonesia_factsheet_2025.txt` (all quotes below)

- Quote [V]: «Jakarta Raya Jakarta Selatan 23.0 32.6 2.7 1.7»
- Quote [V]: «Jakarta Raya Jakarta Timur 31.4 32.6 2.7 1.7»
- Quote [V]: «Jakarta Raya Jakarta Pusat 10.9 32.5 2.7 1.7»
- Quote [V]: «Jakarta Raya Jakarta Barat 25.2 32.1 2.7 1.7»
- Quote [V]: «Jakarta Raya Jakarta Utara 17.9 29.2 2.4 1.4»
- Quote [V]: «Banten Tangerang 33.5 28 2.3 1.3»
- Quote [V]: «Compared to 1998, Indonesians are exposed to particulate levels that are 61.7 percent higher.»
- Quote [V]: «72.9 percent of Indonesia’s population lives in regions where the particulate concentrations exceed the country’s national standard of 15 µg/ m³.»

**Gap.** We did not extract a Jakarta pixel time series from ACAG ourselves; that would be a bulk download. A 1998–2023 Jakarta series from V6.GL.02.04 is the obvious way to show a 25-year trend, with the caveat that satellite values sit below the ground monitors (see 1.6).

### 3.4 CAMS global reanalysis (EAC4)

**The dataset.** Copernicus Atmosphere Monitoring Service, *CAMS global reanalysis (EAC4)*, Atmosphere Data Store catalogue record, updated 2026-08-24. DOI: 10.24381/d58bbf47. URL: https://ads.atmosphere.copernicus.eu/api/catalogue/v1/collections/cams-global-reanalysis-eac4
- Coverage: global, 2003-01-01 to 2025-12-31.
- Licence: CC-BY-4.0.
- Access: Atmosphere Data Store; needs a free account, and the `cdsapi` setup our server already uses for ERA5.
- Resolution: about 0.75° (about 80 km), 3-hourly, with PM2.5 as a variable. This is from memory, **not in the saved record**; confirm on the ADS page.
- At about 80 km, one grid cell covers much of Jakarta. EAC4 can show regional and seasonal context, not neighbourhoods.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/datasets/ads_eac4_catalogue.json` (all quotes below)

- Quote [V]: «CAMS global reanalysis (EAC4)»
- Quote [V]: «For this reason, EAC4 is only available from 2003 onwards.»
- Quote [V]: «2025-12-31T00:00:00+00:00»
- Quote [V]: «CC-BY-4.0»
- Quote [V]: «10.24381/d58bbf47»

---

## 4. Health

Each estimate below gives its method and year. They answer different questions, so they should not be added together or ranked against each other.

### 4.1 AQLI (EPIC, University of Chicago): life expectancy

**Figures (2023 PM2.5)**
- An average Indonesian loses **1.3 years** of life expectancy against WHO's guideline.
- An average Jakarta resident loses **2.6 years**. Jakarta is the most polluted province.

**Method**
- Ebenstein et al. (2017) natural experiment in China: each extra 10 µg/m³ of PM2.5 sustained over time takes **0.98 years** off life expectancy.
- Applied to population-weighted ACAG satellite PM2.5 with mineral dust and sea salt removed.

Source: AQLI, *Indonesia Fact Sheet* (2025 update). URL: https://aqli.epic.uchicago.edu/hi/files/Indonesia%20FactSheet_2025.pdf

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/aqli_indonesia_factsheet_2025.txt` (all quotes below)

- Quote [V]: «An average Indonesian could live 1.3 years longer if particulate pollution (PM2.5) were permanently reduced to meet the World Health Organization (WHO) guideline of 5 µg/m³.»
- Quote [V]: «The Special Capital Region of Jakarta (Jakarta Raya) is the most polluted province in the country. An average individual here could live 2.6 years longer if particulate concentrations met the WHO guideline (Figure 4).»
- Quote [V]: «an additional 10 μg/m3 of PM2.5 reduces life expectancy by 0.98 years.»

### 4.2 Vital Strategies with DKI and university partners (Syuhada et al. 2023): Jakarta deaths and cost, 2019

**Figures (2019)**
- More than **10,000 deaths** a year, of which about **9,700** are premature deaths from PM2.5. The rest are from ozone (about 310 COPD deaths) and infant deaths (330).
- More than **5,000** hospital stays for heart and lung disease.
- More than **7,000** harms to children, including **6,100** cases of stunting.
- Total cost **US$2,943.42 million**, or **2.2%** of Jakarta's gross regional domestic product (GRDP, the province's economic output).

**Method**
- Comparative risk assessment.
- DLH station data for 2019, with an annual mean of 52 µg/m³ (see 1.2).
- GBD 2019 exposure-response curves, with a counterfactual of 4.2 µg/m³ (the level below which no extra risk is counted).
- Costs from cost-of-illness and the value of a statistical life, Indonesia 2019: US$284,184.
- Funded by Bloomberg Philanthropies. Co-authors include DKI's environment agency.

The paper notes its death count is about twice the GBD 2019 figure.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/syuhada2023_PMC9963985.txt` (all quotes below)

- Quote [V]: «Our results suggest over 7000 adverse health outcomes in children, over 10,000 deaths, and over 5000 hospitalizations that can be attributed to air pollution each year in Jakarta. The annual total cost of the health impact of air pollution reached approximately USD 2943.42 million.»
- Quote [V]: «The total cost per year of the health impacts from air pollution reached approximately USD 2943.42 million, equivalent to 2.2% of Jakarta Province’s GDRP.»
- Quote [V]: «Annual exposure to PM 2.5 causes 6100 cases of stunting, 330 infant deaths, 700 infants with adverse birth outcomes, as well as nearly 9700 premature mortality»
- Quote [V]: «We used comparative risk assessment methods to estimate health burdens attributable to PM 2.5 and O 3 , linking the local population and selected health outcomes data with relative risks from the literature.»
- Quote [V]: «the 2019 VSL in Indonesia was estimated to be USD 284,184.25.»
- Quote [V]: «The total mortality in the current study was two-fold higher than GBD 2019 estimates, mainly due to different air pollution levels and the number of people exposed to these exposures.»

### 4.3 GBD / IHME: deaths from air pollution

**Jakarta, 2019 (GBD 2019, as cited by Syuhada et al.).** 5,054 deaths, or 54 per 100,000 people, and 168,000 years of healthy life lost. This counts all air pollution, not PM2.5 alone.
- Quote [V]: «In 2019, the Global Burden of Disease (GBD) Study estimated that air pollution caused 5054 deaths (or 54 per 100,000 people) and 168,000 years lost to ill-health, disability, or premature death in Jakarta»
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/syuhada2023_PMC9963985.txt`

**Indonesia, 2021 (GBD 2021, via State of Global Air 2024).** 221,600 deaths from all air pollution: outdoor PM2.5, household PM2.5 and ozone. The outdoor PM2.5 share for Indonesia was not extracted; open question. Source: Health Effects Institute with UNICEF, *State of Global Air 2024*, June 2024. URL: https://stateofglobalair.org/sites/default/files/documents/2024-06/soga-2024-report_0.pdf

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/soga2024_report.txt` (both quotes)

- Quote [V]: «with high impacts include Pakistan (256,000 deaths), Myanmar (101,600 deaths), and Bangladesh (236,300 deaths) in South Asia; Indonesia (221,600 deaths), Vietnam (99,700 deaths), and the Philippines (98,209 deaths) in Southeast Asia»
- Quote [V]: «In 2021, air pollution contributed to 8.1 million»

**Not found: GBD 2023.** The GBD 2023 risk-factor results (published 2025) are not in this note; we did not find a citable Indonesia figure. A search snippet gives 106,700 PM2.5 deaths in Indonesia for 2019, from an older State of Global Air presentation [S, unverified].

### 4.4 WHO

**Figure.** WHO's global estimate: 4.2 million premature deaths from outdoor air pollution in 2019. Source: WHO, *Ambient (outdoor) air pollution* fact sheet. URL: https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/standards/who_factsheet_ambient_air.txt` (all quotes below)

- Quote [V]: «Ambient (outdoor) air pollution is estimated to have caused 4.2 million premature deaths worldwide in 2019.»
- Quote [V]: «In 2019, 99% of the world’s population was living in places where the WHO air quality guidelines levels were not met.»
- Quote [V]: «through the achievement of interim target one (35 µg/m 3 ), around 300 000 deaths would be saved worldwide annually.»

**Not obtained.** WHO's country-level series for Indonesia did not load:
- Global Health Observatory indicator `AIR_41`, "Ambient air pollution attributable deaths";
- `SDGPM25`, PM2.5 concentrations.

The GHO API's data endpoints returned HTTP 500 on 2026-10-27, although the indicator list loaded. Retry later.

### 4.5 CREA: deaths and cost from coal power plants near Jakarta (2020)

**Figures.** Coal plants within 100 km cause about **2,450 premature deaths a year** in Greater Jakarta (Jabodetabek), range 1,260–3,470. The cost is **IDR 5,076 billion a year**, range 3,781–6,703.

**Method**
- CALMET/CALPUFF dispersion modelling of operating coal plants, with 2019 emission standards.
- This is the share caused by one source, not the city's total burden. It belongs with Q5 (sources) as well.

**Later CREA estimate (search snippet only).** For July 2024, CREA gives up to 1,263 deaths and US$885 million a year from three plants in West Java and Banten [S, not verified].

Source: CREA, *Transboundary Air Pollution in the Jakarta, Banten, and West Java provinces*, August 2020 (PDF created 2020-08-11). URL: https://energyandcleanair.org/wp/wp-content/uploads/2020/08/Jakarta-Transboundary-Pollution_FINALEnglish.pdf

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/crea_transboundary_2020.txt` (all quotes below)

- Quote [V]: «Total premature deaths 2450 1260 3470»
- Quote [V]: «total economic cost 5,076 3,781 6,703»
- Quote [V]: «Outcome Number of cases Cost IDR billion»
- Quote [V]: «The air quality modeling was done with the CALMET CALPUFF»
- Note: the PDF's text layer drops decimal points and some letters, for example "IDR 5 1 trillion" for IDR 5.1 trillion. Quote only the table rows above.

### 4.6 Older or national cost figures (cited inside Syuhada et al. 2023; primary sources not fetched)

- **World Bank:** air pollution cost Indonesia more than US$220 billion in 2019, or 6.6% of GDP (purchasing-power basis).
- **Resosudarmo & Napitupulu:** predicted 7,900 deaths in Jakarta in 2015.

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/health/syuhada2023_PMC9963985.txt` (both quotes)

- Quote [V]: «Recently, the World Bank reported that air pollution in Indonesia is attributable to an annual cost of over USD 220 billion (6.6% of Indonesia’s GDP (PPP)) in 2019»
- Quote [V]: «A study by Resosudarmo & Napitupulu predicted 7900 deaths due to air pollution in 2015»

---

## 5. Context: the 2021 citizen lawsuit (one paragraph)

**Timeline**
- **July 2019:** 32 residents (the Koalisi Ibu Kota) sued seven officials:
  - the President;
  - the environment and forestry minister;
  - the home affairs minister;
  - the health minister;
  - the governors of Jakarta, Banten and West Java.
- **16 September 2021:** the Central Jakarta District Court found the government negligent and liable, including for pollution from vehicles and from coal plants in Banten and West Java.
- **What it ordered:**
  - the President to set national air-quality standards that protect human health;
  - the environment ministry to supervise emissions in Banten and West Java and trace cross-border pollution;
  - the health ministry, which it found had failed to tell the public about the risks, to help Jakarta set reduction targets;
  - Jakarta's governor to draw up a pollution-control strategy;
  - other measures, including periodic emission tests for older vehicles.
- **Appeals:**
  - Governor Anies Baswedan did not appeal.
  - The central government did. The Jakarta High Court rejected its appeal in October 2022.
  - The Supreme Court rejected its cassation petition on **13 November 2023**, so the ruling is final.
- **Since then:** a plaintiff's June 2026 piece argues that the 2026 regulation still leaves the 2021 standards (55 and 15 µg/m³) untouched (section 2).
- **Error to avoid:** Mongabay's 2021 report gave WHO's 24-hour value as 25 µg/m³. That was the **2005** guideline. WHO lowered it to 15 µg/m³ on 22 September 2021, six days after the ruling.

**Quotes: the 2021 ruling (Eco-Business, republishing Mongabay, 17 September 2021).** URL: https://www.eco-business.com/news/jakarta-court-finds-president-governor-liable-for-citys-air-pollution-troubles/

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/lawsuit/ecobusiness_mongabay_2021.txt` (all quotes below)

- Quote [V]: «In its landmark ruling handed down Sept. 16, the Central Jakarta District Court ruled the government was liable for the air pollution caused by millions of motor vehicles and by coal-fired power plants in the neighboring provinces of Banten and West Java.»
- Quote [V]: «ordered the Ministry of Environment and Forestry to supervise emissions in those jurisdictions to identify the sources of transboundary pollution.»
- Quote [V]: «The court also ruled the Ministry of Health had failed to communicate the health risks posed by air pollution to the public»
- Quote [V]: «It ordered Governor Anies Baswedan to come up with a strategy to mitigate air pollution in the capital.»
- Quote [V]: «The WHO considers exposure to harmful PM2.5 particles at concentrations of more than 25 migrograms per cubic meter (μg/m3) over a 24-hour period as considered unhealthy.»
  - Kept to show the outdated 2005 value.

**Quotes: the 2021 ruling (Reuters via NBC News, 17 September 2021).** URL: https://www.nbcnews.com/news/world/indonesia-court-finds-president-negligent-over-jakarta-air-pollution-n1279411

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/lawsuit/nbc_20210916.txt` (both quotes)

- Quote [V]: «The ruling obliges the president to establish national air quality standards to protect human health, and the health minister and Jakarta governor to devise strategies to control air pollution.»
- Quote [V]: «The court also ordered the defendants to take other measures, including an analysis of cross border emissions, and for older vehicles to be periodically tested for emissions.»

**Quotes: the appeals (The Jakarta Post via Asia News Network, 20 November 2023).** URL: https://asianews.network/?p=122829

Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/lawsuit/asianews_cassation.txt` (all quotes below)

- Quote [V]: «On Nov. 13, the court rejected a cassation petition filed by President Joko “Jokowi” Widodo, the environment and forestry minister, home minister and health minister»
- Quote [V]: «In 2019, the coalition sued the President, environment minister, health minister, home minister and the governors of Jakarta, Banten and West Java»
- Quote [V]: «The high court ruled against the appeal in October of last year .»

**Quote: the court's order on standards (Green Network Asia, 22 June 2026).** URL: https://greennetwork.id/?p=12504

- Quote [V]: «Presiden dihukum untuk mengetatkan baku mutu udara ambien nasional, cukup untuk melindungi kesehatan manusia , lingkungan, dan ekosistem»
  - English: "The President was ordered to tighten the national ambient air quality standard enough to protect human health, the environment and ecosystems."
- Saved: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/standards/greennetwork_permen_lh_5_2026.txt`

The case number usually cited is 374/Pdt.G/LH/2019/PN Jkt.Pst. It is **unverified here**: confirm it in the Supreme Court's decision directory.

---

## 6. Data we could use

| Dataset | Publisher | Coverage | Access | Licence or terms |
|---|---|---|---|---|
| Embassy PM2.5, hourly: Jakarta Central and Jakarta South | US Department of State, via AirNow | Central 2016–2018 in the Wayback Machine (saved); both monitors ran until at least October 2023; publishing stopped 4 March 2025 | `dosairnowdata.org` is dead; Wayback holds 2016–2018 Central only; 2019–2025 copies may exist at OpenAQ, aqicn.org or with study authors | US government data; no licence statement in the file. **Verify** before republishing |
| OpenAQ v3 and its S3 archive | OpenAQ | Greater Jakarta usable from 2023 (case README); embassy series in OpenAQ said to end in 2016 | API key already in the repo `.env`; the archive is public | CC BY 4.0 plus each provider's terms (case README) |
| ISPU daily per station (5 SPKU, 9 more from 2024) | DLH DKI, via Satu Data Jakarta | about 2010–February 2025, gap in 2022 (Kaggle mirror [S]) | `satudata.jakarta.go.id`; no API found in this pass | **Unknown**; check the portal's terms. **Index values, not µg/m³** |
| ISPU national network | KLHK, now KLH/BPLH | hourly ISPU per station, Jakarta stations included (Q2) | `ispu.menlhk.go.id` did not resolve on 2026-10-27 | **Unknown** |
| Satellite PM2.5, V6.GL.02.04 | Washington University in St. Louis (ACAG) | global, annual and monthly, 0.01° (~1 km); the page says 1998–2023 in one place and 2000–2019 in another | WashU Box or AWS Open Data (`registry.opendata.aws/surface-pm2-5-v6gl`) | CC BY 4.0 |
| CAMS reanalysis (EAC4) | ECMWF / Copernicus (CAMS) | global, 2003-01-01 to 2025-12-31; about 0.75°, 3-hourly (resolution unverified) | ADS with a free account and `cdsapi` | CC-BY-4.0 |
| AQLI country and district data | EPIC, University of Chicago | 1998–2023 PM2.5 and life-years, by district | Fact sheets (saved); data download on the AQLI site (not checked) | Terms not checked |
| GBD results | IHME | 1990–2021 (GBD 2021), 2023 (GBD 2023); Indonesia and provinces | GBD Results Tool, free registration | IHME non-commercial terms (not checked; our site is non-commercial) |
| WHO GHO: `AIR_41`, `SDGPM25` | WHO | country estimates (2016/2019) | OData API; data endpoints returned 500 on 2026-10-27 | WHO terms (not checked) |
| Embassy annual means 2021–2023 | Firdaus & Permadi 2024 | 2021–October 2023, two stations | Open-access PDF (saved) | Journal open access; cite it |
| Jakarta health burden 2019 | Syuhada et al. 2023 (Vital Strategies) | 2019 | Open access (saved) | CC BY 4.0 |
| IQAir annual city means | IQAir (commercial) | Jakarta 2017–2025 | Annual report PDFs; their terms forbid reuse | Not open. Quote it only as "what the app reports" |

---

## 7. Open questions

1. **Embassy data after 2018.**
   - Where can we get 2019–2025 hourly files for both monitors? Candidates: OpenAQ (check the location IDs; the README's "died in 2016" may be an ingestion break), aqicn.org, the State Department, or the authors of Firdaus & Permadi and CREA.
   - Did the monitors keep running after 4 March 2025?
   - What exactly did Jakarta South record in 2016–2018 (only one month is archived)?
2. **Embassy start date.** Was it 2015? Our earliest file starts 1 January 2016.
3. **DLH DKI primary source.**
   - Find a DLH or Satu Data document with annual PM2.5 per station for 2019–2025. The 2023 figure of 40.3 µg/m³ is only second-hand, via Greenpeace.
   - Confirm the daily file columns and units: ISPU index or µg/m³?
   - Confirm the ISPU-to-µg/m³ breakpoints in PermenLHK 14/2020 Annex.
4. **KLH ISPU.** Is the portal permanently moved, and what are its terms?
5. **Days above the standards, for recent years.** We counted 2016–2018 only. For 2019–2025 we need either the embassy files or DLH's daily data. Decide the counting rule once, for example "> 55" or "≥ 55.5", and whether WHO's 99th-percentile form is mentioned.
6. **August 2023 levels from official sources.**
   - BMKG's press release (read by hand).
   - DLH station readings for 6–14 August.
   - The DPR note's "125 µg/m³ on 18 August" (blocked; unverified).
   - Which index Jokowi's "156" was.
7. **GBD 2023 and WHO country estimates** for Indonesia, and Jakarta if the province is published, from outdoor PM2.5 alone.
8. **CREA 2024 three-plant figure** (1,263 deaths, US$885 million) and the CELIOS/CREA/Trend Asia "Toxic Twenty" study: fetch the primary PDFs if Q5 needs them.
9. **EAC4 resolution and PM2.5 variable name.** Confirm on the ADS page. Its coarse grid makes it a context layer only.
10. **ACAG coverage conflict.** The page says 1998–2023 in one place and 2000–2019 in another. Check the file list.
11. **Permen LH/BPLH 5/2026.** Read the regulation itself: are the standards unchanged, and is the first emergency level 255 µg/m³? Our only source is a plaintiff's opinion piece.
12. **Why 2017 and 2022 were low years.** Probably wet years (La Niña); a question for Q4 (what makes a bad day).
13. **Keeping the saved copies.** The scratch folder is temporary. Copy `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/air-research/levels/` (40 MB) to the backup bucket if the quote check must run later.
