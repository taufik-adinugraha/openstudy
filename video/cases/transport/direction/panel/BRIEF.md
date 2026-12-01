# Review panel: the transport video (30 November 2026)

You are one of five reviewers of openstudy.id's video "Is public transport winning in Greater Jakarta?". Each reviewer
takes one point of view and tries hard to find faults: what a viewer would misread, what is wrong, unclear, dull or ugly.
The video is built but not rendered. Your findings decide the last fixes before the render.

## Background
- The video is story-first and animation-led, in the style the owner approved for the GDP and forest videos: a 3D studio
  at dusk, one object carrying the story, the camera always moving, one short subtitle row, the brand mark top right.
- The object here is "the hundred": 100 small houses with lit windows and the vehicle that leaves each one on a weekday
  morning (no drawn people), under a gantry of five lamps, one per question (riders, share of trips, a stop within a
  walk, speed, cost). A lamp lights only at its chapter's "In short": teal for yes, amber for no, half teal for "for some
  trips". The speed and cost lamps carry a frosted ring labelled "rough", because the models behind them failed their
  checks. Never red or green.
- Numbers appear as lit 3D bars and small labels, never flat 2D charts. The map of Greater Jakarta (thirteen cities and
  regencies) is used only where place is the point; the real Earth with Sentinel-5P appears once, in the air chapter.
- The narration is approved by the owner word for word and recorded. Do not propose new wording unless a line is
  factually wrong or would mislead; then mark it MUST, with the evidence. Everything on screen is open to change.
- Length 13:15, 13:23 with the 8 s brand opening.

## What to read
Paths are relative to ~/Documents/MyWork/Demo/demo-lab.
- **The frames (from the current build):** every line's middle and end frame, four to a sheet, in story order, each frame
  labelled with its line id: video/cases/transport/qa/sheets/panel-1.jpg to panel-41.jpg (open each with Read; look at
  all of them).
- **The words and their timing:** video/cases/transport/narration.md. The approved text:
  video/cases/transport/direction/APPROVED-2026-11-30.md.
- **The plan for every picture:** video/cases/transport/direction/DIRECTION.md section 3 (and section 1, the story and the
  object). What the builders changed and why: video/cases/transport/BUILD-NOTES.md (stage B1, then "Stage B1 fixes, B2
  and B3").
- **The facts:** the study's current pages on staging, as text: docs/source-audit-2026-11/page-panel/pages/transport-staging/story.txt
  and article.txt. Every figure the video uses, with its record and key: video/cases/transport/figures.json; the records
  themselves: cases/transport/web/src/data/revamp/*.json. The page review's fixes: docs/source-audit-2026-11/page-panel/transport/TRIAGE.md.
- **The owner's rules:** ~/.claude/projects/<project>/memory/:
  visuals-act-out-narration.md, videos-not-slides.md, video-rules-enforced.md, numbers-need-meaning.md,
  section-conclusions-and-rests.md, video-style-preferences.md, satellite-visuals-real-earth.md, films-self-contained.md,
  plain-intuitive-sentences.md, film-feedback-checklist.md, film-production-process.md, stories-flow-and-silver-lining.md.

## What the pictures must never suggest (the reviewed pages and the approved lines are the authority)
- Jakarta and Bodetabek "alike".
- "No bus or train" for 61% without its condition: the 1.5 km walk must be shown wherever 61% is.
- The jam cost as cash: rupiah only as labels, with time and fuel split.
- Traffic causing NO2: the plants to the west fall too on Sundays, and the Lebaran test failed on them.
- Anyone's own trip: the look-up at the close is a city's figures from BPS's survey.
Check each of these in the frames.

## Already known (do not report again)
- No TransJakarta bus stops are drawn on the reach map (the stop locations are not on this machine); only the study's
  rail stations and lines are lit.
- The NO2 gas is not drawn on the globe in air.2 (no field for this region on this machine).
- Frames in the middle of a fast camera move (the dive in hook.6, commute.2-4 on the map, the drops in reach, air.2-4 in
  orbit) may crop background pieces; the flash scan passed them.
- A subtitle crossfade shows two pages for about 4 frames at each page change (a known kit issue, all videos).

## Write
Your report to video/cases/transport/direction/panel/<your role>.md:
1. **Verdict** in one line: ready to render, ready after the MUST fixes, or not ready.
2. **MUST fix:** each with the line id (and mid or end frame), what is wrong, why it matters to a viewer, and the exact
   fix (what to change on screen; for a spoken line, only if it is wrong, with the evidence).
3. **SHOULD fix:** the same shape.
4. **Notes:** what works and must be kept.
Keep it concrete and short; a finding without a line id and a fix is not useful.

## Limits
Read only, except your report file. No browser, no build, no render, no web, no other agents. Never open antaranews.com.
