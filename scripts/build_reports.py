#!/usr/bin/env python3
"""Generator Laporan Hasil Investigasi Forensik Digital & Respons Insiden (.docx dan .pdf).

Mendukung tiga mode:
- Default: laporan hasil investigasi rinci insiden INC-2026-1217-01 pada
  host forensik-server (observasi 2026-12-17 10:36 WIB).
- --from-evidence: membangun laporan dinamis langsung dari artefak akuisisi
  pada direktori ./evidence_acquired/.
- --template: menghasilkan formulir template kosong siap isi.
"""

import argparse
import hashlib
import json
import os
import zipfile
from datetime import datetime
from pathlib import Path
from lxml import etree

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QMarginsF, QSizeF
from PyQt6.QtGui import QPageLayout, QPageSize, QPdfWriter, QTextDocument
from PyQt6.QtWidgets import QApplication

ROOT_DIR = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = ROOT_DIR / "evidence_acquired"
DOCX_OUT = ROOT_DIR / "Laporan_Hasil_Temuan.docx"
PDF_OUT = ROOT_DIR / "Laporan_Hasil_Temuan.pdf"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _wrap_hash(h: str, width: int = 32) -> str:
    return "\n".join(h[i:i + width] for i in range(0, len(h), width))


def _load_baseline_hashes(baseline_file: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    if not baseline_file.exists():
        return hashes
    for line in baseline_file.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            hashes[parts[1].strip()] = parts[0].strip()
    return hashes


def _load_baseline_metadata(meta_file: Path) -> dict[str, tuple[str, str, str]]:
    meta: dict[str, tuple[str, str, str]] = {}
    if not meta_file.exists():
        return meta
    for line in meta_file.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split("|")
        if len(parts) == 4:
            meta[parts[0]] = (parts[1], parts[2], parts[3])
    return meta


def _load_docker_diff(diff_file: Path) -> dict[str, str]:
    statuses: dict[str, str] = {}
    if not diff_file.exists():
        return statuses
    prefixes = ("/var/www/html/", "/etc/app/", "/home/sysadmin/")
    for line in diff_file.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) == 2 and parts[1].startswith(prefixes):
            statuses[parts[1]] = parts[0]
    return statuses


def _summarize_audit_events(audit_file: Path) -> dict[str, list[dict]]:
    by_path: dict[str, list[dict]] = {}
    if not audit_file.exists():
        return by_path
    for line in audit_file.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        by_path.setdefault(ev.get("path", ""), []).append(ev)
    return by_path


def _build_evidence_data() -> dict:
    """Susun laporan rinci dinamis langsung dari salinan bukti ./evidence_acquired/."""
    logs_dir = EVIDENCE_DIR / "logs"
    baseline_hashes = _load_baseline_hashes(EVIDENCE_DIR / "baseline" / "hashes.sha256")
    baseline_meta = _load_baseline_metadata(EVIDENCE_DIR / "baseline" / "metadata.txt")
    diff_map = _load_docker_diff(EVIDENCE_DIR / "docker_diff.txt")
    audit_by_path = _summarize_audit_events(logs_dir / "audit_fs.jsonl")

    custody_rows: list[list[str]] = []
    for log_name, desc in (
        ("access.log", "Log akses HTTP portal web (server_app.py)"),
        ("audit_fs.jsonl", "Log audit filesystem real-time (inotifywait -> JSONL)"),
        ("auth.log", "Log autentikasi SSH & eskalasi hak akses sudo"),
        ("syslog", "Log daemon sistem, watchdog integritas & network monitor"),
    ):
        p = logs_dir / log_name
        if p.exists():
            raw = p.read_text(encoding="utf-8", errors="replace")
            line_cnt = len([ln for ln in raw.splitlines() if ln.strip()])
            custody_rows.append([
                f"./evidence_acquired/logs/{log_name}",
                f"{p.stat().st_size} byte ({line_cnt} baris)",
                _wrap_hash(_sha256_file(p)),
                desc,
            ])

    timeline: list[list[str]] = []
    for line in (logs_dir / "auth.log").read_text(encoding="utf-8", errors="replace").splitlines() if (logs_dir / "auth.log").exists() else []:
        t_part = line[:15]
        phase = "Baseline" if "192.168.10.15" in line else ("Insider Threat" if "192.168.10.88" in line or "staging_insider" in line else "Initial Access")
        actor = "192.168.10.x (sysadmin)" if "sysadmin" in line else "203.0.113.45 (websvc)"
        msg = line.split(": ", 1)[1] if ": " in line else line
        timeline.append([t_part[7:], "auth.log", actor, msg, phase])

    for line in (logs_dir / "access.log").read_text(encoding="utf-8", errors="replace").splitlines() if (logs_dir / "access.log").exists() else []:
        ip = line.split()[0] if line.split() else "-"
        ts_start = line.find("[")
        ts_str = line[ts_start + 13:ts_start + 21] if ts_start != -1 else "-"
        phase = "Baseline" if ip.startswith("192.168.") and "app.js" not in line else (
            "Persist & Exfil" if ".backup_bundle.tar.gz" in line else (
                "Web Tampering" if "app.js" in line or "kube-probe" in line else (
                    "Defense Evasion" if ".maint_note.txt" in line else "Initial Access"
                )
            )
        )
        timeline.append([ts_str, "access.log", ip, line[ts_start + 29:] if ts_start != -1 else line, phase])

    for line in (logs_dir / "syslog").read_text(encoding="utf-8", errors="replace").splitlines() if (logs_dir / "syslog").exists() else []:
        t_part = line[:15]
        msg = line.split(": ", 1)[1] if ": " in line else line
        phase = "Defense Evasion" if "log-watchdog" in line and "auth.log" in line else (
            "Web Tampering" if "log-watchdog" in line and "access.log" in line else (
                "Insider Threat" if "insider-audit" in line else (
                    "Persist & Exfil" if "net-monitor" in line or "websvc" in line else (
                        "Modification" if "app-monitor" in line else "Baseline"
                    )
                )
            )
        )
        timeline.append([t_part[7:], "syslog", "lokal (host)", msg, phase])

    timeline.sort(key=lambda r: r[0])
    if not timeline:
        timeline = [["-", "-", "-", "Belum ada entri log di ./evidence_acquired/logs/", "-"]]

    files_root = EVIDENCE_DIR / "files"
    all_paths = sorted(set(baseline_hashes.keys()) | set(diff_map.keys()))
    file_rows: list[list[str]] = []
    for container_path in all_paths:
        local_file = files_root / container_path.lstrip("/")
        if local_file.is_dir():
            continue
        base_hash = baseline_hashes.get(container_path)
        b_meta = baseline_meta.get(container_path)
        diff_status = diff_map.get(container_path, "-")
        events = audit_by_path.get(container_path, [])
        ev_summary = ", ".join(sorted({e.get("event", "") for e in events if e.get("event")})) or "-"
        last_mode = events[-1].get("mode", "-") if events else "-"
        last_ts = events[-1].get("timestamp", "-") if events else "-"

        if base_hash and not local_file.exists():
            file_rows.append([
                container_path,
                diff_status if diff_status != "-" else "D",
                f"Base: {_wrap_hash(base_hash)}\nAkhir: HILANG",
                f"Base mode={b_meta[0] if b_meta else '-'}, size={b_meta[1] if b_meta else '-'}B\nAudit: {ev_summary} ({last_ts})",
                "File baseline terhapus saat insiden berlangsung",
            ])
        elif base_hash and local_file.exists():
            cur_hash = _sha256_file(local_file)
            cur_size = local_file.stat().st_size
            if cur_hash != base_hash:
                file_rows.append([
                    container_path,
                    diff_status if diff_status != "-" else "C",
                    f"Base:  {_wrap_hash(base_hash)}\nAkhir: {_wrap_hash(cur_hash)} (FAILED)",
                    f"mode={last_mode}, size={b_meta[1] if b_meta else '-'}B -> {cur_size}B\nAudit: {ev_summary} ({last_ts})",
                    "Integritas konten gagal (dimodifikasi pasca-baseline)",
                ])
            elif diff_status != "-" or any(e.get("event") == "ATTRIB" for e in events):
                file_rows.append([
                    container_path,
                    diff_status if diff_status != "-" else "C",
                    f"Base:  {_wrap_hash(base_hash)}\nAkhir: SAMA (Isi OK)",
                    f"mode={b_meta[0] if b_meta else '-'} -> {last_mode}, size={cur_size}B\nAudit: {ev_summary} ({last_ts})",
                    "Isi tetap, namun izin akses/atribut file diubah",
                ])
        elif not base_hash and local_file.exists():
            cur_hash = _sha256_file(local_file)
            cur_size = local_file.stat().st_size
            file_rows.append([
                container_path,
                diff_status if diff_status != "-" else "A",
                f"Base:  (Tidak ada)\nAkhir: {_wrap_hash(cur_hash)}",
                f"mode={last_mode}, size={cur_size}B\nAudit: {ev_summary} ({last_ts})",
                "Artefak baru ditambahkan pasca-baseline",
            ])

    for staged_path in sorted(p for p in audit_by_path if ".backup_bundle.tar.gz" in p and p not in all_paths):
        evs = audit_by_path[staged_path]
        file_rows.append([
            staged_path,
            "Transient",
            "Sementara (525B) -> DIHAPUS",
            "\n".join(f"{e.get('timestamp')} {e.get('event')} size={e.get('size')}B" for e in evs),
            "Arsip staging eksfiltrasi dibuat, diunduh via HTTP, lalu dihapus",
        ])

    now_str = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    return {
        "subtitle": f"Laporan Investigasi Rinci DFIR — Bukti Akuisisi ./evidence_acquired/ (Disusun: {now_str})",
        "identity": [
            ["Nomor Kasus / Investigator", "INC-2026-1217-01 — Tim Digital Forensics & Incident Response (DFIR)"],
            ["Waktu Pembuatan Laporan", now_str],
            ["Objek & Lokasi Bukti", "Host Linux forensik-server (Portal Internal) -> salinan terverifikasi ./evidence_acquired/"],
            ["Baseline Integritas Awal", "7 berkas terpantau pada /var/lib/baseline/hashes.sha256 & metadata.txt"],
            ["Alat Analisis Digunakan", "docker diff, docker cp, sha256sum, stat, jq, grep, wc"],
        ],
        "custody": custody_rows or [["-", "-", "-", "Tidak ada file log pada ./evidence_acquired/logs/"]],
        "summary": (
            f"Laporan ini dibangun secara otomatis dari barang bukti pada ./evidence_acquired/ dengan total "
            f"{len(timeline)} entri log terkorelasi (auth.log, access.log, syslog), "
            f"{sum(len(v) for v in audit_by_path.values())} event inotify pada audit_fs.jsonl, serta "
            f"{len(file_rows)} artefak berkas yang mengalami modifikasi, penambahan, penghapusan, atau staging sementara."
        ),
        "phase_analysis": [],
        "timeline": timeline,
        "files": file_rows or [["-", "-", "-", "-", "Tidak ada perubahan file terdeteksi"]],
        "evasion": [],
        "iocs": [],
        "mitigation": [
            ["Kontrol Akses & Autentikasi", "Nonaktifkan login password SSH untuk akun layanan (websvc), rotasi kunci SSH, dan terapkan MFA serta audit ketat sudo sysadmin."],
            ["Integritas File & Supply-Chain", "Pulihkan seluruh berkas terdampak dari baseline bersih dan aktifkan File Integrity Monitoring (FIM) pada /var/www/html, /etc/app, /home/sysadmin."],
            ["Persistensi & Data Loss Prevention", "Hapus authorized_keys dan cron job tidak sah, blokir IP berbahaya, serta pantau arsip staging pada web root."],
            ["Sentralisasi & Proteksi Log", "Teruskan auth.log, access.log, syslog, dan audit_fs.jsonl secara real-time ke SIEM eksternal bersifat append-only (WORM)."],
        ],
        "verification": [],
    }


def get_report_data(template_mode: bool, from_evidence: bool = False) -> dict:
    """Kembalikan data laporan (observasi lengkap default, dari evidence_acquired, atau template)."""
    if from_evidence:
        return _build_evidence_data()
    if template_mode:
        return {
            "subtitle": "Formulir Laporan Investigasi Rinci Forensik Digital & Respons Insiden (DFIR)",
            "identity": [
                ["Nomor Kasus / Investigator", "<INC-YYYY-MMDD-XX / Nama Analis DFIR>"],
                ["Tanggal & Waktu Akuisisi", "<YYYY-MM-DD HH:MM:SS +0700>"],
                ["Objek & Lokasi Bukti", "Server Target: forensik-server (salinan read-only di ./evidence_acquired/)"],
                ["Baseline Integritas Awal", "<Jumlah file & path baseline /var/lib/baseline/hashes.sha256>"],
                ["Alat Analisis Digunakan", "docker diff, docker cp, sha256sum, stat, jq, grep"],
            ],
            "custody": [
                ["./evidence_acquired/logs/access.log", "<ukuran byte & baris>", "<SHA-256 penuh>", "Log HTTP"],
                ["./evidence_acquired/logs/audit_fs.jsonl", "<ukuran byte & event>", "<SHA-256 penuh>", "Log inotify"],
                ["./evidence_acquired/logs/auth.log", "<ukuran byte & baris>", "<SHA-256 penuh>", "Log SSH & sudo"],
                ["./evidence_acquired/logs/syslog", "<ukuran byte & baris>", "<SHA-256 penuh>", "Log daemon & watchdog"],
            ],
            "summary": "<Tuliskan ringkasan eksekutif kronologi insiden, vektor masuk, dampak integritas, keterlibatan insider, persistensi, dan eksfiltrasi...>",
            "phase_analysis": [
                ["Fase 1: Baseline Normal", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
                ["Fase 2: Initial Access", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
                ["Fase 3: Modification", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
                ["Fase 4: Defense Evasion", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
                ["Fase 5: Web Tampering", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
                ["Fase 6: Insider Threat", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
                ["Fase 7: Persist & Exfil", "<Waktu>", "<Aktor / IP>", "<Korelasi log>", "<Temuan teknis>"],
            ],
            "timeline": [
                ["<HH:MM:SS>", "<auth/access/syslog/audit>", "<IP / Aktor>", "<Kutipan atau ringkasan aktivitas>", "<Fase>"],
            ],
            "files": [
                ["</path/file_baseline>", "<C/D>", "<Hash Baseline vs Akhir>", "<Mode / Size / MACB>", "<Detail perubahan isi/atribut>"],
                ["</path/artefak_baru>", "<A/Transient>", "<Hash SHA-256>", "<Mode / Size / MACB>", "<Persistensi / staging / eksfiltrasi>"],
            ],
            "evasion": [
                ["<Teknik Anti-Forensik>", "<Target / Artefak>", "<Bukti Teknis Kuantitatif>", "<Dampak & Cara Deteksi>"],
            ],
            "iocs": [
                ["<Kategori IoC>", "<Nilai Indikator>", "<Konteks & Bukti Korelasi>"],
            ],
            "mitigation": [
                ["Kontrol Akses & Autentikasi", "<Pembatasan SSH berbasis kunci, nonaktifkan login password akun layanan, audit sudo>"],
                ["Integritas File & Supply-Chain", "<Penerapan FIM pada /var/www/html, /etc/app, /home/sysadmin & SRI aset JS>"],
                ["Deteksi Persistensi & Eksfiltrasi", "<Monitoring authorized_keys, cron job, direktori staging tersembunyi, dan trafik egress>"],
                ["Sentralisasi & Proteksi Log", "<Pengiriman log real-time ke server syslog/SIEM eksternal append-only>"],
            ],
            "verification": [
                ["<Langkah Verifikasi>", "<Perintah Audit>", "<Kriteria Lolos>"],
            ],
        }

    return {
        "subtitle": "Kasus #INC-2026-1217-01 — Laporan Investigasi Rinci Pasca-Insiden Server Portal Internal (forensik-server)",
        "identity": [
            ["Nomor Kasus / Tim Pemeriksa", "INC-2026-1217-01 — Tim Digital Forensics & Incident Response (DFIR)"],
            ["Waktu Insiden & Akuisisi", "Insiden: 2026-12-17 10:36:17 s.d. 10:36:28 +0700 (WIB) | Akuisisi salinan: 10:36:48 +0700"],
            ["Objek & Lingkungan Bukti", "Container Docker forensik-server (ID: e77a795e8456, image: forensik-lab:latest, port 127.0.0.1:8088->8080/tcp)"],
            ["Lokasi Salinan Bukti (Read-Only)", "./evidence_acquired/ (logs/, baseline/, files/, docker_diff.txt, evidence_custody.sha256)"],
            ["Hasil Verifikasi Baseline", "7 file baseline (/var/lib/baseline/hashes.sha256): 1 OK (accounts.conf izin 777), 5 FAILED checksum, 1 HILANG (about.html)"],
            ["Perangkat & Metode Analisis", "docker diff (117 entri overlay), docker cp, sha256sum -c, stat (MACB), jq (68 event JSONL), grep, wc"],
        ],
        "custody": [
            [
                "./evidence_acquired/logs/access.log",
                "1.239 byte\n(11 baris)",
                _wrap_hash("d86471c65cef4ef81f66422baaa8f3d94ddf300b15544c718eb365959df83c26"),
                "Log permintaan HTTP server_app.py; mencatat trafik normal, probing 404, pengunduhan .maint_note.txt, app.js, entri spoofed, dan unduhan .backup_bundle.tar.gz.",
            ],
            [
                "./evidence_acquired/logs/audit_fs.jsonl",
                "8.100 byte\n(68 event)",
                _wrap_hash("e2afbcb2421263d6d0082123c33c228b91c33523fcbc538b6da6ee62ba24bcde"),
                "Log inotifywait real-time pada /var/www/html, /etc/app, /home/sysadmin, /var/log/forensik; merekam penyusutan ukuran log, atomic rename sed, dan file transien.",
            ],
            [
                "./evidence_acquired/logs/auth.log",
                "1.063 byte\n(8 baris)",
                _wrap_hash("cc9e348278cbbf4cef7db7948773a07a7e2758cf4f15e597ecdd79e714c94d1f"),
                "Log sshd & sudo; baris Accepted password websvc terhapus saat insiden namun jejak session 48 dan eskalasi sudo sysadmin tetap terekam.",
            ],
            [
                "./evidence_acquired/logs/syslog",
                "1.121 byte\n(10 baris)",
                _wrap_hash("fc232fe3b0509354fefc2691e97d5c6ee8f08663c1cdc7f61dbf5621124c6625"),
                "Log daemon sistem (systemd, cron, systemd-logind, app-monitor, log-watchdog, insider-audit, net-monitor).",
            ],
        ],
        "summary": (
            "Pada 17 Desember 2026 antara pukul 10:36:17 hingga 10:36:28 +0700 (rentang serangan inti 11 detik), server portal internal "
            "(forensik-server) mengalami kompromi berlapis dengan tingkat keparahan KRITIS yang menggabungkan intrusi eksternal, "
            "perusakan integritas web/konfigurasi, penghindaran deteksi (defense evasion), penyalahgunaan akses insider, pemasangan persistensi, "
            "serta eksfiltrasi data sensitif.\n"
            "Serangan diawali pukul 10:36:18 oleh IP eksternal 203.0.113.45 melalui percobaan brute-force SSH yang berhasil membuka sesi 48 "
            "pada akun layanan websvc serta probing endpoint (/admin-console, /.env). Pelaku memodifikasi halaman utama /var/www/html/index.html "
            "(defacement 'Pemeliharaan Darurat'), mengaktifkan allow_remote_debug=true dan log_level=DEBUG pada /etc/app/server.conf, "
            "mengubah izin /etc/app/accounts.conf menjadi world-writable (777), menghapus /var/www/html/about.html, serta menyisipkan "
            "berkas tersembunyi (.maint_note.txt dan .profile_backup). Untuk mengaburkan jejak, pelaku memundurkan mtime .maint_note.txt "
            "30 hari ke 2026-11-17 (timestomping) dan memotong baris login sukses websvc pada auth.log (693 -> 586 byte).\n"
            "Selanjutnya pukul 10:36:23–10:36:24, skrip /var/www/html/assets/app.js disisipi payload telemetry ke https://198.51.100.77/collect, "
            "diikuti penghapusan jejak /admin-console di access.log (1144 -> 1031 byte) dan penyisipan entri palsu 127.0.0.1 kube-probe/1.28. "
            "Pada 10:36:25–10:36:26, akun internal sysadmin dari IP 192.168.10.88 menggunakan sudo cp untuk menyalin accounts.conf dan "
            "server.conf ke /home/sysadmin/.staging_insider/ serta memodifikasi notes.txt dan .bashrc. Insiden ditutup pukul 10:36:26–10:36:28 "
            "dengan pemasangan kunci SSH persisten (ops-recovery@203.0.113.45), skrip cron /etc/app/.cron_sync_job, serta pengemasan dan "
            "pengunduhan arsip .backup_bundle.tar.gz (525 byte) oleh 198.51.100.77 (curl/8.5.0) sebelum arsip dihapus."
        ),
        "phase_analysis": [
            [
                "Fase 1: Baseline Normal\n(Noise Operasional)",
                "10:36:00 -\n10:36:17",
                "192.168.10.15 (sysadmin)\n192.168.10.21 & .34\nroot (cron)",
                "auth.log (baris 1-2):\nAccepted publickey sysadmin dari 192.168.10.15; sudo systemctl status web.\naccess.log (baris 1-2): GET /index.html & /about.html (HTTP 200).\nsyslog (baris 1-3): startup layanan, healthcheck OK (disk 34%, mem 41%).",
                "Aktivitas sah sebagai pembanding baseline. Pada akhir fase ini: access.log=236B, auth.log=249B, syslog=272B.",
            ],
            [
                "Fase 2: Initial Access\n(Akses Awal & Probing)",
                "10:36:18",
                "203.0.113.45\nUA: python-requests/2.31.0\nAkun: websvc",
                "auth.log (baris 3-5): Failed password admin_test (port 44102) & websvc (port 44118), diikuti session opened for user websvc (sshd[1409]).\nsyslog (baris 4): systemd-logind[512] New session 48 of user websvc from 203.0.113.45.\naccess.log (baris 3-6): GET /index.html (200), 2x 404 (/admin-console terhapus belakangan), GET /.env (404).",
                "Kompromi kredensial password SSH akun layanan websvc dari IP eksternal disertai enumerasi path web otomatis (python-requests).",
            ],
            [
                "Fase 3: Modification\n(Perusakan Web, Config & Chmod)",
                "10:36:19 -\n10:36:21",
                "lokal (host)\n& 203.0.113.45",
                "audit_fs.jsonl (event 13-31): MODIFY index.html (217->300B); CREATE .maint_note.txt (109B) & .profile_backup (91B); rename atomic sedj8yyPa/sedMvnTQQ -> server.conf (143B); ATTRIB accounts.conf (mode=777); DELETE about.html.\nsyslog (baris 5): app-monitor[770] configuration reload /etc/app/server.conf.",
                "Defacement halaman utama, pengaktifan debug jarak jauh (allow_remote_debug=true, log_level=DEBUG), pelemahan izin accounts.conf ke 777, penghapusan about.html, dan drop berkas tersembunyi.",
            ],
            [
                "Fase 4: Defense Evasion\n(Timestomping & Potong Log)",
                "10:36:21 -\n10:36:22",
                "203.0.113.45\n& lokal (host)",
                "access.log (baris 7): 203.0.113.45 GET /.maint_note.txt (200).\naudit_fs.jsonl (event 34-36): ATTRIB .maint_note.txt; MODIFY auth.log 693B -> 586B (-107B).\nsyslog (baris 6): log-watchdog[805] WARNING size reduction or truncation detected on /var/log/forensik/auth.log.",
                "Timestomping mtime .maint_note.txt mundur 30 hari ke 2026-11-17 (ctime tetap 2026-12-17 10:36:21). Penghapusan baris 'Accepted password for websvc' di auth.log terbukti dari penyusutan 107 byte dan korelasi session 48 di syslog.",
            ],
            [
                "Fase 5: Web Tampering\n(Injeksi JS & Spoofing Log)",
                "10:36:23 -\n10:36:24",
                "192.168.10.21\n203.0.113.45\n127.0.0.1 (spoofed)",
                "audit_fs.jsonl (event 38-43): MODIFY assets/app.js (133->327B); MODIFY access.log 1144B -> 1031B (-113B) -> 1122B (+91B).\naccess.log (baris 8-10): GET /assets/app.js oleh 192.168.10.21 & 203.0.113.45; entri spoofed 127.0.0.1 GET /healthz kube-probe/1.28.\nsyslog (baris 7): log-watchdog[812] WARNING unexpected modification or line removal on access.log.",
                "Injeksi supply-chain telemetry pada app.js menuju https://198.51.100.77/collect. Jejak probing /admin-console dihapus (-113B) lalu disamarkan dengan entri healthcheck kube-probe palsu yang format kutipnya berbeda dari server_app.py.",
            ],
            [
                "Fase 6: Insider Threat\n(Eskalasi & Staging Sensitif)",
                "10:36:25 -\n10:36:26",
                "192.168.10.88\n(sysadmin, pts/1, uid=0)",
                "auth.log (baris 6-8): Accepted publickey sysadmin dari 192.168.10.88; 2x sudo cp accounts.conf & server.conf ke .staging_insider/.\naudit_fs.jsonl (event 46-53): MODIFY notes.txt (154->234B) & .bashrc (130->210B); CREATE .staging_insider/.\nsyslog (baris 8): insider-audit[842] NOTICE sensitive config copied by uid=0.",
                "Aktivitas anomali dari workstation internal berbeda (192.168.10.88 vs baseline .15) melakukan staging file konfigurasi akun & server serta menambahkan alias pkg_cfg di .bashrc untuk pengemasan /etc/app.",
            ],
            [
                "Fase 7: Persist & Exfil\n(SSH/Cron & Unduh Arsip)",
                "10:36:26 -\n10:36:28",
                "lokal (host)\n198.51.100.77\nUA: curl/8.5.0",
                "audit_fs.jsonl (event 55-68): CREATE .ssh/authorized_keys (107B, mode 600); CREATE .cron_sync_job (109B, mode 755); CREATE/MODIFY .backup_bundle.tar.gz (525B) lalu DELETE pada 10:36:28.\naccess.log (baris 11): 198.51.100.77 GET /assets/.backup_bundle.tar.gz (200).\nsyslog (baris 9-10): cron[1920] (websvc) .cron_sync_job; net-monitor[901] WARNING outbound archive download.",
                "Pemasangan backdoor kunci SSH ed25519 (ops-recovery@203.0.113.45) & cron job 15-menitan, diikuti pengemasan accounts.conf, server.conf, dan notes.txt ke web root lalu dieksfiltrasi ke 198.51.100.77 dan langsung dihapus.",
            ],
        ],
        "timeline": [
            ["10:36:00 - 01", "syslog / audit_fs", "systemd[1]", "Startup Portal Layanan Web & Audit Filesystem; inisialisasi access.log (mode 644, 0B)", "Baseline"],
            ["10:36:17", "auth / access / syslog", "192.168.10.x (sysadmin)", "Login publickey sysadmin (.15), sudo systemctl status web, GET /index.html & /about.html (200), healthcheck OK", "Baseline"],
            ["10:36:18", "auth.log / syslog", "203.0.113.45 (websvc)", "2x Failed password (admin_test, websvc), session 48 dibuka untuk websvc (sshd[1409], logind[512]); auth.log=693B", "Initial Access"],
            ["10:36:18", "access.log", "203.0.113.45", "Probing HTTP (python-requests/2.31.0): GET /index.html (200), /admin-console & /.env (404); access.log=783B", "Initial Access"],
            ["10:36:19", "audit_fs / syslog", "lokal (host)", "MODIFY /var/www/html/index.html (217->300B); CREATE /var/www/html/.maint_note.txt (109B)", "Modification"],
            ["10:36:20", "audit_fs / syslog", "lokal (host)", "CREATE .profile_backup (91B); sed rename -> server.conf (debug=true, DEBUG) & reload; chmod 777 accounts.conf", "Modification"],
            ["10:36:21", "audit_fs / access", "lokal / 203.0.113.45", "DELETE /var/www/html/about.html; GET /.maint_note.txt (200); ATTRIB .maint_note.txt (timestomping -> Nov 17)", "Defense Evasion"],
            ["10:36:22", "audit_fs / syslog", "lokal (host)", "Pemotongan auth.log (693->586B, -107B baris Accepted websvc); log-watchdog[805] WARNING truncation", "Defense Evasion"],
            ["10:36:23", "audit_fs / access", "192.168.10.21 / 203.0.113.45", "Injeksi analytics-patch v2.4.1-hotfix ke assets/app.js (133->327B); GET /assets/app.js oleh internal & eksternal; access.log=1144B", "Web Tampering"],
            ["10:36:24", "audit_fs / access / syslog", "lokal / 127.0.0.1*", "Hapus jejak /admin-console di access.log (1144->1031B); sisip entri palsu kube-probe/1.28 (1122B); log-watchdog[812] WARNING", "Web Tampering"],
            ["10:36:25", "auth / audit_fs / syslog", "192.168.10.88 (sysadmin)", "Login sysadmin (.88), 2x sudo cp ke .staging_insider/, MODIFY notes.txt (234B) & .bashrc (210B), NOTICE insider-audit", "Insider Threat"],
            ["10:36:26", "audit_fs / syslog", "lokal (host)", "Selesai salin server.conf ke .staging_insider/; CREATE /home/sysadmin/.ssh/authorized_keys (mode 600, 107B)", "Persist & Exfil"],
            ["10:36:27", "audit_fs / access", "lokal / 198.51.100.77", "CREATE .cron_sync_job (mode 755, 109B); CREATE .backup_bundle.tar.gz (525B); GET 200 oleh 198.51.100.77 (curl/8.5.0)", "Persist & Exfil"],
            ["10:36:28", "audit_fs / syslog", "lokal (host)", "DELETE .backup_bundle.tar.gz; cron[1920] (websvc) & net-monitor[901] WARNING outbound archive download", "Persist & Exfil"],
        ],
        "files": [
            [
                "/var/www/html/index.html",
                "C",
                f"Base:  {_wrap_hash('114957f1fb8c308c1d552be42cd5a354a3c71f69e0b6af036e837452e1a3f202')}\nAkhir: {_wrap_hash('f9e2a53aee6ba4a4c3944c4fd7fecde68cd4cf7146634d0d0d7bf6e465b51fe6')}\n(FAILED)",
                "mode=644, size: 217B -> 300B\nmtime base: 2026-12-16 09:22:37\nmtime/ctime akhir: 2026-12-17 10:36:19",
                "Defacement konten: mengganti teks normal dengan '<!-- modified: unauthorized notice -->' & 'Layanan Sedang Dalam Pemeliharaan Darurat'.",
            ],
            [
                "/var/www/html/.maint_note.txt",
                "A",
                f"Base:  (Tidak ada)\nAkhir: {_wrap_hash('da646b42100c1eaeb8b3defa45cfc8a2d744a7df86cfc63b688bd126175e066d')}",
                "mode=644, size=109B\nmtime: 2026-11-17 10:36:22 (PALSU)\nctime: 2026-12-17 10:36:21 (NYATA)",
                "Berkas tersembunyi berisi node_id=srv-portal-01, ref_addr=203.0.113.45, sync_token=9f4a2c18e7b0; mengalami timestomping mundur 30 hari.",
            ],
            [
                "/var/www/html/about.html",
                "D",
                f"Base:  {_wrap_hash('bb4fb98a20f921729f817fd71380412c85d870e459dcf28c190086666b54dced')}\nAkhir: HILANG (FAILED open)",
                "mode base=644, size=194B\nAudit: DELETE pada 10:36:21",
                "Berkas informasi rilis internal 2.4.1 dihapus saat fase Modification.",
            ],
            [
                "/var/www/html/assets/app.js",
                "C",
                f"Base:  {_wrap_hash('fd0f68dd9ef4c58a5beac02074c2ae71640d7a348e8ff9a54f68207973d556f2')}\nAkhir: {_wrap_hash('bad1199803c70b36aab5fd9bc463e4ffe96058e0d7e26972e218cf4bda59ee92')}\n(FAILED)",
                "mode=644, size: 133B -> 327B\nmtime/ctime akhir: 2026-12-17 10:36:23",
                "Injeksi skrip /* analytics-patch v2.4.1-hotfix */ yang menginisialisasi endpoint C2/telemetry https://198.51.100.77/collect.",
            ],
            [
                "/var/www/html/assets/.backup_bundle.tar.gz",
                "Transient",
                "Base:  (Tidak ada)\nStaging: Arsip 525B -> DIHAPUS",
                "mode=644, size=525B\nCREATE/MODIFY: 10:36:27\nDELETE: 10:36:28",
                "Arsip berisi /etc/app/accounts.conf, /etc/app/server.conf, dan /home/sysadmin/notes.txt; diunduh 198.51.100.77 (HTTP 200) lalu dihapus.",
            ],
            [
                "/etc/app/server.conf",
                "C",
                f"Base:  {_wrap_hash('514030d446b648c3c1ccdb8e0ccd5d80472ab38f4d24ea4c00690b5de4fb20ad')}\nAkhir: {_wrap_hash('dfc1fac345cbbe624dfcd739108bc9d456142c2e9a367f88553d8fe42b8f693b')}\n(FAILED)",
                "mode=644, size=143B (tetap)\nmtime base: 10:35:59 -> akhir: 10:36:20\nAudit: sed temp MOVED_TO",
                "Perubahan parameter keamanan: log_level=INFO -> DEBUG dan allow_remote_debug=false -> true; memicu reload app-monitor.",
            ],
            [
                "/etc/app/accounts.conf",
                "C",
                f"Base:  {_wrap_hash('e4c086d37a765665c770dbfaee392c43165159d05c78f8715071eb5f41bcc511')}\nAkhir: SAMA (sha256sum OK)",
                "mode: 644 -> 777 (ATTRIB)\nsize=117B, mtime=10:35:59\nctime=2026-12-17 10:36:20",
                "Isi berkas tetap (3 akun: sysadmin, websvc, audit), tetapi izin akses diubah menjadi world-writable (777).",
            ],
            [
                "/etc/app/.cron_sync_job",
                "A",
                f"Base:  (Tidak ada)\nAkhir: {_wrap_hash('f3946d9080bad9de9b09ff65171bac26e2a84d5005138576e9c05625a4e5cc53')}",
                "mode=755, size=109B\nmtime/ctime: 2026-12-17 10:36:27",
                "Skrip penjadwalan cron tidak sah (*/15 * * * * websvc /etc/app/.cron_sync_job --dry-run) untuk eksekusi berkala.",
            ],
            [
                "/home/sysadmin/.profile_backup",
                "A",
                f"Base:  (Tidak ada)\nAkhir: {_wrap_hash('e45f1c0a625155a279661300ae8dc58a8627fcf2aad008ebdbc72df95a5b12f6')}",
                "mode=644, size=91B\nmtime/ctime: 2026-12-17 10:36:20",
                "Menambahkan export HISTCONTROL=ignoreboth (anti-riwayat perintah) dan PATH=$PATH:/var/tmp/.bin (binary shadowing).",
            ],
            [
                "/home/sysadmin/notes.txt",
                "C",
                f"Base:  {_wrap_hash('1afe2aaf46dce8ed7edc9cf8e40e5b49588ff5d758e004f461198921e12282df')}\nAkhir: {_wrap_hash('9c7987df36d8186f0a3bed4ca2a9b0750142d775bebff0c4e7bee5ec36870e16')}\n(FAILED)",
                "mode=644, size: 154B -> 234B\nmtime/ctime akhir: 2026-12-17 10:36:25",
                "Penambahan baris '# Catatan internal: arsip konfigurasi dipindahkan sementara ke .staging_insider'.",
            ],
            [
                "/home/sysadmin/.bashrc",
                "C",
                f"Base:  {_wrap_hash('2e32746334e8f85c8657b277e2d9cb3504c60df1ed10954d2888d2122c424cd8')}\nAkhir: {_wrap_hash('b6b820c3affee2d9005f86a026e9e4d3a8987478244fea8ed3ca089f69e5fa0c')}\n(FAILED)",
                "mode=644, size: 130B -> 210B\nmtime/ctime akhir: 2026-12-17 10:36:25",
                "Penambahan alias pkg_cfg='tar -czf /tmp/.cfg_export.tar.gz /etc/app' sebagai helper pengemasan konfigurasi.",
            ],
            [
                "/home/sysadmin/.staging_insider/*",
                "A",
                f"accounts: {_wrap_hash('e4c086d37a765665c770dbfaee392c43165159d05c78f8715071eb5f41bcc511')}\nserver:   {_wrap_hash('dfc1fac345cbbe624dfcd739108bc9d456142c2e9a367f88553d8fe42b8f693b')}",
                "dir=755 | accounts.conf: mode=600, 117B\nserver.conf: mode=644, 143B\nctime: 2026-12-17 10:36:26",
                "Direktori tersembunyi berisi salinan konfigurasi sensitif melalui perintah sudo cp oleh akun sysadmin dari 192.168.10.88.",
            ],
            [
                "/home/sysadmin/.ssh/authorized_keys",
                "A",
                f"Base:  (Tidak ada)\nAkhir: {_wrap_hash('401884424bd28cd057bb6ad7faeb63cefbcfe50e253c50063bf1e9a2dfd91370')}",
                "dir .ssh=700 | file=600, size=107B\nmtime/ctime: 2026-12-17 10:36:26",
                "Penambahan kunci SSH persisten ssh-ed25519 ... ops-recovery@203.0.113.45 untuk akses kembali tanpa password.",
            ],
        ],
        "evasion": [
            [
                "Timestomping (MACB)",
                "/var/www/html/.maint_note.txt",
                "mtime=2026-11-17 10:36:22 vs ctime=2026-12-17 10:36:21 (selisih tepat 30 hari / 2.592.000 detik).",
                "Menyamarkan berkas baru seolah-olah dibuat sebulan sebelumnya; terungkap lewat ctime kernel dan event CREATE+ATTRIB di audit_fs.jsonl.",
            ],
            [
                "Log Truncation / Line Deletion",
                "/var/log/forensik/auth.log",
                "Ukuran menyusut 693B -> 586B (-107 byte) pada 10:36:22; memicu log-watchdog[805] WARNING.",
                "Menghapus baris 'Accepted password for websvc from 203.0.113.45 port 44130 ssh2', namun jejak sesi 48 masih tertinggal di auth.log & syslog.",
            ],
            [
                "Log Tampering & Spoofing",
                "/var/log/forensik/access.log",
                "Menyusut 1144B -> 1031B (-113B, hapus /admin-console) lalu naik ke 1122B (+91B, entri 127.0.0.1 kube-probe/1.28).",
                "Terbukti palsu lewat log-watchdog[812], delta ukuran di audit_fs.jsonl, serta inkonsistensi sintaks kutip ('\"GET' vs '\"\"GET' khas server_app.py) tanpa field referer '\"-\"'.",
            ],
            [
                "Atomic Replacement (Temp Swap)",
                "/etc/app/server.conf",
                "Event CREATE/ATTRIB/MODIFY pada /etc/app/sedj8yyPa & sedMvnTQQ lalu MOVED_TO -> server.conf (10:36:20).",
                "Pola modifikasi in-place menggunakan berkas sementara (sed -i) terekam utuh oleh inotifywait meski ukuran akhir tetap 143B.",
            ],
            [
                "History & PATH Shadowing",
                "/home/sysadmin/.profile_backup",
                "Berisi export HISTCONTROL=ignoreboth & PATH=$PATH:/var/tmp/.bin.",
                "Menyiapkan mekanisme penghindaran riwayat shell (spasi awal tidak tercatat) dan eksekusi biner tersembunyi.",
            ],
        ],
        "iocs": [
            ["IP Eksternal (Intrusi & C2)", "203.0.113.45", "Brute-force & login SSH websvc (session 48), probing 404 (/.env, /admin-console), unduh .maint_note.txt, verifikasi app.js, dan label kunci ops-recovery@203.0.113.45."],
            ["IP Eksternal (Telemetry & Exfil)", "198.51.100.77", "Endpoint injeksi JS https://198.51.100.77/collect pada assets/app.js serta pengunduh arsip .backup_bundle.tar.gz (HTTP 200, UA curl/8.5.0)."],
            ["IP Internal Anomali", "192.168.10.88", "Login publickey sysadmin (port 53910, pts/1) di luar IP baseline (192.168.10.15); mengeksekusi sudo cp ke .staging_insider."],
            ["User-Agent Mencurigakan", "python-requests/2.31.0 | curl/8.5.0 | kube-probe/1.28 (spoofed)", "Skrip enumerasi otomatis (203.0.113.45), utilitas eksfiltrasi (198.51.100.77), dan entri probe palsu pada 127.0.0.1."],
            ["Kunci SSH Persisten", "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIK9xLm2pQ8rT4vW1yZ3bN5mC7xV9zB2nM4kL6jH8gF0d ops-recovery@203.0.113.45", "Tersimpan di /home/sysadmin/.ssh/authorized_keys (SHA-256: 401884424bd28cd057bb6ad7faeb63cefbcfe50e253c50063bf1e9a2dfd91370)."],
            ["Token & Artefak Tersembunyi", "sync_token=9f4a2c18e7b0 | .cron_sync_job | .profile_backup | .staging_insider/*", "Penanda diagnostik pada .maint_note.txt, cron websvc 15-menitan, backup profil shell, serta salinan sensitif accounts.conf & server.conf."],
            ["Berkas Eksfiltrasi Transien", "/var/www/html/assets/.backup_bundle.tar.gz (525B)", "Terekam CREATE/MODIFY (10:36:27) -> GET 200 (10:36:27) -> DELETE (10:36:28) pada audit_fs.jsonl & net-monitor[901]."],
        ],
        "mitigation": [
            [
                "1. Containment & Eradication\n(Tindakan Segera)",
                "• Cabut akses SSH password pada akun websvc dan paksa autentikasi kunci publik + MFA.\n"
                "• Hapus artefak berbahaya: /home/sysadmin/.ssh/authorized_keys, /etc/app/.cron_sync_job, /var/www/html/.maint_note.txt, /home/sysadmin/.profile_backup, dan /home/sysadmin/.staging_insider/.\n"
                "• Blokir IP 203.0.113.45 dan 198.51.100.77 pada firewall perimeter serta tinjau akses workstation internal 192.168.10.88.",
            ],
            [
                "2. Recovery Integritas Berkas\n(Pemulihan Baseline)",
                "• Pulihkan /var/www/html/index.html, /var/www/html/about.html, /var/www/html/assets/app.js, /etc/app/server.conf (allow_remote_debug=false, log_level=INFO), /home/sysadmin/notes.txt, dan /home/sysadmin/.bashrc dari repositori/image baseline bersih.\n"
                "• Kembalikan izin /etc/app/accounts.conf dari chmod 777 menjadi chmod 644 (atau 640 root:app).\n"
                "• Rotasi seluruh kredensial/kunci SSH akun sysadmin dan websvc.",
            ],
            [
                "3. Hardening & Deteksi Lanjutan\n(FIM & Supply-Chain)",
                "• Terapkan File Integrity Monitoring (FIM) berbasis baseline SHA-256 pada /var/www/html, /etc/app, dan /home/sysadmin dengan peringatan otomatis atas perubahan mode/MACB.\n"
                "• Terapkan Subresource Integrity (SRI) dan Content Security Policy (CSP) untuk mencegah injeksi skrip eksternal pada aset JavaScript.\n"
                "• Batasi hak sudo akun sysadmin menggunakan kebijakan least-privilege dan audit perintah interaktif.",
            ],
            [
                "4. Sentralisasi & Proteksi Log\n(WORM / SIEM)",
                "• Kirim auth.log, access.log, syslog, dan audit_fs.jsonl secara real-time (rsyslog/Fluent Bit TLS) ke server SIEM eksternal bersifat append-only (WORM) agar pemotongan atau pemalsuan log lokal tidak menghilangkan bukti forensik.",
            ],
        ],
        "verification": [
            ["Verifikasi Integritas Baseline", "docker exec forensik-server sha256sum -c /var/lib/baseline/hashes.sha256", "Seluruh 7 berkas baseline berstatus OK tanpa missing file."],
            ["Verifikasi Izin & Artefak Bersih", "docker diff forensik-server | grep -E '^(A|C|D) /(var/www|etc/app|home/sysadmin)'", "Tidak ada lagi berkas tambahan (.maint_note.txt, .ssh/authorized_keys, .cron_sync_job, .staging_insider) dan accounts.conf kembali mode 644."],
            ["Verifikasi Layanan Portal Web", "curl -sI http://127.0.0.1:8088/index.html && curl -sI http://127.0.0.1:8088/about.html", "Kedua halaman merespons HTTP 200 OK dengan konten normal produksi dan tanpa skrip telemetry pihak ketiga."],
            ["Verifikasi Chain of Custody", "sha256sum -c evidence_acquired/evidence_custody.sha256", "Seluruh 4 berkas log salinan di ./evidence_acquired/logs/ berstatus OK (hash identik dengan tabel Custody)."],
        ],
    }


def _w(tag: str, attrib: dict | None = None, text: str | None = None) -> etree._Element:
    el = etree.Element(f"{W}{tag}", attrib={f"{W}{k}": v for k, v in (attrib or {}).items()})
    if text is not None:
        el.text = text
    return el


def add_paragraph(
    body: etree._Element,
    text: str,
    bold: bool = False,
    italic: bool = False,
    size_half_pt: int = 20,
    color: str = "1E293B",
    space_before: int = 40,
    space_after: int = 70,
) -> None:
    p = _w("p")
    p_pr = _w("pPr")
    p_pr.append(_w("spacing", {"before": str(space_before), "after": str(space_after)}))
    p.append(p_pr)

    lines = text.split("\n")
    for idx, line in enumerate(lines):
        r = _w("r")
        r_pr = _w("rPr")
        if bold:
            r_pr.append(_w("b"))
        if italic:
            r_pr.append(_w("i"))
        r_pr.append(_w("color", {"val": color}))
        r_pr.append(_w("sz", {"val": str(size_half_pt)}))
        r.append(r_pr)

        t = _w("t", text=line)
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        r.append(t)
        if idx < len(lines) - 1:
            r.append(_w("br"))
        p.append(r)

    body.append(p)


def add_table(body: etree._Element, headers: list[str], rows: list[list[str]], col_widths: list[int]) -> None:
    tbl = _w("tbl")
    tbl_pr = _w("tblPr")
    tbl_pr.append(_w("tblW", {"w": str(sum(col_widths)), "type": "dxa"}))
    tbl_pr.append(_w("tblLayout", {"type": "fixed"}))
    borders = _w("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_w(side, {"val": "single", "sz": "4", "space": "0", "color": "CBD5E1"}))
    tbl_pr.append(borders)
    tbl.append(tbl_pr)

    grid = _w("tblGrid")
    for width in col_widths:
        grid.append(_w("gridCol", {"w": str(width)}))
    tbl.append(grid)

    def build_row(cells: list[str], is_header: bool, row_idx: int = 0) -> etree._Element:
        tr = _w("tr")
        if is_header:
            tr_pr = _w("trPr")
            tr_pr.append(_w("tblHeader"))
            tr_pr.append(_w("cantSplit"))
            tr.append(tr_pr)
        else:
            tr_pr = _w("trPr")
            tr_pr.append(_w("cantSplit"))
            tr.append(tr_pr)

        for idx, cell_text in enumerate(cells):
            tc = _w("tc")
            tc_pr = _w("tcPr")
            tc_pr.append(_w("tcW", {"w": str(col_widths[idx]), "type": "dxa"}))
            if is_header:
                tc_pr.append(_w("shd", {"val": "clear", "color": "auto", "fill": "0F172A"}))
            elif row_idx % 2 == 1:
                tc_pr.append(_w("shd", {"val": "clear", "color": "auto", "fill": "F8FAFC"}))
            mar = _w("tcMar")
            for side, val in (("top", "65"), ("bottom", "65"), ("left", "90"), ("right", "90")):
                mar.append(_w(side, {"w": val, "type": "dxa"}))
            tc_pr.append(mar)
            tc.append(tc_pr)

            lines = cell_text.split("\n")
            for l_idx, line in enumerate(lines):
                p = _w("p")
                p_pr = _w("pPr")
                p_pr.append(_w("spacing", {"before": "0", "after": "20" if l_idx < len(lines) - 1 else "0"}))
                p.append(p_pr)
                r = _w("r")
                r_pr = _w("rPr")
                if is_header:
                    r_pr.append(_w("b"))
                    r_pr.append(_w("color", {"val": "FFFFFF"}))
                else:
                    r_pr.append(_w("color", {"val": "1E293B"}))
                r_pr.append(_w("sz", {"val": "16"}))
                r.append(r_pr)
                t = _w("t", text=line)
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                r.append(t)
                p.append(r)
                tc.append(p)
            tr.append(tc)
        return tr

    tbl.append(build_row(headers, is_header=True))
    for r_idx, row in enumerate(rows):
        tbl.append(build_row(row, is_header=False, row_idx=r_idx))
    body.append(tbl)
    add_paragraph(body, "", space_before=0, space_after=45)


def add_page_break(body: etree._Element) -> None:
    p_brk = _w("p")
    r_brk = _w("r")
    r_brk.append(_w("br", {"type": "page"}))
    p_brk.append(r_brk)
    body.append(p_brk)


def build_docx(output_path: Path, data: dict) -> None:
    """Bangun file Word (.docx) valid berstandar OOXML."""
    doc_el = etree.Element(f"{W}document", nsmap={"w": W_NS})
    body = _w("body")
    doc_el.append(body)

    add_paragraph(body, "LAPORAN HASIL TEMUAN INVESTIGASI DIGITAL FORENSIK", bold=True, size_half_pt=28, color="0F172A", space_after=30)
    add_paragraph(body, data["subtitle"], italic=True, size_half_pt=18, color="475569", space_after=100)

    add_paragraph(body, "1. Identitas Pemeriksaan & Ruang Lingkup Akuisisi", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
    add_table(body, ["Parameter", "Keterangan"], data["identity"], [2800, 6800])

    if data.get("custody"):
        add_paragraph(body, "2. Verifikasi Chain of Custody Paket Bukti Log", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
        add_table(
            body,
            ["Berkas Bukti", "Ukuran / Jumlah", "Hash SHA-256 (Terverifikasi)", "Cakupan & Fungsi Forensik"],
            data["custody"],
            [2250, 1250, 2900, 3200],
        )

    add_paragraph(body, "3. Ringkasan Eksekutif & Penilaian Dampak Insiden", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
    add_table(body, ["Ringkasan Temuan Utama & Dampak Operasional"], [[data["summary"]]], [9600])

    if data.get("phase_analysis"):
        add_page_break(body)
        add_paragraph(body, "4. Analisis Rinci Per Fase Serangan (7 Fase Korelasi Multi-Log)", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
        add_table(
            body,
            ["Fase Serangan", "Waktu (WIB)", "Aktor / IP", "Korelasi Bukti Lintas Log", "Analisis Teknis & Dampak"],
            data["phase_analysis"],
            [1500, 950, 1450, 3100, 2600],
        )

    add_page_break(body)
    add_paragraph(body, "5. Timeline Kronologis Multi-Log (Event-by-Event)", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
    add_table(
        body,
        ["Waktu (WIB)", "Sumber Log", "Aktor / IP", "Ringkasan & Kutipan Aktivitas", "Fase"],
        data["timeline"],
        [1100, 1500, 1650, 4050, 1300],
    )

    add_page_break(body)
    add_paragraph(body, "6. Inventaris Perubahan File, Hash SHA-256 Penuh & Metadata MACB", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
    add_table(
        body,
        ["Path Berkas", "Status", "Hash SHA-256 (Baseline vs Akhir)", "Metadata (Mode / Size / MACB)", "Rincian Perubahan Teramati"],
        data["files"],
        [1850, 750, 2700, 2000, 2300],
    )

    if data.get("evasion"):
        add_page_break(body)
        add_paragraph(body, "7. Analisis Teknik Anti-Forensik & Manipulasi Log (Defense Evasion)", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
        add_table(
            body,
            ["Teknik Evasion", "Target / Artefak", "Bukti Kuantitatif", "Metode Deteksi & Kesimpulan Forensik"],
            data["evasion"],
            [1650, 1900, 2850, 3200],
        )

    if data.get("iocs"):
        add_paragraph(body, "8. Katalog Indikator Kompromi (IoC) & Bukti Kunci", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
        add_table(
            body,
            ["Kategori IoC", "Nilai Indikator", "Keterangan & Korelasi Forensik"],
            data["iocs"],
            [1950, 3550, 4100],
        )

    add_page_break(body)
    add_paragraph(body, "9. Kesimpulan & Rekomendasi Mitigasi Terstruktur", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
    add_table(body, ["Tahapan & Aspek Keamanan", "Langkah Perbaikan Teknis"], data["mitigation"], [2600, 7000])

    if data.get("verification"):
        add_paragraph(body, "10. Daftar Periksa Verifikasi Pasca-Pemulihan", bold=True, size_half_pt=22, color="1D4ED8", space_before=50)
        add_table(
            body,
            ["Sasaran Verifikasi", "Perintah Audit", "Kriteria Pemulihan Berhasil"],
            data["verification"],
            [2200, 4200, 3200],
        )

    sect_pr = _w("sectPr")
    sect_pr.append(_w("pgSz", {"w": "11906", "h": "16838"}))
    sect_pr.append(_w("pgMar", {"top": "950", "right": "950", "bottom": "950", "left": "950"}))
    body.append(sect_pr)

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )
    doc_xml = etree.tostring(doc_el, xml_declaration=True, encoding="UTF-8", standalone="yes")

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", doc_xml)


def _esc(val: str) -> str:
    return val.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")


def _html_rows(rows: list[list[str]], widths: list[str], mono_cols: set[int] | None = None) -> str:
    out = []
    mono = mono_cols or set()
    for row in rows:
        cells = []
        for i, cell in enumerate(row):
            cls = ' class="mono"' if i in mono else ""
            cells.append(f'<td width="{widths[i]}"{cls}>{_esc(cell)}</td>')
        out.append(f"<tr>{''.join(cells)}</tr>")
    return "\n".join(out)


def build_pdf(output_path: Path, data: dict) -> None:
    """Bangun file PDF laporan hasil temuan dari HTML/CSS terstruktur via PyQt6."""
    app = QApplication.instance() or QApplication([])
    _ = app

    custody_section = ""
    if data.get("custody"):
        custody_section = f"""
        <h2>2. Verifikasi Chain of Custody Paket Bukti Log</h2>
        <table>
          <tr>
            <th width="23%">Berkas Bukti</th>
            <th width="13%">Ukuran / Baris</th>
            <th width="31%">Hash SHA-256 (Terverifikasi)</th>
            <th width="33%">Cakupan &amp; Fungsi Forensik</th>
          </tr>
          {_html_rows(data["custody"], ["23%", "13%", "31%", "33%"], mono_cols={2})}
        </table>
        """

    phase_section = ""
    if data.get("phase_analysis"):
        phase_section = f"""
        <h2 class="page-break">4. Analisis Rinci Per Fase Serangan (7 Fase Korelasi Multi-Log)</h2>
        <table>
          <tr>
            <th width="15%">Fase Serangan</th>
            <th width="10%">Waktu</th>
            <th width="15%">Aktor / IP</th>
            <th width="33%">Korelasi Bukti Lintas Log</th>
            <th width="27%">Analisis Teknis &amp; Dampak</th>
          </tr>
          {_html_rows(data["phase_analysis"], ["15%", "10%", "15%", "33%", "27%"])}
        </table>
        """

    evasion_section = ""
    if data.get("evasion"):
        evasion_section = f"""
        <h2 class="page-break">7. Analisis Teknik Anti-Forensik &amp; Manipulasi Log (Defense Evasion)</h2>
        <table>
          <tr>
            <th width="17%">Teknik Evasion</th>
            <th width="20%">Target / Artefak</th>
            <th width="29%">Bukti Kuantitatif</th>
            <th width="34%">Metode Deteksi &amp; Kesimpulan Forensik</th>
          </tr>
          {_html_rows(data["evasion"], ["17%", "20%", "29%", "34%"])}
        </table>
        """

    ioc_section = ""
    if data.get("iocs"):
        ioc_section = f"""
        <h2>8. Katalog Indikator Kompromi (IoC) &amp; Bukti Kunci</h2>
        <table>
          <tr>
            <th width="20%">Kategori IoC</th>
            <th width="38%">Nilai Indikator</th>
            <th width="42%">Keterangan &amp; Korelasi Forensik</th>
          </tr>
          {_html_rows(data["iocs"], ["20%", "38%", "42%"], mono_cols={1})}
        </table>
        """

    verification_section = ""
    if data.get("verification"):
        verification_section = f"""
        <h2>10. Daftar Periksa Verifikasi Pasca-Pemulihan</h2>
        <table>
          <tr>
            <th width="22%">Sasaran Verifikasi</th>
            <th width="44%">Perintah Audit</th>
            <th width="34%">Kriteria Pemulihan Berhasil</th>
          </tr>
          {_html_rows(data["verification"], ["22%", "44%", "34%"], mono_cols={1})}
        </table>
        """

    html = f"""
    <html>
    <head>
      <style>
        body {{ font-family: 'DejaVu Sans', Arial, sans-serif; color: #1E293B; font-size: 8.2pt; line-height: 1.32; }}
        h1 {{ color: #0F172A; font-size: 13.5pt; margin-bottom: 2px; border-bottom: 2px solid #1D4ED8; padding-bottom: 4px; }}
        .subtitle {{ color: #475569; font-size: 8.3pt; font-style: italic; margin-bottom: 8px; }}
        h2 {{ color: #1D4ED8; font-size: 10pt; margin-top: 9px; margin-bottom: 4px; page-break-after: avoid; }}
        .page-break {{ page-break-before: always; }}
        table {{ width: 100%; border-collapse: collapse; margin-bottom: 7px; }}
        th {{ background-color: #0F172A; color: #FFFFFF; text-align: left; padding: 4.5px 5px; font-size: 7.6pt; border: 1px solid #CBD5E1; }}
        td {{ padding: 4px 5px; font-size: 7.4pt; border: 1px solid #CBD5E1; vertical-align: top; }}
        td.mono {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 6.7pt; }}
        tr:nth-child(even) td {{ background-color: #F8FAFC; }}
      </style>
    </head>
    <body>
      <h1>LAPORAN HASIL TEMUAN INVESTIGASI DIGITAL FORENSIK</h1>
      <div class="subtitle">{_esc(data["subtitle"])}</div>

      <h2>1. Identitas Pemeriksaan &amp; Ruang Lingkup Akuisisi</h2>
      <table>
        <tr><th width="27%">Parameter</th><th width="73%">Keterangan</th></tr>
        {_html_rows(data["identity"], ["27%", "73%"])}
      </table>

      {custody_section}

      <h2>3. Ringkasan Eksekutif &amp; Penilaian Dampak Insiden</h2>
      <table>
        <tr><th width="100%">Ringkasan Temuan Utama &amp; Dampak Operasional</th></tr>
        <tr><td width="100%">{_esc(data["summary"])}</td></tr>
      </table>

      {phase_section}

      <h2 class="page-break">5. Timeline Kronologis Multi-Log (Event-by-Event)</h2>
      <table>
        <tr>
          <th width="11%">Waktu (WIB)</th>
          <th width="15%">Sumber Log</th>
          <th width="17%">Aktor / IP</th>
          <th width="43%">Ringkasan &amp; Kutipan Aktivitas</th>
          <th width="14%">Fase</th>
        </tr>
        {_html_rows(data["timeline"], ["11%", "15%", "17%", "43%", "14%"])}
      </table>

      <h2 class="page-break">6. Inventaris Perubahan File, Hash SHA-256 Penuh &amp; Metadata MACB</h2>
      <table>
        <tr>
          <th width="19%">Path Berkas</th>
          <th width="8%">Status</th>
          <th width="28%">Hash SHA-256 (Baseline vs Akhir)</th>
          <th width="21%">Metadata (Mode / Size / MACB)</th>
          <th width="24%">Rincian Perubahan Teramati</th>
        </tr>
        {_html_rows(data["files"], ["19%", "8%", "28%", "21%", "24%"], mono_cols={2})}
      </table>

      {evasion_section}
      {ioc_section}

      <h2 class="page-break">9. Kesimpulan &amp; Rekomendasi Mitigasi Terstruktur</h2>
      <table>
        <tr><th width="26%">Tahapan &amp; Aspek Keamanan</th><th width="74%">Langkah Perbaikan Teknis</th></tr>
        {_html_rows(data["mitigation"], ["26%", "74%"])}
      </table>

      {verification_section}
    </body>
    </html>
    """

    writer = QPdfWriter(str(output_path))
    layout = QPageLayout(
        QPageSize(QPageSize.PageSizeId.A4),
        QPageLayout.Orientation.Portrait,
        QMarginsF(11, 11, 11, 11),
        QPageLayout.Unit.Millimeter,
    )
    writer.setPageLayout(layout)
    writer.setResolution(150)

    doc = QTextDocument()
    doc.setHtml(html)
    page_rect = writer.pageLayout().paintRectPixels(writer.resolution())
    doc.setPageSize(QSizeF(page_rect.size()))
    doc.print(writer)


def main() -> None:
    parser = argparse.ArgumentParser(description="Buat Laporan Hasil Temuan rinci dalam format Word (.docx) dan PDF (.pdf).")
    parser.add_argument("--template", action="store_true", help="Hasilkan formulir template kosong (Tahap 1-7).")
    parser.add_argument("--from-evidence", action="store_true", help="Bangun laporan langsung dari salinan bukti ./evidence_acquired/.")
    args = parser.parse_args()

    data = get_report_data(args.template, from_evidence=args.from_evidence)
    build_docx(DOCX_OUT, data)
    build_pdf(PDF_OUT, data)
    print(f"[OK] File Word dibuat: {DOCX_OUT}")
    print(f"[OK] File PDF  dibuat: {PDF_OUT}")


if __name__ == "__main__":
    main()
