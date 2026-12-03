#!/usr/bin/env bash
# Amendment A4's fourth run of M-B (a), M-C and M-E, on the laptop (8 GB, shared) as its only heavy job.
#   nohup cases/transport/pipeline/acc_a4.sh > cases/transport/data/acc/a4/run.log 2>&1 < /dev/null &
# Before each step: no video render running, at least 15% memory free, more than 4 GB of disk free; otherwise it waits
# (up to an hour) and then stops. While a step runs, a watchdog stops the run if free disk falls under 4 GB.
# JVM heap capped (ACC_HEAP, default 2000M, as the earlier runs on the VM); R5 sees at most 6 processors; r5py's
# origins in 3 Python threads; each network's r5py cache files are deleted once it is built (acc_a3_pt.network).
# Each finished step leaves its outputs in data/acc/a4/, and a rerun skips what is done.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
PY="$HOME/venvs/acc/bin/python"
W="$HERE/../data/acc/a4"
mkdir -p "$W"
unset CONDA_PREFIX CONDA_DEFAULT_ENV CONDA_PYTHON_EXE CONDA_EXE CONDA_SHLVL CONDA_PROMPT_MODIFIER
export JAVA_HOME="/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"
export PATH="$JAVA_HOME/bin:$PATH"
export OMP_NUM_THREADS=1
export JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=6"
export ACC_HEAP="${ACC_HEAP:-2000M}" ACC_THREADS="${ACC_THREADS:-3}"
MIN_FREE_KB=$((4 * 1024 * 1024))

free_kb() { df -k "$W" | tail -1 | awk '{print $4}'; }
mem_free_pct() { memory_pressure | awk -F': ' '/free percentage/ {gsub("%","",$2); print $2}'; }
render_running() { pgrep -f "hyperframes render|chrome-headless-shell|ffmpeg" >/dev/null; }

guard() {
  local waited=0
  while render_running || [ "$(mem_free_pct)" -lt 15 ] || [ "$(free_kb)" -le $((MIN_FREE_KB + 512 * 1024)) ]; do
    if [ $waited -ge 3600 ]; then echo "=== $(date -u +%FT%TZ) STOP: laptop not free for an hour"; exit 2; fi
    echo "    waiting: render=$(render_running && echo yes || echo no) mem_free=$(mem_free_pct)% disk_free_kb=$(free_kb)"
    sleep 60; waited=$((waited + 60))
  done
}

step() {  # step <name> <done-file or -> <script.py> [args]
  local name=$1 done=$2; shift 2
  if [ "$done" != "-" ] && [ -e "$done" ]; then echo "=== $name: already done"; return 0; fi
  guard
  echo "=== $(date -u +%FT%TZ) $name (disk free $(( $(free_kb) / 1024 )) MB, memory free $(mem_free_pct)%)"
  nice -n 10 /usr/bin/time -l "$PY" -I "$@" 2> >(tee "$W/time_$name.txt" >&2) &
  local pid=$!
  while kill -0 $pid 2>/dev/null; do
    if [ "$(free_kb)" -le $MIN_FREE_KB ]; then
      echo "=== $(date -u +%FT%TZ) STOP: free disk under 4 GB during $name"; pkill -P $pid; kill $pid; exit 3
    fi
    sleep 20
  done
  wait $pid; local rc=$?
  grep -E "maximum resident set size|real" "$W/time_$name.txt" | sed 's/^/    /'
  if [ $rc -ne 0 ]; then echo "=== $(date -u +%FT%TZ) FAILED: $name"; exit 1; fi
}

step pt_buses20 "$W/pt_buses20.parquet"      acc_a4_pt.py
step fares      "$W/fares.parquet"           acc_a4_fares.py
step measures   -                            acc_a4_measures.py
echo "=== $(date -u +%FT%TZ) A4 RUN DONE"
