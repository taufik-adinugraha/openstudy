# Trade video: the builder's brief, stage A, the words and the voice (1 December 2026)

## What the owner approved

The owner said "record now" on 1 December 2026, after seeing the review page and the credit estimate. The approved words
are `APPROVED-2026-12-01.md` beside this file:
- **72 lines,** with CUT 1 to CUT 6 applied;
- **four short forms** (hook.7, history.8, bought.5 and today.1), recorded as alternates;
- **11,086 characters** in all.

The plan for everything else is `DIRECTION.md`:
- section 2 has the lines and what each rests on;
- section 3 has the picture for every line;
- section 6 has the decisions, each taken as recommended.

Fable directs and Opus builds (the owner's division of labour). You are the builder. **This brief covers stage A only:
the words and the voice. Then STOP.** The pictures come later, because the laptop is running another heavy job, the
transport model.

## The models to follow

GDP and transport were built the same way days ago. Read their builder's notes first, especially their stage A:
- `video/cases/transport/BUILD-NOTES.md` (the newest);
- `video/cases/gdp/remake/BUILD-NOTES.md`.

GDP's remake also shows how to set aside an old video (`video/cases/gdp/before-remake-2026-11-26/`).

Also read:
- `video/cases/FILM-PROCESS.md`, `video/cases/SCRIPT-GUIDE.md` and `video/cases/rules_check.py`;
- the kit's skill notes in `~/.claude/plugins/cache/taufik-tools/explainer-video-kit/0.1.11/skills/explainer-video/references/`
  (`writing.md`, `settings.md`, `sound.md`, `gotchas.md`).

## Tools

- **The kit:** run vk through `video/tools/vkx.sh <command> <args>`; it unsets every `CONDA_*` variable.
- **Browser jobs:** any job that starts Chrome goes through `video/tools/one-browser.sh`. This stage should need none.

## Stage A

1. **Set the old video aside.** `video/cases/trade/` holds September's 4:30 video, "Bananas and T-shirts". Its files
   are not in git.
   - Move them, not delete, into `video/cases/trade/before-remake-2026-12-01/`, as GDP did.
   - Keep `remake/` where it is.
   - Make the new video in `video/cases/trade/`, from the transport video's settings: copy and adapt, or
     `vk new … --like video/cases/transport`.
2. **The settings.**
   - **Voice:** the same as GDP and transport (Patrick, `zs057lc0shdaAFXkm2Fm`, eleven_v3, the same settings).
   - **Brand:** the openstudy brand with its 8-second opening, and subtitles in one short row.
   - **Address:** spoken "openstudy dot i d slash trade", shown openstudy.id/trade.
   - **The "Made … · data … to …" line:** read from the records, as GDP and transport do.
3. **`make_figures.py` writes `figures.json`.** It reads every number the lines say, and every label section 3 names,
   from the trade study's records:
   - `cases/trade-complexity/web/src/data/revamp/*.json`, including `network.json`;
   - `cases/trade-complexity/data/checks/*.json`, including TR-N1 to TR-N3.

   Nothing is typed.
4. **`script.py`:**
   - the 72 lines, each exactly as in `APPROVED-2026-12-01.md`, with numbers through the figure helpers and the spoken
     forms as approved;
   - an APPROVED check, as transport's script has, so the build fails if any line's text differs from the approval
     file;
   - HOLDS, as transport's script has.

   The four short forms are recorded as alternates that are **not** in the timeline. Give them their own ids, for
   example a separate alternates list or chapter the build leaves out. Then applying CUT 7, 8 or 9 later is a swap,
   with no second recording. The APPROVED check covers them too. Run `vk story`: 0 errors, and read the warnings.
5. **The voice.**
   - Run `vk voice trade --plan` and report its characters and cost. The approved total is 11,086 characters. If the
     plan says more than about 11,500, STOP and report.
   - Then run `vk voice trade`. The owner approved the recording, and it uses ElevenLabs credits.
   - Check every take as the GDP and transport notes describe: faster-whisper small, offline, one process, nice 15.
   - A take whose words differ from its line is moved aside and recorded once more with `--only`.
   - Never print a key.
6. **Length.**
   - Run `vk story` on the recorded takes.
   - Report the voice-timed length with the 8-second opening, as recorded, and with CUT 7, then CUT 7 and 8, then 7, 8
     and 9 applied, swapping in the short forms.
   - The cap is 15:00. The director's target is under 14:50 once rests are added: say which cuts that needs.

## Limits

- Work only in `video/cases/trade/` and `video/tools/`. Leave other videos alone.
- No commits; the main session commits.
- No render, no build of pictures, no stills and no browser in this stage.
- No ElevenLabs music.
- Never open antaranews.com.
- Keep `video/cases/trade/BUILD-NOTES.md` as you go.
- **The laptop is shared.** A Java model run, the transport study, may be using 3–4 GB. Keep to one process for the
  take checks, at nice 15.

## When you stop

Reply with:
- the files made;
- the characters recorded;
- the takes checked and any recorded again;
- the lengths (as recorded, and with each cut applied);
- the cuts needed to get under 14:50.
