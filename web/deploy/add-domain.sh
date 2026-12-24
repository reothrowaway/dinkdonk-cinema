#!/usr/bin/env bash
# Adds a name to the cinema's site on the server. The names already there, and the other sites in the same Caddyfile
# (the clubs), stay as they are, so old links keep working. Point the name's A record at the server first.
# Usage (Git Bash): bash web/deploy/add-domain.sh cinema.example.com
#   DD_HOST and DD_KEY change the server and the SSH key.
set -euo pipefail
NAME="${1:?usage: add-domain.sh <domain>}"
HOST="${DD_HOST:-2.29.56.208}"
KEY="${DD_KEY:-$HOME/.ssh/dinkdonk_cinema_v2_ed25519}"
[[ "$NAME" =~ ^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$ ]] || { echo "not a domain name: $NAME"; exit 1; }

ssh -i "$KEY" -o IdentitiesOnly=yes "root@$HOST" bash -s -- "$NAME" "$HOST" <<'REMOTE'
set -euo pipefail
NAME="$1"; HOST="$2"; F=/etc/caddy/Caddyfile
getent ahostsv4 "$NAME" | grep -q "^$HOST " || { echo "$NAME does not point at $HOST yet (its A record); nothing changed"; exit 1; }
# the first site block is the cinema's
LINE="$(grep -n -m1 '{$' "$F" | cut -d: -f1)"
sed -n "${LINE}p" "$F" | grep -q "${HOST//./-}.sslip.io" || { echo "the first site in $F is not the cinema's; nothing changed"; exit 1; }
if sed -n "${LINE}p" "$F" | tr -d ',{' | tr ' ' '\n' | grep -qxF "$NAME"; then echo "$NAME is already there"; exit 0; fi
NEW="$(mktemp)"
sed "${LINE}s/^/$NAME, /" "$F" > "$NEW"
caddy validate --adapter caddyfile --config "$NEW" >/dev/null 2>&1 || { echo "Caddy refused the new file; nothing changed"; rm -f "$NEW"; exit 1; }
cp -p "$F" "$F.before-$NAME"
cat "$NEW" > "$F"; rm -f "$NEW"
systemctl reload caddy
sed -n "${LINE}p" "$F"
REMOTE
echo "live in a minute: https://$NAME/"
