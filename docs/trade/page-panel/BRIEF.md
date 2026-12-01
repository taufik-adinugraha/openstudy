# Page review panel, trade (1 December 2026): the brief every reviewer shares

openstudy.id is a small non-profit site that answers hard questions about Indonesia from public data.
- **Readers:** its readers are ordinary people. Each study's technical article must also be fit for academic readers.
- **The owner's aim:** an ordinary person follows and finishes the page, and everything on it is true and accountable.
- **The site takes no side.** Its pages carry "Cite it freely. It takes no side."

## The study

**"What does Indonesia trade with the world, and did hilirisasi pay off?"** The study was rebuilt this week. It is on
the private staging site only and not yet public.

The owner asked for:
- a story covering both what Indonesia sells and what it buys;
- a history chapter on the turning points in world trade;
- hilirisasi at the centre, because it is part of the election campaign.

So the page sets 123 public claims, from the government, the three 2024 tickets, critics, international bodies and
companies, beside the trade records, by a rule the owner fixed before any comparison (Amendment 3).

Two pages:
- **Story and data:** `/trade/`
- **Technical article:** `/trade/article/`

**Nobody has reviewed either page yet.** That is your job.

## Your inputs

Paths are relative to `~/Documents/MyWork/Demo/demo-lab`.

**The pages as staging served them on 1 December 2026:**
- `docs/trade/page-panel/pages/story.txt` and `article.txt` hold the text. Every outside link appears as `[link: URL]`
  before its text.
- The `.html` beside each shows the structure.
- The charts and the Explore dashboard are drawn in the browser from data files. Read their numbers in the records
  below and their code in `cases/trade-complexity/web/src/`.

**The plan and its rules:** `cases/trade-complexity/spec/revamp-2026-10.md`. It holds the questions and the checks with
their pass marks, set down before they ran. Read especially:
- "The owner's decisions";
- "Claims the page may make", the allowed wording for each outcome;
- "Honest explanations";
- Amendments 1 to 5.

**The results:**
- `cases/trade-complexity/data/checks/*.json`: each check's rule, values and outcome. The top-level files are current;
  ignore `_first-pass-2026-11-30/`.
- `cases/trade-complexity/data/revamp/derived/`: the tables behind the checks.
- `cases/trade-complexity/data/revamp/inputs/`: BPS's tables, the annual books and the other inputs.

**The claims:**
- The research: `docs/trade/research/claims.md`. Every claim is quoted from a saved copy; the copies are in
  `cases/trade-complexity/data/research-2026-11-30/claims/`.
- The comparison under Amendment 3: `cases/trade-complexity/data/revamp/claims/claims_vs_records.json`, with its
  README. The code is `cases/trade-complexity/pipeline/tr_claims.py`, committed before any comparison.

**The history:** `docs/trade/research/history.md` (212 checked quotes) and `docs/trade/page-facts.json` (what the page
uses).

**How the page was built:**
- the export step, `cases/trade-complexity/pipeline/revamp_export.py`;
- the page source, `cases/trade-complexity/web/src/pages/*.astro`, `components/` and `lib/`;
- the builder's notes, `docs/trade/PAGE-NOTES.md`.

**The owner's rules.** These files are in
`~/.claude/projects/<project>/memory/`:
- `every-statement-sourced.md`, `numbers-need-meaning.md`, `stories-flow-and-silver-lining.md`;
- `page-openings-hook.md`, `write-straight-sentences.md`, `plain-intuitive-sentences.md`;
- `standard-metric-names.md`, `no-absence-of-expertise-framing.md`, `no-internal-notes-on-pages.md`;
- `pages-show-latest-version.md`, `show-built-date-and-data-window.md`, `study-page-structure.md`;
- `study-quality-objective.md`, `figures-imported-not-typed.md`, `no-antara-copy.md`, `bps-webapi-terms.md`;
- `dashboards-engaging-modern.md`.

In short:
- Every sentence is a sourced fact, shown arithmetic or plain connective text.
- Answers come first, in straight, plain sentences.
- Every number says what it means for people. Use percent, never "1 in N".
- One true hopeful fact from the study's own records.
- Nothing written to ourselves: no file names, codes or review history.
- No Antara copy, including Antara wire copy republished elsewhere.

## Decisions already made: don't reopen them

Flag one only if the page states it wrongly.
- **The title,** BPS for every level and partner figure, and BACI only for shares.
- **UN Comtrade's own database is kept off the page.** The World Bank's WDI series may appear, credited under CC BY 4.0.
- **Companies** are named only where the company itself or an official body is the source, never with an allegation
  (decision 7).
- **Officials** are quoted exactly with dates and judged only where a check exists (decision 8).
- **The claims rule (Amendment 3):**
  - "matches the records" within 5% of a count for the same year;
  - otherwise the record is shown beside the claim with no verdict word;
  - claims with no year, and estimates for an incomplete year, are shown and not scored;
  - other claims are judged only where TR-7b, TR-4b or TR-7a covers them.
- **TR-4b** is scored on 2023–2025 only (Amendment 2).
- **Fractions are written as percent** (the owner's rule).

## Already known: don't report these again

You may report other places with the same KIND of fault.

1. **12 nickel-export figures are "undecided":**
   - three rest on 2014, for which no BPS record passed its check (G-04, K-09, A-02, including the ratios 19, 11.7 and
     414 times);
   - four give one figure for "2017–2018" (G-02, G-22, G-23, G-39);
   - two are floors ("more than 30", "more than 40").

   The owner will decide them. You may say how the page presents them.
2. **Two readings await the owner:**
   - count (a) leaves nickel ore out, as the spec's "nickel chain" does;
   - "a year not yet complete" means not complete in the records.
3. **I-18 sets the Pink Sheet's 2023 average beside USGS's year-end price.** These are not the same quantity.
4. **The SEKI file's year labels are wrong from 2020.** TR-7a was not run, so no figure on the page uses them.

## Your role

Each of you is ONE of these five reviewers.

**Statistician.**
- Check every number on both pages against its record, and recompute what you can (quick Python is fine).
- Check that each check's outcome is said in the spec's allowed wording, and claims no more than the result.
- Check what each number may mean: windows, denominators, nominal against real, value against volume, FOB against
  CIF, BPS against BACI.
- Recompute at least eight of the claims' counts from BPS's tables, the "matches the records" ones first.
- Check the charts' axes and baselines in the code.
- Check the hopeful fact: is it true, and is it the fairest choice?

**News editor.**
- Does the page answer its question first, plainly and fairly?
- Do the short answers follow from the results?
- **Structure and length:**
  - the story page runs about 48,000 pixels;
  - the claims chapter alone is about 12,000;
  - the history chapter about 6,700.
  Can an ordinary reader finish it? Say exactly what to fold, move to the article or cut, without losing anything
  the rules require.
- Is every sentence sourced or arithmetic?
- Find anything a ministry, a campaign, a company or a region could fairly call wrong, unfair or unsupported.

**First-time reader.**
- You are a curious adult with no background, reading on a phone.
- Read the story page from start to end, then skim the article.
- Say where you would stop and why, which words, numbers or charts you did not understand, what you take away, and
  whether that is what the study found.
- Did the opening make you want to go on? Did you find the hopeful fact?

**Indonesian reader.**
- You are an Indonesian in your late twenties who follows the news and reads English as a second language.
- **Names:** places, institutions, programmes, laws and statistics, with their spelling and official names, and what
  Indonesians actually call them. For example hilirisasi, Kemenperin, ESDM, BKPM and the investment ministry, IMIP,
  IWIP, smelter, ore ban, DHE, B40/B50, BPS, kabupaten.
- **Fairness:** to Indonesia, to the regions named (Central Sulawesi, Southeast Sulawesi, North Maluku) and to the
  people in them.
- **Plain English** for a second-language reader.
- **Politics:** in a country just past an election, would anything read as taking a side?
- **Gaps:** what an Indonesian reader would want answered that the page does not answer.

**Fairness and quotes desk.**
You are a senior standards editor who checks political and legal exposure.
- **Decision 7:** read every quoted claim as the page shows it. Does any name a company with an allegation, in the
  quote or in our words around it?
- **Decision 8, and the rule of no party labels on findings:** check whether every side is treated alike, in order,
  space, wording, which claims get cards, and which records are set beside them.
- **Quotes:** spot-check at least 20 quotes against their saved copies, word for word, with the date and the role
  given.
- **Translation:** where a quote is in Indonesian, is any English given faithful?
- **Antara:** check the sources for any Antara copy, including Antara wire copy carried by another outlet.
- **Rules and duties:** check that every tariff, duty, levy or rule carries its date and legal basis.

## How to work

- **Read only:** change no file in the repository except your own report.
- **Text only:**
  - no browser, screenshots or headless Chrome;
  - no npm, astro or any build;
  - quick Python checks are fine. If the laptop's python3 lacks pandas, use `~/anaconda3/bin/python3 -I`.
- **The web is allowed** for checking a source, a name or a figure.
  - Never open antaranews.com.
  - No logins or forms.
  - Download nothing large.
- **Check each finding against the records before you write it.**
  - Quote the published sentence exactly.
  - Give the record's value and its file (and key, where useful).
  - If you could not verify something, say so; never guess.

## Your report

Write `docs/trade/page-panel/<role>.md`, where `<role>` is `statistician`, `editor`, `reader`, `indonesian` or
`fairness`.

The report has:
1. **Verdict,** in three or four sentences.
2. **Findings,** most severe first, tagged MUST, SHOULD or NOTE:
   - **MUST:** false, misleading or unsupported; a number that does not match its record; a breach of decision 7 or 8;
     a promise to the reader the page breaks.
   - **SHOULD:** unclear, hard to follow, a number without meaning, jargon, too long; weaker than it could be but not
     wrong.
   - **NOTE:** small.

   For each finding give:
   - the page and the section heading;
   - the sentence as published;
   - what is wrong, with evidence;
   - the exact replacement wording, in the site's register.

   Keep to about 25 findings at most.

When you are done, reply with the verdict and your counts of MUST, SHOULD and NOTE.
