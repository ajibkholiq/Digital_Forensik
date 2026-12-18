#!/usr/bin/env bash
set -euo pipefail

CONTAINER="forensik-server"
EVIDENCE_DIR="./evidence_acquired"

echo "[1/4] Menghentikan dan menghapus container lama..."
docker compose down -v --remove-orphans -t 1

if [ -d "$EVIDENCE_DIR" ]; then
  echo "[2/4] Membersihkan direktori akuisisi lama ($EVIDENCE_DIR)..."
  rm -rf "$EVIDENCE_DIR"
else
  echo "[2/4] Tidak ada direktori akuisisi lama yang perlu dihapus."
fi

echo "[3/4] Menyalakan ulang container $CONTAINER dari kondisi baseline..."
docker compose up -d

echo "[4/4] Menunggu layanan simulasi siap..."
for _ in $(seq 1 15); do
  if docker exec "$CONTAINER" test -f /var/log/forensik/audit_fs.jsonl 2>/dev/null; then
    break
  fi
  sleep 0.5
done

echo ""
echo "[OK] Lingkungan praktikum telah di-reset bersih dan siap digunakan ulang."
docker ps --filter "name=$CONTAINER" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
