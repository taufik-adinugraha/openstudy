#!/bin/bash
# Season track: the prevention checks, once the 2026 intermediate DC/FFMC is in. A smoke test (3 resamples, scratch
# output) runs first so a code fault cannot surface only after a long bootstrap. Only PR-1 is heavy (lock).
set -eu
cd ~/demo-lab/cases/fire-haze/pipeline
PY=~/venvs/season/bin/python
L=~/locks/heavy.lock
W=~/demo-lab/cases/fire-haze/data/season
export OMP_NUM_THREADS=1
while [ ! -f $W/hist/hist_dcffmc_2026_intermediate.parquet ]; do sleep 60; done
echo "$(date -u +%FT%TZ) chain3: build dc"
$PY -I season_build_dc.py
echo "$(date -u +%FT%TZ) chain3: smoke PR-2/PR-4"
mkdir -p $W/smoke
SEASON_NBOOT=3 SEASON_CHECKS=$W/smoke $PY -I season_pr.py pr24
echo "$(date -u +%FT%TZ) chain3: PR-2, PR-4"
$PY -I season_pr.py pr24
echo "$(date -u +%FT%TZ) chain3: smoke PR-1"
SEASON_NBOOT=3 SEASON_CHECKS=$W/smoke flock $L $PY -I season_pr.py pr1
echo "$(date -u +%FT%TZ) chain3: PR-1"
flock $L $PY -I season_pr.py pr1
echo "$(date -u +%FT%TZ) chain3 done"
