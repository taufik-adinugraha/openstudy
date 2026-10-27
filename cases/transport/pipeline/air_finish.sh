#!/usr/bin/env bash
# Air track (transport case): finish M-F and checks T-10..T-13. Safe to rerun after a stop:
# every step either finds its output already made or resumes.
#  1. satellite: fetch subsets (resumable; a second pass retries failed granules) -> daily NO2
#     table (heavy lock) -> archive the subsets. Skipped when tropomi.ARCHIVED.txt and
#     tropomi_daily.csv both exist.
#  2. ERA5: run the fetcher unless one is running; it re-attaches to the queued CDS request ids in
#     data/raw/air/era5/jobs.json instead of resubmitting.
#  3. weather table -> checks (heavy lock) -> archive ERA5, boundary and granule list.
set -u
cd "$(dirname "$0")"
PY="$HOME/venvs/air/bin/python"
L="$HOME/logs/air"
RAW="$HOME/demo-lab/cases/transport/data/raw/air"
WORK="$HOME/demo-lab/cases/transport/data/work/air"
export OMP_NUM_THREADS=1
mkdir -p "$L"
say() { echo "$(date -u +%H:%M:%S) $*"; }
fail() { say "FAILED: $1"; tail -25 "$2"; exit 1; }

if [ -f "$RAW/tropomi.ARCHIVED.txt" ] && [ -f "$WORK/tropomi_daily.csv" ]; then
  say "satellite subsets already turned into the daily table and archived"
else
  while pgrep -f "[a]ir_tropomi_fetch.py" >/dev/null; do sleep 120; done
  say "satellite fetch (resumes; skips files on disk)"
  "$PY" air_tropomi_fetch.py --start 2018-12-10 --end 2026-12-31 --workers 2 >> "$L/tropomi_fetch.log" 2>&1 \
    || fail "satellite fetch" "$L/tropomi_fetch.log"
  "$PY" air_tropomi_fetch.py --start 2018-12-10 --end 2026-12-31 --workers 2 > "$L/tropomi_fetch_retry.log" 2>&1 \
    || fail "satellite retry" "$L/tropomi_fetch_retry.log"
  tail -1 "$L/tropomi_fetch_retry.log"; echo "errors in retry pass: $(grep -c ERROR "$L/tropomi_fetch_retry.log")"
  say "daily NO2 table (waiting for the heavy lock)"
  flock "$HOME/locks/heavy.lock" "$PY" air_tropomi_daily.py > "$L/tropomi_daily.log" 2>&1 \
    || fail "daily NO2 table" "$L/tropomi_daily.log"
  tail -14 "$L/tropomi_daily.log"
  ( cd "$HOME/demo-lab" && ops/archive-gcs --remove-local cases/transport/data/raw/air/tropomi ) \
    > "$L/archive_tropomi.log" 2>&1 || fail "archive of the satellite subsets" "$L/archive_tropomi.log"
  grep -E "checked|marker" "$L/archive_tropomi.log"
fi

if [ -f "$RAW/era5.ARCHIVED.txt" ]; then
  say "ERA5 already processed and archived; nothing left to do"; exit 0
fi
if ! pgrep -f "[a]ir_era5_fetch.py" >/dev/null; then
  say "ERA5 fetch (re-attaches to the request ids in era5/jobs.json)"
  "$PY" air_era5_fetch.py >> "$L/era5_fetch.log" 2>&1 || fail "ERA5 fetch" "$L/era5_fetch.log"
fi
while pgrep -f "[a]ir_era5_fetch.py" >/dev/null; do sleep 120; done
tail -6 "$L/era5_fetch.log"
for f in all_a rain_2018_2019 rain_2020_2021 rain_2022_2023 rain_2024_2025 2026_jan_may 2026_jun_sep 2026_oct; do
  [ -f "$RAW/era5/$f.nc" ] || fail "ERA5 file $f.nc is missing" "$L/era5_fetch.log"
done
"$PY" air_era5_fetch.py --daily > "$L/era5_daily.log" 2>&1 || fail "weather table" "$L/era5_daily.log"
grep -E '"days"|"first"|"last"|rain_missing' "$L/era5_daily.log"

say "checks (waiting for the heavy lock)"
flock "$HOME/locks/heavy.lock" "$PY" air_checks.py > "$L/checks.log" 2>&1 || fail "checks" "$L/checks.log"
cat "$L/checks.log"

( cd "$HOME/demo-lab" && ops/archive-gcs --remove-local cases/transport/data/raw/air/era5 \
    cases/transport/data/raw/air/boundary cases/transport/data/raw/air/cmr_granules.json ) \
  > "$L/archive_rest.log" 2>&1 || fail "archive of ERA5, boundary and granule list" "$L/archive_rest.log"
grep -E "checked|marker" "$L/archive_rest.log"
du -sh "$RAW" "$WORK"; df -h / | tail -1
say "done"
