#!/usr/bin/env bash
# Access track (acc_): every remaining step in ONE hold of the shared heavy lock, then the light steps.
#   setsid nohup ~/demo-lab/cases/transport/pipeline/acc_chain.sh > ~/logs/acc/chain.log 2>&1 < /dev/null &
set -uo pipefail
cd "$HOME/demo-lab/cases/transport/pipeline"
PY="$HOME/venvs/acc/bin/python"
export OMP_NUM_THREADS=1
step() {  # step <fatal:1|0> <args...>
  local fatal=$1; shift
  echo "=== $(date -u +%FT%TZ) $*"
  if ! /usr/bin/time -f "    step took %e s, peak %M KB" "$PY" -I "$@"; then
    echo "=== $(date -u +%FT%TZ) FAILED: $*"
    [ "$fatal" = 1 ] && exit 1
  fi
}
exec 9>"$HOME/locks/heavy.lock"
echo "$(date -u +%FT%TZ) waiting for the heavy lock"
flock 9
echo "$(date -u +%FT%TZ) lock held"
step 1 acc_roads.py route_a
step 1 acc_roads.py route_b
step 1 acc_pt.py ttm_a main
step 1 acc_pt.py ttm_b main
step 0 acc_pt.py ttm_a mikro12
flock -u 9
echo "$(date -u +%FT%TZ) heavy steps done; lock released"
step 1 acc_fares.py
step 1 acc_measures.py
echo "$(date -u +%FT%TZ) CHAIN DONE"
