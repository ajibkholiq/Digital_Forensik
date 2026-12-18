# Modul Praktikum: Pelacakan Log & Perubahan File pada Server Terkompromi

## 1. Tujuan Praktikum
1. Memahami mekanisme akuisisi bukti dari container Docker tanpa mengubah jejak filesystem (*chain of custody*).
2. Mengorelasikan berbagai sumber log (`auth.log`, `access.log`, `audit_fs.jsonl`, dan `syslog`) untuk menyusun kronologi kejadian.
3. Mendeteksi modifikasi, penambahan, penghapusan, perubahan izin akses, dan manipulasi timestamp pada file server.

## 2. Konsep Dasar Investigasi
Dalam investigasi server pasca-insiden, tidak ada satu log pun yang berdiri sendiri; korelasi timestamp antar log autentikasi, log layanan web, dan log audit filesystem memungkinkan investigator menghubungkan akses awal dengan perubahan file di sistem. Selain itu, perbandingan hash kriptografis (`SHA-256`) terhadap baseline serta pemeriksaan perbedaan waktu modifikasi isi (*mtime*) dan waktu perubahan metadata (*ctime*) melalui `stat` dapat mengungkap upaya penyamaran jejak.

---

## 3. Langkah Kerja Investigasi

### Tahap A — Menjalankan Simulasi (Jika Belum Aktif)
```bash
docker compose up -d --build
python3 scripts/simulate_incident.py --manual
```
*(Atau gunakan `bash scripts/run_manual.sh` untuk memilih tahap secara manual.)*

---

### Tahap B — Akuisisi Bukti dari Container
Salin artefak keluar dari `forensik-server` ke folder `./evidence_acquired/` agar analisis dilakukan pada salinan bukti:

```bash
bash scripts/run_manual.sh 10
```

Atau jalankan secara manual:
```bash
mkdir -p evidence_acquired/logs evidence_acquired/baseline evidence_acquired/files
docker diff forensik-server | sort > evidence_acquired/docker_diff.txt
docker cp forensik-server:/var/log/forensik/. evidence_acquired/logs/
docker cp forensik-server:/var/lib/baseline/. evidence_acquired/baseline/
docker cp forensik-server:/var/www/html evidence_acquired/files/
docker cp forensik-server:/etc/app evidence_acquired/files/
docker cp forensik-server:/home/sysadmin evidence_acquired/files/
sha256sum evidence_acquired/logs/* > evidence_acquired/evidence_custody.sha256
```

---

### Tahap C — Pelacakan Perubahan Filesystem (*Overlay & Integrity*)
1. **Periksa daftar perubahan layer container (`A` = Added, `C` = Changed, `D` = Deleted):**
   ```bash
   grep -E '^(A|C|D) /(var/www|etc/app|home/sysadmin|var/log)' evidence_acquired/docker_diff.txt
   ```
2. **Verifikasi integritas terhadap baseline SHA-256:**
   ```bash
   docker exec forensik-server sha256sum -c /var/lib/baseline/hashes.sha256
   ```
3. **Bandingkan metadata izin akses & timestamp (`stat`):**
   ```bash
   cat evidence_acquired/baseline/metadata.txt
   docker exec forensik-server stat /var/www/html/.maint_note.txt /etc/app/accounts.conf /home/sysadmin/.ssh/authorized_keys
   ```
   *Petunjuk:* Perhatikan ketidaksesuaian antara nilai `Modify` (*mtime*) dan `Change` (*ctime*) pada `.maint_note.txt`, perubahan izin pada `accounts.conf` (`777`), serta keberadaan artefak lanjutan pada `/var/www/html/assets/app.js`, `/home/sysadmin/notes.txt`, `.bashrc`, `.staging_insider/`, `.ssh/authorized_keys`, dan `/etc/app/.cron_sync_job`.

---

### Tahap D — Pelacakan Multi-Log
1. **Periksa aktivitas audit filesystem real-time (`audit_fs.jsonl`) menggunakan `jq`:**
   ```bash
   jq -c '{timestamp, event, path, mode, size}' evidence_acquired/logs/audit_fs.jsonl
   ```
   Untuk memfilter event pada direktori tertentu:
   ```bash
   jq -c 'select(.path | startswith("/var/www") or startswith("/etc/app"))' evidence_acquired/logs/audit_fs.jsonl
   ```
2. **Periksa log autentikasi & anomali akses:**
   ```bash
   cat evidence_acquired/logs/auth.log
   cat evidence_acquired/logs/access.log
   cat evidence_acquired/logs/syslog
   ```
3. **Korelasikan temuan antar log (opsional dengan `sqlite3` atau `grep`):**
   - Periksa indikasi pemotongan log pada `syslog` (`log-watchdog`) dan cocokkan waktunya dengan event `MODIFY` pada `auth.log` serta `access.log` di `audit_fs.jsonl`.
   - Lacak aktivitas *insider threat* `sysadmin` (`192.168.10.88`, `sudo cp`) di `auth.log` dan `syslog` (`insider-audit`).
   - Cocokkan pembuatan lalu penghapusan `/var/www/html/assets/.backup_bundle.tar.gz` di `audit_fs.jsonl` dengan permintaan HTTP `GET /assets/.backup_bundle.tar.gz` dari IP `198.51.100.77` di `access.log` serta peringatan `net-monitor` di `syslog`.

---

## 4. Pelaporan & Reset Ulang
1. Isikan seluruh temuan kronologi, daftar file terdampak, hash, dan analisis ke dalam `Laporan_Hasil_Temuan.docx` atau gunakan `Laporan_Hasil_Temuan.pdf` sebagai acuan format.
2. Setelah selesai atau sebelum perekaman ulang, bersihkan lingkungan dengan:
   ```bash
   bash scripts/reset_lab.sh
   ```
