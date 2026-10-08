# ASEAN Fire and Haze Early Warning

*A proposal to join the scattered pieces of fire and haze early warning in Southeast Asia into one system: forecasts of fire, peat dryness and smoke, checked by AI agents and brought to the people who act. First phase: April 2027 to March 2028.*

## Abstract

Smoke from forest and peat fires harms health, schooling and economies across Southeast Asia in bad years, and 2026 is one of them [1, 2, 3]. The pieces of early warning exist, but they are scattered: satellite fire alerts, danger ratings, peat sensors and smoke forecasts come from different agencies and services, most covering one part, and we found no ASEAN agency that publishes a forecast of where fire is likely with a record of how often it came true. The people who must act face a flood of data from these sources: on 3 October 2026 alone, Indonesia counted 20,928 hotspots, at all confidence levels [4].

We propose one system that joins these pieces, end to end: every source flows into one shared record, is checked as it arrives, and feeds one set of forecasts and warnings. At its centre, machine-learning models forecast, one to three days ahead, the chance of fire in each area about 28 km across, how dry the peatlands are, and which cities the smoke is likely to reach. Around them, AI agents do the work that now falls on staff: they check every incoming dataset, challenge every forecast and briefing before release, send each staff member the warnings for their own area with the reasons and the track record, answer staff questions from the system's own records, and report each week, month and season on how the warnings performed. Every release passes a human gateway: a named person reviews it, signs it off and is accountable for it, and the agencies with that duty make every decision on the ground; no agent issues a public warning. To keep the AI from making things up, the agents write only from the system's own records, software checks every figure against them, and an auditor panel challenges every draft before it reaches the gateway.

We found no fire or haze service that does this. Existing services each do part of it: they detect fires, rate fire danger from the weather or alert users to hotspots and to the danger rating; some use AI to detect fires, and Europe's weather centre forecasts the chance of fire worldwide. None that we found in the region publishes how often its warnings came true, describes automated checks of its data or a review of its forecasts before release, or offers an assistant that answers questions about its warnings, and none that we found anywhere combines these with a tested forecast.

A first version of the fire forecast has been tested on past seasons in Sumatra, Java, Borneo and Peninsular Malaysia that it had not learned from [5]. Of the riskiest 5% of areas each day, about 1 in 5 had fire the next day, against 1 in 25 for a random pick and 1 in 6 for watching last week's fires, and one day ahead its stated chances matched what happened.

The first phase lasts one year, from April 2027 to March 2028. It covers parts of two regions: Southern ASEAN (Sumatra, Java, Borneo, Peninsular Malaysia and Singapore) and the Mekong region, centred on Viet Nam, and can be extended to the rest of ASEAN if supported. It builds the system, runs the fire forecast and every agent through trials, and tests the peat map and smoke warnings on past records, all against targets set in advance; live use follows only where the targets are met, and all results are published.

**Keywords:** forest and land fires; peat; haze; early warning; data integration; machine learning; AI agents; large language models; ASEAN

## Key terms in plain language

A few technical terms recur in this proposal. Each is explained here in plain words, in the sense used in this proposal.

**Forecasts and warnings**

| Term | What it means here |
| --- | --- |
| **Forecast** | A statement, made in advance, of what is likely to happen. Here, mainly the chance of fire in each area one to three days ahead |
| **Chance of fire** | How likely fire is in an area on a given day, as a percentage. Places given 10% should burn about one time in ten; when they do, the forecast is called well calibrated |
| **Lead time** | How far ahead a forecast is made: one to three days, for this system's fire forecast |
| **Fire-danger rating** | A rating such as "high" or "extreme", worked out from the weather. Indonesia's headline index, for example, describes how fierce a fire would be and how hard to control; none we found gives a percentage chance |
| **Fire-weather index** | The standard weather-based measure of fire danger. Copernicus's version is the main benchmark this forecast must beat |
| **Hotspot, or fire detection** | A spot where a satellite saw the heat of a fire. Some are gas flares or volcanoes, and cloud, smoke or tree canopy can hide a fire |
| **Briefing, alert and public warning** | A briefing is the daily summary for a province; an alert is a message sent to a staff member about their own area. Both are signed off by a person first. Public warnings are issued only by the agencies with that duty; this system issues none |
| **Watch list** | The day's list of the riskiest places. Quiet places, with no fire that week, get their own list |
| **Benchmark** | A simpler forecast that a new one must beat to be worth using: the fire-weather index, last week's fires, past fire patterns, or guessing |

**Fire, peat and smoke**

| Term | What it means here |
| --- | --- |
| **Peat** | Waterlogged soil made of dead plants, often metres deep. Once drained and dry, it can smoulder underground for weeks |
| **Peat dryness** | How dry a peat area is, which depends on how far below the surface the water sits. The drier the peat, the more easily it burns |
| **First fire in a quiet place** | A fire in an area that had no fire that week, whether next to an area that had fire that week or with no fire nearby |
| **Haze** | Smoke from fires that spreads over towns and cities, often across borders |
| **Fine particles (PM2.5)** | Particles in smoke small enough to reach deep into the lungs; the main harm in haze |
| **El Niño** | A warming of the Pacific Ocean that brings drought to the region in some years. The Indian Ocean Dipole, a pattern of sea temperatures in the Indian Ocean, can also bring drought |

**Satellites and data**

| Term | What it means here |
| --- | --- |
| **Area, or square** | The forecast's unit: a square 0.25° across, about 28 km, roughly the size of Singapore |
| **Weather records (ERA5)** | A complete record of past weather, built from observations and models. It arrives about six days late, so a live system needs weather data available in real time |
| **Open data** | Data that anyone may use free of charge, usually on condition that the source is credited |
| **Shared record** | The one database where every input, forecast, check, message and answer is kept, with its source and the time it arrived (Section 4.3) |

**Artificial intelligence**

| Term | What it means here |
| --- | --- |
| **Artificial intelligence (AI)** | Computer systems that do tasks that usually need human judgement, such as recognising patterns, forecasting or writing text |
| **Machine learning** | A kind of AI that learns from past examples instead of following rules written by people. Shown years of fire and weather records, it learns which warning signs come before fire. In this project, machine learning makes every forecast |
| **Gradient-boosted trees** | The kind of machine learning used now: many small sets of yes-or-no rules, each built to correct the mistakes of the ones before it (Section 6.4) |
| **Large language model** | An AI trained on very large amounts of text, which can read and write language. It powers AI assistants such as chatbots. It is good with words but unreliable at numerical forecasting, so here it never makes a forecast |
| **AI agent** | A program built on a large language model that can use tools: it can look things up in the shared record, run a check, draft a message, and record what it did. Each agent here has one job and reports to a person (Section 5.1) |
| **AI assistant** | An AI agent that answers questions in plain language. Here it answers staff questions, in English, only from the system's own records, and cites them |
| **Making things up** | When a language model states something that sounds right but is not supported by its sources, often called "hallucination". The four safeguards in Section 5.4 are there to catch it |
| **Human gateway** | The rule that a named person reviews every release, signs it off, changes it or stops it, and is accountable for what goes out (Section 5.3) |
| **Person on duty** | The staff member at the human gateway, who reviews the flags and signs off each release |

**Testing**

| Term | What it means here |
| --- | --- |
| **Held-out years** | Years of records kept aside while a model is built, and used only to test it, like an exam with questions the student has not seen |
| **Ranking score** | Given one place that had fire the next day and one that did not, how often the forecast rated the place with fire as riskier. Guessing scores 50 in 100, a perfect forecast 100. Technically, the area under the ROC curve (AUC) |
| **Targets set in advance** | Pass marks for each forecast and each agent, proposed before testing and confirmed with partner agencies, so that results cannot be tuned after the fact (Section 6.7) |
| **Trial season** | A fire season in which the system runs every day and is checked against the fires that followed, before any warning is sent out |
| **Checkpoint** | In March 2028, the system and each agent must meet the targets set at the start; live use follows only where they do |

## 1. Background: fires are seen, not foreseen

Every few years, fires on Indonesia's drained peatlands send smoke across Southeast Asia. Peat is waterlogged soil made of dead plants, often metres deep. Once drained and dry, it can smoulder underground for weeks. In 2015, about a third of the land that burned was peat; peat fires produce harmful haze and release carbon stored over thousands of years [6]. Most of these fires are lit by people to clear land [6, 7]. A factsheet prepared for the ASEAN Secretariat traces most of the haze in the past to burning for large-scale oil palm and pulp and paper development and, in recent years, more to medium and small-scale developments on degraded land [8].

**What a bad year costs**

- **Money.** The 2015 fires cost Indonesia USD 16.1 billion, 1.9% of its economy, and the 2019 fires USD 5.2 billion [6, 9]. Counting the climate cost of the carbon released and long-term harm to health, one study puts 2015 at USD 28 billion [10]. The 2015 haze also cost Singapore an estimated 1.83 billion Singapore dollars [11].
- **Lives.** Studies estimate between 12,000 and 100,000 early deaths from the 2015 smoke in Indonesia, Malaysia and Singapore, depending on the method [12, 13]. An early death is one that comes sooner than it otherwise would. If land use does not change, smoke is projected to cause about 36,000 early deaths a year in these three countries over the coming decades [14].
- **Children.** Smoke from the 1997 fires is estimated to have cost the lives of about 15,600 unborn babies, infants and young children in Indonesia [15].
- **Climate.** The 2015 fires put more carbon dioxide into the air than all the coal, oil and gas Indonesia burned that year (our comparison of published figures [16, 17]).

**It is happening again.** This year's El Niño, a warming of the Pacific that brings drought to the region, is forecast to be very strong [18]. On 26 August 2026, ASEAN's regional weather centre raised its highest haze alert [1]. By 9 September, Indonesia's health ministry had counted 113,336 cases of breathing infections that it linked to the fires [3]. Sarawak closed 647 schools for a week [2], and Quezon City in the Philippines suspended classes when haze, likely from Kalimantan, made its air hazardous [19].

**What the region can and cannot do today**

- It can **see** fires. NASA, Japan's Himawari satellite and national systems report them within hours, for free [20, 21]. On 3 October 2026 alone, Indonesia's forestry ministry counted 20,928 hotspots in 24 hours, at all confidence levels [4].
- It can **rate fire danger** from the weather. Indonesia, Malaysia, Thailand and Viet Nam publish ratings such as "high" or "extreme" for up to a week ahead; Indonesia's SPARTAN, for example, covers up to seven days [22, 23, 24, 25]. The Philippines commissioned a rating system in 2023 [26].
- It cannot yet say **how likely** fire is in a given place, with proof of how often such warnings came true. Danger ratings are worked out from the weather alone, and none we found gives a percentage chance or a record of how often it came true. Indonesia's headline index, for example, describes how fierce a fire would be and how hard to control if one started; its moisture codes rate how easily fire could start [22, 27]. A monthly review by the weather agency's South Sumatra station counts how many days fell in each danger class, but does not check them against the fires that followed [28]. ECMWF, Europe's weather centre, runs a global forecast of the chance of fire that comes closest, but we found no ASEAN agency using it and no published scores for ASEAN (Section 2). In 2017, only about one fire in five detected in equatorial and mainland Southeast Asia came when the standard index, forecast one to ten days ahead, was above its high-warning level, the top tenth of its past values; the authors note that 2017 was a very wet year, so the result may not hold in years with more fire [7].
- In Indonesia, it may no longer **measure peat water levels automatically**. In July 2024, the head of Indonesia's peat agency said its network of water-level sensors could not be operated after a cyber-attack on a national data centre; the report adds that the network has 120 sensors and that readings switched to manual [29]. Water levels are still measured in places: in April 2026, Indonesia's environment minister cited drops of up to 150 cm [30]. We could not confirm whether the sensor network has recovered.
- It leaves the **sifting** to people. Hotspot lists, danger maps and bulletins arrive from several services, each in its own form, and staff must work out for themselves which areas need crews today and whom to warn.

## 2. What exists today, and the gap

The region already detects fires well, sends hotspot alerts and rates fire danger from the weather, but each of these comes from a different agency or service and covers part of the work (Figure 1 and Section 2.1), and we found none that joins them all. ASEAN's 2025 trend report gives an example of the cost: in Indonesia, where separate agencies handle disaster risk and climate adaptation, the split leads to incoherent risk management, with "sectoral scattered data, and data mismatch" [31]. What is missing is one system that joins these pieces, a chance of fire tested on ASEAN's own fire seasons, a satellite measure of peat dryness checked against water levels, smoke warnings that include fires not yet burning, one forecast scored the same way in every country, and the work that turns these into action: checking the data and the forecasts, bringing each warning to the right person, and answering their questions.

> **Figure 1.** Today the pieces of fire and haze early warning are scattered; the project joins them in one system.
>
> Top, today: six sources, each from a different body (fire alerts from NASA and Himawari; danger ratings from each country; weather from forecast centres; peat sensors from the peat agency; smoke forecasts from Copernicus; hotspot alerts from an ASEAN app), each reaching agency staff separately, who piece them together themselves. Bottom, with this project: open sources, and agency records where agreed (peat water levels, reports from the ground), flow into one shared record (every source in one place, checked as it arrives), one set of forecasts comes from it (chance of fire, peat dryness, smoke reach, checked by AI agents), and the person on duty receives checked warnings and signs them.

### 2.1 Live systems today, and who runs them

Many fire and haze systems already run in the region. The tables below list the main ones we found: who runs each, what it does today, and what this project adds to it. The list is not complete; for example, national systems in Lao PDR, Cambodia and Myanmar are not in it.

**Regional and global systems**

| System | Who runs it | What it does today | What this project adds |
| --- | --- | --- | --- |
| FIRMS fire alerts | NASA, with detections from Japan's Himawari satellite | Free satellite fire alerts within hours [20, 21] | Uses them as the inputs and the record of fire, with likely false alarms, such as gas flares and volcanoes, removed and counted |
| Haze and hotspot maps | The ASEAN Specialised Meteorological Centre | Daily haze and hotspot maps for the region [32], and regional haze alerts: it raised its highest on 26 August 2026 [1] | Adds a tested chance of fire, one to three days ahead, to the regional picture |
| ASEAN Fire Alert Tool | An ASEAN Secretariat programme funded by IFAD, with data from ASEAN's weather centre and Malaysia's weather service | A phone app that sends hotspot alerts for land that users register; its fire-risk notices follow the existing danger rating [33] | Offers it a tested chance of fire before hotspots appear, for its risk notices |
| Probability of Fire | ECMWF, Europe's weather centre | A global machine-learning forecast of fire [34, 35], distributed to Europe's Copernicus service and ECMWF's member countries [36] | A forecast tested on ASEAN's own fire seasons and open to every ASEAN agency, compared with ECMWF's where it can be obtained |
| Fire danger and smoke forecasts | Europe's Copernicus services | A global fire-weather index [37], and smoke forecasts driven by fires already detected [38] | Uses the index as a benchmark to beat, and adds smoke warnings that include fires not yet burning |

**National systems**

| System | Who runs it | What it does today | What this project adds |
| --- | --- | --- | --- |
| Indonesia: SiPongi+ | The Ministry of Forestry | Forest and land fire monitoring [39], with hotspots checked by hand on the ground [40] | Adds a daily list of the riskiest places before fire, with the reasons and the record |
| Indonesia: fire-danger rating | BMKG, the weather agency | SPARTAN danger ratings up to seven days ahead [22], and the Drought Code for peat [27] | Adds a chance of fire for each area, compared with the rating every day |
| Indonesia: AI hotspot detection | BRIN, the national research agency, with the forestry ministry | Uses AI to spot hotspots early [41] | Adds a forecast of the chance of fire one to three days ahead; detection sees fires that have already started |
| Malaysia: Fire Danger Rating System | The Malaysian Meteorological Department | Danger ratings for Malaysia and for the whole region, with a peatland layer [42] | Adds a tested chance of fire alongside the rating |
| Thailand: fire monitoring and weekly risk | GISTDA, Thailand's space agency | Satellite fire monitoring [43], and weekly forecasts of fire-risk areas from a model that combines past hotspots and burned areas with land use and forecast weather [44] | A Mekong forecast tested on years it did not learn from |
| Viet Nam: FireWatch Việt Nam and danger forecasts | The Department of Forestry and Forest Protection and its regional sub-departments | Satellite fire data [45], and weekly forest-fire danger forecasts [25] | Forecasts for every area, not only near weather stations, and peat dryness for U Minh |
| Fire-danger ratings elsewhere | Developed for Thailand and the Lower Mekong [24]; commissioned by the Philippines' environment department in 2023 [26] | Weather-based danger ratings | Not in the first phase; the method and code are open for any agency to use |

**What is different, in short**

- **One system, end to end.** Each system above covers part of the work. We found none that joins them all.
- **A chance of fire, tested in the open.** We found no ASEAN agency that publishes a forecast of where fire is likely with a record of how often it came true. This project will publish its record for each country.
- **Before fire, to the person who can act.** Most pushed alerts follow detection. This project sends each staff member the warnings for their own area, before fire, with the reason and the record.
- **Checked before release.** We found no fire or haze service in the region that describes automated checks of its daily data, or a review of its forecasts before release.
- **It adds; it replaces nothing.** It feeds the systems that exist, and replaces neither the national danger ratings nor the ASEAN Fire Alert Tool.

### 2.2 Where the gaps are

The table below sets the same systems against what agencies need, and shows what is still missing.

| Need | What exists today | What is missing | What we add |
| --- | --- | --- | --- |
| Seeing fires | Satellite fire alerts from NASA and Himawari and from national systems, mapped for the whole region by ASEAN's weather centre (Section 2.1) | Cloud and smoke hide some fires; smouldering peat is missed | Nothing: these alerts feed our forecasts |
| Alerts to land managers and the public | The ASEAN Fire Alert Tool's hotspot alerts for land that users register; its fire-risk notices follow the existing danger rating (Section 2.1) | Its alerts come after fires are detected, its risk notices pass on the danger rating rather than a chance of fire, and we found no published accuracy | Tested forecasts of fire chance that could feed its risk notices |
| Warning ahead of time | Fire-danger ratings up to a week ahead in Indonesia, Malaysia (which also rates the whole region), Thailand and Viet Nam; a rating system commissioned in the Philippines; and GISTDA's weekly forecasts of fire-risk areas (Section 2.1) | Mostly weather ratings. Europe's fire service describes its own index as "a metric related to the chances of a fire starting, its rate of spread, its intensity, and its difficulty of suppression" [37]: a mix, not a chance of fire. We found no national rating or risk forecast that publishes how often it was right | A percentage chance for each area, with its record of how often it came true |
| AI for fire | One global AI fire forecast, the Probability of Fire from Europe's weather centre, ECMWF [34, 35]. Local systems also exist, such as one reported in Malaysia that uses AI on ground sensors at a few peat sites to estimate the fire-weather index [46]. AI also detects fires: Indonesia's national research agency, BRIN, uses it with the forestry ministry to spot hotspots early [41], and Viet Nam's Lai Châu province uses AI cameras that spot smoke and flame [47] | The global forecast is distributed to Europe's Copernicus service and ECMWF's member countries [36]; we found no ASEAN agency using it, and no published scores for ASEAN. The local systems cover a few sites and predict a weather index, not a chance of fire. The detection systems see fires that have already started | A forecast tested on ASEAN's own fire seasons and open to every ASEAN agency. Where ECMWF's forecasts can be obtained, we will compare the two and publish the result |
| Peat | Weather-based peat ratings, such as Malaysia's peatland layer and the Drought Code published by Indonesia's weather agency [27, 42], and Indonesia's peat water-level sensors | Indonesia's sensors were reported out of action after a 2024 cyber-attack [29], and the agency that ran them closed in 2025 [48] | A satellite peat-dryness map, checked against water-level records where available |
| Smoke | Smoke forecasts from Europe's Copernicus service [38], ASEAN's weather centre and national agencies | Copernicus's forecasts are driven by fires already detected [38] | Smoke warnings that also include fires the forecast expects |
| Across borders | Each country uses its own satellites, rules for counting fires and danger scales, beside the regional maps and ratings of ASEAN's weather centre and Malaysia's weather service (Section 2.1) | Counts depend on the rules, so numbers can disagree between countries | One shared, open method that any country can run and check |
| Checking data and forecasts | Data providers document faults after the fact, such as a fault that set rainfall to zero over parts of Indonesia [49]. Hotspots are checked by hand on the ground [40] | We found no fire or haze service in the region that describes automated checks of its daily data, or a review of its forecasts before release | AI agents that check every input and challenge every forecast and briefing before release, with every check recorded |
| Getting each warning to the person who can act | Public maps, ratings and bulletins. The ASEAN Fire Alert Tool pushes a daily alert for hotspots in areas each user picks, and shows the danger rating in the app [33]; a provincial system in Gia Lai, Viet Nam, e-mails fire alerts and weather-based danger levels to registered addresses [50] | Most pushed alerts follow detection. They say where fire is, not why an area is at risk, and none comes with a record of how often such warnings came true | An alert agent that sends each staff member the warnings for their own area and duty, before fire, with the reason and the track record |
| Answering questions | Websites, bulletins and calls between offices. Indonesia's BencanaBot, a chatbot backed by the national disaster agency, collects disaster reports from the public by chat [51] | We found no fire or haze service in the region with an assistant that answers questions about its warnings | An AI assistant that answers from the system's own records, in English, and says when the records have no answer |
| Viet Nam | Danger levels from weather stations, and satellite fire alerts [25, 45] | A senior forestry official pointed out that station data are often too localised for mountain areas [52]; peat fires in U Minh burn below the surface and resist rain [53]; small straw fires are undercounted [54] | Forecasts for every area, not only near stations, tested in the Mekong trial season; peat dryness for U Minh |

**Examples of the gaps**

- **Counts depend on the rules.** On 3 October 2026, Indonesia counted 20,928 hotspots at all confidence levels, but only 1,278 at high confidence [4].
- **Peat burns underground.** In June 2016, a peat fire in U Minh Hạ, Viet Nam, burned more than 1 metre below the surface; days of rain did not put it out, and the only response was firebreaks and waiting for rain to flood it [53].
- **Small fires are missed.** In Viet Nam, a satellite-based inventory attributed about 5,600 tonnes of fine particles to farm-waste burning in 2008; a count built up from rice fields found about 76,000 tonnes [54].
- **Mountain fires are costly to fight.** In February 2024, a fire in Hoàng Liên National Park burned more than 10 hectares at about 1,900 metres, and nearly 400 people fought it [55].

### 2.3 What research has shown

Researchers have forecast fire in Southeast Asia with machine learning, but few studies match what an agency needs: a daily forecast for each place, tested on years the model never saw, at the real rate of fire.

- A probabilistic system for Indonesia, ProbFire, forecasts monthly fire activity up to five months ahead. It beat past fire patterns two to four months ahead in some regions but not in others [56].
- Adding modelled water levels improved fire estimates on peat in Riau, though without forecasting ahead [57]. On peat, a measure of deep dryness, the Drought Code, ranked fire days better than the standard index [58].
- One study forecast fire in Indonesia five weeks ahead from histories of satellite images, tested over a few months of 2019 [59]. Another forecast monthly fire counts for each Southeast Asian country, which says how many fires but not where [60].
- Some studies balance fire and no-fire cases, or test within the same period they learned from [61]. Such designs can give higher scores than a forecast would reach in daily use, and standard scores can hide how many false alarms a system gives [62].
- Seasonal forecasts can work where El Niño drives the drought: rainfall forecasts gave useful burned-area forecasts for Kalimantan months ahead [63, 64]. Yet climate simulations show that major fires in Indonesian Borneo can happen in any phase of the El Niño cycle, though El Niño makes them 2.7 times more likely [65].
- ECMWF's Probability of Fire shows that a global machine-learning forecast can beat weather-only indices and cut false alarms [34, 35].
- AI agents built on large language models can already answer questions about wildfire risk. WildfireGPT, a set of agents that draws on climate data and research papers, retrieved the wildfire data asked for in 9 of 10 location-specific test prompts, against 7 for Perplexity AI, a general answer engine, and 5 for ChatClimate, a chatbot built on the IPCC's reports [66]. Asked to forecast fire in numbers, however, it was unreliable where a model trained for the task came close [67]. Language models should explain forecasts, not make them.
- Several AI reviewers can catch more than one. Language models that debated each other's answers made fewer factual errors [68]; a panel of AI judges agreed better with human judges when each member had a different role [69]; and AI comments on research papers overlapped with human reviewers' points about as much as two human reviewers' points overlap [70]. Debate does not always beat simpler methods [71], so a panel must be tested against its best single member.
- The risks are known. Language models can state plausible falsehoods [72], and in disaster work such errors can misdirect resources and cost lives [73]. Answering from a system's own records reduces them [74] but does not remove them: legal research tools built this way still gave false answers 17% to 33% of the time [75]. People follow automated advice even when it is wrong, and training alone does not stop this [76]. In one experiment, forecasts with very many false alarms led to worse decisions, while forecasts that stated their uncertainty led to better ones [77].
- In California, the state fire agency runs a generative-AI chatbot that answers the public from its own website. It cannot answer questions about evacuation orders, and it once gave an out-of-date containment figure [78]. The lesson is to answer only from the system's own, current records.
- AI agents are beginning to enter early-warning services. A 2026 report for the UN's Early Warnings for All initiative describes a multi-agent AI system for flood warning in Trinidad and Tobago that lets disaster managers ask about conditions in plain language while people keep control of alerts, and recommends keeping human oversight for life-safety decisions [79].

The gap is integration: one system that joins the scattered pieces, built around a regional forecast tested in the open on ASEAN's own fire seasons, for each place and day, with its accuracy published for each country, and a set of AI agents that check it, explain it and bring it to the people who act. Section 4 explains how the project joins the pieces.

## 3. Objectives and research questions

**General objective.** To build, test and deliver one open early-warning system that joins the scattered pieces of fire and haze early warning for two ASEAN regions. It brings every source into one shared record; forecasts fire, peat dryness and smoke one to three days ahead, with its accuracy published; and, through an ecosystem of AI agents, checks, explains and delivers each forecast to the people who act.

**Specific objectives**

1. Turn the tested fire forecast for Southern ASEAN into a daily service that runs on weather data available in real time, and test it again on that data.
2. Improve forecasts of first fires in places that have been quiet, and report them separately from fires that continue or spread.
3. Build and test a fire forecast for the Mekong region.
4. Build a satellite peat-dryness map and check it against water-level records.
5. Join the fire forecast to smoke tracking, and test warnings of which cities will get smoke.
6. Run trial seasons with fire and disaster agencies, and measure how well the warnings work and how they are used.
7. Build an ecosystem of AI agents that checks the data, challenges every forecast and briefing, sends each staff member the warnings for their area, answers their questions, and reports each week, month and season on how the warnings performed, and test each agent against targets set in advance.

**Research questions, and how each is answered**

| Question | How we answer it |
| --- | --- |
| RQ1. Does the fire forecast keep its accuracy when run every day on real-time weather data? | Score it through a full trial season against the fires satellites detect, and compare it with the standard fire-weather index and with last week's fires |
| RQ2. Can first fires in quiet places be forecast better, using peat dryness, live weather forecasts and satellite signs of recent land clearing? | Score first fires separately, and compare the forecast with and without each addition on years and areas it did not learn from |
| RQ3. Does the method work in the Mekong region, where fires are mostly farm and forest burning rather than peat? | Build a separate Mekong forecast and test it on years and areas it did not learn from, then through a trial season |
| RQ4. Does a satellite measure of peat dryness improve fire forecasts on peat? | Check the map against water-level records, then compare the fire forecast with and without it on peat areas |
| RQ5. Do smoke warnings that include expected fires give cities better notice than tracking only fires already burning? | Compare both against air-quality stations on high-pollution days |
| RQ6. Can a bad fire season be flagged weeks ahead? | An open test using seasonal rainfall forecasts; not a promised product |
| RQ7. Do AI agents make the warnings more reliable and more used? | Plant known errors in past data and briefings and count how many the agents catch, alone and as a panel; score the assistant on question sets written with agency staff; and measure in the trial seasons how quickly staff read alerts and what they would have done |

## 4. How the project joins the scattered pieces

The pieces of fire and haze early warning exist, but different bodies hold them, on different terms (Section 2). This section explains how the project joins them: the chain the system acts on, where each piece comes from, how the pieces become one record, what happens if a source is closed, what the project reuses and what it builds, and how AI agents take on work that now falls on people.

### 4.1 From conditions to harm, and where early warning acts

Fire becomes harm in a chain (Figure 2). Dry weather, El Niño and drained peat make land ready to burn; people light fires to clear land; the fires produce smoke; wind carries the smoke to towns and cities; people breathe it, and illness, early deaths and economic losses follow [6, 8, 13].

> **Figure 2.** Framework: how fire becomes harm, and the three links the system forecasts.
>
> - How fire becomes harm: Ready to burn (dry weather, El Niño, drained peat) → Fire (people light fires to clear land) → Smoke (wind carries it across borders) → Exposure (towns, schools and clinics breathe it) → Harm (illness, early deaths, lost income).
> - What the system forecasts: Peat dryness (how dry each peat area is), pointing to Ready to burn; Chance of fire (for each square, 1 to 3 days ahead), pointing to Fire; Smoke reach (cities and towns likely to get smoke, from fires now and fires expected), pointing to Smoke and Exposure.
> - Decisions it supports: Re-wet peat (block canals in the driest areas), from Peat dryness; Move crews (send crews and aircraft early), from Chance of fire; Warn people (schools and clinics prepare before the smoke arrives), from Smoke reach.

The system forecasts three links in this chain: how dry the peat is, where fire is likely, and where the smoke will go. Each forecast supports a decision that can break the chain earlier: re-wetting the driest peat, moving crews and aircraft before fires spread, and warning schools and clinics before the smoke arrives. A set of AI agents connects the forecasts to these decisions: they check the inputs, challenge each forecast, and bring each warning to the person who can act on it (Section 5).

### 4.2 Where each piece comes from

Almost every piece is open: the first version of the fire forecast was built and tested on free public data alone (Section 6.2) [5]. The agencies hold what adds checks and reach: water levels in peat, station records, reports from the ground, and above all the people who act on a warning. The table lists each piece, who holds it, on what terms, and what the project does if it cannot get it.

**Where each piece comes from, and what we do without it**

| Piece | Who holds it | Terms | If we cannot get it |
| --- | --- | --- | --- |
| Fire detections | NASA (FIRMS), including the Himawari detections it shares | NASA's data are open, with no period of exclusive access [80]. The terms of Japan's own Himawari service limit it to non-profit use and say users cannot redistribute the data [21] | Always available; cloud and smoke hide some fires (Section 6.2) |
| Weather records and soil moisture | Europe's Copernicus service (ERA5) | Open, under a CC BY licence since July 2025 [81] | Always available, about six days late (Section 6.4) |
| Weather and rain forecasts | NOAA, and the Climate Hazards Center (CHIRPS-GEFS) | Open: NOAA's can be used as desired, and CHIRPS-GEFS is in the public domain [82, 83] | Always available |
| Rainfall records | CHIRPS; rain gauges held by the agencies | CHIRPS is in the public domain [84]. Gauge data come by agreement: in Indonesia, BMKG's online service gives monthly data for the last two years, and finer data are requested, with fees set by government regulation [85, 86] | CHIRPS alone, with its known faults checked (Section 6.2) |
| Peat depth and land cover | PEATGRIDS; ESA WorldCover | Open: PEATGRIDS under CC BY 4.0, and WorldCover free of charge without restriction of use [87, 88] | Always available |
| Peat water levels | Indonesia's sensor network; records from U Minh, Viet Nam | By agreement. Indonesia's sensors were reported out of action after a 2024 cyber-attack [29] | The peat map runs on satellite data and rainfall alone, and is reported as untested against water levels |
| Air quality at ground level | Singapore's NEA; OpenAQ; national networks | Singapore's readings are under the Singapore Open Data Licence [89]; OpenAQ lists the licence of each provider's data [90]. Malaysia's official readings could not be used openly (Section 6.2) | Smoke warnings are checked against open stations only |
| Smoke forecasts | Europe's Copernicus service (CAMS) | Open, under a CC BY licence since July 2025 [81] | Always available |
| Official fire-danger ratings | The national agencies (Section 2.1) | Published as ratings and maps; past ratings by agreement | The forecast is compared with Copernicus's fire-weather index instead, as the first version was (Section 7) |
| ECMWF's Probability of Fire | ECMWF | Distributed to Europe's Copernicus service and ECMWF's member countries [36] | No comparison with it, and the results say so |
| Reports of fires on the ground | The agencies, such as Indonesia's forestry ministry, which checks hotspots by hand [40] | By agreement | Satellite detections stand as the record of fire, with their known gaps |
| Station records in Viet Nam | Viet Nam's hydro-meteorological services | By agreement; giving such data to foreign organisations outside international treaties needs the permission of the competent state agency [91] | The forecast relies on ERA5 and satellite data there |

### 4.3 How the pieces become one record

Joining the pieces will be routine work, done the same way every day:

1. **Collected automatically.** Each morning, every open source is fetched from its official service as soon as it is published. The agencies' data arrive through feeds agreed with each agency.
2. **Put on one grid and one clock.** Every input is placed on the same grid of squares 0.25° across, about 28 km (Section 6.1), and on the same days, in one time standard (UTC) and one set of units. Every value keeps its source, its version and the time it arrived.
3. **Counted by one rule.** The same rules apply in every country, such as which fire detections count, so that numbers compare across borders. Counts depend on the rule used: on 3 October 2026, Indonesia counted 20,928 hotspots at all confidence levels, but only 1,278 at high confidence [4].
4. **Checked as it arrives.** The data steward (Section 5.1) removes and counts likely false alarms, such as gas flares and volcanoes, checks every join between datasets for gaps, and holds back anything doubtful for the person on duty. In the first version, fixed filters removed about 12% of detections, the largest share being low-confidence ones [5].
5. **Kept as it was known.** Forecasts are stored as issued, and every input with the time it arrived. Any past day can then be re-run with only what was known on that day, which matters because weather records arrive about six days late (Section 6.4). This keeps the tests honest, and lets anyone trace a warning back to its sources.

Every part of the system, from the forecast models to the AI agents, works from this one record. Agency data stay where their owners' agreements say (Section 6.8).

### 4.4 If a source is closed

- **The forecasts need no one's permission.** Fire detections, weather, rainfall, soil moisture, peat and land maps, and open air-quality readings are all free (Section 4.2), and the first version was built and tested on them alone [5]. With them, the project can forecast fire, map peat dryness, name the towns that smoke is likely to reach, and publish how often each forecast came true.
- **What needs the agencies:** water levels in peat, to check the peat map; station and rain-gauge records, to check the inputs; reports from the ground, to check what satellites miss; and, above all, staff who use the warnings in the trial seasons.
- **Sharing is made easy, and worth it.** Agency data can stay on servers in the region, where their owners' agreements say (Section 11); agency data are published only as agreed; and any fees are agreed at the start. In return, each agency gets tested forecasts for its own area, with their record.
- **If peat water levels cannot be obtained,** the peat map runs on satellite data and rainfall alone, and is published as untested against the ground.
- **If a region's agencies do not take part,** its forecasts are still tested on past seasons and published, but there is no trial with staff there, and the checkpoint in March 2028 does not start live use there (Section 10).

### 4.5 What the project reuses, and what it builds

The project does not rebuild what others already do well. It reuses those services, and builds only what is missing.

**What the project reuses and what it builds**

| Part | Who does it today | What the project does |
| --- | --- | --- |
| Satellite fire detections | NASA, Japan's Himawari and national systems | Reuses them as the inputs and the record of fire |
| Weather data and forecasts | Europe's Copernicus service (ERA5), NOAA and the Climate Hazards Center | Reuses them |
| Fire-danger ratings | Each country's weather or forestry agency (Section 2.1) | Leaves them as they are, and compares the forecast with them |
| Pollution forecasts | Copernicus (CAMS) and national networks | Leaves pollution levels to them, and adds which towns smoke is likely to reach, including from fires not yet burning |
| Hotspot alerts to land users | The ASEAN Fire Alert Tool | Offers it a tested chance of fire for its risk notices |
| Public warnings | The agencies with that duty | Leaves them as they are: the system issues no public warnings |
| A chance of fire for each area and day, with its record of how often it came true | We found no ASEAN agency that publishes one (Section 2) | Builds it |
| A satellite peat-dryness map, checked against water levels | Weather-based peat ratings; Indonesia's sensors were reported out of action [29] | Builds it, checked against water levels where they exist |
| One method for counting fires and testing forecasts, the same in every country | Each country's own satellites, rules and scales | Builds it, open to any country to run and check |
| Automated checks of the daily data, and a review of every forecast before release | We found no fire or haze service in the region that describes them | Builds it, with AI agents (Section 5) |
| Warnings sent before fire to each staff member for their own area, with the reason and the record | Most pushed alerts follow detection (Section 2) | Builds it |
| Answers to staff questions from the system's own records | We found no fire or haze service in the region with such an assistant | Builds it |

### 4.6 How AI agents ease today's work

Joining the pieces is not only a data task. Today, much of the sifting, checking and passing on falls on agency staff (Section 1). AI agents can take on that work, so that the person on duty can spend their time on the decision. Section 5 describes each agent.

**What is hard today, and what the agents do**

| What is hard today | What the agents do | Who decides |
| --- | --- | --- |
| Data are scattered and do not match. ASEAN reports "sectoral scattered data, and data mismatch" where separate agencies handle disaster risk and climate adaptation [31] | The data steward brings every source into one record, on one grid and one clock (Section 4.3) | Agency staff see every source in one place |
| Counts depend on the rules: on 3 October 2026, Indonesia counted 20,928 hotspots at all confidence levels, but 1,278 at high confidence [4] | The data steward applies the same rules everywhere, and records what it removes | Agencies see what was removed, and why |
| Detections include false alarms, such as gas flares and volcanoes, and cloud or smoke hide some fires [20] | The data steward removes and counts likely false alarms, and flags areas hidden by cloud or smoke | The person on duty sees every flag |
| National danger ratings come without a record: we found none that publishes how often it was right (Section 2) | The auditor panel scores every forecast against the fires that satellites later detect, and every alert carries its record | Every forecast's scores are published; each agency decides how its own data are shared |
| Most alerts say where fire is, not why an area is at risk (Section 2) | The analyst drafts each province's briefing with the reasons; the alert agent sends each staff member the warnings for their own area, before fire | The person on duty signs off, changes or stops each release |
| Very high false-alarm rates worsen decisions [77], and people follow automated advice even when it is wrong [76] | Each agency sets which alerts its staff receive and how many, and how often alerts are read and found useful is measured | The agency |
| AI can state things that are false [72] | Four safeguards check every release, the last a person who is accountable (Section 5.4) | The person on duty |
| Questions travel by websites, bulletins and calls between offices (Section 2), and reports take staff time | The assistant answers staff questions from the system's records, in English; the report writer drafts weekly, monthly and season reports | A person signs off every report |

The agents do not replace the person on duty. They take on the sifting, checking, comparing and drafting. Whether that makes the warnings more reliable and more used is tested in the trial seasons (RQ7).

## 5. The AI ecosystem: agents that check, explain and deliver

A forecast helps only if it is right, if the right person sees it in time, and if that person trusts it enough to act. Today that work falls on agency staff, who bring together hotspots, danger maps and bulletins themselves (Section 1). The UN's Early Warnings for All action plan calls for warnings to reach everyone at risk, the "last mile", and proposes AI to help scale them [92]. This project works one step earlier, between the forecast and the agency staff who warn the public. It builds an ecosystem of AI agents around the forecast to do that work (Figure 3). Each agent has one job, works from the system's own records, and reports to a person. Nothing reaches anyone until a person has signed it off at the human gateway, and that person is accountable for it; the one exception is the assistant's answers, which go straight to the staff member who asked, marked as AI answers, and are checked afterwards (Section 5.3). The agencies with that duty make every decision, and no agent issues a public warning.

> **Figure 3.** The AI ecosystem: machine-learning forecasts, seven AI parts and the humans who decide, around one shared record.
>
> In daily order: 1 Data steward (AI agent: checks every input; holds bad data back) → 2 Forecast models (machine learning: chance of fire, peat dryness, smoke reach) → 3 Analyst (AI agent: drafts each province's briefing, with reasons) → 4 Auditor panel (AI agents: challenge every output and score every forecast) → 5 Alert agent (AI agent: sends each person their area's warnings) → Agency staff (human: decide and act). 6 Q&A assistant (AI agent: answers questions from the record, in English) talks with the staff. Person on duty (human: reviews every flag; signs off anything new). Every part reads and writes one shared record, where every input, forecast, check, message and answer is logged and flags wait for a person. Each week, month and season: 7 Report writer (AI agent: weekly, monthly and season reports, built from the record, checked by the auditor panel and signed off by a person) → Managers and ASEAN bodies (human: plan crews and budgets; track how warnings work).

An AI agent, here, is a program built on a large language model, the technology behind AI assistants, that can use tools: it can query the system's database, run a check, draft a message or answer a question, and record what it did.

### 5.1 What each part does

| Part | What it does each day | What it may never do | How it is tested |
| --- | --- | --- | --- |
| Data steward (AI agent) | Checks every dataset as it arrives: late or missing files, gaps, values stuck at a fault, air stations in the wrong place, gas flares and volcanoes counted as fires, and areas hidden by cloud or smoke. It combines fixed rules, statistical checks and its own reading, because no single method catches every kind of fault [93]. It clears the data, or holds it back and flags the person on duty | Change data without leaving a record | Faults planted in past data |
| Forecast models (machine learning) | Give the chance of fire in each area one to three days ahead, how dry each peat area is, and which cities smoke is likely to reach (Section 6) | Change without being tested again on the same held-out years | Years and areas they did not learn from, against simple baselines |
| Analyst (AI agent) | Drafts each province's briefing: where the chance of fire rose, which warning signs drove it, how sure the forecast is, and how it compares with the official danger rating. It pulls every number from the record | Write a number it did not pull from the record | Every figure checked against the record; staff ratings |
| Auditor panel (four AI agents) | Challenges every briefing, alert, report and published score before release, each member from its own angle: a statistician (numbers and baselines), a fire scientist (does it make sense on the ground), a data auditor (sources and gaps) and a wording checker (overclaiming and blame). AI reviewers given different roles agreed better with human judges [69]. It also scores every forecast against the next day's fires and reports the skill each week | Let anything with an open flag go out | Errors planted in past briefings |
| Alert agent (AI agent) | Sends each staff member the warnings for their own area and duty, at the time their agency sets, by the channel they use, with the reason and the track record, and logs whether each alert was read and what was done | Issue a public warning, or message anyone who has not signed up | Delivery time, alerts per person per day, staff ratings |
| Q&A assistant (AI agent) | Answers questions such as "Why is this area on the list?" or "How often were warnings like this right?" in English, only from the record, and cites it. It says so when the record has no answer | Answer from outside the record | Question sets written with agency staff |
| Report writer (AI agent) | Each week, month and season, writes reports for agency managers and ASEAN bodies: where the risk of fire rose and fell, how the warnings scored against the fires that followed in each country, how the alerts were used, and what the agents caught. Every figure comes from the record, each report passes the auditor panel and the person on duty before release, and the scores are published | Write a number it did not pull from the record, or release a report without a person's sign-off | Errors planted in past reports; managers' ratings |
| Person on duty: the human gateway (human) | Reviews the auditor panel's findings and every flag, then signs off, changes or stops each release, and is accountable for what goes out | Be replaced by an agent | How long flags wait, how many prove real, and how many errors get past |
| Managers and ASEAN bodies (human) | Read the reports, plan crews and budgets, and decide what to change | Hand a decision to an agent | Whether reports arrive on time and are used |

### 5.2 How a day runs

1. **Overnight**, the latest satellite passes, weather records and air-station readings arrive.
2. **The data steward** checks each input. Anything doubtful is held back and flagged.
3. **The forecast models** run for every area, one to three days ahead.
4. **The analyst** drafts each province's briefing.
5. **The auditor panel** challenges every briefing and alert, and flags its doubts.
6. **The person on duty,** the human gateway, reviews the findings and flags, then signs off the day's release, changes it, or stops it.
7. **The alert agent** sends each person the warnings for their area, at the time their agency set.
8. **All day**, the Q&A assistant answers staff questions from the record.
9. **The next day**, satellites show where fire burned. Every forecast is scored, the panel reports the skill each week, and the models are retrained each year and tested again before use.

Each week, month and season, the report writer turns the record into reports for agency managers and ASEAN bodies. The auditor panel checks each report, and the person on duty signs it off before it goes out.

In trial seasons, alerts go only to a small group of staff, marked as trials, who judge them without acting on them.

### 5.3 The human gateway: a person signs, and is accountable

Nothing the system releases reaches anyone until a person has signed it off. Each morning the person on duty reads the auditor panel's findings and every flag, then approves the day's briefings and alerts, changes them, or stops them; the weekly, monthly and season reports pass the same gate. During the first phase, the person on duty is a trained member of the project team on a published roster, with a named backup; after handover, the agency that runs the system names its own.

That person is accountable for what goes out, and the officials who act on it stay accountable for their decisions, as they are today. An AI agent is never accountable. The design follows the three parts of accountability that the UN's 2026 report on AI in early warning sets out [79]:

- **Who is responsible.** Every release carries the name of the person who signed it, and the log shows what each agent did to produce it.
- **Who can overrule.** The person on duty can stop or change any agent's output, any agency can set aside any warning, and either can switch an agent off.
- **What happens when it goes wrong.** Anyone affected can ask why a warning was or was not given, and the log answers. Errors are corrected openly and reported as incidents, as ASEAN's guide on generative AI recommends [94].

This is the human-in-the-loop approach that ASEAN's guide on AI governance and ethics asks of systems whose errors could cause serious harm: the AI recommends and people decide [95]. The guide also warns that people grow used to approving an AI's outputs and miss its occasional error, a tendency found in many studies [76]. So the person on duty sees the auditors' doubts, not only their approvals, and how many errors get past the gateway is measured (Section 6.7). No agent issues a public warning: only the agencies with that duty do, in line with the World Meteorological Organization's view that national services must remain the authoritative source of public warnings [96].

The assistant's answers are the one exception to the gateway. They go straight to the staff member who asked, marked as AI answers with their sources; the auditors check every answer afterwards, and the person on duty reviews any they flag.

### 5.4 Keeping the AI from making things up

Language models can state plausible falsehoods [72], and answering from a system's own records reduces such errors but does not remove them: legal research tools built that way were still wrong 17% to 33% of the time [75]. So no single safeguard is trusted on its own. Figure 4 shows the four safeguards that every release passes, the last of them a person.

> **Figure 4.** From draft to release: four safeguards, the last a person who is accountable.
>
> 1 Grounded draft (AI agent): written from the shared record; numbers come from queries → 2 Figure check (software): every number, date and place must match the record → 3 Auditor panel (4 AI agents): four roles challenge the draft; doubts become flags → 4 Human gateway (human, accountable): the person on duty reviews the flags, then signs off or stops the release → Released to staff and managers, with its sources and signer. A draft that fails a check goes back to be redrafted; a release the person on duty stops does not go out. Every step is logged, so each release can be traced to its sources and to the person who signed it.

1. **The AI does not make the forecast.** The tested machine-learning model does. Language models only explain, check and deliver it, because they are unreliable at numerical forecasting: given the same inputs, an AI assistant forecast fire intensity poorly where a purpose-built model came close [67].
2. **Agents write only from the record.** Each agent retrieves what it needs from the shared record and writes from that, not from memory [74]. Every number comes from a database query, and briefings, alerts and reports follow fixed formats whose figures are filled in by the queries.
3. **Software checks every figure.** Before a draft goes further, a program, not an AI, checks that every number, date and place in it matches the record, and removes any sentence without a source.
4. **The auditor panel challenges the draft.** Four agents with different roles look for errors, overclaiming and blame; in one study, AI reviewers given different roles agreed better with human judges [69]. Their doubts become flags.
5. **The human gateway signs it off** (Section 5.3).
6. **The assistant says when it does not know.** It answers only from the record, cites its sources, and is tested on questions the record cannot answer.
7. **Errors are measured, not assumed away.** How often each agent states something its sources do not support is measured before use, after every change of model and each week in live use, and published. Every error that gets through is logged, corrected and reported.

### 5.5 Other rules

- **No message names a company, a person or a province as the cause of a fire,** and smoke messages never name a source.
- **Each agency sets which alerts its staff receive, and how many,** so that staff are not flooded with alerts. In one experiment, very high false-alarm rates led to worse decisions, and stating each forecast's chance improved them [77].
- **Everything is logged.** Every input, check, message and answer can be traced and replayed.
- **The language model behind any agent can be replaced.** Agents can run on commercial or open-weight models; each task uses the cheapest model that passes its tests, agency data stay where their owners' agreements say, and every replacement is tested again before use.

Section 6.7 sets each agent's targets, and Section 10 shows when each is built and tried.

## 6. Methods

### 6.1 Where it will run in the first phase

The first phase covers two regions, each with its own forecast and its own tests.

- **Southern ASEAN:** Sumatra, Java, Borneo (Kalimantan, Sarawak, Brunei and most of Sabah), Peninsular Malaysia and Singapore, in about 2,000 squares of 0.25°. Each square is about 28 km across, roughly the size of Singapore. This is where the first version was built and tested [5], though its fire records did not yet include Brunei's. The main fire season runs from June to October.
- **Mekong region:** Viet Nam, including the U Minh peat forests and the northern mountains, with the neighbouring burning areas in Laos, Cambodia, Thailand and Myanmar whose smoke reaches it. The burning season runs from January to May. The exact area will be set in the first months.

The first phase does not cover every ASEAN country or area. Later phases could add eastern Indonesia, such as Papua and Nusa Tenggara, the rest of mainland Southeast Asia and the Philippines, if the work is supported. The satellite and weather data the system needs already cover the whole region for free [20, 97].

### 6.2 Data

Every input the forecasts need is free. The last column says how reliable each one is, and what the system does about its weak points; Section 4.2 says who holds each and on what terms, including the agency records used for checks.

| Input | What it tells the forecast | Source | How reliable it is |
| --- | --- | --- | --- |
| Satellite fire detections (VIIRS, 375 m) | Where fires are and have been | NASA FIRMS [20] | Good for fires that burn for hours. But "cloud cover, heavy smoke, or tree canopy may completely obscure a fire", each satellite passes about twice a day, and some detections are gas flares or volcanoes [20]. The first version used one satellite, Suomi NPP; two newer satellites carry the same instrument. It removed about 12% of detections: likely false alarms, such as gas flares and volcanoes, and low-confidence detections [5] |
| Weather records | Past heat, humidity, wind and rain | ERA5 [97] | Complete and consistent: it "combines model data with observations from across the world". Its grid is about 28 km, it arrives about five days late (six in our own check, Section 6.4), and early data can be revised 2 to 3 months later [97] |
| Rainfall records | How much rain fell | CHIRPS [49] | Blends satellite estimates with rain gauges; the quick release uses fewer gauges than the final one. Its makers documented a fault that set rain to zero where satellite data were missing, which affected Indonesia in particular [49]. It will be checked against rain gauges |
| Real-time weather and rainfall forecasts | The weather now and in the coming days | Free operational forecasts, such as the US weather service's, and CHIRPS-GEFS [49] | Forecasts lose accuracy with each day ahead, so the system's own accuracy is measured on them before any warning (Section 6.4) |
| Soil moisture | How dry the ground is | ERA5 [97]; satellite soil moisture and radar for the peat map | Indirect, and least certain on peat: a study on these peatlands found smaller gains than expected, "possibly due to a lower accuracy of the hydrological input data" [58]. The peat map is therefore checked against measured water levels |
| Peat depth and land cover | Where the fuel is | An open peat-depth map [87]; ESA WorldCover [88] | The peat map is modelled at 1 km and publishes no accuracy figure [87]. WorldCover's land classes are right about three times in four (overall accuracy 74% to 77%) [88] |
| Ocean patterns | El Niño and the Indian Ocean Dipole | Standard published indices | Well established. The Indian Ocean Dipole index used so far is published about three months late, so the live system must compute it from daily sea temperatures or do without it |
| Air-quality stations | Smoke at ground level, to check the smoke warnings | Singapore's NEA [89], OpenAQ [98] and national networks | Official stations, such as Singapore's, are the most reliable. Open collections mix sources and need checks: the first version found a station listed as "Jakarta" that is in West Sumatra [5], and an earlier study had to remove readings stuck at a fault value [99]. Malaysia's official readings could not be used openly |

The terms of Japan's own Himawari service say users cannot redistribute its data, so the system uses only the Himawari detections that NASA shares [21].

**Checks on every input.** Before use, false alarms are removed and counted, every join between datasets is checked for gaps, rainfall is compared with rain gauges where they can be obtained, and air stations are checked for location and fault values. Known problems with each source are published with the results.

### 6.3 The pipeline

Figure 5 shows the daily pipeline; the AI agents in it are those of Section 5.

> **Figure 5.** The daily pipeline, from satellite data to scored, delivered forecasts.
>
> 1 Collect: fire detections, weather, rain, soil and air data → 2 Check and clean (AI agent): the data steward holds bad data back and removes false fires → 3 Build warning signs: for each area and day, nearby fires, dryness, fuel → 4 Forecast: machine learning, chance of fire 1 to 3 days ahead → 5 Add peat and smoke: peat-dryness map; cities likely to get smoke → 6 Brief and audit (AI agents): the analyst drafts, the auditors challenge, flags go to a person → 7 Deliver (AI agents): the alert agent to each staff member; the Q&A assistant → 8 Score and report (AI agents): daily scores; weekly, monthly and season reports. A loop marked "retrain each year" runs from step 8 back to step 4.

1. **Collect.** Each morning, download the latest fire detections, weather, rainfall, soil moisture, ocean indices and air-quality readings.
2. **Check and clean.** The data steward checks each input and holds back anything doubtful. Likely false alarms, such as gas flares, volcanoes and offshore platforms, and low-confidence detections are removed; in the first version, this removed about 12% of all detections, the largest share being low-confidence ones [5].
3. **Build the warning signs.** For each square and day, summarise recent fires nearby, weather, soil moisture, peat, land cover, the time of year and ocean patterns.
4. **Forecast.** The trained model turns the warning signs into a chance of fire one, two and three days ahead, calibrated so that places given 10% burn about one time in ten.
5. **Add peat and smoke.** Update the peat-dryness map, and track where smoke from current and expected fires will go.
6. **Brief and audit.** The analyst drafts each province's briefing; the auditor panel challenges every briefing and alert, and anything it flags waits for the person on duty.
7. **Deliver.** The alert agent sends each staff member the warnings for their area, with two short lists: one names places where burning is likely to continue or spread; the other names quiet places most at risk of a first fire. Maps and a data link go to agencies, the Q&A assistant answers their questions, and the forecasts can also feed the ASEAN Fire Alert Tool, so that its users see a tested chance of fire alongside hotspot alerts [33].
8. **Score, report and publish.** Each day, compare the forecasts with the fires that satellites later detect and with air-quality readings, and publish the running scores. Each week, month and season, the report writer turns them into reports for agency managers and ASEAN bodies. Retrain the model each year on the newest data.

### 6.4 The fire forecast

The forecast uses a form of AI called machine learning. The method we use now is gradient-boosted trees (LightGBM): many small sets of yes-or-no rules, each built to correct the mistakes of the ones before it. It learns from millions of past days and places which warning signs come before fire. For example, it can learn that a dry peat area next to last week's fires, after a month without rain, is far riskier than the same area after heavy rain. More complex AI systems can be tested against it later, on the same tests, and the best one used. It is the only part of the system that forecasts; the AI agents of Section 5 check, explain and deliver what it says.

The first version used weather records up to the day before each forecast. In daily use, those records arrive about six days late: on 30 August 2026, for example, the newest records available were for 24 August (our measurement). The live system will therefore run on real-time weather data, and its accuracy will be measured again on that data during the trial season.

### 6.5 Peat dryness

The peat map will combine satellite soil moisture, radar and rainfall into a measure of how dry each peat area is, updated as new satellite passes arrive. It will be checked against water-level records wherever they can be obtained, such as past readings from Indonesia's sensor network and records from U Minh. We will then test whether it improves the fire forecast on peat, building on evidence that deep dryness predicts peat fires better than the standard index [57, 58].

### 6.6 Smoke outlook

The smoke outlook follows parcels of air from each fire using wind data, starting from fires burning now and fires the forecast expects. It names the cities and towns most likely to get smoke in the next one to three days, rather than drawing exact plumes, because smoke paths spread out after a day or two [5]. It does not forecast pollution levels itself; those stay with national networks and Copernicus [38].

### 6.7 How we test

Testing follows rules set before any result is seen.

- **Held-out years and areas.** Each test uses years and areas the model did not learn from (leave-one-year-out and spatially blocked testing).
- **Baselines.** Every forecast is compared with the standard fire-weather index, last week's fires, past fire patterns (how often each place burned at that time of year) and guessing.
- **Two kinds of fire, scored separately.** Fires in places that already had fire in the past week, and first fires in places that were quiet that week, whether next to a place with fire that week or with no fire nearby. Each has its own scores and its own target.
- **Measures, in plain words and in technical terms:**
    - *Ranking:* how often a place that burned is rated riskier than one that did not (area under the ROC curve, AUC; 0.5 is guessing, 1 is perfect).
    - *Honest percentages:* whether forecasts of 10% come true about one time in ten (calibration, and the Brier skill score).
    - *Hits and false alarms:* for the length of list each agency uses.
    - *Same-day ranking:* how well it ranks places against each other on a single day, which is what a daily list relies on.
- **Uncertainty.** Every score is given with its 95% range, from resampling (bootstrap).
- **The AI agents are tested like the forecasts.** Known faults and errors, including those found in the first version, are planted in past data and briefings; question sets are written with agency staff; and each agent is scored before agencies rely on it, and again whenever its language model changes.
- **Made-up statements are counted.** How often each agent states something its sources do not support is measured before use, after every change of model and each week in live use, and published.
- **Targets set in advance** (proposed; to be confirmed with partner agencies before testing):
    - The fire forecast must beat the standard fire-weather index, last week's fires and past fire patterns on ranking, with the 95% range of each difference above zero, and beat past fire patterns on honest percentages (Brier skill score above zero).
    - For first fires in quiet places, the forecast must beat past fire patterns on ranking among quiet places, with the 95% range of the difference above zero.
    - The smoke warnings must agree with air-quality stations on high-pollution days, with a rank correlation of at least 0.5. The first version reached 0.53 at Singapore over all June-to-November days [5]; it has not yet been scored on high-pollution days alone.
    - The peat map must follow measured water levels, with a rank correlation of at least 0.5.
    - The data steward must catch at least 9 in 10 faults planted in past data.
    - The auditor panel must catch more of the errors planted in past briefings than its best single member, and at least 9 in 10 in all.
    - The Q&A assistant must answer at least 9 in 10 test questions correctly and with sources, and decline the questions its records cannot answer.
    - Alerts must reach staff within an hour of each forecast run, and most staff in the trial must rate them useful.
    - Every figure in a report must match the record, checked automatically, and reports must reach managers on the agreed day.
    - No briefing, alert or report may be released with a figure that differs from the record. The software check blocks it, and any that gets past is reported as an incident.
    - In the assistant's test sets, at most 1 answer in 20 may contain a statement its sources do not support.
- **Publication.** All results are published, whether they pass or fail.

### 6.8 Openness and data governance

The method, code and forecasts will be published under an open licence, so any country's technical staff can run and check them. Data requested from agencies, such as past peat water-level records or Viet Nam's station data, will be used under written agreements and only as agreed. The system uses no personal data beyond the contact details of staff who sign up for alerts, which stay with their agency. The agents' instructions, tests and logs are published with the code, except where a log holds agency data that an agreement keeps private.

## 7. Results so far: the first version

The first version was built for about 2,000 squares in Southern ASEAN from seven years of records (2012, 2015 to 2019, and 2026 up to late August) [5]. It was tested on five of those years, each time on a year it had not learned from: 2016, 2017 and 2018 in turn, and the crisis years 2015 and 2019, which it never learned from at all. On an average day, about 4 squares in 100 had fire the next day.

The rows on new and continuing fires and on the daily list come from our further analysis of the same tests. In the table, "87 in 100" means: given one place that had fire the next day and one that did not, the forecast rated the place with fire as riskier 87 times in 100 (AUC 0.87). Guessing scores 50.

| What we checked | What we found (one day ahead unless stated) |
| --- | --- |
| Does it beat the standard fire-weather index? | Yes: 87 in 100, against 78 for the index (Copernicus's version), over 400,000 sampled square-days from three test years. The 95% range of the difference is 9 to 10 points, and in each test year the forecast led by 8 to 11 points. The index was taken on the day the forecast was made, which slightly favours the forecast (Section 12); its strongest part, the Build-Up Index, also scores 78 |
| Does it beat simpler methods? | Yes: last week's fires score 74, and past fire patterns 80 |
| Can it rank places within a single day? | Yes, a little less well: 83 in 100. This is what a daily list relies on |
| Does it work in the worst seasons? | Yes. In 2015 and 2019, the two worst seasons since 2012 by satellite fire count, which it never learned from: 91 and 90 in 100. More of their fire was continuing, which is easier to foresee |
| Does it work in areas it did not learn from? | Yes: 87 in 100. This does not yet tell us about the Mekong region |
| How far ahead does it work? | Best one day ahead; three days ahead, 85 in 100; seven days ahead, 82, barely above past fire patterns (80), and its percentages then run high: its riskiest group was given 28%, and 18% burned |
| Can its percentages be trusted? | Yes, closely. Where it said about 2%, fire followed 2% of the time; for its riskiest group of places (chances above about 11%) it said 21%, and fire followed 24% of the time (Brier skill score 0.12 against past fire patterns) |
| Where do next-day fires happen? | 59 in 100 were in places that already had fire that week; 28 were in quiet places next to one that had fire that week; 13 were new fires with no fire nearby |
| Does it predict first fires in quiet places? | Yes. Among places with no fire that week, it ranked right 83 times in 100 (past fire patterns: 76), and, ranked across the three test years at once, the riskiest tenth of those places held 47% of their next fires. Its chances there are honest too: for isolated places it said 1.0% on average, and fire followed 0.9% of the time |
| Does one short list catch first fires? | Rarely. A quiet place's chance is small, so a daily list of the riskiest 5% of places caught 41% of continuing fires but only 10% of first fires next to a burning place and 6% of isolated new fires; past fire patterns caught more of these two (12% and 10%). This is why the system will give quiet places their own list |
| How much does a daily watch list catch? | Taking the riskiest 5% of places each day caught 28% of the next day's fires; past fire patterns caught 19%, and last week's fires 24%. About 1 in 5 places on the list had fire the next day (20%), against 14% and 17% |
| And in the crisis years? | Even more of the fire was continuing (81% in 2015, 76% in 2019), and among quiet places it ranked right 84 times in 100 |
| Can its smoke tracking trace haze to its source? | No. This check failed: run forwards from fires and backwards from cities, the two agreed on the smoke's direction on 61% of smoky days, where 70% was required |
| Can it rank whole seasons by how bad they were? | In order, yes; the check as set, no. It put all seven seasons in the right order, including 2015 and 2019, which it never learned from. The check asked for both crisis years in the top tenth of seven seasons, where only one fits, so it failed. It orders better than it measures: it rated 2019 under 1% above 2012, where satellites saw 22% more fire |

**Why it works, and where it is weaker.** Its strongest clue, about two-fifths of the weight in its judgement, is fire already seen in and around each area over the past week to a year. Weather carries about a fifth; land and peat, and soil moisture, about a tenth each; ocean patterns such as El Niño about a tenth; and the time of year about a twentieth. So most of the fires its lists catch are where burning continues. It also ranks quiet places well, but their chances are small, so the system gives them their own list.

**Smoke.** Run from fires already detected, the first version's smoke tracking followed the rises and falls of smoke pollution in Singapore over 795 days with a score of 0.53 (rank correlation; 1 is a perfect match), and 0.56 at a station in West Sumatra. Palembang scored 0.44 over 112 days, below the target of 0.5, and Medan, with only 33 days of data, showed no match [5]. A separate study found that pollution estimates for cities without monitors read too low on the worst days [99], so the system will not promise pollution levels.

**Weather data.** As a test, the first version was given the weather that actually came next, which no real forecast can match. Its seven-day score rose from 82 to 86 in 100 and its three-day score from 85 to 87, with little change at one day. Real forecasts will help less than that.

## 8. What is new

The main thing this system adds is integration. Satellite fire alerts, danger ratings, peat sensors and smoke forecasts come from different agencies and services, each covering part of the work (Section 2), and staff bring them together themselves (Section 1). This system joins them end to end: every source flows into one shared record that every part works from, and one set of forecasts and warnings comes out of it. We found no fire or haze service, in the region or elsewhere, that does this, or that combines a tested fire forecast, warnings sent before fire to the staff responsible for each area, a published record of how often its warnings came true, and an assistant that answers staff questions about them. Three things set it apart: one system in place of scattered pieces, forecasts tested in the open, and an ecosystem of AI agents that checks them, explains them and brings them to the people who act.

| What this system adds | What exists today | Why it matters |
| --- | --- | --- |
| One system, end to end: every source in one shared record, and one set of forecasts and warnings from it | Satellite fire alerts [20, 21], danger ratings [22, 24, 25, 26, 42], peat sensors [29] and smoke forecasts [38], each from a different body. We found none that joins them all | Staff work from one consistent, checked picture instead of sifting separate sources |
| A chance of fire in each area, one to three days ahead, with a public record of how often it came true | Danger ratings that describe the weather; we found no national rating that publishes how often it was right [22, 28]. ECMWF's AI forecast, with no published scores for ASEAN [34, 36] | Staff can weigh a warning by its record: about 1 in 5 of the riskiest 5% of areas burned the next day, against 1 in 6 for watching last week's fires and 1 in 25 by chance (Section 7) |
| A separate watch list for first fires in quiet places | Hotspot alerts after fires are seen [33] | Among quiet places, ranked across the three test years at once, its riskiest tenth held 47% of their next fires, against 36% for past fire patterns; a daily list for them is still to be tested |
| Smoke outlooks that include fires not yet burning | Smoke forecasts driven by fires already detected [38] | Possibly earlier notice for cities downwind, tested under RQ5 |
| A satellite measure of peat dryness, checked against water levels | Weather-based peat ratings; ground sensors reported out of action [29] | Peat dryness measured from space where sensors are down, checked against the ground |
| AI agents that check every input and challenge every forecast before release | Hotspots checked by hand on the ground [40]. We found no fire or haze service in the region that describes automated checks of its data, or a review of its forecasts before release | Errors can be caught before they reach staff |
| Warnings sent to each staff member for their own area, with the reason and the track record | Public maps, ratings and bulletins; hotspot alerts by app after fires are detected [33]; danger levels by e-mail in one Vietnamese province [50] | Staff see what concerns them, before fire, without searching |
| Answers to staff questions from the system's own records, with sources | Bulletins and websites. We found no fire or haze service in the region with an assistant that answers questions about its warnings | Staff can ask "Why here?" and "How reliable is this?" and get an answer with its sources |
| Weekly, monthly and season reports that show how the warnings scored against the fires that followed | A monthly review by a provincial weather station counts days in each danger class, without checking them against fires [28] | Managers and ASEAN bodies see how well the warnings work, not only how many were issued |
| One open method that any country can run and check | Each country's own satellites, rules and danger scales | Results compare across borders |

**Why it is strong**

- **It joins what already exists, in one system.** It brings satellite fire alerts, national danger ratings, peat data and smoke forecasts into one shared record rather than rebuilding them, so that staff work from one checked picture instead of sifting separate sources.
- **It answers the call and ASEAN's plans.** It applies AI to satellite and climate data for a hazard that crosses borders, the focus of the call's second category, "AI for Space, Earth, Ocean and Climate Intelligence" [100]. It serves a target domain of ASEAN's plan for science, technology and innovation for 2026 to 2035, "environmental and disaster resilience" [101], and two pillars of the UN's Early Warnings for All initiative: forecasting, and getting warnings to the people at risk [102]. It follows the line the World Meteorological Organization set in 2025: AI should complement, not replace, existing forecasting, and national weather services must remain the authoritative source of public warnings [96, 103].
- **A person is accountable for every release.** AI agents check and draft, but a named person signs off everything that goes out, the human-in-the-loop approach that ASEAN's guide on AI asks of systems whose errors could cause serious harm [95]. No AI is ever accountable.
- **It contributes to an ASEAN framework.** ASEAN's 2023 investment framework for haze-free land management, a plan to raise funding for land use without burning, lists among the approaches it could support to "harness advancement in satellite technology and AI predictive analytics to enhance national efforts to better manage fire and minimise incidents of transboundary haze pollution" [8]. This project is designed as a contribution to that approach, and later phases could seek support under the framework.
- **It strengthens what ASEAN already runs.** The ASEAN Fire Alert Tool already reaches land managers with hotspot alerts [33]; this system can add a tested chance of fire before hotspots appear.
- **Its core is tested in Southern ASEAN before it is proposed.** On past seasons it had not learned from, the fire forecast made about 40% fewer ranking mistakes than the standard fire-weather index, taken on the day of the forecast: of every 100 pairs of place-days, one with fire and one without, it ranked 13 the wrong way round where the index ranked 22 [5]; comparing places on the same day, it ranked 17 the wrong way round. One day ahead, its percentages meant what they said: where it gave about a 2% chance, fire followed 2% of the time. A rating that says "high" cannot be checked this way.
- **It publishes its misses.** A warning only helps if people trust it, and danger ratings tend to warn too often [35]. Targets are set before testing, and results are published even when they miss: the first version's published tests show two failed checks next to its successes [5].
- **It answers part of a stated need in Viet Nam.** In April 2025, a deputy director of Viet Nam's Department of Forestry and Forest Protection pointed out, as reported by Viet Nam News, that the national forest fire alert system still relies heavily on fixed weather stations, which are often too localised to capture the varied climate of mountain areas [52]. Its forecasts cover every area, not only near stations, though squares about 28 km across cannot capture all of a mountain's variation.
- **The timing is right.** This year's fires pushed ASEAN's haze alert to its highest level [1]. Indonesia's peat sensors were reported out of action in 2024, the agency that ran them closed in 2025, and a new peat agency was announced on 24 September 2026 [29, 48]. ASEAN's haze coordination centre opened its Jakarta office in April 2026 [30]. Both new bodies are still being set up.
- **It is open, and it can grow.** The data its forecasts need are free, the forecast runs on an ordinary computer server, the agents' language-model costs are measured from the first trial, and the same method can be extended to the rest of ASEAN.

## 9. Expected outcomes and impact

**Outputs.** Daily forecasts of fire chance, peat dryness and smoke reach for two regions; an ecosystem of AI agents that checks them, briefs and alerts staff, answers their questions, and reports each week, month and season; open code, agent instructions and data; published scores for each country, season and agent; training for agency staff.

**Outcomes.** The direct result is one checked picture in place of scattered sources, and with it time and attention: one to three days of warning, with a known track record, delivered with its reasons to the person who can act on it.

| Who | What one to three days of warning lets them do |
| --- | --- |
| Duty officers in fire and disaster agencies | Start each day with the warnings for their own area and the reasons, and ask the assistant questions |
| Agency managers | Plan crews and budgets from weekly, monthly and season reports that show where risk rose, how the warnings scored and how they were used |
| Indonesia's disaster agencies (BNPB and provincial offices) | Station helicopters and water bombers where fires are likely; declare emergencies sooner |
| Indonesia's forestry ministry and its Manggala Agni fire crews | Patrol the riskiest places and position crews before fires spread |
| Indonesia's weather agency (BMKG) | Compare its fire-danger rating with our forecast every day |
| Indonesia's new peat agency (BPGMN) | Patrol the driest peat when fire is likely, and use the peat map to choose where to re-wet first |
| ASEAN's regional weather centre (ASMC) and Malaysia's weather service | Sharpen regional haze alerts and the regional fire-danger rating |
| ASEAN's haze coordination centre (ACC THPC) | Add a tested forecast to the regional picture its founding agreement asks it to build from national data [104] |
| Schools and health services in Indonesia, Malaysia and Singapore | Prepare closures, masks and clinics before the smoke arrives |
| Viet Nam's forest protection department and provincial offices | Warn of danger between weather stations, protect U Minh's peat, and warn Hanoi of incoming smoke |
| Users of the ASEAN Fire Alert Tool, such as land managers | See a tested chance of fire before hotspots appear, beside the hotspot alerts and danger-rating notices they get now |

**This year shows what early warning could change.** By 10 August 2026, Indonesia had about 43 helicopters on fire duty [105], and in September Sarawak closed 647 schools when the air turned unhealthy [2]. A forecast one to three days ahead helps decide where those helicopters wait, and gives schools time to prepare.

**What is at stake beyond Indonesia**

- **Viet Nam has fires of its own.** In 2002, fire destroyed about 3,000 hectares of U Minh Thượng's forest, and the peat kept smouldering underground after the surface fire was out [106]. In early 2025, Viet Nam's north had 129 forest fires [52].
- **The Mekong region has its own burning season,** from January to May. About 70% of Chiang Mai's fine-particle pollution in April comes from burning [107]. Three studies put burning at 10 to 20% of Hanoi's fine-particle pollution over a year or a burning season [108, 109, 110].
- **Ending fire would save lives across the region.** One study estimates that ending vegetation fires across Southeast Asia and south-eastern China would prevent about 59,000 early deaths a year [111].

**How impact will be measured.** We found no study that measures how many lives or dollars a fire warning saves in this region, so we do not claim a number. We will measure:

- **Hits and misses:** how often warnings came true, and how many fires they missed, in each country.
- **Warning time:** how many days ahead of a detected fire the warning came.
- **Trust:** whether places given a 10% chance had fire about one time in ten.
- **Use:** how many agencies received the daily forecasts during the trial seasons, and what staff say they would have done with them, such as moving crews.
- **Time to action:** how long after an alert staff read it, and what they would have done next.
- **Answers:** the share of the assistant's answers that staff rated correct and useful.
- **Errors caught:** how many problems the data steward, the software check, the auditors and the human gateway stopped before release, and how many reached staff.

## 10. Work plan

Nothing goes live untested (Figure 6). The first phase lasts one year, from April 2027 to March 2028, and builds and trials the system. The fire forecast runs a full trial season in Southern ASEAN, from June to October 2027, checked every day against the fires that followed but not sent out as warnings. In the Mekong region it is built from July to December 2027 and trialled from January 2028. The AI agents are built from April 2027: the data steward and the auditor panel first, so that they check the first trial, then the analyst, the alert agent, the assistant and the report writer by January 2028, in time for the Mekong trial. The peat map and the smoke warnings are tested on past seasons and records, and send out warnings only after they also pass a trial season. At a checkpoint in March 2028, the system, each agent included, must meet the targets set at the start. Where it does, live use can start with the next fire season, from June 2028 in Southern ASEAN and from January 2029 in the Mekong region, in a second phase if supported. Where it does not, live use does not start, and the result is published.

> **Figure 6.** Work plan for the first phase, April 2027 to March 2028.
>
> Set-up and targets: Apr–May 2027 · Build AI agents: Apr 2027–Jan 2028 · Southern ASEAN, trial season: Jun–Oct 2027 · Build: Mekong fire forecast: Jul–Dec 2027 · Build and test: peat, smoke: Jul 2027–Feb 2028 · Mekong region, trial: Jan–Mar 2028 · Checkpoint, go or stop: Mar 2028 · Handover and final report: Feb–Mar 2028.

From the first month, ASEAN's regional weather centre, its haze coordination centre, Indonesia's weather agency, the new peat agency and Viet Nam's provincial forest protection offices will be invited to test and review the results.

The first phase ends in March 2028, before the Mekong region's April and May peak, so it covers only the start of the Mekong trial; the trial should continue to May, and that result will be published too. After the first phase, the aim is for a partner agency to run the daily system, whose forecast runs on an ordinary server, and to extend it to more of the region if supported.

## 11. Risks

| Risk | What we do about it |
| --- | --- |
| It works less well in the Mekong region | Its own forecast and targets, a trial from January 2028 that should run through the April and May peak, and results published even if they disappoint |
| Most fires are lit by people, so weather explains only part of them | Forecast where conditions make fire likely; never claim to predict a decision to burn |
| Weather records arrive about six days late | Run on real-time weather data, and measure accuracy again on it before any warning |
| Agencies do not use it | Work with them from the first month, deliver into their own systems, and run a trial season before live use |
| Agencies cannot share their records | The forecasts run on free public data alone, as the first version did; checks that need agency records, such as the peat map against water levels, are reported as not done (Section 4.4) |
| Peat sensors stay out of action | Use satellite estimates, and check them against any past sensor records we can obtain |
| Each test of the first version learned from only three seasons | Extend its records to fifteen years (2012 to 2026) in the first months |
| Older NASA satellites (MODIS) are being retired in 2026 and 2027 [112] | Little effect: the first version uses only VIIRS data, from the Suomi NPP satellite, and two newer satellites carry the same instrument |
| An AI agent states something false | Four safeguards before release: drafts from the record only, a software check of every figure, the auditor panel and the human gateway (Section 5.4). The assistant cites its sources and says when the record has no answer, and the rate of unsupported statements is measured and published [72, 75] |
| Staff trust the agents too much, or tire of alerts | Agents advise and people decide; each agency sets which alerts its staff receive and how many; how often alerts are read and found useful is measured [76, 77] |
| A language model changes, becomes unavailable or costs more | Any agent's model can be replaced, and every replacement is tested again before use; costs are measured from the first trial, and each task uses the cheapest model that passes its tests |
| Agency data must not leave the country | Agents can run on open-weight models on servers in the region, and agency data stay where their owners' agreements say |

## 12. Limitations and ethics (disclaimer)

What this system will not do, and the limits of the evidence:

- **It cannot predict a decision to start a fire.** Most fires here are lit by people [6, 7]. The system shows where conditions make fire likely; it cannot know who will strike a match.
- **First fires are harder to catch.** It ranks quiet places well (83 in 100), but a first fire in a quiet place is rare, so a short list of the riskiest places catches few of them: a daily list of the riskiest 5% caught 6% of isolated new fires, fewer than past fire patterns did (10%). Quiet places therefore get their own list.
- **It does not say who is to blame.** It must not be used to accuse a company, a province or a person. The first version's published tests also include an experiment that traces smoke back to provinces. That experiment failed its own check, is not part of this proposal, and must not be read as naming a source [5].
- **Its smoke tracking is limited.** It failed one of its own consistency checks, and that weakness limits the smoke warnings as well as tracing smoke to its source.
- **It is not a season-ahead forecast.** Whether a bad season can be flagged weeks ahead is a research question here, not a product.
- **Results so far come from one region and five test years** (Sumatra, Java, Borneo and Peninsular Malaysia, 2015 to 2019). Results in the Mekong region may be weaker.
- **The comparison with the fire-weather index gave the forecast a small advantage.** Past forecasts of the index are not freely available, so it was compared with the index for the day the forecast was made. For next-day warnings this makes little difference; for warnings several days ahead, it favours our forecast more.
- **Many warnings will not be followed by fire.** On a daily list of the riskiest 5% of places, about 4 in 5 had no fire the next day. Even among the 1% of place-days rated riskiest across the test years, about half had none, and most fires happened outside that 1%.
- **It only knows the fires that satellites see.** Fires under cloud or thick smoke, and smouldering peat, are partly missed, both in what it learns from and in what it is checked against.
- **Its land cover comes from a 2021 map.** For the earlier test years, the map may already show the scars of the fires being forecast, which could flatter those scores.
- **It is not running yet.** The first version was tested on past seasons, using weather records that arrive too late for daily use.
- **The AI agents can be wrong.** They check, draft and deliver; a person signs off every release and is accountable for it, and no agent issues a public warning. How often the agents err is measured and published (Section 6.7).
- **The agents depend on language models made by others,** whose behaviour can change when a model is updated. Every change is tested again on the same planted errors and question sets before use.
- **The assistant answers in English only, for now.** Language models answer the same question less consistently in some languages than in others [113], so Bahasa Indonesia, Vietnamese or any other language would need its own tests before use.
- **Cost and death figures are other researchers' estimates.** They vary widely, so ranges are given. We found no published estimates for 2023 or 2026, and this year's figures are provisional.

This is a draft for discussion; the exact dates are still to be agreed.

## 13. Questions and answers

Short answers to the questions reviewers are most likely to ask, with pointers to the sections above.

**About the forecast**

### How accurate is it?

On past seasons it had not learned from, one day ahead unless stated:

- **About 1 in 5 of its warnings came true.** Of the places it rated among the riskiest 5% each day, 20% had fire the next day (18% three days ahead). A random pick would be right about 1 time in 25, watching last week's fires about 1 time in 6, and past fire patterns about 1 time in 7.
- **It caught about 1 fire in 4.** Those places held 28% of the next day's fires; most fires happened elsewhere.
- **Its percentages held.** Where it said 2%, fire followed 2% of the time; where it said about 21%, fire followed 24% of the time.

A plain "percent correct" would mislead: on an average day about 96 places in 100 have no fire, so a forecast that always said "no fire" would be 96% correct and useless. The "87 in 100" in Section 7 is a ranking score, not a percent correct. All these figures come from past seasons in Southern ASEAN; accuracy on live data is measured in the trial season (Section 10).

### Does it predict where people will start fires?

No. Most fires here are lit by people, and no forecast can know who will strike a match. It gives the chance that satellites will detect fire in each area in the next one to three days, from recent fires nearby, the weather, the peat and the time of year (Sections 6.4 and 12).

### What does the AI add to simply watching last week's fires?

Some, and the proposal reports how much. Most next-day fires, 59 in 100, are where fire is already burning, so last week's fires are a strong clue, and the forecast uses them. On the daily list it caught 28% of the next day's fires, against 24% for last week's fires (Section 7). Its clearer gain is in ranking quiet places, where a square's own fires last week say nothing, though fires in the squares around it do, and the forecast uses them: among places with no fire that week, ranked across the three test years at once, its riskiest tenth held 47% of their next fires, against 36% for past fire patterns.

### Can it warn of a first fire in a place that has been quiet?

Partly. It ranks quiet places well, 83 times in 100 against 76 for past fire patterns, but a first fire in a quiet place is rare, so a short list catches few of them (Section 7). Quiet places therefore get their own watch list, with their own scores and targets (Sections 6.3 and 6.7), and forecasting first fires better is one of the project's research questions (RQ2).

### Each area is about 28 km across. Can a crew act on that?

Not on its own. A listed area tells an agency where to look, not where to stand. The areas match the grid of the weather data the forecast uses, about 28 km (Section 6.2). Within a listed area, crews can narrow the search with the satellite's own 375 m fire detections and their own land maps.

### What happens when cloud or smoke hides the fires?

The satellites miss them, and so does the forecast: it only knows the fires that satellites see, both in what it learns from and in what it is checked against (Section 12). The data steward flags areas hidden by cloud or smoke, so that staff know a quiet map may not mean a quiet day.

### Will it work in the Mekong region?

That is not yet known: all results so far come from Southern ASEAN. Fires there are mostly farm and forest burning, often small and brief, which satellites miss more often [54]. The Mekong region therefore gets its own forecast, its own targets, and a trial from January 2028 that the first phase covers to March and that should continue through the April and May peak. If the forecast misses its targets, live use there does not start, and the result is published (Sections 6.1 and 10).

### How will it run every day, when weather records arrive about six days late?

The first version was tested on weather records that arrive too late for daily use. The live system will run on real-time weather data and forecasts, and its accuracy will be measured again on them through a full trial season before any agency relies on it (Sections 6.4 and 10). One ocean index used so far, the Indian Ocean Dipole, is published about three months late, so the live system must compute it from daily sea temperatures or do without it.

### Why gradient-boosted trees, rather than a more advanced AI?

They are a well-tested choice for data laid out as tables of warning signs, like these, and they run quickly on an ordinary server. The proposal does not depend on them: more complex AI systems can be tested against them on the same held-out years, and the one that scores best is used (Section 6.4). The AI agents use large language models, but they check, explain and deliver the forecast; they do not make it.

### Is this the first AI system for fire warning?

No, and the proposal does not claim to be. ECMWF already runs a global machine-learning forecast of fire [34], Indonesia and Viet Nam already use AI to detect fires [41, 47], and a UN report describes a multi-agent AI system for flood warning [79]. What we found nowhere is the combination: a tested fire forecast, warnings sent before fire to the right staff, a published record of how often they came true, and agents that check and explain them behind a human gateway (Section 8).

### How is it different from ECMWF's global Probability of Fire?

ECMWF's forecast is distributed to Europe's Copernicus service and ECMWF's member countries; we found no ASEAN agency using it and no published scores for ASEAN (Section 2). This system will be tested on ASEAN's own fire seasons, scored for each country, and open to every ASEAN agency. Where ECMWF's forecasts can be obtained, the two will be compared and the result published. It also adds AI agents that check each forecast, bring it to the right staff and answer their questions.

**About the AI agents and the human gateway**

### Why use AI agents at all?

Because the work around a forecast does not scale by hand. On 3 October 2026, Indonesia counted 20,928 hotspots at all confidence levels in a single day, 1,278 of them at high confidence [4]; the forecast covers about 2,000 areas, each morning brings new data from several sources, and each province needs its own briefing. The agents check, draft and deliver, so that staff spend their time on decisions. Whether they really help is one of the project's research questions, tested before agencies rely on them (RQ7).

### What do the AI agents do, and who is in charge?

They do the work around the forecast that now falls on staff: the data steward checks each input, the analyst drafts the briefings, the auditor panel challenges every draft, the alert agent brings each warning to the right person, the assistant answers questions, and the report writer reports each week, month and season (Section 5). People are in charge: no briefing, alert or report goes out until the person on duty signs it off at the human gateway (the assistant's answers, marked as AI answers, are checked afterwards), agency staff make every decision, and no agent issues a public warning.

### Who is accountable when a warning is wrong?

People, never the AI. The person on duty who signed a release is accountable for what it said, and the official who acted on it is accountable for that decision, as today. Every release carries its signer's name and its sources, so anyone can ask why a warning was or was not given, and errors are corrected openly and reported as incidents (Section 5.3).

### Is the human gateway a bottleneck?

It should not be. The person on duty signs one daily release for each region, at a time each agency sets, and the weekly, monthly and season reports, not every message. The auditors put their doubts first, so the person on duty reads what needs judgement. If nobody signs, nothing goes out, and agencies are told that no forecast was issued that day; their own danger ratings and procedures carry on as before.

### How do you stop the AI from making things up?

No single safeguard is trusted on its own. The forecast comes from the tested model, not a language model; the agents write only from the system's records, with every number pulled by a query; software checks every figure against the records; the auditor panel challenges every draft; and a person signs off every release (Section 5.4, Figure 4). The assistant says when the records have no answer. How often each agent states something unsupported is measured before use and every week in live use, and published (Section 6.7).

### Which language model will the agents use?

None is fixed. The agents can run on commercial or open-weight models; each task uses the cheapest model that passes its tests, and every change of model is tested again on the same planted errors and question sets before use. Where an agency's data must stay in the country, the agents run on open-weight models on servers in the region (Sections 5.5 and 11).

### Why does the assistant answer only in English?

Because English is the language it will be tested in during the first phase. Language models answer the same question less consistently in some languages than in others [113], so Bahasa Indonesia, Vietnamese or any other language would need its own tests before use (Section 12).

### What will the weekly and monthly reports contain?

Where the risk of fire rose and fell, how the warnings scored against the fires that followed in each country, how the alerts were used, and what the agents and the human gateway caught. Every figure comes from the record, the auditor panel checks each report, and the person on duty signs it off (Section 5.1).

### How will you know the agents help?

By testing them like the forecasts. Known errors are planted in past data and briefings to count how many the agents catch, alone and as a panel; the assistant is scored on question sets written with agency staff; and the trial seasons measure how quickly staff read alerts and what they would have done (RQ7, Section 6.7). An agent that misses its targets is not used.

**About use and governance**

### Who decides whether to warn the public?

The agencies that already have that duty: each country's fire, disaster and weather agencies and, for haze that crosses borders, ASEAN's regional weather centre [104]. The system gives them forecasts with their track record (Section 6.3); it does not issue public warnings itself.

### Could it be used to blame a country, company or community?

It must not be. It shows where fire is likely, not who lit it, and it does not trace smoke to its source: the first version's attempt to do so failed its own check and is not part of this proposal (Section 12). The smoke outlook names the cities likely to get smoke, not where the smoke came from.

### Does it replace national danger ratings or the ASEAN Fire Alert Tool?

No. National ratings and alerts stay as they are. The system adds a tested chance of fire with its track record, which agencies can read beside their own ratings, and its forecasts can feed the ASEAN Fire Alert Tool, so that its users see a tested chance of fire alongside hotspot alerts (Sections 6.3 and 8).

### What data does it use, and does it use personal data?

All its inputs are free public data: satellite fire detections, weather, rainfall, soil moisture, peat and land maps, ocean indices and air-quality readings (Section 6.2). Data requested from agencies are used under written agreements and only as agreed. The only personal data are the contact details of staff who sign up for alerts, which stay with their agency (Section 6.8).

### What if the agencies do not share their data?

Then the project does less, but the forecasts still run. Every input of the fire forecast is free public data, and the first version ran on it alone. What the agencies add are water levels in peat, station and ground records, and the staff who use the warnings. Without water levels, the peat map is published as untested against the ground; without a region's agencies, there is no trial with staff there, and live use does not start there after the checkpoint in March 2028 (Section 4.4).

### What will be running by the end of the first phase?

A tested system, not yet a live service. By March 2028, the fire forecast, the data steward and the auditor panel will have run through a full trial season in Southern ASEAN, and the fire forecast and all the agents through the first three months of the Mekong season, with every result published; the peat map and the smoke warnings will have been tested on past seasons and records. Where the checkpoint in March 2028 is passed, live use starts with the next fire season, from June 2028 in Southern ASEAN and from January 2029 in the Mekong region, in a second phase if supported (Section 10).

### What happens if it misses its targets?

Live use does not start in that region, and the result is published, as the first version's two failed checks were (Sections 6.7, 7 and 10). The targets are proposed in advance and confirmed with partner agencies before testing begins.

## References

1. ASEAN Specialised Meteorological Centre. (2026, 26 August). Alert20260826: Activation of Alert Level 3 for the Southern ASEAN Region. https://asmc.asean.org/alert20260826-activation-of-alert-level-3-for-the-southern-asean-region
2. Media Selangor. (2026, 4 September). Report on the closure of 647 schools in Sarawak because of haze. https://mediaselangor.com/en/2026/09/394028
3. Antara. (2026, 10 September). Kemenkes catat 113 ribu kasus ISPA akibat karhutla di tujuh provinsi [Health ministry records 113,000 respiratory infections from forest and land fires in seven provinces]. https://www.antaranews.com/berita/5735276/kemenkes-catat-113-ribu-kasus-ispa-akibat-karhutla-di-tujuh-provinsi
4. Databoks. (2026, 3 October). Kemenhut: jumlah titik panas di Indonesia capai 20.928 dalam 24 jam terakhir [Forestry ministry: 20,928 hotspots in Indonesia in the last 24 hours]. https://databoks.katadata.co.id/demografi/statistik/a26f6372b84dd55/kemenhut-jumlah-titik-panas-di-indonesia-capai-20928-dalam-24-jam-terakhir-sabtu-3-oktober-2026
5. openstudy.id. (2026). Fire & Haze Early Warning: published tests of a fire-risk forecast for Sumatra, Java, Borneo and Peninsular Malaysia. https://openstudy.id/haze/
6. World Bank. (2016). The cost of fire: An economic analysis of Indonesia's 2015 fire crisis (Indonesia Sustainable Landscapes Knowledge Note No. 1). https://documents1.worldbank.org/curated/en/776101467990969768/pdf/103668-BRI-Cost-of-Fires-Knowledge-Note-PUBLIC-ADD-NEW-SERIES-Indonesia-Sustainable-Landscapes-Knowledge-Note.pdf
7. Di Giuseppe, F., Vitolo, C., Krzeminski, B., Barnard, C., Maciel, P., & San-Miguel, J. (2020). Fire Weather Index: the skill provided by the European Centre for Medium-Range Weather Forecasts ensemble prediction system. Natural Hazards and Earth System Sciences, 20(8), 2365–2378. https://doi.org/10.5194/nhess-20-2365-2020
8. Global Environment Centre for the ASEAN Secretariat. (2023). ASEAN Investment Framework for Haze-free Sustainable Land Management: Factsheet (version 20 September 2023). https://hazeportal.asean.org/wp-content/uploads/2023/10/2023_mahfsa_factsheet_final_endorsed.pdf
9. World Bank. (2019). Indonesia Economic Quarterly, December 2019: Investing in people. https://documents.worldbank.org/curated/en/622281575920970133/pdf/Indonesia-Economic-Quarterly-Investing-in-People.pdf
10. Kiely, L., Spracklen, D. V., Arnold, S. R., Papargyropoulou, E., Conibear, L., Wiedinmyer, C., Knote, C., & Adrianto, H. A. (2021). Assessing costs of Indonesian fires and the benefits of restoring peatland. Nature Communications, 12(1). https://doi.org/10.1038/s41467-021-27353-x
11. Quah, E., Chia, W.-M., & Tan, T.-S. (2021). Economic impact of 2015 transboundary haze on Singapore. Journal of Asian Economics, 75, 101329. https://doi.org/10.1016/j.asieco.2021.101329
12. Crippa, P., Castruccio, S., Archer-Nicholls, S., Lebron, G. B., Kuwata, M., Thota, A., Sumin, S., Butt, E., Wiedinmyer, C., & Spracklen, D. V. (2016). Population exposure to hazardous air quality due to the 2015 fires in Equatorial Asia. Scientific Reports, 6(1). https://doi.org/10.1038/srep37074
13. Koplitz, S. N., Mickley, L. J., Marlier, M. E., Buonocore, J. J., Kim, P. S., Liu, T., Sulprizio, M. P., DeFries, R. S., Jacob, D. J., Schwartz, J., Pongsiri, M., & Myers, S. S. (2016). Public health impacts of the severe haze in Equatorial Asia in September–October 2015: demonstration of a new framework for informing fire management strategies to reduce downwind smoke exposure. Environmental Research Letters, 11(9), 094023. https://doi.org/10.1088/1748-9326/11/9/094023
14. Marlier, M. E., Liu, T., Yu, K., Buonocore, J. J., Koplitz, S. N., DeFries, R. S., Mickley, L. J., Jacob, D. J., Schwartz, J., Wardhana, B. S., & Myers, S. S. (2019). Fires, Smoke Exposure, and Public Health: An Integrative Framework to Maximize Health Benefits From Peatland Restoration. GeoHealth, 3(7), 178–189. https://doi.org/10.1029/2019gh000191
15. Jayachandran, S. (2009). Air Quality and Early-Life Mortality. Journal of Human Resources, 44(4), 916–954. https://doi.org/10.3368/jhr.44.4.916
16. Huijnen, V., Wooster, M. J., Kaiser, J. W., Gaveau, D. L. A., Flemming, J., Parrington, M., Inness, A., Murdiyarso, D., Main, B., & van Weele, M. (2016). Fire carbon emissions over maritime southeast Asia in 2015 largest since 1997. Scientific Reports, 6(1). https://doi.org/10.1038/srep26886
17. Global Carbon Budget 2025, via Our World in Data. (2025). CO2 and greenhouse gas emissions dataset. https://github.com/owid/co2-data
18. NOAA Climate Prediction Center. (2026, 10 September). ENSO diagnostic discussion. https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml
19. Philstar. (2026, 1 September). QC suspends classes due to haze-induced poor air quality. https://www.philstar.com/nation/2026/09/01/2553266/qc-suspends-classes-due-haze-induced-poor-air-quality
20. NASA. (n.d.). Fire Information for Resource Management System (FIRMS), and its frequently asked questions. https://www.earthdata.nasa.gov/data/tools/firms; https://www.earthdata.nasa.gov/data/tools/firms/faq
21. JAXA Earth Observation Research Center. (n.d.). P-Tree System: Terms of use. https://www.eorc.jaxa.jp/ptree/terms.html
22. BMKG. (n.d.). SPARTAN fire danger rating: description of the danger classes. https://spartan.bmkg.go.id/StaticData
23. Ministry of Natural Resources, Environment and Climate Change, Malaysia. (2023, August 30). Kenyataan media: Langkah-langkah pencegahan pembakaran terbuka dan jerebu merentas sempadan [Media statement: Measures to prevent open burning and transboundary haze]. https://www.nres.gov.my/ms-my/pustakamedia/KenyataanMedia/KENYATAAN%20MEDIA%20-%20LANGKAH-LANGKAH%20PENCEGAHAN%20PEMBAKARAN%20TERBUKA%20DAN%20JEREBU%20MERENTAS%20SEMPADAN.pdf
24. Tanpipat, V., et al. (2023). Development of the FR-MeK fire danger rating system for Thailand and the Lower Mekong [book chapter abstract]. NASA Goddard Institute for Space Studies. https://www.giss.nasa.gov/pubs/abs/ta01200v.html
25. Sub-Department of Forest Protection, Region I, Viet Nam. (2026). Weekly forest fire danger forecast, 12 to 18 May 2026. https://www.kiemlamvung1.org.vn/data/uploads/other/1778567134_du-bao-tu-12-den-18.-5.-2026---nvtrang-12052026103813--12052026110054-signed.pdf
26. ORIENT. (2023). DENR Fire Danger Rating System (Philippines). https://orient.com.ph/index.php/updates/current-event/denr-fdrs
27. BMKG. (n.d.). Peringatan karhutla [Forest and land fire warnings]. https://www.bmkg.go.id/cuaca/karhutla
28. BMKG South Sumatra Climatology Station. (2025). Evaluasi tingkat bahaya kebakaran bulan Juli 2025 [Evaluation of fire danger levels, July 2025]. https://staklim-sumsel.bmkg.go.id/evaluasi-tingkat-bahaya-kebakaran-bulan-juli-2025/
29. Jubi. (2024, 27 July). Imbas peretasan PDN, Sipalaga lumpuh total [After the national data centre hack, SIPALAGA is fully down]. https://jubi.id/nusa/2024/imbas-peretasan-psn-sipalaga-lumpuh-total/
30. GAPKI. (2026, 27 April). RI sets up ASEAN center for transboundary haze control. https://gapki.id/en/news/2026/04/27/ri-sets-up-asean-center-for-transboundary-haze-control/
31. ASEAN Secretariat. (2025). ASEAN Socio-Cultural Community trend report No. 10 (2025): Changing disaster risk landscape due to climate change in ASEAN. https://asean.org/wp-content/uploads/2025/04/20240324_Trend-Report_DM-10-2025.pdf
32. ASEAN Specialised Meteorological Centre. (n.d.). Daily haze and hotspot maps. https://asmc.asean.org/asmc-haze-hotspot-daily-new/
33. ASEAN Secretariat and IFAD, MAHFSA Programme. (n.d.). ASEAN Fire Alert: about the tool. https://aseanfirealert.org/about/
34. McNorton, J. R., Di Giuseppe, F., Pinnington, E., Chantry, M., & Barnard, C. (2024). A Global Probability‐Of‐Fire (PoF) Forecast. Geophysical Research Letters, 51(12). https://doi.org/10.1029/2023gl107929
35. Di Giuseppe, F., McNorton, J., Lombardi, A., & Wetterhall, F. (2025). Global data-driven prediction of fire activity. Nature Communications, 16(1). https://doi.org/10.1038/s41467-025-58097-7
36. ECMWF. (2025, 1 April). Scientists present new ML tool for improved fire prediction. https://www.ecmwf.int/en/about/media-centre/news/2025/scientists-present-new-ml-tool-improved-fire-prediction
37. ECMWF. (n.d.). CEMS-Fire user guide. https://confluence.ecmwf.int/spaces/CEMS/pages/340760643/User+Guide
38. Copernicus Atmosphere Monitoring Service. (n.d.). Global fire monitoring. https://atmosphere.copernicus.eu/global-fire-monitoring
39. Ministry of Forestry, Indonesia. (n.d.). SiPongi+ forest and land fire monitoring. https://sipongi.gakkum.kehutanan.go.id/
40. Kementerian Kehutanan. (2026, 7 September). Cek informasi terbaru karhutla Kemenhut di sini! [The forestry ministry's latest forest and land fire information]. https://www.kehutanan.go.id/news/cek-informasi-terbaru-karhutla-kemenhut-di-sini
41. detikNews. (2026, 25 September). Cegah karhutla, BRIN bakal perbarui teknologi AI untuk deteksi dini hotspot [To prevent forest fires, BRIN will update its AI for early hotspot detection]. https://news.detik.com/berita/d-8678204/cegah-karhutla-brin-bakal-perbarui-teknologi-ai-untuk-deteksi-dini-hotspot
42. Malaysian Meteorological Department. (n.d.). Fire Danger Rating System (FDRS) Malaysia. https://www.met.gov.my/en/iklim/fdrs-malaysia/
43. GISTDA. (2026, 27 February). News release on GISTDA's fire monitoring system. https://www.gistda.or.th/news_view.php?n_id=9106&lang=EN
44. GISTDA. (2024). News release on weekly fire-risk area forecasts. https://www.gistda.or.th/news_view.php?n_id=7495&lang=EN
45. Forest Protection Department, Viet Nam. (n.d.). FireWatch Việt Nam: fire data. http://www.kiemlam.org.vn/firewatchvn/Gioithieudulieuchay.aspx
46. The Star. (2026, 31 August). Ecowatch: Using AI to spot fire risk. https://www.thestar.com.my/news/environment/2026/08/31/ecowatch-a-smarter-way-to-spot-fire-risk
47. VTV. (2026, 24 April). Lai Châu dựng "lá chắn số" giữ rừng xanh [Lai Châu builds a "digital shield" to protect its forests]. https://vtv.vn/lai-chau-dung-la-chan-so-giu-rung-xanh-100260423120444089.htm
48. Kompas. (2026, 25 September). Apa beda Badan Pengelola Gambut dan Mangrove dengan BRGM yang sudah bubar [How the new peat and mangrove agency differs from the dissolved BRGM]. https://nasional.kompas.com/read/2026/09/25/18235361/apa-beda-badan-pengelola-gambut-dan-mangrove-dengan-brgm-yang-sudah-bubar
49. Climate Hazards Center, UC Santa Barbara. (2026). CHIRPS rainfall records, CHIRPS-GEFS v3 rainfall forecasts, and the CHIRPS-2.0 README on known issues. https://data.chc.ucsb.edu/products/CHIRPS-GEFS/v3/; https://data.chc.ucsb.edu/products/CHIRPS-2.0/README-CHIRPS.txt
50. Viện Sinh thái rừng và Môi trường. (n.d.). Hệ thống giám sát rừng Gia Lai [Gia Lai forest monitoring system]. https://giamsatrunggialai.ifee.edu.vn/GioiThieu
51. Badan Nasional Penanggulangan Bencana. (2024, 7 May). Masyarakat Indonesia praktikkan kesiapsiagaan melalui chatbot AI [Indonesians practise disaster preparedness through an AI chatbot]. https://bnpb.go.id/berita/masyarakat-indonesia-praktikkan-kesiapsiagaan-melalui-chatbot-ai
52. Viet Nam News. (2025, 21 April). Northern region sees sharp rise in forest fires in early 2025. https://vietnamnews.vn/environment/1716190/northern-region-sees-sharp-rise-in-forest-fires-in-early-2025.html
53. Công an Nhân dân. (2016, 13 June). Cháy lớp than bùn ở rừng U Minh Hạ [Peat layer burning in U Minh Hạ forest]. https://cand.vn/doi-song/Chay-lop-than-bun-o-rung-U-Minh-Ha-i393531/
54. Lasko, K., Vadrevu, K. P., Tran, V. T., Ellicott, E., Nguyen, T. T. N., Bui, H. Q., & Justice, C. (2017). Satellites may underestimate rice residue and associated burning emissions in Vietnam. Environmental Research Letters, 12(8), 085006. https://doi.org/10.1088/1748-9326/aa751d
55. Viet Nam News. (2024, 20 February). Forest fire happens in Hoàng Liên National Park. https://vietnamnews.vn/society/1650676/forest-fire-happens-in-hoang-lien-national-park.html
56. Nikonovas, T., Spessa, A., Doerr, S. H., Clay, G. D., & Mezbahuddin, S. (2022). ProbFire: a probabilistic fire early warning system for Indonesia. Natural Hazards and Earth System Sciences, 22(2), 303–322. https://doi.org/10.5194/nhess-22-303-2022
57. Mezbahuddin, S., Nikonovas, T., Spessa, A., Grant, R. F., Imron, M. A., Doerr, S. H., & Clay, G. D. (2023). Accuracy of tropical peat and non-peat fire forecasts enhanced by simulating hydrology. Scientific Reports, 13(1). https://doi.org/10.1038/s41598-022-27075-0
58. Mortelmans, J., Apers, S., De Lannoy, G. J. M., Veraverbeke, S., Field, R. D., Andela, N., Page, S. E., & Bechtold, M. (2025). Using hydrological modelling to improve the Fire Weather Index system over tropical peatlands of peninsular Malaysia, Sumatra and Borneo. International Journal of Wildland Fire, 34(2). https://doi.org/10.1071/wf24057
59. Yang, S., Lupascu, M., & Meel, K. S. (2021). Predicting Forest Fire Using Remote Sensing Data And Machine Learning. Proceedings of the AAAI Conference on Artificial Intelligence, 35(17), 14983–14990. https://doi.org/10.1609/aaai.v35i17.17758
60. Eaturu, A., & Vadrevu, K. P. (2025). Evaluation of machine learning and deep learning algorithms for fire prediction in Southeast Asia. Scientific Reports, 15(1). https://doi.org/10.1038/s41598-025-00628-9
61. Shmuel, A., Lazebnik, T., Heifetz, E., Glickman, O., & Price, C. (2025). Fire weather indices tailored to regional patterns outperform global models. Npj Natural Hazards, 2(1). https://doi.org/10.1038/s44304-025-00126-y
62. Alvi, S., Epicoco, I., & Saura, J. M. C. (2026). Operational evaluation of data-driven forest fire forecasting models (Version 2). arXiv. https://doi.org/10.48550/ARXIV.2603.25469
63. Spessa, A. C., Field, R. D., Pappenberger, F., Langner, A., Englhart, S., Weber, U., Stockdale, T., Siegert, F., Kaiser, J. W., & Moore, J. (2015). Seasonal forecasting of fire over Kalimantan, Indonesia. Natural Hazards and Earth System Sciences, 15(3), 429–442. https://doi.org/10.5194/nhess-15-429-2015
64. Di Giuseppe, F., Vitolo, C., Barnard, C., Libertá, G., Maciel, P., San-Miguel-Ayanz, J., Villaume, S., & Wetterhall, F. (2024). Global seasonal prediction of fire danger. Scientific Data, 11(1). https://doi.org/10.1038/s41597-024-02948-3
65. Lam, T., Catto, J. L., Kay, G., Dunstone, N., Barciela, R., & Harper, A. B. (2026). Major fires in Indonesian Borneo are possible under all ENSO phases. Npj Natural Hazards, 3(1). https://doi.org/10.1038/s44304-026-00209-4
66. Xie, Y., Jiang, B., Mallick, T., Bergerson, J., Hutchison, J. K., Verner, D. R., Branham, J., Alexander, M. R., Ross, R. B., Feng, Y., Levy, L.-A., Su, W. J., & Taylor, C. J. (2025). MARSHA: Multi-agent RAG system for hazard adaptation. npj Climate Action, 4, Article 70. https://doi.org/10.1038/s44168-025-00254-1
67. Ramesh, M., Sun, Z., Li, Y., Zhang, L., Annam, S. K., Fang, H., & Tong, D. (2025). Assessing WildfireGPT: A comparative analysis of AI models for quantitative wildfire spread prediction. Natural Hazards, 121(11), 13117–13130. https://doi.org/10.1007/s11069-025-07344-7
68. Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2024). Improving factuality and reasoning in language models through multiagent debate. Proceedings of the 41st International Conference on Machine Learning, 235, 11733–11763. https://proceedings.mlr.press/v235/du24e.html
69. Chan, C.-M., Chen, W., Su, Y., Yu, J., Xue, W., Zhang, S., Fu, J., & Liu, Z. (2024). ChatEval: Towards better LLM-based evaluators through multi-agent debate. International Conference on Learning Representations (ICLR 2024), 9079–9093. https://openreview.net/forum?id=FQepisCUWu
70. Liang, W., Zhang, Y., Cao, H., Wang, B., Ding, D. Y., Yang, X., Vodrahalli, K., He, S., Smith, D. S., Yin, Y., McFarland, D. A., & Zou, J. (2024). Can Large Language Models Provide Useful Feedback on Research Papers? A Large-Scale Empirical Analysis. NEJM AI, 1(8), Article AIoa2400196. https://doi.org/10.1056/AIoa2400196
71. Smit, A. P., Grinsztajn, N., Duckworth, P., Barrett, T. D., & Pretorius, A. (2024). Should we be going MAD? A look at multi-agent debate strategies for LLMs. Proceedings of the 41st International Conference on Machine Learning, 235, 45883–45905. https://proceedings.mlr.press/v235/smit24a.html
72. Huang, L., Yu, W., Ma, W., Zhong, W., Feng, Z., Wang, H., Chen, Q., Peng, W., Feng, X., Qin, B., & Liu, T. (2025). A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions. ACM Transactions on Information Systems, 43(2), 1–55. https://doi.org/10.1145/3703155
73. Lei, Z., Dong, Y., Li, W., Ding, R., Wang, Q. R., & Li, J. (2025). Harnessing Large Language Models for Disaster Management: A Survey. Findings of the Association for Computational Linguistics: ACL 2025, 14528–14551. https://doi.org/10.18653/v1/2025.findings-acl.750
74. Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33, 9459–9474. https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html
75. Magesh, V., Surani, F., Dahl, M., Suzgun, M., Manning, C. D., & Ho, D. E. (2025). Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools. Journal of Empirical Legal Studies, 22(2), 216–242. https://doi.org/10.1111/jels.12413
76. Parasuraman, R., & Manzey, D. H. (2010). Complacency and Bias in Human Use of Automation: An Attentional Integration. Human Factors, 52(3), 381–410. https://doi.org/10.1177/0018720810376055
77. LeClerc, J., & Joslyn, S. (2015). The Cry Wolf Effect and Weather-Related Decision Making. Risk Analysis, 35(3), 385–395. https://doi.org/10.1111/risa.12336
78. Carollo, M. (2025, 9 July). Cal Fire made an AI chatbot. Don't ask it about evacuations. CalMatters. https://calmatters.org/economy/technology/2025/07/cal-fire-chatbot/
79. ITU, UNDRR, WMO, & IFRC. (2026). Leveraging AI to enhance multi-hazard early warning systems (MHEWS). https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Pages/Publications/ai-ew4all-report.aspx
80. NASA Earthdata. (n.d.). Data and information guidance. Retrieved 7 October 2026, from https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-information-policy
81. ECMWF Support. (2025, 13 June). CC-BY licence to replace Licence to use Copernicus Products on 02 July 2025 [Forum post]. ECMWF Forum. https://forum.ecmwf.int/t/cc-by-licence-to-replace-licence-to-use-copernicus-products-on-02-july-2025/13464
82. NOAA. (n.d.). NOAA Global Forecast System (GFS). Registry of Open Data on AWS. Retrieved 7 October 2026, from https://registry.opendata.aws/noaa-gfs-bdp-pds/
83. Climate Hazards Center. (n.d.). CHIRPS-GEFS. University of California, Santa Barbara. Retrieved 8 October 2026, from https://www.chc.ucsb.edu/data/chirps-gefs
84. Climate Hazards Center. (n.d.). CHIRPS: Rainfall estimates from rain gauge and satellite observations. University of California, Santa Barbara. Retrieved 7 October 2026, from https://www.chc.ucsb.edu/data/chirps
85. Badan Meteorologi, Klimatologi, dan Geofisika. (n.d.). FAQ [Data Online]. Retrieved 7 October 2026, from https://dataonline.bmkg.go.id/faq
86. Badan Meteorologi, Klimatologi, dan Geofisika. (n.d.). Jenis layanan dan tarif [Types of service and tariffs] [PTSP]. Retrieved 7 October 2026, from https://ptsp.bmkg.go.id/show/show_halaman?halaman=27
87. Widyastuti, M. T., Minasny, B., Padarian, J., & Maggi, F. (2024). PEATGRIDS: Mapping global peat thickness and carbon stock via digital soil mapping approach, dataset (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/ZENODO.12559239
88. European Space Agency. (2021). ESA WorldCover 10 m land cover: data access and accuracy. https://esa-worldcover.org/en/data-access
89. National Environment Agency, Singapore. (n.d.). Air quality readings (Singapore Open Data Licence). https://www.nea.gov.sg/
90. OpenAQ. (n.d.). Licenses [API documentation]. Retrieved 8 October 2026, from https://docs.openaq.org/resources/licenses
91. National Assembly of Viet Nam. (2015). Luật khí tượng thủy văn [Law on Hydro-Meteorology] (No. 90/2015/QH13). Text on Wikisource: https://vi.wikisource.org/wiki/Lu%E1%BA%ADt_kh%C3%AD_t%C6%B0%E1%BB%A3ng_th%E1%BB%A7y_v%C4%83n_n%C6%B0%E1%BB%9Bc_C%E1%BB%99ng_h%C3%B2a_x%C3%A3_h%E1%BB%99i_ch%E1%BB%A7_ngh%C4%A9a_Vi%E1%BB%87t_Nam_2015
92. World Meteorological Organization. (2022). Early Warnings for All: The UN global early warning initiative for the implementation of climate adaptation. Executive action plan 2023–2027. https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Documents/2025/EW4All/Executive_Action_Plan_en.pdf
93. Leigh, C., Alsibai, O., Hyndman, R. J., Kandanaarachchi, S., King, O. C., McGree, J. M., Neelamraju, C., Strauss, J., Talagala, P. D., Turner, R. D. R., Mengersen, K., & Peterson, E. E. (2019). A framework for automated anomaly detection in high frequency water-quality data from in situ sensors. Science of the Total Environment, 664, 885–898. https://doi.org/10.1016/j.scitotenv.2019.02.085
94. ASEAN. (2025). Expanded ASEAN guide on AI governance and ethics: Generative AI. ASEAN Secretariat. https://asean.org/wp-content/uploads/2025/01/Expanded-ASEAN-Guide-on-AI-Governance-and-Ethics-Generative-AI.pdf
95. ASEAN. (2024). ASEAN guide on AI governance and ethics. ASEAN Secretariat. https://asean.org/wp-content/uploads/2024/02/ASEAN-Guide-on-AI-Governance-and-Ethics_beautified_201223_v2.pdf
96. World Meteorological Organization. (2025, 20 June). WMO faces the future, with action plan on artificial intelligence [Press release]. https://wmo.int/news/media-centre/wmo-faces-future-action-plan-artificial-intelligence
97. C3S. (2018). ERA5 hourly data on single levels from 1940 to present [Data set]. Copernicus Climate Change Service (C3S) Climate Data Store (CDS). https://doi.org/10.24381/CDS.ADBB2D47
98. OpenAQ. (n.d.). Open air quality data platform. https://openaq.org/
99. openstudy.id. (2026). Air Across ASEAN: published tests of PM2.5 estimates for Southeast Asian cities. https://openstudy.id/airasean/
100. ASEAN Committee on Science, Technology and Innovation. (2026). Call for research project proposals: ASEAN Science, Technology and Innovation Fund (ASTIF) Call 2026, "ASEAN Grand Challenge: AI-Enabled Competitive and Resilient Region". https://astnet.asean.org/wp-content/uploads/2026/09/ASTIF_Call_2026_Announcement_Final_.pdf
101. ASEAN Secretariat. (2025). ASEAN Plan of Action on Science, Technology and Innovation (APASTI) 2026–2035. Copy hosted by the ASEAN-Korea Science & Technology Cooperation Center: https://akstcc.org/cfind/source/files/asean_apasti_spreads_f04_.pdf
102. United Nations. (n.d.). Early Warnings for All. Retrieved 6 October 2026, from https://www.un.org/en/climatechange/early-warnings-for-all
103. World Meteorological Organization. (2025, 24 October). World Meteorological Congress endorses actions to promote AI for forecasts and warnings [Press release]. https://wmo.int/news/media-centre/world-meteorological-congress-endorses-actions-promote-ai-forecasts-and-warnings
104. ASEAN. (2025). Agreement on the Establishment of the ASEAN Coordinating Centre for Transboundary Haze Pollution Control (signed at Quezon City, 27 May 2025). https://agreement.asean.org/media/download/20250714070239.pdf
105. Periskop. (2026, 10 August). Karhutla 2026 capai 107 ribu hektare, 43 helikopter dikerahkan [2026 fires reach 107,000 hectares; 43 helicopters deployed]. https://periskop.id/nasional/20260810/karhutla-2026-capai-107-ribu-hektare-43-helikopter-dikerahkan
106. VnExpress. (2002, 12 April). Rừng U Minh Thượng đã cháy như thế nào [How the U Minh Thượng forest burned]. https://vnexpress.net/rung-u-minh-thuong-da-chay-nhu-the-nao-2056527.html
107. NASA Earth Observatory, via Phys.org. (2026, April). Seasonal smoke over northern Thailand. https://phys.org/news/2026-04-seasonal-shrouds-northern-thailand.html
108. Makkonen, U., Vestenius, M., Huy, L. N., Anh, N. T. N., Linh, P. T. V., Thuy, P. T., Phuong, H. T. M., Nguyen, H., Thuy, L. T., Aurela, M., Hellén, H., Loven, K., Kouznetsov, R., Kyllönen, K., Teinilä, K., & Kim Oanh, N. T. (2023). Chemical composition and potential sources of PM2.5 in Hanoi. Atmospheric Environment, 299, 119650. https://doi.org/10.1016/j.atmosenv.2023.119650
109. Dominutti, P. A., Mari, X., Jaffrezo, J.-L., Dinh, V. T. N., Chifflet, S., Guigue, C., Guyomarc’h, L., Vu, C. T., Darfeuil, S., Ginot, P., Elazzouzi, R., Mhadhbi, T., Voiron, C., Martinot, P., & Uzu, G. (2024). Disentangling fine particles (PM2.5) composition in Hanoi, Vietnam: Emission sources and oxidative potential. Science of the Total Environment, 923, 171466. https://doi.org/10.1016/j.scitotenv.2024.171466
110. Asia-Pacific Network for Global Change Research. (2022). Impact of biomass burning sources during the high season on PM2.5 pollution observed at sampling sites in Hanoi, Vietnam and Chiang Rai, Thailand. https://www.apn-gcr.org/bulletin/article/impact-of-biomass-burning-sources-during-the-high-season-on-pm2-5-pollution-observed-at-sampling-sites-in-hanoi-vietnam-and-chiang-rai-thailand/
111. Reddington, C. L., Conibear, L., Robinson, S., Knote, C., Arnold, S. R., & Spracklen, D. V. (2021). Air Pollution From Forest and Vegetation Fires in Southeast Asia Disproportionately Impacts the Poor. GeoHealth, 5(9). https://doi.org/10.1029/2021gh000418
112. NASA LAADS DAAC. (2025). MODIS to VIIRS transition. https://ladsweb.modaps.eosdis.nasa.gov/learn/modis-to-viirs-transition/MODIS-VIIRS_Transition.pdf
113. Wang, B., Liu, Z., Huang, X., Jiao, F., Ding, Y., Aw, A., & Chen, N. (2024). SeaEval for Multilingual Foundation Models: From Cross-Lingual Alignment to Cultural Reasoning. Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (Volume 1: Long Papers), 370–390. https://doi.org/10.18653/v1/2024.naacl-long.22
