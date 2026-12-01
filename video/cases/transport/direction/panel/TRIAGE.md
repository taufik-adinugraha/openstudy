# Transport video: the panel's findings, sorted (1 December 2026)

The five reports in this folder were read in full: motion, statistician, editor, viewer and indonesian. All five say
"ready after the MUST fixes".

**No spoken line changes.** Every spoken number matches its record (checked by the statistician and the editor). The
approved words stay as they are; every fix is on screen.

The main session checked the findings that rest on data:
- The coin stacks are typed: `scenes.body7.js` `n: 2`, `n: 5`.
- The two daily medians are not like for like. `timecost.json`: the fare median, 10,000, covers only trips with a fare
  (page TRIAGE A10). The motorbike's, 19,947, covers all trips and includes Rp 10,000 of assumed parking.
- The "minimum" outline is typed at 1.5 × Jakarta's bar.
- The JICA record gives the South line 12.5%.
- The PM2.5 record ends 2025-11-04 (`air.json` `window.pm25_last`).
- The flow widths are computed from the data (`scenes.body1.js` line 46), but too thin to tell apart.

Reviewer codes: mo = motion, st = statistician, ed = editor, vi = viewer, id = indonesian.

## A. Must fix (all)

**A1. The 61% always carries its condition** (all five reviewers).
- time.8 (mid and end): the label reads "no bus or train within a 1.5 km walk, in the model: 61", time.4's own wording.
- cost.3: "no bus or train within a 1.5 km walk, in the model · counted as not cheaper".
- Read the 1.5 from `timecost.json` `rules.max_walk_km`, through figures.json.

**A2. The lamps say the answers** (mo M3, st M4, ed M2, vi M3; ed S2, ed S12, mo S6).
- **Speed:** the lens is fully amber. The frost is only the outer ring and a soft halo that does not wash over the
  glass.
- **Cost:** the lit half is the same teal as the riders lamp, and the other half is dark.
- **"rough"** sits under both the speed and cost lamps wherever they show: cost.7, cost.8, close.2, close.3.
- **Unlit lamps** have no pale highlight that reads as lit.
- **The white pointer** on the next lamp (commute.7, share.9, time.1) is dimmer than any lit lamp.
- Check every frame that shows the gantry: time.8, cost.1, cost.7, cost.8, close.2 and close.3.

**A3. jams.5: the jam cost is not a stack of cash** (mo M16, st M3, ed M3, vi M5).
- Pin "time, valued at the minimum wage · Rp 3.2 million a year" to the glass column, above it or to its right; today
  `dx: -330` throws it left.
- Make the glass visibly glass, with a pale fill.
- Keep "about 100 hours a year" on the hours column in jams.5 and jams.6.
- Remove the leftovers from this shot: the white pillar and the tower.

**A4. cost.7: both answers readable** (st M5, mo M14, ed M4, vi M6).
- "30 of all 100 trips" goes above the block, and "77% of the 39 where the model finds a bus or train" below it, with
  clear space between.
- Bring the 61 dark blocks back for this line, so the hundred is in the picture.

**A5. cost.2: no countable coins** (st M2, ed M5, vi M4).
- The two medians are not like for like (see above), and the line describes the comparison, not its result.
- So no stacks: one coin drops at each payment (the fare gate, the pump, the parking barrier) and fades. Nothing can be
  counted.
- Coins are discs, not slabs (mo S12).

**A6. reach.4: no implied level** (st M6, mo M9).
- The "minimum" outline has no top: it fades upward out of Jakarta's bar, or an upward arrow carries "a minimum".
- Shorten the Mikrotrans card to two lines, "Mikrotrans: neighbourhood minibuses · frequency not known" and "4,681 of
  7,819 stops", and move it clear of the grid.
- Show the minibuses and their stops as DIRECTION.md asks, in grey.
- reach.7: Jakarta's 24.5% is still marked as a minimum (st S7).

**A7. time.5: the JICA figure by line** (st M7, ed S7).
- "2018: 26 to 28% of riders at edge stations on the East and West lines arrived by online ojek; 13% on the South line
  (JICA)".
- Add the South line, `context.json` `jutpi_ojol_station_access_2018`, to figures.json.
- Give it a source strip, as every other figure has.
- air.7's ITB figure gets a source strip too.

**A8. riders.1: no digits on the gates** (st M8).
- The gates glow as beads pass.
- Counters first appear in riders.2, where a boarding is defined, and in riders.5 with their unit.

**A9. "The hundred" is defined on screen** (vi M1).
- commute.4: "100 houses = every 100 commuters", a standard-size card.
- Wherever the hundred is counted (commute.6, reach.6, time.8, cost.7), the label says "of every 100 …" or "of the
  hundred".

**A10. "The model" and "failed its test" are explained on screen** (mo M10, mo M12, vi M7).
- **time.1:** a standard-size card, "The study's model: timetables and roads, run for every commuter's trip". Use a
  closer three-quarter view.
- **time.7 and cost.6:**
  - the model's bars in frosted grey (the "rough" material), the survey's in a calm neutral, never royal blue;
  - label the first band's two values, from figures.json, and glow the gap: speed "18.5% against 25.8%", cost "4%
    against 23%". Check both against the records before writing them;
  - dim the other bands;
  - clear the leftovers behind them, and move the legend off the gantry.

**A11. air.6: the monitors' dates** (id M2, mo M17).
- The plaque and its source line read "readings December 2018 to November 2025", from `air.json` `window`.
- Tilt the camera so the monitor and its beam are whole.

**A12. The motorbike reads as a motorbike** (mo M1).
- Rebuild it with two visible wheels, a slim body, a handlebar, a round headlight and a seat step. Amber only on the
  body panel.
- Check it in the reach.8 close-up and in the pack in commute.4.

**A13. The first lamp lights where it can be seen** (mo M4, ed S1).
- riders.6 ends with the gantry three-quarter on and the lamp faces to camera.

**A14. The staircase is not a royal-blue wall** (mo M5).
- Dark frosted glass: navy at 25 to 35% opacity, with only the top edges lit. The 2029 platform is pale, not white.
- share.5: pull back so the 2025 bar, its glass column and the target line fill no more than half the frame.
- Keep the staircase clear of the brand mark.

**A15. Labels cut, hidden or colliding**
- share.3-end, share.4-end, share.5 (mo M6, ed S10): the target card goes right of its column, with a leader.
- reach.3-mid: Jakarta's bar and its "24.5%" in frame (mo M9).
- cost.1-end: the three props at about 300 px, across the middle (mo M13).
- cost.3-mid: the 30% label above the block (mo M14).
- jams.2-mid and jams.4: no words on the source strip or on amber (mo M15).
- close.6-mid: "the 2019 level" inside the margin (mo M19).
- air.3-end: the bars' floor above the strip (mo M17).
- air.6-mid: "a weekday" off the strip.
- The source strip crosses objects in many frames (mo S19). Lift objects above it.

**A16. share.9: the stop that is too far** (mo M7).
- One house at the left third, the stop at the right third.
- The dotted walk from the door stops short, with the label above the gap.

**A17. The reach map at close range** (mo M8).
- Darken and cool the night lights under the grids to about 45%, or keep the camera high enough that the lights stay as
  points.
- Use the house model for the hundred, not cubes.

**A18. The race can be seen** (mo M11).
- Move the camera so the towers are behind the pack in time.3 and time.6.
- The 3 that keep up show as teal vehicles with a pulse ring, with "3%" beside them on a full-opacity card.
- time.6 shows the 39 lined up.
- Space the dial ticks ("1x" and "1.5x") and move the count line clear of the needle.
- cost.8 starts its pull-back clear of the tower.
- The leftover dial in time.4, time.5 and time.7-mid goes (mo S11).

**A19. The air instruments** (mo M17).
- air.2: Sentinel-5P flies through the upper middle with its trail, exposure down so the panels show (the owner's
  rule: a polished, real-looking craft).

**A20. The commuter flows** (mo M18, hook.5-end and commute.3).
- Widths are in proportion to `n` on a scale wide enough to see: linear, not square root, with a larger range.
- The Depok to South Jakarta arc brightens when its callout appears.
- The callout is anchored to that arc with a leader.

**A21. The opening's three teasers** (mo M20).
- Each suggestion gets its own picture in the right half at about 300 px:
  - hook.2: two headlights pulling out side by side;
  - hook.3: a coin dropping at a fare gate and a pump counter running;
  - hook.4: a queue of tail lights under the sweeping clock.
- Clear each before the next.

## B. Should fix, all (labels, caveats, local detail)

**Labels and caveats**
- **st S1, ed S3:** commute.3, "52% of all 4.4 million have left home by 6 am", not under the 1.5 million card.
- **st S2:** commute.6, "20 public transport (taxis and ojek included)".
- **st S3, ed S9:**
  - riders.5–6 show "+34%" with the unit: "626 million → 841 million boardings a year".
  - The blue slabs are labelled.
- **st S4:** share.8, the In short's bars carry their figures.
- **st S5:** reach.3, reach.7: Bodetabek's bar is labelled; "dashed: Jakarta's height" is legible.
- **st S6, ed S15:** reach.6, "92 of the hundred" is anchored to its grid. Jakarta's 24.5% bar is dimmed while the 92
  are lit.
- **st S8:** the model's figures carry "in the model" at their first showing: time.3, cost.3 to cost.5, jams.3, jams.4.
- **st S9:** cost.5, "with free parking: about 14% of all trips".
- **st S10:** cost.4, the 77% bar has the 39 beside it.
- **st S11:** jams.5, "whose money": the label says the time is each commuter's, valued at the minimum wage.
- **st S12:** air.3, the thinning of the Sunday road follows the record's ratio, not `k % 6`.
- **st S13:** air.3, "113 Sundays, 2019 to 2026", from the record.
- **ed S4:** commute.5, the plate says "about 20%" as the voice does, with 19.5 kept in the source line.
- **ed S6:** reach.1, the rail lines are dimmed to half, with only the frequent stretches lit.
- **ed S8:** jams.7, "+60% in the centre", and the white bar named.
- **ed S13:** close.5, the glass and solid code matches riders.4 (glass = 2019, lit solid = 2025).
- **ed S14:** commute.3 and reach.3, "Bodetabek" assembled from the highlighted Bo-De-Ta-Bek.

**Local detail (indonesian)**
- **S1:** riders.4, "counted from April 2019" and "counted from December 2019", as the record is; "opened August 2023"
  stays.
- **S2:** the airport train's sign reads "KA BANDARA" with the gloss kept.
- **S3:** the agency plaque reads "JAKARTA'S TRANSPORT AGENCY (DISHUB)".
- **S4:** hook.5's card reads "cross into another city or regency (kota or kabupaten)". The voice keeps "district".
- **S5:** road lane dashes are white.
- **S7:** the Mikrotrans plaque says "free", if the record or a context fact says so; otherwise leave it out.
- **S8:** reach.5 draws an angkot and a local bus in grey beside the "ANGKOT" plaque.
- **S9:** share.6 glosses "bajaj: a three-wheeled taxi".
- **S10:** see A1.
- **S11:** commute.2 tags Depok and South Jakarta.
- **S13:** the look-up pins show one city per pin.

**Look (mo)**
- S4: commute.5, the gloss has a backing, and the train is clear of the subtitle.
- S7: the lamp names sit on one line.
- S8: hook.10's chips are clear of the lights.
- S9: share.6–8, vehicle labels at standard size.
- S12: coins (A5).
- S16: lit windows in the towers.
- S17: close.1's stray wireframe goes; "million boardings a year" is anchored.
- S18: the roofs move from brick red toward a warm grey-brown (the video promises never red).

## C. Should fix where cheap

- mo S1: thin-band compositions in riders.1–3, riders.7 and time.2.
- mo S2: distinct models for the bus, KRL, MRT and LRT.
- mo S3: buses showing through the houses in commute.4.
- mo S5: riders.4–5 overlaps.
- mo S10: reach.5–7 vehicles.
- mo S13: large saturated orange, as in jams.1 and the hours column.
- mo S14: one meaning for blue.
- mo S15: the air layers told apart; air.4 given motion.
- id S6: a small Monas in the skyline.
- id S12: the Lebaran rays along the real roads out (east, west and south-east), not into the hills.

Not done is fine; say which and why.

## D. For the owner

None. No spoken word changes, and no rule or pass mark is touched.
