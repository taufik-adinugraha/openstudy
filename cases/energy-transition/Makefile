# Energy Transition, Measured. Plan: docs/proposal-energy-transition.md
# Order matters: load and record coverage first (nothing is compared), then freeze, then layers, the index,
# the checks, validate and export. The pass marks are in pipeline/config.py from the plan (8ca994a, 63d3b67).
# Runs on the research VM, never the laptop or the web server.

PY := uv run python pipeline

.PHONY: help all official trackers satellite existing coverage freeze layers checks index robustness descriptive validate export

help:
	@echo "official   BPS tables, ESDM statistics books (2019, 2024), HEESI 2025, Ember, DJPK -> data/official/"
	@echo "trackers   Climate TRACE plants, GEM summaries, CREA's NOx table, CELIOS's scores, ESDM geoportal -> data/trackers/"
	@echo "satellite  TEMIS NO2 monthly, mine footprints, TZ-SAM solar, World Bank flares, boundaries -> data/satellite/"
	@echo "existing   the night-lights case's ledger, flare shares and boundaries, linked and hashed -> data/existing/"
	@echo "coverage   what each table covers; compares NOTHING -> data/coverage.json"
	@echo "freeze     fingerprint code and raw inputs BEFORE any check -> data/freeze.json"
	@echo "layers     NO2 at each source, lights, mines, flares and solar by province -> data/layers/"
	@echo "checks     checks G-T1..G-T7 (the index uses G-T1 and G-T2) -> data/check_<id>.json"
	@echo "index      the three pillars and exposure, 34 provinces -> data/index/"
	@echo "robustness check G-T8: does the ranking survive other weights -> data/check_G-T8.json"
	@echo "descriptive D-1 (readiness against results) and D-2 (three renewable shares) -> data/descriptive/"
	@echo "validate   every check into one record, refused if code or inputs moved since the freeze -> data/stats.json"
	@echo "export     what the three pages show -> web/src/data/*.json"
	@echo "all        everything above, in order"

all: official trackers satellite existing coverage freeze layers checks index robustness descriptive validate export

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

checks:
	$(PY)/checks.py

index:
	$(PY)/index.py

robustness:
	$(PY)/checks.py G-T8

descriptive:
	$(PY)/descriptive.py

validate:
	$(PY)/validate.py

export:
	$(PY)/export_web.py
