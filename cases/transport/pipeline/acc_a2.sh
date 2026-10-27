#!/usr/bin/env bash
# Amendment A2's second run of the commuter trips (M-B a). acc_trips.py has already drawn the trips (light, run by
# hand and its fit checked); this runs the heavy steps in ONE hold of the shared heavy lock, then fares and measures.
# The finder's trips (b) do not change under A2 and are not routed again. The first run's outputs are archived in
# data/acc/first-run-2026-10-22/ and data/checks/first-run-2026-10-22/; their parts are cleared here so that nothing
# of the first run is resumed into the second.
#   setsid nohup ~/demo-lab/cases/transport/pipeline/acc_a2.sh > ~/logs/acc/a2.log 2>&1 < /dev/null &
set -uo pipefail
cd "$HOME/demo-lab/cases/transport/pipeline"
PY="$HOME/venvs/acc/bin/python"
W=../data/acc
export OMP_NUM_THREADS=1
step() {  # step <fatal:1|0> <args...>
  local fatal=$1; shift
  echo "=== $(date -u +%FT%TZ) $*"
  if ! /usr/bin/time -f "    step took %e s, peak %M KB" "$PY" -I "$@"; then
    echo "=== $(date -u +%FT%TZ) FAILED: $*"
    [ "$fatal" = 1 ] && exit 1
  fi
}
[ -f "$W/first-run-2026-10-22/trips_a.parquet" ] || { echo "the first run is not archived; stopping"; exit 1; }
rm -f "$W"/roads_a.parquet "$W"/roads_a_*.parquet "$W"/pt_a_main.parquet "$W"/pt_a_mikro12.parquet \
      "$W"/fares_a.parquet "$W"/trips_a_results.parquet "$W"/pt_parts/a_*.parquet
exec 9>"$HOME/locks/heavy.lock"
echo "$(date -u +%FT%TZ) waiting for the heavy lock"
flock 9
echo "$(date -u +%FT%TZ) lock held"
# the road graph is rebuilt from the same OSM extract when the VM no longer holds it (raw inputs restored from GCS)
[ -f "$W/roads_graph.npz" ] || step 1 acc_roads.py build
step 1 acc_roads.py route_a
step 1 acc_pt.py ttm_a main
step 0 acc_pt.py ttm_a mikro12
flock -u 9
echo "$(date -u +%FT%TZ) heavy steps done; lock released"
step 1 acc_fares.py
step 1 acc_measures.py
echo "$(date -u +%FT%TZ) A2 CHAIN DONE"
