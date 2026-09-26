#!/usr/bin/env bash
# LiCSAR + LiCSBAS queue (phase 1 first). A fetch loop runs at most one frame ahead of the LiCSBAS loop,
# so at most two frames are on disk; both pause while free disk is under 6 GB.
# Markers per frame in data/licsbas/<site>_<track>/: fetch.done, licsbas.done (or *.failed).
cd "$(dirname "$0")"
PY=../.venv/bin/python
Q=("jakarta 98A" "jakarta 47D" "semarang_demak 127A" "semarang_demak 76D" "manila 32D"
   "surabaya 54A" "surabaya 3D" "bandung 98A" "bandung 149D")
D=../data/licsbas
free_gb() { df --output=avail -BG / | tail -1 | tr -dc 0-9; }
wait_disk() { while [ "$(free_gb)" -lt 6 ]; do echo "$(date -u +%FT%TZ) waiting: disk $(free_gb) GB" ; sleep 600; done; }
fetch_loop() {
  for i in "${!Q[@]}"; do
    set -- ${Q[$i]}
    if [ "$i" -ge 2 ]; then set -- ${Q[$((i-2))]}; P="$D/$1_$2"; while [ ! -e "$P/licsbas.done" ] && [ ! -e "$P/licsbas.failed" ] && [ ! -e "$P/fetch.failed" ]; do sleep 300; done; set -- ${Q[$i]}; fi
    wait_disk
    mkdir -p "$D/$1_$2"
    [ -e "$D/$1_$2/fetch.done" ] && continue
    echo "$(date -u +%FT%TZ) fetch $1 $2"
    if nice -n 10 $PY -W ignore licsar_fetch.py "$1" "$2" --workers 6 > "$D/$1_$2/fetch.log" 2>&1; then touch "$D/$1_$2/fetch.done"; else touch "$D/$1_$2/fetch.failed"; fi
  done
}
licsbas_loop() {
  for s in "${Q[@]}"; do
    set -- $s; P="$D/$1_$2"
    while [ ! -e "$P/fetch.done" ] && [ ! -e "$P/fetch.failed" ]; do sleep 120; done
    [ -e "$P/fetch.failed" ] && continue
    [ -e "$P/licsbas.done" ] && continue
    wait_disk
    echo "$(date -u +%FT%TZ) licsbas $1 $2"
    if $PY -W ignore licsbas_run.py "$1" "$2" > "$P/licsbas.log" 2>&1; then touch "$P/licsbas.done"; else touch "$P/licsbas.failed"; fi
  done
}
fetch_loop > "$D/fetch_queue.log" 2>&1 &
licsbas_loop > "$D/licsbas_queue.log" 2>&1
wait
echo "$(date -u +%FT%TZ) queue finished" >> "$D/licsbas_queue.log"
