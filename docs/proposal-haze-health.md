# The smoke is back. How many people does it make sick? A new-case proposal

*Draft 1, 29 October 2026. The decisions in section 7 are open.*
- **Status:** written blind. No smoke exposure, season comparison, ratio of health counts, correlation or death
  estimate was computed for it.
- **Research:** four reports in `docs/haze-health/research/`:
  - `exposure.md`: how much smoke people breathed, who breathed it, and whether satellites and models measure it (Q1, Q2, Q6);
  - `health-counts.md`: what Kemenkes counted, what a fair baseline needs, and the Singapore clean test (Q3, Q4, Q5);
  - `harm.md`: what the evidence says the smoke does, the dose-response, and how to estimate deaths (Q5, Q7);
  - `protection.md`: masks, indoor air, clean-air rooms, school rules, and what was done in 2026 (Q8).
- **Quotes:** 810 were found word for word in saved copies (exposure 179, health counts 211, harm 198, protection 222).
  Each was checked by script twice, by the researcher and again by me. The copies and the research rules are in
  `cases/haze-health/data/research-2026-10-29/<track>/` (git-ignored), moved there from the session scratchpad; the
  reports' own paths still name the scratchpad.
- **A new case, beside /haze/.** The fire-and-haze case asks where the fires come from and whether they can be stopped.
  This one asks what the smoke does to people.

## In short

**The plan.** It answers the eight questions from open records:
- smoke from three model systems (CAMS, GEOS-CF, MERRA-2), checked against Singapore's monitors, sun photometers in the
  fire belt and a 2019 sensor network in Palangka Raya, with carbon monoxide from space as a smoke tracer;
- health counts from Kemenkes's dated releases and its weekly surveillance reports (SKDR), with Singapore's weekly
  polyclinic counts as the clean test;
- harm from published studies, plus our own 2026 estimate of deaths with a named range;
- protection from published tests, the national school rule and a register of the dated 2026 orders.

There are 23 checks behind 7 data gates, fixed in a spec before any result. One VM session (about 20–27 GB downloaded,
under 3 GB kept) runs after 1 December, when every 2026 source covers October. The result is one main page, story
first, with a smoke calendar for every regency.

**The owner's eight questions** (approved 29 October 2026, before the research):
1. How much smoke did people breathe in 2026, against 2015, 2019 and 2023?
2. Who breathed the most?
3. Kemenkes counted 333,470 ISPA cases. How many did the smoke add?
4. Do clinics fill up when the smoke arrives?
5. Are children hit hardest?
6. Can satellites measure the smoke people breathe?
7. How many lives could the smoke cost?
8. What protects people?

**The owner's three decisions** (29 October 2026), and what the research changed:
- **Singapore, and Malaysia if open, as the clean test.** Malaysia publishes no health counts as data: the health
  ministry's weekly sentinel figures appear only in press statements, which conflict, and its open air data are
  national monthly means. Default: Singapore alone (decision 2).
- **2026 against 2015, 2019, 2023, and 1997 where the data reach.** Only MERRA-2 reaches 1997, and for 1997 it runs on
  monthly fire totals with no satellite aerosol over land. No Indonesian 1997 health count could be verified, and 2023
  has no national health series. Default: 1997 is reported without a pass mark; 2023 enters the smoke comparisons and
  the Singapore test, not the Indonesian health counts (decision 3).
- **Deaths: published estimates and our own 2026 estimate with a range, labelled as an estimate.** Kept. The research
  sets out the method choices that decide the number (decisions 9 and 10).

**What the research found:**
- **The 333,470 is all ISPA recorded in the listed regencies, not cases linked to smoke.** Kemenkes counted 333,470 ISPA
  cases from 18 August to 21 October 2026 in 68 regencies and cities of seven provinces, 75,172 of them children aged
  0–5 (BNPB release, 22 October). No release says a clinician linked a case to smoke.
- **It is not one series.** Eighteen dated reports between 21 August and 28 October start on different days (1 January
  for West Kalimantan's 165,747; "since July"; 18 August; 20 August), cover 37, 63, 65 or 68 regencies, and give two
  different totals for 17 October (311,363 and 306,309). On 1 September Kemenkes described the 63 regencies as those
  where ISPA rose in 2026, so the list was chosen partly on the outcome. The list itself was not published.
- **The comparison with 2025 exists only in words.** On 23 October Kemenkes's environmental-health director said South
  Sumatra and Riau were higher than the same period of 2025, East Kalimantan and Jambi about level, West Kalimantan
  falling. A member of parliament asked on 16 October for the comparison data. No public number answers question 3.
- **The only public weekly record is SKDR's weekly report,** with year-to-date counts by province. ISPA entered SKDR only
  in 2025, reporting units grew in early 2025 and again in early 2026, and Kemenkes notes that ISPA peaks in the rainy
  season, not the dry season when smoke comes.
- **Earlier seasons counted differently.** 2015: 556,945 ISPA cases in six provinces by 6 November (Riau's figure
  included pneumonia and asthma). 2019: 919,516, a sum "from February to September" with a different window in each
  province. 2023: city and provincial figures only.
- **Singapore is a usable clean test.** Weekly polyclinic attendances for upper respiratory infections, conjunctivitis,
  diarrhoea and chickenpox are open for 2012–2022 and continue in weekly bulletins to 2026, and Singapore's hourly
  PM2.5 history now starts in April 2014, so it covers 2015. The traps: influenza A coincided with the 2026 haze (the
  health minister said so), a haze subsidy from 12 October 2026 sends patients to private GPs, the polyclinic network
  grew from about 20 to 26, and the 2023–2026 bulletins may not be republished without the Communicable Diseases
  Agency's written permission.
- **No smoke product measured 2026 the way it measured earlier seasons.** CAMS added VIIRS fires on 4 December 2025 and
  changed model cycle in May 2026; its consistent reanalysis (EAC4) ends on 31 December 2025; GEOS-CF switched from
  version 1 to version 2 in August 2025. So seasons are compared inside each product, and "2026 was worse" can stand only
  where every eligible product agrees.
- **Models and smouldering peat: evidence both ways.** Studies had to scale fire emissions up by 1.36–3.00 to match
  observations, and measured peat emission factors were about three times what inventories assume. Yet CAMS EAC4 read
  35% high on Palangka Raya's worst days in 2019, while CAMS's near-real-time stream read 66% low on the same kind of
  days. The direction has to be tested per product.
- **Satellites go blind under the thickest smoke.** In 2015 MODIS took heavy smoke for cloud and missed up to AOD 3.0
  in single 0.5° boxes. Carbon monoxide and the UV aerosol index still see the smoke, but through the whole column of
  air, not at nose height.
- **More ground truth than the fire case found, little of it in the fire belt in 2026.** Sun photometers (AERONET) ran
  at Palangkaraya, Jambi and Pontianak in 2015, 2019 and 2026; a calibrated 10-sensor network covered Palangka Raya in
  August–October 2019 (CC BY 4.0). BMKG and the national air-index portal (ISPU) show live readings only, and news
  readings are single hours, some printing an ISPU index value as µg/m³.
- **Every published death figure is a model estimate.** 2015: 11,880 deaths from short-term exposure (Crippa, Indonesia,
  Malaysia and Singapore, September–October); 44,040 from long-term exposure with the GEMM function (Kiely); 100,300
  (Koplitz). 2019: more than 87,000 nationwide (Grosvenor). 2026 so far: 1,700 deaths in August from short-term
  exposure (CREA). The risk function moves the number most: Kiely's own 2015 smoke gives 106,000 with Koplitz's function.
- **Children.** The 1997 smoke is linked to 15,600 "missing children" (Jayachandran), to children half a standard
  deviation shorter at 17 (Tan-Soo and Pattanayak) and to lower lung capacity (Rosales-Rueda and Triyana). Published
  child-death estimates are far apart (1,100 against 28,900 a year), and a Malaysian study found no rise in under-five
  deaths on haze days.
- **Smoke is probably worse per microgram for breathing; deaths are unsettled.** In California, wildfire PM2.5 raised
  respiratory admissions by 1.3–10% per 10 µg/m³, against 0.67–1.3% for other PM2.5. Kalimantan's peat smoke is about 72%
  organic carbon and 1% elemental carbon.
- **Clinic visits per 10 µg/m³** run from under 1% to 30% in published studies. No daily or weekly ISPA dose-response for
  Indonesia was found.
- **Protection.** Worn by adults, N95s filtered 97–98% of fine particles without a fit test; ear-loop surgical masks
  38%; cloth masks 47–55%; KN95s sold for children mostly fitted Indonesian children badly. In Palangka Raya homes in
  2019 PM2.5 averaged 162 µg/m³ inside against 187 outside. HEPA cleaners cut the share of outdoor smoke getting
  indoors from 0.61 to 0.19 in forest-fire smoke. No study measured masks during an Indonesian haze.
- **Schools.** Since 28 August 2026 a national circular (SE Mendikdasmen 20/2026) ties school mode to the daily air index:
  vulnerable pupils learn from home from ISPU 101, everyone above 200, all gatherings stop above 300, each decision for at
  most three days. By 2 September 12,874 schools, with about 1.43 million pupils, were learning from home.
- **The 2026 response.** 848 health workers were mobilised by 27 August; the centre sent 1,210,230 masks by 23 October,
  besides regional stocks; on 17 October the minister ordered oxygen rooms at every puskesmas in smoke areas; Central
  Kalimantan declared an emergency response from 31 August to 29 September. Members of parliament asked for an outbreak
  (KLB) status; ISPA is not on the disease list of the 2010 KLB regulation (whether the 2023 Health Law changed it was
  not checked), and no declaration was found.

**What came before.**
- The fire-and-haze case (/haze/, published to dev on 29 October 2026) counted about 304,000 VIIRS detections from
  1 August to 16 October 2026 on Indonesian land west of 119°E, against about 429,000 in 2015. Its study area leaves out
  Papua.
- It built the pieces this case reuses: CAMS through the Atmosphere Data Store (terms accepted), ERA5 winds, a smoke
  trajectory model, and Singapore's monitors. It found no open PM2.5 sensor in Riau or Kalimantan. Its note that
  Singapore's history starts in March 2016 is outdated: data.gov.sg's historical file starts in April 2014.

**New:**
- smoke measured per regency and per day, from three model systems, with each season compared inside each product;
- South Papua, outside the fire case's study area;
- the first test of these products against ground data near the fires (the 2019 network) and against the sun photometers;
- Kemenkes's 2026 count read for what it is, and the extra ISPA measured against the same weeks of a quiet year, with
  control illnesses;
- Singapore's clinic counts as a clean test;
- our own death estimate, as two numbers that are never added;
- masks, indoor air and school orders measured against the government's own rule.

## 1. The questions and what answers them

| Question | Evidence | Checks |
|---|---|---|
| 1. How much smoke, against earlier seasons | MERRA-2, CAMS (EAC4 and forecasts), GEOS-CF; WorldPop; airport visibility and published studies for 1997 | Q1-1 to Q1-3 |
| 2. Who breathed the most | the same fields by regency; WorldPop ages; Singapore's monitors; ASMC's monthly reviews (read by hand) | Q2-1, Q2-2 |
| 3. How many did the smoke add | Kemenkes's dated releases; SKDR weekly reports; the literature's dose-response | Q3-1 to Q3-3 |
| 4. Do clinics fill up | SKDR weekly reports against weekly smoke; Singapore's polyclinic series and NEA's index | Q4-1, Q4-2 |
| 5. Are children hit hardest | Kemenkes's age splits (if released); yearly under-five pneumonia counts; the 1997 studies | Q5-1, Q5-2 |
| 6. Can satellites measure it | the fields against Singapore, Palangka Raya 2019 and AERONET; TROPOMI carbon monoxide; VIIRS aerosol | Q6-1 to Q6-5 |
| 7. How many lives | the same smoke fields; published risk functions; WHO and UN baseline deaths; BPS death rates | Q7-1 to Q7-5 |
| 8. What protects people | published mask and indoor tests; SE Mendikdasmen 20/2026; a register of dated 2026 orders; the response timeline | Q8-1 |

## 2. Candidate checks (final marks fixed in the spec)

**Seen before the checks** (named in the spec):
- **Smoke, published:** the 2015 exposure figures (69 million people under unhealthy air on at least half the days;
  217 million above WHO's then guideline; about 60 µg/m³ population-weighted smoke; Singapore's measured 52 µg/m³);
  the 1997 figures (fire PM2.5 raised by 50–200 µg/m³; 2015 emitted a quarter of 1997's carbon); 2019 in Palangka Raya
  (an air index above 500 on several days; EAC4 among the highest since 2015); every dated 2026 reading quoted in
  `exposure.md` §1.2; ASMC's September 2026 review; Singapore's record hour of 2015 (471 µg/m³).
- **Model against ground, published:** the agreement figures in `exposure.md` §1.6; CAMS EAC4 35% high and the CAMS
  near-real-time stream 66% and 45% low at Palangka Raya in 2019; CREA's fields 53% and 61% low in fire provinces.
- **The fire case's record:** detections by season (2026 about 304,000 and 2015 about 429,000 to 16 October; 2023
  96,010; 2025 29,767), its peak week and its El Niño figures. Its 17 October scan east of 119°E sits unpublished on the
  laptop; it counts as seen for fire counts only.
- **Health counts:** all 18 Kemenkes and BNPB releases and their figures (`health-counts.md` §7.2); Kemenkes's
  comparisons with 2025 in words (1 September, 23 October); the 2015, 2019 and 2023 totals with their windows; the 1997
  "20 million" (UN DHA); Kemenkes's 2015 research figures (1.8–3.8 times; +12% per PM10 rise from 50 to 150 µg/m³);
  SKDR's notes (ISPA from 2025; pneumonia up nationally in weeks 29–36 of 2025); a third-party compilation of SKDR's
  national totals (unverified); the Riskesdas 2013 and 2018 and SKI 2023 provincial prevalence rows; Palangka Raya city's
  monthly counts; the provincial hospital's "up to three times".
- **Singapore and Malaysia:** the Straits Times reading of the PSI record (2026's unhealthy days daily from 5 October,
  the longest stretch since 2015; 2019 and 2023 "a couple of days" each); the health minister's and MOH's 2026
  statements; Sheldon and Sankaran's result on the same polyclinic series for 2010–mid-2016; the 2026 Singapore study of
  emergency visits; the June 2013 MOH statement; KKM's 2026 statements.
- **Harm and protection:** every published death estimate, child figure and coefficient in `harm.md` §5.2; every mask,
  indoor, room, school and response figure in `protection.md` §5.2.
- **Probes:** format rows only (data.gov.sg's first two polyclinic weeks of 2012; NEA's first three hours of April 2014)
  and AERONET's counts of available days per site and season (no values).

**Partly blind** because of these: Q1-1 to Q1-3 (fire detections and Singapore's unhealthy days are seen for each
season), Q3-1 (Kemenkes's comparisons with 2025 in words), Q4-2 (Sheldon and Sankaran covered the same series to
mid-2016, including 2015), and Q8-1 (part of the order register and the dated readings). Q6-2 leaves out CAMS EAC4 at
Palangka Raya in 2019, which is published. Q7-1 to Q7-3 test our pipeline against published targets by design. The
rest are blind.

### 2.1 Fixed definitions (proposed)

- **Season window:** 1 July to 31 October every year. 1 July to 30 November is reported for past seasons only.
- **Day:** the regency's local calendar day. A monitor's daily mean needs at least 18 valid hours (the 75% rule of the
  air-index regulation).
- **Regency smoke:** the population-weighted daily mean PM2.5 of a product over the regency's cells, weighted by
  WorldPop people of the matching year. Lake polygons are dropped.
- **Quiet years:** the five years in 2003–2025 with the fewest July–October MODIS fire detections in the case's box
  (94.5–141.5°E, 11.5°S–7.5°N), excluding 2020 (COVID), chosen from fire counts before any PM2.5 is read. For 1997 in MERRA-2: the five lowest years in
  1990–2002 by MERRA-2's own fire input.
- **Smoke excess:** the day's PM2.5 minus the same product's median for the same calendar day (±7 days) in the quiet years.
- **Smoke-driven day above a threshold:** PM2.5 above it while the quiet-year median for that day is at or below it.
- **Thresholds:** 55 µg/m³ (Indonesia's 24-hour standard) and 15 µg/m³ (WHO's 2021 guideline) decide. 250.4 µg/m³
  (the top of "Sangat Tidak Sehat") is reported.
- **Smoke provinces:** Kemenkes's seven (Riau, Jambi, South Sumatra, West, Central, South and East Kalimantan), plus
  South Papua for exposure.
- **Eligible product for two seasons:** it covers both, passes gate G-2 in both, and no unresolved version seam (G-3)
  lies between them.

### 2.2 Gates (a failure removes the product, season or province, and is reported)

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| G-1 (exp. G-1) | Ground completeness | NEA: at least 80% of window days meet the 18-hour rule. AERONET: at least 30 daily values per site and season | Below this, the pattern of missing days can decide a result |
| G-2 (exp. G-2) | Each product follows Singapore at all | Spearman ρ between the product's daily PM2.5 over Singapore and NEA's five-region mean ≥ 0.4 over the window, per season | Published daily skill is 0.47–0.73. Undecidable if G-1 fails for that season |
| G-3 (exp. S-5) | Version seams | CAMS: the 2026 ratio of CAMS smoke excess to MERRA-2 smoke excess (box total) lies inside the range of 2015, 2019 and 2023, or CAMS is not used to compare 2026. GEOS-CF: over the v1–v2 overlap, regency daily PM2.5 agrees within ±15% on average with ρ ≥ 0.9, or GEOS-CF's 2026 stands alone | CAMS changed fires and cycle; GEOS-CF changed version. Undecidable if the overlap has fewer than 10 regency-days with excess above 15 µg/m³ |
| G-4 (exp. G-3) | Population | WorldPop's 2026 regency totals within ±10% of BPS's in at least 90% of regencies; otherwise WorldPop is rescaled to BPS totals, and the page says so | WorldPop is a model; BPS is the official count |
| G-5 (hc. G-2) | SKDR extraction | Each report's province values add up to its printed national total within 1%; a report that fails is re-read or dropped. Weeks are always data weeks, never report labels | Some charts are images; a misread would look like a smoke effect |
| G-6 (hc. G-3) | A baseline exists | A province enters Q3-1 only if the same data weeks of 2025 exist in SKDR for at least 80% of the weeks, and the exposure series shows no smoke-driven day above 55 in those 2025 weeks | 2025 is the only earlier year with ISPA in SKDR |
| G-7 (prot. PT-G1) | School-order register | At least 80% of regencies with any order have start and end dates for at least 80% of their orders, and at least 10 regencies qualify | Q8-1 needs closed intervals. Open-ended orders, per-school decisions, madrasah orders and conflicting dates count against it |

### 2.3 Questions 1 and 2

The measure is **smoke-driven person-days above 55 µg/m³** (2.1), per regency, province and country, in every eligible
product. Plain person-days above 55 and 15 are shown beside it.

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| Q1-1 (exp. C-1) | 2026 against 2015 | "2026 was worse" if every eligible product gives a ratio above 1.10; "milder" if every one gives below 0.90; otherwise "the products disagree", with the range shown. Run nationally and for the smoke provinces | No single product is consistent across 2015–2026, and published studies had to scale fire emissions by 1.36–3.00; only a direction every product shares is a finding. Undecidable with fewer than two eligible products |
| Q1-2 (exp. C-2) | 2026 against 2019 | as Q1-1 | as Q1-1 |
| Q1-3 (exp. C-3) | 2026 against 2023 | as Q1-1 | as Q1-1 |
| Q2-1 (exp. W-1) | Name the most exposed regencies only if the list is stable | The top 10 regencies by 2026 smoke-driven person-days share at least 7 of 10 between any two eligible products; otherwise the page names provinces only | Product cells (28–80 km) are as big as many regencies. Undecidable with fewer than two eligible products |
| Q2-2 (exp. W-2) | Are small children over-represented among the exposed? | Under-fives' share of person-days above 55 against their share of the population of the regencies included: "over-represented" only if the gap is at least 1 percentage point in every eligible product; otherwise "in proportion" | Compares exposure with population, never health counts with population. 1 point is a large gap for a small age group |

Measures with no mark:
- **M-2:** under-five and over-65 person-days, 2015, 2019, 2023 and 2026.
- **M-3:** smoke excess in µg/m³ × days by regency and season (questions 4 and 7 use it).
- **M-4, reach:** provinces and regencies with at least five smoke-driven days above 55; the farthest regency from a fire
  cluster with such a day.
- **M-5, across borders:** Singapore's measured days above 55, 37.5 and 15 for each season (partly seen); Malaysia and
  Brunei from models only, labelled as models.
- **M-7, 1997:** MERRA-2 person-days above 55 and 15, labelled "model, monthly fire totals, no satellite aerosol over
  land", beside the published 1997 figures; no age groups.
- **M-8:** airport visibility under 2 km at 13:00 with no rain, at six fire-belt airports, July–October of 1997, 2015,
  2019 and 2023 (no 2026 files were found).

### 2.4 Questions 3 and 4

Kemenkes's releases are shown as separate dated points, each with its own window and regency count. A line joins
releases only where both state the same start date and regency count. The headline sentence is: "333,470 ISPA cases
recorded in 68 regencies of seven provinces from 18 August to 21 October 2026 (Kemenkes, via BNPB, 22 October)".

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| Q3-1 (hc. C-1) | Extra ISPA in smoke weeks | For each smoke province that clears G-6: observed = SKDR ISPA in the 2026 smoke weeks (from the exposure series); expected = the same data weeks of 2025 × R, where R is the province's 2026 count over its 2025 count in data weeks 17–26 (before the season); excess = observed − expected, shown with R and with R = 1. The same is run on every placebo province (no smoke weeks in 2026; provinces hit by the 2026 Anak Krakatau ash and East Nusa Tenggara for its earthquake excluded). "The smoke weeks carried extra ISPA" if, in at least 4 of the 7 smoke provinces, observed ÷ expected lies above the 95th percentile of the placebo provinces' ratios | Placebo provinces absorb what hits everyone at once: reporting growth, influenza A, holidays. A majority of provinces guards against one province's quirk. Fails with fewer than 4. Undecidable if fewer than 4 provinces clear G-6, fewer than 10 placebo provinces exist, or a report bracketing the window is missing in either year. A province with smoke in weeks 17–26 of 2026 is run with R = 1 only |
| Q3-2 (hc. C-2) | Control illnesses | Q3-1 run unchanged on acute diarrhoea and on animal bites. A control is quiet if its ratio stays inside the placebo 95th percentile in at least 5 of the 7 provinces. If a control rises in 4 or more smoke provinces, Q3-1's claim becomes "recorded ISPA rose; the cause cannot be separated from more reporting" | Animal bites are reported by the same units and have no link to air. Diarrhoea is imperfect: the drought can raise it, and Kemenkes counted it as a fire-season illness |
| Q3-3 (harm D3-1) | Is the extra what the literature predicts? | Predicted extra = the sum over smoke weeks of 2025's ISPA × (exp(β × weekly smoke excess) − 1), with β at 4.1% per 10 µg/m³ (biomass-burning smoke, respiratory admissions and emergency visits). Measured ÷ predicted between 0.5 and 2: "about what the literature predicts"; above 2: "more than predicted"; below 0.5: "less". The 0.9% and 30% coefficients are shown as the band | Published coefficients run from under 1% to 30%; a factor of 2 keeps the statement informative. Undecidable if Q3-1 is |
| Q4-1 (hc. C-3; harm D4-1) | How fast ISPA follows smoke | Weekly excess by province against weekly smoke excess at lags of 0, 1, 2 and 3 weeks. "Clinics fill within a week" if the largest positive correlation is at lag 0 or 1 and its 95% block-bootstrap interval excludes 0. Fails if the largest is at lag 2–3 or none is positive | Published effects arrive within about two days (Singapore, 2026) and five days (Central Kalimantan); at weekly resolution both fall in the same or the next week. Late reports smear effects toward longer lags; the spec states this. Undecidable with fewer than 8 province-weeks above 55 |
| Q4-2 (hc. C-4; harm D4-2) | The Singapore clean test | Haze weeks: epi weeks with at least one day of 24-hour PSI above 100 in any region (NEA's record from April 2014). Expected attendances from the same epi weeks of years without haze in them (2020–2022 left out), adjusted for working days, the polyclinic network's growth and weekly influenza positivity. Passes if the excess in upper respiratory infections, pooled over 2015, 2019, 2023 and 2026, is positive with a 95% interval above 0 and exceeds the diarrhoea excess (interval of the difference above 0), while chickenpox shows no rise (interval includes 0). 2026 ends with the epi week ending Saturday 10 October; later weeks are reported separately | The same series moved with the fires in 2010–2016; diarrhoea and chickenpox guard against anything that moves all attendances. Fails if the URTI interval includes 0 or a control moves as much. Undecidable for 2026 alone if influenza positivity cannot be read for its haze weeks |

Measures and rules with no mark:
- The earlier seasons' totals are shown with their own windows and never compared as numbers.
- Kemenkes's daily figures are quoted with dates, never chained into a total. That includes the minister's "about
  3,000, down from 15,000" of 22 October, which matches no published daily count.
- Conjunctivitis in Singapore is shown beside the test as the eye-irritation outcome.
- A regression of weekly attendances on weekly PM2.5 (2014–2026) is reported as a sensitivity.
- Malaysia's weekly sentinel figures are quoted as statements, with dates.

### 2.5 Question 5

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| Q5-1 (harm C5-1; hc. C-5) | Children's extra ISPA against everyone's | (Extra ISPA per 1,000 under-fives) ÷ (extra ISPA per 1,000 people of all ages), same regencies and weeks, extra measured as in Q3-1. "Children hit harder" if the ratio's 95% interval lies above 1; "not harder" if at or below 1; otherwise "unclear" | Under-fives always carry much of ordinary ISPA, so only the excess speaks to the smoke. Undecidable without age-split counts for both 2026 and 2025, which only Kemenkes holds (decision 7) |
| Q5-2 (hc. C-5) | Yearly under-five pneumonia, smoke years | Under-five pneumonia found (counts, not coverage) by province from Kemenkes's yearly health profiles: in each smoke year (2015, 2019, 2023), the smoke provinces' count against the nearest earlier quiet year, set against the same ratio in all other provinces. Passes if the smoke provinces' ratio is above the 90th percentile of the other provinces' ratios in at least 2 of the 3 years | Yearly case-finding counts are programme-driven and noisy, so only a large effect would show; 2 of 3 years avoids a one-off. Undecidable if an edition lacks the provincial table (the 2014 edition is needed for 2015) or 2022 is still COVID-affected |

Rules: every 1997 number traces to a quote, with the authors' verbs ("linked to", "associated with"). The under-five
share of Kemenkes's count is never set against the under-five share of the population.

### 2.6 Question 6

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| Q6-1 (exp. S-1) | Models follow day-to-day smoke at the clean site | Per product and season: Spearman ρ between daily product PM2.5 at Singapore and NEA. "Follows the smoke" if ρ ≥ 0.6; "does not" if ρ < 0.4; otherwise "partly" | 0.6 sits inside the range tuned research models reached (0.47–0.73). Undecidable if G-1 fails, or NEA has fewer than 10 days above 37.5 µg/m³ that season |
| Q6-2 (exp. S-2) | Models read the bad days right, near and far | On smoke days (NEA daily mean above 37.5 µg/m³ at Singapore; city-wide sensor mean above 100 µg/m³ at Palangka Raya in 2019), the median of model ÷ ground with a 7-day block bootstrap. "Reads low" if the upper 95% bound is below 0.8; "reads high" if the lower bound is above 1.25; otherwise "within about a quarter". Run for MERRA-2, GEOS-CF v1 and the CAMS forecasts; CAMS EAC4 at Palangka Raya 2019 is quoted, not tested | The published disagreements are of this size. Undecidable with fewer than 10 smoke days. At Palangka Raya, run with and without days when any sensor read above 500 (saturation); if the verdicts differ, undecidable |
| Q6-3 (exp. S-3) | Carbon monoxide from space tracks the smoke people breathe | TROPOMI CO column anomaly (quality ≥ 0.5, within 50 km) against ground daily PM2.5: Singapore 2019, 2023, 2026; Palangka Raya 2019. ρ ≥ 0.5 passes; below 0.3 fails; otherwise partial | CO lives for weeks and measures the column, not nose height. The fire case set the same 0.5 bar for its trajectory model at Singapore. Undecidable with fewer than 30 days with a valid overpass |
| Q6-4 (exp. S-4) | Satellites go blind on the worst days | For VIIRS Deep Blue (and MAIAC if added): the share of smoke days with no valid AOD within 25 km at overpass is at least 1.5 times the share on other days, with the 95% interval of the difference above 0. At the AERONET sites, smoke days are those with daily AOD (500 nm) above 2 | MODIS's own team documented this in 2015. Undecidable with fewer than 15 smoke days with an overpass. AERONET's own missing smoke days are reported too, since it also screens the thickest smoke |
| Q6-5 (harm S7-6; new) | A correction made far from the fires holds near them | Only for a product that Q6-2 finds reading low or high at Singapore: one multiplicative factor fitted on Singapore's smoke days, applied unchanged at Palangka Raya in 2019. Passes if the corrected median model ÷ ground on Palangka Raya's smoke days lies between 0.7 and 1.3 | Uncorrected fields were 35% high to 66% low in fire areas; the death estimate needs to know whether a correction travels. Fails: the death range takes the uncorrected and corrected fields as its two ends. Undecidable as Q6-2 |

Measures with no mark: M-6, the share of window days with no valid aerosol retrieval near Singapore, Palangkaraya, Jambi
and Pontianak, per product.

### 2.7 Question 7

**Rules fixed first.**
- **Two numbers, never added.** (A) "Deaths within days" from short-term exposure. (B) "Deaths over the following
  years" from the season's addition to the 2026 calendar-year mean. Long-term functions already contain the short-term
  deaths.
- **One exposure.** The same products, fire share and population as questions 1 and 2. The central cell uses the
  product that best follows the smoke at Singapore in 2026 (Q6-1), corrected only if Q6-5 holds.
- **For (B), the season is spread over 365 days,** as Crippa and Kiely did: never the season mean.
- **For (A):** daily smoke excess as a 3-day mean (lag 0–2), capped at 200 µg/m³, times daily baseline deaths.
- **Words:** "estimated", with the range on the page. (B) says "over the following years", not "in 2026". Indonesia
  only.
- **The range is a named grid:** {functions} × {product} × {correction: none or Q6-5's} × {baseline: WHO GHE or UN WPP}.
  The page shows the central cell and the lowest and highest cells, each with its recipe in plain words.

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| Q7-1 (harm R7-1) | Our short-term pipeline reproduces Crippa 2015 | Crippa's coefficient (0.00104 per µg/m³), September–October 2015, Indonesia, Malaysia and Singapore, on CAMS EAC4 with our fire share: inside 6,153–17,270 | Same function, window and area; landing inside their interval shows the field and arithmetic are not off by a factor. Fails: report the factor and widen our range by it |
| Q7-2 (harm R7-2) | Our long-term pipeline reproduces Kiely 2015 | GEMM on 2015, Kiely's area and months: inside 34,672–53,948 | Tests the annual-mean conversion and the subtraction method. Undecidable if Kiely's domain cannot be matched; then ours for Indonesia is shown beside theirs with no verdict |
| Q7-3 (harm R7-3) | Our August 2026 against CREA's | Our short-term August 2026 number with CREA's coefficients: within a factor of 2 of 1,700 | CREA found its own uncorrected field about half the measured values. Fails: the fields disagree; both are shown |
| Q7-4 (harm S7-4) | Baseline sanity | Our summed baseline deaths in the study regencies within ±15% of BPS's provincial crude death rate × population | Two respected baselines for Indonesia differ by about this much. Undecidable for provinces with no BPS rate |
| Q7-5 (harm S7-5) | How far the estimate leans beyond the studies | The share of (B) deaths arising where the annual mean exceeds 50 µg/m³, and of (A) deaths on days above 200 µg/m³: at most 25% | Palangka Raya's air is beyond most cohorts. Above 25%, the page says the estimate leans on concentrations beyond the studies |

Children's deaths, line (C): computed with both published functions, shown as a range with no centre (decision 10),
beside the published 1,100 and 28,900 a year and the Malaysian null result.

### 2.8 Question 8

| Id | What | Pass mark (proposed) | Reason; fails or undecidable when |
|---|---|---|---|
| Q8-1 (prot. PT-1) | Did school orders follow the rule's own trigger? | For each regency passing G-7, on school days from 28 August: (a) the share of days above the circular's all-pupil trigger (ISPU above 200, PM2.5 above 150.4 µg/m³) covered by a remote-learning or closure order for PAUD–SMP; (b) the share of order days at or below 55.4 µg/m³. Days within ±20% of a threshold are left out as undecidable. "Orders followed the rule's own trigger" if, pooled over qualifying regencies, (a) ≥ 2/3 and (b) ≤ 1/5 | A decision may run three days before re-evaluation, so a regency following the rule can be a day out of step on each turn; orders may lawfully rest on forecasts or visibility. Words: "matched", "partly matched", "not matched", "undecidable"; never "late" or "failed". Undecidable if G-7 fails, the smoke series is not trusted at regency level (no eligible 2026 product passing Q6-1), fewer than 10 regencies qualify, or more than 30% of school days are undecidable. Orders before 28 August are reported separately |

Measures with no mark:
- **PT-2, timing:** days from the first two consecutive days above ISPU 200 to the first order, and from the last such
  day to the order's end; medians and ranges.
- **PT-3, pupil-days:** school-age person-days above the trigger, with and without an order, from BPS's ages by regency.
- **PT-4:** whether Singapore's 24-hour PSI reached 300, the trigger at which MOE considers closing schools.
- **PT-5, indoor illustration:** days above 55 outdoors and the same days indoors under published settings (a closed
  house, from Palangka Raya 2019 and Bangkok and Chiang Mai; a HEPA cleaner), labelled "illustration".
- **PT-6, mask table:** worn filtration per mask type and wearer; a row needs two independent measurements or says
  "one study".
- **PT-7:** clean-air rooms and their users, by year, only where published (2019 Central Kalimantan: 198 rooms, 2,472
  users).
- **PT-8:** the dated response timeline beside each province's smoke onset.

Not done:
- testing ISPA against the outbreak (KLB) criteria, since ISPA is not on the 2010 regulation's list and the test would
  read as judging a decision (the requests and the rule's text are quoted instead);
- masks per exposed person, since the published mask counts have different scopes.

### 2.9 Where the tracks disagree, and the pick

1. **The measure for comparing seasons.** The exposure track compares plain person-days above 55. Java's cities pass
   55 on dry-season days without smoke, which would mix urban pollution into "national" totals. Pick: smoke-driven
   person-days decide (Q1-1 to Q1-3, Q2-1); plain person-days are shown beside them.
2. **The Singapore test.** The health-counts track scores excess in pre-declared haze weeks; the harm track proposes a
   regression on weekly PM2.5 with chickenpox and diarrhoea as negative controls. Pick: haze-week excess as the
   pass/fail (Q4-2), because the PSI record from April 2014 covers 2015, plus chickenpox from the harm track; the
   regression is reported as a sensitivity.
3. **The lag.** The health-counts track correlates weekly excess at lags 0–3; the harm track proposes a distributed lag.
   Pick: the correlation (Q4-1), worded "within a week", since weekly data cannot resolve days.
4. **Children.** Both tracks propose the same child-excess comparison. Pick: one check (Q5-1), undecidable without
   Kemenkes's age splits, plus the yearly pneumonia check on public data (Q5-2).
5. **The baseline year.** The exposure track picks quiet years by fire counts; SKDR has only 2025. Pick: exposure uses
   the fire-count rule; health counts use 2025 only in provinces where the exposure series shows its same weeks clean
   (G-6). The fire case's record shows 29,767 detections in 2025's window; the rule decides, not that figure.
6. **A correction for the death estimate.** The exposure track tests direction per product only; the harm track wants a
   correction fixed in advance. Pick: Q6-5, a factor fitted at Singapore and tested at Palangka Raya 2019. If it fails
   there, the death range takes the uncorrected and corrected fields as its ends.
7. **The 2026 field for deaths.** The harm track asks for one corrected field; the exposure track shows a range across
   products. Pick: the product becomes one dimension of the death grid; the central cell uses the best product at
   Singapore in 2026.
8. **The season window.** The harm track floats 1 June for short-term deaths. Pick: 1 July to 31 October for
   everything, so person-days and deaths agree.
9. **Malaysia.** The owner chose it as a clean test if open; it is not open (no health counts; national monthly air
   means). Pick: Singapore alone; Malaysia quoted.
10. **The air-index breakpoints.** The exposure track read the gazette's table images by eye; the protection track took
    BMKG's text. They agree (15.5, 55.4, 150.4, 250.4 µg/m³). Pick: the gazette, re-read at spec time.
11. **One figure not carried.** `exposure.md`'s summary gives GFED4's peat emission factor as "9.1"; its own quote shows
    9.1 Tg is Wooster's total emissions estimate. This plan says only that measured factors were about three times what
    inventories assume (LIT14).

Left open by the research and filled here:
- the 2026 data pull happens once, on or after 1 December, when MERRA-2 covers October (it runs about four weeks
  behind);
- Q6-5 and the placebo-province rule for Q3-1, which are written here.

## 3. Data, once (no schedule)

**Smoke (on the VM, streamed month by month; never more than about 5 GB on disk at once):**
- **CAMS global forecasts (analysis):** leads 0–11 of both daily runs, 0.4°, for 2015, 2019, 2023, 2026 and the quiet
  years, about 3 GB. Through the Atmosphere Data Store, about 36 monthly requests. No job was submitted during research.
- **CAMS EAC4:** 2003–2025, July–October, about 0.8 GB, about 23 yearly requests. It covers Papua, which the fire case's
  EAC4 parts did not.
- **GEOS-CF v1 and v2:** 2018–2026, from NASA's anonymous S3 zarr stores, about 6–10 GB read.
- **MERRA-2:** surface aerosol species, 1997, 2015, 2019, 2023, 2026 and about ten quiet years, through Earthdata's
  cloud OPeNDAP (the old on-premises server returned 410 Gone), about 3 GB.
- **TROPOMI carbon monoxide:** windows of the anonymous `meeo-s5p` cloud-optimised files, 2019, 2023, 2026 and three
  quiet years, about 4–7 GB.
- **OMI UV aerosol index:** 2005–2026, about 1.6 GB.
- **VIIRS Deep Blue aerosol:** the daily 1° product everywhere, swath data near the receptors, about 2–6.6 GB.
- **TOMS aerosol index (1996–2000)** and **NOAA airport visibility (GSOD/ISD)** for 1997.

**Ground:**
- NEA's historical 1-hour PM2.5 (1 April 2014 to 30 September 2026, one file) and 24-hour PSI; October 2026 through the
  v1 API, one call a day.
- AERONET daily values at Palangkaraya, Jambi, Pontianak and Singapore (public domain; the site PIs are to be told).
- The 2019 Palangka Raya sensor network (King's College London, 82 MB, CC BY 4.0).
- OpenAQ in Indonesia, reported only (low-cost and indoor sensors).

**People and places:**
- WorldPop R2025A 1 km age rasters for 2015, 2019, 2023 and 2026 (eight files a year, about 170 MB).
- GHSL 1995 and 2000 with BPS's 1995 SUPAS and 2000 census regency totals for 1997.
- BPS regency populations.
- The repo's regency boundaries (`cases/poverty-map/data/boundaries/adm2.parquet`, HDX COD-AB, CC BY-IGO), with lake
  polygons dropped and South Papua's four regencies joined by name.

**Health:**
- Kemenkes and BNPB releases: the 18 dated 2026 reports, plus those of 2015 and 2019. The old sehatnegeriku host no
  longer resolves, so the kemkes.go.id copies are cited.
- SKDR weekly reports (126 listed; about 60 needed), collected once on the VM with OCR for image charts.
- Kemenkes's yearly health profiles, 2014–2024 editions (under-five pneumonia by province).
- Riskesdas 2013 and 2018 and SKI 2023 reports, as context only.
- data.gov.sg's weekly polyclinic series, 2012–2022.
- The Communicable Diseases Agency's weekly bulletins, 2023–2026 (XLSX for 2024–2026, PDF otherwise).
- KKM's statements, quoted.

**Harm:**
- UN World Population Prospects 2024: deaths and population by single age (45–67 MB files; not the life tables, which
  exceed 100 MB).
- WHO Global Health Estimates 2023 (9.7 MB).
- BPS: crude death rate by province (var 2809), infant and under-five mortality (vars 2810, 2811, 2814), and regency
  tables in provincial domains.

**Protection:**
- The order register, built by hand from JDIH and education-office sites, InfoPublik, RRI, Kemendikdasmen and the press
  (not Antara).
- Singapore's NEA and MOE pages.
- BPS school-age population by regency.

**Not used:**
- GBD results (an account is needed); its papers and CREA's use of it are quoted instead.
- BPJS sample data, the family life survey (IFLS), DHS microdata and SKI 2023 microdata (each needs registration or an
  application; decision 11).
- The SKDR application and the health-crisis centre's dashboards (login).
- JAXA's Himawari aerosol (registration).
- IQAir and AQICN (their terms forbid reuse; quoted only as the news reported them).
- ASMC's and BMKG's pages by robot (their terms; read by hand); the ISPU portal's API.
- CREA's TAP field (licensed to CREA).
- Malaysia's APIMS (by request only).
- MAIAC tiles and the WashU satellite PM2.5, unless the owner adds them (decision 4).
- antaranews.com, never fetched.

**Terms the build keeps:**
- **Kemenkes, BNPB, SKDR and Kemendikdasmen:** no licence stated. Figures are cited with the full source and shown as
  derived results; whole documents are not republished. This is our reading of the copyright law for government works
  (UU 28/2014, articles 43(b) and 44(1), quoted in `protection.md`), not legal advice, as in the poverty plan's
  decision 8.
- **Singapore:** data.gov.sg under the Singapore Open Data Licence, with its attribution notice. The CDA bulletins
  (2023–2026) feed derived results only until the agency agrees in writing.
- **WHO GHE (CC BY-NC-SA 3.0 IGO):** only our computed estimates are published, never its tables. WHO is credited and
  its licence named; if share-alike is read as reaching our estimates, they carry that licence on the page.
- **Open licences, with attribution:**
  - UN WPP: CC BY 3.0 IGO;
  - CAMS: CC BY 4.0;
  - WorldPop: CC BY 4.0;
  - the Palangka Raya network: CC BY 4.0;
  - HDX boundaries: CC BY-IGO.
- **Public domain or open:**
  - NASA data;
  - NOAA visibility;
  - AERONET (public domain, with the acknowledgement its policy asks for and the note to site PIs);
  - Copernicus Sentinel data (free and open, with its attribution line).
- **BPS WebAPI:** every page built on it shows «Layanan ini menggunakan API Badan Pusat Statistik (BPS).», and the
  pipeline sends a user-agent that names openstudy.id honestly.

## 4. What the page shows

- **One main page, story first** (the energy and forest pattern):
  - its address is /smoke/ (working);
  - the article and the video follow;
  - it links both ways with /haze/;
  - it says "Built <date> · data July 2015 to October 2026", with 1997 marked as model and published studies.
- **Hero (my proposal, not from the research):** the 2026 season as smoke drifting over a dark map of Sumatra,
  Kalimantan and South Papua, day by day. Each city lights up as its air passes Indonesia's daily standard, and a counter
  of people under that air runs alongside. It ends on question 1's answer.
- **KPI strip:**
  - smoke-driven person-days above the standard, 2026, as a range across products;
  - under-fives living under that air;
  - Kemenkes's count, in its exact wording;
  - Singapore's clinic excess (if Q4-2 passes);
  - estimated deaths (A) and (B), as two ranges, never summed.
- **Chapters,** one per question, each opening with its answer:
  - question 3 shows Kemenkes's releases as dated points with their windows;
  - question 6 sets the products against the ground;
  - question 8 shows a calendar per regency, with no ranking.
- **"Your regency's smoke calendar":**
  - days above 55 and 15 in 2026, as the range across products;
  - its smoke-driven days;
  - its school orders, if in the register;
  - the nearest ground monitor, and whether its history is open.
- **The close:** the answer, its limits, and the hopeful fact from the case's own records.

## 5. Limits and risks

- **Counts are not causes.** The 333,470 includes ordinary ISPA. "Caused by the smoke" appears only inside quotes, with
  their dates.
- **More looking, more finding.** Health posts, free care, home visits and attention raise recorded ISPA with no change in
  illness. Q3-2's controls are there for this.
- **Selection on the outcome.** The 63 regencies were described as those where ISPA rose. Q3-1 uses whole provinces.
- **A young series.** ISPA has been in SKDR only since 2025, and reporting units grew in 2025 and 2026. R scales for
  this, and placebo provinces absorb what remains.
- **Season.** ISPA peaks in the rains; the smoke comes in the dry season. Comparing smoke weeks with the months around
  them would mix the two.
- **Care-seeking.** Singapore's total attendances fell in the June 2013 haze week, and rural hospital visits fell in
  Indonesia in 2015. Clinic counts measure who reaches care.
- **Influenza A** (H3N2) was flagged in 13 Indonesian provinces in September 2026 and coincided with Singapore's haze.
- **Instruments changed between seasons:** CAMS in 2025–26, GEOS-CF in 2025, TROPOMI's processors, MODIS's drift and
  its end in 2027. 1997 is a model on monthly fire totals.
- **Hourly readings against a daily standard.** BMKG's widely reported numbers (1,907 at 10:00 on 20 October; 2,512 at
  noon on 14 October) are single hours. "PM2.5 sebesar 423" in Jambi was an index value. ISPU values in the thousands are
  "above the scale", never averaged.
- **Grid cells against cities.** A 28–80 km cell spreads a city's peak over the peat around it, and the reverse.
- **WHO's 15 µg/m³ is passed without smoke** in big cities, so counts against 15 are smoke-driven days only.
- **No reference monitor history in the fire belt for 2026.** Near-fire checks rest on 2019 unless BMKG answers.
- **Deaths:**
  - short- and long-term deaths are never added, and a season mean never stands in for a year's;
  - long-term deaths fall over years;
  - risk functions come from far cleaner air (caps fixed in advance);
  - whether smoke is more toxic is a named choice;
  - baseline death rates are themselves modelled, since Indonesia has no complete death registration;
  - ozone is left out, so a PM2.5-only estimate is lower.
- **Children:** the published estimates are far apart, there is a null study in Malaysia, and one conference result
  (a 20% fall in birth weight) stays off the page without its full paper.
- **Different "ISPA"s.** Clinic diagnoses, survey recall of a month, Singapore's URTI (which includes influenza-like
  illness) and Malaysia's sentinel counts are never compared as levels.
- **Surveys overlapping smoke.** Riskesdas 2013 was fielded in May–June 2013, during the June 2013 haze; SKI 2023's
  fieldwork began in August 2023. SKI's near tripling of under-five ISPA prevalence since 2018 is not read as a smoke
  effect.
- **Scopes differ.** Mask totals (432,000; "about 5.3 million in total"; 1,210,230 from the centre), staff counts (314;
  321 more; 848 including regions) and "exposed" (3 million; 10,674,201) each have a different scope. They are quoted
  with dates, never added or compared.
- **The air index changed in 2020.** The 2015 school thresholds used the old PM10-based index. Compare them only as
  concentrations.
- **The school rule arrived mid-season.** Orders before 28 August followed local judgement and KLH's circular of
  21 August; nothing is measured against a rule not yet in force.
- **Unread regulations.** The texts of Permen LH 5/2026 (the reported 255/310/365 µg/m³ emergency ladder), SE Mendikbud
  8/2019 and Kemenkes's May 2026 circular were not obtained. Nothing rests on them until read.
- **Licences.** The CDA bulletins and WHO GHE carry conditions (section 3).
- **Names.** Several sources name a patient or a person who died. None is repeated.
- **Wording.** "Estimated", "linked to", never "killed". There is no medical advice in our voice: guidance is quoted
  from WHO, Kemenkes or Singapore's MOH, with dates. Responses are measured, never judged.

## 6. Compute and timeline

**VM: one session on or after 1 December 2026 (sizes from `exposure.md`):**
1. **Timing run:** one month of each product, then the plan is fixed.
2. **Pulls:**
   - about 20–27 GB downloaded, under 3 GB kept;
   - CAMS requests wait in the Atmosphere Data Store's queue, and jobs left uncollected expire, so they are collected
     promptly;
   - MERRA-2 takes about 1,850 day requests (1–3 hours); GEOS-CF minutes plus about 30 minutes of decompression;
     TROPOMI 30–60 minutes.
3. **SKDR:** about 60 PDFs (about 6 MB each) with OCR.
4. **Reduction:** regency × cell weights once per grid, then daily fields. This takes minutes; bootstraps are trivial.

About a day of wall-clock, longer if the queue is slow; almost all of it is downloads and queue waits. The VM had about 15–20 GB free in late October, enough
when raw files are deleted month by month. It runs after or between the trade, news and coast runs, and is on only while
computing. The owner hears when it starts, how long it took, and when it is idle.

**Laptop:** Kemenkes releases, the Singapore series, UN and WHO baselines, the order register, scoring and the page.

**Order** (rough working days):
1. Spec frozen (1–2).
2. The order register and the published-figure tables, built by hand while the season ends (2–3).
3. One pull of every 2026 source on or after 1 December; the VM session (about 1).
4. Questions 1–7 scored on the laptop (3–4).
5. Page and article (about 5), in December 2026. The video follows.
6. EAC4's 2026 year arrives around mid-2027; it is not waited for.

## 7. Decisions for the owner (defaults in brackets)

1. **The case and page:** [a new case with one main page, story first, at /smoke/ (working); titled "The smoke is back.
   How many people does it make sick?"; article, then video; linked both ways with /haze/].
   - Alternative: a new chapter of /haze/, which keeps one page but mixes two questions.
2. **The clean test:**
   - Singapore alone;
   - its 2026 window ends with the epi week ending Saturday 10 October, the last full week before the haze subsidy
     began on Monday 12 October; later weeks are reported with a flag;
   - Malaysia's figures quoted as statements, and Malaysia's and Brunei's air from models only, labelled.
   - Alternative: write to KKM and Malaysia's Department of Environment for the sentinel series and hourly air data,
     which is slow and not open.
3. **Seasons, window and quiet years:** [1 July to 31 October; 2026 compared with 2015, 2019 and 2023 inside each
   product; quiet years by the fire-count rule in 2.1, fixed before any PM2.5 is read; 1997 reported only (MERRA-2,
   airport visibility, published studies), with no pass mark].
   - Alternative: decide 1997 by the exposure track's two-part rule (MERRA-2 ratio above 1.10 and worse visibility at 4
     of 6 airports).
4. **Smoke products:** [MERRA-2, CAMS (EAC4 to 2025, forecasts for 2026) and GEOS-CF (2019–2026), each subject to the
   seam gate, shown as a range; VIIRS Deep Blue for the blind-spot check; the 2019 Palangka Raya network for the
   near-fire checks; no MAIAC tiles, no WashU satellite PM2.5].
   - Alternative: add MAIAC tiles near six receptors (about 15 GB more) or the WashU monthly product (downloaded by hand,
     ends in 2023).
5. **Thresholds and readings:** [55 and 15 decide, 15 counted as smoke-driven days only; 250.4 reported; the 2026
   emergency level (255) reported only after Permen LH 5/2026's text is read; single-hour readings shown as hours; index
   values never shown as µg/m³].
6. **Health baseline:** [SKDR weekly reports collected once on the VM; 2025 as the baseline year only where its same
   weeks were clean (G-6); Kemenkes's releases as dated points; the headline sentence in 2.4].
   - Alternative: score question 3 only after Kemenkes sends regency data (decision 7), which means waiting.
7. **Letters:** [none sent; drafts ready for the owner to send]:
   - **Kemenkes:**
     - the regency lists behind 63, 65 and 68;
     - the daily series with its definition and start date;
     - SKDR ISPA, pneumonia, influenza-like illness, diarrhoea and animal bites by regency and week for 2025–2026, with
       age splits;
     - the 2025 comparison it described on 23 October;
     - its situation reports.
   - **BMKG:** the hourly PM2.5 history of its fire-belt monitors, 2015–2026.
   - **KLH:** the station history behind ISPUnet, and the text of Permen LH 5/2026.
   - **Kemendikdasmen:** the daily learning-status reports schools file through Dapodik.
   - **The Communicable Diseases Agency, Singapore:** permission to republish the 2023–2026 bulletin figures.
   - **AERONET site PIs:** the note their policy asks for, sent before the page is published.

   Each dependent check stays "undecidable", or "derived results only", until answered.
8. **Licences and terms:** [as in section 3:
   - Kemenkes and other government figures cited with full source and shown as derived results, under our reading of
     the copyright law, as in the poverty plan;
   - CDA figures as derived results only;
   - only our own estimates published from WHO GHE, with its licence named;
   - ASMC and BMKG read by hand;
   - IQAir only as quoted in the news].
   - Alternative: write to Kemenkes's policy agency first about reuse, which means a wait.
9. **Deaths, the two numbers:**
   - Both are shown, never added, Indonesia only, as a named grid.
   - **(A), within days:** centre Chen 2021's wildfire-specific 1.019 per 10 µg/m³ (lag 0–2), the only coefficient
     measured on smoke itself; ends Orellano's all-source 1.0065 and Chen's upper bound 1.022.
   - **(B), over the following years:** centre GEMM with equal toxicity, as Kiely did, since no long-term smoke-specific
     function exists; ends WHO's linear 1.08 per 10 µg/m³ and 1% per µg/m³, both capped at an annual mean of 50.
   - **Baseline:** WHO GHE 2023 national rates by age, applied to regency populations and scaled by BPS's provincial
     crude death rates.
   - Alternatives: equal toxicity for (A) too, with Chen's coefficient as the high end; or UN WPP as the baseline.
10. **Children's deaths:** [line (C) computed with Mehta's ALRI function as Marlier used it (1.2% per µg/m³) and Xue's
    fire-specific function (2.31% per µg/m³), shown as a range with no centre, beside the published estimates and the
    Malaysian null result].
    - Alternative: no child line of our own; the published estimates only.
11. **Children's illness and surveys:** [Q5-1 runs only if Kemenkes sends age-split data; Q5-2 from the yearly health
    profiles; no SKI 2023 microdata, since it needs registration with BKPK].
    - Alternative: the owner registers for SKI 2023 microdata, so interview dates can be set against smoke (the health
      track's C-6).
12. **Protection and schools:**
    - Q8-1 runs as a check with its neutral claim and marks.
    - The register covers every province with an order (Sumatera Utara, Sumatera Barat, Sulawesi Tenggara and
      Kalimantan Utara included), for 2026 only.
    - Smoke days come from the central product.
    - The indoor illustration is shown, labelled.
    - The KLB question is not tested.
    - Alternatives: Q8-1 descriptive only (shares and calendars, no pooled claim); add 2019 and 2023 registers.
13. **The VM and timing:**
    - Freeze the spec now.
    - Pull every 2026 source once, on or after 1 December, in one VM session of about a day: about 20–27 GB down,
      under 3 GB kept, SKDR with OCR included, on only while computing.
    - The page follows in December.
    - Alternative: two sessions, past seasons now and 2026 in December, which costs a second start of the VM.
14. **Checks, seen items and wording:**
    - section 2's checks and marks, including Q3-3's central β of 4.1% per 10 µg/m³;
    - every seen item in section 2 named in the spec;
    - "ISPA cases recorded in smoke-affected areas"; "caused by the smoke" only in quotes; "estimated" and "linked to",
      never "killed";
    - no medical advice in our voice; responses measured, never judged; no names;
    - the hopeful fact picked after the checks from the case's own records, and the same in the video.
    - Alternative: other marks, set now.
