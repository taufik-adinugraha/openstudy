#!/usr/bin/env bash
# The trade revamp's run on the research VM (spec/revamp-2026-10.md, decision 6), end to end and safe to rerun:
#   cd ~/demo-lab/cases/trade-complexity/pipeline; setsid nohup ./run_trade_revamp.sh > ~/logs/trade/run.log 2>&1 < /dev/null &
#
# Before it, on the laptop (it holds the BPS key):
#   1. refresh the current year's BPS months (TR-2c's diesel months, TR-7a's latest quarter):
#        U="env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE uv run --no-project --python 3.12 --with pycountry"
#        $U python -I pipeline/tr_bps_api.py refresh && $U python -I pipeline/tr_bps_api.py partners   (bash; zsh: write it out)
#   2. git push research main; rsync -a cases/trade-complexity/data/revamp/inputs/ <vm>:demo-lab/cases/trade-complexity/data/revamp/inputs/
#
# Steps (each logs to ~/logs/trade/<step>.log; a step whose output exists is skipped):
#   0 venv ~/venvs/trade (pinned)       1 the inputs made on the laptop are present
#   2 synthetic tests                    3 the edition check: a listed code that changes scope inside the years read
#                                          STOPS the run before any value is read (exit 3; data/checks/_STOP.json)
#   4 SEKI V.4 read again from Bank Indonesia (the latest quarter at the run)
#   5 BACI: HS92 restored from the backup bucket, HS12 from CEPII, then the yearly pass   [heavy lock]
#   6 complexity HS92 + HS12, the 2024 layout                                             [heavy lock]
#   7 every check and measurement in the spec's order (tr_run.py)
#   8 raw downloads to the backup bucket (ops/archive-gcs) and off the VM
# Disk at peak about 6 GB (two zips 3.7 GB, one year's CSV, derived tables, the venv); about 1-1.5 h on 2 vCPU.
set -uo pipefail
CASE="$HOME/demo-lab/cases/trade-complexity"
P="$CASE/pipeline"
L="$HOME/logs/trade"
VENV="$HOME/venvs/trade"
PY="$VENV/bin/python"
LOCK="$HOME/locks/heavy.lock"
export OMP_NUM_THREADS=2 PATH="$HOME/.local/bin:$PATH"
mkdir -p "$L" "$HOME/locks"
say() { echo "$(date -u +%FT%TZ) $*"; }
fail() { say "FAILED: $1"; [ -n "${2:-}" ] && tail -25 "$2"; exit 1; }
cd "$P" || exit 1

# 0 ── venv ────────────────────────────────────────────────────────────────────────────────────────────────────
if [ ! -x "$PY" ]; then
  say "creating $VENV"
  uv venv "$VENV" --python 3.12 > "$L/venv.log" 2>&1 || fail "venv" "$L/venv.log"
  uv pip install --python "$PY" duckdb==1.5.5 pandas==3.0.5 pyarrow==25.0.1 numpy==2.5.4 ecomplexity==0.5.3 \
      scikit-learn==1.9.1 networkx==3.6.1 scipy==1.18.1 statsmodels==0.15.0 openpyxl==3.1.5 xlrd==2.0.2 \
      pytest==9.2.0 >> "$L/venv.log" 2>&1 \
      || fail "venv packages" "$L/venv.log"
fi
"$PY" -c "import duckdb, pandas, ecomplexity, networkx, statsmodels" || fail "venv imports"

# 1 ── inputs from the laptop ─────────────────────────────────────────────────────────────────────────────────
for d in bps_api_codes bps_api_chapters bps_books bps_partners bps_tables bps_brs concordances hs_editions muv wdi \
         seki heesi kementan lakin usgs claims tr2c_lines pinksheet sakernas; do
  [ -f "$CASE/data/revamp/inputs/$d/manifest.json" ] || fail "input $d missing: prepare it on the laptop and rsync"
done
say "inputs present; BPS records retrieved $(grep -o '"retrieved": "[^"]*"' "$CASE/data/revamp/inputs/bps_api_codes/manifest.json")"

# 2 ── tests ───────────────────────────────────────────────────────────────────────────────────────────────────
"$PY" -m pytest -q -p no:cacheprovider "$P/tests" > "$L/tests.log" 2>&1 || fail "synthetic tests" "$L/tests.log"
tail -1 "$L/tests.log"

# 3 ── the edition check (spec stop rule) ─────────────────────────────────────────────────────────────────────
if ! "$PY" -I "$P/tr_editions.py" > "$L/editions.log" 2>&1; then
  cat "$L/editions.log"
  say "STOPPED for an amendment before any value was read (data/checks/_editions.json, _STOP.json)"
  exit 3
fi
cat "$L/editions.log"

# 4 ── SEKI at the run ─────────────────────────────────────────────────────────────────────────────────────────
"$PY" -I "$P/tr_inputs.py" seki_refresh > "$L/seki.log" 2>&1 || say "SEKI refresh failed; the saved copy stands ($L/seki.log)"
tail -1 "$L/seki.log"

# 5 ── BACI ────────────────────────────────────────────────────────────────────────────────────────────────────
D="$CASE/data/revamp/derived"
if [ ! -f "$D/baci_hs92/idn.parquet" ] || [ ! -f "$D/baci_hs12/exp6.parquet" ]; then
  "$PY" -I "$P/tr_baci.py" restore > "$L/baci_restore.log" 2>&1 || fail "BACI restore" "$L/baci_restore.log"
  "$PY" -I "$P/tr_baci.py" hs12 > "$L/baci_hs12.log" 2>&1 || fail "BACI HS12 download" "$L/baci_hs12.log"
  say "BACI pass (waiting for the heavy lock)"
  flock "$LOCK" "$PY" -I "$P/tr_baci.py" build92 build12 > "$L/baci_build.log" 2>&1 || fail "BACI build" "$L/baci_build.log"
  tail -3 "$L/baci_build.log"
fi

# 6 ── complexity ──────────────────────────────────────────────────────────────────────────────────────────────
if [ ! -f "$D/complexity/product_space_2024.json" ]; then
  say "complexity (waiting for the heavy lock)"
  flock "$LOCK" "$PY" -I "$P/tr_complexity.py" hs92 hs12 layout > "$L/complexity.log" 2>&1 \
    || fail "complexity" "$L/complexity.log"
  tail -4 "$L/complexity.log"
fi

# 7 ── the checks ──────────────────────────────────────────────────────────────────────────────────────────────
"$PY" -I "$P/tr_run.py" > "$L/checks.log" 2>&1
rc=$?
cat "$L/checks.log"
if [ $rc -eq 3 ]; then say "STOPPED for an amendment (data/checks/_STOP.json)"; exit 3; fi
[ $rc -eq 0 ] || say "some checks raised errors (data/checks/_run.json, data/checks/_errors/); not archiving"
[ $rc -eq 0 ] || exit 1

# 8 ── raw downloads off the VM ────────────────────────────────────────────────────────────────────────────────
# The HS92 zip came from the bucket (the old case's copy) and is still there: it is deleted, not archived again.
rm -f "$CASE/data/revamp/raw/baci/BACI_HS92_V202601.zip"
( cd "$HOME/demo-lab" && ops/archive-gcs --remove-local cases/trade-complexity/data/revamp/raw/baci ) \
  > "$L/archive.log" 2>&1 || fail "archive of the BACI HS12 download" "$L/archive.log"
grep -E "checked|marker" "$L/archive.log"
du -sh "$CASE/data/revamp" ; df -h / | tail -1
say "done: data/checks/*.json; the VM is idle and can be stopped"
