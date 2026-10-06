# Verdict: major revision. The forecasting core is mismatched to the rivers it targets and cannot be tested as written; the scope needs cutting to what one year can show.

Reviewer: senior flood hydrologist and operational river forecaster, Southeast Asia. I reviewed `proposal.md` (draft of 6 October 2026) in full and looked hardest at Sections 3, 4, 6, 9 and 11. Review date: 6 October 2026.

## The three most important points

1. **The river forecast has the wrong time step, the wrong variable and no answer for dams (critical; Sections 6.1, 6.5, 10, 11).** The plan trains a daily discharge model on "at least ten years of daily river and rain gauge data" and scores it against "each agency's warning levels". In Viet Nam those warning levels are water levels at named stations, and central Viet Nam's floods crest within hours. The proposal's own example, the Thu Bon, set its October 2025 record as a water level at Cau Lau at 02:00. Its flows are shaped by hydropower reservoirs, a channel that links it to the Vu Gia, and the sea at Hoi An. Systems in that same basin already forecast water levels hours ahead at a 30-minute step, using reservoir releases as inputs. A daily discharge model cannot say when an alarm level is crossed, and it cannot be scored against a water-level threshold without rating curves. Below dams, "marked as less certain" is not a forecast. **Fix:** forecast water levels hourly at warning stations above the tidal reach; start from a model trained on many basins and fine-tune it locally; use observed reservoir outflows as inputs; and add dam regulation, tidal influence and hourly records to the basin-selection criteria.

2. **As designed, the test cannot decide go or stop (critical; Sections 3, 6.5, 9, 10, 11).** A fair test "on years the model did not learn from" must use the rain forecasts and global flood forecasts that existed at the time. Most of those archives are missing or restricted:
   - ECMWF's free data keep only the last 12 runs, and its archive needs a separate service agreement.
   - ECMWF's machine-learning ensemble has run only since 1 July 2025.
   - Flood Hub's only past forecasts are a reforecast dataset made with an older model.
   - Both global benchmarks change version during the project.

   The live season adds only a handful of floods per gauge. Four hits in five events gives a 95% interval on the hit rate of 0.28 to 0.99. **Fix:** a hindcast protocol, published before the work starts. It should lock the test years, use archived forecasts as inputs, freeze the benchmark versions and set minimum event counts. The checkpoint also needs a third outcome besides pass and fail: "not enough evidence".

3. **The flood-map, channel and forest work promises more than one year and open data can deliver (major, critical for the work plan; Sections 6.6, 6.7, 9).**
   - **Flood maps.** One map per river level, built on a 30 m elevation model, cannot give credible extents in a delta. That model has no river-bed survey, no embankments, no reservoir releases and no sea level.
   - **Arrival times.** Routing at a daily step cannot give arrival times in hours, and nothing observed records arrival times to score against.
   - **Radar check.** The radar archive the maps would be scored against reached a critical success index of only 43.7% for floods.
   - **Channel ranking.** Ranking changes by "the rise in water level" needs river-bed surveys, which satellites cannot supply.
   - **Forest experiment.** It copies a Jambi study that measured runoff coefficients and baseflow, not flood peaks. RQ5 also feeds changed land cover to a learned model that has only ever seen one or two basins, so it cannot answer the question.

   **Fix:** in phase 1, build the flood-map library for one basin with surveyed river cross-sections and score it on past floods; turn the channel watch into a screening list for field survey; and design the forest experiment for phase 2.

## How to read this review

- **Severity.** *Critical*: without this change the plan cannot produce credible results. *Major*: without it a result will be weak, unfair or impossible to verify. *Minor*: a fix to wording, scope or accuracy.
- **Evidence.** "Opened" means I read the source myself on 6 October 2026. "Authors' notes" means the quote comes from the authors' own research files (`research/` and `research/checkers/`), which give the page and the date. I did not re-open those pages. Pages that blocked me are listed at the end, and I did not bypass any.

---

## Critical issues

### C1. Daily discharge forecasts cannot serve hourly water-level warnings

**Where.** Section 6.1 asks for "Records: at least ten years of daily river and rain gauge data that the agencies can share for the project". Section 6.5 says the model "is scored on the whole flow record (the Kling–Gupta efficiency) and on floods: hits, misses and false alarms above each agency's warning levels, by lead time." Section 11 concedes that flash floods "rise faster than daily forecasts allow". Section 2 praises Thailand's One Map because it "states within how many hours water will reach an area".

**Why it is a problem.**
- **Floods crest in hours.** In the short, steep rivers of central Viet Nam, a daily mean flattens the peak. A daily forecast cannot say when an alarm level will be crossed, and that time is what a duty officer needs.
- **Warnings are set on water level, not flow.** Viet Nam's alarm levels are water levels at hydrological stations, so a discharge forecast must be converted through rating curves before it can be scored "above each agency's warning levels". At the lowland stations where the record and the harm are, that conversion is unreliable or impossible. Levels there depend on two rivers, a channel that links them, reservoir releases and, near Hoi An, the sea.
- **Hours cannot come from a daily model.** The proposal wants to promise arrival times in hours, which a daily chain cannot produce.
- **The basin already has faster systems.** The basin the proposal names already has real-time systems that run at a 30-minute step and forecast water levels hours ahead.

**Evidence.**
- **Warning levels are water levels.** Prime Minister's Decision 05/2020/QĐ-TTg is titled "Quy định mực nước tương ứng với các cấp báo động lũ trên các sông thuộc phạm vi cả nước" (water levels corresponding to the flood alarm levels on rivers nationwide). Press summaries give it 244 stations. https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=199001 (found by search; the text was not opened).
- **The record was a water level.** The proposal's own reference [5], as quoted in the authors' notes (`research/events_policy.md`): "At 0200H on 30 October, the Thu Bon River at Cau Lau Station reached a peak level of 5.62 m, surpassing the 1964 historical flood by 0.14 m."
- **A 30-minute system already runs there.** Nguyen et al. (2020), *Sensors*, on a real-time warning system for the Vu Gia–Thu Bon (opened): it "enables the prediction of flood events 5 h in advance". It runs at a 30-minute step in the rainy season, and water level is "recorded every 5 min". https://pmc.ncbi.nlm.nih.gov/articles/PMC7147717/
- **Its gauges report every 30 minutes.** Nguyen et al. (2021), *Journal of Hydroinformatics*, doi:10.2166/hydro.2021.124 (abstract opened via OpenAlex): 20 weather and five hydrological automatic stations; "All HM data was transmitted every 30 minutes"; "the performance of flood simulation at hourly time step has significantly improved during flood events".
- **Machine learning already forecasts levels there.** Nguyen et al. (2026), *River*, doi:10.1002/rvr2.70046 (abstract opened via OpenAlex): graph and LSTM models "to forecast water levels in the Vu Gia–Thu Bon (VGTB) River Basin". They are "trained using multi-source historical datasets, including water level observations, rainfall records, and reservoir release data", and predict "water levels several hours in advance".

**Fix.**
- **Rewrite the records criterion in Section 6.1.** Suggested wording: "at least ten years of hourly water-level records at the official warning stations, at least for the flood seasons. Where discharge is derived, include the dated rating curves and the gaugings behind them. Hourly rain gauges in and around the basin."
- **Forecast what the warnings use.** Forecast water level at the warning stations directly, or forecast discharge only at rated stations and attach an explicit, dated rating with its uncertainty.
- **Use a multi-timescale model.** One example is Gauch et al. (2021), *HESS* 25, 2045, doi:10.5194/hess-25-2045-2021: hourly steps to 72 hours and daily steps to seven days. Run it at least four times a day.
- **Score timing and height.** Add the error in the hour each alarm level is first crossed, and the error in peak level in centimetres.
- **Narrow the promise.** In Section 12, promise lead times in hours only where the hourly model has been tested.

### C2. Dams are handled by "release plans", which do not exist in a usable form

**Where.** Section 10: "Release plans are requested from dam operators at set-up. Where they are not shared, forecasts below the dams are marked as less certain". Section 11 makes the same point.

**Why it is a problem.**
- **A plan from set-up says nothing about the night of the flood.** During floods, operators decide releases hour by hour under operating rules.
- **Releases move the very levels the alarms use.** In the Thu Bon basin, reservoir operation alone changes downstream water levels by tens of percent, so the forecast cannot ignore it.
- **The training record mixes regimes.** A ten-year record may straddle new reservoirs or changes in their operating rules. A model trained on it learns a mixture of regimes; the proposal should check commissioning dates with the operators.
- **The benchmark shares the weakness.** GloFAS performs worst in regulated rivers and has no Southeast Asian reservoir data in its calibration, so comparisons below dams are unfair to both.
- **A caveat is not a forecast.** "Marked as less certain" gives a duty officer nothing to act on: no range and no scenario.

**Evidence.**
- **Reservoir operation moves levels by 6 to 30%.** To, Vu & Le (2022), *Water Supply* 22(4), doi:10.2166/ws.2022.124 (abstract opened via OpenAlex): "increasing the Vpl from 10% to 30% of the Vhi reduces the flooded area by 11.8% and lowers the water level at downstream stations from 6% to 30%". They compare this against "the prevailing inter-reservoir operation procedure".
- **GloFAS v4 is worst on regulated rivers.** GloFAS v4 calibration performance page (authors' notes, `discharge.md` GLOFAS-25): "The lowest performances (black) are often concentrated in catchments with strongly regulated rivers."
- **GloFAS v5 has no Southeast Asian reservoir data.** GloFAS v5 calibration data page (opened, https://confluence.ecmwf.int/pages/viewpage.action?pageId=673567677): observed series "could be collected for 360 reservoirs", distributed as USA 123, Mexico 59, Brazil 48 and Spain 130.
- **Release data are already used in this basin.** The 2026 machine-learning study cited in C1 already uses "reservoir release data" as an input.

**Fix.**
- **Add a regulation criterion to Section 6.1.** For each forecast point, record the share of its catchment regulated by reservoirs. Record whether operators will share hourly outflow and reservoir level in real time.
- **Where operators share data,** forecast the natural inflow to each reservoir and take the observed outflow as an input. Show a range below the dam from two release scenarios: release by the operating rule, and maximum spillway release.
- **Where they do not,** put forecast points above the reservoirs, or state that no forecast is issued below them.
- **Split the training record** at commissioning dates and changes of operating rules, and test on the current regime only.

### C3. "Years it did not learn from" cannot be done as described, and one live season cannot decide go or stop

**Where.**
- Section 3, RQ3: "Compare it with the global forecasts at the same gauges, on years the model did not learn from".
- Section 10: "Each forecast must beat them at the same gauges, on years it did not learn from, before it is used."
- Section 9: "Checkpoint, March 2028. Each forecast and each agent must meet the targets set at the start."
- Section 11: "One year, one trial season per country."
- Section 5.1, on what a model may never do: "Change without being tested again on the same held-out years".
- Section 12: "the trials measure the lead time at which each forecast still beats the alternatives, and that is what the system promises."

**Why it is a problem.**
1. **The hindcast needs the rain forecasts of the time.** A test on past years must feed the model the rain forecasts that existed then. Otherwise it has perfect knowledge of future rain and its skill is inflated. The proposal never says what drives its hindcasts.
   - ECMWF's free open data are a rolling window of 12 runs, and the archive needs a separate service agreement.
   - Medium-range reforecasts have 11 members, run every fourth day, over 20 years.
   - ECMWF's machine-learning ensemble (AIFS ENS) has existed only since 1 July 2025, with a new version from 12 May 2026, and I found no reforecasts for it. The machine-learning half of Section 6.4 therefore cannot be trained or hindcast over ten years.
2. **The global benchmarks have short archives and change version.**
   - Flood Hub's past forecasts exist only in Google's GRRR dataset, made by an earlier model. Google's new model (version 2, 2026) "extends the reliable predictive horizon by 6 days in gauged basins".
   - GloFAS reforecasts stop in November 2023, and GloFAS v5, calibrated on 1,314 Asian gauges, may enter real time during the trial.
   - So the hindcast and the live season compare against different versions of both benchmarks. The years shared by the agency records, the ECMWF reforecasts, the GloFAS reforecasts and GRRR are probably 2016–2023, and only on reforecast days.
3. **One season gives too few floods.** A single season at a few gauges gives a handful of floods above warning levels:
   - Five events with four hits gives an exact 95% interval on the hit rate of **0.28 to 0.99**.
   - Ten events with eight hits gives **0.44 to 0.97** (my calculation, Clopper–Pearson).

   A pass or fail on that sample mostly reflects whether the season was eventful. "The lead time at which each forecast still beats the alternatives", measured in one season per river, is noise.
4. **Re-testing on the held-out years turns them into tuning data.** "Tested again on the same held-out years" after every change means the held-out years are being used to tune the model.

**Evidence.**
- **ECMWF open data.** Open-data page (opened, https://www.ecmwf.int/en/forecasts/datasets/open-data): "Data are retained for the most recent 12 forecast runs, corresponding to approximately 2–3 days of forecasts".
- **ECMWF archive.** Licences page (opened, https://www.ecmwf.int/en/forecasts/accessing-forecasts/licences-available): "access to the ECMWF Archive and Advanced Web Services requires a separate Service Agreement". Research projects may apply for a "Fee Waiver".
- **ECMWF reforecasts.** IFS Cycle 49r1 page (authors' notes, `rain_forecast.md` ENS-11 and ENS-12): reforecasts run "medium range every four days: 1/5/9/13/17/21/25/29", with 11 members.
- **AIFS ENS.** ECMWF news (opened, https://www.ecmwf.int/en/about/media-centre/news/2025/ecmwfs-ensemble-ai-forecasts-become-operational): AIFS ENS operational from 1 July 2025. Version 2 from 12 May 2026 (authors' notes, AIFS-4). The authors' notes list AIFS reforecasts as "not found".
- **Flood Hub's past forecasts.** Flood Hub API FAQ (opened, https://support.google.com/flood-hub/answer/16364606?hl=en): "For historical data, you should refer to the publicly available datasets, such as the Inundation History dataset (1999-2020) and the Google Runoff Reanalysis & Reforecast dataset (GRRR) (1980-2023)." Search summaries give GRRR's reforecast part as 2016–2023; confirm this before relying on it.
- **Google's new model.** Cohen et al. (2026), EGUsphere preprint egusphere-2026-2283 (opened): "The v2 system extends the reliable predictive horizon by 6 days in gauged basins and 1 day in ungauged basins". It was trained on 15,923 gauges.
- **GloFAS reforecasts.** The data store catalogue (authors' notes, GLOFAS-44) gives the reforecast range as "1999-01-03" to "2023-11-25".

**Fix.** Put a hindcast protocol into Sections 6.5 and 6.9 now, and publish it before any model is built.
1. Apply at set-up for ECMWF archive access with a research fee waiver.
2. Drive every hindcast with archived ECMWF forecasts or reforecasts, never with observed rain.
3. Compare on the issue dates where GloFAS reforecasts and GRRR both exist.
4. Lock the final test years and the list of test events, for example the three most recent complete years with benchmark data. Develop by cross-validation on the other years only.
5. Base the checkpoint on hindcast and live events together. Set a minimum number of events and report confidence intervals. Add a third outcome, "not enough evidence", that neither starts live use nor counts as failure.
6. Name and freeze the benchmark versions, and log which versions ran live.
7. Label the AIFS-based correction experimental, or generate AIFS reforecasts yourselves from the open model weights and budget the computing.

Derive the promised lead time per river from the hindcast, not from one season.

### C4. The Viet Nam trial in September 2027 cannot test the chain described

**Where.** Section 9:
- "Set-up, April and May 2027. Agreements with the agencies, the choice of pilot basins…"
- "Forecasts, April to August 2027. The data feeds, and the rain, river-flow and flood forecasts, built and then tested on past years they did not learn from"
- Figure 5: "Viet Nam, trial season: Sep–Dec 2027".

**Why it is a problem.** The basin is chosen at the end of May. Then ten years of hourly water levels, rating histories and reservoir data must be delivered, checked and cleaned, and the ECMWF archive agreement signed. By the end of August the team would also have to build, hindcast against two benchmarks and freeze all of these, while the agents are built alongside:
- the rain correction;
- the flow model (trained on many basins, then fine-tuned locally);
- a hydraulic model with cross-sections and embankments;
- the flood-map library;
- the routing.

In my experience, a calibrated one- and two-dimensional model of one lowland floodplain takes a skilled modeller three to six months once survey data are in hand. A trial that starts in September will test a half-built chain at the peak of the season.

There is also a legal point the proposal does not mention. In Viet Nam, organisations outside the national system need a licence to carry out hydro-meteorological forecasting and warning; foreign organisations can obtain one.

**Evidence.** Government news portal, 30 November 2023 (opened, https://baochinhphu.vn/dieu-kien-kinh-doanh-dich-vu-du-bao-khi-tuong-thuy-van-102231129221320902.htm): "Tổ chức, cá nhân nước ngoài tại Việt Nam có thể được cấp giấy phép hoạt động dự báo, cảnh báo khí tượng thủy văn" (foreign organisations and individuals in Viet Nam may be granted a licence for hydro-meteorological forecasting and warning). It cites Article 25(4) of the Law on Hydrometeorology, Article 11 of Decree 38/2016/NĐ-CP and Article 1(6) of Decree 48/2020/NĐ-CP.

**Fix.**
- **Shrink the 2027 Viet Nam trial to a shadow test.** Test rain correction plus water-level forecasts at three to five warning stations upstream of the tidal reach. Compare them live with GloFAS, Flood Hub and the official forecast.
- **Keep flood maps offline.** Evaluate maps and arrival times only on past floods.
- **Run the full chain later.** Test it first in the Indonesian season or in phase 2.
- **Make the national service the trial's operator.** Name the Viet Nam Meteorological and Hydrological Administration, through its regional centre for the central region, so that no licence question arises, and say so in Section 9.

---

## Major issues

### M1. Training the river model on one or two basins

**Where.** Section 6.5: the model "is trained on the agencies' gauge records, with observed and forecast rain, soil moisture and basin features as inputs". Section 6.1: "at least ten years".

**Why it is a problem.**
- **Too few floods to learn from.** Two basins, a few gauges and ten years give few floods above alarm levels to learn from.
- **The records that matter lie outside training.** Models trained on one basin cannot predict above what they have seen, and the floods that matter most are records: the Thu Bon in 2025 beat a 61-year mark.
- **Basin features add nothing.** "Basin features" carry no information when training holds only one or two basins.
- **The cited results came from many basins.** The best results the proposal cites [42, 44] came from training on hundreds or thousands of basins.

**Evidence.** Kratzert et al. (2024), "HESS Opinions: Never train a Long Short-Term Memory (LSTM) network on a single basin", *HESS* 28, 4187, doi:10.5194/hess-28-4187-2024 (opened):
- They name "one mistake in particular that is common: training deep learning models on small, homogeneous data sets, typically data from only a single hydrological basin".
- "In the test period, there are 10 flow values above the maximum prediction of the regional model, while there are more than 6346 flow values above the theoretical maximums of their respective single-basin models."
- "the best approach is to start by training on all available data from as many watersheds as possible and then start fine-tuning models for individual catchments."

**Fix.**
- **Pre-train on many basins, then fine-tune.** Pre-train on a large open dataset, such as Caravan, its extensions and GRDC-Caravan, which the authors' notes record as CC BY 4.0. Then fine-tune on the agencies' gauges.
- **Add the benchmark a hydrologist would ask for.** Include a locally calibrated conceptual model, such as GR4J or HBV.
- **Report the largest events on their own.** Score the largest floods in the test years separately.

### M2. "Compared … with GloFAS and Flood Hub at the same points" needs a defined, fair method

**Where.**
- Section 6.5: "against GloFAS and Flood Hub at the same points … Where it does not beat the global forecasts at a gauge, the system uses theirs."
- Figure 4: "River flow (1 to 7 days ahead; river gauges, soil moisture, GloFAS and Flood Hub)".
- Section 2: "GloFAS measures its skill against its own simulated river flows, not against gauges [33]".

**Why it is a problem.**
- **Small rivers have no fair GloFAS point.** GloFAS runs on a 0.05° grid. Its fixed reporting points start at 250 km², and its v5 calibration stations at 500 km². Small sub-catchments must be matched by upstream area, and below these sizes no fair GloFAS point exists.
- **Raw global forecasts lose mainly on bias.** Raw GloFAS and Flood Hub flows sit in their own climatology, while the new model is trained on the gauge itself. Comparing them against the agency's levels mostly measures bias, which a one-line statistical correction would remove.
- **Days 1–2 reward live gauge data, not modelling.** At one to two days ahead the new model has an advantage GloFAS cannot have: it sees today's gauge reading. That advantage is legitimate, but it should be reported apart from modelling skill.
- **Figure 4 contradicts the comparison.** It makes GloFAS and Flood Hub inputs to the model, so the model becomes a post-processor of the benchmarks. Training it would need ten years of archived benchmark forecasts, which do not exist (C3).
- **"Uses theirs" still needs gauges and a time-critical feed.** Expressing a global forecast in the agency's levels needs a mapping fitted to gauge data. The GloFAS data store is not meant for time-critical use, and the Flood Hub API is granted on application and is mainly for non-commercial use.
- **Ensembles and single forecasts need common scores.** GloFAS is a 51-member ensemble, and the new model is described as a single forecast.
- **GloFAS does publish gauge-based accuracy.** The Section 2 statement is true for forecast skill. But GloFAS also publishes how well its simulated flows match observed flows at its calibration gauges (1,995 for v4; 5,379 for v5).

**Evidence.**
- **Minimum sizes.** GloFAS v5 calibration page (opened): "Minimum drainage area of 500 km2". Fixed reporting points (authors' notes, GLOFAS-12): "limited to 250 km2".
- **No live gauges in GloFAS.** CEMS hydrological data report 2025 (authors' notes, GLOFAS-41): "both near real time and historical data are collected only for EFAS domain, while data collection for the global domain currently focuses on historical data".
- **GloFAS data store.** EWDS page (authors' notes, GLOFAS-18): it "should not be used for any time-critical operations!" and updates daily "from 10:45 am UTC".
- **Flood Hub API.** Google resources page (opened, https://sites.research.google/gr/floodforecasting/resources/): "Currently, the use of the flood forecasting API is primarily limited to non-commercial use."
- **Precedent.** Kuipers et al. (2026), *Journal of Flood Risk Management*, doi:10.1111/jfr3.70247, compared GloFAS and Flood Hub against discharge and impact data in Mali. I saw only the title, but it is a precedent to cite and follow.

**Fix.**
1. Match GloFAS cells by upstream area and report the mismatch. Leave gauges under 500 km² out of the GloFAS comparison.
2. Convert every system's forecast to exceedance of the agency's levels by the same statistical mapping, fitted on training years only.
3. Report three lines: raw global forecast; global forecast with the same simple local correction; and the new model. This shows what the new model adds beyond bias correction.
4. Report lead days 1–2 separately from days 3–7.
5. Score ensembles with the continuous ranked probability score, and use the same single-value summary for all systems in hit and miss counts.
6. Remove GloFAS and Flood Hub from the model's inputs, or train that part only on the years where they exist.
7. For the fallback, use a time-critical route to GloFAS, agreed with ECMWF and the Joint Research Centre or obtained through the national service.
8. Correct the Section 2 sentence.

### M3. The flood-map library and arrival-time method will not hold in a lowland delta

**Where.** Section 6.6: "Forecast flows are turned into flood maps from a library of maps computed in advance, one for each river level, with a hydraulic model on the corrected elevation model; arrival times come from routing the forecast flow down the river network."

**Why it is a problem.**
- **Terrain errors are as large as flood depths.**
  - The corrected 30 m elevation model is still metres off, the same size as flood depths.
  - It has no river-bed survey, so the channel carries the wrong amount of water.
  - It misses dikes and road embankments. In the Thu Bon lowlands, new roads alone create water-level differences of up to 2 m across the embankment.
- **One river level cannot index the map.** The Thu Bon floodplain is fed by two rivers and a linking channel whose share of flow changed after the 2000 flood. It is also shaped by reservoir releases and by a sea boundary raised by typhoon surge. The same level at one gauge maps to different extents depending on the other inflows, the tide and the flood's volume. The proposal does not even say which gauge's level indexes the library.
- **Routing cannot give arrival times on the floodplain.** Routing gives the time the crest passes points on the river network, not when water reaches a village on the floodplain. At a daily step its resolution is one day.
- **Nothing records arrival times.** Radar gives a snapshot every 6 to 12 days, and damage reports seldom record the hour.

**Evidence.**
- **Elevation error.** FABDEM paper and a Philippine survey (authors' notes, `terrain_soil.md` FAB-3 and FAB-16): "reduces mean absolute vertical error in built-up areas from 1.61 to 1.12 m, and in forests from 5.15 to 2.88 m". Across the Philippines it has "an average Root Mean Square Error (RMSE) of 4.74 m".
- **Roads.** To et al. (2022), cited in C2: "the new roads have reduced the capacity of flood drainage and caused severe flooding. The water level difference between the two sides of the road can be as high as 2 m."
- **The sea.** Thai et al. (2023), *Sustainability* 15, 8203, doi:10.3390/su15108203 (abstract opened via OpenAlex). They reproduced Typhoon Noru's flooding "in coastal areas and downstream from the Vu Gia-Thu Bon River" by coupling an ocean–wave model (COAWST) with "the 1D and 2D models in MIKE FLOOD".
- **The linking channel.** Quảng Huế River, Wikipedia (opened): "A large flood in 2000 created the 'New Quảng Huế' distributary, which allowed most of the flow of the Vu Gia to flow into the Thu Bồn during the dry season."
- **GloFAS has the same gap.** GloFAS v5 (authors' notes, GLOFAS-28): "River bifurcations are currently not modelled."

**Fix.**
- **Phase 1:** build the map library for one basin only.
  - Use a one- and two-dimensional hydraulic model with the agencies' surveyed cross-sections.
  - Use the best national elevation data available, and digitise embankments and roads.
  - Index the library by the main inflows and the downstream sea level (predicted tide plus the national surge forecast).
- **Replace "arrival time" for now.** Use "the hour each warning gauge is forecast to cross its alarm level", which hourly gauge records can score.
- **Defer floodplain arrival times to phase 2,** scored against timed post-flood surveys.

### M4. The radar reference used to score the maps is about as uncertain as the maps

**Where.** Section 6.6: "The maps are checked against Sentinel-1 radar maps of past floods [51] … by the critical success index". Table 1: "Accurate where it looks: a critical success index of 87.3% in northern Thailand in July 2025 [98]".

**Why it is a problem.**
- **87.3% is a best case.** It was scored against reference maps drawn from the same radar images, ignoring the pixels the service excludes.
- **The archive scores much lower.** The archive that "radar maps of past floods" would draw on scored a critical success index of 43.7% for floods.
- **The radar is blind to what matters most here.**
  - It misses short floods.
  - It confuses flooded rice fields with floodwater.
  - It excludes towns by design.
- **One season may give no usable images.** At a 6- to 12-day revisit, and with floods in central Viet Nam lasting one to three days, a season may give no image, or one, near a peak. That is my judgement, and the project should count the image–flood pairs in the archive before setting a target.

**Evidence.** All from the authors' notes (`flood_extent.md`), quoting the proposal's own references [51] and [98].
- **QA report [98]:** "independent reference flood maps were created by applying a semi-automated procedure to the same Sentinel-1 SAR image scenes used by the GFM product", and "All pixels included in the Exclusion Mask (see Table 2) were not considered."
- **Wagner et al. 2026 [51], archive scores:** Table 6 gives the flood class an overall accuracy of 72.0% and a critical success index of 43.7% ("Flood 72.0 ± 0.4 43.7 ± 0.8"). The paper adds: "these results suggest that the accuracy target had not yet been reached for the investigated archive version".
- **Short floods:** "reduced capability to detect smaller and short-lived flood events, particularly in regions with low temporal revisit frequencies".
- **Rice fields:** they "are sometimes included in the reference water maps and sometimes in the flood maps".
- **Towns:** "urban floods are excluded by design".

**Fix.**
- **Score against independent evidence first.** Use past floods with agency flood-mark surveys, surveyed high-water marks or provincial inundation records.
- **Use radar only on like-for-like terms.**
  - Apply its exclusion mask to both maps and add a rice-paddy mask.
  - Compare the forecast map valid at the image time, not the peak map.
- **Report what was possible.** Give the number of usable image–flood pairs before any score.
- **Set the RQ4 target as a range** that allows for the reference's own error.

### M5. Ranking channel changes by "the rise in water level" needs data satellites cannot give

**Where.** Section 6.7:
- "Each week, water and land along each pilot river are mapped from Sentinel-1 radar…"
- "Each change is ranked by how much it could raise flood levels: the hydraulic model is run with the old channel and with the new one, and the rise in water level, together with the people living downstream, sets the rank."
- Figure 1: "Clear channels (dredge, remove blockages)".

**Why it is a problem.**
- **Images do not show the river bed.** Images show the wetted outline at that day's water level. They show neither the bed nor the cross-section, so "the new channel" cannot be put into a hydraulic model without a survey.
- **Small rivers are a few pixels wide.** On rivers under 100 m wide, which most rivers in catchments under 10,000 km² are, a 10–20 m change is one or two 10 m pixels, and it moves with the water level on the image date.
- **In big floods the floodplain matters more.** Most water flows over the floodplain, so roads and embankments matter more than channel width, and the watch does not rank them.
- **"Each week" is not possible from one radar track.** Repeats are every 6 to 12 days, mostly 12 over Southeast Asia by the authors' own reading of the observation map. Mixing tracks creates false change.
- **The biggest changes in central Viet Nam are missing.** Sandbars that close river mouths and shifting linking channels (M3) are not listed.
- **Dredging carries its own risk.** The proposal's own reference [58] shows extraction lowering the bed and destabilising banks.

**Evidence.**
- **Revisit.** Sentinel-1 mission page (authors' notes, S1-10): "a 12 day repeat cycle … for a single satellite. The two-satellite constellation offers a 6 day exact repeat cycle". Wagner et al. 2026 [51] (authors' notes, GFM-46): "Most other land areas are observed every 6 to 12 days".
- **Dredging risk.** Section 2 of the proposal, citing [58]: extraction is "enough to lower the bed and destabilise the banks".

**Fix.**
- **Make the phase-1 watch a screening list.**
  - Report each change with its size in pixels, the water level on the image date and its distance to people and assets.
  - Send the top few for boat or drone survey.
  - Run the hydraulic model only after a survey.
- **Widen what is watched.** Add river mouths and linking channels.
- **Fix the wording.** Use "every 6 to 12 days, from the same track", not "each week".
- **Present dredging as an option, not advice.** Agencies should assess it with sediment studies.

### M6. The forest experiment is not credible as described

**Where.**
- Section 6.7: "a process-based model of each basin, of the kind used in Jambi [61], is run with past and present land cover, and the change in runoff and peak flow is reported for each part of the catchment, with its uncertainty (RQ5)".
- Section 3, RQ5: "run the flow model with past and present land cover".
- Figure 4: "Forest watch … feeds land cover to the river-flow model".

**Why it is a problem.**
1. **The Jambi study did not look at flood peaks.** It used SWAT and measured the direct runoff coefficient and the baseflow index, which describe flow regulation.
2. **A daily model returns what its tables assume.** It will mostly report what its land-cover parameter tables assume.
   - **The real causes are not in land-cover maps.** What makes plantations flood more is compacted soil, roads and drains, and these are not in land-cover maps.
   - **Many parameter sets fit equally well.** So the model's uncertainty will likely exceed the effect of a few percent forest loss.
   - **The wording overclaims.** "Tested, not assumed" (Section 6.7) is therefore not true of this design.
3. **The learned flow model cannot answer RQ5.** RQ5 and Figure 4 run the land-cover change through the flow model of Section 6.5. A model trained on one or two basins has never seen land cover change, so changing that input gives no counterfactual.
4. **It competes for time.** It runs in May–December 2027, alongside everything else.

**Evidence.** Tarigan et al. (2018), *HESS* 22, 581, doi:10.5194/hess-22-581-2018 (opened): the "Soil and Water Assessment Tool (SWAT) model"; indicators "direct runoff coefficient (C) and baseflow index (BFI)".

**Fix.**
- **Drop the learned-model land-cover runs** from RQ5 and Figure 4.
- **In phase 1, deliver a design rather than a result.**
  - Map land-cover change by sub-catchment.
  - Find nested or paired gauges where a before-and-after comparison is possible.
  - Pre-register a phase-2 experiment: an event-based, sub-daily process model, with soil and road scenarios and a range of parameter sets.
- **If one run is kept,** do it in one basin and report it as "how sensitive the model is to its land-cover assumptions".

### M7. Rating curves, record quality and the "no gauges" fallback

**Where.**
- Section 11: "Where records are short, or the curves that turn river levels into flows are out of date [47], forecasts lean on global models and carry more uncertainty, which every briefing states."
- Section 10: "The forecasts can also run on satellite and global data alone; how much accuracy that costs is measured and published".

**Why it is a problem.**
- **Global models do not remove the rating problem.** They forecast flow or return-period status, so expressing them in the agency's levels needs the same rating curve, or a statistical mapping fitted to gauge data.
- **Ratings drift.**
  - When beds are lowered, for example by sand mining, which the proposal documents.
  - During floods, when rising and falling water give different readings for the same flow.
  - At lowland and tidal stations, a single level–flow relation does not exist at all.
- **Records have hidden flaws.** Records also carry datum changes and gaps, and the plan has no step to audit them.
- **The fallback cannot be measured.** Without gauges there is nothing local to train on, no way to express forecasts in the agency's levels, and no way to measure "how much accuracy that costs", because that needs the gauges. The system would then only pass on GloFAS and Flood Hub.

**Evidence.**
- **Sand mining.** Section 2 of the proposal, citing [58]: extraction is "enough to lower the bed and destabilise the banks".
- **Out-of-date ratings.** Bhandari et al. [47] (authors' notes, `literature.md`): "the rating curve has not been updated, making it difficult to effectively evaluate the performance of the global streamflow services".

**Fix.**
- **Ask for the full gauge history in the data agreement:**
  - water-level records;
  - every rating curve with its validity dates;
  - the discharge measurements behind each curve;
  - the datum history;
  - station logs.
- **Audit the data first.** Spend the first two months checking them.
- **Forecast water level directly** where no reliable rating exists.
- **Rewrite the fallback.** Replace the Section 10 sentence with: "If an agency cannot share gauge records by month 2, the basin is replaced; no basin forecast is issued or tested without gauges."

### M8. Real-time data: no latency budget, no plan for outages, and training data unlike live data

**Where.**
- Section 5.2: "On a quiet day this runs once. When a flood is building, it repeats as often as new data arrive, and the person on duty signs each release."
- Section 10: "The data steward flags the gap at once. Briefings say what is missing, the person on duty is alerted, and official warnings stay the reference".
- Section 6.4: "trained on past forecasts against gauge-adjusted satellite rain and the agencies' gauges".

**Why it is a problem.**
- **There is no latency budget.** Delays stack up before a forecast reaches anyone:
  - The 00 UTC ECMWF ensemble is complete at about 07:40 UTC, and its open data are released only then. That is mid-afternoon in Viet Nam and western Indonesia (UTC+7).
  - The GloFAS data store updates from 10:45 UTC (17:45 local).
  - Then come four AI auditors and a human sign-off.

  Where water rises in hours, much of the lead time is gone before release.
- **Gauges fail when they matter most.** Telemetry fails when power and mobile networks fail, and gauges are damaged or destroyed at the peak.
  - A model that uses today's gauge reading must be trained to run without it.
  - Scoring loses exactly the largest floods unless they are surveyed afterwards.
- **Training inputs must match live inputs.** If the model is trained on gauge-adjusted rain or reanalysis soil moisture but run on near-real-time products, its inputs at run time have biases it never learned. The gauge-adjusted rain record arrives 2.5 to 4 months late and is paused after September 2025. Reanalysis soil moisture runs about five days behind.

**Evidence.**
- **When ECMWF data arrive.** ECMWF dissemination schedule (authors' notes, ENS-10): "150 to 360 by 6 07:05 -> 07:40". Open-data page (opened): "IFS data are released at the end of the real-time dissemination schedule. AIFS data are released as soon the data are produced."
- **When GloFAS arrives.** GloFAS data store (authors' notes, GLOFAS-18): "daily, from 10:45 am UTC".
- **How the Thu Bon gauges report.** The automatic network sends data "via Global System for Mobile Communications (GSM)/General Packet Radio Service (GPRS) network" (Nguyen et al. 2021).
- **Gauges destroyed at the peak.** Ludwig et al. (2023), *NHESS* 23, 1287 (opened): "a considerable portion of the streamflow values are reconstructions rather than observations, as many gauges were destroyed during the flood."
- **Data delays.** Authors' notes (`data.md`): "IMERG Final latency: 2.5, 3.5 or 4 months"; ERA5-Land "about 5 days behind".

**Fix.**
- **Budget the time.** Set a latency budget for each product, covering data cut-off, model run, checks, sign-off and delivery. Test it by replaying past floods.
- **Update faster.** Use the 06, 12 and 18 UTC runs, and AIFS, which arrives earlier.
- **Limit the sign-off time.** Set a maximum time for the human gateway in a rising flood and measure it in the trials.
- **Train for missing gauges.** Hide gauge inputs at random during training so the model degrades gracefully (Nearing et al. 2022, *HESS* 26, 5493, doi:10.5194/hess-26-5493-2022).
- **Survey after floods.** Budget high-water-mark surveys so the largest floods stay in the scores.
- **Train on live-like inputs.** Train on archives of the near-real-time products the system will actually use, or show by experiment that swapping them costs little.

### M9. Uncertainty stops at the rain step

**Where.**
- Section 6.5: the flow model "is scored on the whole flow record (the Kling–Gupta efficiency) and on floods: hits, misses and false alarms".
- Section 5.1: the analyst reports "how sure the forecast is".

**Why it is a problem.**
- **Uncertainty is lost after the rain step.** The rain step is probabilistic, but the flow step is described as a single forecast. Nothing says how uncertainty reaches the flows, the maps or the alerts, or how "how sure" is computed and checked.
- **A single five-day forecast is overconfident.** Many agencies act on probabilities, for example a 60% chance of reaching alarm level II.
- **Correcting members one by one breaks their patterns.** It scrambles each member's pattern in space and time unless the members are reordered afterwards.

**Evidence.**
- **A method exists.** Klotz et al. (2022), "Uncertainty estimation with deep learning for rainfall–runoff modeling", *HESS* 26, 1673, doi:10.5194/hess-26-1673-2022 (DOI checked).
- **The check matters.** The proposal's own [46] found GloFAS probabilities "significantly overconfident" in Myanmar, and the same check should apply to the new forecasts.

**Fix.**
- **Carry the ensemble through.** Run the flow model on each corrected rain member, reordered by ensemble copula coupling or the Schaake shuffle, and/or give it a probabilistic output.
- **Check the probabilities.** Score the continuous ranked probability score and reliability for each warning level.
- **Show maps as probabilities.** Show the chance of flooding, not one extent.
- **Publish reliability** alongside the track record.

### M10. The national forecasts and Viet Nam's national scoring standard are missing

**Where.**
- Section 6.5 benchmarks: "against GloFAS and Flood Hub at the same points, and against simply assuming that tomorrow's flow equals today's".
- Section 2: "We found no national flood service in ASEAN that publishes how accurate its forecasts have been."

**Why it is a problem.**
- **The national forecast is the one in use.** A duty officer uses the national forecast. A system that beats GloFAS but not the national forecast adds nothing for that officer, and the methods never test this. Section 5.1 has the analyst compare with "the official warnings", but the methods do not.
- **Persistence is too low a bar.** Beyond day one in a fast river, assuming tomorrow equals today is trivially beaten.
- **Viet Nam already scores its forecasts by a national standard.** Targets that ignore it will not persuade the partner, and the Section 2 wording risks reading as a slight on the partner.

**Evidence.** Circular 46/2024/TT-BTNMT (opened, https://vanban.chinhphu.vn/?classid=1&docid=212619&orggroupid=4&pageid=27160). Its title is "Ban hành Quy chuẩn kỹ thuật quốc gia về đánh giá chất lượng dự báo, cảnh báo khí tượng thủy văn" (national technical standard for assessing the quality of hydro-meteorological forecasts and warnings). It was issued 30 December 2024 and has been in force since 30 June 2025.

**Fix.**
- **Benchmark the official forecasts.** With the agencies' consent, add their archived official forecasts as a benchmark.
- **Add stronger simple baselines.** Include climatology and recession-based persistence.
- **Score by both yardsticks.** Use the national standard as well as KGE, CRPS and event scores.
- **Reword Section 2** to "does not publish", and acknowledge the national scoring.

### M11. Flash floods: the wrong regional system for Indonesia, and the deadliest example lies outside scope

**Where.**
- Section 11: "for these, the system passes on the guidance that the Flash Flood Guidance System already provides [27], rather than duplicating it".
- Section 12: "passes on the guidance that the Southeast Asia Flash Flood Guidance System already provides [27]".
- Section 1 leads with the November 2025 Sumatra disaster: 1,189 dead.

**Why it is a problem.**
- **[27] does not cover Indonesia.** It is the regional centre run by Viet Nam, covering Cambodia, Lao PDR and Thailand. Indonesia is served by a different system, the Southeastern Asia-Oceania Flash Flood Guidance (SAOFFG), with BMKG as regional centre.
- **The guidance is not the project's to pass on.** Its products go to national forecasters, so "passing them on" needs the national service's agreement.
- **The deadliest example is out of scope.** The Sumatra disaster was mainly flash floods and landslides carrying logs, a hazard phase 1 explicitly does not forecast. The headwaters of central Viet Nam's rivers are flashy too.

**Evidence.**
- **Viet Nam's centre.** WMO news, 10 August 2022 (authors' notes, `literature.md`): the Viet Nam-run system "will act as the regional center covering Cambodia, Lao PDR, and Thailand".
- **Indonesia's centre.** Search results for SAOFFG, because the WMO community page returned 404 and ReliefWeb returned 403: "Brunei Darussalam, Indonesia (Regional Centre), Malaysia, Papua New Guinea, Philippines, and Timor-Leste", operational "since August 2020". A BMKG paper is titled "Verifikasi Southeastern Asia-Oceania Flash Flood Guidance (SAOFFG) dalam deteksi kejadian banjir bandang di Indonesia". https://www.balai2bmkg.id/index.php/buletin_mkg/article/view/1 (title only).
- **What happened in Sumatra.** Universitas Gadjah Mada, 2 December 2025 (opened): "The flash floods and landslides that struck West Sumatra, North Sumatra, and Aceh in late November 2025 left an extraordinary trail of destruction"; "Landslide debris, soil, rocks, and tree trunks can dam rivers and create temporary natural blockages."

**Fix.**
- **Cite the right system.** Use SAOFFG for Indonesia, and say the guidance is used through BMKG and the Viet Nam Meteorological and Hydrological Administration.
- **Say what phase 1 cannot do.** State plainly in Sections 1 and 8 that the deadliest floods of 2025 lay outside phase 1's scope.
- **If the Indonesian basin is in northern Sumatra,** say what the system would and would not have done in November 2025.

### M12. The framework leaves out the sea, the dams and the drains

**Where.**
- Section 4, Figure 1: "Rain (rainy season, storms, typhoons) → Runoff (water the land cannot absorb) → River (flow, and what the channel holds) → Flood (water spreads past the banks) → Harm".
- Section 4 also says "the river channels that decide how much water they can carry".

**Why it is a problem.**
- **The sea limits the river.** In estuary towns such as Hoi An, high tide and typhoon surge back water up the river, so the sea decides how much water the river can carry.
- **Dams and embankments steer the water.** They decide when and where the water goes.
- **City drains decide flooding from rain in towns.**
- **What the framework omits, the methods omit.** None of these is in the framework, so none is in the methods. Most flood-prone lowlands in both pilot countries are coastal.

**Evidence.**
- **Surge and waves in the Thu Bon lowlands.** Thai et al. (2023), cited in M3, needed a coupled ocean–wave and hydraulic model for Typhoon Noru.
- **GloFAS maps leave out coastal flooding.** CEMS flood inundation maps (authors' notes, GLOFAS-31): "The data do not account for flooding caused by pluvial or coastal processes."

**Fix.**
- **Redraw Figure 1.** Add "Sea level (tide, surge)" and "Reservoirs and embankments".
- **Handle the tidal reach.** In phase 1, limit flow forecasts to stations above the tidal reach. For stations below it, add predicted tide and the national surge forecast as inputs.
- **Name the gap.** List combined river and coastal flooding as a limitation in Section 11.

---

## Minor issues

### m1. The basin-size rule rests on an old GloFAS evaluation

**Where.**
- Section 6.1: "Size: catchments under about 10,000 km², where GloFAS is weakest [45]".
- Table 1: "GloFAS was calibrated with 250 gauges across all of Asia [94]".

**Why it is a problem.**
- **Old version, small sample.** [45] evaluated GloFAS v2.1, on a grid twice as coarse as today's, with 133 catchments under 10,000 km² worldwide. GloFAS v5, released in July 2026, was calibrated on 1,314 Asian gauges.
- **The selection favours the new model.** Picking basins where the benchmark is weakest biases RQ3 toward a win.

**Evidence.**
- **The old evaluation.** Harrigan et al. 2020 (authors' notes, GLOFAS-33): "skill is lowest for catchments in the three categories < 10 000 km2 with median KGESS = 0.21 (n = 39), 0.4 (n = 41), and 0.42 (n = 53)".
- **The new calibration.** GloFAS v5 calibration page (opened): "5379 calibration points … 1314 in Asia (+1064)".

**Fix.**
- **Date the facts.** Name the GloFAS version in both places.
- **Choose basins on need and data,** not on the benchmark's weakness.
- **Check for in-sample gauges.** Report whether the pilot gauges are among GloFAS v5's calibration stations or Google's training gauges. If they are, the global forecasts there are in-sample.

### m2. The Indonesian trial window may miss the flood season

**Where.** Section 9: "one in Indonesia, where the rainy season runs from about November to March".

**Why it is a problem.**
- **Northern Sumatra has two rainy peaks.** If the basin is in northern Sumatra, where the 2025 disaster struck, rain peaks twice a year. Search summaries of the paper give the peaks as October–November and March–May.
- **The outlook's basis is weakest there.** The sea-temperature link behind the seasonal outlook (Section 6.3) is weakest in this region.

**Evidence.** Aldrian & Susanto (2003), *International Journal of Climatology*, doi:10.1002/joc.950 (abstract opened via OpenAlex):
- "Region B is located in northwest Indonesia from northern Sumatra to northwestern Kalimantan".
- "All three regions show both strong annual and, except Region A, semi-annual variability".
- "In Region B, the ENSO-related signal is suppressed. Except for Region B, there are significant correlations between SST and the rainfall variabilities".

**Fix.**
- **Set the window from the basin's own gauge record.**
- **Allow RQ1 to answer "not predictable" there.**

### m3. The onset evidence for central Viet Nam needs checking

**Where.** Section 6.2, Table 1, citing [90] on onset skill "in Viet Nam".

**Why it is a problem.**
- **The season may differ from the study's.** [90] studied onset over "five climatic subregions of Vietnam" for rain-fed farming. Central Viet Nam's coastal flood season runs September–December and has different causes; I could not confirm the study covers it.
- **The citation omits relevant skill.** The proposal's [93] found "strong forecast skill during … postmonsoon (October–November)" and "considerable skill levels" in Viet Nam (abstract opened), which the proposal's summary leaves out.

**Fix.**
- **Confirm the study's coverage.** Check whether [90] covers the central coast.
- **Define the onset with the agency.**
- **Add a flood-relevant target.** Forecast the number of days above alarm levels, not only the season total.

### m4. The trial cannot measure action

**Where.**
- RQ6: "measure how quickly staff act on alerts".
- Section 9: trial staff "judge them without acting on them".

**Why it is a problem.** The trial forbids the action RQ6 sets out to measure.

**Fix.**
- **Measure what the trial allows.** Measure time to read and the stated intended action.
- **Rehearse past floods.** Replay past floods in a timed tabletop exercise.

### m5. SWOT is listed as a river-flow source without a role

**Where.** Table 1 lists "SWOT satellite water levels" under river flow.

**Why it is a problem.** SWOT measures rivers wider than about 100 m, every few days to weeks. That is of little use for one- to seven-day forecasts in small basins.

**Fix.** Say what SWOT is for, for example checking the slope of the water surface in the hydraulic model.

---

## What is missing, in one list

- **Sub-daily forecasting.** Hourly water levels at the official warning stations (C1).
- **Reservoir operation.** Real-time outflows and reservoir levels, release scenarios and a regulation criterion for choosing basins (C2).
- **A complete hindcast protocol.** Archived forcing, frozen benchmark versions, locked test years and minimum event counts (C3).
- **A latency budget, outage handling and live-like training data** (M8).
- **Ensembles and reliability** from rain through flows to maps (M9).
- **Tides, surge and backwater.** Linking channels, river-mouth sandbars and road embankments in the lowlands (M3, M12).
- **Rating curves.** Their history and uncertainty, and a data audit (M7).
- **Gauge outages at peaks.** Post-flood surveys so the largest floods stay in the scores (M8).
- **Flash and urban floods.** The correct regional guidance system for each country, and plain words about scope (M11).
- **The national benchmark.** Official forecasts as the benchmark, and Viet Nam's national scoring standard (M10).
- **The legal footing for forecasting in Viet Nam** (C4).

## What a credible one-year plan would actually deliver

1. **Months 1–2: agreements, data audit and published rules.**
   - Data agreements covering:
     - hourly water levels with rating histories;
     - reservoir outflows;
     - real-time feeds;
     - the agencies' archived official forecasts.
   - An ECMWF archive agreement with a research fee waiver.
   - The national service named as operator in Viet Nam.
   - A data audit.
   - Three to five forecast stations per basin, above the tidal reach and either above major reservoirs or with live outflow data.
   - The published hindcast protocol and targets, with event counts and a "not enough evidence" outcome.
2. **Months 2–5: build and hindcast the river forecast.**
   - A many-basin model fine-tuned locally, forecasting hourly levels to 72 hours and daily to seven days.
   - A conceptual-model benchmark.
   - Correction of ECMWF's ensemble rain; the AIFS part is experimental.
   - A hindcast for about 2016–2023 against GloFAS reforecasts, Google's reforecasts, persistence and the official forecasts, with confidence intervals and reliability.
3. **Months 6–9: the Viet Nam shadow season.**
   - Run only for water-level forecasts at those stations.
   - Log latency, outages and sign-off time.
   - Send alerts for these products only.
4. **Months 6–10: one basin's flood-map library, kept offline.**
   - Built from a one- and two-dimensional hydraulic model with surveyed cross-sections, embankments and a sea-level boundary.
   - Scored on three to five past floods with independent flood marks and radar images.
   - No live flood-extent alerts in phase 1.
5. **Months 4–10: the channel and forest watch.**
   - A screening list of channel and forest changes, with a field-check list and results.
   - A pre-registered design for the forest experiment in phase 2.
6. **Months 8–12: the Indonesian shadow season.** Run with whatever parts of the chain passed the hindcast.
7. **Month 12: the checkpoint.** Decide on hindcast and live evidence together. Publish every score with its interval, failures included.

That is a smaller promise than the draft, but every part of it can be delivered and checked in twelve months. It would leave the agencies with tested water-level forecasts, a documented dataset and a fair comparison with the global forecasts. Those are the foundations a second phase needs.

---

## Sources, and pages that blocked me

**Opened by me (6 October 2026):**
- Kratzert et al. 2024, *HESS* 28, 4187.
- Tarigan et al. 2018, *HESS* 22, 581.
- Flood Hub API FAQ, and the Flood Forecasting resources page.
- Cohen et al. 2026, EGUsphere preprint.
- ECMWF open-data page, licences page, and the news item on AIFS ENS.
- GloFAS v5 calibration page.
- Circular 46/2024/TT-BTNMT.
- The government news portal article on forecasting licences.
- Nguyen et al. 2020, *Sensors*.
- Ludwig et al. 2023, *NHESS*.
- The Quảng Huế River page on Wikipedia.
- The Universitas Gadjah Mada article.
- Abstracts via OpenAlex: To et al. 2022; Nguyen et al. 2021; Nguyen et al. 2026; Thai et al. 2023; Pham-Thanh et al. 2022; Wanthanaporn et al. 2025; Aldrian & Susanto 2003.
- DOIs checked via Crossref: Gauch et al. 2021, Nearing et al. 2022, Klotz et al. 2022.

**Taken from the authors' own notes** (quotes with URLs and dates in `research/`):
- GloFAS v4 performance, reporting points, data store and reforecast range.
- The GFM quality report and the Wagner et al. 2026 scores.
- FABDEM accuracy.
- Sentinel-1 revisit.
- ECMWF dissemination times and reforecast schedule.
- The AHA Centre's Cau Lau figure.
- The WMO news item on the Viet Nam-run flash-flood centre.

**Found by search only (title or snippet, not opened):**
- Decision 05/2020/QĐ-TTg; the 244-station count comes from press summaries.
- The GRRR reforecast years.
- SAOFFG membership.
- Kuipers et al. 2026.
- The BMKG SAOFFG verification paper.

**Checked and consistent with the sources** (no change needed beyond the notes above):
- GFM's detection of 73 of 104 test floods.
- The 6- to 12-day radar revisit.
- The Harrigan et al. 2020 small-catchment finding, for GloFAS v2.1.
- The 1 July 2025 start of ECMWF's AI ensemble.

**Blocked, not bypassed:**
- WMO community page on SAOFFG: HTTP 404.
- ReliefWeb: HTTP 403.
- IWA Publishing: HTTP 403; the abstract was read via OpenAlex instead.
- PreventionWeb: HTTP 403.
- thuvienphapluat.vn: HTTP 403.
- kttvqg.gov.vn: the address did not resolve.
- BMKG's SAOFFG site: the page rendered blank.
- The University of Maryland copy of Aldrian & Susanto: the address did not resolve.
- NASA ADS: HTTP 405.
- An ADB report: the PDF had no readable text.
