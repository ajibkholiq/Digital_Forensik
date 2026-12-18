#!/usr/bin/env bash
set -euo pipefail

LOG_DIR="/var/log/forensik"
mkdir -p "$LOG_DIR"
touch "$LOG_DIR/auth.log" "$LOG_DIR/access.log" "$LOG_DIR/syslog" "$LOG_DIR/audit_fs.jsonl"

# Catat event startup ke syslog
echo "$(date '+%b %d %H:%M:%S') forensik-server systemd[1]: Started Portal Layanan Web & Audit Filesystem." >> "$LOG_DIR/syslog"

# Watcher real-time perubahan file ke format JSON Lines
(
  inotifywait -m -r \
    --exclude 'audit_fs\.jsonl$' \
    -e create -e modify -e delete -e move -e attrib \
    --format '%T|%e|%w%f' \
    --timefmt '%Y-%m-%dT%H:%M:%S%z' \
    /var/www/html /etc/app /home/sysadmin /var/log/forensik 2>/dev/null \
  | while IFS='|' read -r ts event filepath; do
      size="0"
      mode="-"
      if [ -e "$filepath" ]; then
        size=$(stat -c '%s' "$filepath" 2>/dev/null || echo "0")
        mode=$(stat -c '%a' "$filepath" 2>/dev/null || echo "-")
      fi
      jq -cn \
        --arg timestamp "$ts" \
        --arg event "$event" \
        --arg path "$filepath" \
        --arg mode "$mode" \
        --argjson size "${size:-0}" \
        '{timestamp: $timestamp, event: $event, path: $path, mode: $mode, size: $size}' >> "$LOG_DIR/audit_fs.jsonl"
    done
) &

# Jalankan web server simulasi sebagai proses utama
exec python3 /opt/forensik/server_app.py
