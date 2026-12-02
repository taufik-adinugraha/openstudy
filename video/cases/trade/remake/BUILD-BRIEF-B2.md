# Trade video: the builder's brief, stage B2, chapters 5 to 7 (2 December 2026)

## Where the video stands

- **Stage B1 and its fix round are done.** The main session looked at every frame of
  `qa/sheets/b1fix-01.jpg` to `b1fix-23.jpg` and accepts them, except for the three leftovers below. All 23 items of
  `remake/STYLE-CHECK-B1.md` hold.
- **The tools, the limits and the owner's picture rules** are those of `remake/BUILD-BRIEF-B1.md`; read its "Tools",
  "Throughout" and "Limits" sections again. Keep `BUILD-NOTES.md` going under a new heading, "Stage B2".

## First: three leftovers in chapters 1 to 4

1. **graph.5: the wrong rings.** The rings are built in `scenes.js.head`, around the line
   `const ST2 = F("n3_stage2")`.
   - The direction draws China's lithium-ion cells as hollow rings, plus fainter rings for stainless steel from
     China, Taiwan and India. The code also draws Taiwan's and India's lithium-ion cells as full rings.
   - India's cells go to Indonesia (9.1%). In x315_2 and at the end of graph.5 (b1fix-21, b1fix-22) they run up
     Indonesia's own thread as a column of rings, so something seems to travel on Indonesia's nickel stream, just as
     the line says the records cannot follow it.
   - Keep the lithium-ion cells for China only.
   - Then check that the plate "trade records cannot follow…" stands clear of the names.
2. **graph.4: the numbers lag the counter** (076).
   - The counter already reads 2022–2024 while the threads still carry 5.9% and 18.5%. Change the numbers together
     with the widths, over the same 1.8 s.
   - Name the two threads on their plates: "Japan 18.5%" and "China 5.9%", then "China 25.5%" and "Japan 7.3%". As
     things stand, China's thread ends beside Singapore's name.
3. **hook.8: the bar runs off the frame** (016–017). At "more than five times as much" the top of the bar is out of
   the picture, so the rise can't be seen against its old height. Frame the whole bar together with its glass
   outline.

## Stage B2: chapters 5, 6 and 7, then STOP

Follow `DIRECTION.md` section 3, chapters 5, 6 and 7, line by line, and section 1's rules for the signal mast. The
lines are in `narration.md`:
- **chapter 5:** ore.1 to ore.7;
- **chapter 6:** net.1 to net.7;
- **chapter 7:** gain.1 and gain.3 to gain.6.

gain.2 is cut (CUT 2): gain.1 takes its label, "MHP exported, 2025: 99.9% to China (BPS)", and the third lamp lights
at the end of gain.1.

### The seam with chapter 4

- Remove the placeholder `studioOff(at("ore.1", 1.6), 0.6)` at the end of `scenes.body4.js`.
- The dive that ends graph.6 must arrive over the ore heap, where ore.1 begins, with no cut.

### What is new in these chapters

- **The relief map, for ore.2 and gain.3.**
  - Reuse the GDP pilot's Indonesia relief: copy `video/cases/gdp/assets-3d/idn-day.jpg` and `idn-elev.png` into
    the trade folder, never link across. See how `video/cases/gdp/scenes.body8.js` shows Sulawesi with a province
    lit.
  - Outline and name Central Sulawesi, Southeast Sulawesi and North Maluku: "the nickel provinces".
  - Mark no mine, plant, park or company: the records hold none.
  - The camera goes from the quay to the map and back with no cut.
- **The signal mast's lamps.** Each lights only where the direction says:
  - **ore.6:** the first lamp lights white, not teal: "mostly more nickel";
  - **net.1:** the second lamp flickers;
  - **net.7:** the second lamp lights teal inside the frosted ring: "worth more than the ore: yes · 3.3 times every
    year: uncertain";
  - **end of gain.1:** the third lamp, teal: "batteries: yes";
  - **gain.4:** the fourth lamp, teal: "jobs in the survey: yes";
  - **gain.5:** the fifth lamp stays dark: "profits paid abroad: not tested".
  - **No lamp answers "Did hilirisasi pay off?"** The plaque of that question carries the page's words, "the
    records answer part of it, for nickel only".
  - **Nothing cheers a teal lamp.** No fireworks, no glow of triumph.
- **The pieces built from boxes:**
  - the smelter's two lines: furnace to grey ingots, then a stainless coil; pressure tank to paste; ferronickel and
    matte as they pass;
  - the battery line: drums of paste, bags of nickel sulphate, plates of nickel metal, a tray of cells;
  - the balance and its pans;
  - the lit 3D bars "measured in ore heaps", the glass marker at 3.3, the glass line at 1, and the two brackets;
  - the three smelter outlines with a question mark of light between them;
  - the hard-hat rack, one hat for every thousand workers, with the grey outlines and the empty peg row;
  - the strongbox and its 40 slots, 10 of them lit;
  - the barge's coal, coke, yellow sulphur and small heap of ore.
- **MHP's colour.** Its real colour is green, but the owner's rule is never red or green. Draw it as a muted grey
  olive, clearly a material and never a signal. Check what `rules_check.py` says about it.
- **Colours.**
  - Teal appears only at a "yes", always inside its answer, never before.
  - In net.4 no bar changes colour; the first two simply stand above the marker and the third below it.
  - Grey is for what is not counted or not tested.
- **Uncommon terms are shown as well as said:**
  - smelter;
  - nickel pig iron (NPI);
  - MHP;
  - ferronickel and matte;
  - constant dollars;
  - "ESDM, the energy ministry";
  - quarters of matching records.

  Read the subtitles of the lines that say "M H P": the swap from spoken to shown form must keep word boundaries.
- **Plaques,** all the same size, standing in the scene:
  - "US Geological Survey";
  - "ESDM, the energy ministry · ore processed at home";
  - "the industry ministry's example, August 2023";
  - "BPS · labour force survey, August rounds".
- **"In short" rests:** ore.6, net.7 and gain.6 each have their own resting picture, with about one second of rest
  before the picture changes. Never squeeze a pause.
- **ore.6's take.** Its word times run about 0.5 s ahead of the voice over "shipping more nickel". Cue ore.6's
  pictures to the line's start and end, not to those words. Stage B3 settles the take.
- **Numbers.** Every number comes from `figures.json` through `make_figures.py` and the records, never typed. Many of
  them already exist from stage A:
  - 5.8, 32.0 and 5.5;
  - 605 thousand, 2.3 million and 3.8;
  - 78%;
  - 3.3; then 3.9, 3.7 and 2.3; 1;
  - 176 → 314 million tonnes, +78%, and +12.6%;
  - 3.6, 3.1 and 220 million;
  - 7, 10, 19 and 24;
  - 99.9%;
  - 129,738 and 426,157;
  - 40 and 10.
- **Sound cues.** Add the cues for chapters 5 to 7 to `cues.py`, among them the barrier's clang in ore.2. They are
  not heard until stage B3.

## Checks for B2

- `video/tools/vkx.sh build trade`, with no page errors, and `node --check video/cases/trade/scenes.js`.
- `python3 video/cases/rules_check.py trade`, with 0 errors. Say what each warning is about.
- **No stacked sets:** no two zero-length `tl.set()` calls on one property at one moment.
- **Stills** through `video/tools/one-browser.sh`:
  - the middle and the end of every line in chapters 5 to 7;
  - the moments the three leftovers name;
  - every lamp as it lights.
- **Contact sheets** as `qa/sheets/b2-*.jpg`, in story order. Look at every one yourself, then delete `qa/stills`.
  Keep the b1 and b1fix sheets.
- **Browser:** `pgrep -fl -- --headless` shows none of yours. Disk stays above 5 GB.

Then **STOP** and report for the main session's style check:
- do not start chapters 8 to 11;
- do not run `vk score`, `vk sound`, `vk audit`, `vk scan` or `vk render`.

## When you stop

Reply with:
- the files made or changed;
- the checks' real output;
- the contact sheets' paths;
- every departure from DIRECTION.md section 3, and why;
- anything in the lines that the pictures cannot show honestly. Report it; don't edit the line.
