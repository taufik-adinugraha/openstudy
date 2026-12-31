# GDP cross-check. Proposal: docs/proposal-gdp-crosscheck.md
# Order matters: ingest and coverage first (no comparison with GDP is computed), then the
# pass marks are fixed in pipeline/config.py and committed (the pre-registration, 5ab3780),
# then `freeze` fingerprints code and inputs, then `checks`, `validate`, `export`.
# Runs on the research VM, never the laptop or the web server.

PY := uv run python pipeline

.PHONY: help official indicators portwatch extra comtrade-partners coverage timeline freeze checks validate export

help:
	@echo "official    BPS GDP and provincial GDP, quarterly, both sides -> data/official/"
	@echo "indicators  BPS indicator tables (ports, factory output, electricity, mining, spending) -> data/indicators/"
	@echo "portwatch   IMF PortWatch daily port calls and cargo, Indonesian ports -> data/indicators/portwatch.parquet"
	@echo "extra       Susenas spending by province, UN Comtrade partner trade -> data/indicators/"
	@echo "comtrade-partners  Indonesia's exports by partner (G-G7 sensitivity only; added after review) -> data/indicators/"
	@echo "timeline    when each input was loaded, the rules committed and the freeze made -> data/timeline.json"
	@echo "coverage    what each series covers: years, gaps, breaks; compares NOTHING with GDP -> data/coverage.json"
	@echo "freeze      fingerprint code, pass marks, caveats and raw inputs BEFORE any check -> data/freeze.json"
	@echo "checks      the eight pre-registered checks G-G1..G-G8 + PortWatch panel -> data/check_<id>.json"
	@echo "validate    every check into one record, refused if code/inputs moved since the freeze -> data/stats.json"
	@echo "export      what the three pages show -> web/src/data/*.json"

official:
	$(PY)/ingest_official.py

indicators:
	$(PY)/ingest_indicators.py

portwatch:
	$(PY)/portwatch.py

coverage:
	$(PY)/coverage.py

extra:
	$(PY)/ingest_extra.py

comtrade-partners:
	$(PY)/ingest_extra.py partners

timeline:
	$(PY)/timeline.py

freeze:
	$(PY)/freeze.py

checks:
	$(PY)/checks.py

validate:
	$(PY)/validate.py

export:
	$(PY)/export_web.py
