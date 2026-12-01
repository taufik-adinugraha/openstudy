# Trade: the claims set beside the records, the helper's brief (1 December 2026)

## The task

Apply Amendment 3 of `cases/trade-complexity/spec/revamp-2026-10.md` to the claims in `docs/trade/research/claims.md`.
The amendment is the owner's rule, written on 30 November before any value was computed. Read it whole.

Then write one records file for the page, which a page builder is building in parallel.

**The rule, in short (the amendment's text binds):**
- **The nickel export value claims:** G-02, G-03, G-04, G-05, G-14, G-16, G-18, G-19, G-21, G-22, G-23, G-39, K-09, K-11,
  I-01, A-02, A-20 and A-22.
  - Recompute each from BPS's records: FOB, US$, calendar year, for the year the claim names.
  - **Products the claim names:**
    - the IMF: 2604, 7202.60, 7501.10 and 7501.20;
    - Faisal Basri: all of chapter 72;
    - the coordinating ministry deputy: chapter 72 plus 7501. Their "part of chapter 73" cannot be reproduced; record
      that.
  - **No products named:** compute two counts:
    - (a) the nickel chain as TR-4a defines it, in the spec and in `cases/trade-complexity/pipeline/tr_check_metals.py`
      or wherever TR-4a's code list lives;
    - (b) that chain plus all of chapter 72.
  - **"matches the records"** when the claim's figure is within 5% of a count for the same year. Otherwise there is no
    verdict word, and the record's figures are shown beside the claim.
  - **Not scored:** a claim with no year, or an estimate or projection for a year not yet complete.
  - **Rupiah:** converted at Bank Indonesia's annual average rate, only where the claim gives no dollar figure. Record
    the rate and its source. Look for it in `data/revamp/inputs/seki/` or another saved BI table. If none is saved,
    say so; download nothing.
  - **Ratio claims** ("19 times", "11.7 times", "414-fold"): recompute from the same counts at the endpoints the claim
    names.
- **The other numeric claims** (jobs, value added, taxes, investment, environment):
  - Set each beside the record where one exists.
  - Judge one only where a check covers it: TR-7b for jobs, TR-4b for processing net of imported inputs, TR-7a for
    profits paid abroad. TR-7a was not run (7 quarters), so its claims are "not tested".
  - Every other claim is "not tested", with the record beside it where there is one.
- **Fairness:** every side is treated the same way, with no party label on any finding. Companies are named only as
  decision 7 allows.

## The data

All of it is already on the laptop:
- **BPS's records** under `cases/trade-complexity/data/revamp/inputs/`:
  - `bps_api_*` and `bps_tables`: the WebAPI's monthly HS tables, 2023 to September 2026;
  - `bps_books`: the annual foreign-trade books before 2023, each checked against its printed totals;
  - the readers in `pipeline/tr_bps_data.py` and `pipeline/tr_bps_books.py`.
- **The run's derived tables:** `data/revamp/derived/`.
- **The year rule:** a year is complete only if all twelve months are in the records. 2026 is not complete (data end
  in September).

Use the existing readers, don't write new parsers. The figures must equal what the checks used for the same codes and
years; check that on TR-4a's own nickel-chain values.

## The order of work

1. Write `cases/trade-complexity/pipeline/tr_claims.py`.
   - It reads the claim entries: id, who, role, date, the exact quote, the saved copy, the figure, unit, year and
     products.
   - Parse `claims.md`, or keep a small table of the nickel claims' parsed fields in
     `data/revamp/inputs/claims/claims_parsed.json`, and check each field against the quote.
2. Write a self-test on made-up numbers for the 5% rule, the two counts, ratios and the rupiah conversion.
3. Commit only the script, the parsed table and the test, before any real count is compared:
   `git add <those files>` and `git commit -m "trade claims: Amendment 3 applied in code, before any comparison"`.
   No Co-Authored-By line, and no other files.
4. Run it. Write:
   - `cases/trade-complexity/data/revamp/claims/claims_vs_records.json`;
   - a `README.md` beside it with every field, the outcome words used, and how each count is made.
   - **For each claim:**
     - `id`, `side` (for grouping only, never shown as a label on a finding), `who`, `role`, `date`, `quote`, `source`;
     - `figure`: value, unit and currency, with `figure_usd` and `rate` if converted;
     - `year`, `products` as named;
     - `counts`: a list of {name, codes, value_usd, year, record};
     - `ratio` if any;
     - `outcome`: one of "matches the records", "beside the records", "not scored: no year", "not scored: estimate or
       projection", "not tested", "cannot be reproduced";
     - `outcome_reason` in one plain sentence;
     - `check`: the TR id, if a check covers it.
   - **For the 18 nickel claims,** also the nickel chain's yearly series and the chain plus chapter 72, every year they
     need, so the page can draw them.
5. Spot-check five outcomes by hand against the BPS tables. Report any claim the rule cannot decide as written: STOP
   on it and list it. Do not invent a reading.

## Limits

- Work only in `cases/trade-complexity/pipeline/tr_claims.py`, its test, `data/revamp/inputs/claims/` and
  `data/revamp/claims/`.
- One commit, as step 3 says.
- No web downloads.
- Never open antaranews.com.
- Never print a key.
- Use `uv run` with every `CONDA_*` variable unset, or the case's own environment; uv otherwise picks Anaconda's numpy.

## When you stop

Reply with:
- the commit id;
- the outcome count by type;
- the 18 nickel claims, each with its outcome and counts in one line;
- anything the rule could not decide.
