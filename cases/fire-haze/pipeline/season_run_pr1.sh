#!/bin/bash
# Season track: PR-1 again, on the lean per-group panels (the first run was OOM-killed at 06:51 UTC).
cd ~/demo-lab/cases/fire-haze/pipeline
. ./season_steps.sh
heavy season_pr.py pr1
log "pr1 done"
