# Transport video: the builder's brief, stage C, the panel's fixes (1 December 2026)

## Where the video stands

The video is built: chapters 1 to 10, the sound and every check (commit `348909b5`, 13:23 with the opening, not
rendered). The builders' record is `video/cases/transport/BUILD-NOTES.md`. Read it whole first: it holds the files,
the tools, every departure from the plan and the gotchas.

A five-reviewer panel then looked at every line's middle and end frame (`qa/sheets/panel-1..41.jpg`). Its reports are in
`direction/panel/`, and the main session's sorted list is `direction/panel/TRIAGE.md`.

You are a fresh builder. Do one fix round on that list:
- **A:** all of it;
- **B:** all of it;
- **C:** where cheap;
- **D:** nothing (it is empty).

Keep `BUILD-NOTES.md` going under a new heading, "Stage C: the panel's fixes".

The same rules hold:
- `direction/BUILD-BRIEF.md`: the tools, the limits and the owner's picture rules;
- `direction/BUILD-BRIEF-B2.md`: what the pictures must never suggest;
- `direction/DIRECTION.md` section 3: the picture for every line;
- `direction/APPROVED-2026-11-30.md`: the words, which never change.

**No spoken line changes in this round.** If a fix seems to need a different word, report it and leave the line.

## How

- Every new on-screen number goes through figures.json from its record, as the others do. Nothing is typed. That
  includes the JICA South line and the monitors' dates.
- Check each figure the list quotes against its record before you use it. The list's "18.5% against 25.8%" and "4%
  against 23%" for the failed tests come from a reviewer's reading.
- Rebuild after every source fix.
- If a fix changes timing or cues: run `vk sound transport`, then `vk sync transport`, which must print "in sync".
  `cues.py` and `script.py`'s HOLDS may change; the words may not.

## Checks before you stop

As in stage B3, with their real output in BUILD-NOTES.md:
1. `vk build transport`: no page errors. `node --check` on the built scenes.
2. `python3 video/cases/rules_check.py transport`: 0 errors.
3. The cue check: 0 problems.
4. `vk audit transport`: 0 issues. Look at EVERY line's frame by eye.
5. Fresh frames of every line, middle and end, four to a sheet, as `qa/sheets/c-1..41.jpg`:
   - Use the scratchpad scripts the last pass used. In
     `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/transport-b/`:
     `stills.sh <log> all`, then `~/anaconda3/bin/python3 -I sheets4.py <stills dir> <out prefix>`,
     with no line filter, because "all" is not a filter there.
   - Delete the stills once all sheets exist.
   - Look at every sheet, and check each A item on them.
6. `vk scan transport` over the whole video: 0 flags.
7. `vk sync transport`: in sync.
8. The final length with the opening.

## Limits

These are the same as before:
- Work only in `video/cases/transport/` and `video/tools/`.
- No commits.
- No render of any kind.
- Never print a key.
- No ElevenLabs music.
- Never open antaranews.com.
- Run every browser job through `video/tools/one-browser.sh`, one at a time. Leave no headless Chrome of yours
  running. Other sessions' headless Chrome is not yours: leave it alone.
- Use `video/tools/vkx.sh` for vk.
- The laptop is shared: a page builder and a dashboard fixer run at the same time, so run one heavy job at a time.
- Keep qa compact. Delete the panel's `panel-*.jpg` sheets only after your `c-*` sheets exist.

## When you stop

Reply with:
- each A item: done, or not and why;
- B and C: done, and not done with why;
- the checks' real output: build, rules_check, cues, audit, scan, sync, LUFS if the sound was redone;
- the final length;
- the sheets' paths.
