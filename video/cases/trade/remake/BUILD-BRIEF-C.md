# Trade video: the builder's brief, stage C (2 December 2026, 22:10 WIB)

The review panel is done. `remake/panel/TRIAGE.md` is your list: **sections B and C, all of them**, with the 16 items of
`remake/STYLE-CHECK-B3.md`. The five reports beside it hold the detail (frames, files, values). The frames they cite are in
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/trade-panel/`.
Tools, limits and picture rules are those of the earlier briefs. Notes go under "Stage C" in `BUILD-NOTES.md`.

## What to know

- `timings.json` holds two hand-set corrections: today.5's 10.44 and ore.6's 14 words (commit 10ed0ced). Never run
  `vk voice`; it would undo them.
- **history.6's spoken line waits for the owner** (TRIAGE A). Build its picture so that it works with both wordings: the
  two plates and the sides appear on "two studies", on the second half, and nothing hangs on a word the new line lacks.
  Do not change `script.py`'s line.
- Every figure comes through `make_figures.py` from the records, never typed. Items 12, 13, 18 and 19 are computed; if the
  record does not hold it, leave the item out and say so.
- The order: section B first, then C 12 to 22 (honesty), then C 23 to 27 (the look) and B3's 16. If the look items pull
  against the length of a line, the line's timing wins.
- Where fixes meet in one picture (ore.5, net.3, net.5, net.7, palm.3, history.6, close.3), design that picture once.

## The laptop tonight

The transport model runs on this laptop from 00:00 WIB for about 7 hours as its one heavy job.
- **Browser jobs only until 23:40 WIB, and again when the main session says the model is done.** Between them, code,
  `node --check`, `vk build` (no browser) and `rules_check.py` only. Check `date` before every browser job; never leave one
  running past 23:50.
- So write as much code as you can tonight, in the order above, with short targeted stills before 23:40. At 23:40, or
  when the code is written, STOP and report what is built, what has been seen on a still and what has not. The stills,
  sheets, audit, scan, sound and sync come in the morning, after my message.
- More than 5 GB of disk free and one browser at a time, through `one-browser.sh`, as before.

## When everything is seen (the morning part)

Build, `node --check`, rules check 0 errors, stacked sets 0, stills of every changed moment plus a frame every 3 s of any
chapter whose camera changed, sheets `qa/sheets/c-*.jpg`, `vk sound` (with any new cues), `vk sync`, `vk audit` 0 issues,
`vk scan` 0 flags. No render, no voice, no commit, no push, no `vk clean`. Report item by item: done, partly, not done.
