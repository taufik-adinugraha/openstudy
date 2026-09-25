# Does Indonesia's official growth agree with independent evidence?

Proposal: `docs/proposal-gdp-crosscheck.md`.

The official figures (BPS quarterly GDP and provincial GDP) are checked against evidence BPS does
not produce. The order is fixed:

1. `make official indicators portwatch` loads the data; `make coverage` records what each series
   covers. Nothing is compared with GDP at this stage.
2. The pass marks for checks C-1 to C-6 are written into `pipeline/config.py` and committed.
   That commit is the pre-registration.
3. The checks run.

Runs on the research VM. Data is gitignored (`cases/*/data/*`).
