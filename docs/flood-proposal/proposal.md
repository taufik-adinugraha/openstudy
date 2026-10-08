# ASEAN Flood Early Warning and Prevention

*A proposal to join the scattered pieces of flood early warning in Southeast Asia into one system: forecasts from the season ahead to the hours before a flood, a satellite watch of the rivers and forests that shape floods, and checked guidance for the forecasters who issue the warnings.*

## Abstract

Floods are Southeast Asia's most common disaster, and the pieces needed to warn of them already exist, but they are scattered. Seasonal outlooks, rain and river forecasts, satellite flood maps and forest maps come from different national agencies, regional centres and global services. Most cover one part. GloFAS links several, and Thailand's new One Map brings four agencies' data together, but we found none that joins them all, from the season ahead to the hours before a flood, tested in each basin. Forecasters still bring much of it together themselves. Over 24 months, this project joins these pieces into one open system, end to end, and builds and tests it with national agencies in Viet Nam and Indonesia in two pilot river basins. Every source flows into one shared record and is checked as it arrives, and one chain of machine-learning forecasts runs from the season ahead to the hours before a flood: the start of the rainy season, rain one to ten days ahead, hourly river levels at the agencies' warning stations one to seven days ahead, and where floods will reach. Satellites watch the river channels and forests that shape floods, on rivers wide enough to be seen; every flagged channel change, and a random sample of other stretches, is checked in the field before it is reported, and forest loss is checked on a random sample. AI agents check every input, draft guidance for each basin, challenge it before release, write regular reports, and answer staff questions from signed records. Each agency's own duty forecaster signs off every release and issues warnings as today; no AI issues a warning, and the assistant's answers are checked after they are given. Every forecast is tested on past years under a test plan registered in advance, against the agencies' own forecasts where they are archived, the global forecasts and simple benchmarks such as climatology. At the call's mid-term review in April 2028, each part passes, fails or is found to lack evidence, and only the parts that pass go into full trial seasons in the second year; parts that lack evidence keep running in shadow mode. All results are published, failures included; scores at the agencies' gauges are published with their consent.

**Keywords:** flood forecasting; early warning; data integration; satellite remote sensing; river monitoring; forest loss; AI agents; human oversight; ASEAN

## Key terms in plain language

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
| **Critical success index** | A score for flood maps: of all the area that either flooded or was mapped as flooded, the share the map got right. One is perfect |

## 1. Background

Floods are the most common disaster on record in Southeast Asia, and 13% of ASEAN's people and USD 926 billion of its capital stock are exposed to them [1]. Losses can reach national scale. Thailand's 2011 floods affected more than 13 million people, killed more than 680 and caused USD 46.5 billion in damage and losses [2]. Their damage alone was greater than the World Bank's estimate of the damage that all ASEAN members together could expect from every hazard once in 100 years [3].

The last two years have been severe. In September 2024, Typhoon Yagi and the monsoon affected over 5 million people in five ASEAN countries and killed 701 [4]. In late October 2025, a station on Bach Ma Peak in central Viet Nam recorded 3,211 mm of rain in less than four days, and the Thu Bon River passed its 1964 record [5]; a month later, floods in central Viet Nam left 102 people dead or missing and flooded 202,567 houses [6]. In late November 2025, floods and landslides in Aceh, North Sumatra and West Sumatra killed 1,189 people, by Indonesia's count of 12 January 2026 [7], while floods in southern Thailand killed 168 and affected 2.9 million [8]. Across ASEAN that month, disasters affected 23.22 million people, 5.3 times the five-year average, and floods made up 67.5% of all events [9]. This year, floods have affected 4.1 million people in Bangkok and 47 provinces of Thailand since 16 September, as of 5 October [10], and 414,450 people in Lao PDR, with losses of about USD 224.7 million [11].

Reported floods in the region have risen over the past 30 years, though part of the rise reflects better reporting [12]. The IPCC finds no consistent trend in observed rainfall across Southeast Asia, but projects more heavy rain over much of Asia, and higher, longer floods in the Mekong Delta from climate change, land subsidence and local human activity [13].

Warnings reduce these losses when they arrive in time and people act on them. Europe's flood alert service was estimated to return about 400 euros for every euro invested, assuming that every alert was acted on [14]. In a randomized trial in Bihar, India, reported in a working paper, villages where volunteers passed on alerts based on AI flood forecasts prepared better and cut household medical costs by 30% [15]. Forecasts alone are not enough: ASEAN's framework on anticipatory action notes that "an increased availability of forecasts does not always lead to adequate and timely action" [1].

ASEAN has made early warning a shared duty. Its disaster agreement, AADMER, commits its members to establish, maintain and periodically review early warning arrangements, and to cooperate in monitoring hazards that cross borders [16]. Its work programme for 2026 to 2030 makes risk assessment, monitoring and early warning the first of its five priority programmes [17], and ministers committed in 2025 to invest in "innovative technologies for end-to-end multi-hazard early warning systems" [18]. ASEAN's framework on anticipatory action pictures "impact-based forecasting using AI and big data" [1], and the Mekong River Commission's plan for 2026 to 2030 makes "enhancing data, monitoring, and predictive capabilities for decision support" one of its five core areas [19]. This project puts that vision into practice for floods, under the call's second category, AI for Space, Earth, Ocean and Climate Intelligence [20].

## 2. What exists today, and the gap

The region already forecasts floods, but in pieces. National services forecast rain and river levels, several push alerts to phones, global AI forecasts cover every ASEAN country but Singapore, and satellites map flooded land and forest loss. Most come from a different agency or service and cover one part (Figure 1 and Section 2.1). GloFAS links several, and Thailand's new One Map brings four agencies' data together, but we found none that joins them all, from the season ahead to the hours before a flood, tested in each basin. ASEAN's 2025 trend report gives an example of the cost of separate work: in Indonesia, where separate agencies handle disaster risk and climate adaptation, the split leads to incoherent risk management, with "sectoral scattered data, and data mismatch" [12]. What we found missing is one system that joins these pieces, and some of the work around and upstream of the forecasts: a service that tracks changes in river channels, which decide how much water a river can carry, and recent forest loss, which affects how much rain runs off, as signs of flood risk; a chain from the season ahead to the hours before a flood, tested in each basin; published records, station by station, of how often warnings were right, missed or false; and checked guidance, with its record, for each agency's forecasters.

> **Figure 1.** Today the pieces of flood early warning are scattered; the project joins them in one system.
>
> Top, today: six sources, each from a different body (season outlook from ASEAN and the agencies; rain forecasts from ECMWF and the agencies; river forecasts from the agencies and GloFAS; gauges and dams from the agencies; flood maps from Copernicus; forest maps from global data sets), each reaching the duty forecaster separately, who pieces them together. Bottom, with this project: the same six sources flow into one shared record (every source in one place, checked as it arrives), one chain of forecasts runs from it (season, rain, river levels, flood reach, plus the river and forest watch), and the duty forecaster receives checked guidance and signs it.

### 2.1 Live systems today, and who runs them

Many flood systems already run in the region. The tables below list the main ones we found in October 2026: who runs each, what it does today, and what this project adds to it. The list is not complete; for example, we did not review the national sites of Lao PDR and Myanmar, both covered by Google's forecasts [21].

**Regional and global systems**

| System | Who runs it | What it does today | What this project adds |
| --- | --- | --- | --- |
| GloFAS, the Global Flood Awareness System | The EU's Copernicus Emergency Management Service | River-flow forecasts, outlooks up to seven months ahead, and forecasts of flood extent [22]. It scores its forecasts against its own simulated river flows, and its model against gauges where it has gauge data [22, 23] | Uses its forecasts as an input and a benchmark, corrects them with the agencies' live gauge readings, which GloFAS does not collect in this region [24], and scores them at each warning station |
| Flood Hub | Google | AI forecasts of river floods up to seven days ahead in every ASEAN country but Singapore, with a confidence label for each gauge, and of urban flash floods up to 24 hours ahead since March 2026; alerts through Google Search, Maps and Android [21, 25, 26, 27] | Scores it at the agencies' warning stations next to their own forecasts, and passes on whichever does best at each station |
| Global Flood Monitoring | The EU's Copernicus Emergency Management Service | Maps of flooded land from every Sentinel-1 radar image, after the fact [28] | Uses the maps to check forecasts, and adds forecasts of where water will reach before it does |
| Mekong flood forecasts | The Mekong River Commission's Regional Flood and Drought Management Centre | Daily water-level forecasts and warnings at 22 points on the Mekong in the wet season, with average accuracy in weekly reports, and flash-flood guidance twice a day [29, 30, 31]. Its One Mekong app has AI features [32] | On the Mekong, uses its forecasts rather than replacing them; adds an open, tested method and a scorecard of the global forecasts |
| Southeast Asia Flash Flood Guidance System | A WMO system, with Viet Nam as the regional centre since 2022 | Guidance on flash floods and landslides for Viet Nam, Cambodia, Lao PDR and Thailand, from very-short-range forecasts, radars and rain gauges [33, 34] | In Viet Nam, shows its guidance alongside the project's rather than duplicating it: the project forecasts river floods (Section 11) |
| ASEAN Climate Outlook Forum | The ASEAN Specialised Meteorological Centre | Consensus outlooks of seasonal rainfall, with a statement on when the monsoon starts, one season ahead [35] | Adds onset forecasts for each pilot basin, scored at the end of every season |
| Disaster monitoring and ADINet | The AHA Centre | Monitors hazards across ASEAN, and keeps a public record of disasters after they happen [36] | Uses the record to check forecasts against harm, and adds forecasts before the event |

**National systems**

| System | Who runs it | What it does today | What this project adds |
| --- | --- | --- | --- |
| Indonesia: weather and climate forecasts | BMKG, the national weather agency | Is designing impact-based forecasts up to ten days ahead and AI nowcasts one to six hours ahead, to be piloted first around Jakarta, and, with other agencies, a shared real-time monitoring dashboard [37]; publishes the start and peak of the rainy season for each season zone [38] | Corrects and scores rain forecasts with the agencies' gauges, and adds river levels and flood reach at the pilot basin's warning stations |
| Indonesia: Citarum flood forecasting and warning system | The Ministry of Public Works' river-basin office for the Citarum | Real-time flood predictions for the Citarum, with a second phase completed in June 2025 [39] | Tests forecasts in the open at each warning station, with one method for every basin |
| Viet Nam: hydro-meteorological forecasts | The Department of Hydro-Meteorology | Machine-learning rain forecasts for the next few hours [40]; warnings of heavy rain and floods two to three days ahead, reported to be about 75% reliable; its SmartMet system is replacing manual analysis, cutting the time to issue a bulletin from 5–8 hours to 2–3 [41] | Scores river-level forecasts station by station, the agency's own next to the global ones, with its consent; the agency's forecasters sign every release |
| Malaysia: national flood forecasting and warning programme | The Department of Irrigation and Drainage | Monsoon flood forecasts seven days ahead and warnings to agencies two days ahead; three river basins in 2022, with 74 planned by 2030 [42] | Not a pilot country: the method, code and scorecard are open for any agency to use |
| Thailand: One Map | The government, with the Meteorological Department, GISTDA, the Hydro-Informatics Institute and the Big Data Institute | Launched in September 2026: brings four agencies' water and disaster data into one place, with AI analysis, rain watch areas 24 to 48 hours ahead and real-time water levels, and the stated aim of showing how many hours water will take to reach an area [43] | Not a pilot country: the project complements it with a chain from the season ahead, tested in the open, and a river and forest watch |
| Thailand: waterway obstructions | GISTDA, Thailand's space agency | Maps water hyacinth in rivers from satellite images so that agencies can dredge before the flood season [44] | Extends the watch to channel narrowing, sandbars and buildings on the banks, each checked in the field |
| Philippines: river-basin flood forecasting | PAGASA, the national weather agency | Flood forecasting and warning for major river basins, such as the Pampanga, Agno, Bicol and Cagayan [45] | Not a pilot country: the method, code and scorecard are open for any agency to use |
| Public alerts | Indonesia's BMKG (mass text messages), Viet Nam's Disaster and Dyke Management Authority (the VNDMS app), Thailand's Department of Disaster Prevention and Mitigation (cell broadcast), and People in Need with Cambodia's authorities (EWS1294) | Warnings to phones and, in Cambodia, also by voice call, radio and village loudspeakers, before or as disasters happen [37, 46, 47, 48] | Leaves public alerts to them: the system issues none, and sends checked guidance to agency staff |

**What is different, in short**

- **One system, end to end.** Most systems above cover one part; GloFAS links several, and One Map brings four agencies' data together. We found none that links the season ahead, the rain, the river levels and the flood's reach and timing in one chain, tested in each basin.
- **Tested in the open, station by station.** GloFAS publishes skill against its own simulated flows [23], Google the accuracy of its global model [49], the Mekong River Commission the average accuracy at each Mekong station [30], and Viet Nam an overall reliability of about 75% [41]; we found no national flood service in ASEAN that publishes, for each warning station, how often its warnings were right, missed or false. The project publishes this for every pilot station, for its own forecasts, the agencies' and the global ones.
- **Prevention upstream.** Channel changes and forest loss are mapped and studied, but we found no service that tracks narrowing, sandbars, new buildings on the banks or recent forest loss as signs of flood risk; GISTDA's maps of water hyacinth, made so that rivers can be dredged, come closest [44].
- **Checked guidance for the forecaster.** Every release reaches the agency's own forecaster with its reasons and its record, passes four safeguards, and is signed, with the signature recorded (Section 5); staff can ask an assistant that answers from that record.
- **It adds; it replaces nothing.** The project uses the live systems' outputs, passes on whichever forecast scores best at each station, chosen on some past years and scored on others, and leaves public warnings to the agencies that issue them (Section 4.5).

### 2.2 Where the gaps are

The table below sets the same systems against what agencies need, and shows what is still missing.

| Need | What exists today | What is missing | What we add |
| --- | --- | --- | --- |
| Knowing how wet the season will be | Seasonal outlooks from ASEAN's climate centre, BMKG and GloFAS (Section 2.1); SEADRIF, a regional disaster-insurance facility, offers a tool that gives the probability of a flood from satellite data and hydrological history [1] | We found no national service that publishes how accurate its onset forecasts have been | An outlook for each pilot basin of when the rains start, scored at the end of every season |
| Rain in the coming days | BMKG's forecasts and nowcasts, Viet Nam's machine-learning rain forecasts, flash-flood guidance from the Mekong River Commission and the WMO system, and Google's urban flash-flood forecasts (Section 2.1) | We found no national service in ASEAN that publishes, river by river, how often its warnings were right, missed or false | Rain forecasts for each pilot basin, one to ten days ahead, scored against rain gauges |
| River levels and flood warnings | The Mekong River Commission's forecasts, Malaysia's national programme, Indonesia's Citarum system, Google's Flood Hub and GloFAS (Section 2.1) | Published scores are averages or quality labels. We found no national flood service in ASEAN that publishes, for each warning station, how often its warnings were right, missed or false | Hourly river-level forecasts at the agencies' warning stations, tested against the agencies' own forecasts and the global ones at the same stations |
| Where and when the water will reach | Flood-extent forecasts from GloFAS and Flood Hub, the arrival times Thailand's One Map aims to show, and Copernicus's maps of flooded land after the fact (Section 2.1) | We found no service that links the season ahead, the rain, the river levels and the flood's reach and timing in one chain, tested in each basin | One chain from the season ahead to the hours before a flood, each link scored against what happened |
| Rivers that can carry the water | GISTDA's maps of water hyacinth in Thai rivers (Section 2.1) | We found no service that tracks channel narrowing, sandbars or buildings on riverbanks from satellite images to assess flood risk | A regular satellite watch of each pilot river, with every flagged change checked in the field |
| Land that soaks up rain | Forest loss is mapped every year worldwide from satellites [50]. GloFAS's hydrological model takes its forest and urban cover from a land-cover map of 2015 [51] | We found no flood service in the region that uses recent forest loss in a catchment as a sign of rising flood risk | Forest loss upstream of each pilot river, reported with its possible effect on floods from model experiments |
| Getting warnings to people | Public alerts by text message, app, cell broadcast, voice call, radio, loudspeakers and Android (Section 2.1) | We found no alert in ASEAN that comes with a record of how often such warnings came true; Flood Hub labels each gauge's confidence [26] | Guidance to each agency's duty forecaster, with the reason and the record of how often such guidance was right |
| Answering questions | Websites, bulletins and apps. An experimental Thai assistant answers questions about current water levels at ThaiWater stations [52], and the MRC's One Mekong app has AI features [32] | We found no flood service in ASEAN with an assistant that answers questions about its own forecasts and their record | An assistant that answers staff questions from the system's signed records, in English, with its sources |

### 2.3 What research has shown

- **AI models of river flow beat conventional ones where data are rich.** Driven by observed weather, a deep-learning model trained on 531 catchments in the United States simulated flow in catchments it had never seen better than models calibrated for each one [53], and held up better than conventional models for extreme floods left out of its training [54]. Google's global model, tested on gauges it had not learned from, forecast extreme flows five days ahead about as reliably as GloFAS describes the same day [49].
- **Evidence for the region is thin.** In the paper's Asia group, Google's model was not shown to beat GloFAS for floods expected once in 5 or 10 years. It did better in smaller basins than in larger ones, and its authors note that the countries with the least river data are the hardest to forecast well [49]. An earlier version of GloFAS simulated river flow poorly in patches that include Thailand, and least well in catchments under 10,000 km², though its errors were small in large parts of Southeast Asia [55]. In Myanmar, where observations exist, its probabilities were significantly overconfident [56]. In Cambodia, the curves that turn river levels into flows are out of date, which makes even checking the global forecasts hard [57].
- **Satellite rain is reliable over a month, less so over a day or an hour.** Against Indonesian gauges, the satellite rain product GPM IMERG matched monthly rain well, daily rain moderately (correlation 0.39 to 0.44) and hourly rain poorly, and it generally overestimated rain [58]. During typhoons in the Philippines, near-real-time products disagreed at the peaks: GSMaP overestimated, while IMERG and PERSIANN considerably underestimated [59].
- **Radar sees floods through cloud, but not everywhere or every day.** Open floodwater is mapped automatically with acceptable accuracy, but floods under vegetation and in cities are not yet mapped reliably [60]. Copernicus's Global Flood Monitoring service typically delivers maps within five hours of an image, yet a significant share of floods goes undetected because no satellite passes at the right time [61].
- **Rivers change, and on large rivers the changes can be seen from space.** Over 37 years, 37% of the world's river stretches wider than 90 m showed significant trends in width [62]. Satellite images have mapped bank erosion along the Mekong in Cambodia [63], sandbars on the lower Mekong [64], water hyacinth on the Saigon River with 91% accuracy [65], and sand mining from barges on the Mekong and the Ayeyarwady [66, 67]. On the lower Mekong, extraction far exceeds the river's natural sand supply, enough to lower the bed and destabilise the banks [68]. But 30 m Landsat images cannot reliably measure width changes on rivers narrower than 90 m [62], and Southeast Asia is among the cloudiest regions on Earth, which limits optical images in the rainy season [69].
- **Forests and floods: the evidence is mixed.** In Peninsular Malaysia, converting inland forest to oil palm and rubber increased the number of days flooded in the wettest months [70], and in Jambi, Sumatra, more forest meant less rain turning quickly into runoff [71]. Across countries, one study linked forest loss to more floods [72], but a re-analysis found that population density explained far more of the reported floods [73], and field evidence shows that part of the disagreement comes from how floods are compared, with forested and cleared catchments behaving alike at the highest flows [74]. Paving over land does raise flood peaks: in the United States, by about 3.3% for each percentage point of a catchment paved or built over [75].
- **Flash floods are the hardest case.** Better rain forecasts have stretched flash-flood lead times to about six hours, but unknown future rain remains the largest source of error [76]. Flash floods have become Malaysia's most frequent natural disaster [77]. The Flash Flood Guidance System already serves more than 60 countries [78], including Viet Nam, Cambodia, Lao PDR and Thailand through the regional centre led by Viet Nam [33, 34].
- **AI agents are beginning to enter early warning.** A 2026 report for the UN's Early Warnings for All initiative describes China's MAZU framework, an integrated system that links risk knowledge, warnings and mandated response, and multi-agent AI systems for flood warning, such as one in Trinidad and Tobago that lets disaster managers ask about conditions in plain language while people keep control of alerts; it calls for human oversight of life-safety decisions [79].

The gap is not the lack of a flood forecast: AI forecasts already cover the region, and this project builds its own only to test them against the existing ones at the agencies' gauges, keeping whichever does best at each station. The gap is integration: one system that brings the scattered pieces together, with one chain from the season ahead to the hours before a flood, tested in the open in each basin. It is also prevention, by watching the rivers and forests that shape floods, and the work that turns forecasts into action, checked, explained and signed by the agencies' own forecasters. Section 4 explains how the project joins the pieces.

## 3. Objectives and research questions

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
| RQ6. Do AI agents make forecasters' work faster and more reliable? | Forecasters work through replays of past floods with and without the agents, in random order; compare errors caught and time to a signed release |

## 4. How the project joins the scattered pieces

The pieces of flood early warning exist, but different bodies hold them, on different terms (Section 2). This section explains how the project joins them: the chain the system acts on, where each piece comes from, how the pieces become one record, what happens if a source is closed, what the project reuses and what it builds, and how AI agents take on work that now falls on people.

### 4.1 From rain to harm, and where the system acts

Rain becomes harm in a chain (Figure 2). Monsoon rains, storms and typhoons fall on a catchment. What the land cannot absorb runs off into the rivers. When a river carries more than its channel can hold, water spreads past its banks and reaches homes, farms, schools and roads.

> **Figure 2.** Framework: how rain becomes harm, and where the system forecasts and watches.
>
> Top row, how rain becomes harm: Rain (rainy season, storms, typhoons) → Runoff (water the land cannot absorb) → River (flow, and what the channel holds) → Flood (water spreads past the banks) → Harm (lives, homes, crops, schools). Middle row, what the system forecasts and watches: Rain forecast (season start and rain 1–10 days; FORECAST) linked to Rain; Forest watch (forest loss, land-use change; WATCH) linked to Runoff; River levels (1–7 days ahead; channel changes; FORECAST and WATCH) linked to River; Flood forecast (where and when water will reach; FORECAST) linked to Flood. Bottom row, the decisions it supports: Prepare (plans, supplies for the season); Guard forests (restore where loss raises risk); Clear channels (dredge, remove blockages); Warn and move (people, animals and goods).

The system acts on this chain in two ways. It forecasts three links: the rain (when the season starts, and the rain one to ten days ahead), the river levels (one to seven days ahead), and where and when the flood will reach. It also watches two links that people can change: the forests and land that affect how much rain runs off, and the river channels that decide how much water they can carry. Each forecast and each change it reports supports a decision by the agencies: preparing for the season, guarding forests, clearing channels, and warning and moving people before the water arrives.

### 4.2 Where each piece comes from

Most pieces are open. Weather centres, space agencies and research groups publish them free of charge, and the project takes each one from its official service. The pieces the agencies hold are fewer but central: above all, the river levels at their warning stations, which no open source replaces. Table 1 lists each piece, who holds it, on what terms, and what the project does if it cannot get it.

**Table 1. Where each piece comes from, and what we do without it**

| Piece | Who holds it | Terms | If we cannot get it |
| --- | --- | --- | --- |
| Rain forecasts, up to 15 days ahead | ECMWF (its ensemble and its machine-learning model) and NOAA | Open and free, including for commercial use [80, 81] | Always available |
| The season ahead | ECMWF and the EU's Copernicus Climate Change Service | Seasonal forecasts are open, under a CC BY licence since July 2025 [82]. ECMWF data beyond its free set may carry service charges [80] | If charges apply and cannot be met, onset forecasts rely on the seasonal forecasts and sea temperatures |
| Rain that has fallen | Satellites: NASA (IMERG) and CHIRPS. Rain gauges: the agencies | Satellite rain is free [83, 84]. Gauge data come by agreement: in Indonesia, BMKG's online service gives monthly data for the last two years, and finer data are requested, with fees set by government regulation [85, 86] | Satellite rain alone, which is weak on daily amounts (Table 4); rain forecasts are then scored against satellite rain |
| River levels at the warning stations | The agencies | By agreement, with live feeds during the trials | No open source replaces them (Section 4.4) |
| Archived forecasts and warnings for the test years | The agencies | By agreement | The new forecasts are compared only with persistence, climatology and the global forecasts |
| Global river forecasts | Copernicus (GloFAS) and Google (Flood Hub) | GloFAS is free to reproduce, adapt and combine with other data [87]. Google offers Flood Hub data to researchers and experts through an API [25] | GloFAS alone serves as the global benchmark |
| Past river records | The Global Runoff Data Centre (GRDC) | Free for research only, and not to be passed on [88]. Its records for Indonesia end in 2010, and for Viet Nam in 1994 [89] | The river-level model learns from the agencies' records alone |
| Water levels from space | NASA and the French space agency CNES (the SWOT satellite) | Open, with no period of exclusive access [90] | Always available, but only for rivers wider than about 100 m [91] |
| Dam releases | Dam operators | By agreement | No forecasts are given below the dams (Section 10) |
| Flooded areas | Sentinel-1 radar and Copernicus Global Flood Monitoring (EU) | Free, full and open [92] | Always available |
| River channels and forests | Sentinel-1 and Sentinel-2 (EU), Landsat (United States), global forest-change maps | Free and open [92, 93, 94] | Always available |
| Terrain and soil | The Copernicus elevation model and FABDEM; ERA5-Land, which includes soil moisture. Surveyed river cross-sections: the agencies | The elevation model is free [95]; FABDEM only for non-commercial use [96]; ERA5-Land is open [82]. Surveys come by agreement | Global elevation models, which are off by about 5 m on average under forest, and about 2.9 m even after trees are removed [97]; flood maps there are labelled as less certain |
| People and past floods | WorldPop population maps; the agencies' disaster records | WorldPop is open [98]. Disaster records come by agreement | Population maps, and the events reported by the AHA Centre [36] |

### 4.3 How the pieces become one record

Joining the pieces is routine work, done the same way every day:

1. **Collected automatically.** Each open source is fetched from its official service as soon as it is published. The agencies' data arrive through a feed agreed with each agency.
2. **Put on one map and one clock.** Every input is tied to the same river network and basin boundaries, and each warning station to its stretch of river. Times are stored in one standard (UTC) and shown in local time, and units are converted to one set. Every value keeps its source, its version and the time it arrived.
3. **Checked as it arrives.** The data steward (Section 5.1) flags late or missing files, stuck gauges and readings out of place. It never drops a reading.
4. **Kept as it was known.** Forecasts are stored as issued, and every input with the time it arrived. Any past day can then be re-run with only what was known on that day. This keeps the tests on past years honest, and lets anyone trace a release back to its sources.

Every part of the system, from the forecast models to the AI agents, works from this one record. The agencies' data stay where the agencies and the law require (Section 5.5).

### 4.4 If a source is closed

- **Most of the chain needs no one's permission.** Rain and season forecasts, satellite rain, radar flood maps, satellite images of rivers and forests, terrain and population maps are all open (Table 1). With them alone, the project can map floods, watch rivers and forests, forecast the season, and score the global forecasts.
- **Four things need the agencies:** the river levels at their warning stations; their archived forecasts and warnings for the test years, against which the new forecasts are judged; the rain gauges, dam releases and river surveys that sharpen the forecasts; and the forecasters who sign each release. No open source replaces the station records, and without the archived forecasts the new ones are compared only with persistence, climatology and the global forecasts. The global archive of river records cannot be passed on, and for these two countries it ends in 2010 and 1994 [88, 89]. GloFAS's data centre collects live gauge readings only for Europe; for the rest of the world it focuses on historical records [24].
- **Sharing is made easy, and worth it.** The agencies' data can stay in their own country, only results they approve are published, and any fees are agreed at the start. Viet Nam's law allows its public hydro-meteorological units to sign contracts and partnerships with organisations at home and abroad to provide hydro-meteorological services, and requires the permission of the competent state agency before such data are given to foreign organisations outside international treaties [99]; that permission is sought at set-up. In return, each agency gets its own data checked and joined with every open source, and its forecasts scored station by station.
- **If a basin's data are not agreed by the end of June 2027,** the basin is replaced (Section 6.1).
- **If no agency in a country agrees,** the work there goes on without station forecasts: flood maps, the river and forest watch, the season outlook, and a limited check of the global forecasts against water heights measured from space on rivers wider than about 100 m [91]. The project then delivers less, and we propose deciding at the call's mid-term review, on 1 April 2028, whether it continues [20].
- **Before agreements are signed,** the river model is pre-trained and checked on daily river-flow records free for research, such as GRDC's 235 stations in Thailand, extended to 2025 in June 2026 [100]; this tests the method, not hourly level forecasts at the pilot stations. Under GRDC's terms, the scores are published and the records are not [88].

### 4.5 What the project reuses, and what it builds

The project does not rebuild what others already do well. It reuses those services, and builds only what is missing (Table 2).

**Table 2. What the project reuses and what it builds**

| Part | Who does it today | What the project does |
| --- | --- | --- |
| Global weather forecasts | ECMWF and NOAA | Reuses them, corrects them for each basin, and scores them against gauges |
| Global river forecasts | GloFAS and Google's Flood Hub | Reuses them as inputs and as benchmarks, corrects them with local gauges, and passes on whichever forecast scores best at each station, chosen on some past years and scored on others |
| Flood maps after the event | Copernicus Global Flood Monitoring | Reuses them to check forecasts, and adds forecasts of where water will reach before it does |
| Forest-loss maps | Global maps and radar alerts [50, 101] | Reuses them, and estimates what loss upstream means for floods in each basin |
| Warnings to the public | The agencies, through their own channels (Section 2.1) | Leaves them as they are: the system issues no warnings |
| One chain from the season ahead to the hours before a flood, tested in each basin | We found none (Section 2) | Builds it |
| A record, station by station, of how often warnings were right, missed or false | We found none published in ASEAN | Builds it, with the agencies' consent |
| A satellite watch of river channels for flood risk | Thailand maps water hyacinth so that agencies can dredge [44]. We found no service that tracks narrowing, sandbars or new buildings on the banks for flood risk | Builds it |
| Recent forest loss as a sign of rising flood risk | We found no flood service in the region that uses it | Builds it |
| Checked, explained guidance for the duty forecaster, with its record | We found no alert in ASEAN that comes with its record | Builds it, with AI agents (Section 5) |
| Answers to staff questions from the forecasts' own record | We found no flood service in ASEAN that offers them | Builds it |

### 4.6 How AI agents ease today's work

Joining the pieces is not only a data task. Today, much of the collecting, checking and comparing falls on agency staff while a flood builds. AI agents can take on that work, so that the forecaster's time goes to the decision (Table 3). Section 5 describes each agent.

**Table 3. What is hard today, and what the agents do**

| What is hard today | What the agents do | Who decides |
| --- | --- | --- |
| Data are scattered and do not match. ASEAN reports "sectoral scattered data, and data mismatch" where separate agencies handle disaster risk and climate adaptation [12], and the UN's Early Warnings for All plan counts "fragmentation and gaps in water and climate data" among the biggest challenges [102] | The data steward collects every source into one record, on one map and one clock (Section 4.3) | Agency staff see every source in one place |
| Sensors fail in known ways: sudden spikes, level shifts, drift, impossible values and gaps [103] | The data steward flags doubtful readings as they arrive, and never drops them | The forecaster sees every flag |
| Forecasts disagree, and more forecasts do not always lead to timely action [1]. At typhoon peaks in the Philippines, one satellite rain product overestimated rain and two underestimated it [59] | The analyst drafts one guidance per basin: what each forecast says against the agency's warning levels, which one has scored best at that station, and how sure it is. The alert agent sends signed guidance to the designated staff | The duty forecaster signs, changes or stops it |
| Few outside the agencies can see how often warnings came true: we found no national service in ASEAN that publishes it for each warning station (Section 2). In a trial in India, trust in alerts grew as they became more accurate [15] | The auditor panel scores every forecast against what happened, and every release carries its record | The agency decides what is published |
| Very high false-alarm rates worsen decisions, and stating each forecast's chance helps [104] | Each agency sets which items its staff receive, and how many | The agency |
| AI can state things that are false | Four safeguards check every release, the last being the agency's forecaster (Section 5.4) | The forecaster |
| Staff questions and regular reports add to the forecasting team's work | The assistant answers staff questions from signed releases, in English; the report writer drafts weekly, monthly and season reports | A person signs every report |

The agents do not replace the forecasters. They take on the collecting, checking, comparing and drafting. Whether that makes the work faster and more reliable is tested with forecasters on replays of past floods (RQ6).

## 5. The AI ecosystem: agents that check, explain and deliver

A flood forecast helps only if it is right, if the person who must act sees it in time, and if they trust it enough to act. Today much of that work falls on agency forecasters and staff, who bring together rain readings, river levels, radar images and bulletins themselves, often at night as the water rises. The UN's Early Warnings for All action plan calls for warnings to reach everyone at risk, the "last mile", and proposes AI to help scale them [102]. This project works one step earlier, between the forecast and the forecaster: it builds an ecosystem of AI agents around the forecasts to do that work for the agencies (Figure 3). Each agent has one job, works from the system's own records, and reports to a person. The agencies keep their mandates. In Indonesia, public weather and climate forecasts and warnings come only from BMKG, unless another law says otherwise [105]; in Viet Nam, other bodies may forecast only under licence, and disaster authorities and state media must use the national service's bulletins [99]. So the system gives guidance to each agency's own duty forecaster, who signs off every release and issues warnings as today; no agent issues a warning.

An AI agent, here, is a program built on a large language model, the technology behind AI assistants, that can use tools: it can query the system's database, run a check, draft a message or answer a question, and record what it did.

> **Figure 3.** The AI ecosystem: machine learning forecasts and watches; AI agents check, explain and deliver; people decide.
>
> A daily ring around one shared record (every input, forecast, check, message and answer, logged; flags wait for a person). Satellite, weather and river data → 1 Data steward (AI agent: checks every input; flags doubtful data) → 2 Forecast and watch models (machine learning: forecast rain, levels, floods; spot river and forest change) → 3 Analyst (AI agent: drafts each basin's guidance, with reasons) → 4 Auditor panel (4 AI agents: challenges every output; scores every forecast) → sign-off → 5 Alert agent (AI agent: sends signed guidance to designated staff) → Agency staff (human: decide and act: warn, send crews, evacuate) ↔ 6 Q&A assistant (AI agent: answers questions from the signed record, in English). Duty forecaster (human gateway: from the agency; signs off every release). Band for each week, month and season, built from the record, checked by the auditor panel and signed off by a person: River and forest watcher (AI agent: checks what the models spot; sends it for field checks) → Report writer (AI agent: weekly, monthly and season reports) → sign-off → Managers and agencies (human: plan maintenance, crews and land-use decisions).

### 5.1 What each part does

| Part | What it does | What it may never do | How it is tested |
| --- | --- | --- | --- |
| Data steward (AI agent) | Checks every dataset as it arrives: late or missing files, rain gauges stuck at zero, river gauges that jump or shift [103], radar images with gaps, readings from the wrong place. It flags doubtful data but never withholds them: a record flood can look like a fault, so forecasts with a doubtful extreme are run both with and without it | Drop or change a reading, except by a fixed, published rule such as a value outside physical limits | Faults planted in past data, and past record floods, such as October 2025 on the Thu Bon, that must pass through |
| Forecast and watch models (machine learning) | Forecast the rainy season, the rain, hourly river levels and where floods will reach; detect changes in channels and forests in satellite images (Section 6) | Change without being tested again under the registered test plan | Locked past years, against the agencies' own forecasts and the global ones |
| Analyst (AI agent) | Drafts guidance for each basin's duty forecaster: where rain and river levels are expected to rise against the agency's own warning levels, which areas may flood and when, how sure the forecast is, and how it compares with the latest official bulletin | Write a number it did not pull from the record | Every figure checked against the record; forecasters' ratings |
| Auditor panel (four AI agents) | Challenges every draft and report before it reaches the forecaster, each member from its own angle: a statistician, a hydrologist, a data auditor and a wording checker. AI reviewers given different roles agreed better with human judges [106]. It scores every forecast against what happened | Block a release by itself: its flags inform the forecaster, who decides | Errors planted in past guidance |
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

Accountability follows the three parts that the UN's 2026 report on AI in early warning sets out: attribution, authority and redress [79].

- **Who is responsible.** The agencies remain accountable for what they issue, as today, and the project is accountable for the system and its errors. Each release carries the role of the person who signed it, and the log keeps the full record. No AI is ever accountable.
- **Who can overrule.** The duty forecaster can stop or change any output, and the agency can switch any agent off. Where the system and the official bulletin disagree, the bulletin prevails and the forecaster records why; disagreements are reviewed each week.
- **What happens when it goes wrong.** Anyone affected can ask why guidance was or was not given, and the log answers. Errors are corrected openly and reported as incidents, as ASEAN's guide on generative AI recommends [107].

This is the human-in-the-loop approach that ASEAN's guide on AI governance and ethics asks of systems whose errors could cause serious harm: the AI recommends and people decide [108]. The guide also warns that people grow used to approving an AI's outputs and miss its occasional error, a tendency found in many studies [109]. So forecasters see the auditors' doubts, not only their approvals, and how many errors get past the gateway is measured. Only the agencies with that duty issue warnings, in line with the World Meteorological Organization's view that national services must remain the authoritative source of public warnings [110].

The assistant's answers are the one exception to signing. They go straight to the staff member who asked, marked as AI answers with their sources, and draw only on signed releases. The auditors check every answer afterwards, and the duty forecaster reviews any they flag.

### 5.4 Keeping the AI from making things up

Language models can state plausible falsehoods [111], and answering from a system's own records reduces such errors but does not remove them: legal research tools built that way were still wrong 17% to 33% of the time [112]. So no single safeguard is trusted on its own. Figure 4 shows the four safeguards that every release passes, the last of them the agency's forecaster.

> **Figure 4.** From draft to release: four safeguards, the last the agency's own forecaster.
>
> How guidance or a report is checked before it reaches anyone. 1 Grounded draft (AI agent: from the shared record; numbers come from queries) → 2 Figure check (software: every number, date and place must match the record) → 3 Auditor panel (4 AI agents: four roles challenge the draft; doubts become flags) → 4 Human gateway (the agency's forecaster: the duty forecaster reviews flags, then signs or stops it) → Released (to designated staff, with sources and signer's role). A draft that fails the figure check goes back to be redrafted; a release the duty forecaster stops does not go out. Every step is logged: each release can be traced to its sources and its signer.

1. **The AI does not make the forecast.** Tested machine-learning models do. Language models only explain, check and deliver it, because they are unreliable at numerical forecasting: given the same inputs, an AI assistant forecast wildfire intensity poorly where a purpose-built model came close [113].
2. **Agents write only from the record.** Each agent retrieves what it needs from the shared record and writes from that, not from memory [114]. Every number comes from a database query, and guidance, alerts and reports follow fixed formats whose figures are filled in by the queries.
3. **Software checks every figure.** Before a draft goes further, a program, not an AI, checks that every number, date and place in it matches the record, and removes any sentence without a source.
4. **The auditor panel challenges the draft.** Four agents with different roles look for errors, overclaiming and blame. Their doubts become flags.
5. **The agency's forecaster signs it off** (Section 5.3).
6. **The rules are enforced in software, not only in instructions.** Agents can send only signed text, only to recipients on the agency's list, and none can sign. Each agent is tested against attempts to trick it into breaking these rules.
7. **Errors are measured, not assumed away.** How often each agent states something its sources do not support is measured before use, after every change of model and each week in use, and published. Every error that gets through is logged, corrected and reported.

### 5.5 Other rules

- **Reports describe changes, not culprits.** No message names a person, company or community as the cause of a flood, a blocked channel or forest loss. Changes are reported by river stretch, never by property or owner; the agencies' agreements limit how findings may be used, and each report is checked for risks to the people who live there before it goes out.
- **Each agency sets which items its staff receive, and how many,** so that staff are not flooded with items. In one experiment, very high false-alarm rates led to worse decisions, and stating each forecast's chance improved them [104].
- **Everything is logged,** and every input, check, message and answer can be traced and replayed; staff names in the log are replaced by codes.
- **Data stay where the agencies and the law require.** The agencies' data are processed in their own country if they require it, if necessary with open-weight language models on local servers. Nothing is sent abroad without the permission that Viet Nam's law requires for weather and water data [99].
- **Three levels of publication.** Methods, code and results built from open data are published. Scores at the agencies' gauges are published with the agencies' consent, which is a condition for choosing a basin. The agencies' own data are never published.
- **The language model behind any agent can be replaced.** Each task uses the cheapest model that passes its tests, and every replacement is tested again before use.
- **Staff take part by consent.** The trials will have ethics approval before they start, staff are told what is recorded, and anyone can withdraw at any time.

## 6. Methods

The methods follow the chain in Figure 2. Data are checked as they arrive (Section 5.1) and turned into forecasts and change reports, and every model is tested on past years it did not learn from, under a test plan registered before those years are opened (Section 6.9; Figure 5).

> **Figure 5.** The forecast chain and the river and forest watch: what each model forecasts, the data it uses, and how it is scored.
>
> Chain of machine-learning models: Season outlook (weeks to months ahead; sub-seasonal and seasonal forecasts, sea temperatures) → Rain (1 to 10 days ahead; ECMWF and NOAA forecasts, satellite rain, rain gauges) → River levels (hourly, 1 to 7 days; gauges, dam releases, soil moisture, global forecasts, corrected) → Flood reach (where and when; corrected elevation, radar maps of past floods). Forest watch (weekly to yearly; forest-loss maps, radar alerts, land cover) feeds land cover to the river-level model; Channel watch (as images arrive; Sentinel-1 radar, Sentinel-2 and Landsat images) feeds channel shape to the flood-reach model. Scored on locked past years: season, past seasons held out one at a time; rain, against rain gauges; river levels, floods caught, missed and false; flood reach, radar maps and reported floods; watch, field checks and random samples.

### 6.1 Pilot basins

Two pilot basins are chosen with the partner agencies in the first three months, one in central Viet Nam and one in Indonesia (Section 9). The choice weighs:

- **Harm:** floods that recur and cost lives and livelihoods, such as those on the Thu Bon, which passed its 1964 record in October 2025 [5];
- **Records:** at least ten years of daily river levels and rain at the agencies' warning stations, with hourly levels for the test years, the agencies' archived forecasts, and live feeds during the trials;
- **Consent:** the agencies' agreement to share data and to publish scores at their gauges;
- **Dams:** live release data from any large dam upstream;
- **Visibility:** river stretches wide enough to be watched from space (Section 6.7), and forest change upstream;
- **Use:** a forecasting service with the mandate to warn, ready to take part on its forecasters' existing shifts.

Data agreements must be signed by the end of June 2027; a basin without them is replaced.

### 6.2 Data

Open data are free; the agencies' data are used under agreements, which may carry fees, and are processed where the agencies require. Global archives of river records cannot be passed on [88], so the agencies' own records are the core of the project. Table 4 lists the main sources and what is known about their reliability in the region; Table 1 (Section 4.2) says who holds each and on what terms.

**Table 4. Main data sources and how reliable they are**

| What it measures | Main sources | How often | How reliable it is in the region |
| --- | --- | --- | --- |
| Rain that has fallen | Satellite rain from NASA (IMERG) and JAXA (GSMaP); the agencies' rain gauges | Every 30 minutes to an hour, available hours to months later | Catches most rain days but also reports rain on many dry ones, and is weak on amounts: against Indonesian gauges, IMERG correlated 0.39 to 0.44 by day and 0.03 to 0.28 by hour [58]. In northern Viet Nam, no product caught days of 100 mm well [115]. NASA advises adjusting with regional gauges [116], and the gauge-adjusted IMERG best reproduced flood peaks in Vietnamese basins [117] |
| Rain forecast | ECMWF's ensemble and its machine-learning model, both open since October 2025 [118]; NOAA's forecasts as a second opinion | Several times a day, up to 15 days ahead | ECMWF's annual evaluation scores its rain forecasts only against stations outside the tropics [119], and its model misjudges rain on mountains, sometimes too little and sometimes two to three times too much [120], so the forecasts are corrected and scored for each basin |
| The season ahead | ECMWF's sub-seasonal and seasonal forecasts; Copernicus multi-model seasonal forecasts; sea temperatures | Weekly to monthly | In five monsoon regions of Viet Nam, which leave out the central region where the Viet Nam pilot is planned, ECMWF forecasts of rainy-season onset correlated 0.60 to 0.99 with the observed dates up to 40 days ahead, and beat climatology up to about 28 to 35 days [121]. In Indonesia, the average onset date across many gauges was predictable from July sea temperatures [122], while wet-season totals have been called "inherently unpredictable" [123]. In mainland Southeast Asia, seasonal skill was limited to the first month [124] |
| River levels and flow | The agencies' warning stations, hourly; dam releases where operators share them; GloFAS and Flood Hub forecasts; SWOT satellite water levels on large rivers | Hourly to daily; SWOT every few days to weeks | GloFAS version 4 was calibrated with 250 gauges across all of Asia [125], and version 5 with 1,314 [126]; GloFAS scores its forecasts against its own simulation [23]. SWOT measures rivers wider than about 100 m [91] |
| Flooded areas | Sentinel-1 radar, which sees through cloud; Copernicus Global Flood Monitoring maps [28]; the Global Flood Database of past floods [127] | Each place every 6 to 12 days, with the two Sentinel-1 satellites now in orbit [61, 128] | In the operator's 2025 quality report, twelve test cases scored a critical success index of 63.4% to 89.1%, counted only where the service maps and against reference maps drawn from the same radar images [129]; another test, of twelve events, found 11.0% to 81.1% [61]. The service's exclusion mask covers 71.1% of Asia's land, much of it ground well above the nearest river but also dense vegetation and, by design, cities; and in 2022 to 2024, with one satellite, it detected 73 of 104 test floods worldwide [61] |
| River channels | Sentinel-2 (10 m, every 5 days) and Landsat (30 m, since the 1980s) when skies clear; Sentinel-1 radar through cloud | As images arrive | Bank lines from Sentinel-2 had root-mean-square errors of 4 to 6 m on the Mekong, checked against Google Earth images [63]. Cloud limits optical images: the Chao Phraya had five usable Sentinel-2 images from July to December 2024 [130]. Width changes on rivers narrower than 90 m are not reliable from Landsat [62] |
| Forest and land cover | Hansen global forest change [50]; JRC tropical moist forests [131]; RADD radar alerts, which cover insular Southeast Asia [101] | Weekly to yearly | "Loss" in the Hansen maps "does not equate to deforestation" [132]. The JRC maps' overall accuracy is 89.0% in Asia [133]; across the tropics, their disturbance maps miss 9.4% of disturbances and falsely flag 8.1% [131]. In a 2021 test in Sumatra, Sentinel-1 radar detections, the kind behind the alerts, caught 63% of forest disturbance, and 79% with Japan's ALOS-2 radar added [134] |
| Terrain | The agencies' elevation data and surveyed river cross-sections where they exist; FABDEM, with trees and buildings removed [97]; river networks from MERIT Hydro and HydroSHEDS | Fixed | Even corrected global elevation models are off by about 2.9 m on average under forest and 1.1 m in towns, against 5.2 m and 1.6 m before correction [97], so flood maps use local surveys wherever they exist |
| People and assets | WorldPop and JRC population grids; open building footprints | Yearly | Used to say who lives in each forecast flood area |
| Flood impacts | The agencies' disaster records; ADINet [36] | Per event | Used to check forecasts against harm; small events are often missing |

Some sources carry non-commercial licences, such as FABDEM [96] and the Global Flood Database [135]; they are used only as those licences allow. The satellites and datasets also change: Sentinel-1A retired in June 2026 [128], and the main record of satellite rain (IMERG Final) stopped in September 2025 while its next version is prepared [136]. The data steward tracks such changes, and every model is scored again when an input changes.

### 6.3 The rainy season (objective 1)

For each basin, the start of the rainy season, by each agency's own definition, is forecast weeks ahead from ECMWF's sub-seasonal forecasts corrected to the basin's past seasons; onset forecasts have shown skill up to about a month ahead in Viet Nam's monsoon regions, in a study that left out the central region where the Viet Nam pilot is planned [121], and from July sea temperatures for Indonesia's average onset across many gauges [122]. The season's total rain is forecast only where past seasons show it to be predictable; in Indonesia it may not be [123], and where it is not, the system says so rather than issue a forecast. Both are tested on past seasons held out in turn, against climatology and the agencies' own outlooks.

### 6.4 Rain, one to ten days ahead (objective 2)

ECMWF's ensemble, with NOAA's as a second opinion, is corrected for each basin by a machine-learning model trained on ECMWF's archived re-forecasts against gauge-adjusted satellite rain and the agencies' gauges; ECMWF's machine-learning ensemble is added once enough of its forecasts have been archived. The output is each basin's rain, and the chance of heavy rain, for each of the next ten days. It is scored against rain gauges with standard measures for probability forecasts (the continuous ranked probability score, and the Brier score for heavy-rain thresholds), against the raw forecasts and climatology.

### 6.5 River levels, one to seven days ahead (objective 3)

A long short-term memory network, the kind of machine-learning model behind the strongest results in the field [49, 53], is first trained on hundreds of gauged basins, so that it learns from floods larger than any in a single basin's record, and is then fitted to the agencies' warning stations. It forecasts hourly river levels one to seven days ahead, with uncertainty ranges, from observed and forecast rain, soil moisture, dam releases and, near the coast, tides. Alongside it, the GloFAS and Flood Hub forecasts are corrected with the same local gauges, so that every forecast is compared on equal terms. All are tested on locked past years at each warning station against the agencies' own archived forecasts, the corrected global forecasts and persistence (assuming the level stays as it is), flood by flood: floods caught, missed and falsely warned at the agency's warning levels, and the error in timing, by lead time. Where the new model does not beat the others at a station, the system passes on the best of them. That choice is made on some of the locked years and scored on the others, so the published record of the forecast passed on is not inflated by the choice.

### 6.6 Where and when floods will reach (objective 4)

Forecast river levels are turned into flood maps from a library computed in advance, one map for each level, with a hydraulic model run on the agencies' elevation data and surveyed river cross-sections where they exist, and on corrected global elevation models elsewhere [97]. The map library is built offline: for one basin in the first year, tested before the mid-term review, and for the second basin from April 2028. Maps enter live guidance only where they have passed the registered test. The maps are checked against radar maps of past floods [61] and reported impacts, by the critical success index (how much of the flooded area they caught, net of false alarms); timing is checked at gauges, where arrival can be measured. Where radar cannot see, under forest and in towns, the check relies on reports, and the map says so.

### 6.7 River and forest watch (objective 5)

**Channels.** Each basin's watch runs as often as the satellites allow: radar from Sentinel-1 every 6 to 12 days through cloud [61], and Sentinel-2 and Landsat images when skies clear [130]. A baseline is mapped in the first dry season from images taken at similar water levels, since a channel's visible width changes with the level. The watch models then flag channels that narrowed, new sandbars [64], floating plants [65], new buildings on the banks, and sand-mining barges on large rivers [67], each only on stretches wide enough for the images to show it; width changes on rivers narrower than about 90 m are not measured from Landsat [62]. No satellite shows the river bed, so every flagged change, and a random sample of unflagged stretches, is checked in the field, which measures both false alarms and misses. Each confirmed change is ranked by how much it could raise water levels, upstream and downstream, in the hydraulic model with surveyed cross-sections where available, and by the people living where the water would rise.

**Forests.** Forest change in each part of a catchment comes from yearly maps [50, 131] and, in Indonesia, weekly radar alerts [101]; areas are estimated from a checked random sample, and plantation harvests are separated from forest loss [132]. Its effect on floods is studied, not assumed: a process-based model of each basin, of the kind used in Jambi [71], is run with past and present land cover, and the change in flood peaks, not only in runoff, is reported for each part of the catchment, with its uncertainty (RQ5). This is a model experiment, not proof of cause.

### 6.8 The AI agents (objective 6)

Each agent runs on a language model that can reach only the shared record and its own tools, and sending is limited in software to signed text and listed recipients (Section 5.4). Before any trial, each is tested: on past data with planted faults (data steward); on past guidance and reports with planted errors (analyst, auditor panel, report writer); on past images with planted changes (river and forest watcher); and on at least 160 questions written with agency staff, including questions the record cannot answer and attempts to trick it, each answer rated by two people (assistant). Whether the agents help is tested directly: forecasters work through replays of past floods, such as October 2025 on the Thu Bon, with and without the agents, in random order, and the time to a signed release and the errors caught are compared (RQ6). Error rates, response times and costs are measured from the first trial.

### 6.9 Test plan and what success looks like

Before the past years are opened for testing, the test plan is registered and published: the locked test years, the archived and frozen benchmark forecasts, a few primary measures, the minimum number of floods needed for a verdict, and a correction for the number of comparisons. At the call's mid-term review on 1 April 2028 [20], each part receives one of three verdicts: pass, fail, or not enough evidence. Only the parts that pass go into full trial seasons in the second year; parts judged "not enough evidence" keep running in shadow mode, which adds seasons. Table 5 gives the targets; the exact thresholds are agreed with the agencies when the plan is registered.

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

The trials measure, against the registered plan, the floods caught, missed and falsely warned and the lead time of each forecast; whether forecasters read each item, how quickly, and what they did or would have done; their ratings; and how many errors the human gateway caught or let through.

## 7. What is new

The main thing this system adds is integration. The pieces of flood early warning are scattered across national agencies, regional centres and global services, most covering one part (Section 2), and the UN's Early Warnings for All plan counts "fragmentation and gaps in water and climate data at the local, national and regional levels" among the biggest challenges in managing the risks of floods and droughts [102]. This system joins them end to end: every source flows into one shared record that every part works from, and one chain of forecasts runs from the season ahead to the hours before a flood. We found no flood service in the region, national or global, that does this with each link tested in each basin, or that combines a regular satellite watch of river channels and forests, forecasts tested in the open at each warning station, guidance to the agencies' forecasters with its record, and an assistant that answers questions about it. Three things set it apart: one system in place of scattered pieces, prevention upstream of the flood, and an ecosystem of AI agents that checks, explains and delivers every forecast to the agencies' own forecasters, who sign each release.

| What this system adds | What exists today | Why it matters |
| --- | --- | --- |
| One system, end to end: every source in one shared record, and one chain from the season ahead to the hours before a flood | Seasonal outlooks [35, 38], river forecasts [22, 25], flood maps [28], forest maps [50] and, in Thailand, arrival times as an aim [43], each from a different body. We found none that joins them and tests them in each basin | Agencies plan the season and act in the days before a flood from one consistent, checked picture, instead of piecing sources together |
| A satellite watch of river channels: narrowing, sandbars, plants blocking the flow and new buildings on the banks, compared at similar water levels and checked in the field | GISTDA maps water hyacinth so that agencies can dredge [44], and research has mapped such changes on large rivers [63, 64, 65]. We found no service that tracks narrowing, sandbars or new buildings on the banks for flood risk | Agencies can clear or protect the stretches that matter most before the season |
| Forest loss upstream, with its effect on flood peaks estimated in model experiments | Forest loss is mapped every year [50], and GloFAS's model uses land cover from 2015 [51]. We found no flood service that uses recent forest loss as a sign of rising flood risk | Land-use and restoration decisions can weigh flood risk with evidence from each basin, where the global evidence is mixed [73, 74] |
| Forecasts tested in the open at each warning station, under a plan registered in advance, against the agencies' own forecasts and the corrected global ones | The MRC publishes average accuracy at its Mekong stations [30]; GloFAS scores its forecasts against its own simulation [23]; Flood Hub labels each gauge's confidence [26]. We found no national service that publishes, station by station, how often its warnings were right, missed or false | Agencies can choose the best forecast for each station and weigh each warning by its record |
| AI agents that check every input and challenge every draft before the forecaster sees it, with every check recorded | Much checking and comparing still falls on forecasters as floods build, though Viet Nam's SmartMet system is replacing manual analysis [41]; satellite rain and global forecasts carry known errors in the region [56, 58] | Errors can be caught before they reach anyone; whether the agents help is tested against forecasters working without them |
| Guidance to each agency's duty forecaster and designated staff, with the reason and the record | Public alerts by text message, app, cell broadcast, loudspeakers and Android [25, 37, 46, 47, 48]. We found none in ASEAN with a record of how often such warnings came true | Forecasters see what concerns them, and how far to trust it, without searching |
| Answers to staff questions from signed records, with sources | Bulletins, websites and apps; an experimental Thai assistant answers questions about current water levels [52]. We found no flood service in ASEAN with an assistant that answers questions about its own forecasts and their record | Staff can ask "Why is this station rising?" and get an answer with its sources |
| Weekly, monthly and season reports: how the guidance scored and was used, and which river and forest changes need attention | Situation updates during and after floods [5], and a record of disasters after they happen [36] | Managers see whether warnings work, and where to act before the next season |
| One open method, and in the second year an open scorecard of the global forecasts at the pilot basins' gauges and any other gauges whose owners agree | Each country's own systems and scales | Results compare across borders |

**Why it is strong**

- **It joins what already exists, in one system.** It brings the agencies' own forecasts, GloFAS, Flood Hub, Copernicus's flood maps, the Flash Flood Guidance System and satellite forest maps into one shared record rather than rebuilding them, and is designed to work through the agencies with the duty to warn: on the Mekong, it would use the forecasts of the Mekong River Commission, which serve its members' national warning systems [137], and in Thailand it would add to the new One Map rather than compete with it.
- **It answers the call and ASEAN's plans.** It applies AI to satellite and climate data for a hazard that crosses borders, the focus of the call's second category [20], and serves "environmental and disaster resilience", a target domain of ASEAN's plan for science, technology and innovation for 2026 to 2035 [138]. It is consistent with AADMER's commitment to early warning [16], the first priority programme of AADMER's work programme for 2026 to 2030 [17], and ministers' 2025 commitment to "innovative technologies for end-to-end multi-hazard early warning systems" [18]. It puts into practice the vision of "impact-based forecasting using AI and big data" in ASEAN's framework on anticipatory action [1], and it follows the World Meteorological Organization's line that AI should complement existing forecasting, with national services the authoritative source of warnings [110, 139].
- **It respects the agencies' mandates.** The agencies' own forecasters sign and issue, in line with the law in Indonesia and Viet Nam [99, 105]. The system is designed to make their work faster and better checked, RQ6 tests whether it does, and it never competes with the official bulletin.
- **It works upstream of the flood.** Forecasts warn of the water; the river watch shows where clearing channels and protecting banks could lower water levels before the season, and model experiments estimate what forest loss upstream may do.
- **It is honest about what is known.** The test plan is registered before the test years are opened, there are three possible verdicts (pass, fail, not enough evidence), every result is published, misses included, and the effect of forest loss is studied rather than assumed.
- **The timing is right.** In November 2025, disasters in ASEAN affected 5.3 times the five-year average number of people [9], floods are still affecting millions this season [10], and both AADMER's work programme and the Mekong River Commission's strategic plan begin their 2026 to 2030 cycles [17, 19].
- **It is open, and its costs are measured.** Its open data are free, its code and results are published, and the cost of running it, including the language models, is measured in the first year.

## 8. Impact

**Who benefits**

- **Forecasters and staff at the disaster, water and weather agencies in the pilot basins:** tested forecasts at their own warning stations, checked guidance for each basin, answers to their questions, and reports on how the guidance performed.
- **People living along the pilot rivers:** warnings that the agencies with the duty to warn can issue earlier or target better, where the tests show the forecasts allow it.
- **River and land managers:** a ranked, field-checked list of channel and forest changes to act on before the rains.
- **ASEAN and Mekong bodies:** the AHA Centre, which monitors hazards and shares information across the region [36], and the Mekong River Commission, whose forecasts serve its members' national systems [137], gain an open, tested method and a scorecard of the global forecasts at the pilot basins' gauges and any others whose owners agree.

**What changes**

- **From scattered sources to one picture:** rain, river, satellite and forest data and every forecast sit in one shared record, checked as they arrive, so forecasters no longer have to bring them together themselves.
- **From forecasts to action:** each forecaster receives checked guidance for their basin, with its reason and its record.
- **From response to prevention:** channel and forest changes are found, checked and ranked before the season, so maintenance and land-use decisions can come first.
- **From trust to evidence:** every forecast is scored station by station, so agencies can choose the best one for each station and weigh each warning by how often similar ones came true.
- **Across borders:** one open method that any ASEAN member can run and check, starting with Viet Nam and Indonesia.

**Why it is worth doing**

Floods are the region's most common disaster [1], and a single bad season can cost a country tens of billions of dollars [2]. One estimate for Europe's continental flood alerts put the benefit at about 400 euros per euro invested, assuming every alert was acted on [14], and volunteers passing on AI-based flood alerts improved preparation in a randomized trial in India [15]. Beyond the pilot basins, a planning scenario of ASEAN's joint disaster response plan projects transboundary flooding in the Lower Mekong that would affect more than 8.8 million people [140].

We do not claim lives or money saved. The project measures what can be measured: how often forecasts were right, how early they came, whether forecasters read and used them, and which river and forest changes agencies addressed. The lasting results are open code, methods and results; trained agency staff; data-sharing agreements; a scorecard of the global forecasts at the pilot basins' gauges and any others whose owners agree; and a tested system that the agencies whose forecasters sign it can run after the grant.

## 9. Work plan

Nothing goes live untested (Figure 6). The project runs for 24 months, from April 2027 to March 2029, and the project uses the call's mid-term review, on 1 April 2028, as its go-or-stop point [20]. The first year builds the system, tests every forecast on locked past years under the registered plan, and runs shadow trials; the second runs full trial seasons for the parts that pass. The pilot basins are chosen with the agencies in the first three months. This plan assumes one in central Viet Nam, where floods peak from September to December, and one in Indonesia, where the rainy season runs from about November to March.

> **Figure 6.** Work plan, April 2027 to March 2029, with the mid-term review on 1 April 2028 as the go-or-stop point.
>
> Set-up and agreements: Apr–Jun 2027 · Past-year tests: Jul–Dec 2027 · River and forest baselines: May–Oct 2027 · Build AI agents: Apr 2027–Mar 2028 · Viet Nam, shadow trial: Sep–Dec 2027 · Indonesia, shadow trial: Nov 2027–Feb 2028 · Mid-term review, go or stop: Apr 2028 · Scorecard, second basin: Apr–Dec 2028 · Viet Nam, trial season: Sep–Dec 2028 · Indonesia, trial season: Nov 2028–Feb 2029 · Handover and final report: Jan–Mar 2029.

- **Set-up, April to June 2027.** Agreements with the agencies on data, including archived forecasts and warnings, live feeds, consent to publish scores and staff time; the choice of basins; registration of the test plan. Data agreements must be signed by the end of June 2027.
- **Past-year tests, July to December 2027.** Once data agreements are signed, the data feeds and the rain, river-level and season forecasts are built and tested on locked past years, with flood maps for the first basin; method tests on open records start in April. A basin replaced in July has a shorter test period, and its parts may be judged "not enough evidence" at the mid-term review.
- **River and forest baselines, May to October 2027.** Dry-season baselines and field checks, with the first watch reports before each flood season: in August in Viet Nam and in October in Indonesia.
- **AI agents, April 2027 to March 2028.** The data steward and the auditor panel first, then the analyst, the alert agent, the assistant, the watcher and the report writer, each tested on past floods with planted errors before it joins a shadow trial.
- **Shadow trials:** Viet Nam, September to December 2027; Indonesia, November 2027 to February 2028.
- **Mid-term review, 1 April 2028.** Each part passes, fails or is found to lack evidence; only the parts that pass go on to full trial seasons, and parts that lack evidence keep running in shadow mode.
- **Second year, April 2028 to March 2029.** Flood maps for the second basin and the scorecard of the global forecasts; full trial seasons in Viet Nam (September to December 2028) and Indonesia (November 2028 to February 2029).
- **Handover and final report, January to March 2029.** Code, methods and results published; agency staff trained to run the system.

## 10. Risks and how we manage them

| Risk | How we manage it |
| --- | --- |
| Agencies cannot share data, share them late, or charge fees | Agreements covering live feeds, consent to publish scores and any fees are signed by the end of June 2027; a basin without them is replaced. If no agency in a country agrees, the work there goes on without station forecasts, and we propose deciding at the mid-term review whether it continues (Section 4.4) |
| National law gives public forecasts and warnings to the national services, and in Viet Nam requires a licence for others | The agencies' own forecasters sign and issue; the system gives them guidance and issues no warnings; any licence or permission needed for data or forecasting is arranged at set-up [99, 105] |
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
| A data feed or a model fails during a flood | The data steward flags the gap at once, guidance says what is missing, and the official bulletin remains the reference |

## 11. Limitations

- **Few seasons.** Even two years give at most two seasons per country, so the verdicts rest mainly on tests on past years, and some will be "not enough evidence".
- **River floods, not every flood.** The project forecasts river floods in the pilot basins. Flash floods in small, steep catchments and floods from overwhelmed city drains rise faster than these forecasts allow [76, 141]; for these, in Viet Nam, the system shows the guidance that the Southeast Asia Flash Flood Guidance System already provides [33], rather than duplicating it; in Indonesia, which that system does not cover [34], flash floods are outside the project's scope.
- **What satellites cannot see.** Radar misses floodwater under forest canopy and between buildings [60], and floods that come and go between satellite passes [61], so the maps used to score the forecasts are incomplete there. Clouds often block optical images in the rainy season [69]. Width changes on rivers narrower than about 90 m cannot be measured reliably from 30 m images [62]; Sentinel-2's 10 m images are finer [63], though we found no test of them on rivers that narrow, and no satellite image shows a blocked culvert, a clogged drain or silt building up on a river bed, which need field checks and boat surveys [66].
- **Flood maps depend on terrain data.** Where there are no local surveys, even corrected global elevation models are off by metres under forest [97], so maps there are less certain, and say so.
- **Forest loss is a risk factor, not a proven cause.** The effect of forest loss on large floods is still debated [73, 74]. The project estimates it in model experiments (RQ5) and never says that forest loss caused a particular flood.
- **Gauges limit what can be tested.** Where records are short, or the curves that turn river levels into flows are out of date [57], forecasts lean on global models and carry more uncertainty, which every item states.
- **Satellite rain is imperfect.** Satellite rain products over- or underestimate heavy rain [58, 59], so the forecasts use rain gauges wherever agencies share them.
- **AI errors are reduced, not removed.** The safeguards in Section 5.4 lower the rate of AI errors but cannot bring it to zero, which is why the agency's forecaster signs every release.
- **English only, for now.** During the project the assistant answers in English.

## 12. Questions and answers

### The forecasts and the watch

**How accurate will it be?**

We do not know yet, and we will not claim a number before the tests: no version of this flood system has been built. Research shows that AI forecasts of river flow can match or beat the best global systems where data are rich [49, 53], but they are weaker in the data-poor basins common in the region [49, 55]. So every forecast is tested on locked past years at the agencies' own warning stations, against the agencies' forecasts and the corrected global ones, under a plan registered in advance; Table 5 says what counts as success. The results are published, including where it loses.

**Why not just use Google's Flood Hub or GloFAS?**

We use them, as parts of one system. They already cover the region [21, 22], and the system corrects them with local gauges and compares them with its own forecasts at each station. GloFAS publishes its forecasts' skill against its own simulated flows [23], and Flood Hub labels each gauge's confidence [26], but neither scores forecasts at the agencies' own gauges and warning levels, watches the channels and forests upstream, or sends guidance through the agency's forecaster with its record. Where our forecast does not beat theirs at a station, the system passes on theirs.

**Can satellites see whether a river is clogged?**

Partly. On rivers wide enough to be seen, satellite images show channels that narrow, sandbars that grow, floating plants such as water hyacinth, and sand mining on large rivers [62, 64, 65, 67]. They cannot show a blocked culvert, a clogged drain or silt on a river bed, and width changes on rivers narrower than about 90 m are not reliable from 30 m images [62]. So every flagged change, and a random sample of other stretches, is checked in the field.

**Does deforestation cause floods?**

Evidence from Peninsular Malaysia and Sumatra shows that replacing forest with plantations can increase runoff and flooding [70, 71]. Whether forest loss makes the largest river floods worse is still debated [73, 74]. So the project estimates its effect in model experiments for each pilot basin (RQ5), and never says that forest loss caused a particular flood.

**Why Viet Nam and Indonesia?**

The call asks for at least two ASEAN countries [20]. Their flood seasons, September to December in central Viet Nam and about November to March in much of Indonesia, both fall within each project year, so each year holds a trial season in each; and both countries suffered deadly floods in late 2025 [5, 7]. The pilot basins are chosen with the agencies at the start (Section 6.1).

**What about flash floods and floods in cities?**

They rise faster than these forecasts allow [76, 141]. The project focuses on river floods. In Viet Nam it shows the guidance that the Southeast Asia Flash Flood Guidance System already provides [33] rather than duplicating it; in Indonesia, which that system does not cover [34], flash floods are outside the project's scope.

**How far ahead will warnings come?**

The aims are the start of the rainy season weeks ahead, rain one to ten days ahead and hourly river levels one to seven days ahead (Section 3). How far ahead a forecast is still useful differs by station, so the tests find the lead time at which each forecast still beats the alternatives, and that is what the system promises.

### The AI agents and the human gateway

**Is this allowed under national law?**

It is designed to be: the system gives guidance to the national services, whose own forecasters sign and issue warnings under their mandates [99, 105]; it issues none itself. Any licence or permission needed for data exchange or forecasting is arranged with the agencies at set-up.

**What happens if the system and the official bulletin disagree?**

The official bulletin prevails. The forecaster records why the guidance differed, and every disagreement is reviewed each week; disagreements and their outcomes are part of the published record.

**Why are AI agents needed at all?**

Because the hard part of a flood warning is often the work around the forecast: checking dozens of data feeds, writing guidance for each basin, getting it to the right person at night, and answering their questions. ASEAN's framework on anticipatory action notes that more forecasts do not always lead to timely action [1]. Whether the agents actually help is tested: forecasters work through replays of past floods with and without them (Section 6.8).

**What stops an agent from making things up?**

Four safeguards on every release: drafts written only from the record, a software check of every figure, a panel of four AI auditors, and the agency's forecaster, who signs (Section 5.4). The rules are enforced in software, and error rates are measured and published, because no safeguard removes errors entirely [112].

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

It is built to complement them. The AHA Centre monitors hazards and shares information across ASEAN [36], and the Mekong River Commission's forecasts serve its members' national systems [137]. The project offers both an open, tested method and a scorecard of the global forecasts at the pilot basins' gauges and any others whose owners agree; on the Mekong itself, the system would use the Commission's forecasts rather than replace them.

**Has any of this been tried?**

The flood system has not been built yet. Every part is first tested on past years it did not learn from, under a plan registered in advance (Section 6.9).

## References

1. ASEAN Secretariat. (2022). ASEAN framework on anticipatory action in disaster management. https://asean.org/wp-content/uploads/2022/06/ASEAN-Framework-on-Anticipatory-Action-in-Disaster-Management.pdf
2. World Bank. (2012). Thai flood 2011: Rapid assessment for resilient recovery and reconstruction planning. Overview. https://documents1.worldbank.org/curated/en/677841468335414861/pdf/698220WP0v10P106011020120Box370022B.pdf
3. World Bank. (2012). ASEAN: Advancing disaster risk financing and insurance in ASEAN member states: Framework and options for implementation (Vol. 1). https://documents1.worldbank.org/curated/en/265831468205180872/pdf/714530v10ESW0W00ASEAN0REPORT0June12.pdf
4. AHA Centre. (2025). The AHA Centre annual report 2024: From response to resilience. https://ahacentre.org/publication/annual-report-2024/
5. AHA Centre. (2025, October 30). Flash update no. 01: Flooding in Central Viet Nam – 30 October 2025. https://ahacentre.org/flash-update/flash-update-no-01-flooding-in-central-viet-nam-30-october-2025/
6. AHA Centre. (2025, November 25). Flash update no. 1: Flooding in Central Viet Nam – 25 November 2025. https://ahacentre.org/flash-update/flash-update-no-1-flooding-in-central-viet-nam-25-november-2025/
7. Bima, M. R., & Sulistiyandari, R. (2026, January 14). BNPB records 1,189 fatalities from Sumatra floods as of January 12. ANTARA News. https://en.antaranews.com/news/399801/bnpb-records-1189-fatalities-from-sumatra-floods-as-of-january-12
8. AHA Centre. (2025, November 30). Flash update no. 2: Flooding and landslides in northern parts of Sumatra Indonesia, Peninsular Malaysia, and Southern Thailand – 30 Nov 2025. https://ahacentre.org/flash-update/flash-update-no-2-flooding-and-landslides-in-northern-parts-of-sumatra-indonesia-peninsular-malaysia-and-southern-thailand-30-nov-2025/
9. AHA Centre. (2026, April 9). Monthly disaster review – November 2025. https://ahacentre.org/monthly-update/november-2025/
10. AHA Centre. (2026, October 5). Weekly disaster update 28 September – 4 October 2026. https://ahacentre.org/weekly-disaster-update/weekly-disaster-update-28-september-4-october-2026/
11. AHA Centre. (2026, September 24). Situation update no. 2: Flooding and landslides in Lao PDR and Myanmar – 24 September 2026. https://ahacentre.org/wp-content/uploads/2026/09/AHA-Situation_Update-no2-Flooding-and-Landslides-in-Lao-PDR-and-Myanmar-24-Sept-2026.pdf
12. ASEAN Secretariat. (2025). ASEAN Socio-Cultural Community trend report No. 10 (2025): Changing disaster risk landscape due to climate change in ASEAN. https://asean.org/wp-content/uploads/2025/04/20240324_Trend-Report_DM-10-2025.pdf
13. IPCC. (2021). Regional fact sheet – Asia. In Climate change 2021: The physical science basis. Contribution of Working Group I to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change. https://www.ipcc.ch/report/ar6/wg1/downloads/factsheets/IPCC_AR6_WGI_Regional_Fact_Sheet_Asia.pdf
14. Pappenberger, F., Cloke, H. L., Parker, D. J., Wetterhall, F., Richardson, D. S., & Thielen, J. (2015). The monetary benefit of early flood warnings in Europe. Environmental Science & Policy, 51, 278–291. https://doi.org/10.1016/j.envsci.2015.04.016
15. Jagnani, M., & Pande, R. (2024). Forecasting fate: Experimental evaluation of a flood early warning system [Working paper]. Yale University. https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/7/2986/files/2024/04/Google_Floods-bcdf49042e23059a.pdf
16. ASEAN. (2005). ASEAN agreement on disaster management and emergency response. https://agreement.asean.org/media/download/20220330063139.pdf
17. Japan-ASEAN Integration Fund. (2025, October 21). Explaining AADMER result framework structure. https://jaif.asean.org/en/news/explaining-aadmer-result-framework-structure
18. ASEAN Ministers-in-Charge of Disaster Management. (2025, July 31). ASEAN ministerial statement on the 20 years of the ASEAN Agreement on Disaster Management and Emergency Response (AADMER): ASEAN vision for global leadership in disaster resilience. https://asean.org/wp-content/uploads/2025/10/ASEAN-Ministerial-Statement-on-the-20-Years-of-AADMER_Adopted-by-AMMDM-on-31-July-2025.pdf
19. Mekong River Commission. (2025, November 29). MRC endorses new Strategic Plan 2026-2030, marking a shift toward impact-focused basin management [Media release]. https://www.mrcmekong.org/media-releases/pr-29nov2025
20. ASEAN Committee on Science, Technology and Innovation. (2026). Call for research project proposals: ASEAN Science, Technology and Innovation Fund (ASTIF) Call 2026, "ASEAN Grand Challenge: AI-Enabled Competitive and Resilient Region". https://astnet.asean.org/wp-content/uploads/2026/09/ASTIF_Call_2026_Announcement_Final_.pdf
21. Google. (2026). Which locations are covered by the forecasts? Flood Hub Help. https://support.google.com/flood-hub/answer/16508958?hl=en
22. Copernicus Emergency Management Service. (2026). 3.2.2 GloFAS Map Viewer – layer categories explained. ECMWF. https://confluence.ecmwf.int/spaces/CEMS/pages/315561489/3.2.2+GloFAS+Map+Viewer+-+Layer+categories+explained
23. Harrigan, S., Zsoter, E., Cloke, H., Salamon, P., & Prudhomme, C. (2023). Daily ensemble river discharge reforecasts and real-time forecasts from the operational Global Flood Awareness System. Hydrology and Earth System Sciences, 27(1), 1–19. https://doi.org/10.5194/hess-27-1-2023
24. García Padilla, M., García Sánchez, R., Jiménez Molina, A., González Martín, M., Serratosa Márquez, A., Disperati, J., D'Angelo, C., & Salamon, P. (2026). CEMS Hydrological Data Collection Centre: Annual report 2025 (EUR 40855; JRC147959). Publications Office of the European Union. https://doi.org/10.2760/0927755
25. Google Research. (n.d.). Flood forecasting. Retrieved 6 October 2026, from https://sites.research.google/gr/floodforecasting/
26. Google. (n.d.). Flood Hub Help: Forecast confidence and model verification. Retrieved 6 October 2026, from https://support.google.com/flood-hub/answer/15636998
27. Google Research. (2026, March 12). Protecting cities with AI-driven flash flood forecasting. https://research.google/blog/protecting-cities-with-ai-driven-flash-flood-forecasting/
28. openEO Platform. (2025). Global Flood Monitoring. https://docs.openeo.cloud/usecases/gfm/
29. Mekong River Commission. (n.d.). Flood and drought forecasting. Retrieved 6 October 2026, from https://www.mrcmekong.org/flood-and-drought-forecasting/
30. Mekong River Commission. (2025). Weekly flood and drought situation report, 16–22 September 2025. https://ffw.mrcmekong.org/weekly_report/2025/Weekly%20flood%20&%20drought%20situation%20report_16_22_September_2025.pdf
31. Mekong River Commission. (n.d.). Flash flood guidance. Regional Flood and Drought Management Centre. Retrieved 6 October 2026, from https://ffw.mrcmekong.org/ffg.php
32. Kittikhoun, A. (2025, January 17). AI forecasts: Can Southeast Asia rise above the Mekong floods? The Nation. https://www.nationthailand.com/blogs/news/asean/40045287
33. Viet Nam News. (2022, June 30). VN launches Southeast Asia flash flood guidance system, assumes regional hub forecasting role. https://vietnamnews.vn/society/1254532/vn-launches-southeast-asia-flash-flood-guidance-system-assumes-regional-hub-forecasting-role.html
34. World Meteorological Organization. (2022, August 10). Southeast Asia Flash Flood Guidance System launched [News]. https://wmo.int/media/news/southeast-asia-flash-flood-guidance-system-launched
35. ASEAN Specialised Meteorological Centre. (2026). Twenty-sixth session of the ASEAN Climate Outlook Forum (ASEANCOF-26). https://asmc.asean.org/events-twenty-sixth-session-of-the-asean-climate-outlook-forum-aseancof-26/
36. AHA Centre. (n.d.). Disaster monitoring & analysis. Retrieved 6 October 2026, from https://ahacentre.org/disaster-monitoring-analysis/
37. BMKG. (2026, June 23). BMKG perkuat aksi merespons peringatan dini melalui sistem prakiraan berbasis dampak [BMKG strengthens action on early warnings through impact-based forecasting]. https://www.bmkg.go.id/berita/bmkg-perkuat-aksi-merespons-peringatan-dini-melalui-sistem-prakiraan-berbasis-dampak
38. BMKG. (2026, September 22). El Niño sangat kuat sedang terjadi, musim hujan 2026/2027 diprediksi datang lebih lambat [A very strong El Niño is under way; the 2026/2027 rainy season is predicted to start later] [Press release]. https://www.bmkg.go.id/siaran-pers/bmkg-el-nino-sangat-kuat-sedang-terjadi-musim-hujan-2026-2027-diprediksi-datang-lebih-lambat
39. Balai Besar Wilayah Sungai Citarum, Ministry of Public Works. (2025, June 26). Closing ceremony FFWS the 2nd phase. https://sda.pu.go.id/balai/bbwscitarum/berita/closing-ceremony-ffws-the-2nd-phase
40. Ministry of Science and Technology of Viet Nam. (2025, November 17). Ứng dụng trí tuệ nhân tạo nâng cao dự báo và cảnh báo thiên tai [Applying artificial intelligence to improve disaster forecasting and warning]. https://mst.gov.vn/ung-dung-tri-tue-nhan-tao-nang-cao-du-bao-va-canh-bao-thien-tai-19725111717011103.htm
41. Department of Information and Statistics, Ministry of Science and Technology of Viet Nam. (n.d.). Dự báo khí tượng thủy văn Việt Nam trong kỷ nguyên biến đổi khí hậu và trí tuệ nhân tạo [Hydro-meteorological forecasting in Viet Nam in the era of climate change and artificial intelligence]. Retrieved 6 October 2026, from https://vista.gov.vn/vi/news/cac-linh-vuc-khoa-hoc-va-cong-nghe/du-bao-khi-tuong-thuy-van-viet-nam-trong-ky-nguyen-bien-doi-khi-hau-va-tri-tue-nhan-tao-12475.html
42. Sinar Harian. (2022, October 18). JPS bangunkan model program ramalan, amaran banjir negara [The Department of Irrigation and Drainage develops a national flood forecasting and warning model]. https://www.sinarharian.com.my/article/226507/berita/semasa/jps-bangunkan-model-program-ramalan-amaran-banjir-negara
43. Bangkok Biz News. (2026, September 17). รัฐบาล เปิดตัว "One Map น้ำ" ดึง AI เตือนภัยน้ำท่วมเรียลไทม์ [The government launches "One Map Water", using AI for real-time flood warnings]. https://www.bangkokbiznews.com/news/news-update/1252365
44. MGR Online. (2025, June 16). GISTDA เผย การรับมือภัยพิบัติ "น้ำท่วม" ด้วยเทคโนโลยีดาวเทียม [GISTDA describes how satellite technology is used against floods]. https://mgronline.com/science/detail/9680000056663
45. PAGASA. (n.d.). Flood forecasting and warning system for river basins. Retrieved 8 October 2026, from https://www.pagasa.dost.gov.ph/information/flood-forecasting-and-warning-system-river-basins
46. Viet Nam Disaster and Dyke Management Authority. (2026). VNDMS (Version 1.0.18) [Mobile app]. App Store. https://apps.apple.com/vn/app/vndms/id6760007705
47. Nation Thailand. (2026, August 20). Cell Broadcast alerts warn of floods in North and Northeast. https://www.nationthailand.com/news/general/40070029
48. People in Need. (2026, April 7). EWS1294: Early warning alerts for all! https://www.peopleinneed.net/ews1294-alerts-for-all-13418gp
49. Nearing, G., Cohen, D., Dube, V., Gauch, M., Gilon, O., Harrigan, S., Hassidim, A., Klotz, D., Kratzert, F., Metzger, A., Nevo, S., Pappenberger, F., Prudhomme, C., Shalev, G., Shenzis, S., Tekalign, T. Y., Weitzner, D., & Matias, Y. (2024). Global prediction of extreme floods in ungauged watersheds. Nature, 627(8004), 559–563. https://doi.org/10.1038/s41586-024-07145-1
50. Hansen, M. C., Potapov, P. V., Moore, R., Hancher, M., Turubanova, S. A., Tyukavina, A., Thau, D., Stehman, S. V., Goetz, S. J., Loveland, T. R., Kommareddy, A., Egorov, A., Chini, L., Justice, C. O., & Townshend, J. R. G. (2013). High-resolution global maps of 21st-century forest cover change. Science, 342(6160), 850–853. https://doi.org/10.1126/science.1244693
51. European Commission Joint Research Centre. (n.d.). LISFLOOD static maps: Land use. Retrieved 6 October 2026, from https://ec-jrc.github.io/lisflood-code/4_Static-Maps_land-use/
52. น้ำ.aiya.ai. (n.d.). Experimental AI assistant for ThaiWater station readings [Website]. Retrieved 6 October 2026, from https://water.aiya.ai/
53. Kratzert, F., Klotz, D., Herrnegger, M., Sampson, A. K., Hochreiter, S., & Nearing, G. S. (2019). Toward Improved Predictions in Ungauged Basins: Exploiting the Power of Machine Learning. Water Resources Research, 55(12), 11344–11354. https://doi.org/10.1029/2019wr026065
54. Frame, J. M., Kratzert, F., Klotz, D., Gauch, M., Shalev, G., Gilon, O., Qualls, L. M., Gupta, H. V., & Nearing, G. S. (2022). Deep learning rainfall–runoff predictions of extreme events. Hydrology and Earth System Sciences, 26(13), 3377–3392. https://doi.org/10.5194/hess-26-3377-2022
55. Harrigan, S., Zsoter, E., Alfieri, L., Prudhomme, C., Salamon, P., Wetterhall, F., Barnard, C., Cloke, H., & Pappenberger, F. (2020). GloFAS-ERA5 operational global river discharge reanalysis 1979–present. Earth System Science Data, 12(3), 2043–2060. https://doi.org/10.5194/essd-12-2043-2020
56. MacLeod, D., Easton-Calabria, E., Coughlan de Perez, E., & Jaime, C. (2021). Verification of forecasts for extreme rainfall, tropical cyclones, flood and storm surge over Myanmar and the Philippines. Weather and Climate Extremes, 33, 100325. https://doi.org/10.1016/j.wace.2021.100325
57. Bhandari, B., Markert, K., Mishra, V., Markert, A., & Griffin, R. (2023). Investigation of Data-Driven Rating Curve (DDRC) Approach. Water, 15(3), 604. https://doi.org/10.3390/w15030604
58. Ramadhan, R., Yusnaini, H., Marzuki, M., Muharsyah, R., Suryanto, W., Sholihun, S., Vonnisa, M., Harmadi, H., Ningsih, A. P., Battaglia, A., Hashiguchi, H., & Tokay, A. (2022). Evaluation of GPM IMERG Performance Using Gauge Data over Indonesian Maritime Continent at Different Time Scales. Remote Sensing, 14(5), 1172. https://doi.org/10.3390/rs14051172
59. Aryastana, P., Liu, C.-Y., Jou, B. J.-D., Cayanan, E., Punay, J. P., & Chen, Y.-N. (2022). Assessment of Satellite Precipitation Data Sets for High Variability and Rapid Evolution of Typhoon Precipitation Events in the Philippines. Earth and Space Science, 9(9), e2022EA002382. https://doi.org/10.1029/2022ea002382
60. Shen, X., Wang, D., Mao, K., Anagnostou, E., & Hong, Y. (2019). Inundation Extent Mapping by Synthetic Aperture Radar: A Review. Remote Sensing, 11(7), 879. https://doi.org/10.3390/rs11070879
61. Wagner, W., Bauer-Marschallinger, B., Roth, F., Raiger-Stachl, T., Reimer, C., McCormick, N., Matgen, P., Chini, M., Li, Y., Martinis, S., Wieland, M., Kraft, F., Festa, D., Hassaan, M., Tupas, M. E., Zhao, J., Seewald, M., Riffler, M., Molini, L., … Salamon, P. (2026). The fully-automatic Sentinel-1 Global Flood Monitoring service: Scientific challenges and future directions. Remote Sensing of Environment, 333, 115108. https://doi.org/10.1016/j.rse.2025.115108
62. Feng, D., Gleason, C. J., Yang, X., Allen, G. H., & Pavelsky, T. M. (2022). How Have Global River Widths Changed Over Time? Water Resources Research, 58(8), e2021WR031712. https://doi.org/10.1029/2021wr031712
63. Tha, T., Piman, T., Bhatpuria, D., & Ruangrassamee, P. (2022). Assessment of Riverbank Erosion Hotspots along the Mekong River in Cambodia Using Remote Sensing and Hazard Exposure Mapping. Water, 14(13), 1981. https://doi.org/10.3390/w14131981
64. Li, X., Fan, H., & Yang, T. (2024). Detecting the three-dimensional dynamics of post-dam sandbars from Sentinel-2 time-series images: A case study in the lower Lancang–Mekong River. Earth Surface Processes and Landforms, 49(11), 3489–3509. https://doi.org/10.1002/esp.5918
65. Janssens, N., Schreyers, L., Biermann, L., van der Ploeg, M., Bui, T.-K. L., & van Emmerik, T. (2022). Rivers running green: water hyacinth invasion monitored from space. Environmental Research Letters, 17(4), 044069. https://doi.org/10.1088/1748-9326/ac52ca
66. Hackney, C. R., Vasilopoulos, G., Heng, S., Darbari, V., Walker, S., & Parsons, D. R. (2021). Sand mining far outpaces natural supply in a large alluvial river. Earth Surface Dynamics, 9(5), 1323–1334. https://doi.org/10.5194/esurf-9-1323-2021
67. Gruel, C. R., & Latrubesse, E. M. (2021). A Monitoring System of Sand Mining in Large Rivers and Its Application to the Ayeyarwady (Irrawaddy) River, Myanmar. Water, 13(17), 2331. https://doi.org/10.3390/w13172331
68. Hackney, C. R., Darby, S. E., Parsons, D. R., Leyland, J., Best, J. L., Aalto, R., Nicholas, A. P., & Houseago, R. C. (2020). River bank instability from unsustainable sand mining in the lower Mekong River. Nature Sustainability, 3(3), 217–225. https://doi.org/10.1038/s41893-019-0455-3
69. Wilson, A. M., & Jetz, W. (2016). Remotely Sensed High-Resolution Global Cloud Dynamics for Predicting Ecosystem and Biodiversity Distributions. PLOS Biology, 14(3), e1002415. https://doi.org/10.1371/journal.pbio.1002415
70. Tan-Soo, J.-S., Adnan, N., Ahmad, I., Pattanayak, S. K., & Vincent, J. R. (2016). Econometric Evidence on Forest Ecosystem Services: Deforestation and Flooding in Malaysia. Environmental and Resource Economics, 63(1), 25–44. https://doi.org/10.1007/s10640-014-9834-4
71. Tarigan, S., Wiegand, K., Sunarti, & Slamet, B. (2018). Minimum forest cover required for sustainable water flow regulation of a watershed: a case study in Jambi Province, Indonesia. Hydrology and Earth System Sciences, 22(1), 581–594. https://doi.org/10.5194/hess-22-581-2018
72. Bradshaw, C. J. A., Sodhi, N. S., Peh, K. S.-H., & Brook, B. W. (2007). Global evidence that deforestation amplifies flood risk and severity in the developing world. Global Change Biology, 13(11), 2379–2395. https://doi.org/10.1111/j.1365-2486.2007.01446.x
73. van Dijk, A. I. J. M., van Noordwijk, M., Calder, I. R., Bruijnzeel, S. L. A., Schellekens, J., & Chappell, N. A. (2009). Forest–flood relation still tenuous – comment on ‘Global evidence that deforestation amplifies flood risk and severity in the developing world’ by C. J. A. Bradshaw, N.S. Sodi, K. S.-H. Peh and B.W. Brook. Global Change Biology, 15(1), 110–115. https://doi.org/10.1111/j.1365-2486.2008.01708.x
74. Bathurst, J. C., Fahey, B., Iroumé, A., & Jones, J. (2020). Forests and floods: Using field evidence to reconcile analysis methods. Hydrological Processes, 34(15), 3295–3310. https://doi.org/10.1002/hyp.13802
75. Blum, A. G., Ferraro, P. J., Archfield, S. A., & Ryberg, K. R. (2020). Causal Effect of Impervious Cover on Annual Flood Magnitude for the United States. Geophysical Research Letters, 47(5), e2019GL086480. https://doi.org/10.1029/2019gl086480
76. Hapuarachchi, H. A. P., Wang, Q. J., & Pagano, T. C. (2011). A review of advances in flash flood forecasting. Hydrological Processes, 25(18), 2771–2784. https://doi.org/10.1002/hyp.8040
77. Maqtan, R., Othman, F., Wan Jaafar, W. Z., Sherif, M., & El-Shafie, A. (2022). A scoping review of flash floods in Malaysia: current status and the way forward. Natural Hazards, 114(3), 2387–2416. https://doi.org/10.1007/s11069-022-05486-6
78. Georgakakos, K. P., Modrick, T. M., Shamir, E., Campbell, R., Cheng, Z., Jubach, R., Sperfslage, J. A., Spencer, C. R., & Banks, R. (2022). The Flash Flood Guidance System Implementation Worldwide: A Successful Multidecadal Research-to-Operations Effort. Bulletin of the American Meteorological Society, 103(3), E665–E679. https://doi.org/10.1175/BAMS-D-20-0241.1
79. ITU, UNDRR, WMO, & IFRC. (2026). Leveraging AI to enhance multi-hazard early warning systems (MHEWS). https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Pages/Publications/ai-ew4all-report.aspx
80. ECMWF. (n.d.). Open data. Retrieved 7 October 2026, from https://www.ecmwf.int/en/forecasts/datasets/open-data
81. NOAA. (n.d.). NOAA Global Forecast System (GFS). Registry of Open Data on AWS. Retrieved 7 October 2026, from https://registry.opendata.aws/noaa-gfs-bdp-pds/
82. ECMWF Support. (2025, June 13). CC-BY licence to replace Licence to use Copernicus Products on 02 July 2025 [Forum post]. ECMWF Forum. https://forum.ecmwf.int/t/cc-by-licence-to-replace-licence-to-use-copernicus-products-on-02-july-2025/13464
83. NASA Global Precipitation Measurement. (2020, January 24). Data usage policy & citation instructions. Retrieved 7 October 2026, from https://gpm.nasa.gov/data/policy
84. Climate Hazards Center. (n.d.). CHIRPS: Rainfall estimates from rain gauge and satellite observations. University of California, Santa Barbara. Retrieved 7 October 2026, from https://www.chc.ucsb.edu/data/chirps
85. Badan Meteorologi, Klimatologi, dan Geofisika. (n.d.). FAQ [Data Online]. Retrieved 7 October 2026, from https://dataonline.bmkg.go.id/faq
86. Badan Meteorologi, Klimatologi, dan Geofisika. (n.d.). Jenis layanan dan tarif [Types of service and tariffs] [PTSP]. Retrieved 7 October 2026, from https://ptsp.bmkg.go.id/show/show_halaman?halaman=27
87. Copernicus Emergency Management Service. (n.d.). CEMS-FLOODS datasets licence [PDF]. Retrieved 7 October 2026, from https://object-store.os-api.cci2.ecmwf.int:443/cci2-prod-catalogue/licences/cems-floods/cems-floods_428a6e1019ec50b3dad9c37a90d630fab139059933a939dd5df620bfcb420cc3.pdf
88. Global Runoff Data Centre. (n.d.). Policy guidelines for the dissemination of data. Retrieved 6 October 2026, from https://grdc.bafg.de/about/data_policy/
89. Global Runoff Data Centre. (2026). Summary statistics by country [Data set]. Retrieved 7 October 2026, from https://grdc.bafg.de/downloads/summary_stats_country.xlsx
90. NASA Earthdata. (n.d.). Data and information guidance. Retrieved 7 October 2026, from https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-information-policy
91. Fu, L.-L., Pavelsky, T., Cretaux, J.-F., Morrow, R., Farrar, J. T., Vaze, P., Sengenes, P., Vinogradova-Shiffer, N., Sylvestre-Baron, A., Picot, N., & Dibarboure, G. (2024). The Surface Water and Ocean Topography Mission: A Breakthrough in Radar Remote Sensing of the Ocean and Land Surface Water. Geophysical Research Letters, 51(4), e2023GL107652. https://doi.org/10.1029/2023gl107652
92. European Commission. (n.d.). Legal notice on the use of Copernicus Sentinel Data and Service Information. Retrieved 7 October 2026, from https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice
93. U.S. Geological Survey. (2024). Landsat 8-9 Collection 2 (C2) Level 2 Science Product (L2SP) guide (LSDS-1619, Version 6.0). https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/LSDS-1619_Landsat8-9-Collection2-Level2-Science-Product-Guide-v6.pdf
94. Global Land Analysis and Discovery, University of Maryland. (n.d.). Global Forest Change 2000–2025 data download (GFC-2025-v1.13). Retrieved 7 October 2026, from https://storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/download.html
95. European Space Agency. (2025). Copernicus Contributing Mission data access licence, including the licences for the Copernicus WorldDEM-30 and WorldDEM-90. https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf
96. University of Bristol. (n.d.). FABDEM V1-2 [Dataset readme]. Retrieved 6 October 2026, from https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/readme.txt
97. Hawker, L., Uhe, P., Paulo, L., Sosa, J., Savage, J., Sampson, C., & Neal, J. (2022). A 30 m global map of elevation with forests and buildings removed. Environmental Research Letters, 17(2), 024016. https://doi.org/10.1088/1748-9326/ac4d4f
98. WorldPop. (n.d.). Population counts. University of Southampton. Retrieved 7 October 2026, from https://hub.worldpop.org/project/categories?id=3
99. National Assembly of Viet Nam. (2015). Luật khí tượng thủy văn [Law on Hydro-Meteorology] (No. 90/2015/QH13). Text on Wikisource: https://vi.wikisource.org/wiki/Lu%E1%BA%ADt_kh%C3%AD_t%C6%B0%E1%BB%A3ng_th%E1%BB%A7y_v%C4%83n_n%C6%B0%E1%BB%9Bc_C%E1%BB%99ng_h%C3%B2a_x%C3%A3_h%E1%BB%99i_ch%E1%BB%A7_ngh%C4%A9a_Vi%E1%BB%87t_Nam_2015
100. Global Runoff Data Centre. (2026, June 16). Country updates for WMO report. https://grdc.bafg.de/news/2026/new_data_wmo_report/
101. Wageningen University & Research. (n.d.). RADD forest disturbance alert. Retrieved 6 October 2026, from https://www.wur.nl/en/research/products-services/radd-forest-disturbance-alert
102. World Meteorological Organization. (2022). Early Warnings for All: The UN global early warning initiative for the implementation of climate adaptation. Executive action plan 2023–2027. https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Documents/2025/EW4All/Executive_Action_Plan_en.pdf
103. Leigh, C., Alsibai, O., Hyndman, R. J., Kandanaarachchi, S., King, O. C., McGree, J. M., Neelamraju, C., Strauss, J., Talagala, P. D., Turner, R. D. R., Mengersen, K., & Peterson, E. E. (2019). A framework for automated anomaly detection in high frequency water-quality data from in situ sensors. Science of the Total Environment, 664, 885–898. https://doi.org/10.1016/j.scitotenv.2019.02.085
104. LeClerc, J., & Joslyn, S. (2015). The Cry Wolf Effect and Weather-Related Decision Making. Risk Analysis, 35(3), 385–395. https://doi.org/10.1111/risa.12336
105. Republic of Indonesia. (2009). Undang-Undang Nomor 31 Tahun 2009 tentang Meteorologi, Klimatologi, dan Geofisika [Law No. 31 of 2009 on Meteorology, Climatology and Geophysics]. https://jdih-old.kemenkeu.go.id/FullText/2009/31TAHUN2009UU.HTM
106. Chan, C.-M., Chen, W., Su, Y., Yu, J., Xue, W., Zhang, S., Fu, J., & Liu, Z. (2024). ChatEval: Towards better LLM-based evaluators through multi-agent debate. International Conference on Learning Representations (ICLR 2024), 9079–9093. https://openreview.net/forum?id=FQepisCUWu
107. ASEAN. (2025). Expanded ASEAN guide on AI governance and ethics: Generative AI. ASEAN Secretariat. https://asean.org/wp-content/uploads/2025/01/Expanded-ASEAN-Guide-on-AI-Governance-and-Ethics-Generative-AI.pdf
108. ASEAN. (2024). ASEAN guide on AI governance and ethics. ASEAN Secretariat. https://asean.org/wp-content/uploads/2024/02/ASEAN-Guide-on-AI-Governance-and-Ethics_beautified_201223_v2.pdf
109. Parasuraman, R., & Manzey, D. H. (2010). Complacency and Bias in Human Use of Automation: An Attentional Integration. Human Factors, 52(3), 381–410. https://doi.org/10.1177/0018720810376055
110. World Meteorological Organization. (2025, June 20). WMO faces the future, with action plan on artificial intelligence [Press release]. https://wmo.int/news/media-centre/wmo-faces-future-action-plan-artificial-intelligence
111. Huang, L., Yu, W., Ma, W., Zhong, W., Feng, Z., Wang, H., Chen, Q., Peng, W., Feng, X., Qin, B., & Liu, T. (2025). A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions. ACM Transactions on Information Systems, 43(2), 1–55. https://doi.org/10.1145/3703155
112. Magesh, V., Surani, F., Dahl, M., Suzgun, M., Manning, C. D., & Ho, D. E. (2025). Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools. Journal of Empirical Legal Studies, 22(2), 216–242. https://doi.org/10.1111/jels.12413
113. Ramesh, M., Sun, Z., Li, Y., Zhang, L., Annam, S. K., Fang, H., & Tong, D. (2025). Assessing WildfireGPT: A comparative analysis of AI models for quantitative wildfire spread prediction. Natural Hazards, 121(11), 13117–13130. https://doi.org/10.1007/s11069-025-07344-7
114. Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33, 9459–9474. https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html
115. Noi, D. T., Son, N. H., Thuy, D. T., Nga, N. T., & Phuong, T. T. (2026). Long-Term Evaluation of Satellite Precipitation Products for Extreme Rainfall and Water-Related Hazard Assessment Along a Mountainous Corridor in Northern Vietnam. Water, 18(15), 1922. https://doi.org/10.3390/w18151922
116. NASA Global Precipitation Measurement. (2025). FAQ for IMERG V07 applications users. https://gpm.nasa.gov/sites/default/files/2025-02/FAQ%20for%20IMERG%20V07%20Applications%20Users_202502.pdf
117. Tran, T.-N.-D., Le, M.-H., Zhang, R., Nguyen, B. Q., Bolten, J. D., & Lakshmi, V. (2023). Robustness of gridded precipitation products for vietnam basins using the comprehensive assessment framework of rainfall. Atmospheric Research, 293, 106923. https://doi.org/10.1016/j.atmosres.2023.106923
118. ECMWF. (n.d.). Open data roadmap. Retrieved 6 October 2026, from https://www.ecmwf.int/node/29013
119. ECMWF. (2026). Evaluation of ECMWF forecasts (Technical Memorandum No. 938). https://www.ecmwf.int/sites/default/files/elibrary/092026/81748-evaluation-of-ecmwf-forecasts.pdf
120. ECMWF. (n.d.). Known IFS forecasting issues. Retrieved 6 October 2026, from https://confluence.ecmwf.int/display/FCST/Known+IFS+forecasting+issues
121. Pham-Thanh, H., Phan-Van, T., van der Linden, R., & Fink, A. H. (2022). The Performance of ECMWF Subseasonal Forecasts to Predict the Rainy Season Onset Dates in Vietnam. Weather and Forecasting, 37(1), 113–124. https://doi.org/10.1175/WAF-D-21-0144.1
122. Moron, V., Robertson, A. W., & Boer, R. (2009). Spatial Coherence and Seasonal Predictability of Monsoon Onset over Indonesia. Journal of Climate, 22(3), 840–850. https://doi.org/10.1175/2008JCLI2435.1
123. Haylock, M., & McBride, J. (2001). Spatial Coherence and Predictability of Indonesian Wet Season Rainfall. Journal of Climate, 14(18), 3882–3887. https://doi.org/10.1175/1520-0442(2001)014%3C3882:SCAPOI%3E2.0.CO;2
124. Wanthanaporn, U., Supit, I., van Hove, B., & Hutjes, R. W. A. (2025). Analysis of Seasonal Climate and Streamflow Forecast Performance for Mainland Southeast Asia. Journal of Hydrometeorology, 26(12), 1849–1866. https://doi.org/10.1175/jhm-d-25-0092.1
125. Copernicus Emergency Management Service. (n.d.). GloFAS v4 calibration data. ECMWF. Retrieved 6 October 2026, from https://confluence.ecmwf.int/spaces/CEMS/pages/340755424/GloFAS+v4+calibration+data
126. European Centre for Medium-Range Weather Forecasts. (2026, July 10). GloFAS v5 calibration data. Retrieved 6 October 2026, from https://confluence.ecmwf.int/pages/viewpage.action?pageId=673567677
127. Tellman, B., Sullivan, J. A., Kuhn, C., Kettner, A. J., Doyle, C. S., Brakenridge, G. R., Erickson, T. A., & Slayback, D. A. (2021). Satellite imaging reveals increased proportion of population exposed to floods. Nature, 596(7870), 80–86. https://doi.org/10.1038/s41586-021-03695-w
128. European Space Agency. (2026). Time to say goodbye to Sentinel-1A. https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Time_to_say_goodbye_to_Sentinel-1A
129. Scherf, N., Pasik, A., Gruber, C., Innerbichler, F., Riffler, M., Reimer, C., Stachl, T., Kidd, R., McCormick, N., & Salamon, P. (2026). Global Flood Monitoring: Annual product and service quality assessment report 2025 (EUR 40765). Publications Office of the European Union. https://doi.org/10.2760/9393706
130. Hagenbeek, G. W. A., van Emmerik, T. H. M., Jia, T., Khamdahsag, P., Boonma, K., Taormina, R., Mani, T., & Rußwurm, M. (2026). Exploring transferability of plastic-water hyacinth interaction and detection in rivers. iScience, 29(6), 116238. https://doi.org/10.1016/j.isci.2026.116238
131. Vancutsem, C., Achard, F., Pekel, J.-F., Vieilledent, G., Carboni, S., Simonetti, D., Gallego, J., Aragão, L. E. O. C., & Nasi, R. (2021). Long-term (1990–2019) monitoring of forest cover changes in the humid tropics. Science Advances, 7(10), eabe1603. https://doi.org/10.1126/sciadv.abe1603
132. Global Forest Watch. (n.d.). Tree cover loss (umd_tree_cover_loss) [Dataset description]. Retrieved 6 October 2026, from https://data-api.globalforestwatch.org/dataset/umd_tree_cover_loss
133. European Commission Joint Research Centre. (n.d.). Tropical Moist Forests: Resources. Retrieved 6 October 2026, from https://forobs.jrc.ec.europa.eu/TMF/resources
134. Balling, J., Slagter, B., van der Woude, S., Herold, M., & Reiche, J. (2024). ALOS-2 PALSAR-2 ScanSAR and Sentinel-1 data for timely tropical forest disturbance mapping: A case study for Sumatra, Indonesia. International Journal of Applied Earth Observation and Geoinformation, 132, 103994. https://doi.org/10.1016/j.jag.2024.103994
135. Google Earth Engine. (n.d.). Global Flood Database v1 (2000-2018) [Dataset catalogue]. Retrieved 6 October 2026, from https://developers.google.com/earth-engine/datasets/catalog/GLOBAL_FLOOD_DB_MODIS_EVENTS_V1
136. NASA Global Precipitation Measurement. (2026, April 28). IMERG V08 transition schedule. https://gpm.nasa.gov/data/news/imerg-v08-transition-schedule
137. Mekong River Commission. (n.d.). About us. Flood forecasting and river monitoring. Retrieved 6 October 2026, from https://ffw.mrcmekong.org/aboutus.php
138. ASEAN Secretariat. (2025). ASEAN Plan of Action on Science, Technology and Innovation (APASTI) 2026–2035. Copy hosted by the ASEAN-Korea Science & Technology Cooperation Center: https://akstcc.org/cfind/source/files/asean_apasti_spreads_f04_.pdf
139. World Meteorological Organization. (2025, October 24). World Meteorological Congress endorses actions to promote AI for forecasts and warnings [Press release]. https://wmo.int/news/media-centre/world-meteorological-congress-endorses-actions-promote-ai-forecasts-and-warnings
140. AHA Centre. (2026). ARMOR 5th edition – Beyond borders: Expanding the horizons of disaster management in ASEAN. The ASEAN Risk Monitor and Disaster Management Review. https://doi.org/10.62508/aha.armor.v5-2026
141. Chitwatkulsiri, D., & Miyamoto, H. (2023). Real-Time Urban Flood Forecasting Systems for Southeast Asia—A Review of Present Modelling and Its Future Prospects. Water, 15(1), 178. https://doi.org/10.3390/w15010178
