#!/usr/bin/env bash
# LiCSAR + LiCSBAS queue, one job at a time (the VM's memory allows no overlap): for each frame, fetch the
# clipped windows, run LiCSBAS 02-15, then the HISTORY velocity step. Phase-1 sites first. A frame whose working
# space does not fit (disk_guard.py) is deferred and retried after the others, so one large frame cannot stall
# the rest.
cd "$(dirname "$0")"
PY=../.venv/bin/python
Q=("jakarta 98A" "jakarta 47D" "semarang_demak 127A" "semarang_demak 76D" "manila 32D"
   "surabaya 54A" "surabaya 3D" "bandung 98A" "bandung 149D" "pekalongan 25A")
D=../data/licsbas
while pgrep -f "[l]icsar_fetch.py|[l]icsbas_run.py" > /dev/null; do sleep 60; done
run_frame() {   # $1 site $2 track $3 block(1)/try(0)
  local P="$D/$1_$2"; mkdir -p "$P"
  grep -q '"completed"' "$P/run_stats.json" 2>/dev/null && touch "$P/licsbas.done"
  if [ ! -e "$P/licsbas.done" ] && [ ! -e "$P/run_stats.json" ]; then     # a frame already under way has its space
    while g=$($PY disk_guard.py "$1" "$2" 2>/dev/null); [ "$g" != "OK" ]; do
      echo "$(date -u +%FT%TZ) $1 $2 $g"; [ "$3" = 0 ] && return 2; sleep 900; done
  fi
  if [ ! -e "$P/fetch.done" ]; then
    echo "$(date -u +%FT%TZ) fetch $1 $2"
    if nice -n 10 $PY -W ignore licsar_fetch.py "$1" "$2" --workers 6 > "$P/fetch.log" 2>&1; then touch "$P/fetch.done"; else echo "fetch failed $1 $2"; return 1; fi
  fi
  if [ ! -e "$P/licsbas.done" ]; then
    echo "$(date -u +%FT%TZ) licsbas $1 $2"
    if $PY -W ignore licsbas_run.py "$1" "$2" > "$P/licsbas.log" 2>&1; then touch "$P/licsbas.done"; else echo "licsbas failed $1 $2"; return 1; fi
  fi
  if [ ! -e "$P/velocity.done" ]; then
    echo "$(date -u +%FT%TZ) velocity $1 $2"
    if nice -n 10 $PY -W ignore velocity.py licsbas "$1" "$2" > "$P/velocity.log" 2>&1; then touch "$P/velocity.done"; else echo "velocity failed $1 $2"; fi
    nice -n 10 $PY -W ignore coverage.py > ../data/coverage.log 2>&1 || echo "coverage refresh failed"   # keep the record current
  fi
}
deferred=()
for s in "${Q[@]}"; do set -- $s; run_frame "$1" "$2" 0; [ $? = 2 ] && deferred+=("$s"); done
for s in "${deferred[@]}"; do set -- $s; echo "$(date -u +%FT%TZ) deferred frame $1 $2: waiting for disk"; run_frame "$1" "$2" 1; done
echo "$(date -u +%FT%TZ) queue finished"
