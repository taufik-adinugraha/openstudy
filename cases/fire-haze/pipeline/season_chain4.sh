#!/bin/bash
# Season track: AN-1 and AN-2 now (their primary, the July start, is complete), again once the June and August
# starts are in for 2012-2026 (secondary rows); AN-4a once the June start is in for all 46 seasons. Light: no lock.
set -eu
cd ~/demo-lab/cases/fire-haze/pipeline
PY=~/venvs/season/bin/python
S=~/demo-lab/cases/fire-haze/data/season/seasonal
export OMP_NUM_THREADS=1
have() { for f in "$@"; do [ -f "$S/$f.parquet" ] || return 1; done; }
echo "$(date -u +%FT%TZ) chain4: AN-1, AN-2 (primary complete)"
$PY -I season_an.py an12
june="seas_aso_m06_2017_2026_s4 seas_aso_m06_1981_2016_s4"
until have $june; do sleep 60; done
echo "$(date -u +%FT%TZ) chain4: AN-4a"
$PY -I season_an.py an4
until have $june seas_aso_m08_2017_2026_s4 seas_aso_m08_1981_2016_s4; do sleep 60; done
echo "$(date -u +%FT%TZ) chain4: AN-1, AN-2 with the June and August secondaries"
$PY -I season_an.py an12
echo "$(date -u +%FT%TZ) chain4 done"
