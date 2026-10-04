# Statistician's review

## 1. Verdict

**Major revision.** Worth funding, but Section 6 overstates what the records show; most fixes can run on data already downloaded. Team, budget and letters are absent by design and unscored.

- Relevance to the call: **5**. AI forecasting of a cross-border hazard by two member states.
- Novelty: **3**. Daily machine-learning fire forecasts exist (ECMWF's); open regional testing by kind of fire is new.
- Soundness: **3**. Honest checks, but three quiet test years, possibly test-fitted calibration, untested real-time inputs.
- Feasibility in 24 months: **3**. Six objectives, a second region from scratch, one trial season each.
- Impact for ASEAN: **4**. Large if adopted, but the daily list so far adds little over last week's fires.
- Clarity for non-specialists: **4**. Plain writing, but two different "riskiest 5%" lists sit side by side.

## 2. Strengths

1. Failures are published: 3 of 5 checks passed (stats.json), and Section 6 prints both failures.
2. Baselines are partly fair: last week's fires is calibrated, not 0/1 (risk_meta.json); Section 11 admits the index comparison favours the model; the index's 0.777 sits inside Mortelmans et al.'s 0.75–0.79 for nearly the same area (benchmark.json).
3. One-day Brier skill: 0.116 against past fire patterns, 0.071 against calibrated last week's fires (risk_meta.json).
4. A separate quiet list is justified: its riskiest tenth held 47% of quiet-square fires; past fire patterns, 36% (split_results.json).
5. Ranges appear to resample squares, not rows (auc_ci.json: 1.58–1.66 times wider than row-level DeLong).

## 3. Major concerns

**1. The headline beats the weakest rival; the daily gain is small.**
*Where:* Abstract, "the standard fire-weather index did so 78 times"; Section 7, "against 19% using past fire patterns".
*Why:* The index has no fire history, which carries 44% of the model's weight (risk_meta.json), so beating it shows fire history matters, not machine learning. The AUC pools every calendar day (2,142,680 rows = 1,955 squares × 1,096 days), so easy wet-season zeros raise it. On the daily top-5% list (split_results.json), last week's fires caught 24% of fires to the model's 28%, and 40% of continuing fires to its 41%; past fire patterns caught more spreading fires (12.3% vs 10.0%) and new fires (10.5% vs 6.3%). Precision: 0.20.
*Fix:* Add a logistic regression on the same main inputs (recent fires in and around the square, past fire patterns, the index); report within-day and fire-season AUC, precision–recall area, and precision, hit rate and false-alarm ratio at preset list sizes, with paired intervals.

**2. The test may leak, and the 95% ranges omit year-to-year variation.**
*Where:* Section 5.7, "leave-one-year-out and spatially blocked testing"; Section 6, "The 95% range of the difference is 9 to 10 points".
*Why:* The records describe only "3 blocked-by-season folds" (stats.json), no spatial test. Each test year is predicted partly from later years, including 2026. Land cover is ESA WorldCover, mapped for 2020–2021, where 2015 and 2019 burn scars can appear as grassland; grassland share is the 11th-largest feature (risk_meta.json). Resampling squares keeps the same three years, and no per-year scores exist.
*Fix:* Before submitting, rerun on 2012–2026 (stats.json lists weather for every year; the index shows "done": 15): train on earlier years only, leave gaps around held-out years, use land cover predating each test year or none, and report per-year scores, resampling by year.

**3. Calibration may be fitted on test data, and is shown only for quiet years.**
*Where:* Section 6, "Can its percentages be trusted? Yes, closely."
*Why:* Training keeps 6% of no-fire rows (risk_meta.json); with 280,248 fire rows in 4,748,695 (stats.json), training is about half fires, so raw outputs must be rescaled. Last week's fires was calibrated "on the same held-out season as the model", suggesting the model was too. Test years had 3.8% fire; 2015 had 10.2% and 2019 6.9%, with no calibration shown. Continuing squares were given 12.4%; 14.5% burned (split_results.json).
*Fix:* Calibrate on earlier seasons only; publish calibration per year (including 2015 and 2019) and per kind of fire, splitting the top group (10.7% to 92%).

**4. The real-time version is untested until the trial season.**
*Where:* Section 5.4, "its accuracy will be measured again on that data during the trial season".
*Why:* Every score uses ERA5 weather for the forecast day; real-time inputs never appeared in training (stats.json path_note). Three days ahead, actual weather added 2.2 AUC points (foresight_gap_auc), so input quality matters. operational.json says data are "loaded a whole season at a time", and a loading fault once lost three years unnoticed. A skill drop found in June 2027 wastes the first trial.
*Fix:* In April–May 2027, re-run past seasons with today's fires plus six-day-old weather (a floor) and with archived real-time analyses bias-corrected to ERA5; in the trial, score both on the same days.

**5. The targets are weak, one is already met, and go/stop rests on one season.**
*Where:* Section 5.7, "must beat past fire patterns on ranking among quiet places"; Section 9, "checkpoint in June 2028".
*Why:* The first-fire target repeats a result already in hand (83 against 76). Over two million square-days, "above zero" passes trivial gains. A quiet season may have too few fires to decide, and yearly retraining replaces the model that passed.
*Fix:* Set minimum useful margins on daily-list measures against last week's fires and past fire patterns; add a power calculation, a quiet-season rule and a frozen model.

**6. The Mekong, smoke and peat targets do not answer their questions.**
*Where:* RQ3; RQ5; Section 5.7, "a rank correlation of at least 0.5"; Section 9, "checked from their first season in 2028".
*Why:* Mekong burning follows the farm calendar, so past fire patterns will be hard to beat and absolute scores will flatter. RQ5 asks for a comparison, but its target is an absolute correlation (Singapore passed at 0.525, stats.json). Southern ASEAN's 2028 season starts after the June checkpoint.
*Fix:* Run the Southern model unchanged on Mekong archives first; set Mekong targets as margins over past fire patterns; score smoke as yes/no warnings against a detected-fires-only version; correlate peat with water levels within sites over time.

## 4. Minor points

1. "one, two and three days ahead" (5.3): the records test 1, 3 and 7 days only; operational.json scopes the verdict to "next-day ignition risk".
2. At seven days the riskiest group was given 27.6%; 17.9% burned; Brier skill 0.013 (risk_meta.json). Caveat "seven days ahead, 82".
3. The records show S-NPP VIIRS only, and real-time fire data lack the false-alarm `type` field (stats.json); Section 10's "No effect" is too confident.
4. The Drought Code scores 0.759, below the index's 0.777 (benchmark.json), and rainfall dryness carries 3% of the weight; RQ4 needs a powered peat-only test.
5. Section 5.7 omits scoring per fire event and the "Warning time" Section 8 promises.

## 5. Questions for the applicants

1. For each test year, which seasons was calibration fitted on? *Not answered.* Needs: the years, and calibration refitted on earlier seasons only.
2. What are the 2016, 2017 and 2018 scores separately? *Not answered.* Needs: per-year AUC, Brier skill and list catch for model and baselines.
3. How was "areas it did not learn from" tested? *Not answered.* Needs: block size, gaps, and whether the same days were in training.
4. Does the model beat a logistic regression with the same main inputs? *Not answered.* Needs: paired differences in within-day AUC, Brier skill and list precision.
5. How much skill remains with six-day-old weather or real-time analyses? *Partly (5.4, Section 10).* Needs: re-run figures before June 2027 and a rule if skill drops.
6. How likely is one trial season to pass if true skill equals today's estimate? *Not answered.* Needs: a power calculation and a minimum fire count.

## 6. Overstated or inconsistent

All other Section 6 figures I checked match the records.

- "last week's fires score 74": risk_meta.json gives 0.7462 (75), on a sample where the model scores 0.8754 (88).
- "against 78 for the index" matches auc_ci.json (0.7769); stats.json gives 0.7909, with the model at 0.8814.
- Same-day "83 in 100", unseen-area "87 in 100" and riskiest-1% "about half had no fire" appear in none of my files (their only 0.83 is the quiet-square AUC).
- "61% ... 12% ... 2%" is a pooled list; the daily list gives 41%, 10% and 6%. Section 11 repeats "2%".
- "strongest where fires are already burning or spreading": within-group AUC is 0.78 continuing, 0.77 spreading, 0.82 new.
- "little change at one to three days": three-day AUC rose 0.848 to 0.870.
- Section 7's "against 19% using past fire patterns" omits last week's fires at 24%.
- ERA5 arrives "about 5 days late" (5.2) or "about six days late" (5.4, 10).
- "rules set before any result is seen" versus a first-fire target set after its result.
