#!/usr/bin/env bash
# The poverty revamp's runs on the research VM (spec/revamp-2026-10.md, decision 14 and "Operations: data, once").
#   cd ~/demo-lab/cases/poverty-map/pipeline
#   setsid nohup ./revamp_run_vm.sh partA > ~/logs/poverty/run.log 2>&1 < /dev/null &     # December 2026
#   setsid nohup ./revamp_run_vm.sh partB > ~/logs/poverty/partB.log 2>&1 < /dev/null &   # after September 2027
#
# Before partA, on the laptop (it holds the BPS key), once the latest March is fixed:
#   POVERTY_READ_HELD_OUT=yes python3 -I pipeline/revamp_heldout.py latest && ... target
#   git push research main; rsync -a cases/poverty-map/data/revamp/inputs/target/ <vm>:demo-lab/cases/poverty-map/data/revamp/inputs/target/
#   rsync -a cases/poverty-map/data/boundaries cases/poverty-map/data/adm2_recode.csv <vm>:demo-lab/cases/poverty-map/data/
#
# partA, one session of under half a day; each step logs to ~/logs/poverty/<step>.log and is skipped when its
# output exists, so a rerun resumes. Steps:
#   0 venv ~/venvs/poverty (pinned)        1 inputs from the laptop present       2 synthetic tests
#   3 timing: one AlphaEarth and one OBT overview, then the plan is fixed (the owner hears when it starts)
#   4 F0 restored from the backup bucket, checksums checked (a mismatch stops F0: exit 3)
#   5 units   6 WorldPop   7 AlphaEarth (feature year, 2017; 2025 for Part B)   8 OBT 2016, 2023   9 Black Marble
#  10 GHSL   11 features   12 the industrial-light list, frozen before any prediction   13 the model and checks
#  14 raw downloads to the backup bucket, then removed from the VM; the owner hears the VM is idle
# Exit codes: 0 done; 1 an error; 3 a spec stop (nothing more runs until an amendment).
set -uo pipefail
MODE="${1:-partA}"
CASE="$HOME/demo-lab/cases/poverty-map"
P="$CASE/pipeline"
L="$HOME/logs/poverty"
VENV="$HOME/venvs/poverty"
PY="$VENV/bin/python"
LOCK="$HOME/locks/heavy.lock"
export PATH="$HOME/.local/bin:$PATH" OMP_NUM_THREADS=2 GDAL_DISABLE_READDIR_ON_OPEN=EMPTY_DIR \
       CPL_VSIL_CURL_ALLOWED_EXTENSIONS=.tif,.tiff GDAL_HTTP_MAX_RETRY=5 GDAL_HTTP_RETRY_DELAY=10
mkdir -p "$L" "$HOME/locks"
say() { echo "$(date -u +%FT%TZ) $*"; }
fail() { say "FAILED: $1"; [ -n "${2:-}" ] && tail -25 "$2"; exit 1; }
cd "$P" || exit 1
if [ -f "$HOME/demo-lab/.env" ]; then
  EARTHDATA_TOKEN="$(grep '^EARTHDATA_TOKEN=' "$HOME/demo-lab/.env" | cut -d= -f2- | tr -d "'\"")"
  export EARTHDATA_TOKEN
fi

# 0 ── venv ──────────────────────────────────────────────────────────────────────────────────────────────────
if [ ! -x "$PY" ]; then
  say "creating $VENV"
  uv venv "$VENV" --python 3.12 > "$L/venv.log" 2>&1 || fail "venv" "$L/venv.log"
  uv pip install --python "$PY" numpy==2.5.4 pandas==3.1.0 pyarrow==26.0.0 scipy==1.18.1 lightgbm==4.7.0 \
      rasterio geopandas shapely pyogrio pyproj h5py pystac-client s2sphere pytest >> "$L/venv.log" 2>&1 \
      || fail "venv packages" "$L/venv.log"
fi
"$PY" -c "import lightgbm, rasterio, geopandas, h5py" || fail "venv imports"
"$PY" -c "import json,sys; from importlib import metadata as m; print(json.dumps({p: m.version(p) for p in \
('numpy','pandas','lightgbm','rasterio','geopandas','shapely','pyproj','scipy')}))" > "$L/versions.json"

# 2 ── synthetic tests ───────────────────────────────────────────────────────────────────────────────────────
"$PY" -m pytest -q -p no:cacheprovider "$P/tests" > "$L/tests.log" 2>&1 || fail "synthetic tests" "$L/tests.log"
tail -1 "$L/tests.log"

run() {                                       # run <name> <args...>: one logged step, stop on a spec stop
  local name="$1"; shift
  say "step $name"
  "$PY" -I "$@" > "$L/$name.log" 2>&1
  local code=$?
  case $code in
    0) tail -2 "$L/$name.log" ;;
    3) cat "$L/$name.log"; say "STOP RULE in $name: nothing further runs until an amendment"; exit 3 ;;
    *) fail "$name (exit $code)" "$L/$name.log" ;;
  esac
}

if [ "$MODE" = "partA" ]; then
  # 1 ── inputs from the laptop ────────────────────────────────────────────────────────────────────────────
  [ -f "$CASE/data/revamp/inputs/target/latest.json" ] || fail "target/latest.json missing: run revamp_heldout.py on the laptop"
  Y="$("$PY" -c "import json; print(json.load(open('$CASE/data/revamp/inputs/target/latest.json'))['latest_march'])")"
  FY=$((Y - 1))
  for f in "inputs/target/regency_p0_$Y.csv" "inputs/target/regency_p0_2018.csv"; do
    [ -f "$CASE/data/revamp/$f" ] || fail "$f missing: prepare it on the laptop and rsync"
  done
  for f in boundaries/adm2.parquet boundaries/adm3.parquet adm2_recode.csv; do
    [ -f "$CASE/data/$f" ] || fail "data/$f missing"
  done
  say "target March $Y, feature year $FY"
  V="$CASE/data/revamp/vm"
  [ -f "$V/timing.json" ] || run timing revamp_partA_features.py timing
  [ -f "$V/f0/restore.json" ] || { "$PY" -I revamp_partA_features.py restore_f0 > "$L/f0.log" 2>&1 \
      || { cat "$L/f0.log"; say "STOP: F0's checksum differs (F0 not used; amendment needed)"; exit 3; }; }
  [ -f "$V/units.json" ] || run units revamp_partA_features.py units
  for y in $(echo "$FY 2016 2017 2020 2023 2025" | tr ' ' '\n' | sort -u); do
    [ -f "$V/sums/worldpop_${y}_adm2.parquet" ] || run "worldpop_$y" revamp_partA_features.py worldpop "$y"
  done
  for y in $(echo "$FY 2017 2025" | tr ' ' '\n' | sort -u); do
    [ -f "$V/sums/aef_${y}_adm2.parquet" ] || flock "$LOCK" "$PY" -I revamp_partA_features.py aef "$y" \
        > "$L/aef_$y.log" 2>&1 || fail "aef $y" "$L/aef_$y.log"
  done
  for y in 2016 2023; do
    [ -f "$V/sums/obt_${y}_adm2.parquet" ] || flock "$LOCK" "$PY" -I revamp_partA_features.py obt "$y" \
        > "$L/obt_$y.log" 2>&1 || fail "obt $y" "$L/obt_$y.log"
  done
  for y in $(echo "$FY 2025" | tr ' ' '\n' | sort -u); do
    [ -f "$V/sums/bm_${y}_adm2.parquet" ] || run "bm_$y" revamp_partA_features.py bm "$y"
  done
  [ -f "$V/sums/ghsl_2020_adm2.parquet" ] || run ghsl revamp_partA_features.py ghsl
  [ -f "$V/features_$FY.parquet" ] || run features revamp_partA_features.py assemble "$FY"
  [ -f "$CASE/data/checks/Q8-industrial-light.json" ] || run industrial revamp_partA_model.py industrial "$FY"
  [ -f "$V/partA/frozen_F3.json" ] || run model revamp_partA_model.py run "$FY"

  # 14 ── raw downloads to the backup bucket, then off the VM ───────────────────────────────────────────────
  say "raw downloads to gs://raw-data-open-study/cases/poverty-map/data/revamp-2026-10/vm_cache/"
  if command -v gsutil > /dev/null; then
    gsutil -q -m rsync -r "$CASE/data/revamp/raw/vm_cache" \
      gs://raw-data-open-study/cases/poverty-map/data/revamp-2026-10/vm_cache && rm -rf "$CASE/data/revamp/raw/vm_cache"
  else
    rclone copy "$CASE/data/revamp/raw/vm_cache" \
      :gcs:raw-data-open-study/cases/poverty-map/data/revamp-2026-10/vm_cache && rm -rf "$CASE/data/revamp/raw/vm_cache"
  fi
  df -h "$HOME" | tail -1
  say "Part A done: tell the owner how long it took and that the VM is idle"
  exit 0
fi

if [ "$MODE" = "partB" ]; then
  # Part B runs only after Q8-G1 says 'good enough' (scored at launch and again on 1 March 2027), with imagery after
  # September 2027 (Sentinel-2) and AlphaEarth's 2027 layer (about early 2028).
  "$PY" -c "import json,sys; r=json.load(open('$CASE/data/checks/Q8-G1.json')); sys.exit(r['status']!='Good enough')" \
    || { say "Q8-G1 is not 'good enough': Q8-G2 to Q8-G5 do not run"; exit 0; }
  V="$CASE/data/revamp/vm"
  run partB_grid revamp_partB.py grid
  run partB_s2_before revamp_partB.py s2 before
  run partB_s2_after revamp_partB.py s2 after
  run partB_controls revamp_partB.py controls
  run partB_g2 revamp_partB.py g2
  run partB_aef revamp_partB.py aef
  run partB_g3 revamp_partB.py g3
  [ -f "$V/sums/aef_2027_adm3.parquet" ] || run aef_2027 revamp_partA_features.py aef 2027
  [ -f "$V/sums/bm_2027_adm3.parquet" ] || run bm_2027 revamp_partA_features.py bm 2027
  [ -f "$V/sums/worldpop_2027_adm3.parquet" ] || run worldpop_2027 revamp_partA_features.py worldpop 2027
  run partB_g4 revamp_partB.py g4
  run partB_g5 revamp_partB.py g5
  say "Part B done: tell the owner the VM is idle"
  exit 0
fi
fail "unknown mode $MODE (partA or partB)"
