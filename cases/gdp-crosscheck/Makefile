# GDP cross-check. Proposal: docs/proposal-gdp-crosscheck.md
# Order matters: ingest and coverage first (no comparison with GDP is computed), then the
# pass marks are fixed in pipeline/config.py and committed (the pre-registration), then checks.
# Runs on the research VM, never the laptop or the web server.

PY := uv run python pipeline

.PHONY: help official indicators portwatch extra coverage

help:
	@echo "official    BPS GDP and provincial GDP, quarterly, both sides -> data/official/"
	@echo "indicators  BPS indicator tables (ports, factory output, electricity, mining, spending) -> data/indicators/"
	@echo "portwatch   IMF PortWatch daily port calls and cargo, Indonesian ports -> data/indicators/portwatch.parquet"
	@echo "extra       Susenas spending by province, UN Comtrade partner trade -> data/indicators/"
	@echo "coverage    what each series covers: years, gaps, breaks; compares NOTHING with GDP -> data/coverage.json"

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
