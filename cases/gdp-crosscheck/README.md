# Does Indonesia's official growth agree with independent evidence?

Proposal: `docs/proposal-gdp-crosscheck.md`. Pages: `/gdp/` (dashboard), `/gdp/plain/`, `/gdp/article/`.

The official figures (BPS quarterly GDP and provincial GDP) are checked against evidence BPS does
not produce. The order is fixed:

1. `make official indicators portwatch extra` loads the data; `make coverage` records what each
   series covers. Nothing is compared with GDP at this stage.
2. The pass marks for checks G-G1 to G-G8 are written into `pipeline/config.py` and committed
   (db2405c). That commit is the pre-registration. The honest explanations for each check are
   written into `pipeline/caveats.py` before any check runs.
3. `make freeze` fingerprints the code, the pass marks, the caveats and every raw input
   (`data/freeze.json`, a dated history).
4. `make checks` runs the eight checks (`data/check_<id>.json`) and a descriptive PortWatch panel.
5. `make validate` joins them into `data/stats.json` and `web/public/data/stats.json`, and refuses
   if anything moved since the freeze. `make export` lays the records out for the pages.

A check that finds the evidence and the official figure parting company is reported as
"disagrees", unchanged, with the honest explanations first. No page says an official figure is
wrong.

Runs on the research VM. Data is gitignored (`cases/*/data/*`).
