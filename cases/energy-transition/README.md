# Energy Transition, Measured

Where is Indonesia's energy transition actually happening? Province by province: clean power built,
coal burned (captive coal at the nickel parks included), people connected, and how much each region
depends on fossil revenue. Only free, republishable data: satellite measurements and open official
statistics.

Plan: `docs/proposal-energy-transition.md` (checks G-T1 to G-T8 and their pass marks fixed before any
data was loaded, commits 3c5748e and 87e2f0f; these IDs predate the 2026-11-01 history clean-up, see
`github-mirror/commit-map-2026-11-01.txt`). Pages: `/electric-car/` (the story), `/electric-car/data/` (the
study's other tools), `/electric-car/article/`. The old `/energy/` addresses forward.

The story has two sources of its own, neither part of the order below, and both run on the laptop:
`pipeline/car.py` (quoted facts about owning an electric car, each checked word for word against a saved
copy in `data/raw/sources/`, plus our sums) writes `web/src/data/car.json`; `pipeline/efficiency.py` (the
energy proof, plan and pass marks in `docs/energy-transition/efficiency-proof.md`, raw records in
`data/raw/efficiency/`) reads it and writes `web/src/data/efficiency.json`. Run them in that order, with
`python3 -I`.

The order is fixed:

1. `make official trackers satellite existing` loads the data, and `make coverage` records what each
   table covers. Nothing is compared at this stage.
2. `pipeline/config.py` holds the checks and pass marks from the plan; `pipeline/definitions.py` says how
   each is computed, each entry timed before the check it affects runs.
3. `make freeze` fingerprints the code and every raw input (`data/freeze.json`, a dated history).
4. `make layers checks index robustness descriptive` computes the source values, checks G-T1 to G-T7, the
   index (which uses G-T1 and G-T2), check G-T8 on the index, and the two descriptive comparisons;
   `make validate` joins the checks into `data/stats.json`, refusing anything computed since a different freeze.
   `make after` adds figures written after the results (they decide nothing), and `make export` lays the
   records out for the pages.

A failed check is published as failed, with what it rules out. No page says a plant, a company, a
province or an agency broke a rule.

Runs on the research VM. Data is gitignored (`cases/*/data/*`).
