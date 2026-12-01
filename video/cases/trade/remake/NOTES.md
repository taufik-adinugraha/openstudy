# Trade video direction: working notes (1 December 2026)

For whoever takes this over. The brief is `BRIEF.md`; the direction is `DIRECTION.md` (phase 1, waiting for the
owner's word-for-word approval). Nothing was built, recorded, rendered or committed. Only this folder was written
(`DIRECTION.md` and this file). The sections below "The network chapter" describe the first pass, before the
network chapter: where they give counts (72 lines, 33 numbers), the State section is the current one.

## State

- **Revised 1 December 2026: a network chapter was added** (chapter 4, graph.1 to graph.6), after the owner asked for
  graph analytics in the study and in the video. `DIRECTION.md` now has 11 chapters: 78 lines written (1,977 words,
  11,032 characters), 8 cuts proposed and marked (CUT 1 to CUT 8, with short forms of hook.7, history.8 and bought.5,
  and CUT 9 in reserve), leaving 70 lines, 1,820 words, 10,166 characters.
- Length: with the cuts about 13:05 by the usual count and about 14:47 at the pace of the GDP remake's recording;
  without them about 16:01. The cap is 15:00. Decision 10 has the order and the length after each cut.
- gain.4 and today.4 are exactly as the main session changed them (its review is the last section of the
  direction; the director's revision note stands just above it).
- Not yet done: the main session's check of the six new lines, then the owner's approval. After it: an
  `APPROVED-<date>.md` beside the direction (as in `video/cases/gdp/remake/`), then phase 2 (shot list, cue words,
  camera numbers), which is the builder's.
- `video/cases/trade/` still holds September's 4:30 video ("Bananas and T-shirts"). Nothing was taken from it.
- Nothing was built, recorded, rendered or committed in either pass. Only this folder was written.

## The network chapter (1 December 2026)

- **Read for it:** the plan's Amendment 9; `cases/trade-complexity/data/checks/TR-N1.json`, `TR-N2.json`,
  `TR-N3.json` (values, notes and `does_not_say`); `data/revamp/derived/network/viz.json` (structure, Indonesia's
  entry, the groups in view, the links). The page's network section did not exist yet in `index.astro` or in
  `web/src/data/revamp/` (decision 16: check the lines against it before recording).
- **Its id is `graph`,** not `network`, so that nothing that matches ids by their start confuses it with `net`.
- **Spoken numbers: three.** About 24th and about 25th (TR-N1 `summary_mean_rank`, 24.0 and 25.33, of 213 and 226
  economies) and 72 percent (TR-N3 stage 1, China 0.7215).
- **Kept as labels on purpose:** the buying-side ranks (28.33, 29.33); the buyers of at least US$10 million (86.0,
  155.33; the floor is in current dollars, so the count needs its caution); the rank by value (23 and about 26);
  Japan 18.5% and China 25.5% of Indonesia's trade; China's lithium-ion cells to the USA (19.8%) and Germany (17.5%).
- **The 2000–2002 group is never spoken.** It is not stable (at resolution 0.8 its three largest are the USA, Japan
  and China). graph.4 uses the largest partner overall for that window (`reported.
  indonesia_five_largest_partners_overall`), which does not depend on the grouping, and the 2022–2024 group, which
  is stable. The picture shows the earlier grouping with a label.
- **No BACI dollar level is said or shown.** The US$10 million floor in one label is the measure's own definition.
- **The picture:** one flight through the 60 points of `viz.json` in its fixed layout (no simulation, no point
  moves after the opening morph from the Earth's sea lanes). Size is the PageRank export score of the year on the
  counter; colour is the trading group (violet, rose, pale sky, sand; no teal or amber). Among the 60, the points
  that change group between the windows are Russia and Egypt (to Indonesia's group from Germany's), Brazil, Chile,
  Argentina and Iraq (from the USA's), South Africa (from its own) and Nigeria (from the USA's to Germany's).
- **Where the time came from.** The 72 lines were already at about 14:33 at the recording pace once today.4 was
  rewritten (1,792 words, not 1,773). The chapter costs about 88 s. Cuts 1 to 6 are handoffs and gain.2 (about 41
  s); cut 7 is rattan (about 16 s) and cut 8 biodiesel (about 17 s). today.4 is no longer a cut candidate: the
  owner asked for it to say more.
- **Corrected on the way:** gain.4 is 34 words, not 35; the totals of two chapters; gain.4's picture label, which
  still said "foreign workers: not in the survey".
- **Arithmetic:** 847 ÷ 750 = 1.129 (GDP remake, finished length over its count). As written: 1,977 ÷ 2.6 = 760;
  + 39 + 23 + 12 + 9 + 8 = 851 s; × 1.129 = 961 s. After the cuts: 1,820 ÷ 2.6 = 700; + 35 + 21 + 12 + 9 + 8 = 785
  s; × 1.129 = 887 s. Nickel pulses by largest remainder from `tr_n3_stage1.csv`: China 72 of 100.

## What was read

- The brief, whole.
- The models: `video/cases/transport/direction/DIRECTION.md` (whole) and its `panel/TRIAGE.md` (whole);
  `video/cases/gdp/pilot/DIRECTION.md` (the narration, its checks and the first six shots);
  `video/cases/gdp/remake/DIRECTION.md` (section 1 and the start of section 2);
  `FILM-PROCESS.md`, `SCRIPT-GUIDE.md`, `README.md`, `rules_check.py` (whole).
- **Not read:** `video/cases/forest/remake/DIRECTION.md`. The structure, register and level of detail were taken
  from the transport direction, the newest of the three. Read forest's if a question of form comes up.
- The study: `cases/trade-complexity/web/src/pages/index.astro` (whole), `web/src/lib/claims.js` (whole), the
  glossary entries the video uses (`web/src/data/glossary_main.js`), and `web/src/data/revamp/`: `meta`, `kpi`,
  `basket`, `checks`, `context`, `food`, `goods`, `palm` whole; `nickel`, `fuel`, `flows`, `next`, `history` by
  key; `claims.json` by its counts and every scored and unscored nickel figure; `public/data/explorer.json` for the
  2025 chapters.
- The plan: `cases/trade-complexity/spec/revamp-2026-10.md`: what came before, the owner's decisions, "Claims the
  page may make", "Honest explanations", and Amendments 1 to 8, whole. Not read: its definitions and the checks'
  full rules (the rules were read from `checks.json`).
- The review: `docs/trade/page-panel/TRIAGE.md` and `docs/trade/PAGE-NOTES.md`, whole. The five reviewers' reports
  were not read one by one; `fairness.md` was searched for its Antara findings only.
- The checks: `cases/trade-complexity/data/checks/` TR-4a, 4b, 4c, 7a, 7b, 3a, 2a, 2b, 2c, M1, M4: status and
  values, compared with the page data (they agree).
- The claims: `data/revamp/claims/README.md` (whole) and `claims_vs_records.json` by outcome and side.
- **Not read:** `docs/trade/research/history.md` and `docs/trade/page-facts.json`. Every history sentence in the
  video is from `history.json`, which the export makes from those two and the page shows; the video uses nothing the
  page does not.
- **Not read:** `article.astro` (the video says nothing the story page does not).
- The web was not used. antaranews.com was not opened.

## Choices made, and why

- **The object is the quay:** two ships (leaving = sold, warm white; arriving = bought, blue), each with a deck of a
  hundred containers, so every share is a count. A signal mast of five lamps stands for nickel's five questions.
- **No lamp answers "did hilirisasi pay off?"** The page gives no yes or no, so the mast must not. Risk noted in
  decision 5: three teal lamps in a row can read as "yes". The frosted ring, the dark fifth lamp and four grey
  outlines for what is not counted are there against that; the panel should test it on a first-time viewer.
- **Colours:** the page's gold for "sold" is made warm white, so it is never read as amber ("no").
- **Chapters:** hook, history, today, ore, net, gain, palm, bought, said, close. The claims come before the answer
  (the page has them after) so the video ends on the answer and the hopeful fact.
- **No names.** No politician, party, ticket, outlet or company is said or shown. The only quoted words are the WTO
  Secretariat's (history.7). Roles said: "the industry ministry" (net.3), "the energy ministry" (net.5), "the energy
  minister" (net.6).
- **The claims chapter** gives the count (18 of 27), the rule (5 percent) and why matching figures differ: for 2025,
  chapter 75 alone is US$9.73 bn and the nickel chain with ore is US$34.57 bn. The split of outcomes by side
  (government 12 match and 6 beside; critics and analysts 4 and 2; international 2 and 0; tickets 0 and 1) is in the
  record and is deliberately not said or shown.
- **Numbers spoken: 33.** Kept as labels on purpose: 46% (1962), the oil prices, 5.5 and 3.8 times, the dollar
  amounts for nickel, 78% and 12.6% (ore count against nickel mined), the tonnages of ore, 7% (2022), 40 and 10
  quarters, the duty rates, Malaysia's shares, US$17.4 bn and US$9.7 bn, rice by year, 123 claims, US$38.3 bn.
- **Not said at all:** Indonesia's share of the world's nickel mined (the plan forbids "the world's largest" in the
  study's voice, and the share invites it); any claimed figure; the two "no imports" statements (decision 7).
- **"Half" is not spoken.** `rules_check.py` flags the bare word, so the plan's "half the rise in biodiesel" is a
  label reading "at least 50% of the rise", and matte is not called "half-finished".
- **Length:** the first draft was 92 lines and 2,235 words. Cut on the way: the 2025 tariff line (decision 3), the
  commodity boom and China in history (China is in today.5), the world share of nickel, the count's "nickel mined"
  caveat (now a label), "what the sum leaves out" (a label in net.7), the oil and gas deficit since 2012 (a label),
  soybeans and sugar, the third count for 2025, a line pointing at the website from the claims chapter.

## Arithmetic shown in the direction (all from the revamp JSON)

- hook.8, ore.4: 32,041,220,016 ÷ 5,785,782,106 = 5.54 (`nickel.json` `tr4a`).
- hook.9: 18 ÷ 27 = 66.7% (`claims.json` `n`).
- history.3: 12.60 ÷ 1.70 = 7.4 (the two crude prices in `history.json`, era `oil`).
- today.2: 15.9 + 12.2 + 9.9 = 37.9%; today.3: 15.2 + 15.2 + 13.2 = 43.6% (`explorer.json`, 2025, chapters over the
  chapter table's total).
- net.5: 313.67 ÷ 176.08 = 1.781; nickel mined 2.60 ÷ 2.31 = 1.126 (`tr4b.ore_count`).
- gain.6: 426,157 ÷ 129,738 = 3.28 (`tr7b.ratio`).
- gain.2: 5,405.6 ÷ 5,413.0 = 99.9% (`series.destinations_2025.mhp`).
- bought.4: (444,509 + 356,286 + 407,741 + 429,207) ÷ 4 = 409,436 t.
- close.5: (84.93 + 83.81 + 83.43) ÷ 3 = 84.06% (`palm.json` `tr3a.yearly.IDN`).
- The hundred containers, by largest remainder: exports 16 / 12 / 10 / 62; imports 15 / 15 / 14 / 56 (the three add
  to 43.6, said as 44; each block's label carries its own share to one decimal).

## For the builder, when the words are approved

- There is no `figures.json` for this video: make it from the keys named in section 2's source table, read not
  typed.
- **Do not read `statements.rice`** in `web/src/data/revamp/fuel.json` or `data/checks/TR-2c.json`: it still holds
  the retired sentence (wire copy). The video uses neither statement.
- Never export or show `side` from `claims_vs_records.json`, or `first_outcome`. The tags carry a date only.
- The names on the teal clips come from each figure's `matched_by.name` and `holds` in `claims.json`.
- The "Made <month year> · data <from> to <to>" line: the month from the build date, the window from `meta.json`
  `window` (1995 to 2026-09). The history shares start in 1962 (World Bank), which the plaque says.
- The relief map marks no mine, park or plant: the records hold no locations, only the three provinces' names.
- Objects to build from boxes: listed at the end of the grammar in section 3.
- `rules_check.py` looks for "hope" in the close (close.5 has "gives hope") and for an "In short" line in every
  chapter but hook and close (all eight have one).

## Things seen on the page, for the owner (decision 13)

- "Most of all it sells …" still opens the first short answer and Part two's bold line (`ANSWERS_BASKET`).
- The retired rice sentence is still in `fuel.json` and `TR-2c.json` (not shown on any page).
- 2025's imports have two totals: US$241.9 bn (table by origin) and US$241.4 bn (chapter table); 0.2% apart.
