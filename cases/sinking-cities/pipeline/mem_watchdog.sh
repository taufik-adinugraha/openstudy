#!/usr/bin/env bash
# Keeps this case from pushing the shared research VM into the kernel's out-of-memory killer (which could pick
# another case's job). Counts anonymous memory only (memory-mapped files are reclaimable).
#  - any process of this case above 1.4 GB is stopped, except LiCSBAS step 13, allowed 1.9 GB: at the fixed
#    mem_size 400 its main process needs about 1.5 GB for a 641 x 641 clip; and MintPy, allowed 2.5 GB: its
#    reference step passed 1.3 GB on Jakarta 98A's 889 x 889 x 228 stack (12 Nov 2026);
#  - if the machine's available memory, counting free swap, falls below 350 MB, this case's largest process is
#    stopped. Free swap counts since 12 Nov 2026: the VM is then a 1-CPU, 1.9 GB machine (AWS caps the account at
#    one vCPU) with a 3 GB swap file, and only RAM plus swap running out brings the out-of-memory killer. A machine
#    without swap behaves as before.
# Logs to data/mem_watchdog.log.
LOG="$(dirname "$0")/../data/mem_watchdog.log"
PAT='LiCSBAS[0-9]|licsbas12_lowmem|smallbaselineApp|velocity\.py|hyp3_fetch|hyp3_loops|static_layers|open_buildings|licsar_fetch'
while true; do
  big=""; bigkb=0
  for p in $(pgrep -f "$PAT"); do
    kb=$(awk '/^Pss_Anon:/{print $2}' /proc/$p/smaps_rollup 2>/dev/null); [ -z "$kb" ] && continue
    cmd=$(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | cut -c1-160)
    cap=1433600; case "$cmd" in *LiCSBAS13_sb_inv*) cap=1992294;; *smallbaselineApp*) cap=2621440;; esac
    if [ "$kb" -gt "$cap" ]; then echo "$(date -u +%FT%TZ) stopped pid $p at $((kb/1024)) MB (cap): $cmd" >> "$LOG"; kill -TERM "$p"; continue; fi
    [ "$kb" -gt "$bigkb" ] && { big=$p; bigkb=$kb; }
  done
  avail=$(awk '/^MemAvailable:/{a=$2} /^SwapFree:/{s=$2} END{print a+s}' /proc/meminfo)
  if [ -n "$big" ] && [ "$avail" -lt 358400 ]; then
    echo "$(date -u +%FT%TZ) machine available $((avail/1024)) MB: stopped pid $big at $((bigkb/1024)) MB: $(tr '\0' ' ' < /proc/$big/cmdline | cut -c1-160)" >> "$LOG"; kill -TERM "$big"
  fi
  sleep 5
done
