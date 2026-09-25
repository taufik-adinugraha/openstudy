#!/usr/bin/env bash
# Check the validation lesson's engine against scikit-learn and write
# src/data/cv-check.json, which /learn/validation/ quotes. Needs node and uv; run it on the
# server, never the laptop:
#
#   rsync -a openstudy/tools/cv-check/ openstudy/src/scripts/learn/cv.js openstudy/src/scripts/learn/toydata.js openstudy:work/cvcheck/
#   ssh openstudy 'cd ~/work/cvcheck && ./run.sh' > openstudy/src/data/cv-check.json
set -euo pipefail
cd "$(dirname "$0")"
UV=${UV:-$HOME/.local/bin/uv}
ENGINE=$(node check.mjs)
SK=$($UV run -q --no-project --with scikit-learn --with numpy python sk_reference.py)
printf '{"checked":"%s","engine":%s,"scikit_learn":%s}\n' "$(date -u +%Y-%m-%d)" "$ENGINE" "$SK"
