# Season track: shared helpers for the chains. Every step's exit status is logged; a failed or killed step
# (an OOM kill exits 137) stops the chain with a STOP line, so nothing passes silently.
PY=~/venvs/season/bin/python
L=~/locks/heavy.lock
export OMP_NUM_THREADS=1
log() { echo "$(date -u +%FT%TZ) $*"; }
run() {
  log "start: $*"
  "$@"
  local rc=$?
  log "exit $rc: $*"
  if [ $rc -ne 0 ]; then log "STOP: step failed (exit $rc)"; exit $rc; fi
}
heavy() { run flock $L /usr/bin/time -f "  step took %e s, peak %M KB" "$PY" -I "$@"; }
light() { run "$PY" -I "$@"; }
