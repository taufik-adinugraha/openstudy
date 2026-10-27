#!/usr/bin/env bash
# The place track's run order on the research VM, after the downloads (place_fetch.py) and the cleaned fire record
# (place_viirs.py). Heavy steps take ~/locks/heavy.lock one at a time; light ones run beside other tracks' work.
#   bash cases/fire-haze/pipeline/place_chain.sh  > ~/logs/place/chain.log 2>&1
set -uo pipefail
cd "$HOME/demo-lab" || exit 1
PY="$HOME/venvs/place/bin/python"
P=cases/fire-haze/pipeline
W=cases/fire-haze/data/place_work
export OMP_NUM_THREADS=1
# keep the exit status before $(date) runs: a command substitution resets $? (the first version logged 0 for a crash)
heavy() { echo "$(date +%T) start $*"; flock "$HOME/locks/heavy.lock" "$PY" -I "$@"; local rc=$?; echo "$(date +%T) end $* -> $rc"; }
light() { echo "$(date +%T) start $*"; nice -n 10 "$PY" -I "$@"; local rc=$?; echo "$(date +%T) end $* -> $rc"; }
wait_for() { while [ ! -e "$1" ]; do sleep 30; done; }

wait_for "$W/dadap_audit.json"
heavy $P/place_starts.py gfa
heavy $P/place_starts.py viirs
heavy $P/place_pr3.py
light $P/place_pp4.py b
wait_for "$W/osm_roads_info.txt"
heavy $P/place_tiles.py
light $P/place_pp3.py
light $P/place_pp4.py a
echo "$(date +%T) chain done"
