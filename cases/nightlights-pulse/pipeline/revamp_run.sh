#!/usr/bin/env bash
# Runs the revamp's analyses on the research VM as their inputs arrive, one at a time (the VM has 3.8 GB):
#   sea      after HRSL is summed (both read large rasters)      -> sea_light.json
#   nyepi    after the Nyepi nights are cut                      -> checks_nyepi.json
#   dark     after the buildings are counted                     -> checks_dark.json
#   sky      after dark                                          -> checks_sky.json
#   darksky  after sky and the monthly counts                    -> darksky.json
# Each writes data/revamp/run-<name>.log; a finished one leaves data/revamp/run-<name>.done.
#     setsid nohup bash pipeline/revamp_run.sh > data/revamp/run.log 2>&1 < /dev/null &
set -u
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH"
R=data/revamp
UV="nice -n 5 uv run --no-project --python 3.12 --with numpy --with pandas --with pyarrow --with rasterio --with geopandas --with scipy"

ready() {
  case "$1" in
    sea) [ -f $R/hrsl_2020_15s.tif ] && [ -f $R/elevation_30s.tif ] ;;
    nyepi) grep -q "^\[revamp\] nyepi: [0-9]" $R/fetch.log 2>/dev/null ;;
    dark) [ -f $R/buildings_15s.tif ] && [ -f $R/hrsl_2020_15s.tif ] ;;
    sky) [ -f $R/run-dark.done ] && [ -f $R/elevation_30s.tif ] ;;
    darksky) [ -f $R/run-sky.done ] && [ -f $R/nobs_monthly_2min.npz ] ;;
  esac
}

run() {
  local extra=""
  case "$1" in sky) extra="--with statsmodels" ;; darksky) extra="--with ephem" ;; esac
  echo "$(date -u +%FT%TZ) start $1"
  if $UV $extra python -u pipeline/revamp_$1.py > $R/run-$1.log 2>&1; then
    touch $R/run-$1.done; echo "$(date -u +%FT%TZ) done $1"
  else
    touch $R/run-$1.failed; echo "$(date -u +%FT%TZ) FAILED $1 (see $R/run-$1.log)"
  fi
}

blocked() {                                     # a step whose input step failed cannot run
  case "$1" in sky) [ -f $R/run-dark.failed ] ;; darksky) [ -f $R/run-sky.failed ] ;; *) false ;; esac
}

while true; do
  left=0
  for s in sea nyepi dark sky darksky; do
    if blocked $s && [ ! -f $R/run-$s.failed ]; then touch $R/run-$s.failed; echo "$(date -u +%FT%TZ) skipped $s"; fi
    [ -f $R/run-$s.done ] || [ -f $R/run-$s.failed ] && continue
    left=1
    if ready $s; then run $s; continue 2; fi
  done
  [ $left -eq 0 ] && { echo "$(date -u +%FT%TZ) all analyses finished"; exit 0; }
  sleep 60
done
