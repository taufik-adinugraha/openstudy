# Trade: the page builder's brief (1 December 2026)

## The task

Rebuild openstudy.id's trade study at `/trade/` around the October revamp. The source is `cases/trade-complexity/web/`
(Astro). The page now online is September's version ("What could Indonesia make next?"). It is replaced by the revamp.

- **The title stays** as the owner chose it: "What does Indonesia trade with the world, and did hilirisasi pay off?"
  (spec decision 1).
- **The owner's direction (30 November 2026):** an interesting story that covers both what Indonesia sells and what it
  buys. It has a history chapter on the game-changing turns in world trade. Hilirisasi is highlighted, because it is
  part of the election campaign.
- **Fairness:** the page takes no side. Every side's claims are treated alike, with no party label on any finding
  (Amendment 3).

You are the page builder. The main session reviews your work, commits, deploys to staging and runs the five-reviewer
panel afterwards.

## Read first

- **The spec:** `cases/trade-complexity/spec/revamp-2026-10.md`, whole, with Amendments 1 to 5. These sections bind
  every sentence:
  - "Claims the page may make": the allowed wording for each outcome;
  - "Honest explanations, written now";
  - the owner's decisions 1 to 13.
- **The results:**
  - `cases/trade-complexity/data/checks/*.json`: the outcome, values and rule of each TR check and TR-M measurement.
    `_run.json` holds the run's record; `_first-pass-2026-11-30/` is superseded; read only the top-level files.
  - `cases/trade-complexity/data/revamp/derived/`: the tables behind the checks.
  - `cases/trade-complexity/data/revamp/inputs/`: the inputs. BPS's WebAPI tables are monthly from 2023; the annual books
    cover the years before.
- **Where the run stands (30 November):**
  - **Run, with their outcomes in the files:** TR-1a, TR-1b, TR-1c, TR-2a, TR-2b, TR-2c (diesel and rice; corn not run),
    TR-3a, TR-4a, TR-4b, TR-4c, TR-7b, TR-8a, TR-8b, and the measurements.
  - **Not run, each by its own rule:**
    - TR-7a: only 7 complete quarters, because Bank Indonesia's SEKI download failed and the saved copy ends earlier.
    - TR-5a: our figures did not reproduce the World Bank's.
    - TR-6a: no production series.
    - TR-5b: no UN permission.
  - **Pending:** TR-3b, scored once on GAPKI's 2026 figures in early 2027.
  - Say each of these plainly where it belongs, in the spec's "Otherwise" wording.
- **The research, every quote checked against a saved copy:**
  - `docs/trade/research/history.md`: the history chapter, 212 quotes. Its sources are in
    `cases/trade-complexity/data/research-2026-11-30/history/`.
  - `docs/trade/research/claims.md`: the claims, 123 entries.
  - `basket.md`, `fuel-food.md`, `metals.md` and `palm-goods.md`: background for each chapter.
- **The model page:** the transport study, `cases/transport/web/`, the latest page built to the owner's rules. Read it
  for structure, components, styles, the cite box, the "Made … · data …" line, the glossary, the BPS notice and the
  Explore dashboard:
  - `src/pages/index.astro`, `article.astro` and `plain.astro`;
  - `src/components/`;
  - `pipeline/revamp_export.py`, which shows how records become `web/src/data/revamp/*.json` without typing a figure.
- **The owner's rules for pages:** the memory files in
  `~/.claude/projects/<project>/memory/`:
  - structure and openings: `study-page-structure.md`, `page-openings-hook.md`, `write-straight-sentences.md`;
  - sources: `every-statement-sourced.md`, `figures-imported-not-typed.md`, `no-antara-copy.md`, `bps-webapi-terms.md`;
  - numbers and wording: `numbers-need-meaning.md`, `plain-intuitive-sentences.md`, `standard-metric-names.md`,
    `no-absence-of-expertise-framing.md`;
  - what the page shows: `show-built-date-and-data-window.md`, `pages-show-latest-version.md`,
    `no-internal-notes-on-pages.md`, `stories-flow-and-silver-lining.md`;
  - look and feel: `dashboards-engaging-modern.md`, `case-hero-visuals.md`, `web-animation-video-standard.md`;
  - site context: `openstudy-positioning.md`, `site-casual-home-listed-cases.md` (professional voice, the cite box).
  Read them all; they are short.

## What to build

1. **The export step:** `cases/trade-complexity/pipeline/revamp_export.py`, as transport's.
   - It reads the check files, the derived tables, the history and claims records, and the claims file below.
   - It writes `web/src/data/revamp/*.json`.
   - Every number on the page comes through it. None is typed into a page.
2. **The story page (`index.astro`).**
   - **The opening** answers the title plainly in the first lines, with a yes/no-first line where the records allow
     one, then the glance box (`page-openings-hook.md`).
   - **The hero:** a striking, data-driven, animated picture (`case-hero-visuals.md`), for example Indonesia's
     exports and imports by stage over the years, or the nickel chain growing.
   - **A history chapter after the opening,** from `history.md`, both ways, sold and bought: the turning points in world
     trade that changed Indonesia's trade, and the earlier tries at processing at home (logs and plywood, rattan, the
     2014 and 2020 ore bans). Sourced facts only, with no verdicts; Amendment 3 makes it context only.
   - **Chapters for the eight questions,** in an order that tells a story. Hilirisasi is the centre: nickel by volume or
     price (TR-4a), net of imported inputs (TR-4b), batteries (TR-4c), jobs (TR-7b), and profits abroad, not tested
     (TR-7a). Imports get equal standing: the fuel bill (TR-2b), diesel and biodiesel (TR-2a), the "no imports"
     statements (TR-2c), food. Palm oil (TR-3a), the stages of what is sold (TR-1a to TR-1c), China (TR-M1), and what
     Indonesia could make next (TR-8a, TR-8b), which keeps the old 3-D product space (decision 10).
   - **The claims chapter:** "the claims, beside the records".
     - It reads `cases/trade-complexity/data/revamp/claims/claims_vs_records.json`, written in parallel by another helper
       to Amendment 3. Its README beside it gives the fields.
     - Show each claim as quoted, with who said it, their role and the date. Beside it, the record's figures for the
       same year and products, and the outcome word only where Amendment 3 allows one: "matches the records", or none.
     - Unscored claims are shown, with the reason.
     - No party labels on findings, and the same treatment for every side.
     - Build this chapter last. If the file is not there when you reach it, finish everything else and say so in your
       reply; the main session will resume you.
   - **The hopeful fact** (decision 11), picked from the case's own records among the spec's candidates, or another
     record that holds up. Say which one you picked and why.
   - **Overlaps linked, not repeated** (decision 9): energy, forest, GDP and El Niño.
   - **"How sure we are"**, the cite box, the BPS WebAPI notice wherever BPS WebAPI data is shown, and the "Made … ·
     data …" line read from the records.
3. **The Explore dashboard,** like transport's: interactive tools a reader can play with, such as:
   - Indonesia's exports and imports by product and partner over the years;
   - the nickel chain, value against volume;
   - the claims beside the records (choose a claim and see the count);
   - a product look-up.
   Lit, modern and plain to read (`dashboards-engaging-modern.md`). Validate the palette.
4. **The technical article (`article.astro`):** each check's rule, data, outcome and limits; the amendments, dated;
   the claims method; the sources with licences. It holds the latest version only (`pages-show-latest-version.md`).
5. **`plain.astro`,** the glossary and the summary data, kept consistent with the model study's structure. Drop or
   retire September's pieces that the revamp replaces, such as the Comtrade-built latest-year panel (decision 10).

## Words

- **Every sentence is one of three kinds:** a sourced fact, shown arithmetic, or plain connective text. Use the spec's
  allowed wording for each check's outcome.
- **Never in our voice:**
  - "illegal", "smuggling" or "the world's largest";
  - "wrong", "false" or "inflated" about an official figure;
  - a company named with an allegation.
- **Every tariff, duty, levy or rule carries its date and legal basis.**
- **No Antara copy anywhere.** That includes Antara wire copy republished on other sites, and antaranews.com itself.
- **Plain English for a general reader.** Say percent. Gloss uncommon terms at first use: hilirisasi, HS code, FOB,
  BACI, smelter, NPI, matte, MHP.

## Checks before you stop

- Run `npm run build` in `cases/trade-complexity/web` with no errors.
- Look at the pages:
  - Serve the built `dist/` locally with `python3 -m http.server` on an unusual port; other sessions hold 8765 and
    8766.
  - Take screenshots only through `video/tools/one-browser.sh`, one job at a time. Leave no headless Chrome of yours
    running: `pgrep -fl -- --headless` must show none of yours.
  - Check desktop width, and phone width at 390 px.
- **Numbers:** every number on the page traces to a record through the export step. Spot-check ten against the check
  files.
- **Words:** grep the built text for "Antara", "illegal", "smuggl", "world's largest", "inflated", "false" and
  "wrong".
- **Notes gate:** run `ops/gates notes` if it applies to this app, and fix what it flags.

## Limits

- Work only in `cases/trade-complexity/web/`, `cases/trade-complexity/pipeline/revamp_export.py` and `docs/trade/`.
- No commits, no deploy and no push; the main session does those.
- Never open antaranews.com.
- No new data downloads. Everything needed is on disk; if something is missing, say what and why.
- Never print a key.
- Laptop: 8 GB of memory, shared with other sessions. Run one heavy job at a time.

## When you stop

Reply with:
- what you built, page by page;
- the hopeful fact you picked;
- any spec wording you could not apply as written, and why;
- the checks' output;
- what is left.
