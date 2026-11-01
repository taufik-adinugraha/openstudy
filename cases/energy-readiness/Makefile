# Ready for the Energy Transition? Plan: docs/proposal-energy-readiness.md (committed c569ae5 before any data).
# Order matters: load and record coverage first (nothing is compared), then freeze, then check R-1 (which
# decides which village-census tables may be used), the index, checks R-2 to R-6, the descriptive
# comparisons, validate and export. Runs on the research VM, never the laptop or the web server.

PY := uv run python pipeline

.PHONY: help all official programmes trackers village coverage freeze census index checks descriptive validate export

help:
	@echo "official     BPS village-census books (national and provincial, 2021/2024/2025), BPS API series, BPK opinions, fiscal maps -> data/official/"
	@echo "programmes   ESDM solar street lights, counted by regency -> data/programmes/"
	@echo "trackers     CELIOS's published regency and province scores -> data/trackers/"
	@echo "village      Kemendesa Indeks Desa 2025, items 159 and 166 -> data/village/"
	@echo "coverage     what each table covers; compares NOTHING -> data/coverage.json"
	@echo "freeze       fingerprint code and inputs BEFORE any check -> data/freeze.json"
	@echo "census       check R-1: the free tables add up to BPS's printed totals -> data/check_R-1.json"
	@echo "index        indicators, one scale, pillars, overall, R-3 alternatives -> data/index/"
	@echo "checks       checks R-2 to R-6 -> data/check_<id>.json"
	@echo "descriptive  D-1 to D-3 -> data/descriptive/"
	@echo "validate     every check into one record, refused if code or inputs moved since the freeze -> data/stats.json"
	@echo "export       what the three pages show -> web/src/data/*.json"
	@echo "all          everything above, in order"

all: official programmes trackers village coverage freeze census index checks descriptive validate export

official:
	$(PY)/ingest_official.py

programmes:
	$(PY)/ingest_programmes.py

trackers:
	$(PY)/ingest_trackers.py

village:
	$(PY)/ingest_village.py

coverage:
	$(PY)/coverage.py

freeze:
	$(PY)/freeze.py

census:
	$(PY)/checks.py R-1

index:
	$(PY)/index.py

checks:
	$(PY)/checks.py R-2 R-3 R-4 R-5 R-6

descriptive:
	$(PY)/descriptive.py

validate:
	$(PY)/validate.py

export:
	$(PY)/export_web.py
