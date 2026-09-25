# Rice Season Watch (cases/rice-asean, slug riceasean).
# Run on the research VM, never the laptop. Phase A loaded the data; phase B runs the checks
# registered in pipeline/config.py (GATES, commit 2ca6679) after `make freeze`.

PY := uv run python pipeline

.PHONY: help boundaries chirps daily prelim nesea paddy units series onset radar cnn official enso coverage all \
	agency sown freeze checks validate monitor live export hero

help:
	@echo "boundaries  geoBoundaries units per region (+ Java from el-nino-rice) -> data/units.parquet, units.json"
	@echo "chirps      5-day CHIRPS v3 final over the four new boxes, 1981 to now -> data/chirps_pentad/ (resumable)"
	@echo "daily       daily CHIRPS v3 final (rnl) over the four new boxes -> data/chirps_daily/ (resumable)"
	@echo "prelim      preliminary pentads and days after the last final ones, all five boxes -> data/chirps_prelim/"
	@echo "nesea       NESEA-Rice10 2019 tiles (curl default UA; md5 checked) -> data/raw/nesea/"
	@echo "paddy       paddy hectares per CHIRPS cell per region -> data/paddy/<region>.npz"
	@echo "units       which cells each unit covers, and how much -> data/unit_cells.parquet"
	@echo "series      unit rainfall: pentad, dasarian, daily (paddy-weighted, area fallback) -> data/series/"
	@echo "onset       onset per unit and season: each country's rule + BMKG's -> data/onset/"
	@echo "radar       Sentinel-1 RTC pilot windows, paddy pixels, VV/VH per orbit -> data/radar/"
	@echo "cnn         can the rice case's CNN run on CPU? (inference on a dummy batch only) -> data/cnn_cpu.json"
	@echo "official    official statistics (BPS, NSO VN, PPD, An Giang, PSA, OAE, CamStat) -> data/official/"
	@echo "enso        ONI, RONI, weekly Nino 3.4 -> data/enso/"
	@echo "coverage    what exists per source, unit and year -> data/coverage.json"
	@echo "agency      the agencies' own declared onset dates (PAGASA, TMD, Nam Bo) -> data/agency/"
	@echo "sown        season-to-date sown area transcribed from An Giang's monthly reports -> data/official/vnm_sown.*"
	@echo "freeze      fingerprint the analysis code and inputs -> data/freeze.json (a dated history)"
	@echo "checks      the ten registered checks (refuses unless the freeze matches) -> data/check_<id>.json"
	@echo "validate    every record against the freeze -> data/stats.json, web/public/data/stats.json"
	@echo "monitor     where the season stands now (descriptive) -> data/monitor.json"
	@echo "live        the daily job: Java's first calls -> data/live/ (and branch live/riceasean)"
	@echo "export      the view models for the three pages -> web/src/data/"
	@echo "hero        the dashboard's opening visual: rains-arriving frames, radar time-lapse video, home tile"

boundaries:
	$(PY)/boundaries.py

chirps:
	$(PY)/chirps_pentad.py

daily:
	$(PY)/chirps_daily.py

prelim:
	$(PY)/chirps_prelim.py

nesea:
	$(PY)/nesea.py

paddy:
	$(PY)/paddy.py

units:
	$(PY)/units.py

series:
	$(PY)/series.py

onset:
	$(PY)/onset.py

radar:
	$(PY)/radar.py

cnn:
	uv run --group cnn python pipeline/cnn_cpu.py

official:
	$(PY)/official.py

enso:
	$(PY)/enso.py

coverage:
	$(PY)/coverage.py

all: boundaries nesea paddy units series onset enso coverage

agency:
	$(PY)/agency_dates.py

sown:
	$(PY)/vn_sown.py

freeze:
	$(PY)/freeze.py $(NOTE)

checks:
	uv run --group cnn python pipeline/checks.py $(ONLY)

validate:
	$(PY)/validate.py

monitor:
	$(PY)/monitor.py

live:
	.venv/bin/python pipeline/live.py

export:
	$(PY)/export_web.py

hero:
	$(PY)/hero.py
