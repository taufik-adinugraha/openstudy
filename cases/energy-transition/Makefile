# Energy Transition, Measured. Plan: docs/proposal-energy-transition.md
# Order matters: load and record coverage first (nothing is compared), then freeze, then layers, the index,
# the checks, validate and export. The pass marks are in pipeline/config.py from the plan (24b225b, e588bfb).
# Runs on the research VM, never the laptop or the web server.

PY := uv run python pipeline

.PHONY: help all official trackers satellite existing coverage freeze layers index checks validate export

help:
	@echo "official   BPS tables, ESDM statistics books (2019, 2024), HEESI 2025, Ember, DJPK -> data/official/"
	@echo "trackers   Climate TRACE plants, GEM summaries, CREA's NOx table, CELIOS's scores, ESDM geoportal -> data/trackers/"
	@echo "satellite  TEMIS NO2 monthly, mine footprints, TZ-SAM solar, World Bank flares, boundaries -> data/satellite/"
	@echo "existing   the night-lights case's ledger, flare shares and boundaries, linked and hashed -> data/existing/"
	@echo "coverage   what each table covers; compares NOTHING -> data/coverage.json"
	@echo "freeze     fingerprint code and raw inputs BEFORE any check -> data/freeze.json"
	@echo "layers     NO2 at each source, lights, mines, flares and solar by province -> data/layers/"
	@echo "index      the three pillars and exposure, 34 provinces -> data/index/"
	@echo "checks     the eight pre-registered checks G-T1..G-T8, and D-1, D-2 -> data/check_<id>.json"
	@echo "validate   every check into one record, refused if code or inputs moved since the freeze -> data/stats.json"
	@echo "export     what the three pages show -> web/src/data/*.json"
	@echo "all        everything above, in order"

all: official trackers satellite existing coverage freeze layers index checks validate export

official:
	$(PY)/ingest_official.py

trackers:
	$(PY)/ingest_trackers.py

satellite:
	$(PY)/ingest_satellite.py

existing:
	$(PY)/ingest_existing.py

coverage:
	$(PY)/coverage.py

freeze:
	$(PY)/freeze.py

layers:
	$(PY)/layers.py

index:
	$(PY)/index.py

checks:
	$(PY)/checks.py

validate:
	$(PY)/validate.py

export:
	$(PY)/export_web.py
