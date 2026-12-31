# air-asean · phase A: the station-day dataset. Run on the research VM, from this directory.
# Every stage caches what it fetched and is safe to rerun; `make all` runs them in order.
# Phase B (models, checks, pages) follows the pre-registration in config.py (commit df1b375) and the
# decisions in definitions.py. Order matters: `points` builds the last input, `freeze` fingerprints the
# analysis code and inputs, then `fit`, `checks`, `validate` and `export`. fit and checks refuse to run
# unless the fingerprint equals the latest freeze. `dev` runs the same code on a synthetic table only.

PY := uv run python

.PHONY: all stations ground geoscf power fires static assemble coverage poll points freeze fit checks validate live export dev phase-b

all: stations ground geoscf power fires static assemble coverage

stations:   ## OpenAQ inventory -> data/stations.parquet (country/city from coordinates)
	$(PY) stations.py

ground:     ## OpenAQ /sensors/{id}/days per sensor-year -> data/ground_days.parquet (>= 18 h days)
	$(PY) ground.py

geoscf:     ## GEOS-CF v1+v2 replay, station cells only -> data/geoscf_days.parquet
	$(PY) geoscf.py all

power:      ## NASA POWER daily point API -> data/power_days.parquet
	$(PY) power.py

fires:      ## FIRMS VIIRS S-NPP (country files 2018-24, SP API 2025-26H1, NRT after) -> data/fire_days.parquet
	$(PY) fires.py all

static:     ## DEM, WorldCover, WorldPop, GHSL, coast -> data/static.parquet
	$(PY) static.py

assemble:   ## join everything -> data/station_days.parquet + data/data_dictionary.json
	$(PY) assemble.py

coverage:   ## counts only -> data/coverage.json
	$(PY) coverage.py

poll:       ## hourly archive of the live-only feeds (cron runs this with the system python)
	python3 poll_live.py

# ── phase B ────────────────────────────────────────────────────────────────────────────────
points:     ## predictors at Phnom Penh's centre for the dashboard window (no monitor there) -> data/points/
	$(PY) points.py

freeze:     ## fingerprint analysis code + inputs BEFORE any model is fitted on real rows -> data/freeze.json
	$(PY) freeze.py $(NOTE)

fit:        ## the ladder M0/M1/M2, the 80% range, the unlike-training score, NO2 -> data/model/
	$(PY) fit.py

checks:     ## G-A1..G-A10, the chosen model, the ladder, the dashboard rows -> data/check_<id>.json ...
	$(PY) checks.py $(if $(NOTE),--note "$(NOTE)")

validate:   ## every check into one record, refused if code/inputs moved since the freeze -> data/stats.json
	$(PY) validate.py

live:       ## the polled live feeds as daily means, for display only (not in the freeze) -> data/live_days.json
	$(PY) live_days.py

export:     ## what the three pages show -> ../web/src/data/*.json
	$(PY) export_web.py

dev:        ## the same fit and checks on a synthetic table (writes data/dev/ only)
	$(PY) fit.py --synthetic && $(PY) checks.py --synthetic

phase-b: fit checks validate live export
