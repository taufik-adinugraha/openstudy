# Fire and haze: build report, 29 October 2026

The fire and haze case page (`/haze/`) and its technical article are finished for your review. They are built
locally, **not committed and not published**: your rule holds them until BPGMN replies. No deploy, no VM, no new
dependency.

The decisions waiting for you are in `docs/fire-haze/decisions-pending.md`.

## 1. What was built

### Files

**Changed:**

- **`web/src/pages/index.astro`:** the main page, rebuilt in place.
  - It answers first: the hero lead, the standfirst, and a "The short answers" box with seven questions.
  - Every chapter is headed by its question. It ties back to the chapter before, then opens on a highlighted answer.
  - A close, "Can the haze be stopped?", ends on the one hopeful fact.
  - Explore holds the province finder and the two ported tools.
  - Then the limits, the checks (with the five August 2026 checks added), sources and the word list.
  - A new chart shows 2026 against 2015 at the same dryness, by island.
  - The logo mark now matches the site's, so the labels gate reads 0.
- **`web/src/pages/article.astro`:** the technical article, rewritten for the revamp in 13 sections (list in
  decisions-pending B16). The old August article is in git history.
- **`web/src/lib/claims.js`:**
  - the hope, reduced to one fact (PR-2);
  - the short answers (`aheadShort`, `startShort`, `stopShort`, `afterShort`, `recoveryNums`);
  - the check names, shared by both pages (`CHECK_GROUPS`, `EARLIER_NAME`);
  - two cold-read fixes in `openingAnswer`.
- **`web/src/components/SeasonHero.astro`:**
  - a Play/Pause button and a day slider (arrow keys move a day);
  - under reduced motion, the whole season as a still;
  - a sentence and a week-by-week table from `season.json`.
- **`web/src/styles/haze.css`:** hero controls, Explore styles, phone stacking.
- **`web/src/lib/fmt.js`:** numbers are said as words up to thirty.
- **`pipeline/revamp_results.py`:** `results.json` now also carries:
  - each check's pass mark and computing date, from its record;
  - for checks not yet run, the pass mark from the spec's checks table;
  - each measurement's "expected beforehand" lines.

  The checks it carried are unchanged.
- **`pipeline/context_facts.json`:** two fact wordings and one notes field (decisions-pending D). Still 48 of 48
  verified.
- **Generated:** `web/src/data/results.json` and `context.json`.

**New:**

- `web/src/components/RiskMap.astro`
- `web/src/components/SmokeTrace.astro`

Both are ported from the August dashboard; their sources are listed in section 2.

**Docs:**

- `docs/fire-haze/decisions-pending.md`
- this report

### Commands to rebuild

Take the shared lock before the build (see the page-build RULES.md).

```
cd cases/fire-haze
python3 pipeline/revamp_results.py                               # results.json from data/checks + data/measurements
python3 pipeline/context.py --check && python3 pipeline/context.py   # facts: 48 of 48 verified, from saved copies
cd web && npm run build                                          # dist/ (index, article, plain forward)
```

`ops/gates` notes, typed, theme, shape, glossary and labels are read-only checks.

## 2. Every result sentence on the page, with its record and claim-table row

| Sentence (main page) | Record | Claim-table row |
|---|---|---|
| "From 1 August to 16 October 2026, satellites made 304,013 fire detections… 428,952" (also the hero, the standfirst and the short answer) | `season.json` `season_by_year` | none: record (story, "fixed") |
| "The worst week came early: 28 August to 3 September 2026, eleven days earlier… 8–14 September" | `season.json` `peak_week` | none: record |
| "…West Kalimantan had more fire detections than in 2015" | `season.json` `season_by_province` | none: record |
| Niño 3.4 +3.3 / +3.0; RONI +1.69 against +1.84 | `season.json` `nino34`; facts `noaa_*` | none: record and quoted facts |
| "Peat covers 12 to 16%… held 46 to 49%…" | TN-2 | row 6 (measurement) |
| "Forecasts issued on 1 July put the 15 seasons in nearly the right order (a rank correlation of 0.90…), but they ranked 2012 sixth… none of the five worst seasons." (A1) | AN-1 fail: `value.spearman_rho`, `per_season` ranks, its mark (ρ, worst 3, top 5); AN-2 fail: `per_season` (`warned`, `bad`), `value` | row 3, otherwise |
| "Yet each step held up on its own…" | AN-4a pass, AN-4b pass | row 3, link wording (added 28 Oct) |
| "Within a season, no signal both rose reliably ahead of a province's fires and dated their start at least a week better than the calendar alone." (A4, corrected) | AN-3 fail: every signal failed; its mark's 7 days | row 3 |
| "88% of the land that burned in 2019 lay within a kilometre…" | PP-4a pass | row 4, after |
| "Most burned peat, 84 to 87%, burned in fires that started within a kilometre of a canal or road. But 71%… only about 1.2 times… short of the clear pull the study looked for." (A2) | PP-3 fail: `headline_share_S_1km`, `peat_land.A["1km"]`, `value.E_1km_gfa` and `_viirs`, its mark (1 km, 1.5) | row 4, source |
| "Where two independent methods both found a fire (…), they usually placed its start close together but not within a kilometre: about 1.2 km apart on a typical fire, and within 2 km for 77%." (A3) | PP-4b fail: `value.median_km`, `value.share_within_2km`, its mark (1.0 km, 75%, 2 km) | row 4, after |
| "Two tests are still to come…" | PP-1, PP-2 not run | row 4 |
| The four land sentences (decisions B4) | TN-1, with the expectations of spec TN-1 | row 6 |
| "In 2026, peat at the same dryness had about 52 detections for every 100 in 2015: clearly fewer." | PR-2 pass (0.522; 0.42–0.65) | row 1, "PR-2 for 2026 alone" |
| "In southern Sumatra and in Kalimantan, fires took at least two weeks longer than in 2015 to take off… in two of the three later drought seasons; in northern and central Sumatra the peat never dried that far." (A7) | PR-4 pass: `groups` (`group_passes`, `lag_longer_than_2015_days`, `seasons` dryness onsets), its mark (14 days, 2015) | no row: the check's outcome label |
| "Whether peat has burned less at the same dryness across the seasons since 2016 cannot be told yet: the four seasons before 2016 were too few to say what to expect." (A6) | PR-1 inconclusive: the years of `value.loyo_obs_over_exp_2012_2015`; its estimate is never shown | row 1, otherwise |
| "Places near the dams and wells did not clearly burn less in 2019 than similar drained peat without them; they had more fire, for reasons this comparison cannot separate." (A8) | PR-3 fail; the clause only while the 2019 interval (`lo`) lies above 1 | row 2, otherwise |
| "Villages did not clearly have fewer fires after they joined the peat-care programme than similar villages." (A5) | PR-5 fail | row 2, otherwise |
| The island chart: 52, 31, 64, 117 | PR-2 `by_unit` (reported) | reported beside PR-2 |
| Works 30,084 (17,488, 12,412, 184); two in three in good repair; 1,055 villages | `prims.json` | none: record |
| "…59% of the fire detections fell in the 143 squares…" | `season.json` `repeat_2026` | none: record |
| "…this study cannot say: its maps did not come close enough…"; 38 against 28, 53 against 45 | RE-G2 fail | row 5, a failed gate stops the claims |
| The close: "Not so far." and four sentences | as the rows above | rows 1–3 |
| The hope: "…about half as many fire detections… about 52 for every 100" | PR-2 | row 1 |
| Explore: AUC 0.875 (mark 0.80) at 1, 3 and 7 days | G-J2 pass, `stats.json` and `article.json` | earlier checks (August 2026) |
| Explore: "…2019 ranked second…" | G-J5 fail, `stats.json` | earlier checks |
| Explore: 61% (mark 70%) | G-J3 fail, `stats.json` | earlier checks |
| Explore: ρ 0.53 over 795 days (mark 0.5) | G-J4 pass, `stats.json` | earlier checks |

The article uses the same sentences. Its "Result" lines restate each record's numbers.

## 3. Wording added after the results

The exact before and after texts, with a recommendation for each, are in `docs/fire-haze/decisions-pending.md`. It has
three parts:

**B: applied, for your approval.**

- the opening;
- the seven short answers;
- the peat line and the land block;
- the El Niño paragraph;
- the both-links sentence;
- the island chart;
- the recovery answer;
- the close and the hope;
- the story bridges and headings;
- all Explore text;
- one new limit;
- three relabelled and five new check names;
- the text under the hero;
- the whole article.

**A: approved and applied on 29 October 2026 (section 6).**

- PP-3, PP-4b and AN-1 (the 28 October drafts);
- AN-3, corrected today: the 28 October draft was false for the risk-forecast signal;
- PR-5, PR-1 and PR-4 (new);
- (c) the PR-3 addition.

**C: approved on 29 October 2026; the lead applies it site-wide.** The shared glossary's Niño 3.4 and ONI entries.

## 4. The hopeful fact

"One hopeful fact: in 2026, peat as dry as in 2015 had about half as many fire detections. That is about 52 for every
100 in 2015. What made the difference is still open: this study could not show that the dams and wells or the
peat-care villages were the reason."

- **Record:** PR-2 passed, ratio 0.522 (95% interval 0.42 to 0.65) against a pass mark of ≤ 0.70 with upper bound
  < 0.90. Claim table row 1, "PR-2 for 2026 alone".
- **Set up** in the hero lead and the standfirst, **landed** in the close.

What happened to the 28 October hope section:

- It also claimed "drought can be seen coming months ahead" (AN-4a). The table reserves "months ahead" for AN-1 and
  AN-2, which failed, so that line went.
- It also carried PR-4, a second fact, so that went too.

## 5. Gates, screenshots, open items, licences

### Gates

All six read 0 for fire-haze:

| Gate | Result |
|---|---|
| notes | 0 |
| typed | 0 |
| theme | 0 |
| shape | 0 for this case; the site's two hits are air-asean and transport |
| glossary | 0 |
| labels | 0 site-wide; the fire-haze mark now matches the site's |

Facts: 48 of 48 verified.

### Screenshots

All in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/page-build/fire-haze/shots/`:

- `main-1400-top.png`
- `main-1400-top-reduced-motion.png`
- `main-1400-full.png`
- `main-520-full.png`
- `article-1400-full.png`
- `article-520-top.png`
- `plain-forward.png`
- `slices/`: the full captures cut for reading

Both ported tools load their data and draw at 1400 and 520 px. Like the sibling pages, the page fixes the dark theme,
so there is no light theme to check.

### Cold read

A separate agent read only the rendered story text. Its findings were applied, or turned into drafts for your decision
(decisions-pending A and B).

### Licences

**Added to the sources for the ported tools:**

| Source | Licence |
|---|---|
| ERA5 winds | CC BY 4.0, "contains modified Copernicus" |
| CAMS GFAS and EAC4 | CC BY 4.0 |
| Singapore NEA | Singapore Open Data Licence v1.0 |
| OpenAQ | CC BY 4.0 |
| ESA WorldCover | CC BY 4.0 |
| Long Paddock SOI | CC BY 4.0 |
| OpenStreetMap volcano locations (the fire record's mask) | ODbL |

**Unchanged:**

- PRIMS stays totals only, under its data policy.
- SIGAP stays totals by island and province.
- MapBiomas: figures only.

### Not finished, or open

- **Not published.** BPGMN's reply is pending.
- **Owner decisions:** all approved on 29 October 2026 (section 6); C is the lead's to apply.
- **The "Built" line** still says 28 October. It moves when the work is committed.
- **Before publishing:** the lead re-fetches the two NOAA texts.
- **Not run:** PP-1, PP-2, RE-P7 to RE-P9 and TN-1p.
- **The chapter order** (story.md choice 2) is open.
- **Unused data files, possible cleanup for the lead:**
  - `web/src/data` no longer used by any page: `auc_ci.json`, `benchmark.json`, `dl_results.json`, `plain.json`;
  - `public/data` files still shipped but no longer read: `mask.json`, `national.json`, `skill.json`,
    `fires_year.json`;
  - `receptors.json` (551 KB) is now read only at build time, but `public/` still ships it.

  I left them all in place.

## 6. 29 October 2026: the owner's approval, applied

The owner replied "approve all" to `decisions-pending.md`. The page is still **not published and not committed**.

**Changed:**

- **`web/src/lib/claims.js`:** the eight sentences A1 to A8. Each is said only while its record still carries the outcome
  it was written for; otherwise the sentence of 22 October stands. Their figures are read from the records above, and the
  pass marks they name from the check's `mark`. PR-1's estimate is never shown.
- **`pipeline/revamp_results.py`:** AN-1, AN-3, PP-3, PP-4b and PR-4 now carry `mark`, the numbers parsed from each
  record's own pass mark. A mark that no longer parses stops the export. Nothing else in `results.json` changed.
- **`web/src/pages/article.astro`:** the A8 line in the limits.
- **`decisions-pending.md`:** a dated line under each item.

**Where the sentences appear:** the chapters, the short answers and the close (A1, A5, A8), and in the article the short
answers, the abstract, sections 4, 5 and 7, and the answer (section 13). Each appears as often as the sentence it
replaced. The checks list shows names only, so it did not change.

**Two departures from the drafts:**

- A7 names the group as its record does, "northern and central Sumatra", where the draft said "northern Sumatra".
- The A8 limits line repeats the general line just above it.

**Rebuilt:** `revamp_results.py`, `context.py --check` (48 of 48; `context.json` unchanged), `npm run build`.

**Gates:** notes 0, typed 0, theme 0, shape 0, glossary 0, labels 0.

**Screenshots:** in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/page-build/fire-haze/approve/shots/`.

- `main-1400-*` and `main-520-*`: the short answers, the forecast chapter, the pinpoint chapter, the rewetting chapter
  and the close.
- `article-1400-*` and `article-520-*`: the short answers, the abstract, sections 4, 5 and 7, and the limits with the
  answer.
- The article crops come from a scratch copy whose `vh` gaps were pinned to a 900 px viewport, because the tall capture
  window inflates them.
