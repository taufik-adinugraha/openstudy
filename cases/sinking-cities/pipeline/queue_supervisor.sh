#!/usr/bin/env bash
# Keeps the research VM's sinking-coast frames moving: run from cron every 10 minutes (see the line at the end).
# data/licsbas/queue_plan.txt lists the frames, one "site track" a line, in order. Each run:
#  - starts the memory watchdog if it is not running (it is not restarted by a reboot);
#  - if no frame is being processed and any planned frame is not done (and not given up on), starts run_licsar_serial.sh
#    for the rest, so the VM is never left idle with work waiting (2026-10-16: one failed frame stopped the queue and
#    the VM stood idle for four days);
#  - stops processes that are alive but have written nothing for 40 minutes (a download) or 120 (LiCSBAS), see "active";
#  - a frame the queue gave up on (marker "gaveup") is tried again after 6 hours, up to 3 times;
#  - writes data/licsbas/supervisor_status.json (read by whoever checks) and one line to supervisor.log.
# Nothing here stops the VM: when everything is done it says so ("all_done": true) and the owner decides.
cd "$(dirname "$0")" || exit 1
D=../data/licsbas; PLAN=$D/queue_plan.txt; LOG=$D/supervisor.log
mkdir -p "$D"
exec 9> "$D/.supervisor.lock"; flock -n 9 || exit 0
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
[ -f "$PLAN" ] || { say "no queue_plan.txt: nothing to do"; exit 0; }
pgrep -f "[m]em_watchdog.sh" > /dev/null || { setsid nohup ./mem_watchdog.sh > /dev/null 2>&1 9>&- & say "memory watchdog started"; }
# (matched against a real process's command line, interpreter first: a shell that merely mentions these names, an ssh
#  command or an editor, must not look like a running frame)
PAT='^[^ ]*(python|bash)[^ ]* ((-[^ ]+ [^ ]+ )*)[^ ]*(run_licsar_serial\.sh|licsbas_run\.py|licsar_fetch\.py|velocity\.py|coverage\.py|LiCSBAS[0-9]+[A-Za-z_0-9]*\.py|licsbas12_lowmem\.py)'
busy() { pgrep -f "$PAT" > /dev/null; }
# A process that is alive but has written nothing for a long time is stuck (2026-10-20: a download hung at 3,000 of 3,342
# files for 30 minutes and kept this supervisor believing the VM was busy). "Written nothing" = no file under data/licsbas
# changed (a log, a download, a step's output) for 40 minutes while a download runs, 120 while LiCSBAS or velocity runs
# (a quiet step is slow, not stuck). The stuck processes are stopped; the next run, 10 minutes later, restarts the queue,
# and every step resumes where it was.
active() { [ -n "$(find "$D" \( -path "$D/supervisor*" -o -name .supervisor.lock \) -prune -o -type f -mmin -"$1" -print -quit 2> /dev/null)" ]; }
stalled=false
if busy; then
  lim=120; pgrep -f '^[^ ]*python[^ ]* ((-[^ ]+ [^ ]+ )*)[^ ]*licsar_fetch\.py' > /dev/null && lim=40
  if ! active "$lim"; then
    say "stalled: nothing under data/licsbas changed for $lim minutes; stopping $(pgrep -f "$PAT" | tr '\n' ' ')"
    pkill -TERM -f "$PAT"; sleep 5; pkill -KILL -f "$PAT"; stalled=true
  fi
fi
todo=(); done_=(); gave=()
while read -r site track _; do
  [ -z "$site" ] && continue; case "$site" in \#*) continue;; esac
  F="$D/${site}_${track}"
  if [ -e "$F/velocity.done" ]; then done_+=("$site $track"); continue; fi
  if [ -e "$F/gaveup" ]; then
    n=$(cat "$F/gaveup.count" 2> /dev/null || echo 0)
    if [ -n "$(find "$F/gaveup" -mmin +360 2> /dev/null)" ] && [ "$n" -lt 3 ]; then
      echo $((n + 1)) > "$F/gaveup.count"; rm -f "$F/gaveup"; say "retrying $site $track after 6 hours (retry $((n + 1)) of 3)"
    else gave+=("$site $track"); continue; fi
  fi
  todo+=("$site $track")
done < "$PLAN"
state=idle; busy && state=running; [ "$stalled" = true ] && state=stalled_stopped
if [ "$state" = idle ] && [ ${#todo[@]} -gt 0 ]; then
  say "idle with work waiting: starting ${todo[*]}"
  setsid nohup ./run_licsar_serial.sh "${todo[@]}" >> "$D/java_coast_queue.log" 2>&1 9>&- &      # (9>&-: the child must not hold the lock)
  state=started
fi
all=false; [ ${#todo[@]} -eq 0 ] && [ ${#gave[@]} -eq 0 ] && all=true
j() { local o="" x; for x in "$@"; do o="$o\"$x\","; done; echo "[${o%,}]"; }
cat > "$D/supervisor_status.json" <<JSON
{"time": "$(date -u +%FT%TZ)", "state": "$state", "all_done": $all, "done": $(j "${done_[@]}"), "todo": $(j "${todo[@]}"), "gave_up": $(j "${gave[@]}"),
 "free_disk_gb": $(df -BG --output=avail / | tail -1 | tr -dc 0-9), "mem_available_mb": $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)}
JSON
say "$state: ${#done_[@]} done, ${#todo[@]} to do, ${#gave[@]} given up"
# cron: */10 * * * * cd /home/ubuntu/demo-lab/cases/sinking-cities/pipeline && ./queue_supervisor.sh
