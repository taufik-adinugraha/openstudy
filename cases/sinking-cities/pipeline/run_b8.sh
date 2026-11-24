#!/usr/bin/env bash
# Amendment B8 (decisions.py): G-S5's LiCSAR runs again with LiCSBAS step 03's blank pixels kept and no delay subtracted,
# for the three phase-1 clause tracks, one after another; then G-S5 scored under B8 beside the first result.
# Run inside tmux on the research VM after run_checks.sh; log: ~/logs/sinking/b8.log.
set -u
cd "$(dirname "$0")"
PY=../.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for st in "jakarta 98A" "semarang_demak 127A" "semarang_demak 76D"; do
  echo "== $(date -u +%FT%TZ) B8 $st"
  # shellcheck disable=SC2086
  nice -n 10 $PY gs5_gacosmask.py $st || echo "!! $(date -u +%FT%TZ) B8 $st exited with an error"
done
echo "== $(date -u +%FT%TZ) B8 scoring"
nice -n 10 $PY checks.py run G-S5 --gs5-ts TS_GEOCml1M --variant B8
$PY checks.py summary
echo "== $(date -u +%FT%TZ) b8 done"
