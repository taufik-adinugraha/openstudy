#!/usr/bin/env bash
# Access track (acc_): run several heavy steps inside ONE hold of the shared lock, in order, stopping at the first
# failure. Each argument is a step: "<script.py> [args]" or "ENV=VAL <script.py> [args]".
#   setsid nohup ~/demo-lab/cases/transport/pipeline/acc_run.sh "acc_roads.py build" "acc_pt.py test" \
#       > ~/logs/acc/<job>.log 2>&1 < /dev/null &
set -uo pipefail
cd "$HOME/demo-lab/cases/transport/pipeline"
PY="$HOME/venvs/acc/bin/python"
export OMP_NUM_THREADS=1
exec 9>"$HOME/locks/heavy.lock"
echo "$(date -u +%FT%TZ) waiting for the heavy lock"
flock 9
echo "$(date -u +%FT%TZ) lock held"
for step in "$@"; do
  echo "=== $(date -u +%FT%TZ) $step"
  read -r -a parts <<<"$step"
  envs=(); rest=()
  for p in "${parts[@]}"; do
    if [[ ${#rest[@]} -eq 0 && "$p" == *=* ]]; then envs+=("$p"); else rest+=("$p"); fi
  done
  if ! /usr/bin/time -f "    step took %e s, peak %M KB" env "${envs[@]}" "$PY" -I "${rest[@]}"; then
    echo "=== $(date -u +%FT%TZ) FAILED: $step"
    exit 1
  fi
done
echo "$(date -u +%FT%TZ) all steps done; releasing the lock"
