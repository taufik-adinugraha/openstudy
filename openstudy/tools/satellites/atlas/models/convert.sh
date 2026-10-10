#!/usr/bin/env bash
# Rebuild every atlas GLB from the originals listed in ../models.json. Runs on the web server
# (ssh openstudy), never on the laptop. Idempotent: the same originals, lockfile and config give
# byte-identical files and the same sha256s.
#
#   bash openstudy/tools/satellites/atlas/models/convert.sh [output ...]
#
# With output names (e.g. goes-r terra) only those are rebuilt; the check and the mapping still
# cover every file. Environment overrides: ATLAS_WORK (default ~/atlas-work), ORIGINALS
# (default $ATLAS_WORK/models-originals), MODELS_JSON (default ../models.json beside this
# folder), DEST (default ~/demo-lab/openstudy/public/learn/atlas/models; DEST=none skips copying).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${ATLAS_WORK:-$HOME/atlas-work}"
ORIGINALS="${ORIGINALS:-$WORK/models-originals}"
MODELS_JSON="$(realpath "${MODELS_JSON:-$HERE/../models.json}")"
DEST="${DEST:-$HOME/demo-lab/openstudy/public/learn/atlas/models}"
CONV="$WORK/convert"
VENV="$WORK/venv"

# Tools are installed in the work folder only, never in the site checkout.
case "$(realpath -m "$CONV")" in
  "$(realpath -m "$HOME/demo-lab")"*) echo "ATLAS_WORK must be outside ~/demo-lab" >&2; exit 1 ;;
esac
[ -d "$ORIGINALS" ] || { echo "no originals at $ORIGINALS" >&2; exit 1; }

mkdir -p "$CONV"
for f in package.json package-lock.json requirements.txt config.json lib.mjs build.mjs check.mjs stl_to_glb.py mapping.py; do
  install -m 644 "$HERE/$f" "$CONV/$f"
done

# 1. tools (node packages from the lockfile; a Python venv with trimesh), reinstalled only when
#    the lockfile or requirements change
lock_sum="$(sha256sum "$CONV/package-lock.json" | cut -c1-64)"
if [ "$(cat "$CONV/node_modules/.installed-lock" 2>/dev/null)" != "$lock_sum" ]; then
  (cd "$CONV" && npm ci --no-audit --no-fund)
  echo "$lock_sum" > "$CONV/node_modules/.installed-lock"
fi
req_sum="$(sha256sum "$CONV/requirements.txt" | cut -c1-64)"
if [ ! -x "$VENV/bin/python" ]; then python3 -m venv "$VENV"; fi
if [ "$(cat "$VENV/.installed-req" 2>/dev/null)" != "$req_sum" ]; then
  "$VENV/bin/pip" install --quiet --disable-pip-version-check -r "$CONV/requirements.txt"
  echo "$req_sum" > "$VENV/.installed-req"
fi
PY=("$VENV/bin/python" -I)   # -I: the originals are untrusted; nothing may shadow a module

cd "$CONV"
outputs=("$@")
if [ ${#outputs[@]} -eq 0 ]; then
  mapfile -t outputs < <("${PY[@]}" -c 'import json,sys; c=json.load(open(sys.argv[1])); print("\n".join(n for m in c["models"].values() if not m.get("exclude") for n in m["outputs"]))' config.json)
  rm -rf out stage previews
fi
mkdir -p out stage

# 2. STL print files -> plain GLB (sha256-checked against models.json)
"${PY[@]}" stl_to_glb.py "$MODELS_JSON" config.json "$ORIGINALS" stage

# 3. each model in its own process, so one large model cannot hold memory for the next
#    (the box has 1.9 GB and also serves the site)
fail=0
for name in "${outputs[@]}"; do
  node build.mjs "$MODELS_JSON" config.json "$ORIGINALS" stage out "$name" || fail=1
done

# 4. load every file with three.js's GLTFLoader + MeshoptDecoder; previews for a look
node check.mjs --previews previews out/*.glb > out/check.jsonl || fail=1

# 4b. the Khronos glTF validator: any error fails the run (warnings are allowed: the 45 there are
#     normal maps without stored tangents, which three.js derives)
for f in out/*.glb; do
  errs="$(npx --no-install gltf-transform validate "$f" --format csv 2>/dev/null | awk -F, 'NR>1 && $3==0' | wc -l)"
  if [ "$errs" != "0" ]; then echo "validator: $errs error(s) in $f" >&2; fail=1; fi
done

# 5. the page's mapping (one entry per satellite)
"${PY[@]}" mapping.py "$MODELS_JSON" config.json out/build.json out/check.jsonl stage > out/atlas-models.json || fail=1

# 6. publish the GLBs (and only GLBs) to the site's public folder, which git ignores
if [ "$DEST" != "none" ]; then
  mkdir -p "$DEST"
  rsync -a --delete --include='*.glb' --exclude='*' out/ "$DEST/"
fi

"${PY[@]}" - out/check.jsonl <<'EOF'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
total = sum(r.get("bytes", 0) for r in rows)
bad = [r["file"] for r in rows if not r.get("ok")]
print(f"{len(rows)} files, {total / 1048576:.2f} MB in all; largest:")
for r in sorted(rows, key=lambda r: -r.get("bytes", 0))[:5]:
    print(f"  {r['file']:34s} {r.get('bytes', 0) / 1048576:5.2f} MB  {r.get('triangles', 0):>8,} triangles")
if bad:
    print("FAILED: " + ", ".join(bad))
EOF
echo "mapping: $CONV/out/atlas-models.json (copy to openstudy/src/data/atlas-models.json in the repo)"
[ "$DEST" != "none" ] && echo "files:   $DEST"
df -h "$HOME" | tail -1
exit $fail
