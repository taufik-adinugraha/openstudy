# Transport video: the builder's brief, stages A and B1 (30 November 2026)

## What the owner approved

The owner, 30 November 2026, on the review page: "approve all".

- **The words:** `APPROVED-2026-11-30.md` beside this file, the 81 lines word for word, and the 13 decisions as
  recommended.
- **The plan:** `DIRECTION.md`.
  - Section 1: the story and the object, "the hundred" under five lamps.
  - Section 2: the lines and what each rests on.
  - Section 3: the picture for every line.

The owner's division of labour is that Fable directs and Opus builds. You are the builder, and you build on the
owner's laptop.

## The models to follow

The GDP and forest remakes were built the same way days ago. Read their builder's notes first; they hold the commands,
the gotchas and the checks:
- `video/cases/gdp/remake/BUILD-NOTES.md`
- `video/cases/forest/remake/BUILD-NOTES.md`

The GDP video folder `video/cases/gdp/` is the template: `video.json`, `make_figures.py`, `script.py` with its
APPROVED check and HOLDS, `scenes.js` split into body files, `cues.py` and `film.css`.

Also read:
- `video/cases/FILM-PROCESS.md`
- `video/cases/SCRIPT-GUIDE.md`
- `video/cases/rules_check.py`
- the kit's skill notes in `~/.claude/plugins/cache/taufik-tools/explainer-video-kit/0.1.11/skills/explainer-video/`
  (`references/*.md`, especially `scenes-api.md`, `3d.md`, `qa-and-render.md` and `gotchas.md`).

## Tools

- **The kit:** run `vk` through `video/tools/vkx.sh <command> <args>`. It runs
  `~/Documents/MyWork/explainer-video-kit/bin/vk` from `video/cases` with every `CONDA_*` variable unset, because uv
  otherwise picks Anaconda's numpy and pandas.
- **Browser jobs, one at a time:** wrap every job that starts Chrome in `video/tools/one-browser.sh`. That means
  `vk stills`, `vk audit`, `vk scan`, and anything with headless Chrome. The script waits for the lock and for 20% free
  memory. The laptop has 8 GB, and other sessions use it.
- **After every browser job,** check that no headless Chrome is left: `pgrep -fl -- --headless` must be empty of
  yours.
- **Never** prune or clean uv's cache while a vk process runs.

## Stage A: the words and the voice

1. **Make the video folder `video/cases/transport/`.** It already holds `direction/`; keep it.
   - Start from the GDP video's settings (`vk new … --like video/cases/gdp`, or copy and adapt). If `vk new` refuses
     an existing folder, make it elsewhere in `video/cases` and move the files in.
   - The voice is the same as GDP's: Patrick, `zs057lc0shdaAFXkm2Fm`, eleven_v3, the same settings.
   - Use the openstudy brand with its opening, and subtitles in one short row as GDP.
   - Spoken address: "openstudy dot i d slash transport"; shown: openstudy.id/transport.
   - The "Made … · data … to …" line is read from the records, as GDP does.
2. **`make_figures.py` writes `figures.json`.** It reads every number the lines say and every on-screen label from
   `cases/transport/web/src/data/revamp/*.json` and the verified facts (`revamp/context.json`). The keys are named in
   DIRECTION.md section 2. Nothing is typed.
3. **`script.py`:** the 81 lines, each exactly as in `APPROVED-2026-11-30.md`. Numbers come through the figure
   helpers, and the spoken forms are as approved: "N O two", "P M two point five", "openstudy dot i d slash
   transport".
   - Include an APPROVED check, as GDP's script has: the build fails if any line's text differs from the approved
     file.
   - Use HOLDS where a picture needs a rest, as forest and GDP do: a 1-second rest before a picture changes, and no
     squeezed pauses.
   - Run `vk story`: 0 errors. Read the warnings.
4. **The voice:**
   - Run `vk voice transport --plan`. The approved text is 9,215 characters. If the plan says much more, stop and
     report.
   - Then run `vk voice transport`. The owner approved recording the approved lines; this uses ElevenLabs credits.
   - Check every take as GDP's notes describe: faster-whisper small, offline, one process, nice 15. A take whose words
     differ from its line is moved aside and recorded once more with `--only`.
   - Never print a key.
5. **Length:** run `vk story` again on the recorded lengths and report the voice-timed length with the 8 s opening.
   - If it is past 15:00, stop. The owner decides cuts from DIRECTION.md decision 9.
   - Between 14:00 and 15:00, report it and continue.

## Stage B1: the shared pieces and chapters 1 to 3, then STOP

Build what DIRECTION.md sections 1 and 3 describe, in the approved GDP pilot style, STORY FIRST and ANIMATION LED:
- **The hundred:** 100 small houses with lit windows, and the vehicle that leaves each one, with no person drawn.
- **The gantry of five lamps.** Teal for yes, amber for no, half teal for "for some trips". The speed and cost lamps
  carry a frosted ring labelled "rough". Never red or green.
- **The 3D relief map of the thirteen cities and regencies.** Use it only where place is the point.
- **The road.**
- **The search box over the map before dawn.**

Then build chapters 1 to 3: the question, one morning, and riders.

The owner's picture rules:
- Lit 3D bars in the one shared style, never flat 2D charts.
- No slides and no bullet lists as the main picture.
- No drawn people.
- 3D from changing angles; visuals act out each line.
- The brand mark top right on every frame.
- Uncommon terms are shown as well as said (BPS, regency, ojek, boarding, KRL and the six systems).
- Say "video", never "film".

Checks for B1:
- `vk build transport` with no page errors.
- `python3 video/cases/rules_check.py transport` with 0 errors, though WARNs on map chapters are expected.
- Stills of the middle and end of every line in chapters 1 to 3, through one-browser.sh.
- Contact sheets saved as `video/cases/transport/qa/sheets/b1-*.jpg`, which you look at yourself.

Then **STOP** and report for the main session's style check. Do not go on to chapters 4 to 10, and do not run
`vk score` or `vk sound`.

## Limits

- Work only in `video/cases/transport/` and `video/tools/`. Leave other videos alone.
- No commits; the main session commits.
- No render of any kind: `vk render` waits for the owner's word.
- No ElevenLabs music; music is written in code (`vk score`) and comes later.
- Never open antaranews.com.
- Disk has about 13 GB free. Keep qa stills compact, and delete what you no longer need inside qa/.
- Keep `video/cases/transport/BUILD-NOTES.md` as you go, so another builder could take over.

## When you stop

Reply with:
- what stage A produced: files, characters recorded, takes checked, and the voice-timed length with the opening;
- B1's checks;
- the contact sheets' paths;
- any departure from DIRECTION.md section 3, and why.
