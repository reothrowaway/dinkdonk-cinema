#!/usr/bin/env bash
# Prints the newest Codex usage numbers from Codex's own session logs (~/.codex/sessions): weekly limit used,
# when it resets, and the credit balance (credits are spent only once the weekly limit is at 100%).
# Codex sometimes rewrites old session files, so the newest reading is chosen by its timestamp, not by file date.
# The last line is always the usage line (callers use `tail -1`).
#
# Reset log (owner, 20 Dec 2026: "log and tell me"; the weekly limit keeps resetting days before its stated date):
# each new reading is compared with the last one kept in cache/codex-usage-last.txt (local, git-ignored). When the
# stated reset date jumps forward by more than a day, the limit has reset: a line goes to cache/codex-resets.log and to
# cache/codex-resets-untold.txt. Every call prints the untold lines first, starting with CODEX_RESET, until an agent
# has told the owner and runs `codex-usage.sh --told`.
CACHE="$(cd "$(dirname "$0")/../.." && pwd)/cache"
UNTOLD="$CACHE/codex-resets-untold.txt"
if [ "${1:-}" = --told ]; then rm -f "$UNTOLD"; echo "codex resets marked as told"; exit 0; fi
line=$(for f in $(ls -t ~/.codex/sessions/*/*/*/*.jsonl 2>/dev/null | head -8); do grep '"rate_limits"' "$f" | tail -1; done |
  awk -F'"timestamp":"' 'NF > 1 { split($2, t, "\""); print t[1] "\t" $0 }' | sort | tail -1 | cut -f2-)
[ -z "$line" ] && { echo "no Codex usage data found"; exit 1; }
used=$(grep -o '"primary":{"used_percent":[0-9.]*' <<<"$line" | grep -o '[0-9.]*$')
reset=$(grep -o '"primary":{[^}]*"resets_at":[0-9]*' <<<"$line" | grep -o '[0-9]*$')
bal=$(grep -o '"balance":"[0-9.]*"' <<<"$line" | grep -o '[0-9.]*' | head -1)
ts=$(grep -o '"timestamp":"[^"]*"' <<<"$line" | head -1 | cut -d'"' -f4)
fmt() { date -d @"$1" '+%d %b %Y %H:%M'; }
now=$(date -d "$ts" +%s 2>/dev/null)
if [ -n "$now" ] && [ -n "$reset" ] && mkdir -p "$CACHE" 2>/dev/null; then
  LAST="$CACHE/codex-usage-last.txt"
  read -r pnow pused preset 2>/dev/null < "$LAST"
  if [ -z "${pnow:-}" ] || [ "$now" -gt "$pnow" ]; then
    if [ -n "${preset:-}" ] && [ "$reset" -gt $((preset + 86400)) ]; then
      if [ "$now" -lt "$preset" ]; then
        when="at least $(awk -v a="$preset" -v b="$now" 'BEGIN { printf "%.1f", (a - b) / 86400 }') days early"
      else when="on schedule or later"; fi
      msg="CODEX_RESET weekly limit reset: ${pused}% -> ${used}% between $(fmt "$pnow") and $(fmt "$now"); stated reset was $(fmt "$preset"), so ${when}; next stated reset $(fmt "$reset")"
      echo "$(date '+%d %b %Y %H:%M') $msg" >> "$CACHE/codex-resets.log"
      echo "$msg" >> "$UNTOLD"
    fi
    echo "$now $used $reset" > "$LAST"
  fi
fi
[ -s "$UNTOLD" ] && cat "$UNTOLD"
echo "codex weekly used: ${used}%  resets: $(date -d @"$reset" '+%d %b %Y %H:%M')  credits: ${bal:-n/a}  (as of $ts)"
