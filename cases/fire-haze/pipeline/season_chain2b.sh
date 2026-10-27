#!/bin/bash
# Season track: the rest of the risk-model chain (season_chain2.sh started the leave-one-season-out batches;
# this waits for the running one). Folds already on disk are skipped.
cd ~/demo-lab/cases/fire-haze/pipeline
. ./season_steps.sh
while pgrep -f "season_model.py loso" > /dev/null; do sleep 30; done
heavy season_model.py loso 2026 2015 2019 2023 2020 2021 2022 2024 2025 2012 2013 2014 2016 2017 2018
light season_model.py export
heavy season_model.py c1
heavy season_an3.py
log "chain2b done"
