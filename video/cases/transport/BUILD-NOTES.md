# Transport video: the builder's notes

Kept as the build goes, so another builder can take over. The brief is `direction/BUILD-BRIEF.md`; the plan is
`direction/DIRECTION.md`; the approved words are `direction/APPROVED-2026-11-30.md` (the owner, 30 November 2026: "approve
all"). The models are the GDP and forest remakes (`video/cases/gdp/remake/BUILD-NOTES.md`,
`video/cases/forest/remake/BUILD-NOTES.md`); `video/cases/gdp/` is the template folder.

Tools: every vk command through `video/tools/vkx.sh` (vk from video/cases with CONDA_* unset); every browser job through
`video/tools/one-browser.sh`; after each, `pgrep -fl -- --headless` checked for leftovers of mine.

## Stage A: the words and the voice (30 November 2026)

### 1. The folder

- `vkx.sh new transport --like gdp --title "Is public transport winning in Greater Jakarta?"`: vk new accepted the folder
  (it holds `direction/` and no video.json). It copied brand, theme, voice, music, mix, pace, subtitles, end, lint and render
  from GDP. Then `video.json` was rewritten from GDP's own file with: title, slug `transport`, url
  `openstudy.id/transport` / "openstudy dot i d slash transport", length 780 / 892 / 60 (GDP's), `three_d` on, music key F
  at 120 bpm (only so the score differs from GDP's; `vk score` comes later). Voice: Patrick, `zs057lc0shdaAFXkm2Fm`,
  eleven_v3, stability 0.5, similarity 0.8 (GDP's). The openstudy brand and its 8 s opening, subtitles one row (64,
  clause), as GDP.
- The template's `scenes.js`, `cues.py`, `film.css`, `figures.json`, `script.py` were replaced (below).

### 2. Figures (make_figures.py → figures.json)

- `make_figures.py` reads every number the lines say and the labels B1 shows from `cases/transport/web/src/data/revamp/`
  (meta, flows, commute, w, access, timecost, jams, jamcost, air, context) and `data/records/commute_map.json` (the map's
  frame). Shown arithmetic keeps its formula in `key`. 139 figures. Nothing typed: the 500 m is read from the record's own
  key name, the ten minutes from access.json `frequent`, the 1.5 times from the plan's W-4 text (and checked against the
  bins that make up W-4's 3.05%), the opening months of MRT and LRT Jakarta from W-1's `months_running`, LRT Jabodebek's
  from the verified fact's date.
- Every value the direction's main-session review lists was matched: 4,414,974; 51.88%; 79.02% and 19.52%; 63.27% and
  8.84% (2019); ratio 1.3426; TransJakarta 69.73% of the rise; KRL +3.82%; 23.63, 44.676 and 12.27%; 23.01% target; 12.53%
  "far to reach", third of eight; 24.49 and 1.2; 4,681 of 7,819; 92.4 and 91.5 (T-3 pass); 3.05, 60.94, p50 2.21; 29.9 and
  29.9 ÷ 39.06 = 76.55; 13.85 free parking; 59.8 and 120.5 (18:00, 15.5 km/h); 99.6 h and 23.9 min; time 3,176,861 of
  3,500,156; NO2 0.7416 (113 Sundays, 2019–2026), control 0.9173, T-10 fail on its control; PM2.5 0.96 (0.8457–1.109);
  TransJakarta +149,692,455 (+56.56%); the share series 2019–2025.

### 3. script.py

- Written for the 81 lines, 10 chapters, ids and titles as approved. Numbers through the helpers (`pct`, `about`, `n`,
  `word`, `year`), plus three small ones of this script: `mil()` ("4.4 million", without "about", as approved), `num()`
  (a bare "60" and "about 45" where "percent" is already said, share.8), `P()` (pct in percent units).
- Claims hold the wordings to the records: the five W wordings, "few ... kept up, for most the reason was not speed"
  (60.94 ÷ 96.95 > 0.5), "most commuters rode" a motorbike in 2019, "most of the rise" (TransJakarta 69.7%), "only a
  little more" (KRL < 5%), the equal-steps path, the agency's own target "lower ... met", "third test" (rank 3 of 8),
  "agrees" (T-3), "more than twice" (2 < p50 < 3), "too few short trips" / "too few cheap commutes", "the answer becomes
  no" (free parking 13.85 < 20), six in the evening "more than twice as long" (hour 18, +120.5%), "nearly all ... time"
  (90.8%), the Sunday years, the Lebaran test's control, "risen every year since 2020 ... in 2024 passed 2019". Outcomes
  asserted with `expect`: T-3 pass, T-5 fail, T-6 fail, T-9 pass, T-10 fail, T-11 pass.
- Word guards: no "film", no first person, no causal word in the air chapter, none of the review's removed short answers,
  "61 percent" never without its 1.5 kilometre walk, "you" only in hook.10, close.4 and close.7.
- **The APPROVED check:** at its end the script reads `direction/APPROVED-2026-11-30.md` (a two-column table: id | line)
  and stops if the chapter titles, the ids or any line's text differ. Checked separately too: narration.json's 81 texts
  equal the approved 81, in order; no invisible marks left; 9,215 characters.
- Teasers: hook.7 → share.1 (share), hook.8 → time.5 (race), hook.9 → air.1 (air), hook.10 → close.2 (promise).
- **HOLDS** (GDP's stage B3 rule, set now): 0.5 s after every line that has no hold of its own (67 lines), so with the
  0.5 s gap there is about 1 s of rest before each change of picture; the eight In-short lines 0.8 s; hook.4 0.6;
  hook.10 0.8; close.8 3.0; hook.1–3 run on (typed into the search box). Pace: lead 2.8, tail 1.2, gap 0.5.
  `s.length(772, 892)`.
- **Subtitles show NO2:** the kit merges only the address into its written form. script.py adds one pair for the shown
  words ("N O two" → "NO2") by wrapping the kit's `shown` and `shown_words` for this run only (the kit's files are not
  changed). narration.json, the voice and the APPROVED check see the spoken words; story.json's `show` and its word list
  say "NO2," (one word, timed from "N" to "two,"). Cue on "NO2," in air.2.
- `vk story transport`: **0 errors, 0 warnings** (estimate 12:49 before the voice).

### 4. The voice

- `vk voice transport --plan`: "to record: 81 of 81 lines, 9,215 characters", voice Patrick (zs057lc0shdaAFXkm2Fm),
  eleven_v3, stability 0.5, similarity 0.8; the credit left is not readable with this key.
- `vk voice transport`: all 81 lines recorded once, **9,215 characters**; timings.json 81 of 81. vk re-ran story:
  13:14 from the voice, 0 errors, 1 warning (past the aim of 12:52).
- **The takes, checked** (scratchpad `transport-a/check_takes.py`: faster-whisper small, two CPU threads, int8, nice 15, one
  process, offline (HF_HUB_OFFLINE=1), audio decoded by ffmpeg to a 16 kHz array; doubtful words again with
  `check_words.py`, small and medium, word times):
  - Words: on the first pass 79 of 81 said their line exactly (the two others below); after the two retakes all 81 do. The differences in the first transcripts are spellings of the same sounds ("meter",
    "center", "Trans Jakarta", "OJEC", "12" for "twelve", "U.S.", "NO2" for "N O two", "studies" for "study's", "weight" for
    "wait", "buy" for "by", "city's" for "cities'") or names heard loosely ("Bodetebec", "Boda, Tb", "microtrans"). air.7's
    extra "But" is the small model's alone on the whole take (its clip and the medium model hear "Fine dust has more
    sources").
  - **Two takes recorded again** (moved aside to `voice/aside-2026-11-30-first-takes/`, with a README; then
    `vk voice transport --only hook.4,cost.6`, plan "2 of 81 lines, 135 characters"):
    - hook.4: small and medium both heard "How much of a year **did** the jams take?" (p 0.85, 0.68);
    - cost.6: small heard "This model **filled** its test" (p 0.87-0.91; medium "failed"), which would turn the line.
    The retakes: small, medium and base all hear the line as written.
  - Doubtful, kept: commute.5's "a count in which" (small heard "account in which"; medium hears "a count"): the same sounds,
    so a retake would not change what a listener hears; the subtitle shows "a count".
  - Pauses inside: every pause of 0.5 s or more falls at punctuation (the longest: air.8, 1.05 s after "change.").
  - Ends: the alignment ends before the file's end on every take (0.026 to 0.051 s), but share.9 (0.52 s: a silent tail of
    0.46 s in the audio), riders.1 (0.23 s), cost.7 (0.20 s) and commute.5 (0.15 s) carry a longer silence after the last
    word. Left as they are for now; the hub's lesson (dakwah-lens#8) says a tail over 0.1 s can make `vk audit` flag the last
    word's highlight at the line's end: trim them in B3 if the audit does (cut the mp3, keep its json, run `vk voice` again,
    0 characters).
- **Characters recorded: 9,350** (9,215 + 135).

### 5. The length

- `vk story transport` on the recorded takes: **794.3 s (13:14.3); 802.3 s, 13:22.3, with the 8 s opening**. Under 14:00, so
  nothing goes back to the owner on length.
- Made of: takes 669.5 s, gaps 40.5 s, chapter leads 28.0 s (10 × 2.8), tails 12.0 s, holds 44.3 s. Chapters: the question
  72.3 s, one morning 73.0, riders 68.3, share 87.7, reach 88.9, time 90.4, cost 78.4, jams 70.4, air 90.5, close 74.4.
- `vk story transport`: 0 errors, 1 warning (past the aim of 12:52, set by `s.length(772, 892)`).

## Stage B1: the shared pieces and chapters 1 to 3 (30 November 2026)

Stopped after B1 for the main session's style check, as briefed. Nothing rendered; no `vk score`, `vk sound`, `vk sync`,
`vk audit`, `vk scan`, opening or render run. script.py unchanged since stage A.

### Files

- `make_region.py` → `region/` (day.jpg, elev.png, region.json; `video.json` `three_d.region` = "region"): **Greater Jakarta's
  own relief region**, box 105.80–107.40 °E, 7.05–5.30 °S (the thirteen units, the coast west to Suralaya and Cilegon for
  air.4, sea to the north). The kit's Indonesia region has 120 px a degree (about 900 m) and draws the map's shapes on one
  2048-px canvas over all of Indonesia, so the thirteen tiles would be a blur a few pixels wide; on this box the outlines
  are sharp. day.jpg: EOX Sentinel-2 cloudless **2016** (CC BY 4.0, "EOxCloudless https://cloudless.eox.at by EOX IT Services
  GmbH (Contains modified Copernicus Sentinel data 2016)"), WGS84 tiles at zoom 10 (1,456 px a degree, about 76 m), 110 tiles
  fetched once with curl into the scratchpad (`transport-a/eox-tiles/`, not in the repo; `region/tiles/` is in .gitignore if a
  later run caches there). The 2017 layer is CC BY too but has no data over Java at zoom 10; 2018 on is CC BY-NC-SA.
  elev.png: the kit's own Indonesia heights (ETOPO 2022, public domain) cut to the box and resampled. The map's credit line
  names both.
- `visuals.py` (new): `D.asof` (made = the folder's last commit month, else today; data window from meta.json:
  "Made November 2026 · data January 2006 to October 2026"); `D.map` (the thirteen units' shapes from the study's own
  geoBoundaries ADM2 file, in the region box's units, codes = BPS's names); `D.units` (names as the page says them, the point
  where each unit's people live from commute_map.json, out/in, modes, leaving times); `D.flows` (BPS 2023 Table 2's 156
  flows, largest first, with their points); `assets/pics/pop-glow.png` = **the map's lights: where people live** (each of the
  study's 1 km GHS-POP cells scattered as points of light, one a 600 people, seeded), written to `assets-3d/textures.json`
  as the relief's `t-bm` night texture; `D.region`, `D.credits`.
- `scenes.js.head` (new, the GDP head's helpers copied: wx/wxEnd, tag, chapKick, credit, inShort, plated, lab3, place,
  studioOn/Off, camU, model, growIn, sinkOut, board, cols3, block3, spot, beads, clock, veilLight, searchAsk, recapAsk) plus:
  - the map: `DAWNR` (night, lights, exag 3.2, fog 0.42), `arc`, `mk` (pins), `ring`, `SPK` (sparks), `reliefOn/Off`,
    `camR`, `unitName` (the thirteen names, with offsets where two would meet); RL starts with every number a tween uses and
    `hot: ["-"]` (**the kit draws the map's shapes only when the hot set changes from its last drawing, which starts empty:
    with `hot: []` no outline or land mask is ever drawn**);
  - `clockFace` (an SVG clock: hands, a ring that fills, a digital time);
  - THE ROAD: the hundred houses (five kit village rows of twenty, one item a row, so the lanes between rows stay clear; doors
    and windows found by replaying the kit's seeded layout, `villageRow`), a ten-lane highway (five kit roads of two lanes)
    from x −1 to 46, the busway and rail line south of it, the vehicles from boxes (`VEH`: moto, ojek with an app pin, car,
    bus, bike; `train` with pantographs for the KRL), THE HUNDRED's vehicles (79 amber: motorbikes and cars in 2019's
    proportion, so 9 cars; 20 teal: buses, ojek, taxis; 1 grey bicycle; seeded spread through the rows; formation slots
    sorted amber, teal, grey into ten lanes × ten rows; `leave()` drives a vehicle down its lane and into its slot), THE
    GANTRY at x 15.6 (two posts, a beam, five lamps of two halves with a teal and an amber glow each; `lampLit` teal / amber /
    half, `lampFlicker`, `lampName`; seen from the south-east, `CAMG`, so riders is on the left), the towers at x 40 (out of
    the gantry's view), THE STATION (a platform of six bays 3.4 apart, each with a gate), THE STAIRCASE (ten yearly steps from
    Jakarta's 2019 share to 60% at the end of 2029, to scale, 0.085 a point, x 23.5–37), the veil and motes over the towers.
- `scenes.body1.js` (the question), `scenes.body2.js` (one morning), `scenes.body3.js` (riders). B2 adds body4 on.
  **Placeholder to remove in B2:** body3 ends with `studioOff(cEnd + 1.2, 0.5)` (chapter 4 picks the staircase up).
- `cues.py` (chapters 1 to 3, 32 cues; no score yet: run `vk score` before `vk sound`). `film.css`: GDP's as it is, then this
  video's rules (map names, the big tag number, the clock, the row of five lamps, counters).

### Chapters 1 to 3, as built (departures from DIRECTION.md section 3)

- hook.1: the map's lights are **where people live** (GHS-POP points), not NASA night lights (Black Marble at 500 m is a blur
  at this scale); they come on west to east. The Made line stands above the search box in the opening (GDP's place).
- hook.2: on the map, an amber light and a teal light pull out side by side on one road (Bekasi city to East Jakarta), not a
  motorbike and a bus on a street. hook.3 (0.9 s): the row lights; **no coin, fare gate or fuel pump** (no time to stage
  them). hook.4: the road of tail lights is **amber, not red** (the colour rule), from Bekasi regency into Bekasi city, under
  a small clock whose hand sweeps.
- hook.5: lines of light for the flows of 30,000 and more, from each unit's population point to the other's, width by √n;
  "the largest flow: Depok to South Jakarta" plated; "4.4 million" as the top-left tag ("cross into another city or regency
  for work or school · BPS, 2023").
- hook.6: the dive into South Jakarta, a soft light, the studio top-down (the match), the whole street, then the gantry from
  the south-east (lamps named on their words). "SET BEFORE MEASURING" is a sign on the gantry's beam, not a card under it.
- hook.7: the KRL comes in from the east, the bus on its busway; beads through three gates; the glass 2019 outline and the
  lit bar at the station's east end; the staircase (blue steps, a white far platform) rises on "asks"; no share shown.
- hook.8: the 79 own vehicles leave for the towers (the camera follows them); for the same hundred by bus or train, a teal
  light at every door: 3 arrive with them, 36 later, **61 never move** (the race's split, from w4_pct and the no-route share);
  the camera comes back to the houses and pushes in on one still house's door.
- hook.9: the Sunday road (three vehicles); the veil is a soft grey haze of particles, the motes small lights; the veil thins
  on "lower.", the motes stay. Neither is named.
- hook.10: the box with every question, and **the five lamps as five dark circles with their names under it** (HTML, not
  the 3D gantry); the pin drops on **Bekasi city** (it stands clear of the box and the row).
- commute.1–3 on the map: the clock is an SVG face at the lower right; the plaque is a plated tag. commute.2 is seen from
  the east so the crossing runs across the picture; Depok and South Jakarta glow softly (hot 0.32); "not counted" is a short
  grey light inside East Jakarta. commute.3: **603 points of light, each 2,500 people** (the page's own dot; 1,508,200 into
  Jakarta, checked against the record), spread along the flows from Bodetabek into Jakarta and lit in order of how far along
  they are, over faint lines; the city's lights dim meanwhile; BO · DE · TA · BEK as lit letters on the four names.
- commute.4: the camera drops into Depok, a soft light, the studio from straight above the houses, then down; the 79 amber
  vehicles leave east first and form up in ten lanes before the gantry; "own motorbike or car 79%" above them.
- commute.5: the 20 teal and the grey bicycle; a train passes on the rail line (not one of the hundred); "public transport
  19.5%, taxis and ojek included"; **"ojek: a motorbike taxi" is a top-left tag** (on the vehicle it collided with the other
  labels); the bicycle reaches its slot in commute.6, so its label is there.
- commute.6 (In short): the formation from above, 79 amber, 20 teal, 1 grey, labelled; **no map lines on the floor**.
- commute.7: one amber motorbike rolls out, its headlight brightening; a plaque "2019: THE LAST COUNT THAT SEPARATES THEM"
  with "motorbike 63% · car 9% of commuters, BPS, 2019"; on "But" the camera turns to the gantry and the first lamp flickers.
- riders: the bays are **TransJakarta (west end, on its busway), KRL, MRT, LRT Jakarta, LRT Jabodebek, airport train**; the
  trains come in from the east, the MRT rises out of a tunnel mouth at its bay; the airport train under an "AIRPORT" sign.
  riders.2: the bead passes gate 1 onto the bus ("1"), **steps off and walks along the platform** (it does not ride the
  bus), passes gate 2 onto the KRL ("2"). riders.4: "opened April 2019 / December 2019 / August 2023" above their bays'
  columns; the slide stacks the columns at the **station's west end**, and the six glass outlines give way to one of 2019's
  total; "+34%" glows. riders.5: the pieces lie west of the stack (TransJakarta's lit, the others blue); the gate counters
  count up **millions more boardings, 2025 against 2019** (TransJakarta 150 in 24 quick steps, the KRL 13 in 6).
  riders.6: the first lamp lights teal, "riders: yes". riders.7: the staircase, its far platform "60%".
- The station has **no canopy** (from the In-short's height it hid the trains).

### Checks run (B1)

- Cue words: `scratchpad/transport-b/cuecheck.py` (the GDP builder's, pointed here): "80 cues in the scenes, 32 in cues.py;
  0 problems".
- `vk build transport`: "794.3 s (voice), 81 lines, 139 figures, theme midnight, data.js 67 KB, with 3D"; `node --check
  film/scenes.js` clean; no PAGE ERROR in any stills run (the one 404 is assets/sound.wav, not made until B3); no GSAP
  "Invalid property" warning after RL was given every number up front.
- `python3 video/cases/rules_check.py transport`: **0 errors, 1 warning** (map in hook and commute: hook.1–5 and hook.10 are
  the commute between the thirteen cities and the look-up; commute.1–3 the morning across them; place is the point).
- Stills at the middle and the end (0.2 s before it) of all 24 lines of chapters 1 to 3, through `one-browser.sh`, four
  rounds, every frame looked at; plus six transition moments (the dive, the studio's first frame, the drop, the road, the
  gantry at commute.7's end, chapter 3's first second). Contact sheets (four frames a sheet, story order):
  `qa/sheets/b1-1.jpg` to `b1-12.jpg` and `b1-trans-1.jpg`, `b1-trans-2.jpg`. qa/stills deleted.
- After every browser job, `pgrep -fl -- --headless`: none of mine left (one other session's Chrome, pid 59529, was there
  throughout; not touched).

### Open for the style check

- The veil (hook.9) reads as soft haze dots, not a sheet; the motes are faint. The kit's gas item has no sheet mode.
- The station is plain (a slate platform, gates, bay lines). The lamps are slate boxes with a glow when lit.
- Vehicles are small in the widest shots (hook.8's run to the towers).
- Chapter cards: none (as GDP and forest): a small kicker in the top left while each chapter's picture comes up.

### Scratch tools (session scratchpad, may vanish)

`transport-a/`: check_takes.py, check_words.py, takes-report.json, eox-tiles/. `transport-b/`: cuecheck.py, lt.py (name=time
pairs), stills.sh (vk stills through one-browser.sh), sheets4.py (four-a-sheet contact sheets in story order), look/ (the
working sheets of each round).

## Stage B1 fixes, B2 and B3 (30 November 2026, a second builder)

The brief: `direction/BUILD-BRIEF-B2.md` (the main session's style check of B1, then chapters 4 to 10, then the whole video's
checks). No render, no commit. script.py and the approved words not touched; two takes recorded again (below).

### The seven B1 fixes (each against `qa/sheets/b1-*.jpg`)

1. **Lamps, not dark boxes** (head: THE GANTRY). Each lamp is a dark housing hanging from the beam, a slate rim (the kit's
   ring item, `donut`, turned to face east) round a glass lens (a second ring, steel-lit glass), and a faint warm-grey glow
   (`W`, a soft spot at 0.2) while unlit, so it reads as a lamp waiting. Lit (`lampLit(i, t)`): a lens in the colour of its
   answer springs in over the glass (teal, amber, or half teal: a half ring for cost), its glow comes up, the warm-grey goes.
   The answer each lamp gives is set once (`LANS`) and shows only at its chapter's In short. The speed and cost lamps take a
   **frosted ring** (`frostOn`): a pale ring round the lamp, drawn round, with a wide soft white halo, and a plated "rough"
   label under it. The lamps were made larger (lens 1 unit across) so they read from the gantry views.
2. **hook.9's two layers** (head: VEIL, MOTES). The gas is a smooth translucent sheet low over the road and the towers' lower
   floors (10,000 faint, large soft dots that merge; thins on "lower."); the fine dust is a fine grain of 2,600 tiny specks
   through the whole air, which stays. Unnamed, grey, as before.
3. **No colour before the answer** (head: `lampPoint`). The pointer as a test begins is a neutral white light that flickers on
   the lamp and rests on it; commute.7's end, riders.1, and each later chapter's start use it. No lamp shows teal or amber
   before its In short.
4. **riders.1 acts out the yes**: the bus and the KRL pull in as the line starts; beads of light pass the two gates onto them;
   each gate's counter counts the beads that pass it (the kit's flow item: the times are worked out from its formula) and its
   gate glows as it counts; on "Yes." both glow.
5. **The station's detail**: a row of 18 edge lights along the platform, a sign over each bay on two posts (TRANSJAKARTA, KRL,
   MRT, LRT JAKARTA, LRT JABODEBEK, AIRPORT TRAIN; the old single AIRPORT sign is gone), and a glow over each gate counter
   that lights when it counts (riders.1, riders.5, close.5). No canopy.
6. **hook.8**: the camera comes in low (dist 12.5 to 13.5, from 30) and rides with the motorbikes to the towers.
7. **commute.2's Bogor**: the warm opaque fill is now the kit's `heat` drawn as added glow (`heatOn`): a faint warm tint on
   the regency, a paler brighter one on the city, borders faintly lit; the satellite map and the lights show through.
   Depok and South Jakarta (the crossing) the same way.

### Files (stage B2)

- `make_figures.py` → 190 figures (was 139; none of the 139 changed): the plan's year (2018, from the fact's "target set in
  2018"), the agency's twelve kinds of trips a day and the total, **Jakarta's hundred split** (round 23.63 = 24 lit: 12 trains
  and TransJakarta, 10 online ojek, taxis and bajaj, ride-hailing cars, 2 other buses, boats and school buses: the twelve
  kinds' shares, largest remainder), the two failed tests' five bands each (model and BPS) and their band names, the cost
  test's cheap end (Rp 10,000, from the key's own number), JICA's 26 to 28% (station access by online ojek, 2018), the
  jams' time share (90.76%), the NO2 control ratios (Sunday 0.9173, Lebaran 0.6449 and 0.7701, its mark 0.90), 49 Sundays
  with fine dust, Sentinel-5P's "1:30 in the afternoon" (the word list) and the two monitors (the page).
- `visuals.py`: `D.week` (TomTom's typical week, the centre, 168 hours), `D.rail` (the study's rail timetable: 138 stations
  and each line's stations in order), `D.boxes.plants` (the air test's box), `D.endCredits` and `D.bpsNotice` (read from the
  page's own `BPS_NOTICE`: "Layanan ini menggunakan API Badan Pusat Statistik (BPS)"; the page shows it because BPS WebAPI
  data is used, so the end card shows it on its own line).
- `scenes.js.head`: the lamps, pointer and frost (above); `gantryRise/gantrySet` (every part of the gantry); the station's
  signs, edge lights and gate glows; `heatOn/heatOff`; `RCOLS` (every relief column is made once); orbit (`spaceOn/Off`,
  the plants' box as a region); `TRAF` (fifty vehicles on the ten lanes for cost.8, the jams and air.3); `bandId/bandSay`.
- `scenes.body4.js` to `scenes.body10.js` (new). B1's placeholder at body3's end (`studioOff(cEnd + 1.2)`) removed.
- `cues.py`: chapters 4 to 10 (137 cues in all). `film.css`: the dial, the frosted ring, the row of five lamps over the map,
  teal values on the map, place labels' second lines.

### Chapters 4 to 10, as built (departures from DIRECTION.md section 3)

- **Share.** The "hundred parking bays" are a waffle of 100 on the floor before the top of the stairs, 60 lit teal (the kit has
  no bays on a platform); the walking light up the steps is a small lit block; the gap glows as a glass band on the 2025 bar;
  the agency's target is a thin line across the bar that turns teal, "met". share.6: the twelve kinds drive in as small
  models in a row (trains as short boxes; online ojek and ride-hailing cars carry an app pin; a boat); Jakarta's hundred as a
  10 × 10 grid with 24 lit (not the road's houses). share.7: the 12 pulse teal, the 10 turn pale blue, the 2 slate. share.9:
  one house, a stop far down its lane, a dotted walk that stops short; the camera then turns to the gantry for the third
  lamp's pointer.
- **Reach.** reach.1's points of light are **the study's rail stations and lines only** (the timetable on this machine); the
  TransJakarta stops' places are not here (the GTFS is not kept in the repository), so no bus stops are drawn. reach.2 is on
  the road (a stop on the busway, two buses within ten minutes, a clock, paths of light along the lanes to a 500 m walk, the
  houses along them lit). The two hundreds are 10 × 10 blocks of small columns on the map (dim grey, lit teal) with a lit bar
  for each figure; Bodetabek's has a dashed outline at Jakarta's height. reach.4: "a minimum" is a dashed outline above
  Jakarta's bar; the Mikrotrans stop counts are in the tag (no minibuses or open rings are drawn). reach.5: the rail lines
  lit, the eight cities and regencies around Jakarta tinted grey, "not in the count". reach.6: Jakarta's tiles tinted teal,
  92 of the hundred lit, the two figures in one plate. reach.7: the gantry is not on the map, so **a row of five lamps**
  (HTML) stands over it; the third lights amber, with "a stop within a walk: few people" (the gantry's own lamp is lit at the
  same moment for the road scenes after). reach.8: one house's door with a motorbike, a stop glowing down the lane.
- **Time.** time.2: the motorbike runs on the highway; the bead walks (footprints), waits (a clock in the corner), rides a
  bus on the busway, changes to a train, walks the last stretch; "door to door" a tag. The race: a hundred motorbikes and a
  hundred teal lights leave the houses; a dial (SVG, top right) counts in the motorbike's time, its needle held between the
  marks; each light arrives at its own multiple (3 by 1.5×, 14 by 2×, 34 by 3×, 39 after), so the counts are the record's
  bands. time.4: a grey ring round each of the 61 doors (the kit's ring on the floor), not paths along the streets. time.5:
  an ojek, a station and a local bus, grey, each in a dashed outline; JICA's figure in the tag. time.6's "typically 2.2 times"
  is a tag. time.7: the model's and BPS's five bands as pairs of lit bars (white, blue), keyed in a plate; the frosted ring
  closes round the dial; "no one's own trip" a tag while the lights dim. time.8: the camera behind the gantry, the houses
  with their rings beyond, the fourth lamp amber with its frost.
- **Cost.** The trays are two plates with coin stacks (the kit's stack); the bead taps the fare gate there and back; the
  motorbike fills at the pump and passes the barrier. The block is a 10 × 10 of small bars (30 teal, 61 dark, 9 slate); the
  61 slide away and sink; the 77% bar; with free parking lit trips turn slate until 14 are left. cost.6: pairs of lit bars,
  south of the rail line; the frosted ring is drawn round the trays after them. cost.7 is seen from the north-east (the
  towers stood in front of the gantry from the south), with "not counted: buying or servicing the motorbike; an ojek to the
  station" as a tag. cost.8: the fifty vehicles merge and their brake lights come on.
- **Jams.** jams.1 runs the two cars on the two halves of the highway (north empty, south full); their timers are two lit bars
  that grow while they run (the full one 60% taller). jams.2: the week as 7 × 24 columns (TomTom's typical week, the centre),
  the weekday 6 pm columns amber; the queue brakes. jams.3: 250 tiles, a stack of hour blocks to 99.6 (the kit's stack, one
  block an hour); jams.4: one tile lifts, a clock fills 24 minutes. jams.5: a glass column (time) and a small solid block
  (fuel), true to one scale, rupiah only as labels. jams.6: a frosted ring round the column. jams.8: exhaust as four soft grey
  plumes; the camera rises.
- **Air.** air.1: the two layers again; the camera rises through them. air.2: the real Earth, Java below, Sentinel-5P passing
  south to north with its strip; the gas is not drawn on the globe (no NO2 field for this region on this machine; "the veil
  over Jakarta" inside the swath is left out). air.3 back on the road: the weekday traffic, then most of it leaves and the
  sheet thins to 74% (the record's ratio); two lit bars. air.4 on the map: a column over Jakarta and one over the plants'
  box, each with a dashed outline at its midweek level; no line joins them; no chimneys or jetty are modelled. air.5:
  streams of light leave along six roads; both columns fall to their Lebaran ratios (0.64 and 0.77); the amber test card is
  a plated tag, "the Lebaran test: failed". air.6: a monitor on a tower's roof; its bar on the floor beside, in a glass
  bracket from 0.85 to 1.11, a line at the midweek level. air.7: fine dust drifts in as plumes from chimneys and a town to
  the west and burning fields to the east; ITB's figure in a tag. air.8: the sheet thinned, the dust as it was, the test card
  and an "On Sundays" plate.
- **Close.** close.1: the map at dawn and the box with the title question alone. close.2: the five lamps go dark, then light
  one by one on their words, each with its answer above. close.3: the two frosted halos pulse; "rough" under each. close.4:
  the hundred in their slots, a dotted line from one door that fades, the ojek and a local bus in grey outline. close.5: the
  station warms (a soft warm light), three TransJakarta buses pull in, the counter runs 265 to 414 (million boardings a
  year), the glass 2019 column and the lit 2025 bar; "+57% · 150 million more". close.6: the yearly bars; a glass line at 2019;
  a lit block steps up from 2020 to 2025. close.7: pins on Depok, Bekasi city and South Tangerang, each "when they leave ·
  how far · by what". close.8: the end card (the address, the Made line, the BPS notice, every source).

### Takes recorded again (B3)

`vk sync` found the voice back before its word after a pause in two takes: jams.4 "24" (−211 ms) and riders.6 "34" (−153 ms).
As the kit says, both were moved aside (md5-checked copies in `voice/aside-2026-11-30-sync/`, with a README) and recorded once
more: `vk voice transport --only jams.4,riders.6`, plan "2 of 81 lines, 163 characters". The new takes checked with
faster-whisper small (offline, one process, nice 15): jams.4 word for word; riders.6 word for word but "Transjocarta" for
TransJakarta (a spelling of the same sounds, as stage A's checks found for other takes). **Characters recorded in all: 9,513**
(9,350 + 163).

### Checks (B3), their output

- HOLDS: every line rests at least 0.95 s before the next (the gap and the 0.5 s hold), but hook.1 to hook.3 (0.53 to
  0.55 s), which run on as typed questions (set in stage A). script.py unchanged.
- Cue check (`scratchpad/transport-b/cuecheck.py`): "297 cues in the scenes, 137 in cues.py; 0 problems".
- `vk score transport`: "120 bpm, major on F; 799 s; sections intro lift move drive drive drive drive drive full calm".
- `vk sound transport`: "162 cues + 81 voice lines, 13:15, -16.1 LUFS".
- `vk sync transport`: "voice starts vs first word lit: median +21 ms, range -51 ms (air.7) to +64 ms (jams.1) · after 187
  pauses inside lines, voice back vs next word lit: median +23 ms, range -25 ms (air.1 'yes.') to +141 ms (close.1 'is') ·
  **in sync**".
- `vk build transport`: "795.0 s (voice), 81 lines, 190 figures, theme midnight, data.js 77 KB, with 3D"; `node --check`
  clean; no PAGE ERROR in any stills or audit run (the one 404 was assets/sound.wav before `vk sound`).
- `python3 video/cases/rules_check.py transport`: **0 errors, 1 warning** (map or globe in air, close, commute, hook, reach:
  air.2 the satellite and air.4-5 the plants, close.1 and close.7 the look-up, the morning, a stop within a walk; place is
  the point in each, as DIRECTION.md sets it).
- `vk audit transport`: first run 35 issues (names on the map overlapping, labels past the frame in jams.2, cost.1-5, reach.3,
  air.6, two credit lines overlapping, the lamp names in close.2-3, labels left after their scene); all fixed over four runs;
  **"81 moments checked, 0 issues"**. Every line's audit frame looked at (nine-to-a-sheet in the scratchpad).
- `vk scan transport` (whole video): **"frames 23852 flags 0"** (499 s). Ten frames noted "odd", not flagged: 27.4, 93.8,
  103.8, 302.6, 310.6, 322.7, 363.5, 383.3, 647.8 and 662.3 s (the dive in hook.6, commute.2-4 on the map, the sink into the
  map and the drops in reach, air.2-4 in orbit and on the map). After the last share fixes (share.2's and share.5's cameras,
  share.6's labels): `vk scan transport 213 302`, "frames 2671 flags 0"; `vk audit` again, 81 moments, 0 issues; `vk sync`
  in sync (cues.py and the takes not touched after `vk sound`).
- `vk voice transport --plan`: "0 of 81 lines, 0 characters".
- qa: `qa/stills` deleted, `qa/audit` keeps only report.json; `qa/sheets` 13 MB. After every browser job, no headless Chrome of
  this build left (the other session's, pid 59529, untouched).
- Not in git yet (for the main session's commit): `voice/` (every take, never committed), `region/`, `scenes.body4-10.js`;
  narration.md and timings.json changed only by the two retakes' timings (lines after riders.6 start 0.3 s later).
- Length: **795.0 s (13:15.0); 803.0 s, 13:23.0, with the 8 s opening.** Under 15:00 (and 14:00).
- Contact sheets (four frames a sheet, every line's middle and end): `qa/sheets/b2-share-1..5`, `b2-reach-1..4`,
  `b2-time-1..4`, `b2-cost-1..4`, `b2-jams-1..4`, `b2-air-1..4`, `b2-close-1..4`; the B1 lines changed: `qa/sheets/b1fix-1..8`
  (hook.5-9, commute.2, 3, 6, 7, all of riders). B1's own sheets `b1-*.jpg` kept.

### Gotchas found

- The kit's `lights` item sets its point's height at build time (`y` is baked in); only x and z move. A light that must climb
  (the walk up the steps) is a small lit block instead.
- The kit's `zonering` model adds its own `y` to the item's `y`: give half the height you want.
- A `place()` label's second line wants `<br>` (the place labels are not "up" labels).
- `relief.arcs` k is how much of an arc is drawn: tweening it to 0.35 shortens the line, it does not dim it.
- `vk sync` flags a take whose word timing runs ahead of the voice after a pause: a new take is the kit's fix.

## Stage C: the panel's fixes (1 December 2026, a third builder)

The brief: `direction/BUILD-BRIEF-C.md` (one fix round on `direction/panel/TRIAGE.md`: A all, B all, C where cheap; the five
reports beside it for detail). No spoken word changed: script.py, narration.json/md, timings.json and the takes are as stage B3
left them; no commit; no render. Every browser job through `video/tools/one-browser.sh`, vk through `video/tools/vkx.sh`.

### Figures (make_figures.py → 199 figures; the 190 before unchanged, checked)

- New, each read from its record: `ojek_station_south` 12.5 (context.json `jutpi_ojol_station_access_2018.values.south_line_pct`),
  `jica_src` and `itb_src` (the facts' own source fields, for the two new source strips), `pm_first` 2018-12-01 and `pm_last`
  2025-11-04 (air.json `window`), `model_trips` 6,700 and `model_commuters` (timecost.json `mb`; the race's credit typed "6,700"
  before), `mikro_free` (the study's word list: "TransJakarta's free minibuses"), `sun_traffic_ratio` 0.5121 (jams.json TomTom
  week: Sunday 13:00 congestion over the Tuesday-to-Thursday mean at 13:00, the satellite's hour from `s5p_time`).
- The panel's quoted pairs checked against the records before use: time, under 30 minutes: model 18.53, BPS 25.81 (timecost.json
  `t5`); cost, under Rp 10,000 a day: model 4.05, BPS 22.88 (`t6.value` / `t6.bps_2023_table35_pct`), which are the sums of the
  chart's first two bands (1.21 + 2.84; 8.15 + 14.73): the scene sums the bands under the test's mark and throws if they drift.
- visuals.py: `D.rail.freq`, the stretches between two frequent stations of one line, by the study's own rule (acc_stops.py: the
  vehicles a second of all patterns of a route and direction in each minute 07:00-09:00, worst minute ≤ 10 min); it asserts the
  frequent stations number the record's 90 (access.json `frequent_stops.rail_line_stations`): it does.

### A (all done)

- **A1** time.8: a card "61 of the hundred: no bus or train within a 1.5 km walk, in the model" (time.4's words, F max_walk_km);
  cost.3: "61: no bus or train within a 1.5 km walk, in the model · counted as not cheaper", tied to the dark rows by a leader.
- **A2** the lamps (head): the speed and cost halos were camera-facing sprites 0.07 in front of the lens; a sprite's quad cuts
  through a tilted lens disc, so half of it washed white on a diagonal. Now the frost is the pale ring plus a soft halo BEHIND the
  housing (the housing hides its middle: an outer glow). Speed reads full amber; cost's lit half is the riders lamp's teal at full
  glow (its glow spot sits on that half), the other half dark. Unlit lens: "base" (smoky), not steelLit; the unlit warm glow sits
  behind the housing too (WK 0.1). The pointer is a faint wide white wash (peaks 0.2), dimmer than any lit lamp. "rough" under
  speed and cost (`roughLab`) in time.8, cost.7, cost.8, close.2, close.3; lamp names on dark plates, one line each.
- **A3** jams.5: the two money stacks stand a clear step west of the hours column (the towers out of the shot); the glass one is a
  pale glass band (the kit's `band` on a bar), its label on it ("time, valued at the minimum wage · Rp 3.2 million a year · for a
  commuter who rides or drives"); "about 100 hours a year, in the model" on the hours column through jams.5 and jams.6; the timer
  bars (the white pillar) sink from jams.3 and come back for jams.7; the year's tiles and the day tile go.
- **A4** cost.7: "30 of all 100 trips" above the block, "77% of the 39 where the model finds a bus or train" below it; the 61 back.
- **A5** cost.2 and cost.5: no stacks or trays; one coin (the kit's coin disc on a one-bead flow) drops at each payment and fades:
  the fare gate there and back, the pump, the barrier. cues.py: the coins' ticks follow (one each); the barrier a blip.
- **A6** reach.4: no outline; an arrow up out of Jakarta's bar carries "a minimum". The card in two lines ("free neighbourhood
  minibuses · frequency not known" / "4,681 of 7,819 stops · drawn: grey runs and open rings"), clear of the grid; grey minibus
  runs (arcs) and open grey rings (the relief's rings) as illustration (the stops' places are not on this machine). reach.7: "a
  minimum" under Jakarta's 24.5%.
- **A7** time.5: "2018: 26 to 28% of riders at edge stations on the East and West lines arrived by online ojek; 13% on the South
  line (JICA)", strip "JICA, JUTPI 2 Annex 02 (Fig. 114)"; air.7's strip "ITB with ViriyaENB, via Katadata, 20 Aug 2026".
- **A8** riders.1: the gates only glow; the counters come in riders.2 (1, 2) and riders.5 ("+150 million", "+13 million", under
  "more boardings a year, 2025 against 2019").
- **A9** commute.4 card "The hundred: 100 houses = every 100 commuters"; commute.6 "of every 100 commuters"; reach.6 "92 of the
  hundred" with a leader; time.8 "of the hundred"; cost.7 "of all 100 trips".
- **A10** time.1: a card "The study's model: the bus and train timetables and the roads, run over 6,700 commuter trips from BPS's
  survey" (the triage's "run for every commuter's trip" would overstate a 6,700-trip sample; the words are the study's credit's),
  a closer three-quarter view; the ground plaque removed. time.7 and cost.6: model bars rkSteel, survey bars slate (key
  swatches match), never blue; the first band (cost: the two bands under Rp 10,000) labelled, its gap a glowing band on the
  model's bar, the other bands dimmed; cost.6's block and props sink while the bars stand; no gantry behind the legend.
- **A11** air.6: plaque "US Embassy · two monitors · readings December 2018 to November 2025" and the same window in the strip;
  the camera raised so the monitor and its beam are whole.
- **A12** the motorbike (VEH.moto): two round-reading wheels (two crossed boxes, a slate tyre, a bright hub), the body panel the
  only amber part, a dark seat, floorboard and apron, the fork, the handlebar across, a small headlight. reach.8 seen side-on.
- **A13** riders.6 ends with the gantry three-quarter on (az 50 to 46), the first lamp facing the camera, the columns and the
  station below; riders.5's pieces sink at riders.6.
- **A14** the staircase: dark ("dim") steps with only their top front edges lit; the 2029 platform pale grey ("carGrey"); share.5
  pulled back (dist 14.5); the agency's plaque leaves before it.
- **A15** share.3 travel stops a bar earlier; 2024's and 2025's year labels leave as the glass drops, 2025's figure on a plate to the
  left of its bar; the target card to the right with a leader. reach.3 framed with the bar and "24.5%". cost.1 the three props
  across the middle (about 260 px). cost.3 the 30% label above the block. jams.2 the hours along the week's far edge on plates;
  jams.4 the clock on a dark card at the left. close.6 "the 2019 level" over the line inside the frame. air.3 the bars' floor
  above the strip. air.6 "a weekday" above the strip. Objects lifted off the strip where cheap (time.4, air.3, jams.5).
- **A16** share.9: seen from the south, the one lit house at the left third (the other windows dimmed), the stop at the right third,
  the dotted walk stopping short, "stop too far ... 12.5%" over the gap.
- **A17** reach.3-7: night 0.7, lights 0.14, dim 0.35 under the grids (cool and dark); the hundreds are small houses (a body and a
  narrower warm grey-brown ridge), a lit body teal; Bodetabek's "dashed" outline (a hair line) replaced by a column of light at
  Jakarta's height, labelled.
- **A18** the race camera from the south-west, the towers behind the pack; the first three arrivals line up in the middle lanes,
  three teal buses with pulsing rings, "3% ... in the model" on a solid card; the dial's words outside its arc, the count on a
  plate under it ("bus or train in: 3 of 100"), a caption over it; the dial hidden over time.4, time.5 and time.7's bars; cost.8
  rises clear of the tower before it pulls back.
- **A19** air.2: Sentinel-5P from lat -14.5, 8.4 degrees along, lit softly (moon 0.55): through the middle and upper frame, whole.
- **A20** hook.5: widths linear in commuters (r 0.0075 × n/max), colour too; Depok to South Jakarta plainly widest and brightened by a
  second arc when named; the name tied to it by a leader. commute.3's lines in proportion too (gentler).
- **A21** hook.2-4: three SVG pictures in the right half (440 × 330, a dark glass window): two headlights (a motorbike's amber lamp,
  a bus's teal pair) pulling out side by side on a night street; a coin dropping into a fare gate (its flap opening) beside a pump
  whose display segments run; a queue of tail lights under a sweeping clock. Each cleared before the next; the map's streaks gone.

### B

Done: st S1 (the clock's 52% "of all 4.4 million commuters", big; the triage's "by 6 am" is not the record's: it is by seven),
st S2, S3, S4, S5, S6, S8 (time.3, cost.3-5, jams.3, jams.4), S9, S10, S11, S12 (26 of 50 vehicles stay; the road thins as the line
begins, the veil on "26"), S13; ed S4, S6 (lines at half; frequent stretches lit, by D.rail.freq), S8, S13, S14; id S1 ("counted
from April 2019", "counted from December 2019"), S2 (KA BANDARA; "KA Bandara · the airport train" under it), S3, S4, S5 (white
lane dashes laid over the kit's yellow ones, in the texture's own places), S7, S8 (an angkot and a local bus in grey outline on a
card), S9, S11, S13 (Depok city, Bekasi city, Bogor regency); mo S4, S7, S8, S9, S12, S16 (lit windows), S17.
Not done: **mo S18** (roofs toward warm grey-brown): the village's roof colours are fixed inside the kit's studio3d.js (no option
on the item), and the kit is not changed in this round; the reach map's ridges are warm grey-brown.

### C

Done where cheap: mo S1 for time.2 (closer, riding with the motorbike); S3; S5 (labels staggered on plates); S10 (reach.5's
vehicles, reach.6's leftover grid gone, reach.7 closer); S13 (the deeper "amber" for the jams' bar and hours column); S14 (no
blue left anywhere); id S6 (Monas: an obelisk on a square base with a gold flame, south-east of the towers); id S12 (three streams
along the roads out). Not done: S1 for riders.1-3 and riders.7 (the station's framing is shared across the chapter); S2 (a
distinct model per system is a larger job); S15 (air.4's motion; the veil and motes as before).

### Checks (C), their output

- `vk build transport`: "795.0 s (voice), 81 lines, 199 figures, theme midnight, data.js 81 KB, with 3D"; `node --check` clean; no
  PAGE ERROR in any stills or audit run.
- `python3 video/cases/rules_check.py transport`: **0 errors, 1 warning** (map or globe in air, close, commute, hook, reach: place is
  the point, as before).
- Cue check: "303 cues in the scenes, 137 in cues.py; 0 problems".
- `vk sound transport` (cues changed): "159 cues + 81 voice lines, 13:15, -16.1 LUFS, 153 MB"; no long-sound warning.
- `vk sync transport`: "voice starts vs first word lit: median +21 ms, range -51 ms (air.7) to +64 ms (jams.1) · voice stops vs
  last word's end: median +0 ms, range -246 ms (riders.1) to +11 ms (share.9) · after 187 pauses ... median +23 ms, range -25 ms
  (air.1 'yes.') to +141 ms (close.1 'is') · **in sync**".
- `vk audit transport`: first run 8 issues (hook.5 the callout over "East Jakarta"; riders.6, reach.4, reach.7 labels past the safe
  area; close.2-3 "rough" over the lamp names); fixed; **"81 moments checked, 0 issues"**. Every audit frame looked at (nine to a
  sheet, scratchpad `transport-c2/aud/`).
- `vk scan transport` (whole video): **"frames 23852 flags 0"** (485 s); five frames noted "odd", not flagged: 310.5, 348.9,
  351.0, 369.1 (the reach chapter's map) and 662.3 s (air.4). Fixed after it, all checked again: air.2's satellite path (it left
  the frame at the line's end; now lat0 -14.5, 8.4 degrees along), air.6's labels ("a weekday" off the strip, the US Embassy
  plaque to the right of the monitor), close.5's "+57%" card (off the TransJakarta sign): `vk scan transport 638 654`, **"frames
  481 flags 0"**; `vk audit` again, **81 moments, 0 issues**; cues 0 problems; rules_check 0 errors; `vk sync` **in sync**.
- `vk voice transport --plan`: "0 of 81 lines, 0 characters"; script.py, narration.json/md and timings.json unchanged (git diff
  empty): no spoken word changed.
- After every browser job, `pgrep -fl -- --headless`: none of this build left (one other session's Chrome, pid 59529, untouched).
- Length: **795.0 s (13:15.0); 803.0 s, 13:23.0, with the 8 s opening** (unchanged).
- Contact sheets, every line's middle and end, four to a sheet: `qa/sheets/c-1.jpg` to `c-41.jpg`; every sheet looked at and the A
  items checked on them (made again from the final build). The panel's `panel-*.jpg` deleted after; `qa/stills` deleted;
  `qa/audit` keeps only report.json; qa 24 MB.

- Files changed in stage C (none committed): make_figures.py, figures.json, visuals.py, scenes.js.head, scenes.body1-10.js,
  scenes.js (vk build), film.css, cues.py, BUILD-NOTES.md; assets/sound.wav rebuilt. No new file in the folder.

### Gotchas found

- A camera-facing glow (the kit's lights) placed just in front of a tilted disc cuts through it: half the disc is washed, on a
  diagonal. Put a halo behind the object: depth testing hides its middle and leaves an outer glow.
- GSAP's x/y/scale on an SVG group inside a layer did not show in stills; tweening the group's `attr: {transform}` string did.
- The kit's flow puts its bead at (t × speed) mod 1 of its path: a one-coin drop must stop t just short of a lap, or it jumps back.
- A label's leader can live inside the label: an SVG at the label's corner drawing from (-dx, -dy), the 3D point, to the label.
- The relief's column `ghost` is a hair-thin line at map scale; a second column with `laser: true` reads as a glass height.

### Stage C follow-up (1 December 2026, the coordinator's four points)

1. **The cost lamp's lit half.** The riders lamp's bright teal is its glow over a dim fill (the kit's donut fill is fixed at a low
   glow), so the half lamp's own glow made a dark disc with a teal sliver and a bright dot. Its lit half is now the riders lamp's
   lit lens as the video renders it, sampled from it (near-white at the centre to (0, 71, 107) at the rim), painted on the right
   half of a disc the lens's size and laid over the lens as a cut-out (the kit's photo item, `cut: true`, `t-lamphalf`,
   visuals.py `lamp-half.png`), centred on the lens and turned to face east like it; the left half stays dark; no separate glow.
   It lights, darkens and rises with the lamp (lampLit, lampsDark, GPARTS). Seen in cost.7, cost.8, close.2 and close.3.
2. **Round wheels.** The kit has no cylinder item and its code is not changed, so each motorbike and ojek on the road carries its
   two wheels as a picture: a dark tyre with a lighter rim, a light hub with five spokes and a bright cap (visuals.py
   `moto-wheels.png`, `t-wheels`), a cut-out laid on its south side, the side every camera of the road sees it from; two small dark
   blocks stay inside the circles for the views from above. `veh()` now returns a small proxy for these: its x, y and z move the
   body and the wheels together, its `bars` holds one more entry whose `grow` is the wheels' fade, so every scene's tweens, sets,
   vOn, vOff and vSet work unchanged. share.6's small models (turned round, far) keep their box wheels.
3. **"the study's time model"** in the jams' source strip (body8); no other "road model" on screen.
4. **The roofs.** The kit's village paints its tile roofs in three brick reds (studio3d.js village `tile`, not the house model's
   M.roof, which this video does not use), set once per house when the village is first drawn. The video cannot reach the built
   houses, so those three reds alone become warm grey-browns as they are set: the head wraps three.js's
   `InstancedMesh.prototype.setColorAt` once at load, through the page's import map (`import("three")`, the same module the stage
   draws with). It settles before the first studio frame: a fresh page whose very first seek is hook.8-end shows 0 brick-red pixels.
   HyperFrames' lint rules (non_deterministic_code, gsap_timeline_registered_before_async_build) do not match it. The kit's files
   are not changed. (If the owner would rather not have the wrap, removing its six lines brings the red back.)

Checks after the follow-up: `vk build transport` "795.0 s (voice), 81 lines, 199 figures ... with 3D", `node --check` clean, no page
error; cues "303 cues in the scenes, 137 in cues.py; 0 problems"; rules_check 0 errors, 1 warning (as before); `vk sync` in sync
(no cue or timing changed); `vk audit` 81 moments, 0 issues. Sheets: every line's stills taken again and each sheet made into a
scratch folder; the 30 whose pixels changed replaced their c-N (3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 16, 17, 18, 21, 22, 23, 24, 25, 26,
27, 28, 29, 30, 31, 32, 33, 34, 38, 39, 40); the other 11 are byte-identical (the map, orbit and end-card sheets, share.3 to 6).
`vk scan transport` (whole video, since the wheels, roofs and lamp touch most road scenes): **"frames 23852 flags 0"** (714 s,
against 485 s before: the wheels' cut-outs add drawing time, so a render will run longer too). After every browser job, no headless
Chrome of this build left.

### The fourth model run's numbers (4 December 2026)

- The owner approved 13 changed lines word for word (direction/APPROVED-2026-12-04.md); script.py checks them against that record. Recorded
  alone (13 lines, 2,161 characters); the old takes are in `voice/aside-2026-12-04/`. Transcribed back: every line says its words
  (the only differences are spellings of the same sounds, such as "ojec"). Their last 30 ms lie within the earlier takes' range.
- figures.json reads the fourth run through revamp_export.py: 8% within 1.5 times, 39% no route, 27% no dearer, 44% where there is a route,
  11% with free parking, 8% with an hour at twice the wage, 21% with an ojek whenever it is faster.
- Pictures: hook.8 gets an ojek at a door; time.2's camera stays with the motorbike, then with the walk; time.4's label says the reach;
  time.5 an angkot outside the model and the four local bus services, named; time.6 an ojek with a clock and a coin, then 21 buses at
  the line; cost.2 an ojek and its coin; cost.5 a second turn, three ojeks and 8 lit; close.4 the angkot and the four services. A new
  vehicle, the angkot's van, in the head. The JICA plate and credit are gone with the line they belonged to.
- Real output (4 December): `vk sound` `165 cues + 81 voice lines, 13:34, -16.1 LUFS` · `vk sync` `in sync` · build 814.1 s, 81 lines, 206 figures · rules 0 errors, 1 warning (maps) · `vk audit` `81 moments checked, 0 issues`, every frame seen · `vk scan` `frames 24424 flags 0` · stacked sets 0 within 1.5 ms and 0 within 40 ms. Not rendered.
