#!/usr/bin/env bash
set -euo pipefail

CONTAINER="forensik-server"
EVIDENCE_DIR="./evidence_acquired"

print_header() {
  echo ""
  echo "============================================================"
  echo "  PANEL KONTROL MANUAL - PRAKTIKUM DIGITAL FORENSIK"
  echo "============================================================"
}

acquire_evidence() {
  mkdir -p "$EVIDENCE_DIR/logs" "$EVIDENCE_DIR/baseline" "$EVIDENCE_DIR/files"
  echo "[1/4] Menyalin daftar perubahan overlay (docker diff)..."
  docker diff "$CONTAINER" | sort > "$EVIDENCE_DIR/docker_diff.txt" || true

  echo "[2/4] Menyalin seluruh log dari /var/log/forensik/..."
  docker cp "$CONTAINER:/var/log/forensik/." "$EVIDENCE_DIR/logs/"

  echo "[3/4] Menyalin baseline hash & metadata..."
  docker cp "$CONTAINER:/var/lib/baseline/." "$EVIDENCE_DIR/baseline/"

  echo "[4/4] Menyalin direktori terdampak (/var/www/html, /etc/app, /home/sysadmin)..."
  mkdir -p "$EVIDENCE_DIR/files/var/www" "$EVIDENCE_DIR/files/etc" "$EVIDENCE_DIR/files/home"
  docker cp "$CONTAINER:/var/www/html" "$EVIDENCE_DIR/files/var/www/"
  docker cp "$CONTAINER:/etc/app" "$EVIDENCE_DIR/files/etc/"
  docker cp "$CONTAINER:/home/sysadmin" "$EVIDENCE_DIR/files/home/"

  echo "Membuat hash bukti akuisisi (chain of custody)..."
  find "$EVIDENCE_DIR/logs" -type f | sort | xargs sha256sum > "$EVIDENCE_DIR/evidence_custody.sha256"
  echo "[OK] Bukti tersimpan di: $EVIDENCE_DIR"
}

run_quick_forensic_check() {
  echo "--- [A] Ringkasan Perubahan Overlay (docker diff) ---"
  docker diff "$CONTAINER" | grep -E '^(A|C|D) /(var/www|etc/app|home/sysadmin|var/log)' || true

  echo ""
  echo "--- [B] Pemeriksaan Integritas Hash Baseline (sha256sum) ---"
  docker exec "$CONTAINER" sha256sum -c /var/lib/baseline/hashes.sha256 || true

  echo ""
  echo "--- [C] 10 Event Audit Filesystem Terbaru (audit_fs.jsonl) ---"
  docker exec "$CONTAINER" tail -n 10 /var/log/forensik/audit_fs.jsonl | jq -c '{timestamp, event, path, mode, size}'
}

run_action() {
  local choice="$1"
  case "$choice" in
    1)
      echo "[*] Membangun dan menyalakan container $CONTAINER..."
      docker compose up -d --build
      ;;
    2)
      echo "[*] Status container & baseline hash:"
      docker ps --filter "name=$CONTAINER"
      docker exec "$CONTAINER" cat /var/lib/baseline/hashes.sha256
      ;;
    3)
      python3 simulate_incident.py --stage 1
      ;;
    4)
      python3 simulate_incident.py --stage 2
      ;;
    5)
      python3 simulate_incident.py --stage 3
      ;;
    6)
      python3 simulate_incident.py --stage 4
      ;;
    7)
      python3 simulate_incident.py --stage 5
      ;;
    8)
      python3 simulate_incident.py --stage 6
      ;;
    9)
      python3 simulate_incident.py --stage 7
      ;;
    10)
      acquire_evidence
      ;;
    11)
      run_quick_forensic_check
      ;;
    12)
      bash scripts/reset_lab.sh
      ;;
    0)
      echo "Keluar."
      exit 0
      ;;
    *)
      echo "[ERROR] Pilihan tidak valid: $choice"
      exit 1
      ;;
  esac
}

if [ $# -ge 1 ]; then
  run_action "$1"
  exit 0
fi

while true; do
  print_header
  echo "  [1] Bangun & Nyalakan Container (docker compose up -d --build)"
  echo "  [2] Cek Status Container & Baseline Hash"
  echo "  [3] Simulasi Tahap 1: Trafik Normal Server (Noise)"
  echo "  [4] Simulasi Tahap 2: Fase Initial Access"
  echo "  [5] Simulasi Tahap 3: Fase Modification & Persistence"
  echo "  [6] Simulasi Tahap 4: Fase Defense Evasion"
  echo "  [7] Simulasi Tahap 5: Web Asset Tampering & Manipulasi access.log"
  echo "  [8] Simulasi Tahap 6: Insider Threat & Staging Data Sensitif"
  echo "  [9] Simulasi Tahap 7: Persistensi Cron/SSH & Eksfiltrasi Arsip"
  echo " [10] Akuisisi Bukti ke Host (./evidence_acquired/)"
  echo " [11] Inspeksi Cepat Log & Integritas File"
  echo " [12] Reset Lab ke Kondisi Bersih (Siap Ulang)"
  echo "  [0] Keluar"
  echo "------------------------------------------------------------"
  read -rp "Pilih menu [0-12]: " opt
  run_action "$opt"
done
