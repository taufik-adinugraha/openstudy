#!/usr/bin/env bash
# Scoring run of G-S1..G-S6 and G-S9 (checks.py), one step after another, after run_gs5.sh has finished.
# Run inside tmux on the research VM; log: ~/logs/sinking/checks.log. One heavy job at a time.
#  1. Jakarta's HISTORY vertical by the registered code: LiCSAR's E/U unit vectors (velocity.py licsbas-units),
#     then decompose.py (47D has a gap year in 2024, so the field is 98A's one-look vertical).
#  2. Ohenhen 2026's Java points for Jakarta's and Pekalongan's boxes (deposits.py, Zenodo byte ranges).
#  3. checks.py inputs (metadata only), then the checks, then the summary.
set -eu
cd "$(dirname "$0")"
PY=../.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "== $(date -u +%FT%TZ) prerequisites"
nice -n 10 $PY velocity.py licsbas-units jakarta 98A
nice -n 10 $PY velocity.py licsbas-units jakarta 47D
nice -n 10 $PY decompose.py jakarta 98A 47D history
$PY deposits.py jakarta pekalongan
nice -n 10 $PY checks.py inputs
echo "== $(date -u +%FT%TZ) checks"
IDS="$*"
[ -z "$IDS" ] && IDS="G-S1 G-S2 G-S3 G-S4 G-S6 G-S9 G-S5"
# shellcheck disable=SC2086
nice -n 10 $PY checks.py run $IDS
$PY checks.py summary
echo "== $(date -u +%FT%TZ) checks done"
