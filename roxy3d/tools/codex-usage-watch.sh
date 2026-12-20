#!/bin/bash
# Checks Codex weekly usage every 5 min while an Astra job runs. Exits (waking Claude) on: WARN90 (first time >=90% used),
# PAUSE95 (>=95% used), ASTRA_DONE (job log ended), CODEX_RESET (the weekly limit reset; tell the owner). Readings go to usage-watch.log next to the job's log.
# Usage: codex-usage-watch.sh <job output folder> [job log file name, default astra-run.log]
O="$1"; LOG="${2:-astra-run.log}"; T=/c/Users/maxsp/Desktop/Angelthump_H264_4K/standby/roxy3d/tools/codex-usage.sh
while true; do
  full=$(bash "$T" 2>&1); r=$(tail -1 <<<"$full"); echo "$(date '+%d %b %H:%M') $r" >> "$O/usage-watch.log"
  # a Codex weekly reset (codex-usage.sh, owner 20 Dec 2026: "log and tell me") wakes Claude to tell the owner, once
  x=$(grep -m1 '^CODEX_RESET' <<<"$full"); if [ -n "$x" ] && ! grep -qF "$x" "$O/usage-watch.log"; then echo "$(date '+%d %b %H:%M') $x" >> "$O/usage-watch.log"; echo "$x"; exit 0; fi
  pct=$(echo "$r" | grep -o 'used: [0-9.]*' | grep -o '[0-9.]*$')
  if [ -n "$pct" ] && awk "BEGIN{exit !($pct>=95)}"; then echo "PAUSE95 $r"; exit 0; fi
  if [ -n "$pct" ] && [ ! -f "$O/.warned90" ] && awk "BEGIN{exit !($pct>=90)}"; then touch "$O/.warned90"; echo "WARN90 $r"; exit 0; fi
  for i in $(seq 10); do grep -qE '^exit [0-9]+$' "$O/$LOG" 2>/dev/null && { echo "ASTRA_DONE $r"; exit 0; }; sleep 30; done
done
