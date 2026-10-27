#!/bin/bash
# Season track: the risk-model chain, batched so the shared lock is taken a few times, not thirty. The 2026 panel is
# built with the ERA5 on hand (the CDS queue held the extension); labels after the last weather day are unknown.
set -eu
cd ~/demo-lab/cases/fire-haze/pipeline
PY=~/venvs/season/bin/python
L=~/locks/heavy.lock
export OMP_NUM_THREADS=1
echo "$(date -u +%FT%TZ) chain2: panels"
flock $L $PY -I season_model.py panel 2012 2013 2014 2015 2016 2017 2018 2020 2021 2022 2023 2024 2025 2026
echo "$(date -u +%FT%TZ) chain2: loso"
flock $L $PY -I season_model.py loso 2026 2015 2019 2023
flock $L $PY -I season_model.py loso 2020 2021 2022 2024
flock $L $PY -I season_model.py loso 2025 2012 2013 2014
flock $L $PY -I season_model.py loso 2016 2017 2018
$PY -I season_model.py export
flock $L $PY -I season_model.py c1
flock $L $PY -I season_an3.py
echo "$(date -u +%FT%TZ) chain2 done"
