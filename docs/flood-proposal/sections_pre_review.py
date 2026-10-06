# Sections of the flood proposal, in reading order. Citation keys in braces; build_flood.py numbers them.

S.append(("objectives", """## 3. Objectives and research questions

**General objective.** To build, test and deliver an open flood early-warning and prevention system for pilot river basins in ASEAN. It forecasts the rainy season, the rain, the river flow, and where and when floods will reach; it watches rivers and forests from space for changes that raise flood risk; and an ecosystem of AI agents checks, explains and delivers each warning, with a person signing off every release.

**Specific objectives**

1. Forecast when the rainy season starts and how wet it will be in each pilot basin, weeks to months ahead, and test the forecast against past seasons.
2. Forecast rainfall over each basin one to ten days ahead by combining weather forecasts with satellite rainfall, and test it against rain gauges.
3. Forecast river flow at key points one to seven days ahead with a machine-learning model, and test it against river gauges and against the global forecasts that already exist.
4. Forecast which areas will flood and when, and test the maps against satellite radar images of past floods and reported damage.
5. Watch rivers and forests by satellite, including channels that narrow, sandbars, floating vegetation, buildings on riverbanks and forest loss in each catchment, and report the changes that raise flood risk.
6. Build an ecosystem of AI agents that checks the data, challenges every forecast, alerts the right staff, answers their questions and reports each week, month and season, behind a human gateway.
7. Run trial seasons with disaster, water and weather agencies, and measure how well the warnings work and how they are used.

**Research questions, and how each is answered**

| Question | How we answer it |
| --- | --- |
| RQ1. How far ahead can the start and wetness of a rainy season be forecast for each basin? | Compare seasonal forecasts with the seasons that followed, over past years |
| RQ2. Does combining weather forecasts with satellite rainfall improve rainfall forecasts for a basin? | Score both against rain gauges, by lead time and season |
| RQ3. Does a machine-learning river-flow model beat the existing global forecasts in the pilot basins? | Compare it with the global forecasts at the same gauges, on years the model did not learn from |
| RQ4. How well can the extent and arrival time of a flood be forecast? | Compare forecast maps and times with satellite radar maps and reported floods |
| RQ5. Can satellites detect the river changes that matter for floods, and does forest loss change how a basin floods? | Check detected changes against field visits and records; run the flow model with past and present land cover |
| RQ6. Do AI agents make the warnings more reliable and more used? | Plant known errors and count how many the agents catch; score the assistant on question sets written with agency staff; measure how quickly staff act on alerts |"""))

S.append(("framework", """## 4. Framework: from rain to harm, and where the system acts

Rain becomes harm in a chain (Figure 1). Monsoon rains, storms and typhoons fall on a catchment. What the land cannot absorb runs off into the rivers. When a river carries more than its channel can hold, water spreads past its banks and reaches homes, farms, schools and roads.

@@FIG1@@

The system acts on this chain in two ways. It forecasts three links: the rain (when the season starts, and the rain one to ten days ahead), the river flow (one to seven days ahead), and where and when the flood will reach. It also watches two links that people can change: the forests and land that affect how much rain runs off, and the river channels that decide how much water they can carry. Each forecast and each change it reports supports a decision: preparing for the season, guarding forests, clearing channels, and warning and moving people before the water arrives."""))

S.append(("ecosystem", """## 5. The AI ecosystem: agents that check, explain and deliver

A flood forecast helps only if it is right, if the right person sees it in time, and if that person trusts it enough to act. Today that work falls on agency staff, who piece together rain readings, river levels, radar images and bulletins by hand, often at night as the water rises. The UN's Early Warnings for All initiative calls this last step the "last mile": making sure that warnings reach those at risk; its action plan proposes using AI to help {EW4ALLPLAN}. This project builds an ecosystem of AI agents around the forecasts to do that work (Figure 2). Each agent has one job, works from the system's own records, and reports to a person. Nothing reaches anyone until a person has signed it off at the human gateway, and that person is accountable for it (Section 5.3). The agencies with that duty make every decision, and no agent issues a public warning.

An AI agent, here, is a program built on a large language model, the technology behind AI assistants, that can use tools: it can query the system's database, run a check, draft a message or answer a question, and record what it did.

@@FIG2@@

### 5.1 What each part does

| Part | What it does | What it may never do | How it is tested |
| --- | --- | --- | --- |
| Data steward (AI agent) | Checks every dataset as it arrives: late or missing files, rain gauges stuck at zero, river gauges that jump, radar images with gaps, and readings from the wrong place. It combines fixed rules, statistical checks and its own reading, because no single method catches every kind of fault {LEIGH19}. It clears the data, or holds it back and flags the person on duty | Change data without leaving a record | Faults planted in past data |
| Forecast and watch models (machine learning) | Forecast the rainy season, the rain, the river flow, and where and when floods will reach; detect changes in river channels and forests in satellite images (Section 6) | Change without being tested again on the same held-out years | Years, floods and places they did not learn from, against the forecasts that already exist |
| Analyst (AI agent) | Drafts each basin's briefing: where rain and river flow are expected to rise, which areas may flood and when, how sure the forecast is, and how it compares with the official warnings. It pulls every number from the record | Write a number it did not pull from the record | Every figure checked against the record; staff ratings |
| Auditor panel (four AI agents) | Challenges every briefing, alert, report and published score before release, each member from its own angle, because reviewers with different roles catch different errors {CHAN24}: a statistician (numbers and baselines), a hydrologist (does it make sense for this river), a data auditor (sources and gaps) and a wording checker (overclaiming and blame). It also scores every forecast against what happened and reports the skill each week | Let anything with an open flag go out | Errors planted in past briefings |
| Alert agent (AI agent) | Sends each staff member the warnings for their own area and duty, at the time their agency sets, by the channel they use, with the reason and the track record, and logs whether each alert was read and what was done | Issue a public warning, or message anyone who has not signed up | Delivery time, alerts per person per day, staff ratings |
| Q&A assistant (AI agent) | Answers questions such as "Why is this village on the list?" or "How often were warnings like this right?" in English, only from the record, and cites it. It says so when the record has no answer | Answer from outside the record | Question sets written with agency staff |
| River and forest watcher (AI agent) | Each week, reviews what the watch models flagged in the newest satellite images: channels that narrowed, new sandbars, floating vegetation, buildings on the banks, forest loss upstream. It removes false alarms such as cloud shadows, compares each change with earlier images, and ranks the changes by how much they could raise flood risk | Report a change it cannot show in the images | Changes planted in past images; field checks |
| Report writer (AI agent) | Each week, month and season, writes reports for agency managers and ASEAN bodies: how the warnings scored and how they were used, and which river and forest changes need attention, to guide maintenance and land-use decisions. Every figure comes from the record | Write a number it did not pull from the record, or release a report without a person's sign-off | Errors planted in past reports; managers' ratings |
| Person on duty: the human gateway (human) | Reviews the auditor panel's findings and every flag, then signs off, changes or stops each release, and is accountable for what goes out | Be replaced by an agent | How long flags wait, how many prove real, and how many errors get past |
| Managers and agencies (human) | Read the reports, plan maintenance, crews and budgets, and decide what to change | Hand a decision to an agent | Whether reports arrive on time and are used |

### 5.2 How a day runs

1. **As new data arrive,** the data steward checks each input: rain readings, satellite rainfall, weather forecasts and river levels. Anything doubtful is held back and flagged.
2. **The forecast models** run for every basin: rain one to ten days ahead, river flow one to seven days ahead, and the areas likely to flood.
3. **The analyst** drafts each basin's briefing.
4. **The auditor panel** challenges every briefing and alert, and flags its doubts.
5. **The person on duty,** the human gateway, reviews the findings and flags, then signs off the release, changes it, or stops it.
6. **The alert agent** sends each person the warnings for their area.
7. **All day,** the Q&A assistant answers staff questions from the record.
8. **Afterwards,** river gauges and satellite radar images show what happened. Every forecast is scored, and the panel reports the skill each week.

On a quiet day this runs once. When a flood is building, it repeats as often as new data arrive, and the person on duty signs each release. Each week, month and season, the river and forest watcher reviews the new satellite images and the report writer turns the record into reports; the auditor panel checks them, and the person on duty signs them off. In trial seasons, alerts go only to a small group of staff, marked as trials, who judge them without acting on them.

### 5.3 The human gateway: a person signs, and is accountable

Nothing the system releases reaches anyone until a person has signed it off. The person on duty reads the auditor panel's findings and every flag, then approves each release of briefings and alerts, changes it, or stops it; the weekly, monthly and season reports pass the same gate. During the first phase, the person on duty is a trained member of the project team on a published roster, with a named backup; after handover, the agency that runs the system names its own.

That person is accountable for what goes out, and the officials who act on it stay accountable for their decisions, as they are today. An AI agent is never accountable. The design follows the three parts of accountability that the UN's 2026 report on AI in early warning sets out {EW4ALLAI}:

- **Who is responsible.** Every release carries the name of the person who signed it, and the log shows what each agent did to produce it.
- **Who can overrule.** The person on duty can stop or change any agent's output, any agency can set aside any warning, and either can switch an agent off.
- **What happens when it goes wrong.** Anyone affected can ask why a warning was or was not given, and the log answers. Errors are corrected openly and reported as incidents, as ASEAN's guide on generative AI recommends {ASEANAI25}.

This is the human-in-the-loop approach that ASEAN's guide on AI governance and ethics asks of systems whose errors could cause serious harm: the AI recommends and people decide {ASEANAI24}. The guide also warns that people grow used to approving an AI's outputs and miss its occasional error, a tendency found in many studies {PARASURAMAN10}. So the person on duty sees the auditors' doubts, not only their approvals, and how many errors get past the gateway is measured. No agent issues a public warning: only the agencies with that duty do, in line with the World Meteorological Organization's view that national services must remain the authoritative source of public warnings {WMOEC25}.

The assistant's answers are the one exception to the gateway. They go straight to the staff member who asked, marked as AI answers with their sources; the auditors check every answer afterwards, and the person on duty reviews any they flag.

### 5.4 Keeping the AI from making things up

Language models can state plausible falsehoods {HUANG25}, and answering from a system's own records reduces such errors but does not remove them: legal research tools built that way were still wrong 17% to 33% of the time {MAGESH25}. So no single safeguard is trusted on its own. Figure 3 shows the four safeguards that every release passes, the last of them a person.

@@FIG3@@

1. **The AI does not make the forecast.** Tested machine-learning models do. Language models only explain, check and deliver it, because they are unreliable with numbers {RAMESH25}.
2. **Agents write only from the record.** Each agent retrieves what it needs from the shared record and writes from that, not from memory {LEWIS20}. Every number comes from a database query, and briefings, alerts and reports follow fixed formats whose figures are filled in by the queries.
3. **Software checks every figure.** Before a draft goes further, a program, not an AI, checks that every number, date and place in it matches the record, and removes any sentence without a source.
4. **The auditor panel challenges the draft.** Four agents with different roles look for errors, overclaiming and blame. Their doubts become flags.
5. **The human gateway signs it off** (Section 5.3).
6. **The assistant says when it does not know.** It answers only from the record, cites its sources, and is tested on questions the record cannot answer.
7. **Errors are measured, not assumed away.** How often each agent states something its sources do not support is measured before use, after every change of model and each week in live use, and published. Every error that gets through is logged, corrected and reported.

### 5.5 Other rules

- **Reports describe changes, not culprits.** No message names a person, company or community as the cause of a flood, a blocked channel or forest loss.
- **Each agency sets which alerts its staff receive, and how many,** so that warnings do not lose their force by coming too often {LECLERC15}.
- **Everything is logged.** Every input, check, message and answer can be traced and replayed.
- **The language model behind any agent can be replaced.** Agents can run on commercial or open-weight models; each task uses the cheapest model that passes its tests, agency data stay where their owners' agreements say, and every replacement is tested again before use.

### 5.6 Evidence so far

- **Review agents found real problems.** In a pilot on an earlier forecasting study, a fire forecast for Southern ASEAN, seven review agents with different roles checked the study's reported results against its records and code {OS1}. Between them they found more than ten problems that earlier checks had missed, each then confirmed by hand. Several were found by only one agent, and one suspicion proved wrong, which is why the auditors work as a panel and a person confirms what they find.
- **An assistant already answers from published records.** The site that publishes that study runs an AI assistant on its pages {OS1}. It answers visitors' questions from 57 published pages and records any figure in an answer that does not appear in its sources."""))

S.append(("workplan", """## 9. Work plan

Nothing goes live untested (Figure 5). The first phase lasts one year, from April 2027 to March 2028. It builds the system and runs every forecast and every agent through trial seasons against targets set in advance; live use follows only where the targets are met, and all results are published. The pilot basins are chosen with the partner agencies at the start. This plan assumes one in central Viet Nam, where floods peak from September to December, and one in Indonesia, where the rainy season runs from about November to March.

@@FIG5@@

- **Set-up, April and May 2027.** Agreements with the agencies, the choice of pilot basins, and the targets that each forecast and each agent must meet, published before any trial starts.
- **Forecasts, April to August 2027.** The data feeds, and the rain, river-flow and flood forecasts, built and then tested on past years they did not learn from, against the global forecasts that already exist.
- **AI agents, April 2027 to January 2028.** The data steward and the auditor panel come first, so that they check the first trial; then the analyst, the alert agent and the assistant; then the river and forest watcher and the report writer. Each agent is tested on past seasons with planted errors before it joins a trial.
- **River and forest watch, May to December 2027.** Built on archived satellite images and checked against field visits, so that its first reports are ready by January 2028.
- **Trial seasons: Viet Nam, September to December 2027; Indonesia, November 2027 to March 2028.** The system runs every day, and every forecast is scored against what happened. Its warnings go only to a small group of agency staff, marked as trials, who judge them without acting on them. The outlook for each rainy season is issued before the season starts and scored when it ends.
- **Handover and final report, February and March 2028.** Code, methods and results are published openly, and agency staff are trained to run the system.
- **Checkpoint, March 2028.** Each forecast and each agent must meet the targets set at the start. Where they do, live use can start with the next flood season, in a second phase if supported. Where they do not, live use does not start, and the result is published."""))

S.append(("risks", """## 10. Risks and how we manage them

| Risk | How we manage it |
| --- | --- |
| Agencies cannot share river and rain gauge data, or share them late | Data agreements are signed at set-up. The forecasts can also run on satellite and global data alone; how much accuracy that costs is measured and published |
| Clouds hide the ground from optical satellites in the rainy season | Floods and river channels are mapped mainly with radar satellites, which see through cloud; optical images are used when the sky is clear |
| The new forecasts are no better than the global forecasts that already exist | Each forecast must beat them at the same gauges, on years it did not learn from, before it is used. Where it does not, the system passes the existing forecasts on, and its checking, alerting and prevention work still applies |
| Dam releases change river flow at short notice | Release plans are requested from dam operators at set-up. Where they are not shared, forecasts below the dams are marked as less certain |
| False alarms wear down trust | Each agency sets its own alert thresholds and how many alerts its staff receive. Every alert shows its track record, and alerts are trialled before live use |
| An AI agent states something false | Four safeguards, the last a person, check every release (Section 5.4); error rates are measured and published |
| Reports on forest loss or blocked channels are read as blame | Reports describe changes, not culprits (Section 5.5). They go to the agencies first, and the agencies decide what is made public |
| Staff have no time for a new tool | Alerts arrive by the channels staff already use; the trial group is small and trained; staff help design the alerts and reports |
| Staff prefer to ask questions in their own language | In the first phase the assistant answers in English; other languages are added only after they pass the same tests |
| A data feed or a model fails during a flood | The data steward flags the gap at once. Briefings say what is missing, the person on duty is alerted, and official warnings stay the reference |"""))

S.append(("gap", """## 2. What exists today, and the gap

The region already forecasts floods. National services forecast rain and river levels, several push alerts to phones, and global AI forecasts cover every ASEAN country but Singapore. What is missing is the work around the forecasts and upstream of them: watching the river channels that decide how much water a river can carry and the forests that affect how much rain runs off, linking the season ahead to the hours before a flood, publishing how often warnings came true, and turning each forecast into a checked, explained alert for the person who must act.

| Need | What exists today | What is missing | What we add |
| --- | --- | --- | --- |
| Knowing how wet the season will be | ASEAN's climate centre issues consensus outlooks of seasonal rainfall, with a statement on when the monsoon starts {ASEANCOF26}. Indonesia's weather agency, BMKG, forecasts the start and peak of the rainy season for each of its season zones {BMKGONSET26}. The EU's GloFAS gives outlooks of river flow up to seven months ahead {GLOFASMV} | We found no national service that publishes how accurate its onset forecasts have been. The outlooks describe rain or river flow, not the floods that could follow | An outlook for each pilot basin of when the rains start and how wet the season will be, scored at the end of every season |
| Rain in the coming days | BMKG issues impact-based forecasts up to ten days ahead, down to village level, and AI nowcasts one to six hours ahead {BMKGIBF26}; Viet Nam's forecasting service uses machine learning for short-range rain forecasts {VNMST25}. The Mekong River Commission (MRC) and a WMO system led by Viet Nam give flash-flood guidance {MRCFFG, SEAFFGS22} | We found no national service that publishes how often its rain-driven flood warnings came true | Rain forecasts for each pilot basin, one to ten days ahead, scored against rain gauges |
| River flow and flood warnings | The MRC forecasts water levels at 22 points on the Mekong every day of the wet season {MRCFF}. Malaysia's national flood forecasting programme forecasts monsoon floods seven days ahead and warns agencies two days ahead; in 2022 it ran in three river basins, with 74 planned by 2030 {JPS22}. Indonesia's Citarum system gives real-time flood predictions {CITARUM25}. Google's Flood Hub forecasts river floods up to seven days ahead with AI, in every ASEAN country but Singapore {FLOODHUBCOV, GOOGLEFF}, and GloFAS maps the skill of its forecasts for each river point {GLOFASMV} | We found no national flood service in ASEAN that publishes how accurate its forecasts have been. Flood Hub's pages give no scores for individual countries {GOOGLEFF}, and GloFAS measures its skill against its own simulated river flows, not against gauges {HARRIGAN23} | Forecasts for each pilot basin, tested against the agencies' own gauges and compared in the open with GloFAS and Flood Hub at the same points |
| Where and when the water will reach | GloFAS and Flood Hub forecast flood extent {GLOFASMV, GOOGLEFF}. Thailand's new One Map, reported on 6 October 2026, uses AI and states within how many hours water will reach an area {ONEMAP26}. Copernicus maps flooded land from every Sentinel-1 radar image, after the fact {GFMOPENEO} | We found no service that links the season ahead, the rain, the river flow and the flood's reach and timing in one chain, tested in each basin | One chain from the season ahead to the hours before a flood, each link scored against what happened |
| Rivers that can carry the water | Thailand's space agency, GISTDA, maps water hyacinth and other obstructions in rivers from satellite images, so that agencies can dredge before the flood season {GISTDA25} | We found no service that tracks channel narrowing, sandbars or buildings on riverbanks from satellite images to assess flood risk | A regular satellite watch of each pilot river: where channels narrow, sandbars grow, plants block the flow or buildings encroach, ranked by how much each could raise flood risk |
| Land that soaks up rain | Forest loss is mapped every year worldwide from satellites {HANSEN13}. GloFAS uses land use only to estimate a flood's impact {GLOFASMV} | We found no flood forecasting or warning service in the region that uses forest loss in a catchment as a sign of rising flood risk | Forest loss upstream of each pilot river, reported with its possible effect on floods and tested in the flow model |
| Getting warnings to people | Many services push alerts: BMKG by mass text message {BMKGIBF26}, Viet Nam's disaster authority by phone notifications based on location {VNDMS26}, Thailand by cell broadcast {DDPMCB26}, Cambodia's EWS1294 by voice call, text, Telegram, radio and village loudspeakers {EWS1294}, and Google through Search, Maps and Android {GOOGLEFF} | We found no alert that comes with a record of how often such warnings came true | An alert agent that sends each staff member the warnings for their own area and duty, with the reason and the track record |
| Answering questions | Websites, bulletins and apps. The MRC's One Mekong app has AI features {MRCCEO25} | We found no flood service in ASEAN with an AI assistant that answers questions about its forecasts | An assistant that answers staff questions from the system's own records, in English, with its sources |

**What research has shown**

- **AI forecasts of river flow work well where data are rich.** A deep-learning model trained on 531 catchments in the United States forecast flow in catchments it had never seen better than models calibrated for each one {KRATZERT19}, and stayed accurate for extreme floods left out of its training {FRAME22}. Google's global model, tested on gauges it had not learned from, forecast extreme flows five days ahead about as reliably as GloFAS describes the same day {NEARING24}.
- **They are weaker where the region most needs them.** In Asia, Google's model was not significantly better than GloFAS for floods expected once in 5 or 10 years. It did better in smaller basins than in larger ones, and its authors note that the countries with the least river data are the hardest to forecast well {NEARING24}. GloFAS's simulations of river flow were poor in patches that include Thailand, and weakest in catchments under 10,000 km² {HARRIGAN20}. In Myanmar, where observations exist, its probabilities were significantly overconfident {MACLEOD21}. In Cambodia, the curves that turn river levels into flows are out of date, which makes even checking the global forecasts hard {BHANDARI23}.
- **Satellite rain is reliable over a month, less so over a day or an hour.** Against Indonesian gauges, the satellite rain product GPM IMERG matched monthly rain well, daily rain moderately (correlation 0.39 to 0.44) and hourly rain poorly, and it generally overestimated rain {RAMADHAN22}. During typhoons in the Philippines, near-real-time products disagreed at the peaks: GSMaP overestimated, while IMERG and PERSIANN considerably underestimated {ARYASTANA22}.
- **Radar sees floods through cloud, but not everywhere or every day.** Open floodwater is mapped automatically with acceptable accuracy, but floods under vegetation and in cities are not yet mapped reliably {SHEN19}. Copernicus's Global Flood Monitoring service typically delivers maps within five hours of an image, yet a significant share of floods goes undetected because no satellite passes at the right time {WAGNER26}.
- **Rivers change, and on large rivers the changes can be seen from space.** Over 37 years, 37% of the world's river stretches wider than 90 m showed significant trends in width {FENG22}. Satellite images have mapped bank erosion along the Mekong in Cambodia {THA22}, sandbars on the lower Mekong {LI24}, water hyacinth on the Saigon River with 91% accuracy {JANSSENS22}, and sand mining from barges on the Mekong and the Ayeyarwady {HACKNEY21, GRUEL21}. On the lower Mekong, extraction far exceeds the river's natural sand supply, enough to lower the bed and destabilise the banks {HACKNEY20}. But 30 m Landsat images cannot reliably measure width changes on rivers narrower than 90 m {FENG22}, and Southeast Asia is among the cloudiest regions on Earth, which limits optical images in the rainy season {WILSON16}.
- **Forests and floods: the evidence is mixed.** In Peninsular Malaysia, converting inland forest to oil palm and rubber increased the number of days flooded in the wettest months {TANSOO16}, and in Jambi, Sumatra, more forest meant less rain turning quickly into runoff {TARIGAN18}. Across countries, one study linked forest loss to more floods {BRADSHAW07}, but a re-analysis found that population density explained far more of the reported floods {VANDIJK09}, and field evidence shows that part of the disagreement comes from how floods are compared, with forested and cleared catchments behaving alike at the highest flows {BATHURST20}. Paving over land does raise flood peaks: in the United States, by about 3.3% for each percentage point of a catchment paved or built over {BLUM20}.
- **Flash floods are the hardest case.** Better rain forecasts have stretched flash-flood lead times to about six hours, but unknown future rain remains the largest source of error {HAPUARACHCHI11}. Flash floods have become Malaysia's most frequent natural disaster {MAQTAN22}. The Flash Flood Guidance System already serves more than 60 countries {GEORGAKAKOS22}, including Southeast Asia through the regional centre led by Viet Nam {SEAFFGS22}.
- **AI agents are beginning to enter early warning.** A 2026 report for the UN's Early Warnings for All initiative cites China's MAZU agent for multi-hazard early warnings and recommends keeping human oversight for life-safety decisions {EW4ALLAI}.

The gap is not another flood forecast: AI forecasts already cover the region. It is prevention, by watching the rivers and forests that shape floods; one chain from the season ahead to the hours before a flood, tested in the open in each basin; and the work that turns forecasts into action, checked, explained and delivered, with a person accountable for each release."""))


S.append(("background", """## 1. Background

Floods are the most common disaster on record in Southeast Asia, and 13% of ASEAN's people and USD 926 billion of its capital stock are exposed to them {ASEANAA22}. Losses can reach national scale. Thailand's 2011 floods affected more than 13 million people, killed more than 680 and caused USD 46.5 billion in damage and losses {WBTHAI12}. Their damage alone was greater than the World Bank's estimate of the damage that all ASEAN members together could expect from every hazard once in 100 years {WBDRFI12}.

The last two years have been severe. In September 2024, Typhoon Yagi and the monsoon affected over 5 million people in five ASEAN countries and killed 701 {AHAAR24}. In late October 2025, a station on Bach Ma Peak in central Viet Nam recorded 3,211 mm of rain in less than four days, and the Thu Bon River passed its 1964 record {AHAVN25OCT}; a month later, floods in central Viet Nam left 102 people dead or missing and flooded 202,567 houses {AHAVN25NOV}. In late November 2025, floods and landslides in Aceh, North Sumatra and West Sumatra killed 1,189 people, by Indonesia's count of 12 January 2026 {ANTARA26}, while floods in southern Thailand killed 168 and affected 2.9 million {AHASENYAR25}. Across ASEAN that month, disasters affected 23.22 million people, 5.3 times the five-year average, and floods made up 67.5% of all events {AHANOV25}. This year, floods have affected 4.1 million people in Bangkok and 47 provinces of Thailand since 16 September, as of 5 October {AHAWDU26}, and 414,450 people in Lao PDR, with losses of about USD 224.7 million {AHALAO26}.

Reported floods in the region have risen over the past 30 years, though part of the rise reflects better reporting {ASCC25}. The IPCC finds no consistent trend in observed rainfall across Southeast Asia, but projects more heavy rain over much of Asia, and higher, longer floods in the Mekong Delta from climate change, land subsidence and local human activity {IPCC21ASIA}.

Warnings reduce these losses when they arrive in time and people act on them. Europe's flood alert service was estimated to return about 400 euros for every euro invested, assuming that every alert was acted on {PAPPENBERGER15}. In a randomized trial in Bihar, India, reported in a working paper, villages that received alerts based on AI flood forecasts, passed on by volunteers, prepared better and cut household medical costs by 30% {JAGNANI24}. Forecasts alone are not enough: ASEAN's framework on anticipatory action notes that "an increased availability of forecasts does not always lead to adequate and timely action" {ASEANAA22}.

ASEAN has made early warning a shared duty. Its disaster agreement, AADMER, commits its members to establish, maintain and periodically review early warning arrangements, and to cooperate in monitoring hazards that cross borders {AADMER05}. Its work programme for 2026 to 2030 makes risk assessment, monitoring and early warning the first of its five priority programmes {JAIFPP1}, and ministers committed in 2025 to invest in "innovative technologies for end-to-end multi-hazard early warning systems" {AADMER20}. ASEAN's framework on anticipatory action pictures "impact-based forecasting using AI and big data" {ASEANAA22}, and the Mekong River Commission's plan for 2026 to 2030 makes "enhancing data, monitoring, and predictive capabilities for decision support" one of its five core areas {MRCPLAN25}. This project puts that vision into practice for floods, under the call's second category, AI for Space, Earth, Ocean and Climate Intelligence {ASTIF}."""))

S.append(("new", """## 7. What is new

We found no flood service in the region, national or global, that combines a regular satellite watch of river channels and forests, forecasts linked from the season ahead to the hours before a flood and tested in the open for each basin, alerts to staff with their track record, and an assistant that answers questions about them. Two things set it apart: prevention upstream of the flood, and an ecosystem of AI agents that checks, explains and delivers every forecast, with a person accountable for each release.

| What this system adds | What exists today | Why it matters |
| --- | --- | --- |
| A satellite watch of river channels: narrowing, sandbars, plants blocking the flow and buildings on the banks, compared over time and ranked by flood risk | GISTDA maps water hyacinth so that agencies can dredge {GISTDA25}, and research has mapped such changes on large rivers {THA22, LI24, JANSSENS22}. We found no service that tracks them for flood risk | Agencies can clear or protect the stretches that matter most before the season |
| Forest loss upstream, reported with its likely effect on runoff in each part of a catchment, and tested in the flow model | Forest loss is mapped every year {HANSEN13}. We found no flood service that uses it as a sign of rising flood risk | Land-use and restoration decisions can weigh flood risk with evidence from each basin, where the global evidence is mixed {VANDIJK09, BATHURST20} |
| One chain from the season ahead to the hours before a flood | Seasonal outlooks {ASEANCOF26, BMKGONSET26}, river forecasts {GLOFASMV, GOOGLEFF} and, in Thailand, arrival times {ONEMAP26}. We found none that links them and tests them in each basin | Agencies plan the season and act in the days before a flood from one consistent picture |
| Forecasts tested in the open in each pilot basin, against the agencies' own gauges, and compared with GloFAS and Flood Hub at the same points | GloFAS maps its skill against its own simulated river flows, not gauges, and Google publishes global scores {HARRIGAN23, NEARING24}. We found no national service that publishes its accuracy, and the global forecasts are weakest in parts of the region {HARRIGAN20, MACLEOD21} | Agencies can choose the best forecast for each river and weigh each warning by its record |
| AI agents that check every input and challenge every forecast, alert and report before release, with every check recorded | Data and forecasts are checked by hand, and satellite rain and global forecasts carry known errors in the region {RAMADHAN22, MACLEOD21} | Errors can be caught before they reach staff: in a pilot on an earlier study, review agents found more than ten problems that earlier checks had missed (Section 5.6) |
| Warnings sent to each staff member for their own area and duty, with the reason and the track record | Public alerts by text message, app, cell broadcast, loudspeakers and Android {BMKGIBF26, VNDMS26, DDPMCB26, EWS1294, GOOGLEFF}. We found none with a record of how often such warnings came true | Staff see what concerns them, and how far to trust it, without searching |
| Answers to staff questions from the system's own records, with sources | Bulletins, websites and apps. We found no flood service in ASEAN with an assistant that answers questions about its forecasts | Staff can ask "Why is this village on the list?" and get an answer with its sources |
| Weekly, monthly and season reports: how the warnings scored and were used, and which river and forest changes need attention | Situation updates during and after floods {AHAVN25OCT}, and a record of disasters after they happen {AHADMA} | Managers see whether warnings work, and where to act before the next season |
| One open method that any country can run and check | Each country's own systems and scales | Results compare across borders |

**Why it is strong**

- **It answers the call and ASEAN's plans.** It applies AI to satellite and climate data for a hazard that crosses borders, the focus of the call's second category {ASTIF}, and serves "environmental and disaster resilience", a target domain of ASEAN's plan for science, technology and innovation for 2026 to 2035 {APASTI}. It is consistent with AADMER's commitment to early warning {AADMER05}, the first priority programme of AADMER's work programme for 2026 to 2030 {JAIFPP1}, and ministers' 2025 commitment to "innovative technologies for end-to-end multi-hazard early warning systems" {AADMER20}. It puts into practice the vision of "impact-based forecasting using AI and big data" in ASEAN's framework on anticipatory action {ASEANAA22}, and it follows the World Meteorological Organization's line that AI should complement existing forecasting, with national services the authoritative source of warnings {WMOEC25, WMOCG25}.
- **It works upstream of the flood.** Forecasts warn of the water; the river and forest watch shows where people can reduce it, before the season, by clearing channels, protecting banks and guarding the forests that matter most.
- **It builds on what exists.** It uses GloFAS, Flood Hub, Copernicus's flood maps and the Flash Flood Guidance System rather than rebuilding them, adds to Thailand's new One Map rather than competing with it, and works through the agencies with the duty to warn, including the Mekong River Commission, whose forecasts serve its members' national warning systems {MRCABOUT}.
- **It is honest about what is known.** Targets are set before any trial, every result is published, misses included, and the effect of forest loss is tested in each basin rather than assumed.
- **A person is accountable for every release.** AI agents check and draft, but a named person signs off everything that goes out (Section 5.3). No AI is ever accountable.
- **The timing is right.** November 2025 was the region's worst disaster month in five years {AHANOV25}, floods are still affecting millions this season {AHAWDU26}, and both AADMER's work programme and the Mekong River Commission's strategic plan begin their 2026 to 2030 cycles {JAIFPP1, MRCPLAN25}.
- **It is cheap to run and open.** All its data are free, its code and results are published, and the agents' language-model costs are measured from the first trial."""))

S.append(("impact", """## 8. Impact

**Who benefits**

- **Disaster, water and weather agencies in the pilot basins:** tested forecasts for each basin, alerts for each staff member's area, answers to their questions, and reports on how the warnings performed.
- **People living along the pilot rivers:** earlier and better-targeted warnings and preparation, delivered through the agencies with the duty to warn.
- **River and land managers:** a ranked list of channel and forest changes to act on before the rains.
- **ASEAN and Mekong bodies:** the AHA Centre, which monitors hazards and shares information across the region {AHADMA}, and the Mekong River Commission, whose forecasts serve its members' national systems {MRCABOUT}, gain an open, tested method they can extend to other basins.

**What changes**

- **From forecasts to action:** each alert reaches the person responsible for an area, with its reason and its record.
- **From response to prevention:** channel and forest changes are found and ranked before the season, so maintenance and land-use decisions can come first.
- **From trust to evidence:** every forecast's record is published, so agencies can choose the best forecast for each river and weigh each warning by how often similar ones came true.
- **Across borders:** one open method that any ASEAN member can run and check, starting with Viet Nam and Indonesia.

**Why it is worth doing**

Floods are the region's most common disaster {ASEANAA22}, and a single bad season can cost a country tens of billions of dollars {WBTHAI12}. Warnings repay their cost many times over where people act on them {PAPPENBERGER15}, and alerts based on AI forecasts improved preparation in a randomized trial in India {JAGNANI24}. In the Lower Mekong alone, a planning scenario of ASEAN's joint disaster response plan projects transboundary flooding that would affect more than 8.8 million people {ARMOR5}.

We do not claim lives or money saved from a trial year. The first phase measures what can be measured: how often warnings were right, how early they came, whether staff read and acted on them, and which river and forest changes agencies addressed. The lasting results are open code, methods and results; trained agency staff; data-sharing agreements; a tested template for other basins; and, if the checkpoint is passed, a live service in a second phase."""))

S.append(("limits", """## 11. Limitations

- **One year, one trial season per country.** A single season may be unusually wet or dry, so its scores carry wide uncertainty. They are published with that uncertainty, and a second phase would add seasons.
- **River floods, not every flood.** The first phase forecasts river floods in the pilot basins. Flash floods in small, steep catchments and floods from overwhelmed city drains rise faster than daily forecasts allow {HAPUARACHCHI11, CHITWATKULSIRI23}; for these, the system passes on the guidance that the Flash Flood Guidance System already provides {SEAFFGS22}, rather than duplicating it.
- **What satellites cannot see.** Radar misses floodwater under forest canopy and between buildings {SHEN19}, and floods that come and go between satellite passes {WAGNER26}, so the maps used to score the forecasts are incomplete there. Clouds often block optical images in the rainy season {WILSON16}. Width changes on rivers narrower than about 90 m cannot be measured reliably from 30 m images {FENG22}. Sentinel-2's 10 m images do better {THA22}, but no satellite image shows a blocked culvert, a clogged drain or silt building up on a river bed; these need field checks and boat surveys {HACKNEY21}.
- **Forest loss is a risk factor, not a proven cause.** The effect of forest loss on large floods is still debated {VANDIJK09, BATHURST20}. The system reports forest loss as a factor to watch and tests its effect in each pilot basin (RQ5); it never says that forest loss caused a particular flood.
- **Gauges limit what can be tested.** Machine-learning flow models learn from gauge records. Where records are short, or the curves that turn river levels into flows are out of date {BHANDARI23}, forecasts lean on global models and carry more uncertainty, which every briefing states.
- **Satellite rain is imperfect.** Satellite rain products over- or underestimate heavy rain {RAMADHAN22, ARYASTANA22}, so the forecasts use rain gauges wherever agencies share them.
- **Dams change rivers at short notice.** Where operators do not share release plans, forecasts below dams are less certain, and are marked as such.
- **AI errors are reduced, not removed.** The safeguards in Section 5.4 lower the rate of AI errors but cannot bring it to zero, which is why a person signs off every release.
- **English only, for now.** In the first phase the assistant answers in English."""))

S.append(("qa", """## 12. Questions and answers

### The forecasts and the watch

**How accurate will it be?**

We do not know yet, and we will not claim a number before the trials: no version of this flood system has been built. Research shows that AI forecasts of river flow can match or beat the best global systems where data are rich {KRATZERT19, NEARING24}, but they are weaker in the large, data-poor basins common in the region {NEARING24, HARRIGAN20}. So every forecast is tested on past years it did not learn from, at the agencies' own gauges, against GloFAS and Flood Hub at the same points, and against targets set before the trials. The results are published, including where it loses.

**Why not just use Google's Flood Hub or GloFAS?**

We use them. They already cover the region {FLOODHUBCOV, GLOFASMV}, and the system passes them on and is compared with them. What they do not do is publish scores for each country's rivers {GOOGLEFF}, watch the channels and forests upstream, bring each warning to the staff member responsible with its track record, or answer staff questions. Where our forecast does not beat theirs on a river, the system uses theirs.

**Can satellites see whether a river is clogged?**

Partly. On rivers wide enough to be seen, satellite images show channels that narrow, sandbars that grow, floating plants such as water hyacinth, and sand mining {FENG22, LI24, JANSSENS22, HACKNEY21}. They cannot show a blocked culvert, a clogged drain or silt on a river bed, and width changes on rivers narrower than about 90 m are not reliable from 30 m images {FENG22}. For those, the watcher flags stretches for field checks.

**Does deforestation cause floods?**

Evidence from Peninsular Malaysia and Sumatra shows that replacing forest with plantations can increase runoff and flooding {TANSOO16, TARIGAN18}. Whether forest loss makes the largest river floods worse is still debated {VANDIJK09, BATHURST20}. So the system reports forest loss as a factor to watch, tests its effect in each pilot basin (RQ5), and never says that forest loss caused a particular flood.

**Why Viet Nam and Indonesia?**

The call asks for at least two ASEAN countries {ASTIF}. The flood seasons of central Viet Nam (September to December) and of much of Indonesia (about November to March) fall at different times, so one year can hold a full trial season in each, and both countries suffered deadly floods in late 2025 {AHAVN25OCT, ANTARA26}. The pilot basins are chosen with the agencies at the start (Section 9).

**What about flash floods and floods in cities?**

They rise too fast for daily forecasts {HAPUARACHCHI11, CHITWATKULSIRI23}. The first phase focuses on river floods, and passes on the guidance that the Southeast Asia Flash Flood Guidance System already provides {SEAFFGS22} rather than duplicating it.

**How far ahead will warnings come?**

The aims are the rainy season weeks to months ahead, rain one to ten days ahead and river flow one to seven days ahead (Section 3). How far ahead a forecast is still useful differs by river, so the trials measure the lead time at which each forecast still beats the alternatives, and that is what the system promises.

### The AI agents and the human gateway

**Why are AI agents needed at all?**

Because the hard part of a flood warning is often the work around the forecast: checking dozens of data feeds, writing a briefing for each basin, getting it to the right person at night, and answering their questions. ASEAN's framework on anticipatory action notes that more forecasts do not always lead to timely action {ASEANAA22}. The agents do that work around the clock, and a person signs off what goes out.

**What stops an agent from making things up?**

Four safeguards on every release: drafts written only from the record, a software check of every figure, a panel of four AI auditors, and a person who signs it off (Section 5.4). Error rates are measured and published, because no safeguard removes errors entirely {MAGESH25}.

**Who is accountable if a warning is wrong or missed?**

The person on duty who signed the release is accountable for what went out, and the agencies remain accountable for their decisions, as they are today. No AI is ever accountable (Section 5.3). Every release carries the signer's name, and the log shows what each agent did.

**Will the system issue public warnings?**

No. Only the agencies with that duty do. The system gives their staff tested forecasts, briefings and alerts; they decide what to tell the public.

**Why does the assistant answer only in English?**

Because it must be tested before it is trusted, and the first phase has the time and the question sets to test one language well. Other languages are added only after they pass the same tests.

**What will the language models cost?**

Each task uses the cheapest model that passes its tests, and the costs are measured from the first trial and published.

### Use, data and governance

**Who owns the data?**

Agencies keep their data, which stay where their owners' agreements say (Section 5.5). Results built from open data, and the methods and code, are published.

**Will reports blame companies or communities for floods?**

No. Reports describe changes, not culprits (Section 5.5). Findings on forest loss or blocked channels go to the agencies first, and they decide what is made public.

**What do agencies need to provide?**

River and rain gauge records where they can share them, a small group of staff to trial the alerts, and their judgement on what helps. The system can run on satellite and global data alone, at a measured cost in accuracy (Section 10).

**What happens after the first year?**

At the March 2028 checkpoint, each forecast and each agent must meet the targets set at the start. Where they do, live use can start with the next flood season, in a second phase if supported; where they do not, live use does not start, and the result is published (Section 9).

**How does this fit with the AHA Centre and the Mekong River Commission?**

It is built to complement them. The AHA Centre monitors hazards and shares information across ASEAN {AHADMA}, and the Mekong River Commission's forecasts serve its members' national systems {MRCABOUT}. The project offers both an open, tested method they can use and extend; on the Mekong itself, the system would use the Commission's forecasts rather than replace them.

**Has any of this been tried?**

The flood system has not been built yet. The AI ecosystem has been piloted on an earlier forecasting study: seven review agents found more than ten problems that earlier checks had missed, and an assistant already answers questions from published pages (Section 5.6) {OS1}."""))

S.append(("methods", """## 6. Methods

The methods follow the chain in Figure 1. Data are checked as they arrive (Section 5.1) and turned into forecasts and change reports, and every model is tested on years it did not learn from before any trial (Figure 4).

@@FIG4@@

### 6.1 Pilot basins

Two pilot basins are chosen with the partner agencies in the first two months, one in central Viet Nam and one in Indonesia (Section 9). The choice weighs:

- **Harm:** floods that recur and cost lives and livelihoods, such as those on the Thu Bon, which passed its 1964 record in October 2025 {AHAVN25OCT};
- **Records:** at least ten years of daily river and rain gauge data that the agencies can share for the project;
- **Size:** catchments under about 10,000 km², where GloFAS is weakest {HARRIGAN20};
- **Visibility:** river stretches wide enough to be watched from space (Section 6.7), and forest change upstream;
- **Use:** an agency ready to name staff for the trial.

### 6.2 Data

All data are free and open, except the agencies' own gauge records, which are used under data-sharing agreements. Global archives of river records cannot be passed on {GRDCPOLICY}, so the agencies' records are the core of the project. Table 1 lists the main sources and what is known about their reliability in the region.

**Table 1. Main data sources and how reliable they are**

| What it measures | Main sources | How often | How reliable it is in the region |
| --- | --- | --- | --- |
| Rain that has fallen | Satellite rain from NASA (IMERG) and JAXA (GSMaP); the agencies' rain gauges | Every 30 minutes to an hour, available hours to months later | Good at telling rain days from dry ones, weak on amounts: against Indonesian gauges, IMERG correlated 0.39 to 0.44 by day and 0.03 to 0.28 by hour {RAMADHAN22}. In northern Viet Nam, no product caught days of 100 mm well {NOI26}. NASA advises adjusting with regional gauges {IMERGFAQ}, and the gauge-adjusted IMERG best reproduced flood peaks in Vietnamese basins {TRAN23} |
| Rain forecast | ECMWF's ensemble and its machine-learning model, both open since October 2025 {ECMWFOPEN}; NOAA's forecasts as a second opinion | Several times a day, up to 15 days ahead | ECMWF verifies its rain forecasts only outside the tropics {ECMWFTM938}, and its model underestimates rain on mountains {ECMWFISSUES}, so the forecasts are corrected and scored for each basin |
| The season ahead | ECMWF's sub-seasonal and seasonal forecasts; Copernicus multi-model seasonal forecasts; sea temperatures | Weekly to monthly | In Viet Nam, ECMWF forecasts of rainy-season onset correlated 0.60 to 0.99 with the observed dates up to 40 days ahead, and beat climatology up to about 28 to 35 days {PHAMTHANH22}. In Indonesia, onset dates were predictable from July sea temperatures {MORON09}, while wet-season totals have been called "inherently unpredictable" {HAYLOCK01}. In mainland Southeast Asia, seasonal skill was limited to the first month {WANTHANAPORN25} |
| River flow and level | The agencies' river gauges; GloFAS and Flood Hub forecasts; SWOT satellite water levels | Hourly to daily; SWOT every few days to weeks | GloFAS was calibrated with 250 gauges across all of Asia {GLOFASCAL}, and scores its skill against its own simulation {HARRIGAN23}. SWOT measures rivers wider than about 100 m {FU24} |
| Flooded areas | Sentinel-1 radar, which sees through cloud; Copernicus Global Flood Monitoring maps {GFMOPENEO}; the Global Flood Database of past floods {TELLMAN21} | Each place every 6 to 12 days, with the two Sentinel-1 satellites now in orbit {ESAS1A, WAGNER26} | Accurate where it looks: a critical success index of 87.3% in northern Thailand in July 2025 {SCHERF26}. But it excludes 71.1% of Asia's land, and cities by design, and in 2022 to 2024, with one satellite, it detected 73 of 104 test floods worldwide {WAGNER26} |
| River channels | Sentinel-2 (10 m, every 5 days) and Landsat (30 m, since the 1980s); Sentinel-1 radar | Weekly to yearly | Bank lines from Sentinel-2 were within 4 to 6 m on the Mekong {THA22}. Cloud limits optical images: the Chao Phraya had five usable Sentinel-2 images from July to December 2024 {HAGENBEEK26}. Width changes on rivers narrower than 90 m are not reliable from Landsat {FENG22} |
| Forest and land cover | Hansen global forest change {HANSEN13}; JRC tropical moist forests {VANCUTSEM21}; RADD radar alerts for insular Southeast Asia {RADDWUR} | Weekly to yearly | "Loss" in the Hansen maps "does not equate to deforestation" {GFWLOSS}. The JRC maps are 89.0% accurate in Asia {JRCTMF}. Radar alerts caught 63% of forest disturbance in Sumatra {BALLING24} |
| Terrain | Copernicus elevation model; FABDEM, with trees and buildings removed {HAWKER22}; river networks from MERIT Hydro and HydroSHEDS | Fixed | Open elevation models show the tops of trees and buildings unless corrected {HAWKER22}, so flood depths use the corrected model |
| People and assets | WorldPop and JRC population grids; open building footprints | Yearly | Used to say who lives in each forecast flood area |
| Flood impacts | The agencies' disaster records; ADINet {AHADMA} | Per event | Used to check forecasts against harm; small events are often missing |

Some sources carry non-commercial licences, such as FABDEM {FABDEMREADME} and the Global Flood Database {GFDEE}; they are used only as those licences allow. The satellites and datasets also change: Sentinel-1A retired in June 2026 {ESAS1A}, and the main record of satellite rain (IMERG Final) stopped in September 2025 while its next version is prepared {IMERGV08}. The data steward tracks such changes, and every model is scored again when an input changes.

### 6.3 The rainy season (objective 1)

For each basin, the start of the rainy season, by each agency's own definition, and the season's total rain are forecast weeks to months ahead. The models correct ECMWF's sub-seasonal and seasonal forecasts to each basin's past seasons, and add sea temperatures, which have predicted onset in Indonesia {MORON09}. The outlook is tested on past seasons, each held out in turn, against climatology and the agencies' own outlooks, and every outlook states how sure it is. Where a basin's season proves unpredictable, as wet-season totals in Indonesia may be {HAYLOCK01}, the system says so rather than issue a forecast.

### 6.4 Rain, one to ten days ahead (objective 2)

ECMWF's ensemble and machine-learning forecasts, with NOAA's as a second opinion, are corrected for each basin by a machine-learning model trained on past forecasts against gauge-adjusted satellite rain and the agencies' gauges. The output is each basin's rain, and the chance of heavy rain, for each of the next ten days. It is scored against rain gauges with standard measures for probability forecasts (the continuous ranked probability score, and the Brier score for heavy-rain thresholds), against the raw forecasts and climatology.

### 6.5 River flow, one to seven days ahead (objective 3)

A long short-term memory network, the kind of machine-learning model behind the strongest results in the field {KRATZERT19, NEARING24}, is trained on the agencies' gauge records, with observed and forecast rain, soil moisture and basin features as inputs. It is tested on years left out of its training, at each gauge, against GloFAS and Flood Hub at the same points, and against simply assuming that tomorrow's flow equals today's. It is scored on the whole flow record (the Kling–Gupta efficiency) and on floods: hits, misses and false alarms above each agency's warning levels, by lead time. Where it does not beat the global forecasts at a gauge, the system uses theirs.

### 6.6 Where and when floods will reach (objective 4)

Forecast flows are turned into flood maps from a library of maps computed in advance, one for each river level, with a hydraulic model on the corrected elevation model; arrival times come from routing the forecast flow down the river network. The maps are checked against Sentinel-1 radar maps of past floods {WAGNER26} and against reported impacts, by the critical success index (how much of the flooded area they caught, net of false alarms) and by the error in arrival time. Where radar cannot see, under forest and in towns, the check relies on reports, and the map says so.

### 6.7 River and forest watch (objective 5)

**Channels.** Each week, water and land along each pilot river are mapped from Sentinel-1 radar, which sees through cloud, and from clear Sentinel-2 and Landsat images. The watch models measure the channel's width at regular intervals and compare it with the record back to the 1980s {FENG22}, and map sandbars {LI24}, floating plants {JANSSENS22}, buildings on the banks and sand-mining barges {GRUEL21}. Each change is ranked by how much it could raise flood levels: the hydraulic model is run with the old channel and with the new one, and the rise in water level, together with the people living downstream, sets the rank. The river and forest watcher checks every flag before it is reported, and a sample is checked in the field.

**Forests.** Forest loss in each part of a catchment comes from yearly maps {HANSEN13, VANCUTSEM21} and weekly radar alerts {RADDWUR}. Its effect on floods is tested, not assumed: a process-based model of each basin, of the kind used in Jambi {TARIGAN18}, is run with past and present land cover, and the change in runoff and peak flow is reported for each part of the catchment, with its uncertainty (RQ5).

### 6.8 The AI agents (objective 6)

Each agent runs on a language model that can reach only the shared record and its own tools, and is tested before it joins a trial: on past data with planted faults (data steward); on past briefings and reports with planted errors (analyst, auditor panel, report writer); on past images with planted changes (river and forest watcher); and on question sets written with agency staff, including questions the record cannot answer (assistant). Targets are set before testing: for example, no released figure may differ from the record, and at most one test answer in twenty may contain a claim its sources do not support. Error rates, response times and costs are measured from the first trial.

### 6.9 Trials and how success is judged (objective 7)

Targets for every forecast and every agent are published before the trials. In each trial season the system runs every day, and its warnings go only to a small group of agency staff, marked as trials. The trials measure hits, misses, false alarms and lead time for each forecast; whether staff read each alert, how quickly, and what they would have done; staff ratings of each output; and how many errors the human gateway caught or let through. At the checkpoint (Section 9), each forecast and each agent passes or fails its targets."""))

S.append(("abstract", """## Abstract

Floods are Southeast Asia's most common disaster, and forecasts of them already exist: national services forecast rain and river levels, and global AI forecasts cover nearly every ASEAN country. What is missing is the work around the forecasts and upstream of them. This project builds and tests an open flood early-warning and prevention system for two pilot river basins, in Viet Nam and Indonesia. Machine-learning models forecast the rainy season weeks to months ahead, rain one to ten days ahead, river flow one to seven days ahead, and where and when floods will reach. Satellites watch the rivers and forests that shape floods: channels that narrow, sandbars, floating plants, buildings on the banks and forest loss upstream, each ranked by how much it could raise flood risk. An ecosystem of AI agents checks every input, challenges every forecast, sends each staff member the warnings for their own area with the reason and the track record, writes weekly to seasonal reports, and answers questions from the system's own records. A person signs off every release and is accountable for it; no AI is. Every forecast is tested in the open, against the agencies' own gauges and the global forecasts that already exist, with targets set in advance. The first phase lasts one year, from April 2027 to March 2028, and ends at a checkpoint: live use follows only where the targets are met, and all results are published, failures included.

**Keywords:** flood forecasting; early warning; satellite remote sensing; river monitoring; forest loss; AI agents; human oversight; ASEAN"""))
