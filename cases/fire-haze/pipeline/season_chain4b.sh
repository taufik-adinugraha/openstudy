#!/bin/bash
# Season track: AN-4a once the June start is in for all 46 seasons; AN-1 and AN-2 again once the June and August
# starts are in for 2012-2026 (their secondary rows). Light steps: no lock.
cd ~/demo-lab/cases/fire-haze/pipeline
. ./season_steps.sh
S=~/demo-lab/cases/fire-haze/data/season/seasonal
have() { for f in "$@"; do [ -f "$S/$f.parquet" ] || return 1; done; }
june="seas_aso_m06_2017_2026_s4 seas_aso_m06_1981_2016_s4"
until have $june; do sleep 60; done
light season_an.py an4
until have $june seas_aso_m08_2017_2026_s4 seas_aso_m08_1981_2016_s4; do sleep 60; done
light season_an.py an12
log "chain4b done"
