#!/usr/bin/env bash
# Stops any process of this case whose anonymous memory (Pss_Anon) passes 1.4 GB, so the shared research VM never
# reaches the
# kernel's out-of-memory killer (which could pick another case's job). File-backed pages (the memory-mapped
# loop-closure arrays) are reclaimable and not counted. Logs to data/mem_watchdog.log.
LOG="$(dirname "$0")/../data/mem_watchdog.log"
PAT='LiCSBAS[0-9]|licsbas12_lowmem|smallbaselineApp|velocity\.py|hyp3_fetch|hyp3_loops|static_layers|open_buildings|licsar_fetch'
while true; do
  for p in $(pgrep -f "$PAT"); do
    kb=$(awk '/^Pss_Anon:/{print $2}' /proc/$p/smaps_rollup 2>/dev/null)
    if [ -n "$kb" ] && [ "$kb" -gt 1433600 ]; then
      echo "$(date -u +%FT%TZ) stopped pid $p at $((kb/1024)) MB: $(tr '\0' ' ' < /proc/$p/cmdline | cut -c1-160)" >> "$LOG"
      kill -TERM "$p"
    fi
  done
  sleep 10
done
