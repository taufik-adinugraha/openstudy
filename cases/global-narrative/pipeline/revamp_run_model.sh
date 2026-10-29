#!/usr/bin/env bash
# News-attention revamp: VM step 5, the headline model, in two parts (spec "Operations: data, once", On the VM 5).
#   cd ~/demo-lab/cases/global-narrative/pipeline
#   setsid nohup ./revamp_run_model.sh a > ~/logs/narrative/model_a.run.log 2>&1 < /dev/null &
#   setsid nohup ./revamp_run_model.sh b > ~/logs/narrative/model_b.run.log 2>&1 < /dev/null &
# (a) needs data/revamp/titles/title_sample.parquet and sm1_items.parquet from the laptop (step 2, after the outlet
#     audit); the three candidates are downloaded here, never on the laptop.
# (b) needs data/checks/SM-2.json from the laptop (after SM-1 and SM-2). If the labels take more than an hour, stop
#     the VM between (a) and (b); (b) is then the second session.
# Exit codes as in revamp_run_vm.sh: 0 done, 3 a stop rule (SM-6), 1 an error.
set -uo pipefail
cd "$(dirname "$0")"
PART="${1:-}"
case "$PART" in a|b) ;; *) echo "usage: $0 a|b" >&2; exit 2 ;; esac
export PATH="$HOME/.local/bin:$PATH"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
mkdir -p "$HOME/logs/narrative" "$HOME/locks"
VENV="$HOME/venvs/narrative-model"
say() { echo "$(date -u +%FT%TZ) $*"; }

if [ ! -x "$VENV/bin/python" ]; then
  say "making $VENV (CPU torch, transformers, the tokenizers' helpers)"
  uv venv --python 3.12 "$VENV" || exit 1
  uv pip install --python "$VENV/bin/python" torch --index-url https://download.pytorch.org/whl/cpu || exit 1
  uv pip install --python "$VENV/bin/python" "transformers>=4.48" huggingface_hub sentencepiece protobuf tiktoken \
    "pandas>=2.2" "pyarrow>=17" "numpy>=1.26" "requests>=2.32" || exit 1
fi
df -h "$HOME" | tail -1
"$VENV/bin/python" -I revamp_model.py "$PART"
code=$?
case $code in
  0) say "model part $PART done" ;;
  3) say "STOP RULE (SM-6): see ~/logs/narrative/model.log"; exit 3 ;;
  *) say "FAILED: model part $PART (exit $code)"; exit "$code" ;;
esac
PY="$HOME/venvs/narrative/bin/python"
[ -x "$PY" ] || PY="$VENV/bin/python"
"$PY" -I revamp_upload.py --model || { say "upload of the model's records FAILED"; exit 1; }
say "model part $PART done and uploaded: tell the owner the VM is idle"
