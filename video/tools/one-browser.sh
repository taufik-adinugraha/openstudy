#!/bin/bash
# Runs one browser job at a time on the owner's laptop (vk stills, audit, scan, build checks that start Chrome):
# waits for the lock video/.claude-browser.lock, then for at least 20% free memory, then runs "$@".
# The owner's laptop has 8 GB of memory; two browser jobs at once once nearly froze it.
LOCK="$(cd "$(dirname "$0")/.." && pwd)/.claude-browser.lock"
until mkdir "$LOCK" 2>/dev/null; do sleep 15; done
trap 'rmdir "$LOCK" 2>/dev/null' EXIT INT TERM
free_pct() { memory_pressure -Q 2>/dev/null | awk -F': ' '/free percentage/ {gsub("%","",$2); print $2+0}'; }
while p="$(free_pct)"; [ -n "$p" ] && [ "$p" -lt 20 ]; do sleep 30; done
"$@"
