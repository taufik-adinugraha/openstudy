# air-asean · phase A: the station-day dataset. Run on the research VM, from this directory.
# Every stage caches what it fetched and is safe to rerun; `make all` runs them in order.
# No stage trains a model or scores one: the pre-registered checks come first (config.py / definitions.py).

PY := uv run python

.PHONY: all stations ground geoscf power fires static assemble coverage poll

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
