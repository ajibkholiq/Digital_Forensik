# Naskah Narasi Video: Investigasi Forensik Digital & Respons Insiden (`#INC-2026-1217-01`)

> **Target Host:** `forensik-server` (Container ID `e77a795e8456`, image `forensik-lab:latest`, port `127.0.0.1:8088->8080/tcp`)  
> **Estimasi Durasi Video:** 12–15 menit (tempo tenang, artikulasi jelas, memadukan presentasi 32 slide `Langkah_Simulasi_Forensik.pptx`, demo terminal, dan penutup dokumen laporan 10 bagian `Laporan_Hasil_Temuan.pdf`)  
> **Aset Visual Pendukung:**
> - Presentasi Utama (32 Slide): [Langkah_Simulasi_Forensik.pptx](file:///run/media/ajibabkh/GM/digital%20forensik%20uas/Langkah_Simulasi_Forensik.pptx)
> - Laporan Rinci (6 Halaman / 10 Bagian): [Laporan_Hasil_Temuan.pdf](file:///run/media/ajibabkh/GM/digital%20forensik%20uas/Laporan_Hasil_Temuan.pdf) & [Laporan_Hasil_Temuan.docx](file:///run/media/ajibabkh/GM/digital%20forensik%20uas/Laporan_Hasil_Temuan.docx)
> - Diagram 1 (Arsitektur & Akuisisi): [01_arsitektur_forensik.png](file:///run/media/ajibabkh/GM/digital%20forensik%20uas/diagrams/01_arsitektur_forensik.png)
> - Diagram 2 (Kronologi 7 Fase): [02_kronologi_serangan_7_fase.png](file:///run/media/ajibabkh/GM/digital%20forensik%20uas/diagrams/02_kronologi_serangan_7_fase.png)
> - Diagram 3 (Pembuktian Anti-Forensik): [03_korelasi_log_dan_evasion.png](file:///run/media/ajibabkh/GM/digital%20forensik%20uas/diagrams/03_korelasi_log_dan_evasion.png)

---

## Peta Sinkronisasi Segmen Video & Slide PPT (32 Slide)

| Segmen | Estimasi Waktu | Cakupan Slide PPT | Fokus Visual & Demo Layar |
| :--- | :--- | :--- | :--- |
| **Segmen 1** | `00:00 – 01:30` | **Slide 1–6** | Pembukaan kasus, ringkasan, Landasan Teori DFIR I–II, 7 fase & Diagram 1 |
| **Segmen 2** | `01:30 – 02:45` | **Slide 7–8** | Triage host & verifikasi integritas baseline (`sha256sum -c`) |
| **Segmen 3** | `02:45 – 04:00` | **Slide 9–10** | Akuisisi non-destruktif (`docker diff`, `docker cp`) & *Chain of Custody* |
| **Segmen 4** | `04:00 – 06:15` | **Slide 11–16** | Korelasi `docker_diff.txt`, `auth.log`, `access.log`, `syslog` & `audit_fs.jsonl` |
| **Segmen 5** | `06:15 – 08:00` | **Slide 17–19** | Pembuktian anti-forensik (Diagram 3), `stat` MACB (*timestomping*) & hash penuh |
| **Segmen 6** | `08:00 – 10:30` | **Slide 20–24** | Bedah artefak web, `app.js`, *insider threat*, persistensi & eksfiltrasi |
| **Segmen 7** | `10:30 – 12:00` | **Slide 25–28** | Kronologi 7 fase (Diagram 2), MITRE ATT&CK, matriks 13 berkas & Laporan Rinci |
| **Segmen 8** | `12:00 – 13:45` | **Slide 29–32** | Katalog IoC, mitigasi, *hardening* SIEM WORM & pemulihan bersih (`OK`) |

---

## Ringkasan Alur Bukti & Korelasi (Referensi Visual)

```mermaid
flowchart LR
    EXT["Aktor Eksternal (203.0.113.45 / 198.51.100.77)"] -->|"SSH websvc / HTTP"| WEB["Portal & Web Logger (server_app.py)"]
    INT["Aktor Internal (192.168.10.88)"] -->|"sudo cp / sysadmin"| LOGS["Direktori Log (/var/log/forensik/)"]
    WEB -->|"access.log"| LOGS
    DIR["Target Produksi (/var/www/html, /etc/app, /home/sysadmin)"] -->|"inotifywait real-time"| AUD["audit_fs.jsonl (68 event)"]
    AUD --> LOGS
    BASE["Baseline (/var/lib/baseline/)"] -->|"sha256sum -c"| ACQ["Salinan Bukti (./evidence_acquired/)"]
    LOGS -->|"docker cp"| ACQ
    ACQ -->|"sha256sum"| COC["evidence_custody.sha256"]
```

---

## Segmen 1 — Pembukaan, Ruang Lingkup & Arsitektur Kasus (`00:00 – 01:15`)

- **Visual Layar:**
  - Tampilkan **Slide 1** (Sampul Kasus `#INC-2026-1217-01`), lanjut **Slide 2** (Ringkasan Eksekutif), **Slide 3–4** (Landasan Teori DFIR I–II: NIST SP 800-86, RFC 3227, Multi-Log, MACB), **Slide 5** (Gambaran 7 Fase & Sumber Artefak), lalu jeda 10–15 detik pada **Slide 6** (**Diagram 1: `01_arsitektur_forensik.png`**).
- **Narasi (Voice-Over):**
  > "Halo, selamat datang dalam demonstrasi investigasi forensik digital dan respons insiden untuk kasus nomor `INC-2026-1217-01` pada server portal internal `forensik-server`.  
  > Pada insiden tanggal 17 Desember 2026 pukul 10:36 WIB ini, seluruh rangkaian serangan berlangsung sangat cepat—hanya sekitar 11 detik inti serangan, dari pukul `10:36:17` hingga `10:36:28`—namun dampaknya berlapis: mulai dari akses SSH tidak sah, perusakan halaman web dan konfigurasi server, upaya penghapusan jejak atau *defense evasion*, penyalahgunaan akses internal, hingga pemasangan persistensi dan eksfiltrasi data sensitif.  
  > Sebagai tim DFIR, prinsip utama kita adalah melakukan *triage* cepat, menyalin barang bukti secara non-destruktif dengan menjaga *chain of custody*, lalu merekonstruksi kejadian secara objektif lewat korelasi empat sumber log dan audit *filesystem real-time*."

---

## Segmen 2 — Tahap 1: Triage Host & Verifikasi Integritas Baseline (`01:15 – 02:30`)

- **Visual Layar:**
  - Tampilkan **Slide 7** (Tahap 1A: Triage Awal) dan **Slide 8** (Tahap 1B: Deteksi Penyimpangan Integritas), lalu beralih ke rekaman layar terminal.
- **Narasi (Voice-Over):**
  > "Tahap pertama adalah *triage* awal pada host target. Kita pastikan container `forensik-server` masih berjalan pada port `127.0.0.1:8088`, lalu langsung kita uji integritas seluruh tujuh berkas produksi terhadap *baseline* SHA-256 yang sudah dibekukan sebelumnya di `/var/lib/baseline/hashes.sha256`."
- **Command Terminal:**
```bash
docker ps --filter "name=forensik-server" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
docker exec forensik-server sha256sum -c /var/lib/baseline/hashes.sha256
```
- **Output Aktual di Terminal:**
```text
NAMES             STATUS             PORTS
forensik-server   Up About an hour   127.0.0.1:8088->8080/tcp

/etc/app/accounts.conf: OK
/etc/app/server.conf: FAILED
/home/sysadmin/.bashrc: FAILED
/home/sysadmin/notes.txt: FAILED
sha256sum: /var/www/html/about.html: No such file or directory
/var/www/html/about.html: FAILED open or read
/var/www/html/assets/app.js: FAILED
/var/www/html/index.html: FAILED
sha256sum: WARNING: 1 listed file could not be read
sha256sum: WARNING: 5 computed checksums did NOT match
```
- **Narasi Lanjutan (Sorot hasil `FAILED` dan `OK` di layar):**
  > "Hasilnya langsung terlihat jelas: dari tujuh berkas *baseline*, lima berkas gagal verifikasi *checksum*—yaitu `server.conf`, `.bashrc`, `notes.txt`, `assets/app.js`, dan `index.html`—dan satu berkas, `about.html`, hilang dari sistem. Hanya `accounts.conf` yang berstatus `OK`. Tapi jangan tertipu status `OK` pada `sha256sum`, karena `sha256sum` hanya memeriksa isi berkas, bukan izin akses atau metadata-nya—hal ini akan kita buktikan sebentar lagi."

---

## Segmen 3 — Tahap 2: Akuisisi Non-Destruktif & *Chain of Custody* (`02:30 – 03:45`)

- **Visual Layar:**
  - Tampilkan **Slide 9** (Tahap 2A: Akuisisi Bukti) dan **Slide 10** (Tahap 2B: Penguncian *Chain of Custody*), lalu jalankan perintah akuisisi di terminal.
- **Narasi (Voice-Over):**
  > "Sebelum membedah log lebih jauh, kita wajib memindahkan seluruh bukti ke direktori kerja lokal `./evidence_acquired/` agar sistem asli tidak terkontaminasi oleh aktivitas analisis kita. Kita ambil daftar perubahan layer container lewat `docker diff`, salin seluruh log, *baseline*, dan tiga direktori terdampak, lalu kunci integritas paket log dengan `sha256sum` ke `evidence_custody.sha256`."
- **Command Terminal:**
```bash
mkdir -p evidence_acquired/logs evidence_acquired/baseline \
  evidence_acquired/files/var/www evidence_acquired/files/etc evidence_acquired/files/home

docker diff forensik-server | sort > evidence_acquired/docker_diff.txt
docker cp forensik-server:/var/log/forensik/. evidence_acquired/logs/
docker cp forensik-server:/var/lib/baseline/. evidence_acquired/baseline/
docker cp forensik-server:/var/www/html evidence_acquired/files/var/www/
docker cp forensik-server:/etc/app evidence_acquired/files/etc/
docker cp forensik-server:/home/sysadmin evidence_acquired/files/home/

find evidence_acquired/logs -type f | sort | xargs sha256sum > evidence_acquired/evidence_custody.sha256
cat evidence_acquired/evidence_custody.sha256
sha256sum -c evidence_acquired/evidence_custody.sha256
```
- **Output Aktual di Terminal:**
```text
d86471c65cef4ef81f66422baaa8f3d94ddf300b15544c718eb365959df83c26  evidence_acquired/logs/access.log
e2afbcb2421263d6d0082123c33c228b91c33523fcbc538b6da6ee62ba24bcde  evidence_acquired/logs/audit_fs.jsonl
cc9e348278cbbf4cef7db7948773a07a7e2758cf4f15e597ecdd79e714c94d1f  evidence_acquired/logs/auth.log
fc232fe3b0509354fefc2691e97d5c6ee8f08663c1cdc7f61dbf5621124c6625  evidence_acquired/logs/syslog

evidence_acquired/logs/access.log: OK
evidence_acquired/logs/audit_fs.jsonl: OK
evidence_acquired/logs/auth.log: OK
evidence_acquired/logs/syslog: OK
```
- **Narasi Lanjutan:**
  > "Keempat paket log—`access.log`, `audit_fs.jsonl`, `auth.log`, dan `syslog`—kini tercatat hash SHA-256 penuhnya dan terverifikasi `OK`. Mulai tahap ini, seluruh analisis log dilakukan pada salinan bukti di `./evidence_acquired/`."

---

## Segmen 4 — Tahap 3: Korelasi Multi-Log & Audit Filesystem (`03:45 – 06:00`)

- **Visual Layar:**
  - Gunakan **Slide 11–16** (`Tahap 3A` s.d. `3F`: `docker_diff.txt`, `auth.log`, `access.log`, `syslog`, dan `audit_fs.jsonl`) sambil bergantian menampilkan hasil grep/cat/jq di terminal.
- **Narasi (Voice-Over):**
  > "Kita mulai pemetaan awal dari `docker_diff.txt`. Dengan memfilter direktori `/var/www`, `/etc/app`, `/home/sysadmin`, dan `/var/log`, kita langsung melihat kode `A` untuk berkas baru seperti `.maint_note.txt`, `.profile_backup`, `.staging_insider`, `.ssh/authorized_keys`, dan `.cron_sync_job`; kode `C` untuk berkas yang berubah; serta kode `D` untuk `about.html` yang dihapus.  
  > Sekarang kita baca ketiga log utama—`auth.log`, `access.log`, dan `syslog`—lalu kita gabungkan dengan jejak *real-time* `audit_fs.jsonl`."
- **Command Terminal:**
```bash
grep -E '^(A|C|D) /(var/www|etc/app|home/sysadmin|var/log)' evidence_acquired/docker_diff.txt
cat evidence_acquired/logs/auth.log
cat evidence_acquired/logs/access.log
cat evidence_acquired/logs/syslog
```
- **Narasi Korelasi Lintas Log (Sorot bagian penting tiap log):**
  > "Mari kita perhatikan korelasi krusial di tiga log ini:  
  > Pertama di `auth.log`: pukul `10:36:17` terlihat aktivitas normal `sysadmin` dari `192.168.10.15`. Namun satu detik kemudian, pukul `10:36:18`, IP eksternal `203.0.113.45` melakukan dua percobaan password gagal untuk `admin_test` dan `websvc`, lalu tiba-tiba muncul baris `pam_unix(sshd:session): session opened for user websvc`. Pertanyaannya: ke mana baris `Accepted password` untuk `websvc`?  
  > Jawabannya ada di `syslog` pukul `10:36:18` dan `10:36:21`: `systemd-logind` tetap mencatat `New session 48 of user websvc from 203.0.113.45`, dan `log-watchdog[805]` langsung memunculkan `WARNING size reduction or truncation detected on auth.log`.  
  > Pola penghapusan jejak yang sama terjadi lagi di `access.log`. Pukul `10:36:18`, `203.0.113.45` mengirim `python-requests/2.31.0` untuk memindai `/index.html`, `/admin-console`, dan `/.env`. Namun saat kita lihat `access.log` sekarang, jejak URL `/admin-console` sudah hilang—hanya tersisa pesan `code 404`—dan di baris ke-10 pukul `10:36:24` muncul entri `127.0.0.1` dengan user-agent `kube-probe/1.28`, persis bersamaan dengan peringatan `log-watchdog[812]` di `syslog` bahwa `access.log` telah dimodifikasi atau dipotong barisnya.  
  > Sementara itu pada pukul `10:36:25`, `auth.log` dan `insider-audit[842]` mencatat aktivitas dari IP internal lain, `192.168.10.88`: akun `sysadmin` login via `pts/1` dan menjalankan dua kali `sudo cp` untuk menyalin `accounts.conf` dan `server.conf` ke folder tersembunyi `.staging_insider`."

- **Command Lanjutan (`audit_fs.jsonl`):**
```bash
jq -c 'select(.path | contains("auth.log") or contains("access.log") or contains("server.conf") or contains("accounts.conf"))' \
  evidence_acquired/logs/audit_fs.jsonl
```
- **Narasi Penjelas (`audit_fs.jsonl`):**
  > "Jika kita buka `audit_fs.jsonl` yang merekam event `inotifywait` secara *real-time*, seluruh manipulasi itu terbaca hingga hitungan byte! Pada pukul `10:36:20`, pengeditan `server.conf` terekam sebagai pola *atomic replacement* `sed -i` melalui berkas sementara `sedj8yyPa` dan `sedMvnTQQ` sebelum di-*rename* ke `server.conf`, serta `ATTRIB` pada `accounts.conf` menjadi `mode=777`.  
  > Lalu pukul `10:36:22`, `auth.log` menyusut dari `693` byte menjadi `586` byte—berkurang tepat `107` byte akibat penghapusan baris `Accepted password`. Dan pukul `10:36:24`, `access.log` menyusut dari `1144` byte menjadi `1031` byte—berkurang `113` byte saat baris `/admin-console` dihapus—lalu naik `91` byte ke `1122` byte ketika entri palsu `kube-probe` disisipkan."

---

## Segmen 5 — Tahap 4: Pembuktian Anti-Forensik, `stat` MACB & Hash Penuh (`06:00 – 07:45`)

- **Visual Layar:**
  - Tampilkan **Slide 17** (**Diagram 3: `03_korelasi_log_dan_evasion.png`**), lanjut **Slide 18** (Tahap 4A: `stat` MACB) dan **Slide 19** (Tahap 4B: Inventaris Hash Penuh), diselingi output `stat` di terminal.
- **Narasi (Voice-Over):**
  > "Sekarang kita buktikan teknik anti-forensik atau *defense evasion* pelaku secara kuantitatif. Ada lima teknik penyamaran jejak yang terungkap, dan dua yang paling mencolok adalah manipulasi `access.log` tadi serta *timestomping* pada `.maint_note.txt`.  
  > Pertama, lihat kembali baris ke-10 `access.log` untuk `kube-probe/1.28`: seluruh permintaan HTTP asli yang dicatat oleh `server_app.py` memiliki tanda kutip ganda di depan kata `GET` (`""GET ...`) dan kolom referer `"-"`, sedangkan baris `127.0.0.1 kube-probe/1.28` hanya memiliki satu tanda kutip (`"GET ...`) tanpa kolom referer—bukti kuat bahwa baris itu disisipkan secara manual sebagai kamuflase.  
  > Kedua, mari kita periksa metadata waktu MACB lewat `stat`."
- **Command Terminal:**
```bash
docker exec forensik-server stat -c '%n | mode=%a | size=%s | mtime=%y | ctime=%z' \
  /var/www/html/.maint_note.txt /etc/app/accounts.conf /var/www/html/assets/app.js \
  /home/sysadmin/.ssh/authorized_keys /etc/app/.cron_sync_job
```
- **Output Aktual di Terminal:**
```text
/var/www/html/.maint_note.txt | mode=644 | size=109 | mtime=2026-11-17 10:36:22.001215638 +0700 | ctime=2026-12-17 10:36:21.999691403 +0700
/etc/app/accounts.conf | mode=777 | size=117 | mtime=2026-12-17 10:35:59.284179487 +0700 | ctime=2026-12-17 10:36:20.822665414 +0700
/var/www/html/assets/app.js | mode=644 | size=327 | mtime=2026-12-17 10:36:23.494724320 +0700 | ctime=2026-12-17 10:36:23.494724320 +0700
/home/sysadmin/.ssh/authorized_keys | mode=600 | size=107 | mtime=2026-12-17 10:36:26.993801015 +0700 | ctime=2026-12-17 10:36:26.994801037 +0700
/etc/app/.cron_sync_job | mode=755 | size=109 | mtime=2026-12-17 10:36:27.291807519 +0700 | ctime=2026-12-17 10:36:27.293807562 +0700
```
- **Narasi Penjelas:**
  > "Perhatikan `.maint_note.txt`: waktu modifikasi isi (`mtime`) menunjuk ke `17 November 2026`, namun waktu perubahan inode (`ctime`) yang dikontrol kernel tetap berada pada `17 Desember 2026 pukul 10:36:21`—selisih tepat 30 hari! Ini membuktikan pelaku menjalankan `touch` untuk memundurkan timestamp file.  
  > Dan lihat baris kedua, `accounts.conf`: walaupun hash SHA-256 isinya tetap sama dengan baseline, `mode`-nya berubah dari `644` menjadi `777` (*world-writable*) dengan `ctime` melonjak ke `10:36:20`."

---

## Segmen 6 — Tahap 5: Bedah Artefak Web, *Insider Threat*, Persistensi & Eksfiltrasi (`07:45 – 10:15`)

- **Visual Layar:**
  - Tampilkan **Slide 20–24** (`Tahap 5A` s.d. `5E`) bergantian dengan pembacaan isi berkas salinan di `./evidence_acquired/files/` dan query `audit_fs.jsonl`.
- **Narasi (Voice-Over):**
  > "Sekarang kita bedah isi berkas terdampak satu per satu dari direktori salinan bukti, mulai dari layer web hingga home direktori `sysadmin`."
- **Command Terminal:**
```bash
cat evidence_acquired/files/var/www/html/index.html
cat evidence_acquired/files/etc/app/server.conf
cat evidence_acquired/files/var/www/html/.maint_note.txt
tail -n 8 evidence_acquired/files/var/www/html/assets/app.js
cat evidence_acquired/files/home/sysadmin/.profile_backup
cat evidence_acquired/files/home/sysadmin/notes.txt
cat evidence_acquired/files/home/sysadmin/.bashrc
cat evidence_acquired/files/home/sysadmin/.ssh/authorized_keys
cat evidence_acquired/files/etc/app/.cron_sync_job
jq -c 'select(.path | contains("backup_bundle"))' evidence_acquired/logs/audit_fs.jsonl
```
- **Narasi Penjelas (Sambil menyorot output di layar):**
  > "Ada lima temuan kunci dari inspeksi isi berkas ini:  
  > Pertama, pada **Slide 20**, `index.html` telah di-*deface* dengan komentar `<!-- modified: unauthorized notice -->` dan pesan `'Layanan Sedang Dalam Pemeliharaan Darurat'`, sementara `server.conf` diubah menjadi `log_level=DEBUG` dan `allow_remote_debug=true`. Di samping itu, `.maint_note.txt` menyimpan `ref_addr=203.0.113.45` dan `sync_token=9f4a2c18e7b0`.  
  > Kedua, pada **Slide 21**, skrip produksi `assets/app.js` membesar dari `133` ke `327` byte karena disisipi blok `/* analytics-patch v2.4.1-hotfix */` yang menginisialisasi endpoint C2 dan telemetri eksternal ke `https://198.51.100.77/collect`—suatu pola *supply-chain web tampering*.  
  > Ketiga, pada **Slide 22**, selain `.profile_backup` yang menyetel `HISTCONTROL=ignoreboth` dan menambahkan `PATH` ke `/var/tmp/.bin`, aktivitas *insider* `sysadmin` dari `192.168.10.88` menambahkan catatan pemindahan arsip di `notes.txt`, menyisipkan alias `pkg_cfg='tar -czf /tmp/.cfg_export.tar.gz /etc/app'` di `.bashrc`, dan menyalin `accounts.conf` serta `server.conf` ke `.staging_insider/`.  
  > Keempat, pada **Slide 23**, pelaku memasang dua jalur persistensi: kunci publik SSH `ssh-ed25519` berlabel `ops-recovery@203.0.113.45` pada `.ssh/authorized_keys` serta skrip eksekusi berkala `.cron_sync_job` tiap 15 menit atas nama user `websvc`.  
  > Kelima, pada **Slide 24**, kita merekonstruksi eksfiltrasi berkas transien `.backup_bundle.tar.gz`. Walaupun file arsipnya sudah dihapus dari web root sehingga tidak ada lagi saat akuisisi, tiga bukti menguncinya: `audit_fs.jsonl` merekam `CREATE` dan `MODIFY` berukuran `525` byte pada `10:36:27`, `access.log` mencatat `GET /assets/.backup_bundle.tar.gz` berstatus `200` oleh IP `198.51.100.77` menggunakan `curl/8.5.0`, `audit_fs.jsonl` mencatat `DELETE` di `10:36:28`, dan `syslog` `net-monitor[901]` mengeluarkan peringatan *outbound archive download*."

---

## Segmen 7 — Tahap 6: Timeline Lengkap, Matriks 13 Berkas & Laporan Rinci (`10:15 – 11:45`)

- **Visual Layar:**
  - Tampilkan **Slide 25** (**Diagram 2: `02_kronologi_serangan_7_fase.png`**), lanjut **Slide 26–28** (Timeline & MITRE ATT&CK, Matriks Web/Config & User), lalu tampilkan sekilas halaman **Laporan Hasil Temuan PDF** (6 halaman).
- **Narasi (Voice-Over):**
  > "Seluruh bukti tadi kita konsolidasikan menjadi kronologi utuh 7 fase yang terpetakan ke teknik MITRE ATT&CK—mulai dari *Valid Accounts* (`T1078`), *Timestomping* (`T1070.006`), *Indicator Removal* (`T1070.002`), *Supply-Chain / Web Asset Compromise*, hingga *Scheduled Task/Cron* (`T1053.003`), *SSH Authorized Keys* (`T1098.004`), dan *Exfiltration Over Web Service* (`T1041`).  
  > Seluruh rincian—termasuk verifikasi *Chain of Custody* penuh, analisis per fase, timeline *event-by-event*, inventaris 13 artefak berkas dengan hash SHA-256 64-karakter lengkap, lima teknik anti-forensik, katalog IoC, hingga langkah mitigasi—kini telah terdokumentasi utuh dalam laporan 10 bagian pada `Laporan_Hasil_Temuan.docx` dan `Laporan_Hasil_Temuan.pdf`."

---

## Segmen 8 — Tahap 7–8: Katalog IoC, Mitigasi, Pemulihan Bersih & Penutup (`11:45 – 13:30`)

- **Visual Layar:**
  - Tampilkan **Slide 29–31** (Katalog IoC, Mitigasi Segera, Hardening & SIEM WORM), lalu **Slide 32** (Prosedur Pemulihan & Verifikasi Akhir), dan tutup dengan demo *reset* serta verifikasi bersih di terminal.
- **Narasi (Voice-Over):**
  > "Sebagai penutup investigasi, kita tetapkan daftar *Indicators of Compromise*: IP `203.0.113.45` dan `198.51.100.77`, IP internal anomali `192.168.10.88`, user-agent `python-requests/2.31.0`, `curl/8.5.0`, dan entri palsu `kube-probe/1.28`, kunci SSH `ops-recovery@203.0.113.45`, token `9f4a2c18e7b0`, serta seluruh artefak persisten dan transien.  
  > Untuk remediasi, langkah segera mencakup pencabutan login password `websvc`, penghapusan seluruh artefak berbahaya dan kunci SSH tidak sah, pemblokiran IP berbahaya di firewall, serta pemulihan seluruh berkas dari baseline bersih—termasuk mengembalikan izin `accounts.conf` dari `777` ke `644` dan mematikan `allow_remote_debug`. Untuk pencegahan jangka panjang, kita terapkan *File Integrity Monitoring*, *Subresource Integrity* pada aset JS, pembatasan `sudo`, serta pengiriman seluruh log secara *real-time* ke server SIEM eksternal bersifat *append-only* atau WORM.  
  > Mari kita jalankan pemulihan lingkungan ke kondisi baseline bersih dan lakukan verifikasi akhir sesuai daftar periksa laporan."
- **Command Terminal:**
```bash
bash scripts/reset_lab.sh
docker exec forensik-server sha256sum -c /var/lib/baseline/hashes.sha256
docker diff forensik-server | grep -E '^(A|C|D) /(var/www|etc/app|home/sysadmin)' || echo "BERSIH - Tidak ada penyimpangan"
curl -sI http://127.0.0.1:8088/index.html | head -n 1
curl -sI http://127.0.0.1:8088/about.html | head -n 1
```
- **Output Pemulihan Bersih:**
```text
/etc/app/accounts.conf: OK
/etc/app/server.conf: OK
/home/sysadmin/.bashrc: OK
/home/sysadmin/notes.txt: OK
/var/www/html/about.html: OK
/var/www/html/assets/app.js: OK
/var/www/html/index.html: OK
BERSIH - Tidak ada penyimpangan
HTTP/1.0 200 OK
HTTP/1.0 200 OK
```
- **Narasi Penutup:**
  > "Seluruh tujuh berkas produksi kembali berstatus `OK`, tidak ada lagi sisa artefak tambahan pada direktori kerja, dan baik `/index.html` maupun `/about.html` kembali merespons `200 OK`. Dengan ini investigasi kasus `INC-2026-1217-01` dinyatakan tuntas. Terima kasih telah menyimak laporan investigasi forensik digital ini."
