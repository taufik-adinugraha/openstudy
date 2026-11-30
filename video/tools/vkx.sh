#!/bin/bash
# vk from video/cases with every CONDA_* variable unset (uv otherwise picks Anaconda's packages and pandas/numpy break).
for v in $(env | grep -o '^CONDA[A-Z_]*'); do unset "$v"; done
cd "$(dirname "$0")/../cases" && exec "$HOME/Documents/MyWork/explainer-video-kit/bin/vk" "$@"
