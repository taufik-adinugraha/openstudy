#!/usr/bin/env bash
# LiCSAR + LiCSBAS queue, one job at a time (the VM's memory allows no overlap): for each frame, fetch the
# clipped windows, run LiCSBAS 02-15, then the HISTORY velocity step, then refresh the coverage record.
# Phase-1 frames come first; a phase-1 frame whose working space does not fit (disk_guard.py keeps 3 GB free)
# waits, and another phase-1 frame may go ahead of it. Phase-2 frames start only when every phase-1 frame is
# done, so they never take disk space a phase-1 frame is waiting for. A failed phase-1 frame stops the queue.
cd "$(dirname "$0")"
PY=../.venv/bin/python
P1=("jakarta 98A" "jakarta 47D" "semarang_demak 127A" "semarang_demak 76D" "manila 32D")
P2=("surabaya 54A" "surabaya 3D" "bandung 98A" "bandung 149D" "pekalongan 25A")
D=../data/licsbas
while pgrep -f "[l]icsar_fetch.py|[l]icsbas_run.py" > /dev/null; do sleep 60; done
run_frame() {   # $1 site $2 track $3 block(1)/try(0); returns 0 done, 1 failed, 2 waiting for disk
  local P="$D/$1_$2"; mkdir -p "$P"
  grep -q '"completed"' "$P/run_stats.json" 2>/dev/null && touch "$P/licsbas.done"
  [ -e "$P/velocity.done" ] && return 0
  if [ ! -e "$P/licsbas.done" ] && [ ! -e "$P/run_stats.json" ]; then     # a frame already under way has its space
    while g=$($PY disk_guard.py "$1" "$2" 2>/dev/null); [ "$g" != "OK" ]; do
      [ "$3" = 0 ] && { echo "$(date -u +%FT%TZ) $1 $2 $g"; return 2; }; sleep 900; done
  fi
  if [ ! -e "$P/fetch.done" ]; then
    echo "$(date -u +%FT%TZ) fetch $1 $2"
    if nice -n 10 $PY -W ignore licsar_fetch.py "$1" "$2" --workers 6 > "$P/fetch.log" 2>&1; then touch "$P/fetch.done"; else echo "fetch failed $1 $2"; return 1; fi
  fi
  if [ ! -e "$P/licsbas.done" ]; then
    echo "$(date -u +%FT%TZ) licsbas $1 $2"
    if $PY -W ignore licsbas_run.py "$1" "$2" > "$P/licsbas.log" 2>&1; then touch "$P/licsbas.done"; else echo "licsbas failed $1 $2"; return 1; fi
  fi
  echo "$(date -u +%FT%TZ) velocity $1 $2"
  if nice -n 10 $PY -W ignore velocity.py licsbas "$1" "$2" > "$P/velocity.log" 2>&1; then touch "$P/velocity.done"; else echo "velocity failed $1 $2"; return 1; fi
  nice -n 10 $PY -W ignore coverage.py > ../data/coverage.log 2>&1 || echo "coverage refresh failed"
  return 0
}
# A named list of frames, run in that order and blocking on disk, then exit (the Java north-coast study,
# 2026-10-16): run_licsar_serial.sh "jakarta 47D" "semarang_demak 76D" ...  With WAIT_FOR=<file>, start only
# once that file exists and no film render is running (the VM renders films too); with LAYERS=<sites>, build
# those sites' static layers first (phase-2 sites have none yet).
if [ "$#" -gt 0 ]; then
  FR=("$@")
  if [ -n "${WAIT_FOR:-}" ]; then
    echo "$(date -u +%FT%TZ) waiting for $WAIT_FOR and the end of any film render"
    while [ ! -e "$WAIT_FOR" ] || pgrep -f "[h]yperframes render" > /dev/null; do sleep 120; done
  fi
  if [ -n "${LAYERS:-}" ]; then
    echo "$(date -u +%FT%TZ) static layers for $LAYERS"
    nice -n 10 $PY -W ignore static_layers.py --sites "$LAYERS" natural_earth ghsl io_lulc gedtm30 worldpop osm_industrial open_buildings >> ../data/static_layers_amended.log 2>&1 || echo "static layers failed for $LAYERS"
  fi
  # A frame that fails is tried once more (every step resumes where it stopped), then marked gaveup and left: the next frame
  # goes ahead. One frame's trouble must never leave the VM idle (Semarang-Demak 76D, 2026-10-16, stopped this queue and
  # nothing ran for four days). queue_supervisor.sh restarts whatever is left and reports the gaveup frames.
  failed=()
  for s in "${FR[@]}"; do
    set -- $s; rc=1; n=0
    while [ $rc -ne 0 ] && [ $n -lt 2 ]; do
      n=$((n + 1)); run_frame "$1" "$2" 1; rc=$?
      [ $rc -ne 0 ] && echo "$(date -u +%FT%TZ) $1 $2 failed (attempt $n of 2)"
    done
    if [ $rc -ne 0 ]; then failed+=("$1 $2"); date -u +%FT%TZ > "$D/$1_$2/gaveup"; fi
  done
  [ ${#failed[@]} -gt 0 ] && { echo "$(date -u +%FT%TZ) named frames finished, given up on: ${failed[*]}"; exit 1; }
  echo "$(date -u +%FT%TZ) named frames finished: ${FR[*]}"
  exit 0
fi
pending=("${P1[@]}")
while [ ${#pending[@]} -gt 0 ]; do
  next=()
  for s in "${pending[@]}"; do
    set -- $s; run_frame "$1" "$2" 0; rc=$?
    [ $rc = 1 ] && { echo "$(date -u +%FT%TZ) queue stopped: phase-1 frame $1 $2 failed"; exit 1; }
    [ $rc = 2 ] && next+=("$s")
  done
  pending=("${next[@]}")
  if [ ${#pending[@]} -gt 0 ]; then
    echo "$(date -u +%FT%TZ) phase-1 frames waiting for disk: ${pending[*]}; phase-2 frames held"; sleep 1800
  fi
done
echo "$(date -u +%FT%TZ) phase-1 frames done; phase-2 frames may start"
# layers held back so far: the Mekong's buildings (phase 1, about 1.8 GB), then the phase-2 sites' layers
nice -n 10 $PY -W ignore static_layers.py open_buildings --sites mekong >> ../data/static_layers_amended.log 2>&1
nice -n 10 $PY -W ignore static_layers.py --sites pekalongan,hanoi,phnom_penh natural_earth ghsl io_lulc gedtm30 worldpop osm_industrial open_buildings >> ../data/static_layers_amended.log 2>&1
for s in "${P2[@]}"; do set -- $s; run_frame "$1" "$2" 1; done
echo "$(date -u +%FT%TZ) queue finished"
