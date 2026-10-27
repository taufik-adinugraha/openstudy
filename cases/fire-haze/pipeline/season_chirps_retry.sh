#!/bin/bash
# Season track: CHC refused this machine (HTTP 403) from 02:42 UTC on 22 Oct 2026, most likely a rate limit the
# track's own bulk CHIRPS fetch triggered. On the coordinator's instruction: one test request per HOUR, nothing else
# sent to CHC, for at most 6 hours; if it answers, fetch 2026 one file every 10 s and stop at the first refusal.
cd ~/demo-lab/cases/fire-haze/pipeline
for i in $(seq 1 6); do
  sleep 3600
  code=$(curl -s -o /dev/null -w "%{http_code}" -I https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/sat/p25/2026/)
  echo "$(date -u +%FT%TZ) CHC answers $code"
  if [ "$code" = "200" ]; then
    OMP_NUM_THREADS=1 ~/venvs/season/bin/python -I season_fetch_chirps.py 2026 2026 && exit 0
  fi
done
exit 1
