# Your air app says the air is fine. Who measured it? A revamp proposal

*Draft 1, 27 October 2026.*
- **Status:** nothing new has been computed for this plan. The one exception is a count of the files in OpenAQ's open archive, to confirm the embassy record exists.
- **Research:** the four reports in `docs/air-quality/research/`:
  - `levels.md`: Q1;
  - `measurement.md`: Q2, Q3 and Q9;
  - `sources.md`: Q4, Q5 and Q6;
  - `models.md`: Q7 and Q8.
- **Quotes:** every quote marked verified was found word for word in a saved copy of its source, checked twice. Copies are in `cases/air-quality/data/research-2026-10-27/` (git-ignored).
- **Numbers are as the sources report them.** "Our arithmetic" marks a calculation.
- **The revamp merges two studies:**
  - Jakarta air quality (live; built as a forecast);
  - Air across ASEAN (live; a corrected global model).

## In short

**The owner's nine questions** (approved 27 October 2026):
1. How bad is Jakarta's air, and what does breathing it cost?
2. Who is actually measuring it?
3. Where does your app's number come from, and why do two apps disagree?
4. What makes a bad day?
5. Where does the pollution come from?
6. Did the 2023 emergency measures work?
7. Can tomorrow's air be forecast?
8. Can satellites and global models fill the gap, here and across Southeast Asia?
9. What would it take to measure every neighbourhood?

**What the research found:**
- **Bad, every year.**
  - At the US Embassy monitors, PM2.5 averaged about 27–41 µg/m³ a year in 2016–2023. That is 5–8 times WHO's guideline (5) and above Indonesia's own annual standard (15) in every year found.
  - In 2016–2018 the Central monitor was above WHO's daily guideline on 88–98% of measured days (our arithmetic on the archived files).
  - May–September is worst (about 40–46 a month); December–February is cleanest (22–27).
  - CREA found no meaningful improvement from January 2020 to August 2023.
- **What it costs, in others' estimates:**
  - AQLI 2025: Jakarta residents would live 2.6 years longer at WHO's guideline.
  - Vital Strategies: more than 10,000 deaths and US$2.94 billion in 2019.
  - GBD 2019: 5,054 deaths in Jakarta.
- **Almost nobody measures in the open.**
  - On 26 October 2026 OpenAQ listed 32 locations around Jakarta. 5 report, all low-cost sensors (two at one address); 16 have stopped and 11 never reported. No reference-grade instrument reports there any more.
  - The US Embassy's monitors stopped reaching the public in 2025: the State Department stopped transmitting in March "due to funding constraints".
  - KLH names 15 stations in Jabodetabek. Jakarta's environment agency (DLH DKI) runs 111, a mix of reference and low-cost; its own study said 71 are needed.
  - Neither network publishes an open licence or a bulk download that we found.
- **The apps can't be used as data, and their scales disagree.**
  - IQAir and Nafas allow personal, non-commercial use only. Google limits its data to routing and correlational research. None may be republished without permission.
  - On a 24-hour mean of 45 µg/m³, Indonesia's ISPU says 87, "Sedang" (moderate). The US index says 124, "Unhealthy for Sensitive Groups". "Good" ends at 15.5 on ISPU and at 9.0 on the 2024 US scale.
  - In August 2023 the ministry disputed IQAir's rankings. A year later it cited IQAir to say 2024 was better.
- **Bad days are dry-season days with still air.**
  - East and north-east winds, little rain, and a shallow mixing layer at night and in the morning.
  - BMKG cited an inversion at 07:00 on 15 August 2023.
  - Fire smoke is not shown to drive Jakarta's bad days.
- **Sources: one chemistry study, and contested numbers.**
  - The only multi-site filter study (Vital Strategies with ITB; 88 filter-days, October 2018–September 2019) found vehicle exhaust at 32–57% of PM2.5. Coal combustion was 14% at one site in the wet season, open burning 9–11%.
  - In August 2023 officials gave three different figures for the second-largest source.
  - CREA's model put coal power at 9% of Central Jakarta's daily PM2.5 in July–August 2023 on average (5–31%), mostly from plants east of the city.
  - Six coal plants within about 115 km total 11.2 GW (Global Energy Monitor, CC BY 4.0).
- **The 2023 measures were never tested with the weather taken out.** Working from home (21 August–21 October), emission-test fines, water mist, a Suralaya cut and industry closures all have dates. Officials themselves said the Suralaya cut and working from home did not lower pollution.
- **Forecasts exist, accuracy doesn't.** BMKG and DKI announced 3-day district forecasts in July 2026. No published accuracy was found for them, or for Google's or IQAir's.
- **Satellites and models.**
  - Clouds hide most of the wet season from satellites.
  - No Southeast Asian validation was found for the main global PM2.5 products.
  - WHO's newest official figures for the region's capitals date from 2019–2021 (Jakarta 33.8 in 2021).
- **What a network needs.**
  - US rules: at least 3 PM2.5 monitors in a metro area over 1 million people. EU rules: at least 8 sampling points in a zone over 6 million, plus a supersite per 10 million.
  - Both are floors. We found no WHO number and no Indonesian rule.
  - A reference monitor costs about US$15,000–40,000 plus over $15,000 a year to run; a low-cost sensor $100–5,000 (vendor figures).

**What the existing cases already settled** (pre-registered checks):
- **Jakarta air quality** (the forecast, data from 2023):
  - G-E1 and G-E2 passed: 24 h error 17.7% below "same as now", and better at every horizon. Against a fairer baseline that also knows the daily cycle, the gain is +11.6% (interval 9.4 to 13.7), below the 15% mark.
  - G-E3 failed: unhealthy hours caught 0.489, against 0.50.
  - G-E4 failed: no station 80% complete.
  - G-E5 failed: 80% ranges covered 62.8%.
  - G-E6 failed: no weather term among the model's top drivers. Station identity and recent readings dominate.
- **Air across ASEAN:**
  - A correction of NASA's GEOS-CF model, trained only on Thailand's monitors, cut daily PM2.5 error in 7 of 8 other cities (median 38%).
  - Its uncertainty ranges held on about half the days, and it reads low on bad days.

**The revamp:**
- tells this as one story, with a fixed data window (no live service, no scheduled refresh);
- adds three checks that can be scored only after they are written;
- corrects one error in the live case: the embassy monitors did not "die in 2016". That year their record moved to a new registration, and Central reported until April 2025.

## 1. The questions and what answers them

| Question | Evidence | Check |
|---|---|---|
| 1. How bad | The US Embassy's reference monitors, hourly, from OpenAQ's open archive (Central 2016–April 2025; South 2016 and October 2022–November 2025; US public domain). WHO and PP 22/2021 standards. Health figures quoted. | A-1 new |
| 2. Who measures | OpenAQ inventory of 26 October 2026 (saved); KLH's and DKI's own statements; a population grid | measured: residents within 5 km of a monitor anyone can read |
| 3. Apps and scales | The apps' method and terms pages; ISPU (PermenLHK P.14/2020) against the US AQI (2024) | measured: on how many days the two scales disagreed |
| 4. Bad days | Embassy PM2.5 with ERA5 weather | A-2 new |
| 5. Sources | Published source studies, quoted; coal plants (GEM); satellite NO2 maps | descriptive, with PM2.5 by wind direction |
| 6. 2023 measures | The dated timeline; satellite NO2 and embassy PM2.5, weather-adjusted | A-3 new |
| 7. Forecast | G-E1 to G-E6 as published, with the fairer baseline | none new |
| 8. Models and satellites | Air across ASEAN's checks; published validation; WHO's city figures | optional A-4 |
| 9. What it would take | US and EU floors applied to Jabodetabek; DKI's own count of 71; costs | measured |

## 2. Candidate checks (final marks fixed in the spec)

| Id | What | Pass mark | Why |
|---|---|---|---|
| A-1 | Is Jakarta's air getting cleaner? | Monthly means at the Central embassy monitor, 2017–2024 (a month counts with at least 75% of its hours). Seasonal Kendall test with Sen's slope. **"Cleaner":** the 95% interval of the slope is entirely below 0. **"Dirtier":** entirely above. **Otherwise:** "no clear trend, within ±X µg/m³ a year" | CREA found no meaningful improvement 2020–2023; this tests eight years on one reference monitor. A weather-adjusted version is reported, not decisive |
| A-2 | Still air makes bad days | Dry seasons (May–September) 2017–2024, Central monitor. Days above Indonesia's 24-hour standard (55 µg/m³) in the lowest third of midday boundary-layer height, against the highest third. **Pass:** at least twice as many, with the 95% bootstrap interval of the ratio above 1 | The research names still air as the cause; the old model's G-E6 could not show it, because station identity dominated |
| A-3 | Did the August 2023 measures lower pollution? | Satellite NO2 over Jakarta, 21 August–21 October 2023 (the work-from-home period), against what the weather predicts from 2019 and 2022–2024 (2020–2021 left out), with the transport case's method and control box. **"Lowered":** ratio at most 0.90, 95% upper bound below 1.00, and the control box at 0.95 or higher. Embassy PM2.5 is reported beside it by the same method | No published evaluation corrects for the weather; officials' own claims point both ways |
| A-4 (optional) | Does the satellite PM2.5 product match the monitor in Jakarta? | Washington University's satellite PM2.5 (ACAG) annual means at the Central monitor's cell, against the monitor's annual means, 2017–2023. **Pass:** within ±20% in at least 5 of 7 years | No Southeast Asian validation exists. Only if the files are small enough for the laptop |

The existing checks keep their rules: G-E1 to G-E6, and Air across ASEAN's.

## 3. Data, once (no schedule)

- **The backbone: the embassy's hourly PM2.5** from OpenAQ's open archive (AWS open data, no account; US public domain).
  - Locations 8637 (Central, AirNow, 9 November 2016–9 April 2025) and 8320 (South, AirNow, from 3 October 2022), plus the two 2016 StateAir registrations.
  - About 3,300 small daily files (a few MB), fetched once, politely.
  - The archive holds 325–365 days a year for Central in 2017–2024 (counted 27 October).
- **The monitor inventory:** OpenAQ, 26 October 2026, already saved. Licences: AirGradient CC BY 4.0, AirNow public domain, Clarity CC0.
- **Weather:** ERA5 for the Jakarta box.
  - The transport case's air checks need the same fields.
  - Fetched once from the laptop and shared with the transport case, so the VM need not wait in Copernicus's queue.
- **Satellite NO2:** the transport case's daily table for Jakarta and its control box (December 2018–October 2026), copied from the VM at its next start.
- **Coal plants:** Global Energy Monitor (CC BY 4.0). **Population:** the GHSL grid (CC BY 4.0).
- **Compute:** everything runs on the laptop: a few MB of monitor data, one small box of weather, light statistics.

## 4. What the page shows

**One main page, story first** (the energy pattern):
- /airasean/ forwards to chapter 8; both technical articles are kept.

**Hero, "the city's monitors going dark":** every monitor around Jakarta is a light, switching off on the date it last reported, from 2016 to today. It ends with five low-cost sensors still lit, and no reference monitor.

**KPI strip:**
- PM2.5 against WHO's guideline;
- days a year above Indonesia's own standard;
- open monitors reporting now (5 low-cost, 0 reference);
- years of life (AQLI).

**Chapters:** the nine questions, in order.

**Explore:**
- **Find the monitor nearest you:** by district, the nearest monitor anyone can read, its distance and when it last reported.
- **A scale converter:** type a PM2.5 value and see its ISPU and US AQI category side by side.
- The checks, the sources and the word list.

## 5. Limits

- **One reference monitor carries the long record.** Central runs from 2016, South only from October 2022: one or two points in a region of over 30 million people.
- **Since April 2025 there is no openly reporting reference monitor at all.** The record after that is low-cost sensors.
- **The official networks' data are not published openly.** The apps' terms forbid reuse.
- **Source shares rest on one filter study** (2018–2019, three sites), which by its own account cannot separate local from regional sources.
- **Health figures are others' estimates, by different methods.** Each is named with its method and year.
- **Satellites see haze and NO2 through the whole air column, not PM2.5 at nose height,** and clouds hide the wet season.

## 6. Decisions for the owner (defaults in brackets)

**Decided 27 October 2026, later the same day: the defaults** (owner: "defaults").
- The spec (`cases/air-quality/spec/revamp-2026-10.md`) fixes the checks before any is computed.
  - A-4 stays in, on one condition. Washington University's 0.1° annual files sit behind a Box web page that needs a browser, so A-4 runs only if the files for 2017–2023 can be obtained (for example by the owner downloading them by hand). Otherwise it is not run.
- The letters are drafted in `docs/air-quality/letters/`.
- The README's "died in 2016" is corrected.

**Decided earlier on 27 October 2026:**
- the nine questions;
- the title;
- Air across ASEAN folds in;
- no live service or refresh;
- the apps' terms checked first (done: none may be republished).

1. **The data backbone:** [the embassy's reference monitors from OpenAQ's open archive, 2016–2025, plus OpenAQ's openly licensed sensors as of 26 October 2026].
2. **The official networks:** [I draft letters to KLH (the ISPU stations' data and coordinates, with permission to publish) and to DLH DKI (the SPKU data), for you to send]. The page states only that their data are not published openly.
3. **The apps:** [not used as data]. Their methods are quoted from their own pages; the scales are compared from the two regulations.
4. **Health:** [published estimates only, each with its method and year]. None of our own.
5. **New checks:** [A-1, A-2 and A-3; A-4 only if the satellite files are small enough], frozen in a spec before any is computed.
6. **The old forecast:** [kept as the tested result it is (2 of 6 gates), with the fairer comparison beside it]. No live forecast.
7. **Where it runs:** [the laptop]. ERA5 is fetched once from the laptop and shared with the transport case. The VM is needed only to copy the NO2 table across.
8. **The correction:** the embassy monitors did not "die in 2016". [Fixed in the README now, and on the page when the new one goes live].
9. **The finder and converter:** [both, as in section 4].
10. **BMKG's figures:** [quoted by hand with their dates] (its terms forbid scraping).
11. **The video:** [stays postponed].
