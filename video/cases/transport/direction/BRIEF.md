# Transport video: the director's brief (30 November 2026)

## What the owner asked

The transport study ("Is public transport winning in Greater Jakarta?", openstudy.id/transport/) was reviewed, fixed
and given an interactive dashboard on 29–30 November 2026. It is on the staging site, not yet listed.

The owner, 30 November 2026: promote and list it "later after we build video". So the study's video is next.

The owner's division of labour, 7 November 2026: Fable gives the video DIRECTION, and Opus executes it (scenes, cues,
builds, audits, renders).

You are the director. You write PHASE 1, a direction document the owner approves line by line before anything is
recorded. You build nothing.

## The model to follow

Two direction documents for videos the owner approved ("approve all", 26 November 2026). Read both whole and follow
their structure, register and level of detail:
- `video/cases/gdp/remake/DIRECTION.md`
- `video/cases/forest/remake/DIRECTION.md`

The style they follow was set by the GDP pilot, which the owner approved as "very good":
`video/cases/gdp/pilot/DIRECTION.md` and `video/cases/gdp-pilot/`. Its rule is STORY FIRST, ANIMATION LED:
- One or two numbers per chapter.
- One object carries the story through the whole video, as the tower does in GDP and the plot of 100 trees in
  forest.
- Each picture acts out its line.
- No number is shown merely as a number.

Also read:
- `video/cases/FILM-PROCESS.md`
- `video/cases/SCRIPT-GUIDE.md`
- `video/cases/README.md`
- `video/cases/rules_check.py`: what it flags is what the owner forbids.

`video/cases/transit/` is an older video of the superseded access study (/transit/ now forwards to /transport/). Do
not reuse its numbers.

## What the video says

The video tells the study's final, fixed answer. It may say less than the pages, never more and never the opposite.

- **Pages as served after the fixes:** `cases/transport/web/src/pages/index.astro` (story) and `article.astro`. The
  page data is in `cases/transport/web/src/data/revamp/*.json`.
- **What changed and why:** `docs/source-audit-2026-11/page-panel/transport/TRIAGE.md` and `CHANGES.md` beside it.
  - These short answers must NOT come back in the video: "alike"; "61% have no bus or train" without its 1.5 km walk;
    "the jams cost you Rp 3.5 million" as cash; "at most 2.6%"; "traffic drives NO2"; the KRL on-time line as the
    hopeful fact; Antara-carried figures; "about 63%".
- **The first-time reader's findings 1–6 and 19:** `docs/source-audit-2026-11/page-panel/transport/reader.md`. The
  script should carry them over.
- **The plan:** `cases/transport/spec/plan-2026-10.md`.
  - The five parts of "winning" (W-1 to W-5) have fixed wordings.
  - The yes/no line now opens the page: "On riders, yes. On its share of trips, on stops within a walk and on speed,
    no. On cost, for some trips."
  - T-5 and T-6 (the time and cost models) failed. Say so wherever the video uses them.
  - The owner's rule: no "your trip" finder. The video never tells a viewer what their own trip would take or cost.
- **The hopeful fact (owner, 29 November):** from the study's own records.
  - TransJakarta carried about 57% more riders in 2025 than in 2019, about 150 million more.
  - Jakarta's share of trips has risen every year since 2020 and passed its 2019 level in 2024.
- **Dishub's own 2025 target:** 23.01%, met at 23.63%. Tell it fairly, beside the path to 60%.

## The owner's rules for videos

These are from the owner's own words over many sessions. Each is a hard rule.

**Process**
- Every spoken line is approved by the owner word for word before recording. Write each line exactly as it will be
  said.

**The opening**
- Open on a provoking question shown as a SEARCH BOX or KINETIC TYPE, never speech bubbles.
- Then the premise and three teasers that hold back the key part, then a promise of the payoff. Every teaser is paid
  off later.
- The first one or two minutes answer what this is, why care, and what is useful.

**Story**
- Say what each number means for people, with the yes/no first.
- Show comparisons as pictures.
- Say percent: never fractions ("a fifth"), never "1 in N", never percentile-speak.
- One or two numbers per chapter.
- An "In short" line before each new section (chapter).
- A 1-second rest before a picture changes. Don't squeeze pauses.
- The video stands on its own:
  - no site-only names;
  - no unexplained windows or results;
  - uncommon terms are explained at first use, said AND shown (Bodetabek, KRL, Mikrotrans, ojek, frequent stop,
    door to door, PM2.5, NO2, Lebaran, and so on).
- Tell the final version only: no "first run", "fixes", "second try" or review history.
- Never frame a gap as the absence of expertise ("no single expert"). Frame collaboration as what people can add.
- One true hopeful fact from the study's own records, highlighted.
- Every statement is a sourced fact, shown arithmetic, or plain connective text. No opinion and no unsourced colour.

**Pictures**
- No drawn people. Objects instead: trains, buses, motorbikes, cars, stations, roads, clocks, coins, fuel, smoke.
- Visuals act out the narration: braking, queues, a train arriving, smoke thinning on a Sunday. Show 3D from changing
  angles.
- Numbers appear as lit 3D bars in the one 3D chart style across videos, never flat 2D charts.
- A map or the Earth ONLY where place is the point. Here place often is the point: commuter flows between the
  thirteen cities, stops within a walk, the plants to the west. Elsewhere use an animation that acts out the line.
- Satellites and the Earth look real (true colour, polished craft and orbits), for example Sentinel-5P over Jakarta.
- Videos must not look like slides: no bullet lists or text boxes as the main picture.
- Music is quiet and cheerful-futuristic, never gloomy, written in code. Never ElevenLabs music; its sound effects
  are fine.

**Words**
- Say "video", never "film", in narration and on screen.

**Frame and fixed elements**
- The 8-second openstudy.id brand opening; the small animated brand mark top right on every frame.
- Subtitles in one short row.
- "Made <month year> · data <from> to <to>" on the opening and the end card, read from records.
- A short end link.
- The BPS API notice in the credits («Layanan ini menggunakan API Badan Pusat Statistik (BPS).») if BPS's WebAPI
  data is used. Check the page's notice.

**Length**
- At most 15:00 including the opening. Aim for about 12 to 14 minutes. Recent case videos run about 13:40–14:10.

## What to write

Write `video/cases/transport/direction/DIRECTION.md`, with the same sections as GDP's:

1. **The story:** who watches and what they take away; the object that carries the story; the chapter plan; the
   opening; the hopeful fact.
   - A candidate object: the morning commute itself, or 100 commuters as 100 small vehicles leaving the thirteen
     cities. Choose what makes the five parts of "winning" easy to see.
2. **The narration, line by line**, with ids (hook.1, riders.1, …), every line exactly as spoken. Then "What each
   sentence rests on": the record file and key, or the verified fact id, for every number and claim.
3. **The picture for every line:** the grammar, then chapter by chapter what moves on screen, tied to spoken words
   where it matters.
4. **Checks against the owner's rules:**
   - numbers per chapter;
   - the other rules one by one;
   - length (words at about 150 a minute, plus the opening and rests);
   - characters to record;
   - a cold-read flow audit.
5. **What stays on the website:** what the video leaves out, and why.
6. **Decisions for the owner:** each with your recommendation.

Keep `video/cases/transport/direction/NOTES.md` as you go, so another agent could take over.

## Limits

- Write only in `video/cases/transport/direction/`.
- Read anything in the repository.
- No commits.
- No `vk` commands, no builds, no renders, no browser, no recording, no ElevenLabs.
- The web only to check a fact. Never open antaranews.com, and use no Antara wire copy (owner, 29 November).
- Every number you put in a line must come from a record or a verified fact (`cases/transport/data/records/context.json`
  or `web/src/data/revamp/context.json`). Name it in section 2. Compute only shown arithmetic, and show it.

## When you finish

Reply with:
- the chapter plan;
- the number of lines and words;
- the estimated length;
- the characters to record;
- the figures said;
- the owner's decisions.
