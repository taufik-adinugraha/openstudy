# Trade video: the builder's notes

Kept as the build goes, so another builder can take over. The brief is `remake/BUILD-BRIEF.md`; the plan is
`remake/DIRECTION.md`; the approved words are `remake/APPROVED-2026-12-01.md` (the owner, 1 December 2026: "record now";
72 lines with CUT 1 to CUT 6 applied, and four short forms recorded as alternates). The models are the transport and GDP
remakes (`video/cases/transport/BUILD-NOTES.md`, `video/cases/gdp/remake/BUILD-NOTES.md`).

Tools: every vk command through `video/tools/vkx.sh` (vk from video/cases with CONDA_* unset). No browser job in stage A.

## Stage A: the words and the voice (1 December 2026)

### 1. The old video, set aside

- September's 4:30 video ("Bananas and T-shirts", untracked in git, no video.json) moved, not copied, into
  `before-remake-2026-12-01/`: `__pycache__/`, `assets/` (score.m4a, story.json, voice-preview.m4a, voice.wav), `cues.py`,
  `film.css`, `material.json`, `material.md`, `narration.json`, `narration.md`, `out/` (trade.mp4, 39 MB), `scenes.js`,
  `script.py`, `timings.json`, `visuals.py`, `voice/` (50 takes, mp3 + json, and levels.json). `remake/` stays where it is.
- Checked: a manifest of every file (path, size, md5) made before the move and again after it: **120 of 120 files,
  138,057,686 bytes, every size and md5 identical**.

### 2. The folder and its settings

- `vkx.sh new trade --like transport --title "What does Indonesia trade with the world, and did hilirisasi pay off?"`: it
  copied brand, theme, voice, music, mix, pace, subtitles, end, lint and render from transport, and the kit's template
  files (cues.py, film.css, scenes.js, figures.json, script.py) and a .gitignore. Then `video.json`: url
  `openstudy.id/trade` / "openstudy dot i d slash trade"; length 882 / 892 / 60 (14:50 and 15:00 with the 8 s opening:
  the director's target and the cap); `three_d` on, region `indonesia` (GDP's; the nickel provinces); music key D, 120
  bpm (only so the score differs from GDP's C and transport's F; `vk score` comes in stage B).
- Voice: Patrick, `zs057lc0shdaAFXkm2Fm`, eleven_v3, stability 0.5, similarity 0.8 (transport's and GDP's). The openstudy
  brand and its 8 s opening; subtitles one short row (64, clause).
- **Not yet written (stage B):** `scenes.js`, `cues.py` and `film.css` are still the kit's template placeholders.
- `visuals.py` (new, stage A part only): `D.asof`, made = the folder's last commit month (2026-12), data window from
  meta.json: "Made December 2026 · data 1995 to September 2026". Checked by calling `build()` in Python (no `vk build`):
  `{'made': '2026-12', 'data_from': '1995', 'data_to': '2026-09'}`. Stage B adds the pictures' data to it.

### 3. Figures (make_figures.py → figures.json)

- `make_figures.py` reads every number the lines say, and the labels DIRECTION.md section 3 names, from
  `cases/trade-complexity/web/src/data/revamp/` (meta, kpi, history, basket, flows, fuel, food, nickel, palm, claims,
  context, network), `data/checks/` (TR-4a, TR-4b, TR-3a, TR-2a, TR-7a, TR-7b and TR-N1 to TR-N3: rules, values),
  `web/public/data/explorer.json` (2025 by HS chapter, as the page reads it) and `web/public/data/network.json` (the page's
  60 economies and their groups). Wording facts come from the page's own sentences (index.astro, claims.js, Claims.astro),
  its word list (glossary_main.js) and the plan (spec), each matched in full or the run stops. **319 figures. Nothing
  typed:** windows are read from the records (TR-4a's from the USGS years it averages, checked against Q_before and
  Q_after; TR-3a's from its rule, checked against the yearly means; TR-4b's mark from its rule, checked against
  claims.js `r_ladder`); the decades ("1980s", "1990s") from the fact's text and from TR-N1's first window; "eightfold" and
  "two studies" from the facts' words; "three" groups from the page's `top3`; "the three tickets of the 2024 election" and
  the 5% rule from the page's sentence (Claims.astro), the 5% checked against all 18 matches' reasons and the three tickets
  against the claims record; the provinces' English names from TR-7b's rule.
- Values the lines say, as read: 2025, US$282,504.9 m and US$241,856.7 m (kpi); 5.538 (32.04 ÷ 5.786 bn); 18 of 27
  (66.7%); 1962, farm raw materials the largest (45.6%); US$1.70 (1971) and US$12.60 (July 1974), 7.41; fuel 82.4% (1982,
  the peak); oil US$25 → US$13 in 1986 (−48%); manufactures 56.7% (2000, the peak); "early 1980s"; "eightfold"; two
  studies, a 2026 article; WTO 2013; exports' three largest chapters 27, 15, 72 = 15.87 + 12.16 + 9.90 = 37.93%; imports'
  27, 84, 85 = 15.23 + 15.18 + 13.21 = 43.62% (shares of the chapter table's totals, as the page); fuels sold 71.5% not
  oil or gas (the page's "mainly coal"), fuels bought 89.0% oil, 71.7% of that refined; China 5.08% (2002), 23.70% and
  36.19% (2025), the largest partner both ways (ASEAN and the EU included); PageRank place 24.0 (1995–1997, 213
  economies) and 25.33 (2022–2024, 226); Japan (2000–2002) and China (2022–2024) the largest partners, China first of the
  stable 2022–2024 group; China 72.15% of the nickel chain's exports (2022–2024); January 2020; 2017–2019 and 2023–2025;
  78.39%; R 3.922, 3.703, 2.261, mark 3.3, 3.578 and 3.131; ore count +78.1% against nickel mined +12.6% (6.2 times);
  battery share 7.05, 9.61, 18.90, 23.56%; jobs 129,738 (2014) and 426,157 (2025), 3.28 times; 10 of 40 quarters; duty
  2011, 22.5% against 13% and 10%; palm oil 38.57 → 62.69% (2008–2010, 2012–2014), Malaysia 77.99 → 69.01%, the last three
  years 84.06%; 14 of 17 years, 2009–2025, 35,474.7 kt (2008) → 55,328.5 kt (2025); 2 of 5; rice 409,436 t a year
  (2019–2022), 4,519,421 t (2024), 454,158 t (2025); 123 claims; 2025's counts US$9.73 bn (chapter 75) and US$34.57 bn
  (the nickel chain with ore).
- **A departure from DIRECTION.md section 3, for stage B:** today.3's deck lights 44 containers (the spoken share). The
  direction gives "15, 15 and 14", but split by largest remainder the three are **16, 15 and 13** (`m_containers`; fuels
  15.23% has the largest remainder). The exports' deck is 16, 12 and 10 (`x_containers`), as the direction says.
  The hundred nickel pulses of graph.5 by largest remainder: China 72, Taiwan 7, India 5, Japan 4, Viet Nam 3, South Korea
  2, then one each (`n3_pulses`). The economies that change group (`net_movers`) are the direction's eight.

### 4. script.py

- The 72 lines and the four short forms, each exactly as approved; 11 chapters, titles as approved. Numbers through the
  kit's helpers (`about`, `n`, `pct`, `word`, `year`, `text`) and a few of this script (`num`, `P`, `ordw` "twenty-fourth",
  `hundreds` "a hundred", "two hundred", `thousand` "about 130 thousand", `mt` "about 0.4 million", `bn` "9.7 billion").
  Every year in a line comes from a figure.
- **The ids are the approved ones** (gain.1, gain.3 … gain.6; said.1 … said.5, said.7). The kit numbers a chapter's lines
  1, 2, 3 …; the script gives each line its approved number and hands it to the kit's build (`_ids`, which stands in for
  `enumerate` inside the kit's story module for this run only; the kit's files are not changed). The APPROVED check would
  stop the build if the kit ever numbered them otherwise.
- **The short forms have their own ids, hook.7s, history.8s, bought.5s and today.1s,** and are recorded beside the lines
  they would replace. `CUTS = set()` near the top of script.py makes CUT 7, 8 and 9 (in order only): CUT 7 drops history.7
  and puts hook.7s and history.8s in place of hook.7 and history.8; CUT 8 drops bought.3 and puts in bought.5s; CUT 9 puts
  in today.1s. After `s.done()`, the recorded lines the timeline does not use are added to narration.json with `"spare":
  true` (the kit's `vk voice` records every line of narration.json; the timing, assets/story.json, holds the timeline only),
  and narration.md gets a table of them. So every one of the 76 texts is recorded once, under its own id, and a cut is a
  one-line change with nothing recorded again: tested on scratch copies with CUTS {7}, {7, 8} and {7, 8, 9}: each passes the
  APPROVED check and still lists 76 recorded lines, 11,119 characters.
- **Spoken forms** (DIRECTION.md section 2, as the approval says): the lines carry "B P S" (and "B P S's"), "H S", "M H P",
  "page rank", "twenty-fourth", "twenty-fifth" and "openstudy dot i d slash trade"; that is what narration.json holds and the
  voice reads. The written forms (BPS, HS, MHP, PageRank, 24th, 25th, openstudy.id/trade) reach the subtitles through the
  kit's `shown` and `shown_words`, wrapped for this run as transport did for NO2 (the kit's `shown` replaces without word
  boundaries and ignores case, so "H S" would have matched "with s…"; the wrap replaces these pairs on whole words only, then
  hands the address to the kit). The APPROVED check compares the written forms with the approval file.
- Claims hold the wordings to the records: "more than five times" (5.54), "most" (66.7%), "differ by billions" (2025's
  scored figures and counts), "more than seven times" (7.41), "fell sharply" (−48%), "eightfold", the net loss, the WTO's
  words, the page's "From rubber, to oil, to factories, to a mix", the three largest groups each way, "mainly coal … and
  gas", "mainly oil … most of that oil … refined", China the largest partner both ways, "hardly moved" (24.0 to 25.33),
  "about" (the yearly ranks differ within each window), "more than two hundred", Japan and China the largest partners,
  China the largest of the stable group, the three limits of the network records, "Mostly more nickel" (TR-4a Volume-led,
  share ≥ two-thirds), coal, coke and sulphur among the inputs, every year above the ore's value, the mark = the
  ministry's example of selling prices "before any cost is paid", "far faster" (≥ 3 times), 3.6 above and 3.1 below the
  mark, the battery share rising every year, "more than tripled" (3 < 3.28 < 4), the provinces, the dormitories and the
  nickel-plant limits (the page and the plan), "many more quarters" (40 ≥ 2 × 10), the duty higher on crude, TR-3a's
  outcome, Malaysia's fall and lead, "most of its palm oil refined" (84%), TR-2b's and TR-2a's outcomes, the amount bought
  grew, rice back "about where they had been" (within 20%: +10.9%), "more than a hundred" claims, the five groups in the
  page's order, the counts that matches name (11 different ones), the glosses (the word list's hilirisasi, smelter, nickel
  pig iron, MHP, crude palm oil, biodiesel, PageRank).
- Word guards: no "film"; no first person; no politician, party, ticket, outlet or company name (decision 2); no written
  form where the voice needs the spoken one; none of the plan's forbidden words; "mostly" only in "Mostly more nickel";
  none of the review's retired short answers ("paid off: yes", "not in 2025", "passing Malaysia"); "you" only in hook.10.
- Teasers: hook.7 (and hook.7s) → history.6 (tries), hook.8 → ore.4 (nickel), hook.9 → said.4 (debate), hook.10 → close.6
  (promise).
- **HOLDS** (transport's rule, set now): 0.5 s after every line with no hold of its own (59 of the 76 recorded lines, 57 in
  the timeline), so with the 0.5 s gap about 1 s of rest before each change of picture; 0.8 s after the nine In-short lines,
  the two short In-short forms and hook.10; 0.6 s after hook.4; 3.0 s after close.7; hook.1 to hook.3 run on (typed into the
  search box). A short form rests as the line it replaces. Pace: lead 2.8, tail 1.2, gap 0.5. `s.length(882, 892)`.
- `vk story trade`: **0 errors, 1 warning** (ore.2's "January": a dated fact, "Since January 2020", right as it is).
  72 lines, 1,906 words (the approved 1,892 with the letters of B P S, H S, M H P and "page rank" said apart), 10,609
  characters in the timeline; estimate 14:22 (862.1 s), 14:30 with the opening. Spares: 4 lines, 510 characters; recorded
  in all 76 lines, **11,119 characters** (the approved 11,086 written characters plus 33 for the spoken forms).
- Checked separately (scratchpad `trade-a/verify_words.py`): narration.json's 76 texts, the spoken forms put back by plain
  string pairs, equal the approved 72 and the 4 short forms; the ids are the approved ones; no invisible marks left.
- `python3 video/cases/rules_check.py trade`: 0 errors, 1 warning (no Made line in a build yet: there is no build in stage A;
  `visuals.py` returns it).

### 5. The voice

- `vk voice trade --plan`: "to record: 76 of 76 lines, 11,119 characters (about 11,119 credits)", voice Patrick
  (zs057lc0shdaAFXkm2Fm), eleven_v3, stability 0.5, similarity 0.8; the credit left is not readable with this key. Under the
  brief's 11,500, so recorded.
- `vk voice trade`: all 76 lines recorded once (the 72 of the timeline and the 4 short forms), **11,119 characters**;
  timings.json 76 of 76. vk re-ran story (one ERROR: the length, below). Log: scratchpad `trade-a/voice-run.log`.
- **The takes, checked** (scratchpad `trade-a/check_takes.py`, the transport builder's script adapted: faster-whisper small,
  two CPU threads, int8, one process at nice 15, offline (HF_HUB_OFFLINE=1), audio decoded by ffmpeg to a 16 kHz array; the
  line and the transcript compared after a normaliser that joins the spoken letters, "$" and digits; doubtful words again
  with `check_words_multi.py`, small, medium and base with word times, the whole take and a clip; the ends with `ends.py`,
  the level of the last 300 ms). The laptop was loaded (another session's render, the transport model run): the first pass
  took 45 minutes.
  - Words: every take's alignment words are its line's words; no word untimed; no take's alignment runs past its file's end
    (the GDP own.3 signature); every pause of 0.5 s or more falls at punctuation (72 of them; the longest 1.09 s, today.1
    after "now?"). The transcript differences on the first pass are spellings of the same sounds ("hilarisasi",
    "hiliirisasi", "Hillary sasi" for hilirisasi; "retan"/"ratan" for rattan; ton, sulfur, labor, blocks, scoreable,
    "faro nickel" for ferronickel, prophets, foregone; "$283 billion"; "200" and "100" for "two hundred" and "a hundred";
    "ORS" for "ore's"; "2023-2025" for "2023 to 2025", the medium model hearing "to" both times in ore.4).
  - **Three takes recorded again** (moved aside to `voice/aside-2026-12-01-first-takes/`, md5-checked, with a README; then
    `vk voice trade --only hook.3,history.5,net.6`, plan "3 of 76 lines, 384 characters"):
    - hook.3, **cut off inside its last word**: the last 190 ms of "before?" stayed 4 to 9 dB under the take's loudest and
      the file stopped there (the opening's other questions end 26 to 46 dB under it). The retake decays to 53 dB under it;
      small, medium and base all hear "before?".
    - history.5, "to build **a** plywood industry": three of four readings heard "the" (small on the whole take, p 0.82;
      medium, p 0.49 and 0.41); the kit's alignment gave "a" 40 ms. The retake: all six readings hear "a" (p 0.90 to 1.00).
    - net.6, "as the nickel **mined** did": all four readings heard "mine" or "mind". The retake is heard the same way by
      small (0.69) and medium (0.48), and as "mined" by base (0.61, 0.58). Kept as recorded once more (the brief's rule): in
      "mined did" the two d's run together, so a third take is unlikely to sound different. In net.5 the same phrase is
      heard as "mined" (medium, p 0.94). **To hear by ear.**
  - Doubtful, kept (the medium model hears the line), **to hear by ear**:
    - today.1 and today.1s, "B P S": small heard "VPS" (p 0.90, 0.79); medium hears "BPS" (p 0.97, 0.95).
    - gain.4, "It counted about": small heard "countered" (0.76, 0.82); medium on the whole take "counted" (0.94), on a clip
      "countered" (0.67).
    - bought.5 and bought.5s, "prices move the oil bill": on the whole take small and medium heard "moved" (0.64 to 0.83), on
      a clip "move" (0.77 to 0.96): "move the" and "moved the" are nearly the same sounds.
    - **hilirisasi**: the small model spells it five ways across hook.4, hook.5, hook.10, ore.1, said.1, close.3 and close.4,
      so the voice's reading varies; whether it sounds "as in Indonesian" (hee-lee-ree-SAH-see, as the approval asks) can
      only be judged by ear. A respelling for the voice would change the narration's text, which the approval fixes.
  - **ore.6: the kit's word times run ahead of the voice at the line's end.** Its alignment ends 0.61 s before the file's end
    (every other take: 0.03 to 0.05 s); small and medium hear "from shipping more nickel." about 0.4 to 0.5 s later than the
    kit's times ("nickel." at 7.52 to 7.80 s against 6.86 to 7.36 s). The words are right; the subtitle highlight would run
    about half a second ahead over the line's last words. `vk sync` checks starts and returns after pauses, not this end; the
    kit's remedy for a drifting line is a new take (`vk voice trade --only ore.6`, 110 characters). Left for the main
    session to decide, as it is not a word fault.
  - Ends: ten takes end within 15 dB of their loudest on a final consonant (palm.3 and palm.5 on "fell.", -13.8 and -11.1
    dB; graph.4, bought.4, net.5, said.7, palm.2, history.2, history.8s, hook.7s), none on a held vowel like hook.3's first
    take; worth a listen in B3. Silent tails over 0.1 s (the hub's lesson dakwah-lens#8: `vk audit` may flag the last word's
    highlight): history.1 0.32 s, today.2 0.19, bought.1 0.18, today.1s 0.18, hook.5 0.11: trim in B3 if the audit flags
    them (cut the mp3, keep its json, run `vk voice` again, 0 characters).
- **Characters recorded: 11,503** (11,119 + 384).
- After the retakes: `vk voice trade --plan` "0 of 76 lines, 0 characters"; timings.json 76 of 76, every line's recorded words
  its text; narration.json's 76 texts equal the approval (`verify_words.py`, 0 differences); `rules_check.py trade` 0 errors.

### 6. The length (voice-timed, every line on its recorded take, the three retakes in place)

`vk story trade`: **931.6 s (15:31.6); 939.6 s, 15:39.6, with the 8 s opening**. Over the 15:00 cap, so `vk story` reports
one ERROR ("over the limit of 14:52": the limit is set without the opening) until enough is cut; 1 warning (ore.2's month).

- Made of: takes 811.5 s, gaps 36.0 s (72 × 0.5), chapter leads 30.8 s (11 × 2.8), tails 13.2 s (11 × 1.2), holds 40.1 s.
  Chapters: the question 84.2 s, history 99.4, today 83.3, graph 88.9, ore 83.0, net 110.3, gain 73.4, palm 63.3, bought
  77.3, said 76.1, close 92.2.
- The voice read this script more slowly than transport's: 13.1 characters a second (transport 13.8): numbers and years
  are long when spoken ("three point nine", "twenty twenty-three"). The slowest takes are the number-dense ones: net.4
  (8.3 characters a second), history.3, ore.4, palm.3, close.5, bought.2.
- **With the cuts, the short forms swapped in** (scratch copies of the script with `CUTS` set, `trade-a/cuts.sh`;
  voice-timed; nothing recorded again):

  | Cuts made | Timeline | With the 8 s opening |
  | --- | ---: | ---: |
  | none (as recorded) | 931.6 s | **15:39.6** |
  | CUT 7 | 914.9 s | **15:22.9** |
  | CUT 7 and 8 | 900.1 s | **15:08.1** |
  | CUT 7, 8 and 9 | 895.1 s | **15:03.1** |

- **No cut among CUT 7 to 9 brings the video under 14:50, nor under the 15:00 cap.** With all three it is 15:03.1: 3.1 s
  over the cap and 13.1 s over the director's 14:50. Something else has to give, and that is for the main session and the
  owner. Measured on scratch copies (no words changed; `trade-a/options.sh`):

  | Cuts | Chapter lead | Chapter tail | With the opening |
  | --- | ---: | ---: | ---: |
  | 7, 8, 9 | 1.8 s | 1.2 s | 14:52.1 |
  | 7, 8, 9 | 1.6 s | 1.2 s | **14:49.9** |
  | 7, 8, 9 | 1.4 s | 1.2 s | **14:47.7** |
  | 7, 8 | 1.4 s | 1.2 s | 14:52.7 |
  | 7, 8 | 1.4 s | 0.8 s | **14:48.3** |
  | 7, 8 | 1.2 s | 0.8 s | **14:46.1** |
  | 7 | 1.4 s | 0.8 s | 15:03.1 |

  The 2.8 s lead is room for each chapter's picture to come up (these videos have no chapter title cards; GDP's notes:
  the pilot used 1.4 s without one). By arithmetic, not tried: the takes sped up 2% (ffmpeg atempo, pitch kept, word
  times divided, nothing recorded: the hub's lesson dakwah-lens#12) take 15.2 s off with CUT 7 to 9 (about 14:47.9); 3%
  with CUT 7 and 8 takes 22.8 s off (about 14:45.3). The holds (the 0.5 s rests of the owner's 1-second rule) are not
  touched in any of these.
- **To make the cuts:** set `CUTS = {7}`, `{7, 8}` or `{7, 8, 9}` in script.py (in order only) and run `vk story trade`:
  the timeline takes the short forms, the APPROVED check still passes, `vk voice trade --plan` says 0 characters.

## Scratch tools (session scratchpad, may vanish)

`trade-a/`: keys.py, approved.py (the approval's counts), verify_words.py, check_takes.py, check_words_multi.py,
check_words.py, ends.py, tail_look.py, analyze.py, length.py, cuts.sh, options.sh; logs voice-run.log, takes.log,
words.log, retakes.log; takes-report.json, retakes-report.json; the old video's manifests (old-manifest.tsv,
moved-manifest.tsv).

## What is left: stage B

- The main session and the owner: which cuts, and what else gives (section 6); the takes to hear (section 5); ore.6.
- Then the pictures from DIRECTION.md section 3 (`scenes.js`, `cues.py`, `film.css` are still the kit's template), the
  rest of `visuals.py`, `vk score` before `vk sound` (no score yet), and the checks as GDP and transport ran them.
- Stage B notes for the pictures: today.3's 44 containers split 16, 15, 13 (not the direction's 15, 15, 14; section 3);
  the network chapter is not a map (DIRECTION.md asks that `rules_check.py` be told so in the way the kit allows).
- For the commit (the main session's): `voice/` (every take, as GDP and transport never commit theirs) and
  `before-remake-2026-12-01/` (138 MB: the old assets/voice.wav 78 MB, score.m4a, voice-preview.m4a, the old voice/ takes;
  its out/ is ignored) are untracked and not covered by any ignore rule but `out/`; GDP's set-aside folder is not in git
  either.

## The length, decided by the owner (1 December 2026, evening)

- Timed on the recording (`vk story`, without the 8 s opening; limit then 14:52): 15:31 as recorded; CUT 7 15:14;
  CUT 7 and 8 15:00; CUT 7, 8 and 9 14:55. So even all three approved cuts left the video at 15:03 with the opening.
- The owner's rule is not to squeeze pauses, so a Fable director proposed a further cut of recorded lines
  (`remake/CUT-10-PROPOSAL.md`: ore.7, close.1, close.2, 14:35 with the opening; alternatives with said.5).
- **The owner chose "Allow past the cap":** CUT 7, 8 and 9 only, plus whatever pauses the pictures add. CUT 10 is not
  taken. `script.py`: `CUTS = {7, 8, 9}`; `s.length(900, 922)` (15:08 and 15:30 with the opening), the same in
  `video.json`. `vk story trade`: 70 lines, 1,824 words, 10,139 characters, 14:55 (voice), 0 errors, 1 warning (ore.2's
  "January", a dated fact).

## Stage B1: the shared pieces and chapters 1 to 4 (2 December 2026)

Brief: `remake/BUILD-BRIEF-B1.md`. Pictures only: no commit, no render, no voice or music, no `vk clean`, `vk audit`,
`vk scan`, `vk score` or `vk sound`; every Chrome job through `video/tools/one-browser.sh`. The words of
`APPROVED-2026-12-01.md` are unchanged. Stopped after chapter 4 for the main session's style check.

### Files

- `make_figures.py`, new section 4b (after `n3_left_out`), all read from the records: `net_nodes`, `net_pairs`,
  `net_slot_colour` (the groups' colours by window, sand only where its slot is free), `partners_in_w0/w1`, `n3_dests`
  (the hundred pulses by largest remainder), `n3_stage2`, `lane_x_by_year`, `lane_keys`, `wdi_containers` (the leaving
  deck's hundred in 1962, at fuel's peak, in the crash's year read from the era fact, at manufactures' peak and in the
  last year), `wdi_years`, `tags_h9` (hook.9: the 21 exact scored nickel figures, 16 of them matching a BPS count; no
  floors, ranges or ratios). `figures.json`: 331 figures; none of stage A's 319 changed.
- `visuals.py`: `asof`, `geo` (every economy's place from the World Bank's country list; Taiwan's from the region's
  outline), `laneEnds` (China, ASEAN as the mean of its nine, Japan, the US, the EU at Brussels, Korea), `home`.
- `scenes.js.head` (the shared pieces), `scenes.body1.js` to `scenes.body4.js` (chapters 1 to 4), `film.css`
  (transport's rules as they are, then this video's), `cues.py` (45 cues for chapters 1 to 4; not heard: no score yet).
  `scenes.js` and `film/` are generated by `vk build`.
- Contact sheets: `qa/sheets/b1-01.jpg` to `b1-20.jpg` (77 stills, four to a sheet, in story order). `qa/stills` deleted.

### How the drawn world works (for the next builder)

- The kit draws its worlds (studio, space). This video adds its own three.js objects through one hook,
  `THREE.Scene.prototype.onBeforeRender`, installed from the head (`import("three")`): it knows the studio by its floor
  (a 200 x 200 plane) and the space world by its sphere (360 segments), builds the quay or the globe layer once, then
  each frame updates them from plain objects the timeline tweens (`QS` the quay, `DK` the decks, `GS` the globe layer,
  `NS` the network) and calls `this.updateMatrixWorld(true)`. The kit's files are not changed. A wrap of
  `MeshStandardMaterial.prototype.setValues` makes the kit's `rkCoral` (red, never shown here) warm white for its bars.
- Places on the quay are constants in the head: `QT`, `SHX`/`SHZ`, `slotW()` (slot s of a deck), `MAST`, `CLK`/`CLKF`
  (the clock tower and its face's height), `FUELP`/`FUELS` (today.4), `HEAP`, `SMELT`, `FURN`, `STILL`, `TANKS`, ...
  The cranes park toward the sterns from hook.7s (`CPARK`), off the decks for the views from above.
- The network stands in the studio at `NETY` = 30 over the quay. The hand-over from the Earth keeps the view: studio
  az = camLon + 90, el = camLat, dist = camDist, the same fov (so graph.1's lights rise off the globe, and the studio takes
  over with nothing jumping).
- Names on the network (body4): `camN` records each camera move as `camU` makes it; `camAt(t)` replays them as GSAP does;
  `proj()` is the kit's studio camera (place from az, el and dist round the target, fov 30, shiftX/Y in frames);
  `layNames()`, after the chapter's last move, gives each name the first of twelve places round its point that stays
  clear, through its time on screen, of names already placed, of the plates that stand where they are put (rank, held
  ranks, the gap) and of the words on the frame; a name shown over several shots glides by tweening its anchor's dx/dy.
  `fitCam()` frames graph.4's partners in the right of the frame. Move these to the head if B2 needs them.
- The mast's five lamps are `QS.lamps[i]` (`lit`, `warm`, `point`, `frost`): a glass lens in its housing with a soft rim,
  a faint warm grey glow while unlit, teal only at its answer. The frosted ring for "ore count uncertain" is built
  (`frost`) and not yet used.
- B2 must remove the placeholder at the end of body4: `studioOff(at("ore.1", 1.6), 0.6)`.

### Departures from DIRECTION.md section 3, and why

- hook.3: the older ships pass on the water in front of the berths, not behind the quay (behind, the cranes and the
  yard hide them from the low camera).
- hook.6: the gates count without digits on screen (the two bars carry the numbers).
- hook.7s, history.8s: no rattan shed and no second barrier: CUT 7 took rattan out of the words.
- hook.9: the tags are the 21 exact scored figures; 16 clips close (the ones that match a BPS count).
- hook.10: the tag that drops into the search box is drawn on the page (2D), so it can enter the box.
- The mast stands left of the middle, a little back (the tags of hook.9 hang in front of it; today.4's pieces clear it).
- The clock tower is slim and stands on the quay's edge at the leaving berth (-7.2, -0.36), with its face 2.6 over the
  quay: higher and further back, the history's views from above never had its year in frame.
- today.1s is seen from the water, both ships across the frame, so the gates, the plaque and the tower read together.
- The HS chapter shows on each gate's plate; what an HS chapter is is shown on screen only (CUT 9 took the spoken gloss).
- today.2: the sixteen fuel containers open as 11 on coal and 5 on oil drums (`fuel_x_rest_pct`, the part that is not
  oil or gas). today.3: 16, 15 and 13 (stage A's largest remainder), not 15, 15, 14.
- today.4: the blocks meet on the open apron east of the arriving berth, not between the berths: there the mast and the
  parked cranes filled every view. The pieces are drawn at 0.85 of their first size; their sizes are illustrative.
- today.5: the lanes follow sea routes through waypoints (their paths are illustrative; their widths are the data). The
  lanes of what is bought are drawn for 2025 only: BPS's imports by origin are not in the records back to 2002, so the
  lane to China thickens on the sold side only. The two small decks stand over India and Myanmar, clear of the lanes.
- In-short kickers are a neutral light, not amber (amber is a lamp's "no" here); tag kickers are neutral, not teal.
- graph.1: names are Indonesia and China (the line names them) and, quieter, the three highest-ranked others of 2024.
- graph.2: the ten highest-ranked of each year are named, quietly, as the years run; the rays point in seeded directions
  (the record holds how many buyers, not who).
- graph.4: the camera holds Indonesia's partners in the right of the frame instead of sitting inside the violet shell;
  the economies that change group (Russia, Egypt, Brazil, ...) change colour without names; the third of "the group's
  three largest", South Korea, is named from "China,".
- graph.5: the quay in miniature inside Indonesia's light is a lit silhouette, not the 3D quay.
- The year counter sits low on the left; the credit runs through the chapter.

### Checks (real output)

- `video/tools/vkx.sh build trade`: `[trade] film/: 895.1 s (voice), 70 lines, 331 figures, theme midnight, data.js 58 KB, with 3D`
- `node --check video/cases/trade/scenes.js`: passes.
- `python3 video/cases/rules_check.py trade`: `== trade: 0 errors, 1 warnings`, the warning `map or globe used in
  chapters graph, today: confirm each is about a place; otherwise an animation that acts out the line`. Both are about
  place: today.5's lanes to the partners, and graph.1's lights rising from their places on the Earth. The network itself
  is drawn in the studio world, so the check does not read it as a map, and it is not one (its tag says "placed by who
  trades with whom, not by the map"). Nothing was renamed to slip past the check: the Earth's camera helper is
  `space()`, which the check reads.
- Stills: `video/tools/one-browser.sh video/tools/vkx.sh stills trade` with 77 pairs (every line of chapters 1 to 4 at
  its middle and 0.2 s before its end, plus 19 moments in between): `77 stills and 20 contact sheets`. The page's one
  console error is a 404 for `assets/sound.wav`, which B1 does not make. No script errors.
- `pgrep -fl -- --headless` afterwards: none of this session's (the Chrome on port 9333 and a HyperFrames render under
  `~/.dakwah/evk-home` belong to other sessions). Disk: 6.7 GB free at the end.

### Seen on the sheets, left for the panel

- today.4: the warehouse's lit door, far behind, can read as a pale container beside the blue block.
- graph.2: the flight through the middle is dense (many bright points close to the camera).
- hook.9: the mast's lamps stand large at the left, behind the tags.
- history.1: crane L's floodlight still glows at the top right (softer since steel was made less shiny: roughness 0.6,
  metalness 0.4, and the crane lamp from 30 to 14).

### Gotchas met

- three.js updates world matrices before `onBeforeRender`: what the hook moves draws at the last frame's place unless
  the hook calls `updateMatrixWorld(true)`.
- Instanced ribbons seen from behind were culled: their material is `DoubleSide`.
- `group.add(x).position.set(...)` moves the group (`add` returns the parent): place the child, then add it.
- zsh does not split `$PAIRS` into words: `${=PAIRS}`.
- `tag()` throws on a kicker over 40 characters.
- A shiny steel with bloom glared on the cranes and the floodlight poles at night.

### Scratch tools (session scratchpad `trade-b1/`, may vanish)

`pairs.py` (the stills' name=time pairs), `sheets.py` (the contact sheets; Anaconda's Python has Pillow, the system's
does not), `clockfit.py` and `fuelcam.py` (where the clock face and today.4's pieces land for each camera), `headcheck.js`;
logs `stills-*.log`; the files as they were before B1 (`make_figures.before-b1.py`, `figures.before-b1.json`,
`film.template.css`) and before the last fixes (`scenes.js.head.before-fix2`, body2 to body4, `film.css`).

### What is left: stage B2

Chapters 5 to 10 and the close; `vk score` before `vk sound`; then the checks as GDP and transport ran them.

## Stage B1 fixes (2 December 2026, from `remake/STYLE-CHECK-B1.md`)

The main session's style check of the 20 b1 sheets listed 12 must-fix and 11 should-fix items. Same brief and limits as B1
(no commit, no render, no voice, Chrome only through `one-browser.sh`); chapters 5 to 11 not started; the B2 placeholder at
the end of body4 (`studioOff(at("ore.1", 1.6), 0.6)`) left as it is. The b1 sheets are kept for comparison; the new ones are
`qa/sheets/b1fix-01.jpg` to `b1fix-23.jpg` (90 stills, story order).

### What changed, by item

1. **Search box:** `film.css` sets `.sask { --acc }` (the heading's line and the caret), the heading, the lit row and the
   bar's ring to a neutral warm grey; the magnifier lenses are warm grey (`LENS("#d8d0c2")` in the head).
2. **Glare and the mark:**
   - The cranes' lamps burn only while a crane works; parked, they are out.
   - The floodlights' pools stand 1.5 units off their poles, toward the water. A light against a pole had blown the pole and
     the lamp into flares.
   - One floodlight pole moved out of the still's picture; another clear of hook.8's view.
   - The bloom is ours per world: `UnrealBloomPass.prototype.render` is wrapped from the head and reads `BLOOM.studio` or
     `BLOOM.space`, which the drawing sets each frame. The quay is at 0.7 of the kit's strength, the network at 0.34 with a
     threshold of 0.97, and the Earth at 0.62 coming down to the network's at graph.1's hand-over. The pass is known by its
     own settings (0.32/0.95 the studio's, 0.42/0.9 the space world's); other worlds keep the kit's. The kit's files are not
     changed.
   - The deck views of history.1 to 4 moved left, so the mast's lamps leave the top right.
   - The brand mark's halo is deeper.
3. **hook.9:** the wire of 21 tags now hangs at the quay's far west end (`TAGW`), seen level and close. Every figure (23 px)
   and every teal clip reads. The mast is out of the shot.
4. **Groups:**
   - The shells are gone. A group reads from its members' colours (more saturated) and a soft glow of the group's colour
     round each member. The glow's size is capped by its distance, at most about 70 px.
   - graph.1's moment shows only Indonesia's 2022–2024 group: its members' points and glows turn violet.
   - The camera is never inside anything.
5. **graph.4:**
   - Indonesia's threads to its partners are as wide as their shares of its trade (0.0021 units a percent), lit above the
     rest; the other threads are dimmed further.
   - The camera looks from above Indonesia's fan of partners. In the page's layout they all lie on one side of it, with
     Japan and China close together; from above, Japan's thread runs down to the right and China's down to the left.
   - Each of those two threads carries its share on it: 18.5% and 5.9% in 2000–2002, turning to 7.3% and 25.5% as the
     widths change.
6. **graph.5:**
   - The hundred pulses leave one at a time, every 0.096 s, the destinations interleaved in proportion. Each travels at one
     even pace as a warm white dot (`[1.0, 0.86, 0.62]`), smaller and apart, under a low bloom.
   - 72 go down the thread to China. Taiwan, India, Japan, Vietnam, Korea, Malaysia, Thailand and the US each get theirs.
   - The 4 with no thread from Indonesia (Turkey, the UK, Italy, Norway) leave as a short fan to the right of Indonesia,
     named "other buyers".
   - Indonesia's other threads dim under the stream.
   - The gap plate stands right of the dark gap between the warm stream sinking into China and the rings leaving it, with a
     neutral leader to the gap's middle. The camera turns to where that gap lies clear.
7. **The network's middle:**
   - The bloom is low (item 2), the points' cores and halos are dimmer and the threads about 0.68 of their old light.
   - graph.1's camera comes closer (`fitCam` on the nearest 72% of the points, right of the words).
   - The quiet names of graph.2 sit on the plates' dark soft backing.
8. **today.5:** the bought lanes are a deeper, less bright blue (`[0.1, 0.32, 1.0]`); bright blue was pushed toward white.
   The two small decks moved off land, over the open Philippine Sea (`DECKLL = [134, 17]`), at 0.62 of their size.
9. **today.4:**
   - The camera is close (dist 6.6 to 6.3), from the south-west.
   - The blocks meet just over the pieces (`QT + 0.75`), so they stay in frame.
   - The coal heap is a rough cone with 70 lumps in a less rough material, so the lumps catch the light.
   - The two pumps (a cabinet, a lit display, a hose) stand on the refined tank's side toward the camera and are named
     "petrol" and "diesel" as the voice says them.
   - The warehouse door is hidden in this shot (`QS.wdoor`), and a soft light falls on the pieces.
10. **today.6:**
    - Two lit paths on the water, made as a shader with light running along them, replace the two strips. Warm white runs
      out from the leaving ship's side to a far point named "China" once; blue runs back from it to the arriving ship.
    - The camera is nearly straight above, so the parked cranes stand beside the decks, not over them.
11. **History shares:**
    - An open container's walls fold to a low tray, its tray takes its cargo's own tone, and its cargo shows at 1.12 size, so
      the blocks differ without their labels.
    - The share labels stand beside their blocks, not on them: on the hull's side for a block on the water side, over the
      quay's edge for one on the quay side (`labBeside` in body2).
    - The 0.3% crate is a real small crate on the quay behind the rubber block, with its label over it.
12. **Price tag:**
    - The drum is full size and carries a paper price tag on a stick, a 3D object whose length is in proportion to the
      price. It is 0.135 long at US$1.70 and swells to 1.0 at US$12.60: sevenfold, in front of the camera (`QS.ptag`).
    - In 1986 it shrinks by the same rule, US$25 to US$13, with the 1986 words. The words stand beside the tag.
13. **Older ships:** dark hulls that take a little light, a pale rail, portholes and a few warm lights, and a dim rim light from
    the water's side.
14. **hook.5:**
    - Each chain is seen from the south: ore on the belt at the left, the furnace, ingots at the right. Then the drum on its
      stand pours a dark stream into a funnel on the still, with bottles at the right.
    - The pole is gone from the picture and the drum no longer lies on its side.
15. **hook.8:**
    - Close on the barrier, the bar, the heap of ore and the tag at its foot.
    - On "after paying for imports" the camera goes along the quay to the smelter's own jetty, a short pier between the
      sterns (`JETTY`), where the barge ties up beside it. The mast's lamps are out of the frame.
16. **history.6:**
    - The plaque is the World Bank plaque's size on screen and stands on the quay left of the trays.
    - The eight presses (each with two columns, a beam, a platen and a stack of veneer) stand as a block of two rows of four,
      east of the log ramp, so the ramp's logs no longer hide them. The camera holds them as they appear.
17. **hook.10:** the tag drops into the box on "check" and stays there to the end of the line.
18. **As-of line:** `visuals.py` reads its first year as the earliest the video shows (`wdi_first_year`, 1962) and its last month
    from the study. The screen says "Made December 2026 · data 1962 to September 2026".
19. **Containers:**
    - Each container has corrugated sides (eleven ribs a side), corner posts, doors with locking bars at one end and a ribbed
      roof, and its own shade within ±6%.
    - From above they read as containers. From the low hook angles they are 10 to 15 px each and still read mostly as rows.
20. **history.1:** on "Yes," the clock tower's year flicks through 1982, 2000 and 2025 and back to 1962, 0.3 s each.
21. **history.8s:**
    - The four bands are drawn apart (`DK.L.gap`), each its own cargo, and all four names are in view at the end.
    - The camera is set so the log ramp's barrier stands in the background, top left.
22. **today.1s:** the HS chapter gloss stands over the open water between the ships.
23. **graph.6:** the stream on the thread to China is a line of larger warm dots (`streamS` 0.055) over a warm thread
    (`streamW`), visible at the resting picture's distance. The camera turns to where the line from Indonesia down into
    China lies clear.

### Checks (real output)

- `video/tools/vkx.sh build trade` → `[trade] film/: 895.1 s (voice), 70 lines, 331 figures, theme midnight, data.js 58 KB, with 3D`
- `node --check video/cases/trade/scenes.js` → passes.
- `python3 video/cases/rules_check.py trade` → `== trade: 0 errors, 1 warnings`, the warning `map or globe used in chapters graph,
  today` (as in B1: today.5's lanes and graph.1's lights rising from their places on the Earth).
- Stacked zero-length sets: a scan of every `tl.set(target, {…}, time)` in the head and bodies for one property set twice at
  one literal time: 0 found.
- Stills through `one-browser.sh`, 90 pairs (every line of chapters 1–4 at its middle and 0.2 s before its end, and 32 moments
  the style check names) → `90 stills and 23 contact sheets`. The only console error is the 404 for `assets/sound.wav` (no
  sound in this stage). No script errors.
- `qa/stills` deleted; headless Chrome left: only another session's, on port 9333. Disk 6.4 GB free at the end.

### Left open

- Item 7: right after graph.1's hand-over (254 s) the middle of the network is still a bright cluster. By graph.1's end
  and through graph.2 its points read apart.
- Item 19: from the low hook angles the containers are 10 to 15 px each; the ribs and doors show only from above.
- Item 6: the gap plate now stands right of the gap with a leader, but next to the name "Netherlands" in a crowded part of
  the picture.
- Item 2: no flare stays behind the mark, but in history.1 to 4 a crane's frame still passes behind it (the deeper halo
  keeps it readable). In hook.9 the floodlight poles at both ends of the wire are lit bright (poles, not flares).
- hook.8: the barge's house glows as a lit block (its blue lights).

### Gotchas met

- three.js's tone mapping pushes a bright saturated blue toward white: a lane meant to read blue must be a deeper, less bright
  blue.
- A point light placed at its pole's lamp lights the pole and the lamp's housing into a flare: put it off the pole.
- The kit's billboards had no limit on screen size near the camera; a uniform `uMaxS` (world size per unit of depth) caps
  the member glows.
- A wrap of `UnrealBloomPass.prototype.render` loaded from `./vendor/jsm/postprocessing/UnrealBloomPass.js` is the same module
  the kit's post chain uses (relative to the page), so the wrap applies to the kit's passes.

### Scratch (session scratchpad `trade-b1/`, may vanish)

`before-b1fix/` (head, bodies, film.css, visuals.py, cues.py as they were before this round), `sheets2.py` (sheets with a
prefix), `fuelcam.py`, `clockfit.py`, logs `stills-fix*.log`, `stills-b1fix-final2.log`.

## Stage B2: three leftovers in chapters 1 to 4, then chapters 5 to 7 (2 December 2026)

Brief: `remake/BUILD-BRIEF-B2.md`; pictures: `remake/DIRECTION.md` section 3, chapters 5 to 7. Same limits as B1 (no commit, no
render, no voice, no `vk clean`/`audit`/`scan`/`score`/`sound`, Chrome only through `one-browser.sh`). Chapters 8 to 11 not
started. Sheets: `qa/sheets/b2-01.jpg` to `b2-13.jpg` (51 stills, story order); the b1 and b1fix sheets are kept.

### Files

- `scenes.js.head`: the nickel chapters' places and state (`NK`), their pieces (below) and their drawing each frame; the
  relief hook (`buildRelief`: the three provinces' outlines as ribbons laid on the relief's own heights, from `D.nickelProv`);
  `camR` (the relief camera); `LAMPP(i)` (the mast's lamps); leftover 1 (the rings).
- `scenes.body1.js` (hook.8's two cameras: leftover 3), `scenes.body4.js` (graph.4's plates: leftover 2; the B2 placeholder
  at its end removed, the dive now hands over to ore.1's camera with no cut).
- New: `scenes.body5.js` (ore), `scenes.body6.js` (net), `scenes.body7.js` (gain).
- `film.css` (the lamps' answer labels: `.y` teal, `.w` white, `.g` grey, `.fr` frosted; the question mark of light; the map's
  plaque and province names; the brackets' labels), `visuals.py` (`D.map`, `D.nickelProv`), `cues.py` (chapters 5 to 7).
- `figures.json` and `make_figures.py` unchanged: every number on screen in chapters 5 to 7 is read from them.

### The three leftovers

1. graph.5: hollow rings only for China's lithium-ion cells (Taiwan's and India's no longer drawn). The plate "trade records
   cannot follow…" stands clear of "Germany" and "Netherlands" (b2-02, 006).
2. graph.4: each thread's plate carries its name, "Japan 18.5%" / "China 5.9%" → "China 25.5%" / "Japan 7.3%"; the numbers
   step every 0.1 s over the same 1.8 s as the widths (b2-01, 002 and 003; b2-02, 004).
3. hook.8: two cameras frame the whole bar with its glass outline at "five times" (b2-01, 000 and 001).

### The pieces (all built from boxes in the head; the kit's files unchanged)

- The loader swings from the ship to the furnace (ore.2); the barrier of hook.8 drops across it (its sound: the kit has no
  clang, so a `thud`).
- The smelter's two lines east of the furnace: line 1 (grey pig-iron ingots, ferronickel and matte riding with their names, a
  stainless coil rolling off); line 2 (the pressure tank, drums of MHP paste in muted grey olive `0x7a7a62`; in gain.1 also
  bags of nickel sulphate, plates of nickel metal, trays of cells).
- ore.4/5: two glass columns (2017–2019 levels) and lit bars; the earnings bar stands where hook.8's stood, so the heap and
  the price tag of the glimpse are at its foot; the split into "78%: more nickel shipped" and "more value for each tonne".
- The barge's coal, coke, yellow sulphur and ore set down on the quay by the jetty (ore.7).
- The balance on the east apron (`BALC`): ore on the left pan, products and a pallet of inputs on the right; its tilt grows
  with the result (log scale); a year plate on its post (hidden until net.2 reads 2023).
- The scale behind it with small ore heaps at 1–4 times; the glass marker at 3.3 (`MARK`, sliding, then across the bars); the
  glass line at 1 (`ONE`); three lit bars in units of the ore's value; two glass brackets; the frosted ring; three smelter
  outlines at the bars' feet with a question mark of light; the ingot and scoop with price tags beside the industry
  ministry's plaque; the two small pairs (glass column, lit bar) beside the energy ministry's plaque.
- The hard-hat rack in the west yard (5 rows of 130 pegs; one hat per thousand workers; the rows below the first fill from
  the east end, so the last hats, the eight grey ones among them, stand toward the mast; the bottom row of empty pegs).
- The strongbox beside the mast (between the two parked cranes), its 40 slots (10 lit) and its lane out to sea west of the
  jetty; the leaving berth's customs gate reads a container's plate (gain.5).
- The relief map for ore.2 and gain.3 (the kit's Indonesia region): the three provinces outlined in warm white, named,
  nothing else marked; in gain.3 a soft warm light on them (`heat` 0.16) and the survey's plaque on the Banda Sea.

### The lamps (each lights only where the direction says; every lamp, white or teal, gets the same quiet tick)

ore.6 lamp 1 white, "mostly more nickel" (b2-05, 017) · net.1 lamp 2 flickers white (b2-06, 022) · net.7 lamp 2 teal inside
the frosted ring, "worth more than the ore: yes · 3.3 times every year: uncertain" (b2-09, 035) · end of gain.1 lamp 3 teal,
"batteries: yes" (b2-11, 040) · gain.4 lamp 4 teal, "jobs in the survey: yes" (b2-12, 045) · gain.5 lamp 5 stays dark,
"profits paid abroad: not tested" (b2-12, 046). No lamp answers "Did hilirisasi pay off?".

### How the cameras were placed (for the next builder)

The quay is crowded: each parked crane is a portal 2.6 wide from z −0.75 to −4.35 with diagonal bracing in its leg planes,
and from the south it stands in front of anything behind it. Cameras were tried first with a small projection script (the
studio camera's own maths, with the cranes, the mast, the clock tower and the poles as occluders) before any still:
- crane L (parked at x −4.35) is kept out of the ore.1, ore.2 and ore.4–6 lines of sight by looking from the south-west;
- crane R is driven to the quay's east end (x 16.6, `CREAST`) while ore.2's relief map is up, comes to the balance's right pan
  in net.2, drives back east with the pallet, and is set back at its parking place while gain.3's relief map is up;
- the warehouse's lit door is dark from ore.7 to gain.3 (it read as a blank card behind the balance); the clock tower's face
  is dark in chapters 5 and 6 and from gain.3 (no year read on it there).

### Departures from DIRECTION.md section 3, and why

- ore.2 / gain.3: the relief textures were not copied from the GDP pilot: its `idn-day.jpg` and `idn-elev.png` are
  byte-identical to the kit's Indonesia region, which this video already uses (md5 44921831…, 41769280…).
- ore.2: the barrier's "clang" is the kit's `thud` (no clang in `kit/engine/sfx`).
- ore.3: the MHP paste is a muted grey olive, not green (the coordinator: never a signal green).
- ore.5: the USGS plaque stands left of the pairs (on the right, a parked crane's leg stood in front of it); the credit for
  ore.5–6 sits bottom right so it does not cross the plaque.
- ore.7: the turn to the balance keeps the mast in the picture (net.1's flicker is seen in the same picture).
- net.2: "the clock tower reads 2023" is read on a plate on the balance's post (the clock tower is out of every picture of the
  balance). The crane arrives from the quay's east end (above).
- net.5: the three smelter outlines stand at the bars' feet, one under each year's bar, the question mark between the last two
  (in front of the plaque they hid it). The two small pairs use a glass column and a lit bar, like ore.4–5 (the kit's outline
  item read as broken dashes).
- net.7: the bars' and brackets' labels end as the rest begins; the rest shows the lamp's answer and the "not subtracted" note.
- gain.1: "MHP exported, 2025: 99.9% to China (BPS)" stands on line 2's drums as the line begins, not as they load.
- gain.3: the plaque is a label on the map (the relief world has no plaque item).
- gain.4: the camera travels the rack west to east as the hats drop; the fourth lamp lights with the camera at the mast (the
  rack is out of that picture).
- gain.5: the strongbox stands beside the mast, so its lamp, the box, the slots and the gate share one picture.

### Checks (real output)

- `video/tools/vkx.sh build trade` → `[trade] film/: 895.1 s (voice), 70 lines, 331 figures, theme midnight, data.js 155 KB,
  with 3D`; `node --check video/cases/trade/film/scenes.js` → passes.
- `python3 video/cases/rules_check.py trade` → `== trade: 0 errors, 1 warnings`; the warning `map or globe used in chapters
  gain, graph, ore, today`: today.5's lanes and graph.1's lights rising from the Earth (as in B1), and the relief map in ore.2
  and gain.3, the nickel provinces, where place is the point (DIRECTION.md: "only for the nickel provinces").
- Stacked zero-length sets: 72 `tl.set` calls in the head and bodies scanned (a time name counts as one time only within its own
  body, each body being its own block): 0 found.
- Stills through `one-browser.sh`: 51 pairs (every line of chapters 5–7 at its middle and 0.2 s before its end, the leftovers'
  moments, every lamp as it lights) → `51 stills and 13 contact sheets`; two re-shot after a last fix (ore.2's middle and
  end). The only console error is the 404 for `assets/sound.wav` (no sound in this stage). No script errors.
- After the sheets: ore.1's plaque was cut to the question only (the direction's "plaque of the question"); one still checked
  it. b2-02 (007) and b2-03 (008) still show it with the page's answer as a second line.
- `qa/stills` deleted. Headless Chrome left: none of this session's (port 9333 and the HyperFrames render are other sessions').

### Seen on the sheets, left for the panel

- ore.3: close by, the furnace's molten top is still a large bright disc (the glow is down to 0.3 there).
- net.2: through the crane's portal its legs and bracing frame the right pan; busy but nothing crosses the pan.
- net.5's end: the energy ministry's plaque is cut at the bottom right.
- gain.4–5: close to the mast, the lit lamps are large soft glows; gain.5's lane is a pale streak toward the camera.
- ore.1: the question's plaque reads at about 20 px.

### Gotchas met

- A label on a studio point is still placed (faintly) while another world is drawn: end studio labels before a relief or
  Earth segment and start new ones after it.
- `label3d` labels with `t1 = TOTAL` leak into every later chapter; end each with its chapter.
- A `Basic` colour is linear: a door "dimmed" to 0.15 still shows as mid tan after the sRGB step. Hide it instead.
- The relief's `heat` in glow mode on the Blue Marble's dark land turns pale quickly: 0.6 washed the provinces white; 0.16
  reads as lit.

### Scratch (session scratchpad `trade-b2/`, may vanish)

`cam.py` (projection and occlusion helper), `t*.py` (camera trials), `setscan.py` (the stacked-set scan), `pairs57.py`,
`before-b2/` and `before-fixA/` (sources before B2 and before its fix rounds), logs `stills-*.log`.

## Stage B2 fixes (2 December 2026, from `remake/STYLE-CHECK-B2.md`)

Same limits (no commit, render, voice, `vk clean`/`audit`/`scan`/`score`/`sound`; Chrome only through `one-browser.sh`, disk
above 5 GB before each job). Chapters 8 to 11 not started. Sheets: `qa/sheets/b2fix-01.jpg` to `b2fix-18.jpg` (69 stills,
story order; the b2 sheets kept). Files changed: `scenes.js.head`, `scenes.body5.js`, `scenes.body6.js`, `scenes.body7.js`,
`cues.py` (ore.7's unloading).

### What changed, by item

1. ore.1: "the step this study tests · ore into metal". The question plaque carries the question only, on two lines, stands
   off the wall turned to the camera, type about 29 px (b2fix-01, 000).
2. ore.2: stills of the map as the provinces are drawn, named, and as the camera leaves (b2fix-01/02, 002–004).
3. ore.3: the furnace's top in the nickel chapters is a small orange-white glow (`NK.fsm`: the molten disc shrunk and
   tinted amber, its sprite and light lower); the camera is held back so both lines fill the frame and the furnace is at the
   left edge (007–008).
4. ore.5: at the split the ore.4 foot labels and the glimpse's heap and tag go; the earnings pair (with its split) and the
   mined pair (with "3.8 times") stand apart; "counted as nickel mined, not the nickel in each shipment" is a backed label
   beside the mined pair (012–014).
5. ore.6: the rest is seen from the south: all five lamps on one clear mast, nothing crossing it; the split bar and the loaded
   ship in the picture (015–017).
6. ore.7: close on the barge from the water: the coal, coke, yellow sulphur and ore heaps are carried off it in an arc and set
   down on the quay, larger; then the turn to the balance (018–021).
7. The bars and the scale moved east of the balance (`NBX` 12.1–13.9, `SCALEP` 11.35), behind it: the beam crosses no bar and
   the post and year plate stand clear; behind the bars the warehouse's dark wall and the sky. net.2's cameras are low, the
   pans and beam against the sky. net.6 stays side on.
8. net.3: the marker is seen sliding up the scale to 3.3 with its label riding on it (029–030); one grey ingot and one scoop of
   ore on plinths with "price 3.3" and "price 1" under "nickel pig iron: 3.3 times the ore's price · before any cost" (031–033).
9. "3.3: the mark" stands beside the marker from net.4 through net.7 (034–046).
10. The 2023 bracket now stands on the left of its bar, from 3.9 down to 3.1, crossing the marker; both brackets the same glass
    and type (043).
11. gain.1: the leaving deck is lifted clear (048), refilled with a hundred plain closed containers, unlit, and 7, 10, 19, 24
    light warm white as one block (049–051). "MHP exported, 2025: 99.9% to China (BPS)" still at 047.
12. The lamps' halos are capped by the camera's distance (a halo's world size at most 0.085 × distance); the teal lens is a
    deeper teal so it shows its colour without whiting out. Cameras near the mast held back (gain.5 at 12.5).
13. gain.4: the rack's board lighter, two lamps on it; the camera close along it (hats about 40 px: dome and brim); the first
    row and "2014: 129,738" (056); the rows fill toward the camera's travel, "2025: 426,157" (057); three faint grey hats only
    (058); the empty bottom row of pegs fades into the dark at both ends, no end visible (059); lamp 4 lights with the rack's
    east part still in the picture and the mast behind (060–061).
14. gain.5: the strongbox in lighter steel, its rim lit (an edge outline and a small light), a board of forty slots, four rows
    of ten, beside it, 10 lit (064); the container's plate reads "HS chapter 75: nickel" (065).
15. Plaques: one `plaque(lines, x, z, t0, t1, d)` in chapters 5 and 6 sizes each plaque by the distance d of the camera that
    reads it (width 0.238 × d: about 480 px wide, two lines of about 29 px). USGS, the industry ministry and ESDM are now the
    same size in their own shots (012, 031, 037); ESDM is no longer cut.
16. net.2: "less imported inputs" rides on the load the crane lifts off the right pan and goes with it (025–027).
17. gain.6: the rest's slow circle comes a little closer (distance 25 → 22.5). Not enough for the hats to read as hats (see
    below).

### Checks (real output)

- `vkx.sh build trade` → `[trade] film/: 895.1 s (voice), 70 lines, 331 figures, theme midnight, data.js 155 KB, with 3D`;
  `node --check film/scenes.js` passes.
- `rules_check.py trade` → `== trade: 0 errors, 1 warnings` (map or globe in gain, graph, ore, today: as in B2).
- Stacked sets: `72 tl.set calls scanned; 0 stacked`.
- `cues.py`: 84 cues, every word found.
- Stills: 69 pairs → `69 stills and 18 contact sheets`; the only console error is the 404 for `assets/sound.wav`.
- `qa/stills` deleted; no headless Chrome of this session left. Disk 7.6 GB free.

### Left open

- gain.6 (item 17): at the rest's distance a hat is 6–8 px and the rack reads as lit rows, not hats. Coming close enough for
  the hats to read loses the lamps and the strongbox from the resting picture, so the rest stays wide.
- gain.5: from 12.5 the fourth lamp's lens is still a large cyan disc at the top of the frame (its halo small).
- ore.3: the furnace's glow is small, but its warm top is still seen at the left edge as a soft disc.
- gain.1: the unlit containers are mid grey, the lit ones warm white; 24 reads as two full rows and four more.

### Gotchas met

- A lamp's lens faces the water (+z): from the west (azimuth −60 or more) the housing hides it and a lit lamp reads dark.
- A label's anchor can be tweened on the timeline (`D3.anchors` last entry) to ride on a moving piece (the marker, the load).

## Stage B2b: eight leftovers in chapters 5 to 7, then chapters 8 to 11 (2 December 2026)

Brief: `remake/BUILD-BRIEF-B2B.md`. Same limits. Sheets: `qa/sheets/b2b-01..20.jpg` (79 stills: every line of chapters 8–11 at
its middle and 0.2 s before its end, the leftovers, the counts, the end card) and `b2b-reg-01..04.jpg` (16 stills of chapters
1–7 shot after the LAST code change: shared code was touched). b2b-01/02 (ore.5, net.2, gain.1) predate the last fixes to
ore.5/ore.6's labels and the leaving berth's crane; b2b-reg is current there.

### Files

New: `scenes.body8.js` (palm), `body9` (bought), `body10` (said), `body11` (close). Changed: `scenes.js.head`, `scenes.body5/6/7.js`,
`film.css`, `visuals.py` (`D.countries` from `film/geo/sea_countries.geo.json`, `D.endCredits`, `D.bpsNotice`), `cues.py` (111 cues),
`make_figures.py` + `figures.json` (331 → 336: `oil_bill_by_year`, `rice_by_year`, `claims_dates`, `tags_27`, `seki_src`).

### How it works (for the next builder)

- State of chapters 8–11: `PQ` (head, beside NK); `CTRYB` for the Earth's two countries. Places: `TWX/TWZ` (tank walls), `TOLLP`,
  `REFP`, `TLX0`.. (tiles), `TK*` (tankers), `BILLP`, `RICEX0`, `SH` (shed), `GTX/GTW/GBX` (gates, widths and bars from the counts).
- Shared code changed: the decks' containers move with their ship (`QS.shipL/R.x`), each ship's mooring lines show only at its
  berth, a crane's legs are a mesh of their own (`QS.crane.*.legs`), each floodlight pole has a switch (`PQ.poles`), the clock
  tower too (`QS.clk`). The rack moved 4.5 units east (`RACK`).
- Cranes: L is away (x 26) from the dive into ore.1 until palm.3's Earth view, where it parks; away again from said.3.
  R is at x 16.6 in ore–net, at 22 from gain.3. Crane R had carried a container since hook.2, which covered net.2's load: emptied.
- Gotcha: a `//` comment in a line that a script later extends swallows what follows (it emptied the close's decks once).
- Gotcha: GS (the Earth world) is left dimmed by graph.1: reset it before any later Earth view.

### Not done as the direction has it

- said.3: the tags are not moved to the gauge one by one; the gauge goes as the 27 come forward.
- said.5/said.6 cut: the clips do not turn at the end of said.5; each clip's count name stands under its tag from said.3.
- said.2: 123 tags hang on three runs of wire (41 each), not one; only the 27 show dates.
- close.6: no bar beside the dropping tag; the strip of twelve months is an ornament (no data); all partners' lanes show.
- close.5: no leaving ship in the frame; the drums roll along the quay toward it.

### After the sheets

- ore.5's USGS plaque now ends at ore.6's start (reg10 shows it peeking out behind a label in ore.6): changed after the last
  still, built and checked, not re-shot. Disk 4.4 to 5.5 GB through the stage, 5.4 at the end.

### Checks (real output)

`[trade] film/: 895.1 s (voice), 70 lines, 336 figures, theme midnight, data.js 205 KB, with 3D` · `node --check` passes ·
`rules_check.py trade` `0 errors, 1 warnings` (map or globe: close, gain, graph, ore, palm, today) · `121 tl.set calls scanned;
0 stacked` · `111 cues resolve` · the only console error is the 404 (no `sound.wav` yet).

## Stage B2b fixes (2 December 2026, from `remake/STYLE-CHECK-B2B.md`)

Sheets: `qa/sheets/b2bfix-01..21.jpg` (81 stills; chapter 10 every 2 s) and `b2bfix-reg-01..02.jpg` (8 moments of chapters 1 to 7
shot after the last code change, since the Earth's lanes are shared). Files: `scenes.js.head`, `body5/7/8/9/10/11`, `film.css`,
`visuals.py` (Black Marble credit removed), `cues.py` (115), `make_figures.py` + `figures.json` (336 → 338: `nickel_months`,
`tags_duo`).

- Chapter 10: the shed is timber (boards, floor, posts, beams, one lamp `shL` + an even fill `shF`), the tags manila (body, eyelet,
  string). State in `PQ`: `grp` (boards and bundles), `wire` (fold), `wup` (wire of all the claims drawn up and gone), `gauge`,
  `gz` (the blank tag), `jt` (said.3's clock: first three `JT0` apart, the rest `JTN`), `duo`, `big`/`turn` (said.5), `fill`.
  A tag that matches hangs in the slot; one with the record beside hangs beside the slot: no size is drawn for either. The clips
  are unlit (`Basic`), so neither colour can glow more than the other. The 2025 pair is found by the records (`tags_duo`).
- said.5's three: the first three matched tags with different counts, by date (`BIG3`); the one whose count is "chapter 75" stands
  at the narrow gate. Their words are `matched_holds`, 28 px.
- bought.2: the tankers lie in one line, the camera square to it: hulls 607 and 968 px on the still, 1.595 (55/35 = 1.571: 1.5%).
- close.6: `nickel_months` sums the chain's seven groups by month (checked against the record's years); the deck, the bars and the
  tag are drawn in front of the camera (`HUD` in buildSpace); China's lane alone, its corners rounded (a second lane mesh "china~").
- Black Marble: every Earth view keeps the far limb at cos >= 0.2 from the sun (night needs < 0.1); graph.1's wide view reaches
  past it only under the full dark veil. No frame shows the night side.
- The old `b1-*`/`b2-*` sheets are still there: deleting them was refused by the permission check and was optional.

## Stage B3 (2 December 2026, from `remake/BUILD-BRIEF-B3.md`): five picture fixes, sound, the kit's checks

Sheets: `qa/sheets/b3-01..09.jpg` (36 stills, all shot from the final build). Files: `scenes.js.head`, `body1/2/3/4/5/6/7/10/11`, `film.css`, `timings.json` (one time).

### Part 1
- said.5's end: said.4's two tags (`tags_duo`) at the first two gates. The code stops with an error if a tag's count is not its gate's
  (`GATECT`), so the pair cannot drift from the gates. Both match for 2025: 9,732,144,542 = `ch75_2025`, 34,570,596,583 = `chain_2025`.
- close.6: `SP.shiftX` 0.29 holds the Earth right; the kit shifts what hangs in front of the camera too, so `HUD` takes it off again.
  The month bars' box starts at y 0 (translated by half its height): they start at zero. The deck and bars stand nearly square to the
  frame (0.12 and 0.04 rad), so no bar is smaller for being far. The tag is beside the last bar, over no bar.
- close.3: the sign's lower half has `emissiveIntensity` and colour x `PQ.sign2`: black until close.4 says it. Both ships stand off.
- said.1: 26 tags on one ring, a grommet on each, straight, stacked in depth.
- hook.9: the manila tag for all 21 (`tagM9`); the two floodlight poles at that end are off through hook.9.

### Part 2
- Stacked sets are now compared as numbers: the built page's own timeline is walked in the browser and every zero-length tween's
  absolute start compared (scratch script `sets.mjs`, run through `one-browser.sh`): 0 within 1.5 ms, 0 within one frame. It found one
  pair 10 ms apart (close.6's `shiftX`), merged.
- `vk sync` first failed on **today.5 "36"**: lit 0.20 s after the voice. Measured (the word begins at 227.02-227.12, was lit at
  227.32): `timings.json` 10.64 -> 10.44, then `vk story`; nothing else in `story.json` changed and the narration files are
  identical. `vk voice` would write `timings.json` again from the takes and lose it.
- `vk audit` first gave 31 issues. Causes and fixes: labels carried wholly out of the frame were still "shown" (head: class `offf`,
  studio labels only, off only when no part is in the frame); every plated label had two backings, its box and its `.pl`
  (`.lab3d.plate` now has none; 10 px side padding kept so nothing wraps differently); the network's name boxes are as wide as their
  names, not 240; cameras moved so a label stands inside the safe area: history.2, history.3, ore.5, net.4, net.6, and today.5 (China's
  name was off the top of the frame through most of the line). ore.1's plaque ends as ore.2 rises (the conveyor hid "Did").
- ore.6: not recorded and not shifted; measured in the take (see the report): from "percent" on, each word lights about 0.4-0.75 s
  before it is said, because "78" was given 0.14 s and takes 0.78 s. `vk sync` does not see it (it checks starts and pauses).
- No sound is missing from the kit's library; nothing was substituted.
- `vk scan` first gave 2 flags, both real: hook.8 to hook.9's pan (the ship's white bridge crossed the frame in two frames: the pan is
  now 2.0 s, was 1.1; hook.8's bar goes when it is out of sight) and ore.2 to ore.3 (the camera went through the lamp mast's lattice
  for one frame: it now goes inland of the mast, in two moves). After that fix: 0 flags, six "odd" lines
  (a frame's mean brightness above 100). Looked at: 230.33 is the light cut into today.6; the other five were cameras passing through
  things, which the flash rule does not count because they last several frames: history.6 (the floodlight pole; now out from history.5
  to the chapter's end), net.3, net.4 and net.5 (the arriving ship's bridge; the ship is away from net.3 to net.7) and gain.1 (a lamp of
  the mast, filling the frame; the camera now backs out west of it, in two moves).

### Checks (real output, all on the final build, 2 December 19:14 to 19:39; stills only after it)

`[trade] film/: 895.1 s (voice), 70 lines, 338 figures` · `node --check` passes · `rules_check.py` `0 errors, 1 warnings` ·
`zero-length 739, (target, property) sets 1000, stacked within 1.5 ms: 0, within one frame (40 ms): 0` ·
`sound.wav: 122 cues + 70 voice lines, 14:55, -16.1 LUFS`, no warning (score from 17:48: no chapter or line time has changed since) ·
`vk sync` `in sync` · `vk audit` `70 moments checked, 0 issues` · `vk scan` `frames 26855 flags 0`.
- ore.6 shifted after B3 on the owner's word (2 December): 14 word times in `timings.json`, from "78" on. `vk voice` would undo this
  and today.5's 10.44.

## Stage C (2 December 2026, evening, from `remake/BUILD-BRIEF-C.md`): the review panel's items, code written, checks in the morning

Files: `make_figures.py` + `figures.json` (338 → 355), `visuals.py`, `scenes.js.head`, all eleven `scenes.body*.js`, `film.css`, `cues.py`. Not
touched: `script.py`, `timings.json`, the narration files. Source copies from before: scratchpad `trade-c/before/`.

- history.6: `QS.trays` is now `{on, load, tip}`: a plain beam, two covered loads of one shape and size, no coins. Everything hangs on "two",
  "net" and "income", which the recorded and the proposed line both hold. The tip is a fixed small angle (0.13 rad), no measure.
- `QS.key`: one warm key light (place, brightness, reach), used in hook.5, net.1 to net.2 and palm.1 to palm.2, dark elsewhere. In palm.1 it
  waits until the camera has passed the arriving ship: it blew out the ship's bridge.
- The furnace's glow, the barge's lamps and hook.8's spots are smaller and dimmer everywhere (head: `fglow`, `bglow`).
- Glows over counted tiles: `QS.bloomK` and the ships' `lights` go down for today.2, today.3, today.6, ore.6, gain.6 and close.2, and up after.
- ore.2 has no map any more (gain.3 has it), so its camera stays on the quay; two sound cues went with it.
- graph.5: nothing leaves China; the cells' pictures (`NS.cells`, `NS.steel`) are still in the head, unused.
- palm.3: the hundreds stand in front of the camera, with a dark rack behind (the Earth's edge showed between the tanks).
- close.3: the board (`SIGN`) is at 0.62 of its size; its lower half is never shown.
- `.t28` in `film.css`: 28 px type for the labels the panel named. `.lab3d.plate` and tags keep their one backing.
- close.2's ship names: the line and the name are two labels, so all names stand on one height.
- ore.4's "most of this is counted under iron and steel": `chain72_share_pct` = 70.08 for 2025; the build stops if it falls to 50 or less.
- 27 scored: 21 have one year, six name a span or two years, so the tag says "name their year or years".
- hook.9 lights two tags (9.7 and 34): the third 2025 figure has a qualifier and is not among the 21 tags.

### Stage C, second round (2 December, 22:23 to 22:28, from `remake/STYLE-CHECK-C.md`): the 14 items

- The "not subtracted" plate is four pieces, one for each place (`body6`): y 104 in net.2, 286 in net.3 from the ministry's plate, 104 in net.4 to
  net.6, 158 in net.7. net.2 to net.4's cameras hold the balance to the right of it; the arriving ship is away from net.1 + 4 s (its lit deck came
  under the subtitles).
- `SIGN`: one face at a time (question, then the study's limit), on tall posts against the sky, scale 0.78.
- palm.3: no rack; tanks nearly touching, a blurred shadow (canvas, 11 px blur); the Earth smaller (camDist 3.8 to 4.0); outlines orange and cyan.
- Unlit tanks on the quay are brown (chapters 8 and 11 share them).
- close.5's ship stays out of the picture; the drums roll off toward the quay. `history_sources` lost the USGS fact (it is under Data, with both years).

### Stage C, the checks (2 December, 22:46 on)

- The flash at 21.87 s (hook.5) was the lamp mast's lattice, not a crane: the camera swung across it. It now goes nearer the furnace, inland of the
  mast, then across to the refinery, in two moves (start 0.35 s before "crude"); "hilirisasi"'s label goes as it starts.
- Audit's 11: widths of label boxes cut to their words (ore.6, net.7, close.2), net.7's and close.3's cameras, "?" further from its label,
  "Indonesia still below Malaysia" lower, said.3's legends narrower, close.4's names higher.
- Real output on this build (no edit after 22:49): stacked sets 0 within 1.5 ms and 0 within 40 ms (633 zero-length tweens, 879 sets) · `vk audit` `70 moments
  checked, 0 issues` · `vk scan` `frames 26855 flags 0` (one "odd", 230.37, the light cut into today.6) · `vk sound` `120 cues + 70 voice lines, 14:55,
  -16.1 LUFS` · `vk sync` `in sync`, ore.6's end +62 ms.

### history.6's new words (3 December)

- The owner approved the new line word for word (TRIAGE A): "... counted a cost. One found wood export earnings 14 percent lower than without
  the ban. The other found a net loss: ...". Recorded alone (`vk voice --only history.6`, 282 characters); the old take is in
  `voice/aside-2026-12-03-history6/`. Transcribed back word for word; its last 50 ms are silent (-91 dB), so not cut off. today.5's and ore.6's
  hand-set times were put back after the recording. `APPROVED-2026-12-01.md` and script.py's claims carry the new words.
- The picture: the "one study" plate comes with "One"; the plywood still loads in 2 s (a slower load left single boards drifting on the apron);
  the beam, its loads and its two names come with "the other"; the thud cue moved to "other".
- Real output (07:00 to 07:20): `vk sound` `120 cues + 70 voice lines, 15:02, -16.1 LUFS` · `vk sync` `in sync` · build 902.0 s, 70 lines, 355
  figures · rules 0 errors, 1 warning (maps) · stacked sets 0 within 1.5 ms and 0 within 40 ms · `vk audit` `70 moments checked, 0 issues` ·
  `vk scan` `frames 27061 flags 0` (before the plywood fix), then `134 161` `frames 811 flags 0` after it. Stills of history.6 seen, every 0.75 s.
