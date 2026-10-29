# Is public transport winning in Greater Jakarta? The story (draft 1)

Written on 29 October 2026 for the case's one main page at /transport/. The access study that lived at /transit/ is
its access chapter now, and /transit/ forwards there (to #access).

**Rules every line follows:**
- the spec, `cases/transport/spec/plan-2026-10.md` (W-1..W-5 with their fixed wordings, the checks T-1..T-13 and
  their "why this mark" column, amendments A1 and A2). The spec has no claim table, so each check is stated plainly
  from its outcome and its "why it matters"; anything beyond that is listed as wording added after the results;
- the headline is assembled from the five W wordings in the spec's order, never rewritten;
- W-4 and W-5 never appear without T-5's and T-6's failures beside them; the "your trip" finder stays off;
- figures imported from records (`data/measurements`, `data/checks`, `data/records`), never typed; outside facts
  quoted word for word from saved sources (`pipeline/context.py --check`);
- every share says what it counts; boardings are never called trips;
- the TransJakarta timetable and Satu Data Jakarta have no licence: computed from and credited, never republished,
  and nothing timetable-derived ships beyond aggregates (shares, medians, bands);
- the air chapter links to /airquality/ for the August 2023 measures and does not repeat them;
- no hidden study is named or linked (the old /transit/ pages included).

## The opening

**h1:** Is public transport winning in Greater Jakarta?

**Standfirst = the headline, assembled from the five wordings in order** (template; each {…} is the record's wording):
> Public transport has {W-1: more riders than before the pandemic}, but its share of trips is {W-2: behind the path
> to 60%}. {W-3: Few people} live within a 500 m walk of a frequent bus or train stop, in Jakarta and in Bodetabek
> alike. Door to door, our models found it {W-4: not competitive on time} and {W-5: competitive on cost for some
> trips}, but both models failed the checks set to test them against the commuter survey.

(If Jakarta's and Bodetabek's W-3 wordings differ, the third sentence names each: "{W-3 Jakarta} in Jakarta and
{W-3 Bodetabek} in Bodetabek live within …".)

**Built date and data window,** as on every page: "Built <last commit> · data <first year> to <last month>".

**Glance box:**
- **What this is:** five tests of "winning", set down before any was measured: riders, share of trips, a stop within
  a short walk, time and cost against a motorbike; then the jams, what they cost, and what traffic does to the air.
  Measured from BPS's commuter survey and rider counts, Jakarta's own transport figures, the TransJakarta timetable,
  OpenStreetMap, TomTom's traffic index and satellite data.
- **The short answers** (each links to its chapter; figures from the records):
  - *Are more people riding trains and buses?* Yes: {W-1 wording}. Boardings on the six systems: {2019 total} in
    2019, {2025 total} in 2025.
  - *Is public transport's share of trips on track?* No: {W-2 wording}. Jakarta counts {2025 share} in 2025, where a
    straight line from 2019 to the 2029 target would be at {path}. That share counts online ojek, ride-hailing cars and
    taxis; trains and TransJakarta are at most about {upper bound} of the region's trips.
  - *Can people walk to a frequent bus or train?* {W-3}: {Jakarta %} of Jakarta's residents and {Bodetabek %} of
    Bodetabek's live within a 500 m walk of a stop served at least every 10 minutes.
  - *Is it as fast as a motorbike?* {W-4}: for {W-4 %} of modelled commuter trips the bus or train takes at most
    1.5 times as long; {no-route %} have no bus or train route. The time model failed its check.
  - *Is it cheaper?* {W-5}: {W-5 %} of the same trips cost no more by bus or train than by motorbike. The cost model
    failed its check.
  - *What do the jams cost a commuter?* About {T-9 value} a year for one who rides or drives across a city line, in
    time valued at the minimum wage plus fuel.
  - *Does traffic dirty the air?* It drives NO2: on Sundays NO2 over Jakarta is {T-11} of what the weather predicts.
    Fine dust barely moves: {T-12 PM2.5 fall} lower.
- **Why it matters to you:** {T-9 per commuter} a year is what the jams cost one commuter in time and fuel; most
  commuters cross a city line by motorbike because, door to door, it is faster.
- **What you can do here:** see your city's commute (who leaves when, how far, by what, at what cost), the train
  and bus riders month by month, and the jam clock hour by hour. Words you may not know are in the word list.

**Hero, "the commute across city lines"** (approved option b, 29 October 2026: measured data, not the time model that
failed T-5): BPS's 2023 commuter survey on a map of the thirteen cities and regencies. A line from each home city to
each city of work or study, as wide (and as bright) as the people on it (Table 2, 150 lines); a circle at each city
grows with the people who come in. Play runs the day through Table 19's six hours of leaving home: each dot is 2,500
people, each city's dots leave in its own proportions and share themselves over its lines as its row of Table 2 does.
Beside the map: the hour, how many leave in it and how many have left so far (Table 19), and how they travel (Table
27's own vehicle 79.0%, public transport 19.5% with ojek and taxis, walking or cycling 1.5%). Under the map, the six
hours as columns over the scrubber. The note says BPS gives the hours by home city, not by destination, and that a
dot's on-screen speed is not the trip's; the 78,703 who go outside Greater Jakarta are counted, not drawn. Lines start
at each city's population-weighted centre on GHS-POP 2025, inside OCHA's boundaries (via geoBoundaries). Play/pause,
a keyboard scrubber, a still of the whole day for reduced motion or no script, a text summary and two tables (each
home city; the twelve largest streams). Title (a BPS fact, wording added after the results): "Every day 4.41 million
people cross a city or regency line to get to work or school, 1.51 million of them into Jakarta from the cities and
regencies around it."

**KPI strip:** riders (W-1 ratio), share (2025 against the path), reach (W-3 Jakarta and Bodetabek), the jam cost per
commuter (T-9), Sunday NO2 (T-11).

## 1. How does Greater Jakarta get to work? (owner's questions 1, 3, 6)
- **Answer first:** mostly by motorbike. {private %} of the {commuters} commuters who cross a city or regency line
  ride or drive their own vehicle; {public %} use public transport, which in BPS's count includes ojek and taxis.
- **Who counts:** BPS counts only residents aged 5 and over who cross a city or regency line every day for work or
  school (Table 1): {commuters} people in October 2023; {into Jakarta} come into Jakarta from Bodetabek (Table 70).
- **How far, how long, how early:** distance bands (Table 15), time bands (Table 20), leaving hours (Table 19,
  {before 06:00 %} leave before 06:00).
- **The further, the more public transport** (Table 28): its share rises with distance.
- **Motorbike or car** (BPS 2019 Table 27, the last survey to split them): motorbike {2019 %}, car {2019 %},
  online ojek {2019 %} as the main mode.
- **On screen:** the leaving hours as columns; the main mode by distance as stacked bars; the 2019 modes as bars.
- **Hand-over:** "So who rides the trains and buses, and are there more of them than before the pandemic?"

## 2. Are more people riding trains and buses? (W-1)
- **Result:** {W-1 wording}: {2025 total} boardings on KRL, TransJakarta, MRT, LRT Jakarta, LRT Jabodebek and the
  airport train in 2025, {ratio} times the {2019 total} of 2019. Boardings, not trips.
- **System by system:** KRL {ratio}, TransJakarta {ratio}; the MRT ran from April 2019, LRT Jakarta from December
  2019, LRT Jabodebek from August 2023; the airport train's 2019 count is its operator's round figure.
- **The hopeful fact, set up:** the KRL left on time {99.3%} of the time in 2025, KAI Commuter says.
- **On screen:** the six systems 2019 → 2025 as a dumbbell; KRL month by month since 2006 (in Explore, all systems).
- **Hand-over:** "More riders is one test. The target the plan set is about all trips."

## 3. Is public transport's share of trips on track for 60%? (W-2, owner's question 4)
- **Result:** {W-2 wording}. Jakarta's transport agency counts {2025 share} of trips in Jakarta in 2025; a straight
  line from its 2019 value ({2019 share}) to the master plan's 60% at the end of 2029 would be at {path} by 2025,
  {points} points higher. The call does not hang on the 2019 value: for any 2019 value the line would be at least
  {36%} by 2025.
- **What the share counts:** twelve modes; online ojek {%}, ride-hailing cars {%}, taxis and bajaj {%} of Jakarta's
  public trips; trains and TransJakarta about half. The trips are those inside Jakarta (the province), while the 60%
  is for urban mass transit across the whole region.
- **Beside it, an upper bound:** {boardings a day} boardings a day on the six systems against the {88.2 million} trips
  a day of JICA's 2018 survey: at most {2.6%}. A trip with a transfer is two boardings, so the true share is lower.
  One plain sentence (approved T2): the count of trips a day the plan preferred, from BPTJ's 2023 study, could not be
  traced to a published source, so the page uses JICA's count for 2018. BPTJ's figure is never shown.
- **Other official shares, each with what it counts:** BPTJ 19.43% (2023), BPS's commuters 19.5% (2023), the
  ministry's 34% (2019), JICA's all-trip shares.
- **On screen:** the share 2019–2025 with the straight line to 60% in 2029; the twelve modes as bars.
- **Hand-over:** "One reason the share is low is distance: how many people live near a bus or train that comes
  often?"

## 4. Can people walk to a frequent bus or train? (W-3, T-3, T-4; the access chapter, #access)
- **Result:** {W-3 Jakarta}: {Jakarta %} of Jakarta's residents live within a 500 m walk of a stop served at least
  every 10 minutes at the morning peak; in Bodetabek {Bodetabek %}. Jakarta sits on the 25% line between "few" and
  "many": on the second population map the figure is {GHS %}, just above it. The wording follows the main map.
- **Any stop is near:** {T-3 value} of Jakarta's residents live within 500 m of a TransJakarta stop, as the operator
  says ({92.4%}): T-3 passes. Most of those stops are not frequent.
- **Rail or busway across the region:** {T-4 value} within 500 m (straight line) of a station or a busway stop;
  T-4 fails its 20–30% range (BPTJ's 25.18% has no published definition). Jakarta {%}, Bodetabek {%}.
- **What households say:** BPS 2023, {%} of commuter households within a 500 m walk of a mass-transit stop.
- **On screen:** the thirteen cities and regencies, 500 m and 1 km, as bars.
- **Hand-over:** "Living near a stop is not the same as getting to work quickly."

## 5. Is it as fast as a motorbike? (W-4, with T-5's failure beside it)
- **Result:** {W-4 wording}, by a time model that failed its check: for {W-4 %} of the modelled commuter trips, bus
  or train door to door takes at most 1.5 times the motorbike's time; {no route %} have no bus or train route within a
  1.5 km walk. Typical door-to-door times: motorbike {min}, car {min}, public transport {min} where it has a route.
- **The failure, beside it:** T-5 compares the model's one-way times with BPS's: under 30 minutes the model has
  {model %} against BPS's {BPS %}, outside the 7-point mark.
- **Why people don't switch** (BPS Table 33): impractical, too slow, too far; only {%} of non-users want to.
- **On screen:** "the morning race" (moved here from the opening on 29 October 2026, its warning that the time model
  failed its check kept above the picture), standing in for the static bands of the time ratio, whose every band is in
  its table; then T-5's failure; then the model's time bands beside BPS's.
- **Hand-over:** "Time is one side; what does a day's commute cost?"

## 6. Is it cheaper? (W-5, with T-6's failure beside it; owner's questions 4, 5)
- **Result:** {W-5 wording}, by a cost model that failed its check: on {W-5 %} of the same trips a day's fares cost
  no more than a day's motorbike fuel and parking. Typical daily costs: public transport {Rp}, motorbike {Rp}, car
  {Rp}, ojek {Rp}–{Rp}.
- **The failure, beside it:** T-6 compares daily costs with BPS's: under Rp 10,000 the model has {%} against BPS's
  {%}. Parking is the biggest unknown; with free parking at work the motorbike looks cheaper still.
- **The fare against the wage:** TransJakarta's Rp 3,500 since 2005, against Jakarta's minimum wage then and now;
  the subsidy per ride; the 2027 fare change.
- **On screen:** daily cost by mode as bars; the model's cost bands beside BPS's.
- **Hand-over:** "Behind the motorbike's advantage are the roads. How bad are the jams?"

## 7. How bad are the jams? (owner's question 7)
- **Answer first:** TomTom's 2025 index: central Jakarta {congestion %} slower than empty roads; the metro area
  {%}. Toll roads too: at the evening peak, the highway class crawls.
- **The hour-of-week clock** (TomTom, credited); Dishub's corridor speeds (T-7 fails its direction check: the
  evening was slower in only {%} of corridor-months against 75%).
- **Toll roads:** Jasa Marga's volume-to-capacity ratios, 2019, 2023, 2025.
- **The day the carpool rule ended:** a replication of Hanna, Kreindler and Olken (2017), from their public data,
  done before this study's plan; not one of its checks.
- **On screen:** the 168-hour clock; the toll ratios.
- **Hand-over:** "What do those hours cost the people stuck in them?"

## 8. What do the jams cost? (owner's question 8; T-9)
- **Result:** about {Rp} a year for a commuter who rides or drives across a city line (T-9 passes its range):
  {hours} hours of delay a year, valued at the home city's minimum wage, plus the fuel burned in queues. Summed over
  the {private commuters} who ride or drive: at least {Rp T} a year, a floor.
- **The published estimates,** each with who said it and when: Rp 65 trillion, Rp 100 trillion, Rp 71.4 trillion.
- **On screen:** the estimates on one axis beside ours.
- **Hand-over:** "Traffic costs time; it also fills the air."

## 9. What does traffic do to the air? (owner's question 9; T-10..T-13)
- **Result:** NO2 follows traffic; fine dust much less. Sundays: NO2 {T-11} of the weather-predicted weekday level
  (T-11 passes); PM2.5 on the same Sundays only {%} lower (T-12 passes).
- **Lebaran:** NO2 fell to {T-10 pooled} of the prediction, but over the Suralaya–Cilegon plants it fell too
  ({control}), so the drop cannot be put on traffic (T-10 fails its control).
- **The 2020 restrictions:** NO2 fell to {T-13 NO2}; the US Embassy's PM2.5 came out {T-13 PM2.5} of the prediction,
  not flat or higher as published (T-13 fails on PM2.5), with a wide range.
- **Link:** the 2023 emergency measures are on the air-quality page (/airquality/#measures).
- **On screen:** the ratios with their 95% intervals.
- **Hand-over:** to the answer.

## The answer
- **Restated:** the assembled headline.
- **What this cannot tell you:** boardings are not trips; the share's definitions; the 2019 share read from the
  agency's chart; the trips-a-day figure; the models' failed checks; TomTom's averages; the minimum wage as a floor;
  satellites at 13:30 and clouds; only commuters who cross a city line.
- **Misuse:** "Do not read the time or cost model's answers as your own trip: both failed their checks against what
  commuters report."
- **The hopeful fact, landed:** "One thing already works: the KRL left on time {99.3%} of the time in 2025, and
  riders are back above their 2019 numbers."

## Explore (#explore)
- **Your city's commute:** pick one of the thirteen cities and regencies: commuters, when they leave, how far, by
  what, what they pay, how many live near a frequent stop (BPS 2023 and M-A). No trip times or costs (the finder is
  off).
- **Riders month by month:** KRL since 2006; TransJakarta, MRT and LRT Jakarta since 2023.
- **The jam clock:** TomTom's 168 hours, centre or metro area.

## After the story
- **How sure we are:** T-1..T-13 with their outcomes; T-8 retired before any result; the carpool replication
  stated apart.
- **Sources,** each with its licence; the BPS notice; the word list; the colophon.
