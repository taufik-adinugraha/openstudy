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
