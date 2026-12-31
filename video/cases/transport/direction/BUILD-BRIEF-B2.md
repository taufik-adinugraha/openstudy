# Transport video: the builder's brief, stage B1 fixes, B2 and B3 (30 November 2026)

## Where the video stands

Stage A and B1 are done; their builder's record is `video/cases/transport/BUILD-NOTES.md`. Read it whole first: it
holds the files, the tools, every departure from the plan and the gotchas found.

- **The voice:** recorded and checked. The video runs 13:22.3 with the opening.
- **Chapters 1–3:** built (the question, one morning, riders).
- **Committed:** 33e5eba9, as a checkpoint.

The main session's style check of B1 is below. B1 passes against the GDP pilot style; fix the items listed.

The same rules hold:
- `direction/BUILD-BRIEF.md`: tools, limits and the owner's picture rules.
- `direction/DIRECTION.md`: section 3 is the picture for every line.
- `direction/APPROVED-2026-11-30.md`: the words, which never change.

You are a fresh builder taking over. Keep `BUILD-NOTES.md` going under new headings.

## 1. Fix B1 (the main session's style check, 30 November)

Each fix refers to `qa/sheets/b1-*.jpg`.

1. **The five lamps read as dark boxes.**
   - Make them lamps: a glass lens in a housing with a soft rim, and a faint warm-grey glow while unlit, so they read
     as lamps waiting to light.
   - Lit, they glow teal (yes) or amber (no). Half teal is "for some trips".
   - The frosted "rough" ring on speed and cost must be seen clearly when it comes.
2. **hook.9: the haze reads as blurry blobs (bokeh dots).**
   - Make two distinct layers over the road and towers. One is a translucent gas sheet that thins on "is lower". The
     other is a fine-dust haze that stays on "no clear change".
   - No labels: the line holds back which is which. Keep it subtle and real-looking.
3. **commute.7 end: the riders lamp glows teal as a pointer** before its "In short". Teal means "yes", so no lamp may
   show a colour before its answer. Use a neutral white ring or spotlight as the pointer.
4. **riders.1, "Yes.": the picture is an empty, dim platform.**
   - Act out the yes: a train and a bus pull in, the gates count, and the counter ticks up on "Yes".
5. **The station is plain.**
   - Add modest detail that helps the reading: platform-edge lights, a small sign per system as already labelled,
     and gate counters that glow when they count.
   - No canopy: it hid the trains.
6. **hook.8: in the widest shot the motorbikes are specks.** Bring the camera in, or raise the vehicles' scale in that
   shot, so a motorbike reads as a motorbike.
7. **commute.2 end: the Bogor regency fill is an opaque ochre wash** that hides the map. Use a lighter, translucent
   highlight so the satellite map and lights show through. Keep "Bogor regency" and "Bogor city" told apart.

## 2. Stage B2: chapters 4 to 10

Build the share of trips, a stop within a walk, as fast as a motorbike, cheaper, the jams, the air, and the answer,
as DIRECTION.md section 3 describes.

Remove B1's placeholder at the end of `scenes.body3.js` (`studioOff(cEnd + 1.2)`).

Keep the grammar:
- the hundred carry each chapter;
- each lamp lights only at its chapter's "In short", with "rough" rings on speed and cost;
- numbers appear as lit 3D bars and labels, never flat 2D charts;
- the map only where place is the point (a stop within a walk, the plants to the west, the look-up of a city);
- the real Earth with Sentinel-5P once, in the air chapter.

No drawn people. Never red or green. Every on-screen number comes from `figures.json`.

What the pictures must never suggest (the reviewed pages and the approved lines are the authority):
- **Jakarta and Bodetabek "alike".**
- **"No bus or train" for 61% without its condition.** The 1.5 km walk is shown wherever 61% is.
- **The jam cost as cash.** Rupiah appear only as labels, with time and fuel split.
- **Traffic causing NO2.** The plants to the west fall too on Sundays, and the Lebaran test failed on them.
- **Anyone's own trip.** The look-up in close.7 is a city's figures from BPS's survey.

The close:
- the five lamps lit as the answers;
- close.5 and close.6, the hopeful fact (TransJakarta, and the share rising every year since 2020);
- the map for the look-up;
- the end card with the address and the "Made … · data …" line read from the records;
- the credits with every source shown, and the BPS API notice if BPS WebAPI data is used. The page has the notice, so
  check where it comes from.

## 3. Stage B3: the whole video

As the GDP and forest builders did (their notes have the commands):

1. **HOLDS** checked across the whole video: a 1-second rest before a picture changes.
2. **`vk score transport`**, then **`vk sound transport`**, then **`vk sync transport`**, which must print "in sync".
   The music is written in code; never ElevenLabs music.
3. **`vk build transport`.**
4. **Checks:**
   - `python3 video/cases/rules_check.py transport`: 0 errors.
   - The cue check: 0 problems.
5. **`vk audit transport`:** 0 issues. Look at EVERY line's frame by eye, not a sample.
6. **Stills of the middle and end of every line in chapters 4 to 10, and of every line you changed in 1 to 3.** Make
   contact sheets as `qa/sheets/b2-*.jpg` and `qa/sheets/b1fix-*.jpg`, and look at all of them.
7. **`vk scan transport`** over the whole video: 0 flags.
8. **The final length with the opening.** If it passes 15:00, stop and report; the owner decides cuts from
   DIRECTION.md decision 9.

Every browser job goes through `video/tools/one-browser.sh`, one at a time. Leave no headless Chrome of yours
running. Use `video/tools/vkx.sh` for vk.

## Limits

These are the same as BUILD-BRIEF.md:
- Work only in `video/cases/transport/` and `video/tools/`.
- No commits.
- No render of any kind.
- Never print a key.
- No ElevenLabs music.
- Never open antaranews.com.
- Keep qa compact, and delete the stills you no longer need once the sheets are made.

The words never change: if a picture seems to need a different word, report it and don't edit the line.

## When you stop

Reply with:
- the B1 fixes;
- B2's departures from DIRECTION.md section 3;
- B3's checks with their real output: sync, audit, scan, rules_check, cues, LUFS;
- the final length;
- the contact sheets' paths.
