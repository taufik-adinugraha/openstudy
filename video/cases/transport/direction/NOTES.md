# Transport video direction: working notes (30 November 2026)

For whoever takes this over. The brief is `BRIEF.md`; the direction is `DIRECTION.md` (phase 1, waiting for the
owner's word-for-word approval). Nothing was built, recorded, rendered or committed. Only this folder was written.

## State

- `DIRECTION.md` is complete: 10 chapters, 81 lines, 1,740 words, 9,256 characters, all new.
- Not yet done: the owner's approval. After it: an `APPROVED-<date>.md` beside the direction (as in
  `video/cases/gdp/remake/`), then phase 2 (shot list, cue words, camera numbers), which is the builder's.
- The video folder is `video/cases/transport/`. `video/cases/transit/` is the old access study's video: nothing was
  taken from it.

## What was read

- The models: `video/cases/gdp/remake/DIRECTION.md` and `video/cases/forest/remake/DIRECTION.md`, whole;
  `FILM-PROCESS.md`, `SCRIPT-GUIDE.md`, `README.md`, `rules_check.py`.
- The study: `cases/transport/web/src/pages/index.astro` (the fixed story page: its data code and every part's
  text), `web/src/lib/claims.js`, `web/src/data/glossary_main.js`, and all of `web/src/data/revamp/*.json`.
- The review: `docs/source-audit-2026-11/page-panel/transport/TRIAGE.md`, `CHANGES.md`, `reader.md` (findings 1 to 6
  and 19), and the dashboard notes for what "Your city's commute" offers.
- The plan: `cases/transport/spec/plan-2026-10.md` (the five wordings W-1 to W-5).
- Not read in full: `article.astro` (the video says nothing the story page does not).
- The web was not used. antaranews.com was not opened.

## Choices made, and why

- **The object is "the hundred"** (a hundred commuter trips, each a house and its vehicle) **under a gantry of five
  lamps.** Every share in the study is then a count on the hundred, and "winning" is seen as five lamps lighting.
  The map alone could not carry the staircase, the race or the cost.
- **Chapters follow the page's nine parts.** Jams and jam cost are one chapter; the answer carries limits and the
  hopeful fact.
- **The hook has ten lines:** hook.6 names the five tests. Teasers: share (hook.7), the race (hook.8), the air
  (hook.9).
- **Numbers spoken: 23.** Kept as labels on purpose: every rupiah figure, the agency's 23.01 and 23.63 percent,
  TransJakarta's 70 percent of the rise, the KRL's 3.8 percent, free parking's 14 percent, the fine-dust range, ITB's
  38.5 percent.
- **Rupiah medians (Rp 10,000 against Rp 19,947) are not said:** they cover different trips (the page's caption says
  so; TRIAGE A10).
- **Air:** no causal verb anywhere. The chapter's question is "Does the air change when traffic thins?"
- **Length:** the first draft was 1,875 words. It was cut to 1,740 because the GDP remake, at 1,737 words, finished
  at 14:07. Cut on the way: a Bodetabek line in the morning chapter (the gloss moved to reach.3), a motorbike line
  (folded into commute.7), "what the cost leaves out" (now a label in cost.7), a handoff into the cost chapter.

## Arithmetic shown in the direction (all from the revamp JSON)

- hook.8: 60.94 ÷ (100 − 3.05) = 62.9% of the trips that did not keep up had no bus or train in the model.
- commute.3: (765,403 + 1,525,203) ÷ 4,414,974 = 51.9%.
- riders.5: 149,692,455 ÷ 214,667,346 = 69.7%.
- cost.4: 29.9 ÷ 39.06 = 76.5%.
- jams.4: 99.6 × 60 ÷ 250 = 23.9 minutes.
- close.5: 414,346,167 ÷ 264,653,712 = 1.566.
- The hundred, by largest remainder: 79 / 20 / 1 (own vehicle, public, other); Jakarta's 24 public trips as 12 / 10 /
  2 (trains and TransJakarta; ojek, ride-hailing, taxis, bajaj; other); the race as 0 / 3 / 11 / 20 / 5 / 61, the
  same split the page's race draws.

## For the builder, when the words are approved

- There is no `figures.json` for this video: make it from the keys named in section 2's source table, read not
  typed.
- "Made <month year>" comes from the build; the data window is `meta.json` `window` (2006-01 to 2026-10).
- The 2023 survey gives only three mode groups, so the mix of vehicles inside the amber 79 and the teal 20 is
  illustration; label nothing inside them. The motorbike and car split is 2019's (63.3% and 8.8%), on its own plaque.
- Credits on screen: TomTom (non-commercial, with credit), the Copernicus line, BPS's notice on the end card.
- The checks behind the frosted ring: T-5 (time) and T-6 (cost) failed; T-9 (the jam cost) passed but uses the same
  road model.
- The word checks run here were the fraction, percentile and "film" patterns copied from `rules_check.py`; the
  script itself needs a built `narration.json` and was not run.

## Open points for the main session

- The study must be promoted and listed when the video is uploaded, or close.8's address leads nowhere (decision 13).
- If the owner wants money said in the jams chapter, or the agency's 23 percent, the ready lines are in decisions 3
  and 4.
- `CHANGES.md` leaves "about 63%" for the owner to keep or drop on the page. The video does not use it either way.
