# News editor: story, clarity and accuracy (1 December 2026)

Read: narration.md against all 41 sheets (panel-1 to panel-41), the staging story and article text, TRIAGE.md,
figures.json, the records in `cases/transport/web/src/data/revamp/`, and `scenes.js` where a frame needed its cause.

## 1. Verdict

**Ready after the MUST fixes.** No spoken line is wrong: every number said matches its record and the fixed pages. The
faults are five places where the picture says something different from the line, three of them in "In short" frames.

## 2. MUST fix

**M1. time.8 (mid and end, the "In short"): the label "61 at home".**
- Wrong: the plate on the houses reads "61 at home". The line says "for 61 percent, the model finds no bus or train
  within a 1.5 kilometre walk". The picture says 61 of a hundred commuters stay home.
- Why it matters: this is the one frame of the chapter most likely to be screenshotted, and it carries 61 without its
  condition, which the brief forbids. time.4 has it right ("no bus or train within a 1.5 km walk, in the model: 61%").
- Fix: `scenes.js` line 1355, replace `" at home"` with the time.4 wording: "**61** no bus or train within a 1.5 km
  walk, in the model" (widen the plate to about 420).

**M2. time.8, cost.1, cost.7, cost.8, close.2, close.3 (mid and end): the speed lamp reads as half lit.**
- Wrong: inside its frosted ring the fourth lamp shows half amber, half white (crops of time.8-mid, cost.7-mid and
  close.2-end all show a clean diagonal split). The fifth lamp shows half teal, half white. The two look like the same
  kind of answer in two colours.
- Why it matters: half is the lamp grammar for "for some trips". The line says "On speed, no". The code sets the speed
  lens to a full amber disc (`LANS[3] = "amber"`, share 1), so the white half is the frost halo or ring covering it, not
  the intent.
- Fix: the speed lens must show a full amber disc like lamps two and three, with the frosted ring outside it. Pull the
  halo back or behind the lens (`FROST` halo at `on: 0.55`, size 9) until the whole disc is amber in close.2-end; keep the
  cost lens visibly half. Check the two side by side in close.3-end.

**M3. jams.5 (mid and end): "Rp 3.2 million a year" sits on the solid gold column.**
- Wrong: the label "time, valued at the minimum wage · Rp 3.2 million a year" is anchored to the glass column but
  shifted 330 px left (`dx: -330`, line 1578), so it lands on the amber column of hours. That column is drawn as thin
  stacked gold slices, the same look as the coin stacks in the cost chapter. The glass column beside it renders as an
  empty dashed outline.
- Why it matters: a still of this frame is a tower of gold coins labelled Rp 3.2 million. That is the jam cost as cash,
  which the page review removed (TRIAGE A8) and the brief forbids. The line says "nearly all of the cost is time, not
  money paid out".
- Fix: put the rupiah label on the glass column (dx about +60, to its right, or above it), make the glass fill visible
  (it reads empty now), and give the amber column its own label in this scene, "about 100 hours a year", as jams.7 has.

**M4. cost.7 (mid and end, the "In short"): the two answers collide.**
- Wrong: the plate "77% of the 39 with a bus or train" covers the plate beside it, which shows only "30 of". The line
  says both: "about 30 percent of all trips, and about 77 percent where the model finds one".
- Why it matters: the chapter's short answer loses its first number, and the 77% stands alone, the flattering one.
- Fix: stack the two plates, 30 above 77, each whole: "**30** of all 100 trips" and "**77%** of the 39 where the model
  finds a bus or train".

**M5. cost.2 (end): the coin stacks say more than the record.**
- Wrong: the fares tray holds one visible coin (two in code, `n: 2`), the fuel-and-parking tray five (`n: 5`). The
  record's typical day is Rp 10,000 by bus or train against Rp 19,947 by motorbike (`timecost.json`
  `mc.daily_cost_rp_weighted_median`), half, not a fifth or two fifths. The staging page adds that the bus figure covers
  only trips with a route.
- Why it matters: stacks of coins are counted. The viewer sees the bus as five times cheaper seconds before hearing
  "no more on about 30 percent". It also understates parking: Rp 10,000 of the motorbike's Rp 19,947 is parking, yet in
  cost.5 parking is one coin of five while the line says "the answer turns on parking".
- Fix: two coins against four, each coin Rp 5,000 (2 fares; 2 fuel plus 2 parking), with the second fares coin landed
  before the line ends. At cost.5 the parking gate then takes two of the four away.

## 3. SHOULD fix

- **S1. riders.6 (mid, end):** the first lamp ever to light is seen edge-on, a teal dot. This is where the viewer learns
  the lamp grammar. Fix: face the gantry as in share.8 for the last two seconds of the "In short".
- **S2. commute.7-end, share.9-end, time.1-end:** the white pointer on the next lamp is the brightest lamp on the
  gantry, brighter than the answered teal and amber ones, and at time.1-end it flares as the voice says "No". It reads
  as lit. Fix: drop the pointer's rest level (0.45 to about 0.2) and let the lamp's name plate carry the pointing.
- **S3. commute.3 (end):** the card says "Into Jakarta from around it · 1.5 million a day" and the clock says "52% have
  left home". The 52% is of all 4.4 million commuters (BPS Table 19), not of the 1.5 million. Fix: clock label "52% of
  all commuters have left home".
- **S4. commute.5 (mid, end) against commute.6:** "19.5%" on the plate while the voice says "about 20 percent" and the
  next frame says "20". Fix: "about 20%" on the plate.
- **S5. hook.5 (end):** the card says "city or regency" while the voice and subtitle say "city or district"; regency is
  not explained until commute.2. Fix: card "cross into another city or district".
- **S6. reach.1 (mid, end):** every rail line glows across the whole region while the voice says "Few people can". The
  card says "the region's train stations" but not that most are not frequent. Fix: dim the lines to half, keep the
  station points, and card "every train station, frequent or not".
- **S7. time.5-end and air.7-end:** two outside facts with no source strip. time.5 shows "(JICA)" only, under the
  race's strip; air.7 shows "ITB, 2026" and no strip. Fix: strips "JICA, JUTPI 2, Annex 02 (2018 survey)" and "ITB with
  ViriyaENB, reported by Katadata, 20 August 2026", as the article credits them.
- **S8. jams.7 (mid, end, the "In short"):** "+60%" has no place and the white bar no name. Fix: "+60% in the centre"
  and "empty roads" on the white bar.
- **S9. riders.5 and riders.6:** the row of blue slabs left of the glass cube has no label; "626m" and "841m" can read
  as metres. Fix: label or remove the slabs; write "626 million" and "841 million" as riders.4 does.
- **S10. share.5-end:** the plate "the agency's 2025 target: 23.01%" sits on the 2024 bar, under "2024 22.2%". Fix:
  anchor it to the thin line on the 2025 bar.
- **S11. cost.3-end:** "no bus or train in the model" on the 61 dark tiles. Fix: "no bus or train within a 1.5 km walk,
  in the model", the same words as time.4.
- **S12. cost.7, cost.8:** both lamps carry a ring but only cost has "rough" under it. Fix: "rough" under speed too, as
  in close.3-end.
- **S13. close.5 (mid, end):** 2025 is a translucent glass column here; in riders.4 glass meant 2019 and the lit solid
  bar meant 2025. Fix: 2025 solid and lit, 2019 the dashed glass.
- **S14. commute.3 and reach.3:** Bo, De, Ta and Bek are highlighted in the place names but the assembled word is not
  on screen at commute.3. Fix: a small card "Bo·De·Ta·Bek: the cities and regencies around Jakarta", or no highlight
  until reach.3.
- **S15. reach.6-mid:** "92 of the hundred" floats on the map well below the grid it counts. Fix: anchor it to the
  grid.
- **S16. jams.2-mid, air.6-mid:** the axis word "noon" lies across the source strip; "a weekday" sits on it. Fix: lift
  both clear of the strip.

## 4. Notes: what works and must be kept

- **The opening** answers what and why in 26 seconds (the question, 4.4 million a day, five tests set first) and the
  three teasers hold their payoff: no lamp is lit before riders.6, and hook.8-end shows the houses that stay without a
  number.
- **Each "In short" says its answer in words beside the lamp** ("riders: yes", "share of trips: no · behind the path to
  60%", "few people", "speed: no · by a model that failed its test", "cost: for some trips"). share.8 carrying "own
  2025 target: met" in the same frame as the amber lamp is exactly right.
- **The five things never to suggest**, checked in every frame:
  - Alike: never. reach.3 and reach.7 show 24.5% and 1.2% together, with Jakarta's height dashed over Bodetabek's bar.
  - 61% without its condition: only time.8 (M1) and, without the number, cost.3 (S11).
  - Jam cost as cash: only jams.5 (M3). "91% is time, not money paid out" and the split are there.
  - Traffic causing NO2: never. air.4 ("a Sunday cannot single out traffic", 8% beside 26%) and air.5 ("the Lebaran
    test: failed · NO2 fell over the plants too") are the best frames in the video; air.8 repeats the failure.
  - Anyone's own trip: never. time.7 "no one's own trip", close.4 "what this cannot tell", close.7 "Your city's
    commute, from BPS".
- **Nothing stale against the fixed pages.** On screen and matching staging: 4,681 of 7,819 Mikrotrans stops, 92.4%
  credited to the transport agency with the study's 91.5%, the agency's own 23.01% target met, trains and TransJakarta
  12.3%, TomTom published 21 January 2026 and "city-centre zone", 113 Sundays for NO2 and 49 for fine dust, "from 15%
  lower to 11% higher", "not counted: buying or servicing the motorbike; an ojek to the station".
- **Terms are explained on screen at first use:** BPS, commuter, regency (kabupaten), ojek, boarding, the six systems,
  frequent stop, Mikrotrans, angkot, door to door, NO2, Lebaran, PM2.5. The video stands without the site.
- **Bars checked to scale** in the frames or the code: 626 against 841 million, 23.6% against 44.7%, the TomTom pair,
  NO2 midweek against Sunday, TransJakarta 265 against 414 million.
- **The close** ends on the two hopeful facts from the study's own records (+57%, 150 million more; the share above its
  2019 level in 2024), then the look-up and the end card with the BPS line.
- **For the render date:** the opening and end card say "Made November 2026"; it is December now. The page states
  "no bus or train trip: no stop within a 1.5 km walk, or a trip of more than 4 hours" for the 61%; the video's shorter
  wording matches the page's short answer and the approved line, so it stands.
