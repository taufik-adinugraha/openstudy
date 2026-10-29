#!/usr/bin/env bash
# News-attention revamp: VM steps 1 to 4 of the spec's "Operations: data, once", in order, stopping at any stop rule.
#   cd ~/demo-lab/cases/global-narrative/pipeline
#   setsid nohup ./revamp_run_vm.sh > ~/logs/narrative/run.log 2>&1 < /dev/null &
# Before the first run, copy from the laptop (data/ is git-ignored):
#   data/revamp/inputs/     (crosswalk, GDELT's outlet lookup, the Public Suffix List, with their manifest)
#   data/revamp/universe/   (universe.json and its parquet files: W-7 (a) froze it before any view is read)
# Each step takes ~/locks/heavy.lock itself, logs to ~/logs/narrative/<step>.log and resumes where it stopped, so
# rerunning this script after a stop or a crash is safe. Exit codes: 0 done; 3 a stop rule fired (nothing more runs
# until the lead writes an amendment); 4 too early (the run starts no earlier than 1 November 2026, UTC); 1 an error.
set -uo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
export OMP_NUM_THREADS=1
LOG="$HOME/logs/narrative"
mkdir -p "$LOG" "$HOME/locks"
VENV="$HOME/venvs/narrative"
say() { echo "$(date -u +%FT%TZ) $*"; }

if [ ! -x "$VENV/bin/python" ]; then
  say "making $VENV (Python 3.12: requests, pandas, pyarrow, numpy)"
  uv venv --python 3.12 "$VENV" || exit 1
  uv pip install --python "$VENV/bin/python" "requests>=2.32" "pandas>=2.2" "pyarrow>=17" "numpy>=1.26" || exit 1
fi
PY="$VENV/bin/python"
command -v rclone >/dev/null || { say "rclone is not installed; step 2 needs it"; exit 1; }
df -h "$HOME" | tail -1

for step in timing archive pull wikifiles; do
  say "=== step: $step"
  "$PY" -I "revamp_$step.py"
  code=$?
  case $code in
    0) say "step $step done" ;;
    3) say "STOP RULE in step $step: nothing further runs until an amendment (see ~/logs/narrative/$step.log)"
       exit 3 ;;
    4) say "too early: the run starts no earlier than 1 November 2026 (UTC)"; exit 4 ;;
    *) say "FAILED: step $step (exit $code); fix the cause and rerun this script, which resumes"; exit "$code" ;;
  esac
done

say "=== upload to the backup bucket, then the restored archive is deleted"
"$PY" -I revamp_upload.py --delete-restored-archive || { say "upload FAILED; nothing deleted"; exit 1; }
df -h "$HOME" | tail -1
say "steps 1 to 4 done: tell the owner the VM is idle (step 5 waits for the laptop's title sample)"
