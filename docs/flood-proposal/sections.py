# Sections of the flood proposal. Citation keys in braces; build_flood.py numbers them in reading order.
# Revised 2026-10-06 after the eight adversarial reviews (reviews/2026-10-06/) and the user's two decisions:
# a 24-month project with go/stop at the call's mid-term review, and the agencies' own forecasters signing.
# The pre-review text is kept in sections_pre_review.py.

S.append(("abstract", """## Abstract

Floods are Southeast Asia's most common disaster, and the pieces needed to warn of them already exist, but they are scattered. Seasonal outlooks, rain and river forecasts, satellite flood maps and forest maps come from different national agencies, regional centres and global services. Most cover one part. GloFAS links several, and Thailand's new One Map brings four agencies' data together, but we found none that joins them all, from the season ahead to the hours before a flood, tested in each basin. Forecasters still bring much of it together themselves. Over 24 months, this project joins these pieces into one open system, end to end, and builds and tests it with national agencies in Viet Nam and Indonesia in two pilot river basins. Every source flows into one shared record and is checked as it arrives, and one chain of machine-learning forecasts runs from the season ahead to the hours before a flood: the start of the rainy season, rain one to ten days ahead, hourly river levels at the agencies' warning stations one to seven days ahead, and where floods will reach. Satellites watch the river channels and forests that shape floods, on rivers wide enough to be seen; every flagged channel change, and a random sample of other stretches, is checked in the field before it is reported, and forest loss is checked on a random sample. AI agents check every input, draft guidance for each basin, challenge it before release, write regular reports, and answer staff questions from signed records. Each agency's own duty forecaster signs off every release and issues warnings as today; no AI issues a warning, and the assistant's answers are checked after they are given. Every forecast is tested on past years under a test plan registered in advance, against the agencies' own forecasts where they are archived, the global forecasts and simple benchmarks such as climatology. At the call's mid-term review in April 2028, each part passes, fails or is found to lack evidence, and only the parts that pass go into full trial seasons in the second year; parts that lack evidence keep running in shadow mode. All results are published, failures included; scores at the agencies' gauges are published with their consent.

**Keywords:** flood forecasting; early warning; data integration; satellite remote sensing; river monitoring; forest loss; AI agents; human oversight; ASEAN"""))

S.append(("glossary", """## Key terms in plain language

A few technical terms recur in this proposal. Each is explained here in plain words, in the sense used in this proposal.

**Forecasts and warnings**

| Term | What it means here |
| --- | --- |
| **Forecast** | A statement, made in advance, of what is likely to happen, such as how high a river will rise over the next three days. A useful forecast also says how sure it is |
| **Lead time** | How far ahead a forecast is made. A forecast issued three days before a flood has a lead time of three days |
| **Chance, or probability** | How likely something is, as a percentage. Forecasts of "a 30% chance" should come true about 30 times in 100; when they do, the forecast is called well calibrated |
| **Ensemble forecast** | A set of forecasts run from slightly different starting points. When they agree, the forecast is more certain; when they spread apart, less so |
| **Rainy-season onset** | The day the rainy season starts, by each agency's own definition |
| **Guidance** | What this system gives the agency's forecaster: what is likely to happen, why, how sure it is, and how often such guidance was right before. It is not a warning |
| **Warning** | The message an agency issues to the public or to other agencies so that they act. Only the agencies issue warnings; this system issues none |
| **Hit, miss and false alarm** | A hit is a flood that was warned of in time; a miss is a flood that came without a warning; a false alarm is a warning when no flood came |
| **Benchmark** | An existing forecast that a new one must beat to be worth using: the agency's own forecast, a global forecast, "the river stays where it is now", or "what usually happens at this time of year" |

**Rivers and floods**

| Term | What it means here |
| --- | --- |
| **Catchment, or river basin** | All the land that drains into a river. Rain falling anywhere in it can end up in that river |
| **River level and river flow** | The level is the height of the water surface at a place; the flow, or discharge, is how much water passes that place each second. Agencies usually set their warning levels as water heights |
| **Warning station, or gauge** | A place on a river where the water level is measured, often every hour, and where the agency sets its warning levels |
| **Flood reach** | The area that floodwater covers, and when the water arrives there |
| **Flash flood** | A flood that rises within hours of heavy rain, usually in small, steep catchments or in city streets |
| **Channel** | The river bed and banks that carry the water. When a channel narrows, or fills with sand or plants, it carries less, and the river spills over sooner |

**Satellites and data**

| Term | What it means here |
| --- | --- |
| **Satellite radar** | A satellite that sends out microwave pulses and records their echo. It sees through cloud, by day and by night, and calm water shows dark, so floods stand out. This project uses Europe's Sentinel-1 |
| **Optical satellite images** | Pictures taken in visible and infrared light, like photographs from space, such as those from Sentinel-2 and Landsat. Clouds block them |
| **Satellite rain** | Estimates of rainfall made from satellite measurements, sometimes adjusted with rain gauges on the ground |
| **Global forecasts** | Forecasts that cover the whole world, such as GloFAS from Europe's Copernicus service and Google's Flood Hub (Section 2.1) |
| **Open data** | Data that anyone may use free of charge, usually on condition that the source is credited |
| **Shared record** | The one database where every input, forecast, check, message and answer is kept, with its source and the time it arrived (Section 4.3) |

**Artificial intelligence**

| Term | What it means here |
| --- | --- |
| **Artificial intelligence (AI)** | Computer systems that do tasks that usually need human judgement, such as recognising patterns, forecasting or writing text |
| **Machine learning** | A kind of AI that learns from past examples instead of following rules written by people. Shown years of rain and river records, it learns how a river responds to rain. In this project, machine learning makes every forecast |
| **Long short-term memory network (LSTM)** | A kind of machine learning built for sequences over time, such as day-by-day rain and river levels. It is the main river-level model tested here (Section 6.5) |
| **Large language model** | An AI trained on very large amounts of text, which can read and write language. It powers AI assistants such as chatbots. It is good with words but unreliable at numerical forecasting, so here it never makes a forecast |
| **AI agent** | A program built on a large language model that can use tools: it can look things up in the shared record, run a check, draft a message, and record what it did. Each agent here has one job and reports to a person (Section 5.1) |
| **AI assistant** | An AI agent that answers questions in plain language. Here it answers staff questions, in English, only from the system's signed records, and cites them |
| **Making things up** | When a language model states something that sounds right but is not supported by its sources, often called "hallucination". The four safeguards in Section 5.4 are there to catch it |
| **Open-weight model** | A language model whose files can be downloaded and run on an agency's own servers, so that its data need not leave the country |
| **Human gateway** | The rule that a person signs every release: the agency's duty forecaster reviews the guidance and the auditors' doubts, then signs it off, changes it or stops it (Section 5.3) |
| **Duty forecaster** | The agency's forecaster on shift, who signs each release |

**Testing**

| Term | What it means here |
| --- | --- |
| **Locked past years** | Years of data kept aside while a model is built, and used only to test it, like an exam with questions the student has not seen |
| **Registered test plan** | The tests and pass marks, written down and published before the locked years are opened, so that results cannot be tuned after the fact (Section 6.9) |
| **Shadow trial** | Running the system alongside an agency's normal work, without acting on it, to compare its guidance with what happened |
| **Critical success index** | A score for flood maps: of all the area that either flooded or was mapped as flooded, the share the map got right. One is perfect |"""))

S.append(("background", """## 1. Background

Floods are the most common disaster on record in Southeast Asia, and 13% of ASEAN's people and USD 926 billion of its capital stock are exposed to them {ASEANAA22}. Losses can reach national scale. Thailand's 2011 floods affected more than 13 million people, killed more than 680 and caused USD 46.5 billion in damage and losses {WBTHAI12}. Their damage alone was greater than the World Bank's estimate of the damage that all ASEAN members together could expect from every hazard once in 100 years {WBDRFI12}.

The last two years have been severe. In September 2024, Typhoon Yagi and the monsoon affected over 5 million people in five ASEAN countries and killed 701 {AHAAR24}. In late October 2025, a station on Bach Ma Peak in central Viet Nam recorded 3,211 mm of rain in less than four days, and the Thu Bon River passed its 1964 record {AHAVN25OCT}; a month later, floods in central Viet Nam left 102 people dead or missing and flooded 202,567 houses {AHAVN25NOV}. In late November 2025, floods and landslides in Aceh, North Sumatra and West Sumatra killed 1,189 people, by Indonesia's count of 12 January 2026 {ANTARA26}, while floods in southern Thailand killed 168 and affected 2.9 million {AHASENYAR25}. Across ASEAN that month, disasters affected 23.22 million people, 5.3 times the five-year average, and floods made up 67.5% of all events {AHANOV25}. This year, floods have affected 4.1 million people in Bangkok and 47 provinces of Thailand since 16 September, as of 5 October {AHAWDU26}, and 414,450 people in Lao PDR, with losses of about USD 224.7 million {AHALAO26}.

Reported floods in the region have risen over the past 30 years, though part of the rise reflects better reporting {ASCC25}. The IPCC finds no consistent trend in observed rainfall across Southeast Asia, but projects more heavy rain over much of Asia, and higher, longer floods in the Mekong Delta from climate change, land subsidence and local human activity {IPCC21ASIA}.

Warnings reduce these losses when they arrive in time and people act on them. Europe's flood alert service was estimated to return about 400 euros for every euro invested, assuming that every alert was acted on {PAPPENBERGER15}. In a randomized trial in Bihar, India, reported in a working paper, villages where volunteers passed on alerts based on AI flood forecasts prepared better and cut household medical costs by 30% {JAGNANI24}. Forecasts alone are not enough: ASEAN's framework on anticipatory action notes that "an increased availability of forecasts does not always lead to adequate and timely action" {ASEANAA22}.

ASEAN has made early warning a shared duty. Its disaster agreement, AADMER, commits its members to establish, maintain and periodically review early warning arrangements, and to cooperate in monitoring hazards that cross borders {AADMER05}. Its work programme for 2026 to 2030 makes risk assessment, monitoring and early warning the first of its five priority programmes {JAIFPP1}, and ministers committed in 2025 to invest in "innovative technologies for end-to-end multi-hazard early warning systems" {AADMER20}. ASEAN's framework on anticipatory action pictures "impact-based forecasting using AI and big data" {ASEANAA22}, and the Mekong River Commission's plan for 2026 to 2030 makes "enhancing data, monitoring, and predictive capabilities for decision support" one of its five core areas {MRCPLAN25}. This project puts that vision into practice for floods, under the call's second category, AI for Space, Earth, Ocean and Climate Intelligence {ASTIF}."""))

S.append(("gap", """## 2. What exists today, and the gap

The region already forecasts floods, but in pieces. National services forecast rain and river levels, several push alerts to phones, global AI forecasts cover every ASEAN country but Singapore, and satellites map flooded land and forest loss. Most come from a different agency or service and cover one part (Figure 1 and Section 2.1). GloFAS links several, and Thailand's new One Map brings four agencies' data together, but we found none that joins them all, from the season ahead to the hours before a flood, tested in each basin. ASEAN's 2025 trend report gives an example of the cost of separate work: in Indonesia, where separate agencies handle disaster risk and climate adaptation, the split leads to incoherent risk management, with "sectoral scattered data, and data mismatch" {ASCC25}. What we found missing is one system that joins these pieces, and some of the work around and upstream of the forecasts: a service that tracks changes in river channels, which decide how much water a river can carry, and recent forest loss, which affects how much rain runs off, as signs of flood risk; a chain from the season ahead to the hours before a flood, tested in each basin; published records, station by station, of how often warnings were right, missed or false; and checked guidance, with its record, for each agency's forecasters.

@@FIG1@@

### 2.1 Live systems today, and who runs them

Many flood systems already run in the region. The tables below list the main ones we found in October 2026: who runs each, what it does today, and what this project adds to it. The list is not complete; for example, we did not review the national sites of Lao PDR and Myanmar, both covered by Google's forecasts {FLOODHUBCOV}.

**Regional and global systems**

| System | Who runs it | What it does today | What this project adds |
| --- | --- | --- | --- |
| GloFAS, the Global Flood Awareness System | The EU's Copernicus Emergency Management Service | River-flow forecasts, outlooks up to seven months ahead, and forecasts of flood extent {GLOFASMV}. It scores its forecasts against its own simulated river flows, and its model against gauges where it has gauge data {HARRIGAN23, GLOFASMV} | Uses its forecasts as an input and a benchmark, corrects them with the agencies' live gauge readings, which GloFAS does not collect in this region {HDCC25}, and scores them at each warning station |
| Flood Hub | Google | AI forecasts of river floods up to seven days ahead in every ASEAN country but Singapore, with a confidence label for each gauge, and of urban flash floods up to 24 hours ahead since March 2026; alerts through Google Search, Maps and Android {FLOODHUBCOV, GOOGLEFF, FLOODHUBCONF, GOOGLEFLASH26} | Scores it at the agencies' warning stations next to their own forecasts, and passes on whichever does best at each station |
| Global Flood Monitoring | The EU's Copernicus Emergency Management Service | Maps of flooded land from every Sentinel-1 radar image, after the fact {GFMOPENEO} | Uses the maps to check forecasts, and adds forecasts of where water will reach before it does |
| Mekong flood forecasts | The Mekong River Commission's Regional Flood and Drought Management Centre | Daily water-level forecasts and warnings at 22 points on the Mekong in the wet season, with average accuracy in weekly reports, and flash-flood guidance twice a day {MRCFF, MRCWEEKLY, MRCFFG}. Its One Mekong app has AI features {MRCCEO25} | On the Mekong, uses its forecasts rather than replacing them; adds an open, tested method and a scorecard of the global forecasts |
| Southeast Asia Flash Flood Guidance System | A WMO system, with Viet Nam as the regional centre since 2022 | Guidance on flash floods and landslides for Viet Nam, Cambodia, Lao PDR and Thailand, from very-short-range forecasts, radars and rain gauges {SEAFFGS22, WMOSEAFFGS22} | In Viet Nam, shows its guidance alongside the project's rather than duplicating it: the project forecasts river floods (Section 11) |
| ASEAN Climate Outlook Forum | The ASEAN Specialised Meteorological Centre | Consensus outlooks of seasonal rainfall, with a statement on when the monsoon starts, one season ahead {ASEANCOF26} | Adds onset forecasts for each pilot basin, scored at the end of every season |
| Disaster monitoring and ADINet | The AHA Centre | Monitors hazards across ASEAN, and keeps a public record of disasters after they happen {AHADMA} | Uses the record to check forecasts against harm, and adds forecasts before the event |

**National systems**

| System | Who runs it | What it does today | What this project adds |
| --- | --- | --- | --- |
| Indonesia: weather and climate forecasts | BMKG, the national weather agency | Is designing impact-based forecasts up to ten days ahead and AI nowcasts one to six hours ahead, to be piloted first around Jakarta, and, with other agencies, a shared real-time monitoring dashboard {BMKGIBF26}; publishes the start and peak of the rainy season for each season zone {BMKGONSET26} | Corrects and scores rain forecasts with the agencies' gauges, and adds river levels and flood reach at the pilot basin's warning stations |
| Indonesia: Citarum flood forecasting and warning system | The Ministry of Public Works' river-basin office for the Citarum | Real-time flood predictions for the Citarum, with a second phase completed in June 2025 {CITARUM25} | Tests forecasts in the open at each warning station, with one method for every basin |
| Viet Nam: hydro-meteorological forecasts | The Department of Hydro-Meteorology | Machine-learning rain forecasts for the next few hours {VNMST25}; warnings of heavy rain and floods two to three days ahead, reported to be about 75% reliable; its SmartMet system is replacing manual analysis, cutting the time to issue a bulletin from 5–8 hours to 2–3 {VISTA25} | Scores river-level forecasts station by station, the agency's own next to the global ones, with its consent; the agency's forecasters sign every release |
| Malaysia: national flood forecasting and warning programme | The Department of Irrigation and Drainage | Monsoon flood forecasts seven days ahead and warnings to agencies two days ahead; three river basins in 2022, with 74 planned by 2030 {JPS22} | Not a pilot country: the method, code and scorecard are open for any agency to use |
| Thailand: One Map | The government, with the Meteorological Department, GISTDA, the Hydro-Informatics Institute and the Big Data Institute | Launched in September 2026: brings four agencies' water and disaster data into one place, with AI analysis, rain watch areas 24 to 48 hours ahead and real-time water levels, and the stated aim of showing how many hours water will take to reach an area {ONEMAP26} | Not a pilot country: the project complements it with a chain from the season ahead, tested in the open, and a river and forest watch |
| Thailand: waterway obstructions | GISTDA, Thailand's space agency | Maps water hyacinth in rivers from satellite images so that agencies can dredge before the flood season {GISTDA25} | Extends the watch to channel narrowing, sandbars and buildings on the banks, each checked in the field |
| Philippines: river-basin flood forecasting | PAGASA, the national weather agency | Flood forecasting and warning for major river basins, such as the Pampanga, Agno, Bicol and Cagayan {PAGASAFFWS} | Not a pilot country: the method, code and scorecard are open for any agency to use |
| Public alerts | Indonesia's BMKG (mass text messages), Viet Nam's Disaster and Dyke Management Authority (the VNDMS app), Thailand's Department of Disaster Prevention and Mitigation (cell broadcast), and People in Need with Cambodia's authorities (EWS1294) | Warnings to phones and, in Cambodia, also by voice call, radio and village loudspeakers, before or as disasters happen {BMKGIBF26, VNDMS26, DDPMCB26, EWS1294} | Leaves public alerts to them: the system issues none, and sends checked guidance to agency staff |

**What is different, in short**

- **One system, end to end.** Most systems above cover one part; GloFAS links several, and One Map brings four agencies' data together. We found none that links the season ahead, the rain, the river levels and the flood's reach and timing in one chain, tested in each basin.
- **Tested in the open, station by station.** GloFAS publishes skill against its own simulated flows {HARRIGAN23}, Google the accuracy of its global model {NEARING24}, the Mekong River Commission the average accuracy at each Mekong station {MRCWEEKLY}, and Viet Nam an overall reliability of about 75% {VISTA25}; we found no national flood service in ASEAN that publishes, for each warning station, how often its warnings were right, missed or false. The project publishes this for every pilot station, for its own forecasts, the agencies' and the global ones.
- **Prevention upstream.** Channel changes and forest loss are mapped and studied, but we found no service that tracks narrowing, sandbars, new buildings on the banks or recent forest loss as signs of flood risk; GISTDA's maps of water hyacinth, made so that rivers can be dredged, come closest {GISTDA25}.
- **Checked guidance for the forecaster.** Every release reaches the agency's own forecaster with its reasons and its record, passes four safeguards, and is signed, with the signature recorded (Section 5); staff can ask an assistant that answers from that record.
- **It adds; it replaces nothing.** The project uses the live systems' outputs, passes on whichever forecast scores best at each station, chosen on some past years and scored on others, and leaves public warnings to the agencies that issue them (Section 4.5).

### 2.2 Where the gaps are

The table below sets the same systems against what agencies need, and shows what is still missing.

| Need | What exists today | What is missing | What we add |
| --- | --- | --- | --- |
| Knowing how wet the season will be | Seasonal outlooks from ASEAN's climate centre, BMKG and GloFAS (Section 2.1); SEADRIF, a regional disaster-insurance facility, offers a tool that gives the probability of a flood from satellite data and hydrological history {ASEANAA22} | We found no national service that publishes how accurate its onset forecasts have been | An outlook for each pilot basin of when the rains start, scored at the end of every season |
| Rain in the coming days | BMKG's forecasts and nowcasts, Viet Nam's machine-learning rain forecasts, flash-flood guidance from the Mekong River Commission and the WMO system, and Google's urban flash-flood forecasts (Section 2.1) | We found no national service in ASEAN that publishes, river by river, how often its warnings were right, missed or false | Rain forecasts for each pilot basin, one to ten days ahead, scored against rain gauges |
| River levels and flood warnings | The Mekong River Commission's forecasts, Malaysia's national programme, Indonesia's Citarum system, Google's Flood Hub and GloFAS (Section 2.1) | Published scores are averages or quality labels. We found no national flood service in ASEAN that publishes, for each warning station, how often its warnings were right, missed or false | Hourly river-level forecasts at the agencies' warning stations, tested against the agencies' own forecasts and the global ones at the same stations |
| Where and when the water will reach | Flood-extent forecasts from GloFAS and Flood Hub, the arrival times Thailand's One Map aims to show, and Copernicus's maps of flooded land after the fact (Section 2.1) | We found no service that links the season ahead, the rain, the river levels and the flood's reach and timing in one chain, tested in each basin | One chain from the season ahead to the hours before a flood, each link scored against what happened |
| Rivers that can carry the water | GISTDA's maps of water hyacinth in Thai rivers (Section 2.1) | We found no service that tracks channel narrowing, sandbars or buildings on riverbanks from satellite images to assess flood risk | A regular satellite watch of each pilot river, with every flagged change checked in the field |
| Land that soaks up rain | Forest loss is mapped every year worldwide from satellites {HANSEN13}. GloFAS's hydrological model takes its forest and urban cover from a land-cover map of 2015 {LISFLOODLU} | We found no flood service in the region that uses recent forest loss in a catchment as a sign of rising flood risk | Forest loss upstream of each pilot river, reported with its possible effect on floods from model experiments |
| Getting warnings to people | Public alerts by text message, app, cell broadcast, voice call, radio, loudspeakers and Android (Section 2.1) | We found no alert in ASEAN that comes with a record of how often such warnings came true; Flood Hub labels each gauge's confidence {FLOODHUBCONF} | Guidance to each agency's duty forecaster, with the reason and the record of how often such guidance was right |
| Answering questions | Websites, bulletins and apps. An experimental Thai assistant answers questions about current water levels at ThaiWater stations {AIYA}, and the MRC's One Mekong app has AI features {MRCCEO25} | We found no flood service in ASEAN with an assistant that answers questions about its own forecasts and their record | An assistant that answers staff questions from the system's signed records, in English, with its sources |

### 2.3 What research has shown

- **AI models of river flow beat conventional ones where data are rich.** Driven by observed weather, a deep-learning model trained on 531 catchments in the United States simulated flow in catchments it had never seen better than models calibrated for each one {KRATZERT19}, and held up better than conventional models for extreme floods left out of its training {FRAME22}. Google's global model, tested on gauges it had not learned from, forecast extreme flows five days ahead about as reliably as GloFAS describes the same day {NEARING24}.
- **Evidence for the region is thin.** In the paper's Asia group, Google's model was not shown to beat GloFAS for floods expected once in 5 or 10 years. It did better in smaller basins than in larger ones, and its authors note that the countries with the least river data are the hardest to forecast well {NEARING24}. An earlier version of GloFAS simulated river flow poorly in patches that include Thailand, and least well in catchments under 10,000 km², though its errors were small in large parts of Southeast Asia {HARRIGAN20}. In Myanmar, where observations exist, its probabilities were significantly overconfident {MACLEOD21}. In Cambodia, the curves that turn river levels into flows are out of date, which makes even checking the global forecasts hard {BHANDARI23}.
- **Satellite rain is reliable over a month, less so over a day or an hour.** Against Indonesian gauges, the satellite rain product GPM IMERG matched monthly rain well, daily rain moderately (correlation 0.39 to 0.44) and hourly rain poorly, and it generally overestimated rain {RAMADHAN22}. During typhoons in the Philippines, near-real-time products disagreed at the peaks: GSMaP overestimated, while IMERG and PERSIANN considerably underestimated {ARYASTANA22}.
- **Radar sees floods through cloud, but not everywhere or every day.** Open floodwater is mapped automatically with acceptable accuracy, but floods under vegetation and in cities are not yet mapped reliably {SHEN19}. Copernicus's Global Flood Monitoring service typically delivers maps within five hours of an image, yet a significant share of floods goes undetected because no satellite passes at the right time {WAGNER26}.
- **Rivers change, and on large rivers the changes can be seen from space.** Over 37 years, 37% of the world's river stretches wider than 90 m showed significant trends in width {FENG22}. Satellite images have mapped bank erosion along the Mekong in Cambodia {THA22}, sandbars on the lower Mekong {LI24}, water hyacinth on the Saigon River with 91% accuracy {JANSSENS22}, and sand mining from barges on the Mekong and the Ayeyarwady {HACKNEY21, GRUEL21}. On the lower Mekong, extraction far exceeds the river's natural sand supply, enough to lower the bed and destabilise the banks {HACKNEY20}. But 30 m Landsat images cannot reliably measure width changes on rivers narrower than 90 m {FENG22}, and Southeast Asia is among the cloudiest regions on Earth, which limits optical images in the rainy season {WILSON16}.
- **Forests and floods: the evidence is mixed.** In Peninsular Malaysia, converting inland forest to oil palm and rubber increased the number of days flooded in the wettest months {TANSOO16}, and in Jambi, Sumatra, more forest meant less rain turning quickly into runoff {TARIGAN18}. Across countries, one study linked forest loss to more floods {BRADSHAW07}, but a re-analysis found that population density explained far more of the reported floods {VANDIJK09}, and field evidence shows that part of the disagreement comes from how floods are compared, with forested and cleared catchments behaving alike at the highest flows {BATHURST20}. Paving over land does raise flood peaks: in the United States, by about 3.3% for each percentage point of a catchment paved or built over {BLUM20}.
- **Flash floods are the hardest case.** Better rain forecasts have stretched flash-flood lead times to about six hours, but unknown future rain remains the largest source of error {HAPUARACHCHI11}. Flash floods have become Malaysia's most frequent natural disaster {MAQTAN22}. The Flash Flood Guidance System already serves more than 60 countries {GEORGAKAKOS22}, including Viet Nam, Cambodia, Lao PDR and Thailand through the regional centre led by Viet Nam {SEAFFGS22, WMOSEAFFGS22}.
- **AI agents are beginning to enter early warning.** A 2026 report for the UN's Early Warnings for All initiative describes China's MAZU framework, an integrated system that links risk knowledge, warnings and mandated response, and multi-agent AI systems for flood warning, such as one in Trinidad and Tobago that lets disaster managers ask about conditions in plain language while people keep control of alerts; it calls for human oversight of life-safety decisions {EW4ALLAI}.

The gap is not the lack of a flood forecast: AI forecasts already cover the region, and this project builds its own only to test them against the existing ones at the agencies' gauges, keeping whichever does best at each station. The gap is integration: one system that brings the scattered pieces together, with one chain from the season ahead to the hours before a flood, tested in the open in each basin. It is also prevention, by watching the rivers and forests that shape floods, and the work that turns forecasts into action, checked, explained and signed by the agencies' own forecasters. Section 4 explains how the project joins the pieces."""))

S.append(("objectives", """## 3. Objectives and research questions

**General objective.** To build and test, with national agencies in Viet Nam and Indonesia, one open system that joins the scattered pieces of flood early warning and prevention, end to end, for two pilot river basins. It brings every source into one shared record; forecasts the rainy season, the rain, river levels at the agencies' warning stations, and where floods will reach; watches rivers and forests from space for changes that raise flood risk; and, through an ecosystem of AI agents, checks, explains and delivers the forecasts to each agency's duty forecaster, who signs off every release.

**Specific objectives**

1. Forecast when the rainy season starts in each pilot basin, weeks ahead, and how wet it will be where past seasons show that to be predictable.
2. Forecast rain over each basin one to ten days ahead, by correcting weather forecasts with satellite rain and the agencies' gauges.
3. Forecast hourly river levels at the agencies' warning stations one to seven days ahead, with models trained on many basins and fitted to local gauges.
4. Forecast which areas will flood and when: offline for one basin in the first year, and for both in the second.
5. Watch the river channels, on stretches wide enough to be seen from space, and the forests upstream, and report the changes that raise flood risk, with every flagged channel change checked in the field and forest loss checked on a random sample.
6. Build an ecosystem of AI agents that checks the data, drafts and challenges each basin's guidance, alerts the duty forecaster, answers staff questions and reports regularly, with each agency's duty forecaster signing off every release.
7. Run shadow trials in the first year and full trial seasons in the second with disaster, water and weather agencies, and measure how well the forecasts and the agents work and how they are used.

**Research questions, and how each is answered**

| Question | How we answer it |
| --- | --- |
| RQ1. How far ahead can the start of the rainy season be forecast for each basin, and can the season's total? | Compare forecasts with past seasons, held out in turn, against climatology and the agencies' own outlooks |
| RQ2. Does correcting weather forecasts with satellite rain and gauges improve rain forecasts for a basin? | Score corrected and raw forecasts against rain gauges, by lead time and season |
| RQ3. Do models trained on many basins and fitted locally beat the agencies' current forecasts and the global ones at warning stations? | Count floods caught, missed and falsely warned at each station's warning levels, on locked past years, under a test plan registered in advance |
| RQ4. How well can the reach and timing of a flood be forecast? | Compare forecast maps with radar maps and reported floods, and forecast timing with gauge records |
| RQ5. Can satellites detect the channel changes that raise flood levels, and how does forest loss change runoff and flood peaks in model experiments? | Check flagged and randomly chosen river stretches in the field; run a hydrological model with past and present land cover |
| RQ6. Do AI agents make forecasters' work faster and more reliable? | Forecasters work through replays of past floods with and without the agents, in random order; compare errors caught and time to a signed release |"""))

S.append(("framework", """## 4. How the project joins the scattered pieces

The pieces of flood early warning exist, but different bodies hold them, on different terms (Section 2). This section explains how the project joins them: the chain the system acts on, where each piece comes from, how the pieces become one record, what happens if a source is closed, what the project reuses and what it builds, and how AI agents take on work that now falls on people.

### 4.1 From rain to harm, and where the system acts

Rain becomes harm in a chain (Figure 2). Monsoon rains, storms and typhoons fall on a catchment. What the land cannot absorb runs off into the rivers. When a river carries more than its channel can hold, water spreads past its banks and reaches homes, farms, schools and roads.

@@FIG2@@

The system acts on this chain in two ways. It forecasts three links: the rain (when the season starts, and the rain one to ten days ahead), the river levels (one to seven days ahead), and where and when the flood will reach. It also watches two links that people can change: the forests and land that affect how much rain runs off, and the river channels that decide how much water they can carry. Each forecast and each change it reports supports a decision by the agencies: preparing for the season, guarding forests, clearing channels, and warning and moving people before the water arrives.

### 4.2 Where each piece comes from

Most pieces are open. Weather centres, space agencies and research groups publish them free of charge, and the project takes each one from its official service. The pieces the agencies hold are fewer but central: above all, the river levels at their warning stations, which no open source replaces. Table 1 lists each piece, who holds it, on what terms, and what the project does if it cannot get it.

**Table 1. Where each piece comes from, and what we do without it**

| Piece | Who holds it | Terms | If we cannot get it |
| --- | --- | --- | --- |
| Rain forecasts, up to 15 days ahead | ECMWF (its ensemble and its machine-learning model) and NOAA | Open and free, including for commercial use {ECMWFDATA, NOAAGFS} | Always available |
| The season ahead | ECMWF and the EU's Copernicus Climate Change Service | Seasonal forecasts are open, under a CC BY licence since July 2025 {CDSCCBY}. ECMWF data beyond its free set may carry service charges {ECMWFDATA} | If charges apply and cannot be met, onset forecasts rely on the seasonal forecasts and sea temperatures |
| Rain that has fallen | Satellites: NASA (IMERG) and CHIRPS. Rain gauges: the agencies | Satellite rain is free {GPMPOLICY, CHIRPSPAGE}. Gauge data come by agreement: in Indonesia, BMKG's online service gives monthly data for the last two years, and finer data are requested, with fees set by government regulation {BMKGFAQ, BMKGTARIF} | Satellite rain alone, which is weak on daily amounts (Table 4); rain forecasts are then scored against satellite rain |
| River levels at the warning stations | The agencies | By agreement, with live feeds during the trials | No open source replaces them (Section 4.4) |
| Archived forecasts and warnings for the test years | The agencies | By agreement | The new forecasts are compared only with persistence, climatology and the global forecasts |
| Global river forecasts | Copernicus (GloFAS) and Google (Flood Hub) | GloFAS is free to reproduce, adapt and combine with other data {CEMSFLOODSLIC}. Google offers Flood Hub data to researchers and experts through an API {GOOGLEFF} | GloFAS alone serves as the global benchmark |
| Past river records | The Global Runoff Data Centre (GRDC) | Free for research only, and not to be passed on {GRDCPOLICY}. Its records for Indonesia end in 2010, and for Viet Nam in 1994 {GRDCSTATS} | The river-level model learns from the agencies' records alone |
| Water levels from space | NASA and the French space agency CNES (the SWOT satellite) | Open, with no period of exclusive access {NASAOPEN} | Always available, but only for rivers wider than about 100 m {FU24} |
| Dam releases | Dam operators | By agreement | No forecasts are given below the dams (Section 10) |
| Flooded areas | Sentinel-1 radar and Copernicus Global Flood Monitoring (EU) | Free, full and open {SENTINELLEGAL} | Always available |
| River channels and forests | Sentinel-1 and Sentinel-2 (EU), Landsat (United States), global forest-change maps | Free and open {SENTINELLEGAL, LANDSATL2, GFCDL} | Always available |
| Terrain and soil | The Copernicus elevation model and FABDEM; ERA5-Land, which includes soil moisture. Surveyed river cross-sections: the agencies | The elevation model is free {COPDEMLIC}; FABDEM only for non-commercial use {FABDEMREADME}; ERA5-Land is open {CDSCCBY}. Surveys come by agreement | Global elevation models, which are off by about 5 m on average under forest, and about 2.9 m even after trees are removed {HAWKER22}; flood maps there are labelled as less certain |
| People and past floods | WorldPop population maps; the agencies' disaster records | WorldPop is open {WORLDPOPHUB}. Disaster records come by agreement | Population maps, and the events reported by the AHA Centre {AHADMA} |

### 4.3 How the pieces become one record

Joining the pieces is routine work, done the same way every day:

1. **Collected automatically.** Each open source is fetched from its official service as soon as it is published. The agencies' data arrive through a feed agreed with each agency.
2. **Put on one map and one clock.** Every input is tied to the same river network and basin boundaries, and each warning station to its stretch of river. Times are stored in one standard (UTC) and shown in local time, and units are converted to one set. Every value keeps its source, its version and the time it arrived.
3. **Checked as it arrives.** The data steward (Section 5.1) flags late or missing files, stuck gauges and readings out of place. It never drops a reading.
4. **Kept as it was known.** Forecasts are stored as issued, and every input with the time it arrived. Any past day can then be re-run with only what was known on that day. This keeps the tests on past years honest, and lets anyone trace a release back to its sources.

Every part of the system, from the forecast models to the AI agents, works from this one record. The agencies' data stay where the agencies and the law require (Section 5.5).

### 4.4 If a source is closed

- **Most of the chain needs no one's permission.** Rain and season forecasts, satellite rain, radar flood maps, satellite images of rivers and forests, terrain and population maps are all open (Table 1). With them alone, the project can map floods, watch rivers and forests, forecast the season, and score the global forecasts.
- **Four things need the agencies:** the river levels at their warning stations; their archived forecasts and warnings for the test years, against which the new forecasts are judged; the rain gauges, dam releases and river surveys that sharpen the forecasts; and the forecasters who sign each release. No open source replaces the station records, and without the archived forecasts the new ones are compared only with persistence, climatology and the global forecasts. The global archive of river records cannot be passed on, and for these two countries it ends in 2010 and 1994 {GRDCPOLICY, GRDCSTATS}. GloFAS's data centre collects live gauge readings only for Europe; for the rest of the world it focuses on historical records {HDCC25}.
- **Sharing is made easy, and worth it.** The agencies' data can stay in their own country, only results they approve are published, and any fees are agreed at the start. Viet Nam's law allows its public hydro-meteorological units to sign contracts and partnerships with organisations at home and abroad to provide hydro-meteorological services, and requires the permission of the competent state agency before such data are given to foreign organisations outside international treaties {VNLAW90}; that permission is sought at set-up. In return, each agency gets its own data checked and joined with every open source, and its forecasts scored station by station.
- **If a basin's data are not agreed by the end of June 2027,** the basin is replaced (Section 6.1).
- **If no agency in a country agrees,** the work there goes on without station forecasts: flood maps, the river and forest watch, the season outlook, and a limited check of the global forecasts against water heights measured from space on rivers wider than about 100 m {FU24}. The project then delivers less, and we propose deciding at the call's mid-term review, on 1 April 2028, whether it continues {ASTIF}.
- **Before agreements are signed,** the river model is pre-trained and checked on daily river-flow records free for research, such as GRDC's 235 stations in Thailand, extended to 2025 in June 2026 {GRDCNEWS26}; this tests the method, not hourly level forecasts at the pilot stations. Under GRDC's terms, the scores are published and the records are not {GRDCPOLICY}.

### 4.5 What the project reuses, and what it builds

The project does not rebuild what others already do well. It reuses those services, and builds only what is missing (Table 2).

**Table 2. What the project reuses and what it builds**

| Part | Who does it today | What the project does |
| --- | --- | --- |
| Global weather forecasts | ECMWF and NOAA | Reuses them, corrects them for each basin, and scores them against gauges |
| Global river forecasts | GloFAS and Google's Flood Hub | Reuses them as inputs and as benchmarks, corrects them with local gauges, and passes on whichever forecast scores best at each station, chosen on some past years and scored on others |
| Flood maps after the event | Copernicus Global Flood Monitoring | Reuses them to check forecasts, and adds forecasts of where water will reach before it does |
| Forest-loss maps | Global maps and radar alerts {HANSEN13, RADDWUR} | Reuses them, and estimates what loss upstream means for floods in each basin |
| Warnings to the public | The agencies, through their own channels (Section 2.1) | Leaves them as they are: the system issues no warnings |
| One chain from the season ahead to the hours before a flood, tested in each basin | We found none (Section 2) | Builds it |
| A record, station by station, of how often warnings were right, missed or false | We found none published in ASEAN | Builds it, with the agencies' consent |
| A satellite watch of river channels for flood risk | Thailand maps water hyacinth so that agencies can dredge {GISTDA25}. We found no service that tracks narrowing, sandbars or new buildings on the banks for flood risk | Builds it |
| Recent forest loss as a sign of rising flood risk | We found no flood service in the region that uses it | Builds it |
| Checked, explained guidance for the duty forecaster, with its record | We found no alert in ASEAN that comes with its record | Builds it, with AI agents (Section 5) |
| Answers to staff questions from the forecasts' own record | We found no flood service in ASEAN that offers them | Builds it |

### 4.6 How AI agents ease today's work

Joining the pieces is not only a data task. Today, much of the collecting, checking and comparing falls on agency staff while a flood builds. AI agents can take on that work, so that the forecaster's time goes to the decision (Table 3). Section 5 describes each agent.

**Table 3. What is hard today, and what the agents do**

| What is hard today | What the agents do | Who decides |
| --- | --- | --- |
| Data are scattered and do not match. ASEAN reports "sectoral scattered data, and data mismatch" where separate agencies handle disaster risk and climate adaptation {ASCC25}, and the UN's Early Warnings for All plan counts "fragmentation and gaps in water and climate data" among the biggest challenges {EW4ALLPLAN} | The data steward collects every source into one record, on one map and one clock (Section 4.3) | Agency staff see every source in one place |
| Sensors fail in known ways: sudden spikes, level shifts, drift, impossible values and gaps {LEIGH19} | The data steward flags doubtful readings as they arrive, and never drops them | The forecaster sees every flag |
| Forecasts disagree, and more forecasts do not always lead to timely action {ASEANAA22}. At typhoon peaks in the Philippines, one satellite rain product overestimated rain and two underestimated it {ARYASTANA22} | The analyst drafts one guidance per basin: what each forecast says against the agency's warning levels, which one has scored best at that station, and how sure it is. The alert agent sends signed guidance to the designated staff | The duty forecaster signs, changes or stops it |
| Few outside the agencies can see how often warnings came true: we found no national service in ASEAN that publishes it for each warning station (Section 2). In a trial in India, trust in alerts grew as they became more accurate {JAGNANI24} | The auditor panel scores every forecast against what happened, and every release carries its record | The agency decides what is published |
| Very high false-alarm rates worsen decisions, and stating each forecast's chance helps {LECLERC15} | Each agency sets which items its staff receive, and how many | The agency |
| AI can state things that are false | Four safeguards check every release, the last being the agency's forecaster (Section 5.4) | The forecaster |
| Staff questions and regular reports add to the forecasting team's work | The assistant answers staff questions from signed releases, in English; the report writer drafts weekly, monthly and season reports | A person signs every report |

The agents do not replace the forecasters. They take on the collecting, checking, comparing and drafting. Whether that makes the work faster and more reliable is tested with forecasters on replays of past floods (RQ6)."""))

S.append(("ecosystem", """## 5. The AI ecosystem: agents that check, explain and deliver

A flood forecast helps only if it is right, if the person who must act sees it in time, and if they trust it enough to act. Today much of that work falls on agency forecasters and staff, who bring together rain readings, river levels, radar images and bulletins themselves, often at night as the water rises. The UN's Early Warnings for All action plan calls for warnings to reach everyone at risk, the "last mile", and proposes AI to help scale them {EW4ALLPLAN}. This project works one step earlier, between the forecast and the forecaster: it builds an ecosystem of AI agents around the forecasts to do that work for the agencies (Figure 3). Each agent has one job, works from the system's own records, and reports to a person. The agencies keep their mandates. In Indonesia, public weather and climate forecasts and warnings come only from BMKG, unless another law says otherwise {IDLAW31}; in Viet Nam, other bodies may forecast only under licence, and disaster authorities and state media must use the national service's bulletins {VNLAW90}. So the system gives guidance to each agency's own duty forecaster, who signs off every release and issues warnings as today; no agent issues a warning.

An AI agent, here, is a program built on a large language model, the technology behind AI assistants, that can use tools: it can query the system's database, run a check, draft a message or answer a question, and record what it did.

@@FIG3@@

### 5.1 What each part does

| Part | What it does | What it may never do | How it is tested |
| --- | --- | --- | --- |
| Data steward (AI agent) | Checks every dataset as it arrives: late or missing files, rain gauges stuck at zero, river gauges that jump or shift {LEIGH19}, radar images with gaps, readings from the wrong place. It flags doubtful data but never withholds them: a record flood can look like a fault, so forecasts with a doubtful extreme are run both with and without it | Drop or change a reading, except by a fixed, published rule such as a value outside physical limits | Faults planted in past data, and past record floods, such as October 2025 on the Thu Bon, that must pass through |
| Forecast and watch models (machine learning) | Forecast the rainy season, the rain, hourly river levels and where floods will reach; detect changes in channels and forests in satellite images (Section 6) | Change without being tested again under the registered test plan | Locked past years, against the agencies' own forecasts and the global ones |
| Analyst (AI agent) | Drafts guidance for each basin's duty forecaster: where rain and river levels are expected to rise against the agency's own warning levels, which areas may flood and when, how sure the forecast is, and how it compares with the latest official bulletin | Write a number it did not pull from the record | Every figure checked against the record; forecasters' ratings |
| Auditor panel (four AI agents) | Challenges every draft and report before it reaches the forecaster, each member from its own angle: a statistician, a hydrologist, a data auditor and a wording checker. AI reviewers given different roles agreed better with human judges {CHAN24}. It scores every forecast against what happened | Block a release by itself: its flags inform the forecaster, who decides | Errors planted in past guidance |
| Alert agent (AI agent) | Sends signed guidance to the duty forecaster and the staff the agency designates, in the agency's language and channel, using the agency's warning levels, with the reason and the record; logs whether each item was read | Send unsigned text, issue a warning, or message anyone the agency has not designated | Delivery time, items per person per day, staff ratings |
| Q&A assistant (AI agent) | Answers staff questions such as "Why is this station rising?" or "How often was guidance like this right?", in English, only from signed releases and the record, and cites them. Asked whether a place will flood, it points to the official bulletin | Answer from outside the signed record | At least 160 questions written with agency staff, each answer rated by two people |
| River and forest watcher (AI agent) | As new images arrive, reviews what the watch models flagged: channels that narrowed, new sandbars, floating plants, new buildings on the banks, forest loss upstream. It removes false alarms such as cloud shadows, compares images taken at similar water levels, and lists changes for field checks, ranked by how much they could raise water levels | Report a change it cannot show in the images, or name who caused it | Changes planted in past images; field checks of flagged and randomly chosen stretches |
| Report writer (AI agent) | Each week, month and season, writes reports for agency managers and ASEAN bodies: how the guidance scored and was used, and which river and forest changes need attention. Every figure comes from the record | Write a number it did not pull from the record, or release a report without a signature | Errors planted in past reports; managers' ratings |
| Duty forecaster: the human gateway (agency) | The agency's own forecaster on duty reviews the guidance, the auditors' flags and the official bulletin, then signs off, changes or stops each release, and issues any warning under the agency's mandate | Be replaced by an agent | Time to a signed release; how many flags prove real; how many errors get past |
| Project engineer (project) | Keeps the system running and fixes faults | Release anything | Uptime and time to repair |
| Managers and agencies | Read the reports, plan maintenance, crews and budgets, and decide what to change | Hand a decision to an agent | Whether reports arrive on time and are used |

### 5.2 How a day runs

1. **As new data arrive,** the data steward checks each input and flags anything doubtful.
2. **The forecast models** run for every basin: rain one to ten days ahead, hourly river levels one to seven days ahead, and, where the flood-map library has passed its test, the areas likely to flood.
3. **The analyst** drafts each basin's guidance against the agency's warning levels and the latest official bulletin.
4. **The auditor panel** challenges the draft and flags its doubts.
5. **The duty forecaster** reviews the guidance and the flags, then signs it off, changes it, or stops it.
6. **The alert agent** sends signed guidance to the designated staff.
7. **All day,** the assistant answers staff questions from signed releases and the record.
8. **Afterwards,** gauges and radar images show what happened, and every forecast is scored.

On a quiet day this runs once. When a flood is building it runs as often as new data arrive, but routine updates go to a dashboard: the forecaster signs whenever guidance would change a warning level, within a time the agency sets. Guidance left unsigned beyond that time goes to the backup forecaster and then to the head of service, and designated staff see that guidance is pending, never silence. Each week, month and season, the watcher reviews new images and the report writer turns the record into reports, which pass the same gate. In the first year's shadow trials, guidance goes to a marked dashboard that forecasters review alongside their usual work without acting on it; if it shows a danger the official bulletin does not, the duty forecaster is told at once, and decides.

### 5.3 The human gateway: the agency's forecaster signs, and the agency decides

Every release passes a person with the authority to act on it: the agency's own forecaster on duty, on their existing shift and roster. That forecaster signs off, changes or stops each release, with a second signature where the agency's rules require one. Project staff keep the system running but cannot release anything.

Accountability follows the three parts that the UN's 2026 report on AI in early warning sets out: attribution, authority and redress {EW4ALLAI}.

- **Who is responsible.** The agencies remain accountable for what they issue, as today, and the project is accountable for the system and its errors. Each release carries the role of the person who signed it, and the log keeps the full record. No AI is ever accountable.
- **Who can overrule.** The duty forecaster can stop or change any output, and the agency can switch any agent off. Where the system and the official bulletin disagree, the bulletin prevails and the forecaster records why; disagreements are reviewed each week.
- **What happens when it goes wrong.** Anyone affected can ask why guidance was or was not given, and the log answers. Errors are corrected openly and reported as incidents, as ASEAN's guide on generative AI recommends {ASEANAI25}.

This is the human-in-the-loop approach that ASEAN's guide on AI governance and ethics asks of systems whose errors could cause serious harm: the AI recommends and people decide {ASEANAI24}. The guide also warns that people grow used to approving an AI's outputs and miss its occasional error, a tendency found in many studies {PARASURAMAN10}. So forecasters see the auditors' doubts, not only their approvals, and how many errors get past the gateway is measured. Only the agencies with that duty issue warnings, in line with the World Meteorological Organization's view that national services must remain the authoritative source of public warnings {WMOEC25}.

The assistant's answers are the one exception to signing. They go straight to the staff member who asked, marked as AI answers with their sources, and draw only on signed releases. The auditors check every answer afterwards, and the duty forecaster reviews any they flag.

### 5.4 Keeping the AI from making things up

Language models can state plausible falsehoods {HUANG25}, and answering from a system's own records reduces such errors but does not remove them: legal research tools built that way were still wrong 17% to 33% of the time {MAGESH25}. So no single safeguard is trusted on its own. Figure 4 shows the four safeguards that every release passes, the last of them the agency's forecaster.

@@FIG4@@

1. **The AI does not make the forecast.** Tested machine-learning models do. Language models only explain, check and deliver it, because they are unreliable at numerical forecasting: given the same inputs, an AI assistant forecast wildfire intensity poorly where a purpose-built model came close {RAMESH25}.
2. **Agents write only from the record.** Each agent retrieves what it needs from the shared record and writes from that, not from memory {LEWIS20}. Every number comes from a database query, and guidance, alerts and reports follow fixed formats whose figures are filled in by the queries.
3. **Software checks every figure.** Before a draft goes further, a program, not an AI, checks that every number, date and place in it matches the record, and removes any sentence without a source.
4. **The auditor panel challenges the draft.** Four agents with different roles look for errors, overclaiming and blame. Their doubts become flags.
5. **The agency's forecaster signs it off** (Section 5.3).
6. **The rules are enforced in software, not only in instructions.** Agents can send only signed text, only to recipients on the agency's list, and none can sign. Each agent is tested against attempts to trick it into breaking these rules.
7. **Errors are measured, not assumed away.** How often each agent states something its sources do not support is measured before use, after every change of model and each week in use, and published. Every error that gets through is logged, corrected and reported.

### 5.5 Other rules

- **Reports describe changes, not culprits.** No message names a person, company or community as the cause of a flood, a blocked channel or forest loss. Changes are reported by river stretch, never by property or owner; the agencies' agreements limit how findings may be used, and each report is checked for risks to the people who live there before it goes out.
- **Each agency sets which items its staff receive, and how many,** so that staff are not flooded with items. In one experiment, very high false-alarm rates led to worse decisions, and stating each forecast's chance improved them {LECLERC15}.
- **Everything is logged,** and every input, check, message and answer can be traced and replayed; staff names in the log are replaced by codes.
- **Data stay where the agencies and the law require.** The agencies' data are processed in their own country if they require it, if necessary with open-weight language models on local servers. Nothing is sent abroad without the permission that Viet Nam's law requires for weather and water data {VNLAW90}.
- **Three levels of publication.** Methods, code and results built from open data are published. Scores at the agencies' gauges are published with the agencies' consent, which is a condition for choosing a basin. The agencies' own data are never published.
- **The language model behind any agent can be replaced.** Each task uses the cheapest model that passes its tests, and every replacement is tested again before use.
- **Staff take part by consent.** The trials will have ethics approval before they start, staff are told what is recorded, and anyone can withdraw at any time."""))

S.append(("methods", """## 6. Methods

The methods follow the chain in Figure 2. Data are checked as they arrive (Section 5.1) and turned into forecasts and change reports, and every model is tested on past years it did not learn from, under a test plan registered before those years are opened (Section 6.9; Figure 5).

@@FIG5@@

### 6.1 Pilot basins

Two pilot basins are chosen with the partner agencies in the first three months, one in central Viet Nam and one in Indonesia (Section 9). The choice weighs:

- **Harm:** floods that recur and cost lives and livelihoods, such as those on the Thu Bon, which passed its 1964 record in October 2025 {AHAVN25OCT};
- **Records:** at least ten years of daily river levels and rain at the agencies' warning stations, with hourly levels for the test years, the agencies' archived forecasts, and live feeds during the trials;
- **Consent:** the agencies' agreement to share data and to publish scores at their gauges;
- **Dams:** live release data from any large dam upstream;
- **Visibility:** river stretches wide enough to be watched from space (Section 6.7), and forest change upstream;
- **Use:** a forecasting service with the mandate to warn, ready to take part on its forecasters' existing shifts.

Data agreements must be signed by the end of June 2027; a basin without them is replaced.

### 6.2 Data

Open data are free; the agencies' data are used under agreements, which may carry fees, and are processed where the agencies require. Global archives of river records cannot be passed on {GRDCPOLICY}, so the agencies' own records are the core of the project. Table 4 lists the main sources and what is known about their reliability in the region; Table 1 (Section 4.2) says who holds each and on what terms.

**Table 4. Main data sources and how reliable they are**

| What it measures | Main sources | How often | How reliable it is in the region |
| --- | --- | --- | --- |
| Rain that has fallen | Satellite rain from NASA (IMERG) and JAXA (GSMaP); the agencies' rain gauges | Every 30 minutes to an hour, available hours to months later | Catches most rain days but also reports rain on many dry ones, and is weak on amounts: against Indonesian gauges, IMERG correlated 0.39 to 0.44 by day and 0.03 to 0.28 by hour {RAMADHAN22}. In northern Viet Nam, no product caught days of 100 mm well {NOI26}. NASA advises adjusting with regional gauges {IMERGFAQ}, and the gauge-adjusted IMERG best reproduced flood peaks in Vietnamese basins {TRAN23} |
| Rain forecast | ECMWF's ensemble and its machine-learning model, both open since October 2025 {ECMWFOPEN}; NOAA's forecasts as a second opinion | Several times a day, up to 15 days ahead | ECMWF's annual evaluation scores its rain forecasts only against stations outside the tropics {ECMWFTM938}, and its model misjudges rain on mountains, sometimes too little and sometimes two to three times too much {ECMWFISSUES}, so the forecasts are corrected and scored for each basin |
| The season ahead | ECMWF's sub-seasonal and seasonal forecasts; Copernicus multi-model seasonal forecasts; sea temperatures | Weekly to monthly | In five monsoon regions of Viet Nam, which leave out the central region where the Viet Nam pilot is planned, ECMWF forecasts of rainy-season onset correlated 0.60 to 0.99 with the observed dates up to 40 days ahead, and beat climatology up to about 28 to 35 days {PHAMTHANH22}. In Indonesia, the average onset date across many gauges was predictable from July sea temperatures {MORON09}, while wet-season totals have been called "inherently unpredictable" {HAYLOCK01}. In mainland Southeast Asia, seasonal skill was limited to the first month {WANTHANAPORN25} |
| River levels and flow | The agencies' warning stations, hourly; dam releases where operators share them; GloFAS and Flood Hub forecasts; SWOT satellite water levels on large rivers | Hourly to daily; SWOT every few days to weeks | GloFAS version 4 was calibrated with 250 gauges across all of Asia {GLOFASCAL}, and version 5 with 1,314 {GLOFAS5CAL}; GloFAS scores its forecasts against its own simulation {HARRIGAN23}. SWOT measures rivers wider than about 100 m {FU24} |
| Flooded areas | Sentinel-1 radar, which sees through cloud; Copernicus Global Flood Monitoring maps {GFMOPENEO}; the Global Flood Database of past floods {TELLMAN21} | Each place every 6 to 12 days, with the two Sentinel-1 satellites now in orbit {ESAS1A, WAGNER26} | In the operator's 2025 quality report, twelve test cases scored a critical success index of 63.4% to 89.1%, counted only where the service maps and against reference maps drawn from the same radar images {SCHERF26}; another test, of twelve events, found 11.0% to 81.1% {WAGNER26}. The service's exclusion mask covers 71.1% of Asia's land, much of it ground well above the nearest river but also dense vegetation and, by design, cities; and in 2022 to 2024, with one satellite, it detected 73 of 104 test floods worldwide {WAGNER26} |
| River channels | Sentinel-2 (10 m, every 5 days) and Landsat (30 m, since the 1980s) when skies clear; Sentinel-1 radar through cloud | As images arrive | Bank lines from Sentinel-2 had root-mean-square errors of 4 to 6 m on the Mekong, checked against Google Earth images {THA22}. Cloud limits optical images: the Chao Phraya had five usable Sentinel-2 images from July to December 2024 {HAGENBEEK26}. Width changes on rivers narrower than 90 m are not reliable from Landsat {FENG22} |
| Forest and land cover | Hansen global forest change {HANSEN13}; JRC tropical moist forests {VANCUTSEM21}; RADD radar alerts, which cover insular Southeast Asia {RADDWUR} | Weekly to yearly | "Loss" in the Hansen maps "does not equate to deforestation" {GFWLOSS}. The JRC maps' overall accuracy is 89.0% in Asia {JRCTMF}; across the tropics, their disturbance maps miss 9.4% of disturbances and falsely flag 8.1% {VANCUTSEM21}. In a 2021 test in Sumatra, Sentinel-1 radar detections, the kind behind the alerts, caught 63% of forest disturbance, and 79% with Japan's ALOS-2 radar added {BALLING24} |
| Terrain | The agencies' elevation data and surveyed river cross-sections where they exist; FABDEM, with trees and buildings removed {HAWKER22}; river networks from MERIT Hydro and HydroSHEDS | Fixed | Even corrected global elevation models are off by about 2.9 m on average under forest and 1.1 m in towns, against 5.2 m and 1.6 m before correction {HAWKER22}, so flood maps use local surveys wherever they exist |
| People and assets | WorldPop and JRC population grids; open building footprints | Yearly | Used to say who lives in each forecast flood area |
| Flood impacts | The agencies' disaster records; ADINet {AHADMA} | Per event | Used to check forecasts against harm; small events are often missing |

Some sources carry non-commercial licences, such as FABDEM {FABDEMREADME} and the Global Flood Database {GFDEE}; they are used only as those licences allow. The satellites and datasets also change: Sentinel-1A retired in June 2026 {ESAS1A}, and the main record of satellite rain (IMERG Final) stopped in September 2025 while its next version is prepared {IMERGV08}. The data steward tracks such changes, and every model is scored again when an input changes.

### 6.3 The rainy season (objective 1)

For each basin, the start of the rainy season, by each agency's own definition, is forecast weeks ahead from ECMWF's sub-seasonal forecasts corrected to the basin's past seasons; onset forecasts have shown skill up to about a month ahead in Viet Nam's monsoon regions, in a study that left out the central region where the Viet Nam pilot is planned {PHAMTHANH22}, and from July sea temperatures for Indonesia's average onset across many gauges {MORON09}. The season's total rain is forecast only where past seasons show it to be predictable; in Indonesia it may not be {HAYLOCK01}, and where it is not, the system says so rather than issue a forecast. Both are tested on past seasons held out in turn, against climatology and the agencies' own outlooks.

### 6.4 Rain, one to ten days ahead (objective 2)

ECMWF's ensemble, with NOAA's as a second opinion, is corrected for each basin by a machine-learning model trained on ECMWF's archived re-forecasts against gauge-adjusted satellite rain and the agencies' gauges; ECMWF's machine-learning ensemble is added once enough of its forecasts have been archived. The output is each basin's rain, and the chance of heavy rain, for each of the next ten days. It is scored against rain gauges with standard measures for probability forecasts (the continuous ranked probability score, and the Brier score for heavy-rain thresholds), against the raw forecasts and climatology.

### 6.5 River levels, one to seven days ahead (objective 3)

A long short-term memory network, the kind of machine-learning model behind the strongest results in the field {KRATZERT19, NEARING24}, is first trained on hundreds of gauged basins, so that it learns from floods larger than any in a single basin's record, and is then fitted to the agencies' warning stations. It forecasts hourly river levels one to seven days ahead, with uncertainty ranges, from observed and forecast rain, soil moisture, dam releases and, near the coast, tides. Alongside it, the GloFAS and Flood Hub forecasts are corrected with the same local gauges, so that every forecast is compared on equal terms. All are tested on locked past years at each warning station against the agencies' own archived forecasts, the corrected global forecasts and persistence (assuming the level stays as it is), flood by flood: floods caught, missed and falsely warned at the agency's warning levels, and the error in timing, by lead time. Where the new model does not beat the others at a station, the system passes on the best of them. That choice is made on some of the locked years and scored on the others, so the published record of the forecast passed on is not inflated by the choice.

### 6.6 Where and when floods will reach (objective 4)

Forecast river levels are turned into flood maps from a library computed in advance, one map for each level, with a hydraulic model run on the agencies' elevation data and surveyed river cross-sections where they exist, and on corrected global elevation models elsewhere {HAWKER22}. The map library is built offline: for one basin in the first year, tested before the mid-term review, and for the second basin from April 2028. Maps enter live guidance only where they have passed the registered test. The maps are checked against radar maps of past floods {WAGNER26} and reported impacts, by the critical success index (how much of the flooded area they caught, net of false alarms); timing is checked at gauges, where arrival can be measured. Where radar cannot see, under forest and in towns, the check relies on reports, and the map says so.

### 6.7 River and forest watch (objective 5)

**Channels.** Each basin's watch runs as often as the satellites allow: radar from Sentinel-1 every 6 to 12 days through cloud {WAGNER26}, and Sentinel-2 and Landsat images when skies clear {HAGENBEEK26}. A baseline is mapped in the first dry season from images taken at similar water levels, since a channel's visible width changes with the level. The watch models then flag channels that narrowed, new sandbars {LI24}, floating plants {JANSSENS22}, new buildings on the banks, and sand-mining barges on large rivers {GRUEL21}, each only on stretches wide enough for the images to show it; width changes on rivers narrower than about 90 m are not measured from Landsat {FENG22}. No satellite shows the river bed, so every flagged change, and a random sample of unflagged stretches, is checked in the field, which measures both false alarms and misses. Each confirmed change is ranked by how much it could raise water levels, upstream and downstream, in the hydraulic model with surveyed cross-sections where available, and by the people living where the water would rise.

**Forests.** Forest change in each part of a catchment comes from yearly maps {HANSEN13, VANCUTSEM21} and, in Indonesia, weekly radar alerts {RADDWUR}; areas are estimated from a checked random sample, and plantation harvests are separated from forest loss {GFWLOSS}. Its effect on floods is studied, not assumed: a process-based model of each basin, of the kind used in Jambi {TARIGAN18}, is run with past and present land cover, and the change in flood peaks, not only in runoff, is reported for each part of the catchment, with its uncertainty (RQ5). This is a model experiment, not proof of cause.

### 6.8 The AI agents (objective 6)

Each agent runs on a language model that can reach only the shared record and its own tools, and sending is limited in software to signed text and listed recipients (Section 5.4). Before any trial, each is tested: on past data with planted faults (data steward); on past guidance and reports with planted errors (analyst, auditor panel, report writer); on past images with planted changes (river and forest watcher); and on at least 160 questions written with agency staff, including questions the record cannot answer and attempts to trick it, each answer rated by two people (assistant). Whether the agents help is tested directly: forecasters work through replays of past floods, such as October 2025 on the Thu Bon, with and without the agents, in random order, and the time to a signed release and the errors caught are compared (RQ6). Error rates, response times and costs are measured from the first trial.

### 6.9 Test plan and what success looks like

Before the past years are opened for testing, the test plan is registered and published: the locked test years, the archived and frozen benchmark forecasts, a few primary measures, the minimum number of floods needed for a verdict, and a correction for the number of comparisons. At the call's mid-term review on 1 April 2028 {ASTIF}, each part receives one of three verdicts: pass, fail, or not enough evidence. Only the parts that pass go into full trial seasons in the second year; parts judged "not enough evidence" keep running in shadow mode, which adds seasons. Table 5 gives the targets; the exact thresholds are agreed with the agencies when the plan is registered.

**Table 5. What success looks like at the mid-term review**

| Part | Primary measure, on locked past years | It passes if |
| --- | --- | --- |
| Rainy-season onset | Error in the onset date, by lead time | It beats climatology and the agencies' own outlooks at lead times of two weeks or more |
| Rain, 1 to 10 days | Continuous ranked probability score for basin rain | It beats ECMWF's raw forecast and climatology, and the agency's own rain forecast where archived, at each lead time it is issued for, 1 to 10 days; lead times that fail are not issued |
| River levels, 1 to 7 days | Floods caught, missed and falsely warned at the agencies' warning levels; error in timing | It catches more floods than the best benchmark at a lead time of at least one day, without more false alarms, at most warning stations with at least ten floods in the test years |
| Flood maps | Critical success index against radar maps of past floods | It is at least as good as the global forecast maps for the same floods |
| River watch | Share of flagged changes confirmed in the field; share of changes found by random checks that it missed | Most flags are confirmed, and the miss rate is published |
| AI agents | Planted errors caught; answers with an unsupported claim; time to a signed release in replays | No released figure differs from the record; the upper 95% bound on unsupported answers is below 5%; the assistant answers most questions the record can answer; signed releases are no slower with the agents than without |

A station with too few floods to judge gets "not enough evidence", not a pass.

### 6.10 Trials (objective 7)

**First year: shadow trials.** In Viet Nam from September to December 2027 and in Indonesia from November 2027 to February 2028, the system runs live and its guidance goes to a marked dashboard that the agencies' forecasters review alongside their usual work, without acting on it. Outside the season, forecasters work through replays of past floods, and each real flood is followed by a debrief.

**Second year: full trial seasons.** In Viet Nam from September to December 2028 and in Indonesia from November 2028 to February 2029, the parts that passed run with the agencies' forecasters signing off live guidance.

The trials measure, against the registered plan, the floods caught, missed and falsely warned and the lead time of each forecast; whether forecasters read each item, how quickly, and what they did or would have done; their ratings; and how many errors the human gateway caught or let through."""))

S.append(("new", """## 7. What is new

The main thing this system adds is integration. The pieces of flood early warning are scattered across national agencies, regional centres and global services, most covering one part (Section 2), and the UN's Early Warnings for All plan counts "fragmentation and gaps in water and climate data at the local, national and regional levels" among the biggest challenges in managing the risks of floods and droughts {EW4ALLPLAN}. This system joins them end to end: every source flows into one shared record that every part works from, and one chain of forecasts runs from the season ahead to the hours before a flood. We found no flood service in the region, national or global, that does this with each link tested in each basin, or that combines a regular satellite watch of river channels and forests, forecasts tested in the open at each warning station, guidance to the agencies' forecasters with its record, and an assistant that answers questions about it. Three things set it apart: one system in place of scattered pieces, prevention upstream of the flood, and an ecosystem of AI agents that checks, explains and delivers every forecast to the agencies' own forecasters, who sign each release.

| What this system adds | What exists today | Why it matters |
| --- | --- | --- |
| One system, end to end: every source in one shared record, and one chain from the season ahead to the hours before a flood | Seasonal outlooks {ASEANCOF26, BMKGONSET26}, river forecasts {GLOFASMV, GOOGLEFF}, flood maps {GFMOPENEO}, forest maps {HANSEN13} and, in Thailand, arrival times as an aim {ONEMAP26}, each from a different body. We found none that joins them and tests them in each basin | Agencies plan the season and act in the days before a flood from one consistent, checked picture, instead of piecing sources together |
| A satellite watch of river channels: narrowing, sandbars, plants blocking the flow and new buildings on the banks, compared at similar water levels and checked in the field | GISTDA maps water hyacinth so that agencies can dredge {GISTDA25}, and research has mapped such changes on large rivers {THA22, LI24, JANSSENS22}. We found no service that tracks narrowing, sandbars or new buildings on the banks for flood risk | Agencies can clear or protect the stretches that matter most before the season |
| Forest loss upstream, with its effect on flood peaks estimated in model experiments | Forest loss is mapped every year {HANSEN13}, and GloFAS's model uses land cover from 2015 {LISFLOODLU}. We found no flood service that uses recent forest loss as a sign of rising flood risk | Land-use and restoration decisions can weigh flood risk with evidence from each basin, where the global evidence is mixed {VANDIJK09, BATHURST20} |
| Forecasts tested in the open at each warning station, under a plan registered in advance, against the agencies' own forecasts and the corrected global ones | The MRC publishes average accuracy at its Mekong stations {MRCWEEKLY}; GloFAS scores its forecasts against its own simulation {HARRIGAN23}; Flood Hub labels each gauge's confidence {FLOODHUBCONF}. We found no national service that publishes, station by station, how often its warnings were right, missed or false | Agencies can choose the best forecast for each station and weigh each warning by its record |
| AI agents that check every input and challenge every draft before the forecaster sees it, with every check recorded | Much checking and comparing still falls on forecasters as floods build, though Viet Nam's SmartMet system is replacing manual analysis {VISTA25}; satellite rain and global forecasts carry known errors in the region {MACLEOD21, RAMADHAN22} | Errors can be caught before they reach anyone; whether the agents help is tested against forecasters working without them |
| Guidance to each agency's duty forecaster and designated staff, with the reason and the record | Public alerts by text message, app, cell broadcast, loudspeakers and Android {BMKGIBF26, GOOGLEFF, VNDMS26, DDPMCB26, EWS1294}. We found none in ASEAN with a record of how often such warnings came true | Forecasters see what concerns them, and how far to trust it, without searching |
| Answers to staff questions from signed records, with sources | Bulletins, websites and apps; an experimental Thai assistant answers questions about current water levels {AIYA}. We found no flood service in ASEAN with an assistant that answers questions about its own forecasts and their record | Staff can ask "Why is this station rising?" and get an answer with its sources |
| Weekly, monthly and season reports: how the guidance scored and was used, and which river and forest changes need attention | Situation updates during and after floods {AHAVN25OCT}, and a record of disasters after they happen {AHADMA} | Managers see whether warnings work, and where to act before the next season |
| One open method, and in the second year an open scorecard of the global forecasts at the pilot basins' gauges and any other gauges whose owners agree | Each country's own systems and scales | Results compare across borders |

**Why it is strong**

- **It joins what already exists, in one system.** It brings the agencies' own forecasts, GloFAS, Flood Hub, Copernicus's flood maps, the Flash Flood Guidance System and satellite forest maps into one shared record rather than rebuilding them, and is designed to work through the agencies with the duty to warn: on the Mekong, it would use the forecasts of the Mekong River Commission, which serve its members' national warning systems {MRCABOUT}, and in Thailand it would add to the new One Map rather than compete with it.
- **It answers the call and ASEAN's plans.** It applies AI to satellite and climate data for a hazard that crosses borders, the focus of the call's second category {ASTIF}, and serves "environmental and disaster resilience", a target domain of ASEAN's plan for science, technology and innovation for 2026 to 2035 {APASTI}. It is consistent with AADMER's commitment to early warning {AADMER05}, the first priority programme of AADMER's work programme for 2026 to 2030 {JAIFPP1}, and ministers' 2025 commitment to "innovative technologies for end-to-end multi-hazard early warning systems" {AADMER20}. It puts into practice the vision of "impact-based forecasting using AI and big data" in ASEAN's framework on anticipatory action {ASEANAA22}, and it follows the World Meteorological Organization's line that AI should complement existing forecasting, with national services the authoritative source of warnings {WMOEC25, WMOCG25}.
- **It respects the agencies' mandates.** The agencies' own forecasters sign and issue, in line with the law in Indonesia and Viet Nam {IDLAW31, VNLAW90}. The system is designed to make their work faster and better checked, RQ6 tests whether it does, and it never competes with the official bulletin.
- **It works upstream of the flood.** Forecasts warn of the water; the river watch shows where clearing channels and protecting banks could lower water levels before the season, and model experiments estimate what forest loss upstream may do.
- **It is honest about what is known.** The test plan is registered before the test years are opened, there are three possible verdicts (pass, fail, not enough evidence), every result is published, misses included, and the effect of forest loss is studied rather than assumed.
- **The timing is right.** In November 2025, disasters in ASEAN affected 5.3 times the five-year average number of people {AHANOV25}, floods are still affecting millions this season {AHAWDU26}, and both AADMER's work programme and the Mekong River Commission's strategic plan begin their 2026 to 2030 cycles {JAIFPP1, MRCPLAN25}.
- **It is open, and its costs are measured.** Its open data are free, its code and results are published, and the cost of running it, including the language models, is measured in the first year."""))

S.append(("impact", """## 8. Impact

**Who benefits**

- **Forecasters and staff at the disaster, water and weather agencies in the pilot basins:** tested forecasts at their own warning stations, checked guidance for each basin, answers to their questions, and reports on how the guidance performed.
- **People living along the pilot rivers:** warnings that the agencies with the duty to warn can issue earlier or target better, where the tests show the forecasts allow it.
- **River and land managers:** a ranked, field-checked list of channel and forest changes to act on before the rains.
- **ASEAN and Mekong bodies:** the AHA Centre, which monitors hazards and shares information across the region {AHADMA}, and the Mekong River Commission, whose forecasts serve its members' national systems {MRCABOUT}, gain an open, tested method and a scorecard of the global forecasts at the pilot basins' gauges and any others whose owners agree.

**What changes**

- **From scattered sources to one picture:** rain, river, satellite and forest data and every forecast sit in one shared record, checked as they arrive, so forecasters no longer have to bring them together themselves.
- **From forecasts to action:** each forecaster receives checked guidance for their basin, with its reason and its record.
- **From response to prevention:** channel and forest changes are found, checked and ranked before the season, so maintenance and land-use decisions can come first.
- **From trust to evidence:** every forecast is scored station by station, so agencies can choose the best one for each station and weigh each warning by how often similar ones came true.
- **Across borders:** one open method that any ASEAN member can run and check, starting with Viet Nam and Indonesia.

**Why it is worth doing**

Floods are the region's most common disaster {ASEANAA22}, and a single bad season can cost a country tens of billions of dollars {WBTHAI12}. One estimate for Europe's continental flood alerts put the benefit at about 400 euros per euro invested, assuming every alert was acted on {PAPPENBERGER15}, and volunteers passing on AI-based flood alerts improved preparation in a randomized trial in India {JAGNANI24}. Beyond the pilot basins, a planning scenario of ASEAN's joint disaster response plan projects transboundary flooding in the Lower Mekong that would affect more than 8.8 million people {ARMOR5}.

We do not claim lives or money saved. The project measures what can be measured: how often forecasts were right, how early they came, whether forecasters read and used them, and which river and forest changes agencies addressed. The lasting results are open code, methods and results; trained agency staff; data-sharing agreements; a scorecard of the global forecasts at the pilot basins' gauges and any others whose owners agree; and a tested system that the agencies whose forecasters sign it can run after the grant."""))

S.append(("workplan", """## 9. Work plan

Nothing goes live untested (Figure 6). The project runs for 24 months, from April 2027 to March 2029, and the project uses the call's mid-term review, on 1 April 2028, as its go-or-stop point {ASTIF}. The first year builds the system, tests every forecast on locked past years under the registered plan, and runs shadow trials; the second runs full trial seasons for the parts that pass. The pilot basins are chosen with the agencies in the first three months. This plan assumes one in central Viet Nam, where floods peak from September to December, and one in Indonesia, where the rainy season runs from about November to March.

@@FIG6@@

- **Set-up, April to June 2027.** Agreements with the agencies on data, including archived forecasts and warnings, live feeds, consent to publish scores and staff time; the choice of basins; registration of the test plan. Data agreements must be signed by the end of June 2027.
- **Past-year tests, July to December 2027.** Once data agreements are signed, the data feeds and the rain, river-level and season forecasts are built and tested on locked past years, with flood maps for the first basin; method tests on open records start in April. A basin replaced in July has a shorter test period, and its parts may be judged "not enough evidence" at the mid-term review.
- **River and forest baselines, May to October 2027.** Dry-season baselines and field checks, with the first watch reports before each flood season: in August in Viet Nam and in October in Indonesia.
- **AI agents, April 2027 to March 2028.** The data steward and the auditor panel first, then the analyst, the alert agent, the assistant, the watcher and the report writer, each tested on past floods with planted errors before it joins a shadow trial.
- **Shadow trials:** Viet Nam, September to December 2027; Indonesia, November 2027 to February 2028.
- **Mid-term review, 1 April 2028.** Each part passes, fails or is found to lack evidence; only the parts that pass go on to full trial seasons, and parts that lack evidence keep running in shadow mode.
- **Second year, April 2028 to March 2029.** Flood maps for the second basin and the scorecard of the global forecasts; full trial seasons in Viet Nam (September to December 2028) and Indonesia (November 2028 to February 2029).
- **Handover and final report, January to March 2029.** Code, methods and results published; agency staff trained to run the system."""))

S.append(("risks", """## 10. Risks and how we manage them

| Risk | How we manage it |
| --- | --- |
| Agencies cannot share data, share them late, or charge fees | Agreements covering live feeds, consent to publish scores and any fees are signed by the end of June 2027; a basin without them is replaced. If no agency in a country agrees, the work there goes on without station forecasts, and we propose deciding at the mid-term review whether it continues (Section 4.4) |
| National law gives public forecasts and warnings to the national services, and in Viet Nam requires a licence for others | The agencies' own forecasters sign and issue; the system gives them guidance and issues no warnings; any licence or permission needed for data or forecasting is arranged at set-up {VNLAW90, IDLAW31} |
| Too few floods in the test years to judge | The verdict is "not enough evidence", not a pass; such parts keep running in shadow mode in the second year, which adds seasons |
| The new forecasts are no better than existing ones | At each station the system passes on whichever forecast scores best; the checking, guidance and prevention work still applies |
| Dam releases change rivers at short notice | Live release data are a condition for choosing a basin with large dams; without them, no forecasts are given below the dams |
| Clouds hide the ground from optical satellites in the rainy season | Floods and channels are mapped mainly with radar, which sees through cloud; channel baselines are mapped in the dry season |
| Guidance waits unsigned during a flood | It goes to the backup forecaster and then the head of service, and designated staff see that guidance is pending; each agency sets the time limits |
| An AI agent states something false or is tricked | Four safeguards, the last the agency's forecaster (Section 5.4); sending is limited in software; agents are tested against attacks; error rates are measured and published |
| False alarms wear down trust | Each agency sets its own thresholds and how many items its staff receive; every item shows its record |
| Reports on forest loss or channels are read as blame | Changes are reported by river stretch, never by owner; agreements limit use; each report is checked for risks to residents (Section 5.5) |
| Forecasters have no time for a new tool | Guidance arrives on their existing shifts and channels; staff time is agreed at set-up; whether the agents save time is measured |
| Staff prefer to ask questions in their own language | Guidance and alerts are in the agency's language; during the project the assistant answers in English, and other languages are added only after they pass the same tests |
| A data feed or a model fails during a flood | The data steward flags the gap at once, guidance says what is missing, and the official bulletin remains the reference |"""))

S.append(("limits", """## 11. Limitations

- **Few seasons.** Even two years give at most two seasons per country, so the verdicts rest mainly on tests on past years, and some will be "not enough evidence".
- **River floods, not every flood.** The project forecasts river floods in the pilot basins. Flash floods in small, steep catchments and floods from overwhelmed city drains rise faster than these forecasts allow {HAPUARACHCHI11, CHITWATKULSIRI23}; for these, in Viet Nam, the system shows the guidance that the Southeast Asia Flash Flood Guidance System already provides {SEAFFGS22}, rather than duplicating it; in Indonesia, which that system does not cover {WMOSEAFFGS22}, flash floods are outside the project's scope.
- **What satellites cannot see.** Radar misses floodwater under forest canopy and between buildings {SHEN19}, and floods that come and go between satellite passes {WAGNER26}, so the maps used to score the forecasts are incomplete there. Clouds often block optical images in the rainy season {WILSON16}. Width changes on rivers narrower than about 90 m cannot be measured reliably from 30 m images {FENG22}; Sentinel-2's 10 m images are finer {THA22}, though we found no test of them on rivers that narrow, and no satellite image shows a blocked culvert, a clogged drain or silt building up on a river bed, which need field checks and boat surveys {HACKNEY21}.
- **Flood maps depend on terrain data.** Where there are no local surveys, even corrected global elevation models are off by metres under forest {HAWKER22}, so maps there are less certain, and say so.
- **Forest loss is a risk factor, not a proven cause.** The effect of forest loss on large floods is still debated {VANDIJK09, BATHURST20}. The project estimates it in model experiments (RQ5) and never says that forest loss caused a particular flood.
- **Gauges limit what can be tested.** Where records are short, or the curves that turn river levels into flows are out of date {BHANDARI23}, forecasts lean on global models and carry more uncertainty, which every item states.
- **Satellite rain is imperfect.** Satellite rain products over- or underestimate heavy rain {RAMADHAN22, ARYASTANA22}, so the forecasts use rain gauges wherever agencies share them.
- **AI errors are reduced, not removed.** The safeguards in Section 5.4 lower the rate of AI errors but cannot bring it to zero, which is why the agency's forecaster signs every release.
- **English only, for now.** During the project the assistant answers in English."""))

S.append(("qa", """## 12. Questions and answers

### The forecasts and the watch

**How accurate will it be?**

We do not know yet, and we will not claim a number before the tests: no version of this flood system has been built. Research shows that AI forecasts of river flow can match or beat the best global systems where data are rich {KRATZERT19, NEARING24}, but they are weaker in the data-poor basins common in the region {NEARING24, HARRIGAN20}. So every forecast is tested on locked past years at the agencies' own warning stations, against the agencies' forecasts and the corrected global ones, under a plan registered in advance; Table 5 says what counts as success. The results are published, including where it loses.

**Why not just use Google's Flood Hub or GloFAS?**

We use them, as parts of one system. They already cover the region {GLOFASMV, FLOODHUBCOV}, and the system corrects them with local gauges and compares them with its own forecasts at each station. GloFAS publishes its forecasts' skill against its own simulated flows {HARRIGAN23}, and Flood Hub labels each gauge's confidence {FLOODHUBCONF}, but neither scores forecasts at the agencies' own gauges and warning levels, watches the channels and forests upstream, or sends guidance through the agency's forecaster with its record. Where our forecast does not beat theirs at a station, the system passes on theirs.

**Can satellites see whether a river is clogged?**

Partly. On rivers wide enough to be seen, satellite images show channels that narrow, sandbars that grow, floating plants such as water hyacinth, and sand mining on large rivers {FENG22, LI24, JANSSENS22, GRUEL21}. They cannot show a blocked culvert, a clogged drain or silt on a river bed, and width changes on rivers narrower than about 90 m are not reliable from 30 m images {FENG22}. So every flagged change, and a random sample of other stretches, is checked in the field.

**Does deforestation cause floods?**

Evidence from Peninsular Malaysia and Sumatra shows that replacing forest with plantations can increase runoff and flooding {TANSOO16, TARIGAN18}. Whether forest loss makes the largest river floods worse is still debated {VANDIJK09, BATHURST20}. So the project estimates its effect in model experiments for each pilot basin (RQ5), and never says that forest loss caused a particular flood.

**Why Viet Nam and Indonesia?**

The call asks for at least two ASEAN countries {ASTIF}. Their flood seasons, September to December in central Viet Nam and about November to March in much of Indonesia, both fall within each project year, so each year holds a trial season in each; and both countries suffered deadly floods in late 2025 {AHAVN25OCT, ANTARA26}. The pilot basins are chosen with the agencies at the start (Section 6.1).

**What about flash floods and floods in cities?**

They rise faster than these forecasts allow {HAPUARACHCHI11, CHITWATKULSIRI23}. The project focuses on river floods. In Viet Nam it shows the guidance that the Southeast Asia Flash Flood Guidance System already provides {SEAFFGS22} rather than duplicating it; in Indonesia, which that system does not cover {WMOSEAFFGS22}, flash floods are outside the project's scope.

**How far ahead will warnings come?**

The aims are the start of the rainy season weeks ahead, rain one to ten days ahead and hourly river levels one to seven days ahead (Section 3). How far ahead a forecast is still useful differs by station, so the tests find the lead time at which each forecast still beats the alternatives, and that is what the system promises.

### The AI agents and the human gateway

**Is this allowed under national law?**

It is designed to be: the system gives guidance to the national services, whose own forecasters sign and issue warnings under their mandates {VNLAW90, IDLAW31}; it issues none itself. Any licence or permission needed for data exchange or forecasting is arranged with the agencies at set-up.

**What happens if the system and the official bulletin disagree?**

The official bulletin prevails. The forecaster records why the guidance differed, and every disagreement is reviewed each week; disagreements and their outcomes are part of the published record.

**Why are AI agents needed at all?**

Because the hard part of a flood warning is often the work around the forecast: checking dozens of data feeds, writing guidance for each basin, getting it to the right person at night, and answering their questions. ASEAN's framework on anticipatory action notes that more forecasts do not always lead to timely action {ASEANAA22}. Whether the agents actually help is tested: forecasters work through replays of past floods with and without them (Section 6.8).

**What stops an agent from making things up?**

Four safeguards on every release: drafts written only from the record, a software check of every figure, a panel of four AI auditors, and the agency's forecaster, who signs (Section 5.4). The rules are enforced in software, and error rates are measured and published, because no safeguard removes errors entirely {MAGESH25}.

**Who is accountable if a warning is wrong or missed?**

The agencies remain accountable for the warnings they issue, as today, and the project for the system and its errors. No AI is ever accountable (Section 5.3). Every release carries the signer's role, and the log shows what each agent did.

**Will the system issue public warnings?**

No. Only the agencies with that duty do. The system gives their forecasters tested forecasts and checked guidance; they decide what to tell the public.

**Why does the assistant answer only in English?**

Because it must be tested before it is trusted, and the project has the time and the question sets to test one language well. Guidance and alerts are in the agency's own language; other languages for the assistant are added only after they pass the same tests.

**What will the language models cost?**

Each task uses the cheapest model that passes its tests, and the costs are measured from the first trial and published.

### Use, data and governance

**Who owns the data?**

The agencies keep their data, which are processed where they require and never published. Results built from open data, and the methods and code, are published; scores at the agencies' gauges are published with their consent (Section 5.5).

**Will reports blame companies or communities for floods?**

No. Reports describe changes by river stretch, never by owner (Section 5.5). Findings go to the agencies first, and they decide what is made public.

**What do agencies need to provide?**

River and rain gauge records and live feeds, their archived forecasts and warnings for the test years, release data for any large dam, forecasters' time on their existing shifts, consent to publish scores at their gauges, and their judgement on what helps. What each one makes possible, and what happens without it, is set out in Table 1 (Section 4.2).

**What if the agencies do not share their data?**

Then the project does less, but it does not stop. Most of the chain runs on open data: rain and season forecasts, satellite rain, radar flood maps, and satellite images of rivers and forests. No open source replaces the river levels at the agencies' warning stations, so without them there are no station forecasts. A basin without agreements by the end of June 2027 is replaced. If no agency in a country agrees, the work there goes on as flood maps, the river and forest watch, the season outlook and a limited check of the global forecasts against water heights measured from space, and we propose deciding at the mid-term review whether it continues (Section 4.4).

**What happens at the mid-term review, and after the project?**

On 1 April 2028, each part passes, fails or is found to lack evidence against the targets registered at the start; only the parts that pass go into the second year's trial seasons (Section 6.9). After March 2029, the system can be run by the agencies whose forecasters sign it, with its code, methods and results open.

**How does this fit with the AHA Centre and the Mekong River Commission?**

It is built to complement them. The AHA Centre monitors hazards and shares information across ASEAN {AHADMA}, and the Mekong River Commission's forecasts serve its members' national systems {MRCABOUT}. The project offers both an open, tested method and a scorecard of the global forecasts at the pilot basins' gauges and any others whose owners agree; on the Mekong itself, the system would use the Commission's forecasts rather than replace them.

**Has any of this been tried?**

The flood system has not been built yet. Every part is first tested on past years it did not learn from, under a plan registered in advance (Section 6.9)."""))
