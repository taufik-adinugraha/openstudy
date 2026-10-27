#!/usr/bin/env bash
# The place track's second run script (2026-10-22), beside place_chain.sh:
#  1. rebuild the OSM roads (the first build died on the Kalimantan append), which lets place_chain.sh go on;
#  2. wait for place_chain.sh to end; stop here if any of its steps failed;
#  3. archive the processed raw downloads and delete regenerable intermediates;
#  4. wait (at most 4 hours) for the season track's Drought Code table, then run PR-5.
#   bash cases/fire-haze/pipeline/place_chain2.sh <pid of place_chain.sh> > ~/logs/place/chain2.log 2>&1
set -uo pipefail
cd "$HOME/demo-lab" || exit 1
echo $$ > "$HOME/logs/place/chain2.pid"
MAIN_PID="$1"
PY="$HOME/venvs/place/bin/python"
P=cases/fire-haze/pipeline
W=cases/fire-haze/data/place_work
export OMP_NUM_THREADS=1
say() { echo "$(date +%T) $*"; }

say "osm start"
flock "$HOME/locks/heavy.lock" "$PY" -I $P/place_prep.py osm > "$HOME/logs/place/osm.log" 2>&1
say "osm end -> $?"
[ -s "$W/osm_roads_info.txt" ] || { say "osm_roads_info.txt missing; place_chain.sh would wait forever; stopping"; exit 1; }

while kill -0 "$MAIN_PID" 2>/dev/null; do sleep 60; done
say "place_chain.sh ended"
if grep -q -E -- "-> [1-9]" "$HOME/logs/place/chain.log"; then say "a place_chain.sh step failed; stopping"; exit 1; fi

ops/archive-gcs --remove-local cases/fire-haze/data/raw/place/osm cases/fire-haze/data/raw/place/gfa 2>&1 \
  | grep -E "checked|deleted|rror"
rm -f "$W/gaveau2019.gpkg"
say "archived osm and gfa; deleted gaveau2019.gpkg"

deadline=$(( $(date +%s) + 4 * 3600 ))
until [ -e cases/fire-haze/data/raw/shared/cems_dc_ffmc.done ]; do
  if [ "$(date +%s)" -gt "$deadline" ]; then say "Drought Code table not published after 4 h; PR-5 not run"; exit 2; fi
  sleep 600
  say "waiting for data/raw/shared/cems_dc_ffmc"
done
flock "$HOME/locks/heavy.lock" "$PY" -I $P/place_pr5.py check > "$HOME/logs/place/pr5.log" 2>&1
say "pr5 end -> $?"
say "chain2 done"
