#!/bin/bash
# Season track: the second download stream, run after the CHIRPS fetch so the track never has more than two
# downloads at once (the EWDS fetcher is the other stream).
set -u
cd ~/demo-lab/cases/fire-haze/pipeline
PY=~/venvs/season/bin/python
export OMP_NUM_THREADS=1
while pgrep -f season_fetch_chirps.py > /dev/null; do sleep 30; done
echo "$(date -u +%FT%TZ) chain1 start"
F="--gcs-service-account-file $HOME/.config/gcp/openstudy-backup.json --gcs-bucket-policy-only"
rclone copy ":gcs:raw-data-open-study/cases/fire-haze/data/fwi_parts" ~/demo-lab/cases/fire-haze/data/season/case/fwi_parts $F && echo "fwi_parts restored"
$PY -I season_fetch_firms.py noaa20
$PY -I season_fetch_firms.py modis
$PY -I season_fetch_misc.py bom
$PY -I season_fetch_misc.py gfed5
echo "$(date -u +%FT%TZ) chain1 done"
