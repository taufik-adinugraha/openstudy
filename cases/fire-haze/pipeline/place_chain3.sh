#!/usr/bin/env bash
# The place track's third run script (2026-10-22): rerun PR-3 (its first run stopped on PRIMS records with
# coordinates outside Indonesia, before computing anything), then wait for place_chain.sh to finish.
#   bash cases/fire-haze/pipeline/place_chain3.sh <pid of place_chain.sh> > ~/logs/place/chain3.log 2>&1
set -uo pipefail
cd "$HOME/demo-lab" || exit 1
echo $$ > "$HOME/logs/place/chain3.pid"
MAIN_PID="$1"
say() { echo "$(date +%T) $*"; }
say "pr3 start"
flock "$HOME/locks/heavy.lock" env OMP_NUM_THREADS=1 "$HOME/venvs/place/bin/python" -I \
  cases/fire-haze/pipeline/place_pr3.py > "$HOME/logs/place/pr3.log" 2>&1
say "pr3 end -> $?"
while kill -0 "$MAIN_PID" 2>/dev/null; do sleep 60; done
say "place_chain.sh ended"
