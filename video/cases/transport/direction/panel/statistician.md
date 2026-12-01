# Statistician's review: the transport video (1 December 2026)

## 1. Verdict

**Ready after the MUST fixes.** Every spoken number matches figures.json and its record, and almost every bar and block
count is computed from the records to one scale. Eight things on screen are wrong, hand-set or misleading; none needs a
new recording.

How it was checked: all 81 lines of narration.md against figures.json (190 figures) and the records in
`cases/transport/web/src/data/revamp/` (w, timecost, access, commute, jams, jamcost, air, context); all 41 sheets; the
scene sources (scenes.js.head, scenes.body1–10.js) for where each height and count comes from.

## 2. MUST fix

**M1. time.8 (mid and end): "61 at home"; cost.3 (end): "no bus or train in the model".**
- Record: `timecost.json` `w4.ratio_distribution.shares_pct["no public-transport route"]` = 60.94, under
  `rules.max_walk_km` = 1.5.
- time.8: the In short's only label on the 61 houses is "**61** at home". It drops the condition, and it reads as "61%
  stay at home". The voice says the condition only in the last three seconds. This is the brief's second "never".
- cost.3: the 61 dark blocks are labelled "no bus or train in the model · counted as not cheaper", without the walk.
- Fix, time.8: replace the label with time.4's own: "no bus or train within a **1.5 km** walk, in the model: **61**".
- Fix, cost.3: "no bus or train within a 1.5 km walk, in the model · **counted as not cheaper**".

**M2. cost.2 (end): the two coin stacks are hand-set, and off.**
- On screen: "a day's fares" 2 coins; "a day's fuel and parking" 5 coins (3 at the pump, 2 at the barrier). In
  scenes.body7.js these are typed (`n: 2`, `n: 5`, `show: 3` then `5`). They read as data: 1 to 2.5, fuel above parking.
- Record: `timecost.json` `mc.daily_cost_rp_weighted_median`: public transport 10,000; motorbike 19,947, of which
  parking 10,000 (`rules.parking_main_rp_per_day.motorbike`). So 1 to 2, and fuel about equal to parking.
- Fix: draw 2 coins against 4 (2 at the pump, 2 at the barrier), computed from those two keys at Rp 5,000 a coin, and
  add both to figures.json. No rupiah label is needed.
- If the two medians are judged not like for like (the page review's A10: the fare median covers only trips with a
  route), then no stack: one coin drops at each payment and fades, so nothing can be counted.

**M3. jams.5 (mid and end): the Rp 3.2 million label sits on the wrong column.**
- On screen: "time, valued at the minimum wage · Rp 3.2 million a year" is pinned beside the solid amber column of
  hours (99.6 blocks, unlabelled in this line). The glass column that is the Rp 3.2 million stands apart, empty-looking
  and unlabelled.
- Why it matters: the viewer reads a tall solid stack as Rp 3.2 million (cash), and compares a column of hours with a
  block of rupiah (about 15 to 1; the record is 9.8 to 1: 3,176,861 against 323,295). This is the brief's third "never".
- Fix: pin the label to the glass column (above it or to its right; today `dx: -330` throws it left). Make the glass
  visibly glass (a pale fill). Keep "about 100 hours a year" on the hours column through jams.5 and jams.6.

**M4. time.8, cost.7, cost.8, close.2, close.3 (all frames): the speed lamp reads as half lit.**
- On screen: the speed lamp is half amber, half white, the same shape as the cost lamp. The cost lamp is half dark,
  half white, with only a sliver of teal.
- Why it matters: the video's code is full colour for a plain answer and half for "for some trips". As drawn, speed
  reads "partly no", and cost shows no teal. The answer frame (close.2-end, close.3) is the one people will pause on.
- Record: `w.json` W-4 wording "not competitive on time" (no); W-5 "competitive on cost for some trips".
- Fix: the speed lens fully amber, like lamps 2 and 3. The frost stays outside the lens (the ring and a soft halo that
  does not wash over the glass). The cost lens: its lit half clearly teal, its other half dark.

**M5. cost.7 (mid and end): the In short's first figure is hidden.**
- On screen: "**30** of all trips" is covered by "77% of the 39 with a bus or train"; only "30 of" can be read.
- Why it matters: the two figures differ only in their denominator, and the denominator of the headline one is what is
  hidden. The hundred is also gone: only the 39 blocks stand, so "30 of all trips" has no picture.
- Record: `w5.share_pct` 29.9 (all trips); 29.9 ÷ 39.06 = 76.5%.
- Fix: put the two labels on separate lines with clear space ("30 of all 100 trips" above the block, "77% of the 39
  where the model finds a bus or train" below it), and bring the 61 dark blocks back for this line.

**M6. reach.4 (mid and end): the "minimum" outline has a height nobody measured.**
- In scenes.body5.js the outline above Jakarta's bar is `ghost: F("reach_jkt") * KR * 1.5`: a closed box at 1.5 times
  the bar, which is 36.7% on the bar's own scale.
- Record: `access.json` gives 24.49 and says Mikrotrans is "never frequent"; no record says how much higher the true
  figure could be.
- Fix: no top. Draw the outline open, fading upward out of the bar (or an upward arrow) with "a minimum", so no level
  is implied.

**M7. time.5 (end): "2018: 26 to 28% of riders at stations on the region's edge arrived by online ojek (JICA)".**
- Record: `context.json` `jutpi_ojol_station_access_2018`: East line 25.9, West line 27.6, **South line 12.5**. The
  record's claim is for "the East and West lines".
- Why it matters: the label states the two higher lines as if they were all edge stations.
- Fix: "2018: 26 to 28% of riders at edge stations on the East and West lines arrived by online ojek; 13% on the
  South line (JICA)", with the South line added to figures.json. Shorter: "13 to 28%, by line".

**M8. riders.1 (mid and end): the gate counters show "2, 2" then "7" (TransJakarta) and "6" (KRL).**
- These count the beads of the animation (scenes.body3.js, the `ts` loop). They are no figure, they have no unit, and
  they stand under two system names on the word "Yes".
- Why it matters: they read as data, and say TransJakarta ahead of the KRL before any figure is given.
- Fix: no digits in riders.1; the gates only glow as beads pass. The counters first appear in riders.2 ("1", "2"),
  where a boarding is defined, and in riders.5 with their unit.

## 3. SHOULD fix

**S1. commute.3 (end): "52% have left home" under "Into Jakarta from around it · 1.5 million a day".**
- Record: `before7_pct` 51.88 is of all 4,414,974 commuters (Table 19, the Jabodetabek row), not of the 1,508,200.
- Fix: "52% of all commuters have left home".

**S2. commute.6 (mid and end): "20 public transport" has lost "taxis and ojek included".**
- commute.5 has it; the In short is the frame that is remembered. Fix: add the same small line.

**S3. riders.6 (mid and end): "626m", "841m", and no "+34%".**
- Fix: "626 million", "841 million boardings", and the "+34%" label kept from riders.4 (`w1_more_pct` 34.26).

**S4. share.8 (mid and end): the In short's bars carry no figures.**
- The voice says 23.6 and 45; the picture shows only "own 2025 target: met".
- Fix: keep "2025: 23.6% · inside Jakarta" on the bar and "equal steps: 44.7%" on the glass column.

**S5. reach.3 (end), reach.7: Bodetabek's bar and "dashed: Jakarta's height".**
- The outline is a hair-thin solid line, mostly out of frame, and from this height the 1.2% bar looks like a large
  square. The 20 to 1 comparison (24.49 against 1.2) is not readable.
- Fix: a clearly dashed outline, wholly in frame, with a lower camera at reach.3; or drop the line of the label.

**S6. reach.6 (end): Jakarta's 24.5% bar still stands beside the hundred while 92 are lit.**
- Fix: sink the bar at reach.6, or grow it to 92.4 and back at reach.7.

**S7. reach.7: Jakarta's "24.5%" is no longer marked as a minimum.**
- Fix: a small "a minimum" under the figure, as in reach.4.

**S8. time.3 (end), cost.3, cost.4, cost.5, jams.3, jams.4: the model's figures first appear with no word for the
model in the label.**
- "3% within 1.5 times", "30%", "about 14%", "about 100 hours", "about 24 minutes" stand 20 to 40 seconds before
  "rough" appears (time.7, cost.6, jams.6). Only the 61% label says "in the model".
- Fix: add "in the model" to each, as time.4 does. hook.8 could carry a small "the study's model" tag.

**S9. cost.5 (end): "with free parking · about 14%" has no denominator.**
- Record: `mc.sensitivity_W5_pct.parking_free` 13.85 is of all trips. On screen 14 are lit in the 39-block, the 61
  slid away, so it reads as 14 of 39 (36%).
- Fix: "with free parking: about 14 of all 100 trips", with the 61 back in view.

**S10. cost.4 (end): the 77% bar stands alone, with nothing to measure it against.**
- Fix: a glass column to 100% beside or around it, or drop the bar (30 lit of 39 blocks already shows it).

**S11. jams.5: whose money.**
- The hours are a motorbike commuter's (99.6). The rupiah are the mean over commuters who ride or drive
  (`t9.time_only` 3,176,861; fuel 323,295). A motorbike's own fuel is about Rp 0.24 million (99.6 h × 0.24 l × Rp 10,000).
- Fix: add "a commuter who rides or drives" to the rupiah labels, as the page words it.

**S12. air.3 (mid): the Sunday road keeps one vehicle in six (`k % 6`), a hand-set thinning.**
- No record says Sunday traffic is a sixth. It thins at the same moment as the veil, which leans towards "traffic
  causes it" one line before air.4 corrects it.
- Fix: thin the traffic as the line begins and the veil a beat later on "26"; keep about half the vehicles, or take
  the ratio from TomTom's week in `jams.json` (Sunday against midweek).

**S13. air.3: "113 Sundays, 2019 to 2026".**
- These are the Sundays with a usable satellite reading (the plants' box has 199). Fix: "113 Sundays with a reading".

## 4. Notes

**Checked and right; keep.**
- Every spoken number agrees with its record: 4,414,974; 51.88; 79.02 and 19.52; 63.27 (2019); 34.26; 23.63 and 44.68;
  12.27; 24.49 and 1.2; 92.4 and 91.5; 3.05, 60.94, 2.21; 29.9, 76.5, 13.85; 59.8 and 120.5; 99.6 and 23.9; 25.84 and
  8.27; 56.56 and 149.7 million.
- Bars to one scale, computed from the records: riders (626 against 841 million, and the six pieces of the rise); the
  staircase and yearly bars (one `KS`; the glass column at 44.68; the target line at 23.01 under 23.63); the model against
  BPS in five bands for time and for cost; the two cars (60% longer); the week of 168 hourly columns from TomTom; the
  100 hour blocks and 250 day tiles; the Sunday bar (0.74); fine dust inside its bracket (0.846 to 1.109);
  TransJakarta 265 against 414 million.
- Block counts match: 79, 20, 1; 60 of 100 bays; 24 of 100 trips, split 12, 10, 2; 24 and 1 of 100 residents; 92; the
  race's 3, 14, 34, 39 and the 61; 30 lit, 9 dearer, 61 with no route; 14 with free parking. The code throws if a count
  drifts from its record.
- The five "nevers":
  - Jakarta and Bodetabek are never "alike": both figures are on screen wherever one is.
  - The 61% has its 1.5 km walk at time.4; M1 covers the two places it is missing.
  - The jam cost is shown as hours first, rupiah only as labels, split into time and fuel; M3 is the one fault.
  - NO2: "a Sunday cannot single out traffic" and "the Lebaran test: failed" are both on screen, and the plants' 8%
    stands beside Jakarta's 26%.
  - No one's own trip: said and shown at time.7 and close.4; close.7 credits BPS's survey for a city's figures.
- Like for like, handled well: "trips inside Jakarta" on the agency's plaque against "60% of the region's trips";
  "opened April 2019, December 2019, August 2023" on the three new lines; "each colour's vehicles are illustration";
  "within 500 m in a straight line" in the credit of the 92% check.

**For the record, no change asked.**
- "Few people" for Jakarta rests on 24.49 against a 25% line; the study's check grid gives 25.97. The video says
  "a minimum", which is the honest caution.
- The airport train's 2019 figure is the operator's round 2 million; it is 0.3% of the total.
- The time test failed by a narrow margin (largest gap 8.11 points against a mark of 7); the cost test by a wide one
  (4% against 23%). "Rough" for both is fair.
