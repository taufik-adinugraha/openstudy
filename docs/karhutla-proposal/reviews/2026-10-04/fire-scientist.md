# Review: fire and peatland science

## 1. Verdict

**Major revision.**

- Relevance to the call: 5. AI haze forecasting fits the theme.
- Novelty: 3. Daily AI fire forecasts exist (ECMWF's PoF); open regional testing is new.
- Soundness: 2. Careful tests, but it mostly forecasts continuing fires; peat and smoke lack a method.
- Feasibility in 24 months: 3. The fire service is feasible; adding peat, smoke, the Mekong and two trials is not.
- Impact for ASEAN: 4. High if delivered, but 28 km squares fit few promised decisions.
- Clarity for non-specialists: 4. Plain, but "fire" and "first fire" are undefined.

## 2. Strengths

1. Targets set in advance; failures published (5.7, 6).
2. Whole years held out, crisis years never trained on, calibration shown, first fires scored separately.
3. Candid limitations (11).
4. A clear harm chain ties each forecast to a decision (4).
5. Free inputs and existing channels (ASEAN Fire Alert Tool, ASMC).

## 3. Major concerns

**M1. It mostly forecasts fires that continue, and the targets don't test what the AI adds.**
*Where:* 5.7: "must beat both the standard fire-weather index and last week's fires on ranking".
*Why:* Past fire carries 44% of the weight and weather 21% (risk_meta.json). The target omits the strongest baseline, past fire patterns (80; the index 78), and the first-fire target is already met (83 against 76). That baseline used only three seasons per test (risk.py), though VIIRS covers 2012–2026.
*Fix:* Set each season's targets as margins over a 15-year climatology plus recent nearby fires. Judge first fires by daily-list catch. Add human signals to RQ2: clearing alerts, new canals and roads, land status.

**M2. Unmeasured satellite blind spots bias both training and scoring.**
*Where:* 5.3: "Remove … low-confidence detections"; 11: "It only knows the fires that satellites see."
*Why:* Only S-NPP is used (fires_audit.json), with two passes a day, and the pipeline has no cloud or smoke mask. A square burning under haze scores "no fire", and a peat fire hidden for a week returns as a "first fire", Objective 2's target. Low confidence was the largest removal reason (142,988 of 362,308), yet weak is not false, and smouldering peat is weak.
*Fix:* Define the target. Mark unobserved square-days from cloud flags in full VIIRS files (FIRMS points omit them); score with and without them. Test keeping low-confidence detections on peat. Count missed fires against burned-area maps (Gaveau et al. 2021).

**M3. The peat map has no method, an easy pass mark and the wrong decision.**
*Where:* 5.5; 5.7: "rank correlation of at least 0.5"; 8: "Block drainage canals to re-wet the driest peat first".
*Why:* Satellites sense the top centimetres, which rewet after any shower; the water table controlling smouldering stays low for weeks, so the map can read "wet" over primed peat. Radar mostly sees forest canopy; L-band pixels (9–36 km) blur canal-side water levels. The seasonal cycle alone, or the free Drought Code, may reach 0.5. Canal blocks take weeks; a 1–3-day map cannot direct them.
*Fix:* Use a named method, such as PEAT-CLSM with satellite data (Apers et al. 2022; your [49]; Dadap et al. 2019). Score seasonal anomalies at held-out sites and how often water below 0.4 m is caught; require it to beat the Drought Code. Secure records early; search results describe the ministry's SiMATAG-0.4m as about 9,600 points (page would not load). Target patrols, not canals.

**M4. The smoke method failed, is unchanged, and was never checked against an atmospheric model.**
*Where:* 5.6; 6: "This check failed"; 5.7: "the mark the first version used for Singapore".
*Why:* The first version's notes say that check tests "the INTEGRATOR, not the physics"; the CAMS comparison is "unavailable" (stats.json), though CAMS forecasts for 2015, 2019 and 2025 are downloaded (cams_meta.json). By 48 hours, trajectories spread a median 139 km (review.json). A chance of detection gives the expected fires no smoke amount.
*Fix:* Name the transport model (HYSPLIT, or receptor methods: Kim et al. 2015; your [11]). Weight by fire radiative power with peat emission factors (Wooster et al. 2018). Score high-pollution days against "tomorrow like today" and CAMS.

**M5. Mekong transfer is assumed, not designed.**
*Where:* 5.1: "The burning season runs from January to May"; 8: "protect U Minh's peat, and warn Hanoi".
*Why:* Crop-residue, shifting-cultivation and dry-forest fires are small, brief, and timed by farmers and bans. In your [44], satellites found 5,600 tonnes of particles where field counts found 76,000: labels will be poor, and the farming calendar will dominate. Hanoi's straw smoke follows the June and October harvests. U Minh's peat spans a few 28 km squares.
*Fix:* Test transfer now: train on one island, test on another. Set Mekong targets against climatology plus recent fires. Use a finer grid for U Minh and the Delta, add June and October, and secure Thai and Lao data or narrow the area.

**M6. Ocean indices act as year labels, and the IOD index isn't available live.**
*Where:* 6: "ocean patterns such as El Niño about a tenth"; 5.2: "published every month"; 4 omits the IOD.
*Why:* Each model learned from three seasons and was calibrated on January–August 2026 (risk.py). Ocean indices carry 9% of the weight, rainfall and drought 3% (risk_meta.json). With three seasons, they mark the year, not how fire responds. The DMI "runs ~3 months behind … 2019 is unreadable without it" (indices_meta.json), so the 2019 score uses a value the live system lacks. 2013, 2014 and 2023 are missing, though 2014 nearly matched 2019 (286,745 against 304,129 detections; stats.json).
*Fix:* Retrain on 2012–2026 before submission; compute the DMI from daily sea temperatures; test the indices by omission. Test RQ6 over the MODIS years against Copernicus's seasonal fire-danger hindcasts (1981–2016), Field et al. 2016 and Shawki et al. 2017.

## 4. Minor points

1. Testing real-time weather "during the trial season" (5.4) is late; GEFSv12 hindcasts (2000–2019) are free on AWS (Guan et al. 2022).
2. Score BMKG's danger classes as issued, and the Drought Code on peat squares (scored region-wide only: 0.76, review.json).
3. Riau's February–March burning (2014) falls outside "June to October".
4. The record rests on S-NPP alone (launched 2011); "No effect" (10) understates this. Brunei seems to lack fire history before 2025 (config.py fetched only Indonesia, Malaysia and Singapore).
5. Use Indonesia's 1:50,000 peat map, not PEATGRIDS, which "publishes no accuracy figure".
6. Track fire events to separate new ignitions from spread (Andela et al. 2019). Cite de Groot et al. 2007, Field et al. 2009 and Gaveau et al. 2014.

## 5. Questions for the applicants

1. What exactly is forecast? *Not answered.* Must give satellites, confidence classes kept, day boundary, and handling of unobserved days.
2. What share of test square-days was hidden by cloud or smoke on every pass, and what are the clear-day scores? *Not answered; 11 names it.* Must give monthly shares, peat and other land.
3. What does LightGBM add over climatology and recent fires combined? *Not answered.* Must give AUC, Brier score and daily-list catch, by season and fire type.
4. Which products, method and water-level records will the peat map use? *Partly (5.5).* Must give products, sites and years secured, and a Drought Code comparison.
5. What change makes the smoke method pass? *Partly (5.6).* Must give the changes, and 2019 high-pollution-day scores against CAMS and persistence.
6. How do 2015 and 2019 scores change without ocean indices, or with a live DMI? *Not answered.* Must give per-year results.
7. Trained on Sumatra, how does it score on Borneo? *Not answered; 6 held out random 2° blocks in one regime (review.json).* Must give scores against climatology, and the resulting Mekong targets.
8. If 2027 is quiet (2016 had a seventh of 2015's detections; fires_audit.json), what sample must the checkpoint reach? *Not answered.* Must give a preset minimum and a fallback.

## 6. Overstated or inconsistent

- 6 and 11: "2% of isolated new fires" is from the riskiest 5% across all days; "each day caught 28%" is from daily lists (split_results.json). Daily, the model caught 6.3% of isolated new fires and 10.0% of spreading ones, against 10.5% and 12.3% for past fire patterns. That undercuts "a tested chance of fire before hotspots appear" (7).
- 11: "shows where conditions make fire likely"; 6: "Its strongest clue … is fire already seen".
- 5.7: "Two kinds of fire"; 6 reports three.
- 6: "9 to 10 points" resamples squares, not seasons (auc_ci.py); per season the gap ran 8 to 11 (review.json).
- 6: "seven days ahead, 82": Brier skill over climatology is then 0.01, and the riskiest group, given 28%, burned 18% (risk_meta.json).
- 5.4: "millions of past days and places". Each model learned from three seasons.
- 9: the peat map is "checked from [its] first season in 2028", but the June 2028 checkpoint precedes Sumatra's season.

*First-version files: demo-lab/cases/fire-haze/{data,pipeline}/ and demo-lab/docs/karhutla-new-fires/. Web: three searches; two pages would not load.*
