#!/usr/bin/env bash
# Smoke and health: the one VM session (spec decision 13 and "Operations: data, once", "On the VM, in order").
# NOT TO BE RUN BEFORE 1 DECEMBER 2026 (MERRA-2 must cover October); every step refuses earlier dates.
#
#   cd ~/demo-lab/cases/haze-health/pipeline
#   setsid nohup ./run_vm_december.sh > ~/logs/haze-health/run.log 2>&1 < /dev/null &        # timing run, then stop
#   setsid nohup ./run_vm_december.sh --after-review > ~/logs/haze-health/run2.log 2>&1 < /dev/null &
#
# Before the first call: push the code (git push research main), copy the repo .env keys the steps read
# (EARTHDATA_TOKEN, CDS_API_KEY, GCS_BUCKET, GCS_SA_KEY_FILE), rsync cases/poverty-map/data/boundaries/adm2.parquet
# and cases/poverty-map/data/adm2_recode.csv, and tell the owner the run is starting and how long it should take.
#
# Order: 0 preflight (date, tools, crontab recorded; nothing is scheduled), 1 timing run (one month of each product:
# names, units, versions, grids, throughput; STOPS for the lead and the owner, who hears the size estimate before
# any pull), 2 fire counts and quiet years (written before any PM2.5 is read; they fix the pull plan), places and
# WorldPop weights, 3 pulls month by month (raw deleted as reduced; under about 5 GB raw at once), 4 SKDR reports
# (G-5 prints pass or fail only; counts go to data/unread/), 5 archive to the bucket. Heavy steps take
# ~/locks/heavy.lock one at a time. Exit codes: 0 done, 3 stop for an amendment, 4 too early, 5 timing review, 1 error.
set -uo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
export OMP_NUM_THREADS=1
LOG="$HOME/logs/haze-health"
mkdir -p "$LOG" "$HOME/locks"
VENV="$HOME/venvs/haze-health"
say() { echo "$(date -u +%FT%TZ) $*"; }

if [ ! -x "$VENV/bin/python" ]; then
  say "making $VENV (Python 3.12)"
  uv venv --python 3.12 "$VENV" || exit 1
fi
# Installed on every call, so a pin changed after the venv was made reaches it (packages that already satisfy the pins
# stay as they are). xarray from 2026.4 reads zarr only with zarr 3 (with zarr 2: "open_group() got an unexpected
# keyword argument 'zarr_format'"); TOMSEPL3 comes as HDF4 files, read with pyhdf.
uv pip install --python "$VENV/bin/python" "numpy>=1.26" "pandas>=2.2" "pyarrow>=17" "xarray>=2025.1" \
    "netCDF4>=1.7" "h5netcdf>=1.3" "h5py>=3.11" "zarr>=3,<4" "s3fs>=2024.6" "fsspec>=2024.6" "dask>=2024.6" \
    "requests>=2.32" "rasterio>=1.3" "shapely>=2.0" "pyshp>=2.3" "pyhdf>=0.11" || exit 1
PY="$VENV/bin/python"
run() {
  say "=== $*"
  "$PY" -I hh_vm.py "$@"
  local code=$?
  case $code in
    0) say "done: $*" ;;
    3) say "STOP RULE: $* (nothing further runs until an amendment; see $LOG)"; exit 3 ;;
    4) say "too early: the run starts on or after 1 December 2026 (UTC)"; exit 4 ;;
    5) say "timing run done: review data/derived/timing.json (names, units, versions, coverage ends) and tell the"
       say "owner the size estimate; then rerun with --after-review"; exit 5 ;;
    *) say "FAILED: $* (exit $code); fix the cause and rerun, which resumes"; exit "$code" ;;
  esac
}

run preflight
df -h "$HOME" | tail -1
if [ "${1:-}" != "--after-review" ]; then
  run timing
  exit 0
fi

"$PY" -I -c "import hh_common as c; p=[k for k,v in c.PENDING.items() if v['value'] is None]; print('pending amendments (unresolved):', p)"
run fires
run places
run worldpop
for product in "MERRA-2" "CAMS-F" "CAMS-R" "GEOS-CF v1" "GEOS-CF v2" "TROPOMI" "VIIRS-DB" "OMI" "TOMS"; do
  run pull "$product"
  df -h "$HOME" | tail -1
done
run skdr
run archive
say "VM steps done: tell the owner the VM is idle (it is stopped when idle); scoring runs on the laptop (hh_score.py)"
