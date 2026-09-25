# Case K — El Niño and Indonesia's rice.  Proposal: docs/proposal-el-nino-rice.md
# The checks live in pipeline/config.py and were committed before any was evaluated.
# Run on the server, never the laptop.

PY := uv run python pipeline

.PHONY: help inputs freeze national chirps

help:
	@echo "inputs     copy/link the inputs other cases already hold -> data/inputs.json"
	@echo "freeze     fingerprint checks, code and inputs -> data/freeze.json (before any check)"
	@echo "national   descriptive: late, not only lost -> data/national.json"
	@echo "chirps     5-day CHIRPS over Java and Bali, 1981 to now -> data/chirps_pentad/ (resumable)"

inputs:
	$(PY)/ingest_existing.py

freeze:
	$(PY)/freeze.py

national:
	$(PY)/national.py

chirps:
	$(PY)/chirps_pentad.py
