# Rice Season Watch (cases/rice-asean, slug riceasean). Phase A: data only.
# Run on the research VM, never the laptop. No check is computed in phase A: the checks and
# their pass marks are written into pipeline/config.py (GATES) and committed before phase B.

PY := uv run python pipeline

.PHONY: help boundaries chirps daily prelim nesea paddy units series onset radar cnn official enso coverage all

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
