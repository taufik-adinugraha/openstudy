# Case K — El Niño and Indonesia's rice.  Proposal: docs/proposal-el-nino-rice.md
# The checks live in pipeline/config.py and were committed before any was evaluated.
# Run on the server, never the laptop.

PY := uv run python pipeline

.PHONY: help inputs freeze national chirps paddy regions onset mechanism calendar harvest public prelim outlook-onset outlook validate zom irrigation rainfed prices-fetch prices farmers export oni-bases hero

help:
	@echo "inputs     copy/link the inputs other cases already hold -> data/inputs.json"
	@echo "freeze     fingerprint checks, code and inputs -> data/freeze.json (before any check)"
	@echo "national   descriptive: late, not only lost -> data/national.json"
	@echo "chirps     5-day CHIRPS over Java and Bali, 1981 to now -> data/chirps_pentad/ (resumable)"
	@echo "public     weekly Nino 3.4, World Bank Thai 5%, ECB USD/IDR -> data/public.json"
	@echo "oni-bases  CPC ERSST v6 ONI and RONI, for sensitivities that decide nothing -> data/oni_bases.parquet"
	@echo "prelim     preliminary CHIRPS pentads after the last final one (provisional only) -> data/chirps_prelim/"
	@echo "paddy      paddy share of each CHIRPS cell, NESEA-Rice10 2019 -> data/paddy.npz"
	@echo "regions    which cells each Java/Bali regency covers -> data/regency_cells.parquet"
	@echo "onset      rains' start per regency and season, BMKG rule + 40 mm rule -> data/onset.parquet"
	@echo "zom        CHIRPS vs BMKG's NORMAL onset per zone (not G-K0; G-K0 stays pending) -> data/zom_check.json"
	@echo "mechanism  G-K1: late rains vs Nino 3.4, 1981-2025 -> data/check_G-K1.json"
	@echo "outlook-onset  the 2026/27 onset range per regency, appended as an issue -> data/outlook_onset_issues.json"
	@echo "outlook    G-K4: January-April forecast, backtested in pseudo-real time -> data/check_G-K4.json"
	@echo "validate   every check into one record, refused if code/inputs moved since the freeze -> data/stats.json"
	@echo "irrigation rain-fed share per regency, Kementan Satu Data 2019 -> data/irrigation.parquet"
	@echo "rainfed    G-K3b: steeper where rain-fed? -> data/check_G-K3b.json"
	@echo "prices-fetch  PIHPS daily national rice prices -> data/raw/pihps/ (not republished)"
	@echo "prices     G-K5 + R-K1: world price vs domestic harvest in the 2023-24 rise -> data/check_G-K5.json"
	@echo "farmers    G-K6: real rice revenue 2024 vs 2018-22, irrigated- vs rain-fed-dominant provinces -> data/check_G-K6.json"
	@echo "calendar   G-K2: was the 2023/24 harvest later? -> data/check_G-K2.json"
	@echo "harvest    G-K3a: late rains and crop-year harvested area, the panel -> data/check_G-K3a.json"
	@echo "export     the records the three pages read -> web/src/data/*.json, web/public/data/* (after validate)"
	@echo "hero       presentation, not a check: OISST weekly Pacific + CHIRPS Java frames -> web/src/data/hero.json,"
	@echo "           web/public/data/hero/*, openstudy/public/tiles/elnino.svg (outside the freeze fingerprint)"

inputs:
	$(PY)/ingest_existing.py

freeze:
	$(PY)/freeze.py

national:
	$(PY)/national.py

chirps:
	$(PY)/chirps_pentad.py

paddy:
	$(PY)/paddy.py

regions:
	$(PY)/regions.py

onset:
	$(PY)/onset.py

mechanism:
	$(PY)/mechanism.py

calendar:
	$(PY)/calendar_shift.py

harvest:
	$(PY)/harvest.py

public:
	$(PY)/ingest_public.py

prelim:
	$(PY)/chirps_prelim.py

outlook-onset:
	$(PY)/onset_outlook.py

outlook:
	$(PY)/outlook.py

validate:
	$(PY)/validate.py

zom:
	$(PY)/zom_check.py

irrigation:
	$(PY)/irrigation.py

rainfed:
	$(PY)/rainfed.py

prices-fetch:
	$(PY)/prices.py fetch

prices:
	$(PY)/prices.py

farmers:
	$(PY)/farmers.py

export:
	$(PY)/export_web.py

oni-bases:
	$(PY)/ingest_oni_bases.py

hero:
	$(PY)/presentation/hero.py
