#!/usr/bin/env bash
# Check the trees lesson's engine against LightGBM on the lesson's own made-up data and
# write src/data/gbm-check.json, which /learn/trees/ quotes. Needs node, uv and (for
# LightGBM) libgomp; run it on the server, never the laptop:
#
#   rsync -a openstudy/tools/gbm-check/ openstudy/src/scripts/learn/gbm.js openstudy/src/scripts/learn/toydata.js openstudy:work/gbmcheck/
#   ssh openstudy 'cd ~/work/gbmcheck && ./run.sh' > openstudy/src/data/gbm-check.json
#
# That server has no system libgomp; scikit-learn's wheel bundles one, exposed under the
# name LightGBM looks for, for this process only.
set -euo pipefail
cd "$(dirname "$0")"
UV=${UV:-$HOME/.local/bin/uv}
ENGINE=$(node check.mjs)
LIBS=$($UV run -q --no-project --with scikit-learn python -c "import sklearn, os; print(os.path.join(os.path.dirname(sklearn.__file__), '..', 'scikit_learn.libs'))")
mkdir -p gomp && ln -sf "$(ls "$LIBS"/libgomp*.so* | head -1)" gomp/libgomp.so.1
LGB=$(LD_LIBRARY_PATH="$PWD/gomp" $UV run -q --no-project --with lightgbm --with numpy --with scikit-learn python lgb_reference.py)
printf '{"checked":"%s","engine":%s,"lightgbm":%s}\n' "$(date -u +%Y-%m-%d)" "$ENGINE" "$LGB"
