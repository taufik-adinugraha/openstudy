# Statistician's review: ASEAN Flood Early Warning and Prevention

**Verdict: major revision.** Testing in the open, against gauges and the global forecasts, is the right plan. But the go-or-stop checkpoint cannot be decided on what the proposal measures, and several comparisons as written would flatter the new system.

**My three most important points**

1. **Critical: one trial season cannot carry a pass-or-fail checkpoint.** Section 6.9 says "At the checkpoint (Section 9), each forecast and each agent passes or fails its targets." A season brings only a handful of floods per basin.
   - Four hits in five floods is an 80% hit rate, with a 95% interval of 28% to 99%.
   - To show the new model catches more floods than GloFAS at a gauge, it must catch at least six floods that GloFAS misses, with none the other way round.
   - The seasonal outlook is a single forecast per basin.

   **Fix:** decide go or stop on a few registered measures computed on held-out past years. Use each trial season to show that the system runs on time and that its real-time scores agree with its tested record.

2. **Major: the "targets set in advance" are not in the proposal, and the plan lets them be set late and tested many times.**
   - No forecast has a stated score, threshold, baseline, test or pass mark.
   - Targets are due "before any trial starts" (Section 9). That is after the past-year tests, which run from April to August 2027.
   - Hundreds of comparisons (gauge × lead time × warning level × benchmark) will produce chance wins. So will the rule "Where it does not beat the global forecasts at a gauge, the system uses theirs" (Section 6.5).

   **Fix:** register the protocol publicly before any test year is opened, name a few primary measures, lock the test years, correct for multiple tests, and choose the forecast for each gauge on different years from those used to report its score.

3. **Major: the comparisons and scores favour the new system.**
   - **Unequal footing.** A model trained on the agency's own gauge is compared with uncorrected global forecasts, often in different units (river level against river flow).
   - **Whole-record scores hide misses.** A whole-record efficiency score can look excellent while floods are missed. The Mekong River Commission's one-day forecasts scored a Nash–Sutcliffe efficiency above 0.99, yet caught 48% of crossings above flood level (Pagano, 2014).
   - **Flood maps.** These will be scored against radar maps that are not independent truth. The 87.3% quoted in Table 1 is the second-best of 12 checks, and each check compared the radar map with a reference drawn from the same radar images.
   - **Agent target.** The target that "at most one test answer in twenty" may contain an unsupported claim has no test size. On 20 questions, an assistant that makes unsupported claims twice as often as allowed still passes 39% of the time.

   **Fix:** correct the global forecasts with the same local data, compare in the same units, score against persistence and flood by flood, treat radar maps as uncertain, and state test sizes that bound error rates with 95% confidence.

---

## How I checked

*Role: forecast-verification statistician. Draft reviewed: `docs/flood-proposal/proposal.md` as of 6 October 2026. I did not score the deliberate choices (no team or budget, one-year first phase, English-only assistant, basins chosen at set-up) except where they change what can be measured.*

- I read the whole proposal.
- I checked the numbers in Sections 1, 2 and 6 against their sources wherever I could open them (the table at the end lists each check). Every figure in Section 1 that I could open matches its source. The main problems are context, not transcription.
- Two pages were blocked, and I did not try to get around either: asean.org returned a firewall "Access Denied" page, and one publisher page returned HTTP 403. Where I could not open a source, I say so, and I rely on the quotes recorded in the project's own research notes (`research/*.md`).
- All the interval and sample-size figures below are exact binomial calculations that I ran myself.

---

## A. The checkpoint and the trial seasons

### A1. Critical: pass or fail on one season per country

**Where**
- §6.9: "At the checkpoint (Section 9), each forecast and each agent passes or fails its targets."
- §9: "Each forecast and each agent must meet the targets set at the start."
- §9: "The outlook for each rainy season is issued before the season starts and scored when it ends."
- §11: "A single season may be unusually wet or dry, so its scores carry wide uncertainty."

**Why it is a problem**
- Hits, misses, false alarms and lead time depend on the number of floods, not the number of days.
  - One season gives a handful of floods per basin above the lowest warning level, and fewer above the highest.
  - Gauges in one basin see the same storms, and the seven lead times count the same floods again. So the real sample is the number of separate floods per basin.
- With few floods, rates are very imprecise (exact 95% intervals):

  | Floods caught | Rate | 95% interval |
  | --- | --- | --- |
  | 3 of 4 | 75% | 19% to 99% |
  | 4 of 5 | 80% | 28% to 99% |
  | 8 of 10 | 80% | 44% to 97% |
  | 16 of 20 | 80% | 56% to 94% |

- Comparing with GloFAS on the same floods (the exact McNemar test) uses only the floods where the two disagree.
  - With five such floods, all favouring the new model, the p-value is 0.06.
  - Six are needed to get below 0.05.
- The seasonal outlook is one forecast per basin per season. A three-category outlook is "right" one time in three by chance.
- The rule requires every forecast and every agent to pass.
  - Suppose there are 10 independent targets, each with an 80% chance of passing when the system really is good. A good system then passes all ten only 11% of the time; with 20 targets, 1% of the time.
  - So either good systems fail by chance, or the targets get set loosely enough to pass poor ones.
- Section 11 admits the uncertainty, but the checkpoint rule ignores it.

**Evidence:** my exact binomial calculations (Clopper–Pearson intervals and the exact sign test). I tried to find how many floods a central Viet Nam basin sees per season, but the one source I found was blocked (see the sources table), so I give ranges, not a count.

**Fix**
- Decide go or stop on primary measures computed on held-out past years (Section B), where several seasons supply enough floods.
- Use each trial season for what one season can measure precisely:
  - forecasts issued on time on, for example, at least 95% of about 120 trial days;
  - complete data feeds;
  - every release signed;
  - real-time scores inside the range the past-year tests predict, that is, no sign that skill drops in real time.
- Publish trial-season event scores with 95% intervals, not as pass marks.
- Replace "each forecast and each agent passes or fails" with a decision for each forecast link: go, go with conditions, or stop. State how often that rule would pass a system no better than locally corrected GloFAS, and how often it would stop one that is genuinely better.
- Suggested new §6.9: *"Before any test year is opened, we register the evaluation protocol publicly: the forecast points, the test years, the scores, the event definitions, the baselines and their versions, the statistical tests and the pass mark for each of a few primary measures. The go-or-stop decision rests on those measures, computed on held-out years. Each trial season then tests three things: that the system runs every day on time; that its real-time scores agree with its tested record; and how staff read and judge the alerts. Trial-season scores are published with 95% intervals; with few floods in one season, they are not pass marks on their own."*

### A2. Major: the schedule leaves Indonesia's season and outlook unscored at the checkpoint

**Where**
- §9: "Trial seasons: Viet Nam, September to December 2027; Indonesia, November 2027 to March 2028."
- §9: "The data feeds, and the rain, river-flow and flood forecasts, built and then tested on past years they did not learn from, against the global forecasts that already exist." (April to August 2027)
- §9: "The outlook for each rainy season is issued before the season starts and scored when it ends."

**Why it is a problem**
- The Indonesian trial ends in the checkpoint month, the same month as the final report.
- Gauge data need quality checks before they can be scored.
- Section 9 says Indonesia's season runs to "about" March, so in many places its end and total cannot be known by then.
- In central Viet Nam, the outlook must be issued before the rains start around September. That is right after the forecast models are due to be finished.

**Evidence:** the plan's own dates (§9, Figure 5).

**Fix**
- Score Indonesia up to a stated cut-off (for example, the end of February 2028) and say so.
- Report Indonesia's seasonal outlook after the checkpoint, as a secondary result.
- Freeze the Viet Nam outlook model by mid-July 2027.

---

## B. Targets, held-out years and multiple tests

### B1. Major: the targets are missing, may follow the results, and the held-out years get reused

**Where**
- Abstract: "Every forecast is tested in the open, against the agencies' own gauges and the global forecasts that already exist, with targets set in advance."
- §9: "Agreements with the agencies, the choice of pilot basins, and the targets that each forecast and each agent must meet, published before any trial starts."
- §5.1 (forecast and watch models, what they may never do): "Change without being tested again on the same held-out years"
- §12: "We do not know yet, and we will not claim a number before the trials: no version of this flood system has been built."

**Why it is a problem**
- No forecast target is given, not even its form: which score, threshold, lead times, baseline, test and pass mark.
- "Before any trial starts" means September 2027, but the past-year tests run from April to August 2027. Targets can therefore be set after seeing those results. For the most informative test, that is not "in advance".
- Testing again "on the same held-out years" after every change uses those years up. Each look nudges the model toward them, and they stop being held out.
- A funder cannot judge feasibility without the form of each target. Benchmarks from the literature exist: the Mekong River Commission's operational forecasts detected 48% of crossings above flood level one day ahead and 31% five days ahead (Pagano, 2014).

**Evidence:** the proposal's own timeline (§9). Pagano (2014), https://hess.copernicus.org/articles/18/2645/2014/: "the forecasts have a moderate probability of detection (48% at 1 day ahead, 31% at 5 days ahead) and false alarm rate (13% at 1 day ahead, 74% at 5 days ahead)."

**Fix**
- Put the form of each primary target in the proposal now (a draft is in "What would be defensible" below).
- By the end of May 2027, before any test year is opened, register the full protocol publicly with a timestamp (for example on OSF or Zenodo).
- Lock the test years:
  - someone outside the modelling team holds them;
  - a checksum of the file is published;
  - development uses separate validation years.
- After any change, retest on the validation years. Open the locked years once, for the final model. Log any second look as a deviation and report it.

### B2. Major: the held-out test can leak

**Where**
- §6.5: "is trained on the agencies' gauge records, with observed and forecast rain, soil moisture and basin features as inputs"
- §6.1: "at least ten years of daily river and rain gauge data that the agencies can share for the project;"

**Why it is a problem**
- **Shared storms.** If any gauge's data from a test year are used in training, the model has seen that year's storms. For example, training on gauge B while testing gauge A in the same year leaks the year, because gauges in one basin share their storms.
- **Information from the future.** The test overstates real-time skill if a test-year forecast uses data that would not have been available at the time, for example:
  - observed rain in place of the rain forecast that existed then;
  - gauge-adjusted satellite rain, which arrives months later (Table 1), in place of the real-time product.
- **Small samples.** Ten years split once may leave three test years, and so few floods.

**Evidence:** Table 1 states the delays of the gauge-adjusted product ("available hours to months later").

**Fix**
- Hold out whole years, for all gauges and all inputs.
- Rebuild each test-year forecast only from data as they were available at the time: archived rain forecasts (reforecasts), real-time satellite rain with its real delays, and soil moisture as known then.
- Use forward-chaining: train on years 1 to k and test on year k+1, for each of the last five or more years. This gives five or more out-of-sample seasons from a ten-year record and keeps time order.

### B3. Major: many comparisons, and choosing the winner on the test data

**Where**
- §6.5: "Where it does not beat the global forecasts at a gauge, the system uses theirs."
- §10: "Each forecast must beat them at the same gauges, on years it did not learn from, before it is used."
- §12: "How far ahead a forecast is still useful differs by river, so the trials measure the lead time at which each forecast still beats the alternatives, and that is what the system promises."

**Why it is a problem**
- **Chance wins.** An illustrative count: 2 basins × 4 gauges × 7 lead times × 3 warning levels × 2 global benchmarks gives 336 comparisons. At the usual 5% level, about 17 "wins" or "losses" would appear by chance alone.
- **The winner's curse.** Picking whichever forecast scored best at each gauge, and then reporting that best score, overstates future skill.
- **Lead time.** Promising the longest lead time that "still beats" the alternatives, tested day by day, picks the luckiest lead time.
- **Linked data.** Scores on neighbouring days and at neighbouring gauges move together. Counting "wins" overstates the evidence, and tests that treat days as independent give p-values that are too small.

**Evidence:** my calculation (expected false results = 0.05 × the number of tests). Wilks (2016), *Bulletin of the American Meteorological Society* 97, 2263–2273, https://doi.org/10.1175/BAMS-D-15-00267.1, shows how results across many places get overstated.

**Fix**
- **Primary measures.** Name one or two per forecast link per basin, for example skill at lead days 1 to 3 pooled over the basin's forecast points.
- **Secondary measures.** Treat everything else as secondary, with either:
  - a Holm correction, which keeps the chance of any false win at 5%; or
  - a Benjamini–Hochberg correction, which keeps the share of false wins at 5%.
- **Lead time.** Test day 1 first, then day 2, and so on, stopping at the first day that fails. This fixed-order testing needs no correction and gives an honest "useful up to N days".
- **Gauge choice.** Choose each gauge's forecast on validation years. Report the combined product's skill on the locked years or in the trial, never the best-of score.
- **Tests that allow for linked days:**
  - a paired block bootstrap that resamples whole floods or two-week blocks;
  - for one gauge's series, the Diebold–Mariano test with the Harvey–Leybourne–Newbold small-sample correction;
  - across many gauges, the Wilcoxon signed-rank test, as Nearing et al. (2024) used.
- Report each difference with its interval, not just a p-value.

---

## C. Baselines, scores and fair comparisons

### C1. Major: the comparison with GloFAS and Flood Hub is tilted, partly infeasible, and skips the most relevant baseline

**Where**
- §3: "RQ3. Does a machine-learning river-flow model beat the existing global forecasts in the pilot basins?"
- §6.5: "It is tested on years left out of its training, at each gauge, against GloFAS and Flood Hub at the same points, and against simply assuming that tomorrow's flow equals today's."
- §6.1: "catchments under about 10,000 km², where GloFAS is weakest [45];"
- Table 1: "GloFAS was calibrated with 250 gauges across all of Asia [94]"

**Why it is a problem**
- **Local data against none.** The new model learns from the agency's gauge; GloFAS and Flood Hub have never seen it. Beating an uncorrected global model mainly shows the value of local data (removing bias), not of the new model.
- **Different units.** Warning levels are usually water levels, while GloFAS and Flood Hub forecast flow. Rating curves are out of date in places (§2, §11). Scoring "above each agency's warning levels" needs all three systems in the same units.
- **Archives.** Testing on "years the model did not learn from" needs the global forecasts that were made for those years.
  - Google's published reforecasts cover 2014–2021.
  - Its GRRR archive's reforecasts cover 2016 to 2022 or 2023; descriptions differ.
  - The Flood Hub API "primarily provides real-time forecasts".

  So a Flood Hub comparison on past years is limited to those years and to older Google models. Google has since described a Version 2 model, and GloFAS is changing too: the project's own notes record a version 5 reanalysis released in July 2026. The benchmark tested on past years will not be the one running during the trial.
- **Ensemble size.** The continuous ranked probability score favours larger ensembles. Comparing systems with different numbers of members, or reforecasts with the live system, is unfair unless the "fair" version of the score is used (Ferro, 2014).
- **Basin choice.** Choosing basins where GloFAS is weakest and records are long makes a win likelier and less general. The results will not speak for the data-poor basins that Section 2 says need help most ("They are weaker where the region most needs them").
- **The missing baseline.** The agencies' own forecasts and warnings, which staff use today, are never scored. Section 5.1 says briefings show "how it compares with the official warnings", but Sections 6.5 and 6.9 do not score those warnings.

**Evidence**
- Nearing et al. (2024), full text via Europe PMC (https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10954541/fullTextXML): "Reanalysis (1984–2021) and reforecast (2014–2021) data produced by the AI model for this study, as well as corresponding GloFAS benchmark data, are available at 10.5281/zenodo.10397664".
- Flood Hub API FAQ (https://support.google.com/flood-hub/answer/16364606?hl=en): "The API primarily provides real-time forecasts", and "For historical data, you should refer to the publicly available datasets, such as the Inundation History dataset (1999-2020) and the Google Runoff Reanalysis & Reforecast dataset (GRRR) (1980-2023)."
- Google preprint titled "Extending Medium-Range Global Flood Forecasts: The Google Global Flood Forecasting Model Version 2" (https://egusphere.copernicus.org/preprints/2026/egusphere-2026-2283/). I saw only the title.
- `research/data.md`: "GloFAS released a v5 reanalysis in July 2026" and "v5: 1,314 gauges in Asia".
- Ferro (2014), *Quarterly Journal of the Royal Meteorological Society* 140, 1917–1923, https://doi.org/10.1002/qj.2270.

**Fix**
- Make the main rival GloFAS and Flood Hub *after the same local correction*: quantile mapping or a simple regression, trained on the same training years. Keep the uncorrected versions as secondary comparisons.
- Compare all systems in one unit. Map each system's forecast to the gauge's observed exceedance frequencies over the training years, so that "above warning level 1" means the same rarity for every system.
- Restrict benchmark comparisons to years that all archives cover, and name them.
- Record and freeze benchmark versions for the trial, and say that the past-year and trial benchmarks differ.
- Use the fair version of the score, on matched forecast start dates.
- Archive the agencies' official forecasts and warnings for the test years, where they exist, and for the trial. Score them on the same floods. This is the comparison an agency will ask for first.
- State in §6.1 and §11 that the results apply to basins chosen for long records and weak global skill.

### C2. Major: the river-flow scores can look excellent while floods are missed

**Where**
- §6.5: "It is scored on the whole flow record (the Kling–Gupta efficiency) and on floods: hits, misses and false alarms above each agency's warning levels, by lead time."

**Why it is a problem**
- **Seasons dominate.** Whole-record efficiency scores are driven by the seasonal cycle and a few peaks. The region's own example: the Mekong River Commission's forecasts score near-perfect efficiency while catching under half the flood crossings (evidence below).
- **No baseline built in.** The Kling–Gupta efficiency has no built-in "no skill" point: a forecast of the average flow scores −0.41 (Knoben et al., 2019). Its sampling error over a few years is large and driven by a few days (Clark et al., 2021).
- **Probabilities go unchecked.** It scores a single number, yet briefings state "how sure the forecast is". No score checks those probabilities.
- **Floods are undefined.** The proposal does not say:
  - whether a hit is counted per day or per flood;
  - how early or late a forecast crossing may be and still count;
  - what forecast probability counts as "forecast to exceed".

  Counting per day makes one long flood look like many hits.
- **Rare events.** Hit rate, false-alarm ratio and the critical success index all drift toward zero as events become rarer, so they cannot be compared across warning levels or basins.

**Evidence**
- Pagano (2014), https://hess.copernicus.org/articles/18/2645/2014/: "When measured by standard skill scores, the forecasts perform exceptionally well (e.g., 1 day-ahead Nash–Sutcliffe > 0.99) although much of this apparent skill is due to the strong seasonal cycle and the narrow natural range of variability at certain locations." The same forecasts had "a moderate probability of detection (48% at 1 day ahead, 31% at 5 days ahead)".
- Knoben et al. (2019), https://doi.org/10.5194/hess-23-4323-2019.
- Clark et al. (2021), https://doi.org/10.1029/2020WR029001.

**Fix**
- **Primary flow score:** skill against persistence, by lead time, for the wet season only, at named forecast points. Use the squared-error or ranked-probability skill score with persistence as the reference; this is the "coefficient of persistence" Pagano used.
- **Probabilities:** if the flow forecast is an ensemble, score it with the continuous ranked probability score and check its reliability.
- **Secondary:** report the three parts of the Kling–Gupta efficiency (correlation, bias ratio, variability ratio) separately, plus the peak-height error and peak-timing error for each flood.
- **Define a flood event now.** It is an independent crossing of the agency's level, with peaks at least a set number of days apart. A forecast issued L days ahead is a hit if it crosses the level within one day of the observed crossing.
- **Rare-event scores:** report hits, misses and false alarms together with:
  - the symmetric extremal dependence index (Ferro & Stephenson, 2011, https://doi.org/10.1175/WAF-D-10-05030.1), which does not collapse for rare events;
  - a relative economic value curve across alert thresholds (Richardson, 2000, https://doi.org/10.1002/qj.49712656313).
- Choose the alert threshold on validation years.

### C3. Major: flood maps are scored against radar maps that are not ground truth, and radar cannot time arrivals

**Where**
- §6.6: "The maps are checked against Sentinel-1 radar maps of past floods [51] and against reported impacts, by the critical success index (how much of the flooded area they caught, net of false alarms) and by the error in arrival time."
- §6.6: "Where radar cannot see, under forest and in towns, the check relies on reports, and the map says so."
- Table 1: "Accurate where it looks: a critical success index of 87.3% in northern Thailand in July 2025 [98]."
- Table 1: "in 2022 to 2024, with one satellite, it detected 73 of 104 test floods worldwide [51]"

**Why it is a problem**
- **The radar map has its own error.**
  - The source's 12 checks scored from 63.4% to 89.1%, with a median of about 76%, against a 70% target that two cases missed. Northern Thailand's 87.3% is the second-best.
  - Each check compared the radar map with a reference drawn from the same radar images, and excluded areas were not scored. So 87.3% measures agreement with a reference built from the same images, not accuracy against what happened on the ground.
- **Errors blur comparisons.** A flood forecast scored against a map that is itself wrong in places cannot score better than the map's own errors allow, and differences between forecasts get blurred.
- **Only seen floods count.**
  - In Asia, the service detected 14 of 20 test floods: 3 were missed and 3 had no image.
  - Its exclusion mask covers 71.1% of Asia's land, and towns by design.
  - Scores computed only on floods a satellite saw lean toward large, slow floods.
- **Easy cells inflate the score.** The critical success index rises when easy cells (permanent water, a floodplain that floods most years) are included, and it is not comparable across floods that cover different shares of the area (Stephens et al., 2014).
- **Radar cannot time arrivals.** Sentinel-1 sees each place every 6 to 12 days (Table 1), and a snapshot cannot say when water arrived. Arrival-time error needs gauges or timed reports, and the proposal does not say how they are matched.
- **Reports cannot give this score.** Reported impacts are points or districts, and "small events are often missing" (Table 1). They cannot produce a critical success index.
- **No baseline map is named.** Section 2 says GloFAS and Flood Hub forecast flood extent. A simple static map of past flooding at the forecast river level would also show whether the forecast adds anything.

**Evidence**
- GFM quality report [98] (https://doi.org/10.2760/9393706; PDF from op.europa.eu):
  - "the GFM product should have a thematic accuracy of at least 70%, computed based on the Critical Success Index (CSI)".
  - "the thematic accuracy of the GFM product must be assessed by regular off-line interpretations of the same Sentinel-1 images".
  - "All pixels included in the Exclusion Mask (see Table 2) were not considered."
  - Its Table 11 lists 12 cases from 63.4 to 89.1. Northern Thailand scores 87.3, with a commission error of 10.7% against a target below 5%.
  - Overall accuracy is between 98.5% and 99.7% in every case, including 99.5% for the 63.4% case.
- Asia detection figures (14 of 20 detected, 3 missed, 3 with no data) and the 71.1% exclusion are from Wagner et al. (2026), Tables 5 and 4, as quoted in `research/data.md` and `research/checkers/flood_extent.md`. I did not open the paper itself.
- Stephens, Schumann & Bates (2014), https://doi.org/10.1002/hyp.9979.

**Fix**
- Replace the Table 1 sentence with: *"In the service's 2025 quality check, agreement with reference maps drawn from the same radar images ranged from 63.4% to 89.1% (critical success index) across 12 floods; areas the service excludes, including towns, were not scored [98]. With one satellite in 2022–2024, it detected 14 of 20 test floods in Asia [51]."*
- Score inside a fixed floodplain mask, leaving out permanent and seasonal water and excluded pixels. Report what share of the floodplain could be scored.
- Compare the forecast extent at the time of the image, not the forecast maximum.
- Report hits, false alarms and misses separately, with intervals from resampling floods.
- Score named baseline maps the same way: GloFAS, Flood Hub and a static past-flood map at the forecast level.
- Measure arrival time only at gauges, and at reports with a recorded time, using a matching rule set in advance.
- In towns and forest, score village-level hits, misses and false alarms against post-flood surveys or agency records, and say these scores are not comparable with the radar scores.

### C4. Major: the seasonal outlook cannot be judged from one season, the past-season test is small, and the abstract overclaims

**Where**
- Abstract: "Machine-learning models forecast the rainy season weeks to months ahead, rain one to ten days ahead, river flow one to seven days ahead, and where and when floods will reach."
- §6.3: "The outlook is tested on past seasons, each held out in turn, against climatology and the agencies' own outlooks, and every outlook states how sure it is."
- §6.3: "Where a basin's season proves unpredictable, as wet-season totals in Indonesia may be [92], the system says so rather than issue a forecast."
- Table 1: "In Viet Nam, ECMWF forecasts of rainy-season onset correlated 0.60 to 0.99 with the observed dates up to 40 days ahead, and beat climatology up to about 28 to 35 days [90]."
- Table 1: "In Indonesia, onset dates were predictable from July sea temperatures [91]"

**Why it is a problem**
- **One season, one outlook.** The trial gives one outlook per basin.
- **Few past seasons.** The past-season test is short if onset is defined from the agencies' gauges, which need only "at least ten years" (§6.1). The correlation an outlook must reach to show any skill (one-sided 5% test):

  | Seasons | Correlation needed | 95% interval for a correlation of 0.60 |
  | --- | --- | --- |
  | 10 | 0.55 | −0.05 to 0.89 |
  | 20 | 0.38 | 0.21 to 0.82 |
  | 30 | 0.31 | 0.31 to 0.79 |

- **Hold-out pitfalls.**
  - Holding out one season at a time understates skill when skill is low (Barnston & van den Dool, 1993).
  - Choosing which sea-temperature index or month to use by looking at all seasons first inflates skill (DelSole & Shukla, 2009). The plan to "add sea temperatures" invites exactly that.
- **Choosing afterwards.** Deciding afterwards where "the season proves unpredictable", and scoring only the outlooks that were issued, inflates skill.
- **The cited skill is regional and short.** It applies to regions, not basins, and lasts about a month, not "months":
  - Viet Nam: five sub-regions and five definitions of onset; beat climatology to about 28–35 days; errors mostly bias.
  - Indonesia: skill about 0.80 for the average of many gauges, with "local-scale noise".
  - Mainland Southeast Asia: rain skill "limited to the first month".
- **A summary range, not a basin's skill.** The 0.60–0.99 range spans five onset definitions, five sub-regions and every lead time.

**Evidence**
- Pham-Thanh et al. (2022) abstract (https://api.crossref.org/works/10.1175/WAF-D-21-0144.1):
  - "with a high correlation ranging from 0.60 to 0.99 over all subregions at all lead times (up to 40 days) using five different RSOD definitions";
  - "the model outperforms the observed climatology in predicting the RSOD at subseasonal lead times (∼28–35 days)";
  - "the values of mean absolute error are approximately the same as the absolute values of the mean error".
- Moron et al. (2009) abstract (https://api.crossref.org/works/10.1175/2008JCLI2435.1):
  - "a spatially coherent large-scale component, together with local-scale noise";
  - "anomaly correlation of ∼0.80 for the spatial average of standardized rain gauges";
  - "there is much less predictability within the rainy season itself".
- Wanthanaporn et al. (2025) abstract (https://api.crossref.org/works/10.1175/jhm-d-25-0092.1): "The skills of precipitation and streamflow forecasting are limited to the first month".
- Barnston & van den Dool (1993), https://doi.org/10.1175/1520-0442(1993)006%3C0963:ADICVS%3E2.0.CO;2.
- DelSole & Shukla (2009), https://doi.org/10.1175/2008JCLI2414.1.

**Fix**
- **Abstract:** "forecast when the rainy season starts, up to about a month ahead where tests show skill, and say so when they cannot".
- **More seasons:** define onset with each agency's own rule, applied to a long gridded rainfall record checked against the agency's gauges, to get 20 or more seasons. Use ECMWF's 20-year reforecasts.
- **Validation:** leave out three seasons at a time, or forward-chain, with every choice of predictor made inside each fold.
- **Scores:**
  - the average onset error in days, against climatology's, with a paired bootstrap;
  - a skill score for early, normal and late outlooks, with an interval.
- **Issuing rule:** fix it now, for example "issue only where the lower 90% bound of past-season skill is above zero", and report the share of basins and seasons with no outlook.
- **Trial:** report the trial-season outlook as one outcome, not a pass mark.
- **Table 1:** replace the correlation range with "beat climatology up to about four to five weeks ahead in five sub-regions of Viet Nam [90]". Replace the Indonesia sentence with "the regional average onset date was predictable from July sea temperatures (correlation about 0.8, 1979–2005); single places less so [91]".

### C5. Minor: details of scoring the rain forecasts

**Where**
- §6.4: "It is scored against rain gauges with standard measures for probability forecasts (the continuous ranked probability score, and the Brier score for heavy-rain thresholds), against the raw forecasts and climatology."
- §3: "RQ2. Does combining weather forecasts with satellite rainfall improve rainfall forecasts for a basin?"

**Why it is a problem**
- Skill measured against a single year-round climatology is inflated by the seasons (Hamill & Juras, 2006).
- Basin rain estimated from a few gauges is itself uncertain. That error penalises sharp forecasts and can reorder the systems being compared.
- Heavy-rain days are few in a season, so the Brier score has a large sampling error.
- Comparing corrected with raw forecasts cannot show what satellite rain adds, because the correction itself does most of the work.
- ECMWF's machine-learning model has only a short record of past forecasts. It began running operationally in 2025, and the proposal says it has been open only since October 2025. So few seasons exist to train a correction and test it on held-out years. Please confirm the archive length.
- The ensembles differ in size (51 members for ECMWF and 31 for NOAA's GEFS, according to `research/data.md`), so the fair version of the score is needed.
- The main satellite-rain record (IMERG Final version 7) ended in September 2025 (Table 1). Training on one version and testing on another shifts the reference.

**Evidence:** Hamill & Juras (2006), https://doi.org/10.1256/qj.06.25; Bröcker & Smith (2007), https://doi.org/10.1175/WAF993.1; Table 1 and `research/data.md` for the ensemble sizes and the IMERG version.

**Fix**
- Use a day-of-year climatology from the training years (for example a 31-day window), for each basin.
- State how basin rain is computed from the gauges, and show how the scores change when allowance is made for observation error.
- Report the Brier skill score with bootstrap intervals, and reliability diagrams with consistency bars (Bröcker & Smith, 2007).
- Set the heavy-rain thresholds in advance, using the agencies' own categories.
- Answer RQ2 by removing one ingredient at a time: train the same correction model with and without satellite rain.
- For each input forecast, list the years available for training and for testing. If fewer than three seasons exist, call the results provisional.
- Use one IMERG version throughout, or a calibrated bridge between versions.

---

## D. The AI agents

### D1. Major: "at most one test answer in twenty" cannot be tested as written

**Where**
- §6.8: "Targets are set before testing: for example, no released figure may differ from the record, and at most one test answer in twenty may contain a claim its sources do not support."
- §5.3: "The assistant's answers are the one exception to the gateway."
- §5.4: "How often each agent states something its sources do not support is measured before use, after every change of model and each week in live use, and published."
- §5.4: "legal research tools built that way were still wrong 17% to 33% of the time [78]"

**Why it is a problem**
- **No test size and no interval.** Suppose "pass" means that at most 5% of test answers contain an unsupported claim:

  | Test questions | Chance an assistant with a true 10% rate passes | Chance an assistant with a true 5% rate fails |
  | --- | --- | --- |
  | 20 | 39% | 26% |
  | 40 | 22% | 32% |
  | 60 | 14% | 35% |
  | 100 | 6% | 38% |
  | 200 | 1% | 42% |

- **How many questions are needed.** Seeing 1 bad answer in 20 is consistent with a true rate as high as 22% (one-sided 95% bound). To show the true rate is below 5% with 95% confidence, the test needs:
  - 59 answers with none wrong;
  - 93 with one wrong;
  - 124 with two wrong;
  - or 153 with three wrong.
- **Refusing passes.** An assistant that answers "the record has no answer" to everything never makes an unsupported claim. A target for answering must sit beside the target for errors.
- **Who judges?** The proposal does not say who decides that "a claim its sources do not support" is present. If the auditor agents decide, the measured rate inherits their errors.
- **Undefined terms.** It does not say whether errors are counted per answer or per claim.
- **Different questions.** A test set written with staff may differ from the questions staff actually ask.
- **Weekly noise.** Weekly live rates based on a few dozen answers are mostly noise.
- **The one unchecked output.** This is the only output that reaches staff without a person's sign-off, possibly during a flood. The proposal's own evidence (legal tools wrong 17% to 33% of the time) implies that 5% needs a large improvement, and no pilot rate is given.
- **A software property.** "No released figure may differ from the record" can be met by construction, since figures are filled in by queries and checked by software. Test it as software, then audit a sample: no discrepancy in 300 audited figures bounds the true rate at 1% with 95% confidence (Hanley & Lippman-Hand, 1983).

**Evidence:** my exact binomial calculations; Hanley & Lippman-Hand (1983), https://doi.org/10.1001/jama.1983.03330370053031.

**Fix.** New wording for §6.8:

> "Before a trial, the assistant is tested on at least 160 questions written with agency staff, a third of them unanswerable from the record. Two people rate each answer independently, and their agreement is reported. The assistant passes if no more than three answers contain a claim their sources do not support, enough to show that the true rate is below 5% with 95% confidence, and if it answers at least four in five of the answerable questions correctly. During the trial, a random sample of live answers is rated the same way each month, and the running rate is published with its 95% bound."

Set a stricter target for answers that give forecast numbers, river levels or timings: none unsupported in at least 300 such answers. Audit released figures in samples of at least 300.

### D2. Major: planted-error tests count catches but not false flags, and their size and realism are unstated

**Where**
- §3 (how RQ6 is answered): "Plant known errors and count how many the agents catch; score the assistant on question sets written with agency staff; measure how quickly staff act on alerts"
- §5.1 (person on duty, how it is tested): "How long flags wait, how many prove real, and how many errors get past"
- §5.3: "So the person on duty sees the auditors' doubts, not only their approvals, and how many errors get past the gateway is measured."

**Why it is a problem**
- **Flagging everything works.** An auditor that flags everything catches every planted error. The cost is false flags, which teach the person on duty to wave flags through: the complacency the proposal itself cites [75]. A catch rate without a false-flag rate is half a measure.
- **Easy errors pass the test.** Catch rates depend on how hard the planted errors are. Errors planted by the people who built the agents tend to be the kinds the agents were built to catch.
- **Size.** Catching 27 of 30 (90%) has a 95% interval of 73% to 98%. About 140 planted errors per agent are needed to get within about 5 points.
- **The gateway goes unmeasured.** "How many errors get past the gateway" can only be counted if some errors with a known status pass through it.

**Evidence:** my exact binomial calculations.

**Fix**
- Build a list of error types from real past faults: gauge faults in the archives, and bulletins that were later corrected.
- Plant errors by type and difficulty:
  - written by someone outside the agent team;
  - mixed with an equal number of clean items;
  - with the agents not told which items are planted.
- Report, for each error type, the catch rate and the share of flags that were real, both with intervals.
- Plan about 100 to 150 planted errors per agent.
- During the trial, slip a small known share of drafts (for example 1 in 20) carrying planted errors past the auditors, without telling the person on duty, and count how many the gateway stops.

### D3. Major: RQ6 has no comparison, and staff cannot be timed acting when told not to act

**Where**
- §3: "RQ6. Do AI agents make the warnings more reliable and more used?"
- §3 (how RQ6 is answered), quoted in D2: "measure how quickly staff act on alerts"
- §5.2: "In trial seasons, alerts go only to a small group of staff, marked as trials, who judge them without acting on them."
- §6.9: "The trials measure hits, misses, false alarms and lead time for each forecast; whether staff read each alert, how quickly, and what they would have done; staff ratings of each output; and how many errors the human gateway caught or let through."

**Why it is a problem**
- "More reliable and more used" than what? No version runs without the agents, so any measure of use describes the system rather than showing an effect of the agents.
- Staff are told not to act, so the speed of their action cannot be measured.
- "What they would have done" is a stated intention, which often differs from behaviour.
- With a small trial group, the sample is the number of staff, not the number of ratings.

**Evidence:** the proposal's own trial design (§5.2, §9).

**Fix**
- Reword RQ6 to: *"Do the agents catch planted errors that would otherwise go out, at what cost in false flags, and do staff read, understand and trust the alerts?"*
- If an effect of the agents is wanted, randomise days or alerts for each staff member between:
  - the full alert, with its reason and track record; and
  - a plain forecast message.

  Compare the time to acknowledge, a short check of understanding and the stated action, treating each staff member as the unit. State how many staff and alerts are needed.
- Report ratings per staff member, with intervals across staff.

### D4. Major: the "track record" on each alert will rest on few cases

**Where**
- §10: "Every alert shows its track record, and alerts are trialled before live use"
- §5.1 (alert agent): "Sends each staff member the warnings for their own area and duty, at the time their agency sets, by the channel they use, with the reason and the track record, and logs whether each alert was read and what was done"

**Why it is a problem**
- A track record such as "right 75% of the time" may rest on four cases, which gives a 95% interval of 19% to 99%. Staff will read it as precise.
- "Similar" warnings are not defined, and the choice of what counts as similar can make the record look better.

**Evidence:** my exact binomial calculations.

**Fix**
- Define "similar" in advance: same gauge, same lead time, same probability band.
- Show counts rather than percentages, for example "came true in 6 of 8 similar warnings in past-year tests, 2016–2025".
- Say whether the record comes from past-year tests or from live use.
- Show no rate based on fewer than about ten cases.

### D5. Major: the evidence in Section 5.6 has no denominator, and its citation does not support it

**Where**
- §5.6: "Between them they found more than ten problems that earlier checks had missed, each then confirmed by hand."
- §5.6: "It answers visitors' questions from 57 published pages and records any figure in an answer that does not appear in its sources."
- §7 (table): "Errors can be caught before they reach staff: in a pilot on an earlier study, review agents found more than ten problems that earlier checks had missed (Section 5.6)"

**Why it is a problem**
- **No denominator.** "More than ten found" does not say:
  - how many problems were missed;
  - how many flags were false (one is mentioned);
  - whether one careful human reviewer would have found the same.
- **A different task.** It was one review of a draft proposal. The project's files hold seven reviews of the fire proposal, dated 4 October 2026, which checked figures against the case's result files. That is a different task from catching errors in daily briefings.
- **The citation is silent.** Reference [82] does not mention review agents or an assistant.
- **No error rate for the assistant.** The site assistant records unsupported figures, but no rate is reported. The project's notes (September 2026) say:
  - its automatic tests cover the fallback path, not the model's answers;
  - it may add general knowledge, marked as such, unlike the proposed assistant that answers only from the record.

  So it is not evidence that the one-in-twenty target can be met.
- **No tally.** I could not find the tally ("more than ten", "one suspicion proved wrong") in the project files.

**Evidence**
- https://openstudy.id/haze/ (fetched 6 October 2026): its only mention of AI is "Implementation was AI-assisted (Claude), under the author's direction."
- `docs/karhutla-proposal/reviews/2026-10-04/` holds seven review files.
- The project's memory notes on the assistant (`assistant-is-full-llm`, `assistant-sees-the-screen`).

**Fix**
- Publish the pilot's flag log (each flag, and whether it was confirmed) and cite it.
- Describe the pilot as what it was: *"In one pilot, seven review agents read a draft proposal for an earlier fire study and its result files. A person confirmed N of their M flags; one was wrong. We do not know how many problems they missed."*
- Report the assistant's measured rate of unsupported figures, with numerator, denominator and period, or drop it as evidence.
- Remove "Errors can be caught before they reach staff" from Section 7 unless the planted-error tests back it.

---

## E. River and forest watch

### E1. Major: the field check can find false alarms but not misses, and the risk ranking cannot be checked in a year

**Where**
- §6.7: "The river and forest watcher checks every flag before it is reported, and a sample is checked in the field."
- §6.7: "Each change is ranked by how much it could raise flood levels"
- §3 (how RQ5 is answered): "Check detected changes against field visits and records; run the flow model with past and present land cover"

**Why it is a problem**
- Checking only flagged stretches shows how many flags are real. It cannot show how many real changes were missed.
- "A sample" has no stated size or design.
- The ranking is a model output, and no single year's floods can show whether it ranked the right stretches.

**Evidence:** Olofsson et al. (2014), *Remote Sensing of Environment* 148, 42–57 (https://doi.org/10.1016/j.rse.2014.02.015), sets out good practice for this kind of accuracy check.

**Fix**
- Field-check a stratified random sample of both flagged and unflagged stretches, for example 50 of each per basin.
- Estimate how many flags are right (precision) and how many real changes are caught (recall), with design-based intervals. For example, 40 of 50 flags confirmed gives 80% precision, with a 95% interval of 66% to 90%.
- Present the ranking as modelled, with the hydraulic model's uncertainty, and say that it has not been tested against floods.

### E2. Major: "tested, not assumed" is a model experiment, not a test

**Where**
- §6.7: "Its effect on floods is tested, not assumed"
- §7: "the effect of forest loss is tested in each basin rather than assumed"

**Why it is a problem**
- Running a model with two land covers reports the model's built-in assumptions about forest. Unlike a test, it cannot come out false.
- Adding forest loss as an input to the flow model over ten years cannot separate forests from other changes that move with them, such as new dams, gauge changes and climate.
- The cited evidence on forests and floods is itself mixed [63, 64].

**Evidence:** the proposal's own §2 and §11 on mixed evidence.

**Fix**
- Call it "modelled sensitivity". Report it as a range across at least two model structures and sets of parameters, and never as an effect of forest loss.
- If an empirical check is wanted, compare the share of rain that runs off in each event, in nested sub-catchments with different histories of forest loss, over the full record. Name what else differs between them.

---

## F. Data, schedule and how often to score

### F1. Major: without gauges, accuracy cannot be measured

**Where**
- §10: "The forecasts can also run on satellite and global data alone; how much accuracy that costs is measured and published"
- §12: "The system can run on satellite and global data alone, at a measured cost in accuracy (Section 10)."

**Why it is a problem:** measuring accuracy needs observations. The gauges are both the training data and the truth that forecasts are scored against. Without them, the only thing to score against is satellite products, which have large errors of their own. For example, Table 1 gives satellite rain a daily correlation of only 0.39 to 0.44 with Indonesian gauges.

**Evidence:** Table 1 (IMERG against Indonesian gauges [48]).

**Fix**
- By month 2, make shared gauge records for the test years and the trial a condition of keeping each basin; if a basin cannot share them, switch to another.
- Say plainly: *"A basin without shared gauge data cannot be scored, so it cannot pass the checkpoint. The accuracy cost of running without gauges is measured in basins that share them, by withholding the gauges from the model."*

### F2. Minor: weekly skill reports and mid-season changes

**Where**
- §5.1 (auditor panel): "It also scores every forecast against what happened and reports the skill each week"
- §5.2: "Every forecast is scored, and the panel reports the skill each week."

**Why it is a problem**
- A week holds a few forecasts and usually no flood, so weekly scores are mostly noise.
- Acting on them in mid-season (retuning thresholds, swapping a model) turns the trial back into tuning.
- Scores should come from tested code, not from a language model.

**Evidence:** none needed beyond the sample sizes in A1.

**Fix**
- Freeze the models, thresholds and benchmark versions for each trial season, and publish the version numbers.
- Report running totals with intervals rather than weekly scores.
- Log any mid-season change as a deviation.
- Say that scores are computed by versioned verification code and that the panel only reports them.

---

## G. Gap claims about published accuracy

### G1. Minor: the regional precedent is left out

**Where**
- §2 (table): "We found no national flood service in ASEAN that publishes how accurate its forecasts have been. Flood Hub's pages give no scores for individual countries [32], and GloFAS measures its skill against its own simulated river flows, not against gauges [33]"
- §12: "What they do not do is publish scores for each country's rivers [32]"

**Why it is a problem**
- The Mekong River Commission forecasts named in the same table row [28] have a published 13-year verification. The Commission also keeps its own "percentage satisfactory forecasts" measure.
- Flood Hub marks more than 5,000 "verified gauges".
- The proposal's claims are narrowly true ("national", "for individual countries"), but readers will take them to mean that nobody verifies.

**Evidence**
- Pagano (2014): "RFMMC uses a series of benchmarks to define a metric of percentage satisfactory forecasts."
- Flood Hub API FAQ (https://support.google.com/flood-hub/answer/16364606?hl=en): "Verified gauges" are locations where quality assessments "resulted in high metrics", with over 5,000 such locations.

**Fix**
- Add: *"The Mekong River Commission's daily forecasts were evaluated over 2000–2012: one day ahead, they detected 48% of crossings above flood level (Pagano, 2014). Flood Hub marks gauges that passed its quality checks as verified, but publishes no scores per country."*
- Use Pagano's design as the template: skill measured against persistence, and flood-crossing scores by lead time.

---

## H. Numbers used out of context (minor)

| # | Where | Problem | Evidence | Fix |
| --- | --- | --- | --- | --- |
| H1 | §2: "In Asia, Google's model was not significantly better than GloFAS for floods expected once in 5 or 10 years." | "Not significant" here means at the paper's 1% level. For 5-year floods P = 0.04, which would pass the usual 5% level. The difference was small either way | Nearing et al. (2024), Europe PMC full text: "Asia over 5-year (P = 0.04, d = 0.12) and 10-year (P = 0.18, d = 0.12)"; "All statistical significance values reported in this paper were assessed using two-sided Wilcoxon (paired) signed-rank tests"; "not significant at α = 1%" | "In Asia, its advantage over GloFAS for 5- and 10-year floods was small and not significant at the paper's 1% level [44]." |
| H2 | Table 1: "in 2022 to 2024, with one satellite, it detected 73 of 104 test floods worldwide [51]" | The source gives a figure for Asia, which is the relevant region | Wagner et al. (2026), Table 5, as quoted in `research/data.md`: "Asia 20 14 3 3" (events, detected, missed, no data) | "In Asia it detected 14 of 20 test floods; 3 were missed and 3 had no image [51]." |
| H3 | Table 1: "Accurate where it looks: a critical success index of 87.3% in northern Thailand in July 2025 [98]." | The second-best of 12 cases, checked against a same-image reference | See C3 | See C3 |
| H4 | Table 1: the 0.60 to 0.99 onset correlations, and "In Indonesia, onset dates were predictable from July sea temperatures [91]" | A range over five definitions, five sub-regions and all lead times; skill for a regional average, not a place | See C4 | See C4 |
| H5 | §2: "water hyacinth on the Saigon River with 91% accuracy [55]"; Table 1: "The JRC maps are 89.0% accurate in Asia [103]." | Overall accuracy is dominated by the most common class and says little about the class that matters. The GFM table shows 99.5% overall accuracy for a map whose critical success index is 63.4% | GFM report [98], Table 11 | Quote the accuracy for hyacinth and for forest loss on their own (how many detections are right, and how many real cases are caught), or say "overall accuracy" |
| H6 | §1: "Europe's flood alert service was estimated to return about 400 euros for every euro invested, assuming that every alert was acted on [14]." | The source gives an order of magnitude plus a sensitivity range, and the range is omitted | Pappenberger et al. (2015), abstract via OpenAlex (https://api.openalex.org/works/doi:10.1016/j.envsci.2015.04.016): "The benefits are of the order of 400 Euro for every 1 Euro invested. A sensitivity analysis is performed in order to test the uncertainty in the method and develop an envelope of potential monetary benefits" | Give the range from the paper's sensitivity analysis next to the 400 |
| H7 | §1: "In a randomized trial in Bihar, India, reported in a working paper, villages that received alerts based on AI flood forecasts, passed on by volunteers, prepared better and cut household medical costs by 30% [15]." | The figure is self-reported spending from initial survey results, and the treatment villages also received more false alarms | Jagnani & Pande (2024) PDF: "Initial results from our household surveys …"; "Overall, treatment households reported a 30% decrease in medical expenditures"; "treatment communities received more flood alerts but also more false positives" | "… prepared better and reported 30% lower medical spending in initial survey results [15]." |
| H8 | §1: "Their damage alone was greater than the World Bank's estimate of the damage that all ASEAN members together could expect from every hazard once in 100 years [3]." | A "100-year" damage is a modelled loss with a 1% chance of being exceeded in any given year, not what members "could expect" once a century. One flood exceeding it says as much about the 2012 risk model as about floods | `research/events_policy.md` quoting the World Bank report: "greater than even the 100-year damage across all ASEAN Member States and across all perils" | "… exceeded the World Bank's modelled 1-in-100-year damage for all ASEAN members and all hazards combined [3]." |
| H9 | §1: "Across ASEAN that month, disasters affected 23.22 million people, 5.3 times the five-year average, and floods made up 67.5% of all events [9]." | Events are database records, and Indonesia contributed most of them, so the flood share mainly reflects Indonesia's recording practice | AHA monthly review (https://ahacentre.org/monthly-update/november-2025/): "Indonesia recorded the highest frequency with 182 events, representing approximately 89.7% of the regional total" | "… and floods were the most common event recorded (137 events, most of them in Indonesia) [9]." |
| H10 | §7: "November 2025 was the region's worst disaster month in five years [9]" | The source compares the month with a five-year average; it does not rank months | Same page: "The number of affected persons reached 23.22 million, a figure 5.3x higher than the five-year average of 4.36 million." There is no ranking statement | "In November 2025, disasters affected 23.22 million people in ASEAN, 5.3 times the five-year average [9]." |
| H11 | Table 1: "GloFAS was calibrated with 250 gauges across all of Asia [94]" | True of version 4, but the project's own notes record a version 5 reanalysis that used 1,314 gauges in Asia. The benchmark may change before the trial | `research/data.md` | Name the version, and note that the benchmark may change (see C1) |

---

## What would be defensible for a one-year phase

### Primary measures (registered before any test year is opened)

| Forecast link | Primary measure | Data | Pass mark (form) | Test |
| --- | --- | --- | --- | --- |
| River flow | Skill against persistence (squared error, or the ranked-probability score for ensembles), lead days 1–3, wet season, at named forecast points | Five or more forward-chained held-out seasons per basin | Lower end of the 90% interval above zero | Paired block bootstrap (whole floods, or two-week blocks) |
| River flow against global forecasts | Difference in the fair ranked-probability score against locally corrected GloFAS and Flood Hub, lead days 1–3 | Years covered by all the archives | Not worse by more than 5% (upper bound of the interval); being better is a secondary measure, because the system passes on the better forecast anyway | As above, or Diebold–Mariano with the Harvey–Leybourne–Newbold correction |
| Flood warnings | Hit rate and false-alarm ratio at the agency's lowest warning level, one day ahead, on independent floods; symmetric extremal dependence index | Same years. State the number of floods: primary only if there are at least about 20 per basin, otherwise secondary | Hit rate above the benchmark's at an equal false-alarm ratio | Exact McNemar test on the floods where the two disagree, plus a bootstrap |
| Rain | Skill against day-of-year climatology, lead days 1–5, basin rain | Every season of each input's archive (at least three) | Lower 90% bound above zero | Block bootstrap |
| Season start | Average onset error against climatology's; skill score for early, normal and late outlooks | 20 or more seasons, from a gridded record checked against gauges | Lower 90% bound above zero; otherwise no outlook is issued | Paired bootstrap |
| Flood maps | Critical success index inside the floodplain that can be scored, against radar; baseline maps scored the same way | Every held-out flood with an image taken at the time | Better than the best baseline map, with an interval | Bootstrap over floods |
| Assistant | Share of answers with an unsupported claim; share of answerable questions answered correctly | At least 160 questions, each rated by two people | Upper 95% bound below 5%; at least 80% answered correctly | Exact binomial |
| Auditors and data steward | Catch rate, and share of flags that are real, by error type | About 100 to 150 planted errors per agent, plus as many clean items | For example, catch rate at least 80% (lower bound) and at least half of flags real | Exact binomial |
| Operations (trial) | Forecasts issued on time; data complete; every release signed | Every trial day (about 120 per country) | For example, at least 95% of days | Counts |

### Sample sizes to state now

- **Past years:** at least ten years per basin, giving five or more forward-chained test seasons. Count the independent floods at each warning level. If a basin has fewer than about 20 at the lowest level, its event scores become secondary.
- **Agents:**
  - at least 160 rated questions for the assistant;
  - 100 to 150 planted errors per agent, plus as many clean items;
  - 300 audited figures for the "no figure differs" target.
- **Field checks:** about 50 flagged and 50 unflagged stretches per basin, drawn at random within strata.
- **Staff:** state how many staff take part, and analyse by staff member.

### Tests

- Paired comparisons only: the same forecast dates and the same floods for every system.
- A block bootstrap that resamples whole floods or two-week blocks, so that linked days stay together.
- The Diebold–Mariano test with the Harvey–Leybourne–Newbold correction for one gauge's series; the Wilcoxon signed-rank test across gauges if there are ten or more.
- The exact McNemar test for paired flood detections.
- Holm or Benjamini–Hochberg corrections for secondary measures; fixed-order testing across lead times.
- Every result reported as a difference with its interval.
- Before registering, simulate the decision rule to show how often it would pass a system no better than locally corrected GloFAS, and how often it would stop one that is 10% better.

### Decision rule

- **Go:** the primary past-year measure passes, the trial season shows no sign of a drop in skill, and the operations targets are met.
- **Go with conditions:** the past-year test passes, but the trial is inconclusive or operations fall short. Extend the trial.
- **Stop:** the past-year test fails. The system passes on the global forecast for that link, and the result is published.

## What the checkpoint can and cannot conclude

**It can conclude:**

- whether each forecast beat persistence and climatology on held-out past years, with intervals;
- how each forecast compares with locally corrected GloFAS and Flood Hub in the years their archives cover;
- whether the system ran every day, on time, with complete data and signed releases, through one real season per country;
- whether real-time skill was in line with past-year skill (a weak check, with wide intervals);
- the agents' error rates on test sets, as upper bounds, and their catch rates and false-flag rates on planted errors;
- whether staff read the alerts, how quickly, and what they say they would have done (description only).

**It cannot conclude:**

- the hit rate or false-alarm rate of the trial season with useful precision;
- any skill for floods expected once in five years or less often;
- whether the seasonal outlook is skilful, from the trial alone (one outlook per basin);
- that the system beats the agencies' own warnings, unless those warnings are archived and scored on the same floods;
- that the agents make warnings more used or more reliable in practice, since there is no comparison group;
- that forest loss changes floods, since the proposal yields a model's sensitivity, not an observed effect;
- that the results transfer to data-poor basins, since the pilot basins are chosen for long records and weak GloFAS skill;
- any lives or losses saved. The proposal already disclaims this, rightly.

---

## Sources I checked

| Claim (section) | Source | Result |
| --- | --- | --- |
| Yagi: over 5 million affected, 701 dead (§1) [4] | https://ahacentre.org/publication/annual-report-2024/ | Confirmed: "As of 27 September 2024, Tropical Cyclone Yagi, combined with the enhanced Southwest Monsoon, had affected over 5 million people in the five countries, including 701 fatalities." |
| Bach Ma 3,211 mm in under four days; Thu Bon passed its 1964 record (§1) [5] | AHA flash update, 30 October 2025 | Confirmed: 3,211 mm between 19:00 on 26 October and 07:00 on 30 October (84 hours). At Cau Lau, the peak was 5.62 m, "surpassing the 1964 historical flood" by 0.14 m; at Hoi An it was slightly below the record |
| 102 dead or missing; 202,567 houses flooded (§1) [6] | AHA flash update, 25 November 2025 | Confirmed: "A total of 102 dead or missing"; "202,567 houses were flooded" |
| 1,189 dead in Sumatra (§1) [7] | ANTARA, 14 January 2026 | Confirmed: "1,189 deaths from floods and landslides in Aceh, North Sumatra, and West Sumatra provinces", as of 12 January 2026 |
| Southern Thailand: 168 dead, 2.9 million affected (§1) [8] | AHA flash update no. 2, 30 November 2025 | Confirmed: "168 fatalities reported"; "approximately 1.2M families (2.9M persons)" |
| 23.22 million affected, 5.3 times the average, floods 67.5% (§1) [9] | https://ahacentre.org/monthly-update/november-2025/ | Confirmed, with a context problem (see H9). The "worst month in five years" (§7) is not in the source (see H10) |
| 4.1 million affected in Bangkok and 47 provinces (§1) [10] | AHA weekly update, 28 September – 4 October 2026 | Confirmed: "a total of 1.46 million households (4.1 million people) were affected"; "47 provinces and Bangkok since 16 Sep" |
| Lao PDR: 414,450 affected, about USD 224.7 million (§1) [11] | AHA situation update no. 2 (PDF) | Confirmed: "414,450 people (81,730 households) affected"; "approximately USD 224.7 million (5.04 trillion Kip)" |
| About 400 euros per euro (§1) [14] | OpenAlex abstract | Confirmed as "of the order of 400"; the sensitivity range is omitted (H6) |
| 30% lower medical costs (§1) [15] | Working paper PDF | Confirmed as self-reported, initial results (H7) |
| 13% of people and USD 926 billion exposed (§1) [1] | asean.org PDF | **Not opened:** the site returned a firewall "Access Denied" page. The authors' notes quote it |
| Thailand 2011 figures; World Bank 100-year comparison (§1) [2, 3] | Authors' notes (`research/events_policy.md`) | Not opened by me; the quotes support the figures. Wording problem noted in H8 |
| Flood Hub covers every ASEAN country but Singapore (§2) [31] | https://support.google.com/flood-hub/answer/16508958?hl=en | Confirmed: Brunei through Vietnam are listed; Singapore is not |
| Google's model in Asia, smaller basins, data-poor countries (§2) [44] | Europe PMC full text | Confirmed, with the significance-level caveat (H1). "Generally performs better in smaller basins" is confirmed |
| GloFAS skill measured against its own simulation (§2, Table 1) [33] | Crossref abstract; authors' notes | Supported: skill is "verified against GloFAS-ERA5 river discharge reanalysis used as proxy observations" (method quote in the authors' notes) |
| Viet Nam onset 0.60–0.99, beats climatology to about 28–35 days (Table 1) [90] | Crossref abstract | Confirmed, with a context problem (C4) |
| Indonesia onset predictable from July sea temperatures (Table 1) [91] | Crossref abstract | Confirmed for the spatial average only (C4) |
| Seasonal skill limited to the first month (Table 1) [93] | Crossref abstract | Confirmed. The same abstract also finds strong skill in October–November and "considerable skill" in Viet Nam |
| GFM 87.3%, 71.1% excluded, 73 of 104 detected (Table 1) [98, 51] | GFM quality report PDF; authors' notes for [51] | 87.3% confirmed, with context (C3). Asia figure: 14 of 20 (H2) |
| No national service publishes forecast accuracy (§2) | Pagano (2014), HESS | Narrowly true. The Mekong River Commission's forecasts have a published verification (G1) |
| BMKG publishes no onset verification (§2) | BMKG rainy-season booklet 2022/23 (text searched) | No verification section found, which is consistent with the claim |
| Section 5.6 pilot and assistant (§5.6) [82] | https://openstudy.id/haze/; project files | Not supported by the citation (D5) |
| Floods per season in the Vu Gia–Thu Bon (context for A1) | IWA Publishing article | **Not opened** (HTTP 403). A search result attributed 5.6 floods a year (2005–2010) to it; not used |

### Methods references cited in this review

Barnston & van den Dool (1993), *J. Climate* 6, 963–977 · Bröcker & Smith (2007), *Weather and Forecasting* 22, 651–661 · Clark et al. (2021), *Water Resources Research* 57, e2020WR029001 · DelSole & Shukla (2009), *J. Climate* 22, 331–345 · Diebold & Mariano (1995), *J. Business & Economic Statistics* 13, 253–263 · Ferro (2014), *QJRMS* 140, 1917–1923 · Ferro & Stephenson (2011), *Weather and Forecasting* 26, 699–713 · Hamill (1999), *Weather and Forecasting* 14, 155–167 · Hamill & Juras (2006), *QJRMS* 132, 2905–2923 · Hanley & Lippman-Hand (1983), *JAMA* 249, 1743–1745 · Harvey, Leybourne & Newbold (1997), *Int. J. Forecasting* 13, 281–291 · Knoben, Freer & Woods (2019), *HESS* 23, 4323–4331 · Olofsson et al. (2014), *Remote Sensing of Environment* 148, 42–57 · Pagano (2014), *HESS* 18, 2645–2656 · Richardson (2000), *QJRMS* 126, 649–667 · Stephens, Schumann & Bates (2014), *Hydrological Processes* 28, 4928–4937 · Wilks (2016), *BAMS* 97, 2263–2273. I checked every DOI against Crossref on 6 October 2026.
