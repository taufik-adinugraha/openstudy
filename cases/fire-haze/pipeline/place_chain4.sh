#!/usr/bin/env bash
# The place track's last run script (2026-10-22): PR-5 (the season track's Drought Code table is published), then
# archive the processed raw downloads and delete the regenerable intermediate.
#   bash cases/fire-haze/pipeline/place_chain4.sh > ~/logs/place/chain4.log 2>&1
set -uo pipefail
cd "$HOME/demo-lab" || exit 1
echo $$ > "$HOME/logs/place/chain4.pid"
say() { echo "$(date +%T) $*"; }
say "pr5 start"
flock "$HOME/locks/heavy.lock" env OMP_NUM_THREADS=1 "$HOME/venvs/place/bin/python" -I \
  cases/fire-haze/pipeline/place_pr5.py check > "$HOME/logs/place/pr5.log" 2>&1
say "pr5 end -> $?"
ops/archive-gcs --remove-local cases/fire-haze/data/raw/place/osm cases/fire-haze/data/raw/place/gfa 2>&1 \
  | grep -E "checked|deleted|rror"
rm -f cases/fire-haze/data/place_work/gaveau2019.gpkg
say "archived osm and gfa; deleted gaveau2019.gpkg"
