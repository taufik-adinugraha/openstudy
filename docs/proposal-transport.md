# How Greater Jakarta gets to work, and what it costs: a study proposal

*Draft 1, 20 October 2026. Nothing has been computed yet. The research behind this plan is in
`docs/transport/research/` (five reports, one per group of questions). Numbers below are as the sources report
them; "our arithmetic" marks a calculation from those numbers. A number marked "reported" still has to be re-read
from its source before it goes on a page.*

## In short

The owner asked nine questions about Jabodetabek:
1. how people commute every day;
2. how well public transport works;
3. whether people choose private vehicles or public transport;
4. what about taxis and ojek;
5. what transport costs;
6. whether people ride motorbikes or drive cars;
7. how bad the jams are, toll roads included;
8. what the jams cost people;
9. what transport does to the air.

**Official numbers exist for most of these, but they disagree, mostly because they count different things:**
- **Public transport's share of trips** is quoted anywhere from 8% to 34%. The official 19–23% counts ojek, taxis and
  angkot. Trains and TransJakarta together carry about 2.3 million rides a day, against roughly 75 million trips
  (our arithmetic: at most about 3%).
- **Walking distance to a stop.** TransJakarta says 92% of Jakarta's residents live within 500 m of one of its
  stops. BPS found that 55% of commuter households live more than 1 km from a mass-transit stop.
- **The cost of the jams.** Estimates run from Rp 41 trillion a year (World Bank, a deliberate floor) to
  Rp 100 trillion (JICA's 2018 survey team). The most quoted figure, "Rp 65 trillion a year, Bappenas", traces to a
  2004 JICA–Bappenas study, where it is the total loss summed to 2020, not a yearly figure.
- **Traffic's share of the dirty air.** Traffic is the main source of nitrogen dioxide (NO2), and every study
  agrees. For fine particles (PM2.5) its share is real but smaller and disputed:
  - inventories counting only Jakarta give 46–67%;
  - filters at three Jakarta sites gave 32–57% by season;
  - across all of Jabodetabek, industry ranks first.

  When traffic fell during the April 2020 restrictions, NO2 fell by a third to a half. PM2.5 at the US Embassy
  monitors did not fall.

**This study does three things:**
- **Lays out the official numbers once,** each with its definition, so the disagreements explain themselves.
- **Measures, from open data, what nobody publishes:**
  - how many people live within a short walk of a frequent bus or train;
  - how much longer a trip takes by public transport than by motorbike, door to door;
  - what each way of getting to work costs a day;
  - how much the air changes when traffic stops: the Lebaran exodus, Sundays, the 2020 restrictions. Nobody has
    published this from satellite data for a Jakarta Lebaran.
- **Fixes its checks and pass marks before any result is computed.**

The access study already on the site (/transit/, "How much of the city can you reach from home in an hour?")
becomes one chapter of this case, the way readiness became part of energy.

## 1. The nine questions, and what can answer them

| Question | Official or published numbers (cite) | What this study measures | How firm |
|---|---|---|---|
| 1. How people commute | BPS commuter surveys 2014, 2019, 2023: who crosses a city line, where to, how long, how far, when they leave | The flows between the 13 cities and regencies on a map (BPS 2023 Table 2, transcribed and checked) | Firm for commuters who cross a city or regency line; nothing official on trips within one city |
| 2. How well public transport works | Riders (BPS, operators), punctuality (KRL 99.3% on time in 2025), the master plan's indicators, coverage claims | Residents within a short walk of a frequent stop; door-to-door time by public transport against motorbike; scheduled bus speeds | Medium: the bus timetable is official, the rail one is ours, angkot are missing |
| 3. Private or public | BPS 2023: 79.0% private, 19.5% public, 1.4% walk or cycle (commuters); JICA 2018: motorbike 62.8% of all trips | No new measurement; the definitions laid side by side | Official only |
| 4. Taxis and ojek | BPS 2019: ojek online the main mode for 3.8% of commuters; JICA 2018: ojek 2.6% of all trips; fares by ministerial decree | Fares by distance (from the decrees); usage is cite-only | Weak on usage: no open count of ojek trips |
| 5. Cost | Fares, fuel prices, the vehicle tax; BPS: 28.6% of commuters spend Rp 25,000 or more a day | Daily cost by mode for typical commutes; the bus fare against the minimum wage, 2005–2026 | Medium: tolls and parking still to collect |
| 6. Motorbike or car | Jakarta registrations 2022–24 (76% motorbikes); 93.4% of commuter households have a motorbike | Shares and growth recomputed; the 2021–22 break in the series flagged | Firm for Jakarta; Bogor and Banten missing |
| 7. How bad the jams are | TomTom 2025: central Jakarta 24th of 492; Jasa Marga toll volumes and volume/capacity; Dishub road speeds | Dishub's speed series; TomTom's published hour-of-week profile (credited); the 2016 carpool-rule experiment rerun | Medium to firm |
| 8. What the jams cost | Every estimate since 2004, traced (section 2) | Our own estimate, bracketed by the published ones | Medium |
| 9. The air | Source shares from inventories and filter studies (2015–2026); the 2020 restrictions; Jakarta's greenhouse-gas inventory (transport about half of direct emissions, 2024); health burden (about 10,000 deaths a year, 2019) | Satellite NO2 and ground PM2.5 when traffic stops: Lebaran, Sundays, April–June 2020, adjusted for weather | Firm for NO2; PM2.5 limited by sparse open monitors since 2025 |

## 2. What is already known, and where it disagrees

- **Who is a commuter.** BPS counts only residents aged 5+ who cross a city or regency line daily for work or
  school: 4,414,974 in October 2023 (Table 1). That is 25% of the 17.4 million who travel daily to work or school
  (Table 2; our arithmetic). 1,508,200 of them come into Jakarta from Bodetabek (Table 70).
- **Public transport's share.**
  - BPS 2023, commuters: 19.5%. Its "public" includes ojek, ride-hailing, taxis and angkot.
  - BPTJ: 19.43% (2023), against the master plan's 60% by 2029. Perpres 55/2018 states no starting figure.
  - Jakarta's own reports: 22.19% (2024), 23.63% (2025).
  - JICA 2018, all trips: about 8%.
  - The 2025 boardings on trains and TransJakarta (about 840 million, about 2.3 million a day; our arithmetic)
    are at most about 3% of BPTJ's 75 million daily trips.
- **Trips a day.** 75.18 million (BPTJ, 2023, from land use) against 88 million (JICA surveys, 2018, second-hand).
- **Access.** TransJakarta: 92.4% of Jakarta residents within 500 m (2025, any stop including minibuses, method not
  given). BPTJ: 25.18% of the region within 500 m (2024). BPS: 20.6% of commuter households within a 500 m walk of a
  mass-transit stop, 54.7% beyond 1 km (2023, Table 62).
- **Why people don't switch** (BPS 2023, Table 33, of 3.37 million who never use public transport):
  - impractical 33.8%;
  - too slow 23.2%;
  - stop too far 12.5%;
  - costs more 10.8%;
  - uncomfortable 7.8%;
  - long wait 6.4%;
  - unsafe 3.6%.
  
  Only 3.8% want to switch.
- **The jams.**
  - **TomTom 2025** (published 20 January 2026):
    - central Jakarta was 59.8% slower than on empty roads;
    - 10 km took 26 min 19 s, about 39 minutes at 18:00;
    - drivers lost 125 hours a year;
    - the city ranked 24th of 492.
  - **Toll roads at 18:00:** TomTom's top road class in the city centre ran at 24 km/h against 68 km/h free flow.
  - **Jasa Marga 2025:** volume/capacity 0.94–0.96 on Jakarta–Tangerang.
  - **TomTom's method changed several times.** The reported jump "from 90th to 24th" is a change of ranking metric.
- **The cost of the jams:**
  - **World Bank (2019):** about US$2.94 billion, about Rp 41 trillion, for Jabodetabek. It counts only delay beyond
    1.25 times free-flow time; counting all delay would be about four times as much.
  - **JICA's JUTPI-2 team (2018):** Rp 100 trillion, of which Rp 40 trillion is vehicle costs and Rp 60 trillion is
    time.
  - **"Rp 65 trillion a year":** no method anywhere. It matches the 2004 SITRAMP study's discounted loss summed to
    2020.
- **The carpool rule (3-in-1).** Jakarta scrapped it suddenly in April 2016. Peak delay on Sudirman rose from 2.1 to
  3.1 min/km in the morning and from 2.8 to 5.3 in the evening (Hanna, Kreindler and Olken, *Science* 2017). Their
  data are public (CC0). The research run reproduced the result: 2.14 → 3.06 and 2.83 → 5.16. This was done before
  this plan, so it is a replication, not a pre-registered check.
- **Registrations.** BPS Jakarta's vehicle table covers the whole Polda Metro Jaya area up to 2021 (about
  19–22 million) and Jakarta alone from 2022 (11–12 million). The two must not be joined.
- **The air.**
  - **NO2.** Inventories put 57–84% of NOx on transport. When traffic fell in April–May 2020, NO2 fell 48% at the
    roadside station in central Jakarta and about 33–40% by satellite.
  - **PM2.5.**
    - The Jakarta-only inventory for 2018 gives transport 67% (DLH with Vital Strategies).
    - Filters at three sites gave vehicle exhaust 32–41% in the wet season and 42–57% in the dry season (Vital
      Strategies with ITB, 2018–19).
    - An ITB study presented in 2026 gives about 59% at one West Jakarta site. It also finds that 38.5% of Jakarta's
      PM2.5 blows in from the neighbouring cities, and that industry ranks first across Jabodetabek.
    - The real-world tests show much less: from Saturday to Sunday congestion falls 45% but PM2.5 only 4% (CREA,
      2021–23); during the 2020 restrictions US Embassy PM2.5 rose.
  - **The August 2023 argument** (vehicles or coal plants) partly talked past itself. The environment ministry
    rebutted the Suralaya plant to the west; CREA's dry-season culprits were plants to the east.
  - **Greenhouse gases.** Transport was 15.7 million tonnes CO2e in 2024, about 52% of Jakarta's direct emissions (DLH
    inventory; our arithmetic).
  - **Health.** About 10,000 deaths a year from Jakarta's air in 2019 (Syuhada et al. 2023). Only ICCT separates
    transport: exhaust caused 13.5% of air-pollution deaths in 2015. Multiplying deaths by source shares is not valid.
  - **Rules.** New petrol cars have met Euro 4 since 2018 and diesel since April 2022, but most fuel sold still exceeds
    Euro 4's 50 ppm sulfur limit (Pertamax gets there in 2028). Motorbikes are still on Euro 3.
- **Institutions.** BPTJ appears to have been replaced by the transport ministry's Directorate General for Transport
  Integration and Multimodal (Ditjen Intram) in 2025. The date is not verified.

## 3. Data, as the research found it

| Source | What | Years | Access | Licence or terms | Use |
|---|---|---|---|---|---|
| BPS, Statistik Komuter Jabodetabek | flows, modes, times, distances, costs, reasons, access | 2014, 2019, 2023 | PDF tables | non-commercial reuse with credit | transcribe, with row-sum checks |
| BPS, rail passengers (variable 72) | KRL by month since 2006; MRT, LRT since 2024 | 2006–2026 | CSV/XLSX download, no login | reuse with attribution | series |
| BPS DKI, Statistik Transportasi and monthly releases | TransJakarta, MRT, LRT Jakarta, taxis, vehicles | 2022–2026 | PDF, web tables | as BPS | series |
| BPS, Susenas consumption | spending on fuel, fares, tolls, parking | 2022–2026 | PDF tables | as BPS | cost chapter |
| TransJakarta GTFS | 240 routes, stops, headways | July 2026 | official download | **none stated** | compute from it, never republish the file |
| Rail timetables | KRL, MRT, LRT Jakarta, LRT Jabodebek | 2026 | ours, hand-encoded in /transit/, to update (LRT Jakarta now reaches Manggarai); community GTFS for checks only | ours / unclear | access and door-to-door |
| OpenStreetMap | walking and road network | current | download | ODbL | access, door-to-door |
| Population grid | residents | 2025 | as in /transit/ (to confirm); GHS-POP as a check | CC BY | access |
| Satu Data Jakarta (Dishub) | peak speeds: 25 restricted roads, 41 corridors | 2019–Aug 2026 | open portal, JSON | **none stated** | speed series (Google Maps/Waze sampled) |
| Jasa Marga annual reports | toll transactions, volume/capacity by section | 2018–2025 | PDF | facts, cited with pages | toll chapter |
| TomTom Traffic Index | congestion, speeds, hour of week, highways vs other roads | 2016–2025 | web page | non-commercial reuse with credit | show as published, method breaks labelled |
| World Bank, *Time to ACT* | congestion intensity and cost | about 2018 | PDF | CC BY 3.0 IGO | cost chapter |
| Hanna et al. replication data | Google travel times, 15 routes | Mar–Aug 2016 | Harvard Dataverse | CC0 | the carpool experiment |
| JICA reports (JUTPI-2 annex, SITRAMP) | all-trip mode shares, ownership, cost | 2002, 2010, 2018 | PDF | cite | history |
| Regulations and decrees | fares, ojek tariff band, commission cap, vehicle tax | 2016–2026 | official texts and press | public | dated fare records |
| Fuel prices | Pertalite, Pertamax, diesel | 2013–2026 | ESDM handbook, Pertamina releases | public | cost chapter |
| Sentinel-5P TROPOMI NO2, Level 2, daily | NO2 columns at about 13:30 | 2018– | NASA GES DISC, with our Earthdata access | free and open | M-F; one processor version per comparison |
| OMI NO2 (OMNO2d) | daily 0.25° NO2 | 2004– | GES DISC | free and open | M-F, coarse, about 20 Lebaran events |
| ERA5 | wind, boundary-layer height, sun, rain | 2018– | already in the air-quality case | CC BY 4.0 | weather adjustment |
| US Embassy PM2.5 (Central, South) | hourly PM2.5 | 2016–2025 (the feeds ended in 2025) | OpenAQ archive | US government data | M-F |
| DLH DKI stations (ISPU) | daily index values, 5 stations | 2010–2023 | Satu Data Jakarta | marked open, no licence text | M-F; probably index units, check on download |
| DLH, Vital Strategies, ITB, CREA, ICCT studies | source shares, health burden | 2015–2026 | reports | cite | air chapter |

**Not open to us:**
- Waze for Cities, which is for governments only.
- TomTom, HERE, Google and INRIX raw data or APIs.
- Uber Movement, which is closed.
- Mobile-network data.
- BPS commuter microdata: the 2019 set costs Rp 203,695, needs a signed agreement, and is registered in a person's
  name.

## 4. Approach

**Phase 0, freeze.** The measurements, checks and pass marks in section 5 are written, dated and committed before any
of them is computed. A change after a result is a dated amendment.

**Phase 1, the official record.** Every outside number becomes a record with its source, date and definition,
quoted once (the `context.py` pattern from energy):
- the BPS tables transcribed;
- the ridership, vehicle, fare and fuel series;
- the TomTom, Dishub and Jasa Marga values.

**Phase 2, our measurements:**
- **M-A, a frequent stop within a short walk.**
  - Residents within 500 m and 1 km along the walking network of a stop served at least every 10 minutes at the
    morning peak.
  - Bus stops from the TransJakarta GTFS (its flat 6-minute minibus headways treated as unknown), stations from the
    rail timetables.
  - Shown for Jakarta and for Bodetabek. Tests the 92.4%, 25.18% and 20.6% claims.
- **M-B, door to door: bus or train against motorbike and car.**
  - Public transport times from the /transit/ routing model (r5py) with the rail updated.
  - Motorbike and car times on OSM roads at speeds by hour, taken from Dishub's sampled speeds and TomTom's
    published profile, with a sensitivity range.
  - For the BPS city pairs, and from every neighbourhood to the main job centres.
  - Reported as one plain ratio: how many times longer by public transport.
- **M-C, daily cost by mode** for the same trips: the fare rules, fuel per km from a stated source, tolls and
  parking; ojek from the decree band (before promotions and surcharges).
- **M-D, the jam record:**
  - Dishub's speed series;
  - TomTom's published values;
  - Jasa Marga's toll volume/capacity;
  - the 2016 carpool experiment, rerun from the CC0 data.
- **M-E, the cost of the jams, bottom up:** delay × trips × value of time, plus fuel, set beside the World Bank floor
  and JICA's estimate.
- **M-F, the air when traffic stops.** Daily satellite NO2 over Jakarta, and ground PM2.5 where open monitors exist,
  on days when traffic drops, compared with what that day's weather predicts:
  - **Lebaran:** the main test. No satellite study of a Jakarta Lebaran has been published.
  - **Sundays.**
  - **The April–June 2020 restrictions:** a replication of published results.
  
  A box over the Suralaya–Cilegon plants, which keep running, serves as a control.

  **Pitfalls:**
  - **Overpass time.** The satellite passes at about 13:30, so it misses the rush hours.
  - **Clouds.** They take most days in March and April.
  - **Processor changes.** They break comparisons across years, so the method uses ratios within a period.
  - **Upwind industry and plants.** They are handled by stratifying by wind sector.
  - **Lebaran is more than traffic.** Factories close too, and the page will say so.

**Phase 3, checks** (section 5).

**Phase 4, the page,** then the video.

**Where it runs:**
- The routing and the satellite work run on the research VM (stopped; it gets a new address when started).
- The transcriptions and the record files are light and run on the laptop.

## 5. Checks (candidates; final wording and marks are fixed in Phase 0)

| Id | What | Pass mark | Why this mark |
|---|---|---|---|
| T-1 | BPS 2023 Table 2 transcribed | Every row sums to the published total; a second transcription (UNOPS 2024 percentages) agrees within 0.1 point | Transcription is the weakest link |
| T-2 | Ridership series against a second source | KRL 2025 BPS vs KAI Commuter within 0.5%; MRT 2025 within 3% | Same counts by two publishers (not independent; a data gate, not a finding) |
| T-3 | Jakarta residents within 500 m of a TransJakarta stop | Within 5 points of TransJakarta's 92.4% | Tests the operator's claim with the operator's own timetable |
| T-4 | Region within 500 m of a mass-transit station or stop | Between 20% and 30% (BPTJ 25.18%); our walking figure for commuter-heavy areas not above BPS's household figure by more than 10 points | Three published claims, three definitions |
| T-5 | Our modelled commute times against BPS 2023's time bands | Each band within 7 points | The model must reproduce how long commutes actually take before its comparisons mean anything |
| T-6 | Our modelled daily costs against BPS 2023's cost bands | The share at Rp 25,000 or more within 5 points of 28.6% | Same: the cost model must fit what commuters report |
| T-7 | Evening slower than morning | Evening peak speed below morning in at least 75% of Dishub's 2019 corridor-months | TomTom, the World Bank and the 2016 study all point this way; a check on the Dishub series |
| T-8 | Hours lost | Our 10 km-each-way estimate between 60 and 130 hours a year | TomTom 2025: 125 h city, about 84 h metro; INRIX 2024: 89 h |
| T-9 | Cost of the jams | Our bottom-up figure between Rp 41 and 165 trillion a year (2018 prices) | The World Bank floor and its own all-delay multiple |
| T-10 | Lebaran NO2 (H-1 to H+3) against the weather-predicted level, 2019 and 2022–2026 | Pooled ratio ≤ 0.80 with the 95% upper bound below 0.95, and below 0.90 in at least 4 of 6 years; the Suralaya box falls less than 10% | The 2020 restrictions, a smaller traffic cut, gave −33% to −48%; a typical Indonesian Sunday about −11% |
| T-11 | Sunday NO2 against Tuesday–Thursday, 2019–2026, weather-adjusted | Ratio ≤ 0.92 | A real test: older OMI data found no significant Sunday dip in Jakarta |
| T-12 | PM2.5 on the same days | Its drop less than half the NO2 drop | If traffic drives NO2 but only part of PM2.5, as the Sunday and 2020 evidence suggests |
| T-13 | The 2020 restrictions, replicated | NO2 10 April–4 June 2020 at least 25% below the same dates in 2019 (same processor), weather-adjusted; US Embassy PM2.5 down less than 10% | Published: −33% to −48% NO2; PM2.5 flat or up |

**The findings themselves are not pass/fail.** They are the measured answers, shown with their ranges:
- the access shares;
- the time ratio;
- the costs.

The checks above decide only whether the measurements can be trusted.

## 6. What the page shows

**One main page, story first, then Explore** (the energy pattern).

**The hero: the morning flow.** The 4.4 million commuters stream into Jakarta on a map of the 13 cities and
regencies, timed by when they leave home (17.3% before 06:00).

**Story chapters:**
1. **How Greater Jakarta gets to work.** The flows, how far, how long, how early.
2. **What they ride.** Motorbike first; the train for long trips (public transport reaches 54% of trips over 60 km);
   ojek mostly hidden as a first or last leg.
3. **Is public transport good enough?** Records in riders, KRL on time; but a few percent of all trips, the walk to a
   stop, and the door-to-door time against a motorbike (M-A, M-B).
4. **What it costs.**
   - A day's travel by each mode (M-C).
   - The bus fare against the minimum wage since 2005.
   - What commuters report spending.
   - The subsidy behind each ride.
5. **The jams.**
   - The hour-of-week clock.
   - Toll roads at 18:00.
   - The day the carpool rule ended.
6. **What the jams cost.** The estimates traced; our own bracket; hours lost per commuter.
7. **The air.**
   - What traffic puts into the air.
   - The source studies side by side, and why they disagree.
   - Lebaran and Sundays seen from space (M-F).
   - Transport's half of Jakarta's greenhouse gases.
8. **What is planned, with dates:**
   - MRT to Kota in 2029;
   - fare integration with KRL, not yet agreed;
   - the TransJakarta fare change on 1 January 2027;
   - electric buses.

**Explore:**
- the flow map by city;
- the access map;
- the time and cost table by origin (optional: a "your trip" finder like the night-lights regency finder);
- the series;
- the limits, checks and sources.

## 7. Limits and risks

- **Definitions decide the headline numbers.** Every share is shown with what it counts.
- **The bus timetable is official but thin:** headways, not timetables, and placeholder headways for the minibuses.
- **There is no official rail timetable,** and angkot outside Jakarta are absent.
- **Modelled motorbike and car times rest on assumed speeds.** They are calibrated against BPS and shown with a range.
- **BPS's commuter survey covers only trips that cross a city or regency line,** and records the longest leg, so
  ojek first and last legs are invisible.
- **Some inputs carry no licence** (the TransJakarta GTFS, Satu Data Jakarta). We compute from them, credit them, and
  never republish the raw files.
- **Fares, subsidies and ojek commissions are political.** The page states dated facts and leaves the arguments to
  others. The TransJakarta fare changes on 1 January 2027, so the cost chapter is dated.

## 8. Decisions for the owner (defaults in brackets)

1. **Shape:**
   - [default] a new case, slug `transport`, with /transit/ folded in as its access chapter (/transit/ forwards to
     it);
   - or keep /transit/ separate.
2. **The question on the register:**
   - [default] "Why does Greater Jakarta still go to work by motorbike?";
   - alternatives: "How does Greater Jakarta get to work, and what does it cost?", or "Is public transport winning in
     Greater Jakarta?"
3. **A "your trip" finder on the page** (time and cost by mode from your area to a job centre): [default] yes, if M-B
   and M-C pass their checks.
4. **Unlicensed official data** (TransJakarta GTFS, Satu Data Jakarta): [default] compute from it with credit, never
   republish the files.
5. **BPS commuter microdata** (paid, registered in a person's name): [default] not now.
6. **The research VM:** start it when this plan is approved (routing and satellite work).

## Sources

The five research reports in `docs/transport/research/` list every source with its access date:
- `commuting-mode-choice.md` (questions 1, 3, 4, 6);
- `public-transport.md` (question 2);
- `transport-costs.md` (questions 4, 5);
- `congestion-cost.md` (questions 7, 8);
- `air-quality.md` (question 9).
