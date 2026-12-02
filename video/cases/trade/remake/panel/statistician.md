# Trade video: the statistician's report (2 December 2026)

Seen: all 34 contact sheets in order with the narration, 14 full-size frames, the audit frames of hook.6 and palm.1.
Checked against: `cases/trade-complexity/data/checks/TR-*.json`, the page's exports in `web/src/data/revamp/`
(claims, fuel, nickel, history, kpi), `data/revamp/inputs/muv/muv.csv`, the spec, and the scene code where a height or a
count could not be measured from a still (`video/cases/trade/scenes.body*.js`). Stills only: no motion, no sound.

## 1. Verdict

Not ready to render yet, but close: three fixes, all on screen, none needing a new recording. Every spoken number and
every number on a label that I checked equals its record, and the bars, tiles, tanks, tags and hats that carry a count
or a height are built from the figures and start at zero. What is wrong is (a) "more than five times" shown with no
word that it is in each year's dollars, when the study's own constant dollars give 4.8 times; (b) coin stacks for the
log ban whose sizes no source gives; (c) a sum on the oil bill that does not add up to the bill's own change.

## 2. Findings

### MUST

**M1. ore.4 (6:10–6:26), hook.8 (0:49–0:55), ore.6: "more than five times" holds only in each year's dollars, and
nothing on screen says so.** *label*
- Record: TR-4a, V_before US$5.786 bn, V_after US$32.041 bn, ratio 5.54, both in current dollars.
- With the study's own deflator (the World Bank MUV index the next chapter uses, `inputs/muv/muv.csv`: 97.3, 101.9,
  99.5 for 2017–2019; 114.1, 115.1, 116.1 for 2023–2025), the yearly means are 5.79 and 27.83 in 2010 dollars: **4.80
  times**, below five. (My sum from `claims.json` series.chain and muv.csv.)
- Ninety seconds later net.2 puts "in constant dollars" on screen, so a viewer will take both chapters as the same
  kind of dollar. graph.2 already does this right ("in each year's dollars").
- Frames: `frames/ore.4_376.5.png`, `ore.4_379.5.png`, `ore.5_397.5.png`.
- Fix: add "in each year's dollars" to the two value plates of ore.4/ore.5 (and under "5.5 times"); the spoken line
  can stay, since it is true as worded in current dollars.

**M2. history.6 (2:22–2:32): the coin stacks give sizes that no source gives.** *picture*
- `frames/history.6_148.5.png`: the mill's tray holds about 16 countable coins in two stacks; "government" about 20
  and "log producers" about 18. The picture says the loss was more than twice the mill's income, and that each of the
  two lost more than the mill earned.
- Record: `history.json`, Kurniadi and others (2026): "a net loss, because the processing industry's income did not
  make up for what the government and the log producers lost". No amounts. The code agrees: `scenes.body2.js` line
  105 "(no figure on any coin)", and the gap's height is typed (`h: 22 * 0.052`, line 120).
- In chapter 8 a coin is half a percent of duty and in chapter 9 a coin is US$1 billion, so the viewer has been
  taught to count coins.
- Fix: draw the two sides as plain unmarked blocks or outlines that cannot be counted, with a small label "amounts not
  given in the article · not to scale"; or stack only one tray lower than the other with no separate heights for the
  government and the log producers.

**M3. bought.2 (11:34–11:38): the two effects on screen do not add up to the bill's change.** *label*
- `frames/bought.2_697.5.png`: "2008 to 2025 · more bought added US$17.4 billion to the bill; prices took US$9.7
  billion off". A viewer subtracts and gets a bill US$7.7 bn higher.
- Record: `fuel.json` tr2b.whole: V +17,358, P −9,703, **remainder −5,473**, change **+2,182** (US$ million). The bill
  went from US$30.6 bn (2008) to US$32.7 bn (2025); the coin column of bought.1 shows exactly that, two coins more.
  The spec's rule says "the remainder is reported".
- Fix: one more line on the same tag: "the bill itself: US$30.6 → 32.7 billion (the two effects overlap by US$5.5
  billion)", or drop the two amounts and keep the tonnes.

### SHOULD

**S1. ore.5 / ore.6: the bar is cut at 78% of the dollar rise, but 78% is a share of growth in logs.** *picture*
- TR-4a's rule: share = ln(Q2/Q1) ÷ ln(V2/V1) = 0.784. Cut in dollars, the same split is 62% (volume first) to 90%
  (volume last); in constant dollars the log share is 85%. "Mostly more nickel" holds on every reading; the exact cut
  of the bar does not.
- The wording is the spec's allowed wording, so the spoken line stays. Fix: under "78%" add "of the growth, in rates";
  or soften the cut (a hatched band between 62% and 90%).

**S2. said.2–said.3, said.7, hook.9: "matches a BPS count" with eleven kinds of count, some of them not nickel.**
*label*
- `claims.json`: the 18 matches use 11 different counts (`figures.json` matched_counts). Eight of the 18 match only a
  count that holds all iron and steel (chapter 72, "all of chapter 72 plus 7501", "the nickel chain with all iron and
  steel"). Two of the 27 scored figures are ratios ("19 times", "414 times"), not dollar amounts.
- With that many gauges 5% wide, a match is easier than "a BPS count" suggests, and "figures for nickel exports …
  match the records" will be heard as "the nickel figures were right".
- The rule is decided; the label can say what it is. Fix: on said.3's tag, "18 match one of BPS's counts (11 kinds; 8
  of the 18 only with all iron and steel counted in)".

**S3. said.1–said.3: where the other 96 claims went.** *label*
- "123 claims … All were set beside the same records, by one rule" then "27 could be scored". Record: 153 figures in
  123 claims; 39 are nickel export values (27 scored, 12 not); 114 are other figures the 5% rule does not apply to.
- Fix: a tag as the 27 tags come forward: "of 153 figures, 39 are nickel export values; 27 name a year and can be
  scored".

**S4. hook.9 (1:01–1:08): tags of different years shown as "differ by billions".** *picture*
- `frames/hook.9_064.5.png`: 1.1 (a 2014 figure) hangs beside 20.8 (2021), 0.09 beside 27.8; no tag shows its year.
  Most of the spread on the wire is growth over eleven years, not disagreement. The point the chapter pays off is
  two figures for the same year (said.4: 9.7 and 34, both 2025).
- Fix: light only the 2025 tags (9.7, 34, 40) while "differ by billions" is said, or print the year on each tag.

**S5. net.5 (8:01–8:05): two rises with no years.** *label*
- `frames/net.5_484.5.png`: "ore processed, million tonnes 176 → 314, +78%" and "nickel mined +12.6%". Both are 2024
  to 2025 (TR-4b O_mt 176.08 → 313.67; USGS 2.31 → 2.60 Mt, the 2025 value an estimate). 2023 was 175.62, so the
  jump is one year's.
- Fix: "2024 → 2025" on both plates; "(2025 estimated)" on the USGS one.

**S6. graph.4 (4:58): a year plate reads 2022–2024 over numbers that belong to no window.** *picture*
- `frames/graph.4_298.5.png`: "China 22.2%", "Japan 9.2%" under "2022–2024". Record (TR-N2): 25.5% and 7.3%; the
  2000–2002 values are 5.9% and 18.5%. I take it the numbers are counting up while the plate has already changed (a
  guess from stills; 3 s later they read 25.5% and 7.3%).
- Fix: change the plate when the numbers land, or cut the numbers to their final value.

**S7. ore.5 (6:28–6:38): "more nickel shipped" is nickel mined.** *label*
- Q is USGS mine output, not exports; the small caveat "counted as nickel mined, not the nickel in each shipment" is
  on screen but far smaller than "MORE NICKEL SHIPPED 78%". TR-4a also reports that in product tonnes the share is
  negative (−0.17).
- Fix: make the plate read "more nickel (as mined) 78%", keeping the caveat.

**S8. hook.6, today.2–today.3: sold is FOB, bought is CIF.** *label*
- 283 against 242 and the 38% and 44% decks compare values on two bases (BPS exports FOB, imports CIF, as
  figures.json says). The difference is a few percent and changes no statement.
- Fix: add "(imports include freight and insurance)" to the hook.6 credit.

### NOTE

- **N1. history.8s:** the deck that meant "one container, 1% of exports" is now four equal bands of 25 (rubber, oil,
  factories, a mix). Equal bands are not shares; the "IN SHORT" tag could say "four periods".
- **N2. net.6:** the minister's 220 Mt is applied to 2023 only; the bracket is right for that (3.13), and the 2025
  bracket (3.58) is right. Both brackets sit at the right heights against the 3.3 line (`frames/net.6_505.5.png`).
- **N3. bought.1, bought.2:** the oil bill over 2008–2025 is in current dollars too; "in each year's dollars" in the
  "a coin: US$1 billion" line would match M1.
- **N4. palm.3:** shares "by weight" cover only BACI flows that carry a quantity (TR-3a: 21% of Indonesia's and 27% of
  Malaysia's value has none); the value version gives the same answer (D 31.7 against 33.1). No change needed.
- **N5. graph.5:** "72%" is by value (TR-N3 stage 1, BACI), beside MHP's "99.9% (BPS)" in gain.1; both are labelled
  with their source, neither says "by value".
- **N6. end card and hook.6:** "data 1962 to September 2026" is right for what is shown (the World Bank series starts
  in 1962); `figures.json` data_from and narration.md's on-screen note still say 1995.
- **N7. rice, bought.4:** BPS's own table 1043 gives 450,734 t for 2025 against 454,158 t from the monthly lines;
  both show as 0.45.

## 3. What works, and must not be lost

- Every figure comes from `figures.json`, and heights and counts are computed from it in the scenes (5.5 and 3.8
  times, the split, the three R bars with the lines at 1 and 3.3, rice, the tankers' lengths 1.58 on screen against
  1.56, 24 lit containers, 18 teal and 9 white clips, 10 of 40 slots, 14 price tags and 3 tankers on the right years
  2013, 2019, 2024).
- Zero baselines everywhere; glass for "before", lit for "after".
- The honest limits on screen: "after the change; not shown to be caused by it", "not a bloc, an agreement or a
  policy", "this grouping changes with the method's setting", "in each year's dollars" (graph.2), "by export value
  alone, 23rd → about 26th", "not subtracted: Indonesian coal burned by smelters; profits paid abroad", "the test
  needed 40 quarters · it had 10", the frosted ring and both brackets on TR-4b, "all cells, with nickel in them or
  not".
- "After", never "because", in every nickel and palm oil line.

## 4. What I could not check

- Motion: whether counters, pulses (72 of 100 to China), lanes "as wide as their share" and the price tag's swelling
  are in proportion while they move.
- Exact pixel heights in perspective views; where it mattered I read the scene code instead.
- The hard hats (130, then 426) and the 123 tags: taken from the code and figures, not counted on screen.
- The primary sources themselves (BPS tables, USGS, ESDM reports, the journal article): I checked the video against
  the study's records, not the records against their sources.
- The unlabelled sizes in today.4 (coal heap, gas sphere, the two tanks): no number is attached, so nothing to check.
