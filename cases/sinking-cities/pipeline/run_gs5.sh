#!/usr/bin/env bash
# G-S5's uncorrected LiCSBAS runs (gs5_licsbas.py), one frame after another: the owner's option A of 2026-11-24.
# Run inside tmux on the research VM; log: ~/logs/sinking/gs5.log. One heavy job at a time.
set -u
cd "$(dirname "$0")"
PY=../.venv/bin/python
for st in "jakarta 98A" "semarang_demak 127A" "semarang_demak 76D"; do
  echo "== $(date -u +%FT%TZ) $st"
  # shellcheck disable=SC2086
  $PY gs5_licsbas.py $st || echo "!! $(date -u +%FT%TZ) $st exited with an error"
done
echo "== $(date -u +%FT%TZ) gs5 done"
