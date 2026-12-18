#!/usr/bin/env python3
"""Orkestrator skenario simulasi insiden digital forensik di container Docker.

Mendukung eksekusi otomatis penuh, mode interaktif (--manual) untuk perekaman
video langkah demi langkah, serta eksekusi per tahap (--stage).
Seluruh artefak dan aktivitas bersifat simulasi aman (non-fungsional).
"""

import argparse
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime

CONTAINER_NAME = "forensik-server"
STATE_FILE = "/tmp/.sim_state"
WEB_URL = "http://127.0.0.1:8088"


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    """Jalankan perintah shell dan kembalikan hasilnya."""
    return subprocess.run(cmd, text=True, capture_output=True, check=check)


def docker_exec(shell_cmd: str) -> str:
    """Jalankan perintah bash di dalam container simulasi."""
    res = run_cmd(["docker", "exec", CONTAINER_NAME, "bash", "-c", shell_cmd])
    return res.stdout.strip()


def ensure_container_running() -> None:
    """Pastikan container forensik-server berstatus running."""
    res = run_cmd(
        ["docker", "inspect", "-f", "{{.State.Running}}", CONTAINER_NAME],
        check=False,
    )
    if res.returncode != 0 or res.stdout.strip() != "true":
        print(
            f"[ERROR] Container '{CONTAINER_NAME}' belum berjalan.\n"
            "Jalankan: docker compose up -d --build",
            file=sys.stderr,
        )
        sys.exit(1)


def get_completed_stages() -> set[str]:
    """Baca daftar tahap simulasi yang sudah dijalankan di container."""
    out = docker_exec(f"cat {STATE_FILE} 2>/dev/null || true")
    return {line.strip() for line in out.splitlines() if line.strip()}


def mark_stage_done(stage: str) -> None:
    """Catat tahap simulasi yang telah selesai dijalankan."""
    docker_exec(f"echo '{stage}' >> {STATE_FILE}")


def append_log(log_name: str, lines: list[str]) -> None:
    """Tambahkan baris log ke /var/log/forensik/<log_name> di dalam container."""
    payload = "\n".join(lines) + "\n"
    subprocess.run(
        [
            "docker",
            "exec",
            "-i",
            CONTAINER_NAME,
            "bash",
            "-c",
            f"cat >> /var/log/forensik/{log_name}",
        ],
        input=payload,
        text=True,
        check=True,
    )


def send_http_request(path: str, forwarded_ip: str, user_agent: str) -> int:
    """Kirim request HTTP ke server simulasi agar tercatat oleh access.log."""
    req = urllib.request.Request(
        f"{WEB_URL}{path}",
        headers={
            "X-Forwarded-For": forwarded_ip,
            "User-Agent": user_agent,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def now_syslog_ts() -> str:
    """Format timestamp standar syslog (MMM DD HH:MM:SS)."""
    return datetime.now().astimezone().strftime("%b %d %H:%M:%S")


def stage_1_normal_traffic() -> None:
    """Tahap 1: Menghasilkan aktivitas normal server sebagai baseline noise."""
    print("\n[TAHAP 1/7] Mengirim aktivitas normal server (noise baseline)...")
    send_http_request("/index.html", "192.168.10.21", "Mozilla/5.0 (InternalBrowser)")
    send_http_request("/about.html", "192.168.10.34", "Mozilla/5.0 (InternalBrowser)")
    ts = now_syslog_ts()
    append_log(
        "auth.log",
        [
            f"{ts} forensik-server sshd[1042]: Accepted publickey for sysadmin from 192.168.10.15 port 51204 ssh2",
            f"{ts} forensik-server sudo[1055]: sysadmin : TTY=pts/0 ; PWD=/home/sysadmin ; USER=root ; COMMAND=/usr/bin/systemctl status web",
        ],
    )
    append_log(
        "syslog",
        [
            f"{ts} forensik-server cron[910]: (root) CMD (/usr/local/bin/healthcheck.sh --quiet)",
            f"{ts} forensik-server healthcheck[912]: OK - disk_usage=34% memory_usage=41%",
        ],
    )
    mark_stage_done("1")
    print("  -> Selesai: log akses normal, autentikasi sysadmin, dan healthcheck tercatat.")


def stage_2_initial_access() -> None:
    """Tahap 2: Simulasi fase Initial Access (anomali login & probing web)."""
    print("\n[TAHAP 2/7] Mensimulasikan fase Initial Access (anomali akses)...")
    ts = now_syslog_ts()
    append_log(
        "auth.log",
        [
            f"{ts} forensik-server sshd[1401]: Failed password for invalid user admin_test from 203.0.113.45 port 44102 ssh2",
            f"{ts} forensik-server sshd[1403]: Failed password for websvc from 203.0.113.45 port 44118 ssh2",
            f"{ts} forensik-server sshd[1409]: Accepted password for websvc from 203.0.113.45 port 44130 ssh2",
            f"{ts} forensik-server sshd[1409]: pam_unix(sshd:session): session opened for user websvc by (uid=0)",
        ],
    )
    append_log(
        "syslog",
        [
            f"{ts} forensik-server systemd-logind[512]: New session 48 of user websvc from 203.0.113.45.",
        ],
    )
    send_http_request("/index.html", "203.0.113.45", "python-requests/2.31.0")
    send_http_request("/admin-console", "203.0.113.45", "python-requests/2.31.0")
    send_http_request("/.env", "203.0.113.45", "python-requests/2.31.0")
    mark_stage_done("2")
    print("  -> Selesai: anomali autentikasi dan permintaan HTTP mencurigakan tercatat.")


def stage_3_file_changes() -> None:
    """Tahap 3: Simulasi perubahan, penambahan, penghapusan file, dan chmod."""
    print("\n[TAHAP 3/7] Mensimulasikan fase Modification & Persistence (perubahan file)...")
    ts = now_syslog_ts()

    # 1) Modifikasi halaman utama (perubahan konten web tanpa otorisasi)
    docker_exec(
        "cat <<'EOF' > /var/www/html/index.html\n"
        "<!DOCTYPE html>\n"
        "<html lang=\"id\">\n"
        "<head><meta charset=\"UTF-8\"><title>Portal Internal Perusahaan</title></head>\n"
        "<body>\n"
        "  <!-- modified: unauthorized notice -->\n"
        "  <h1>Layanan Sedang Dalam Pemeliharaan Darurat</h1>\n"
        "  <p>Akses portal sementara dialihkan. Hubungi administrator sistem.</p>\n"
        "</body>\n"
        "</html>\n"
        "EOF"
    )
    time.sleep(0.3)

    # 2) Tambah file tersembunyi di direktori web dan home
    docker_exec(
        "cat <<'EOF' > /var/www/html/.maint_note.txt\n"
        "# Temporary maintenance diagnostics note\n"
        "node_id=srv-portal-01\n"
        "ref_addr=203.0.113.45\n"
        "sync_token=9f4a2c18e7b0\n"
        "EOF"
    )
    time.sleep(0.3)

    docker_exec(
        "cat <<'EOF' > /home/sysadmin/.profile_backup\n"
        "# Local environment backup\n"
        "export HISTCONTROL=ignoreboth\n"
        "export PATH=\"$PATH:/var/tmp/.bin\"\n"
        "EOF"
    )
    time.sleep(0.3)

    # 3) Ubah konfigurasi dan izin akses file sensitif simulasi
    docker_exec(
        "sed -i 's/allow_remote_debug=false/allow_remote_debug=true/' /etc/app/server.conf && "
        "sed -i 's/log_level=INFO/log_level=DEBUG/' /etc/app/server.conf"
    )
    time.sleep(0.3)
    docker_exec("chmod 777 /etc/app/accounts.conf")
    time.sleep(0.3)

    # 4) Hapus salah satu file baseline untuk memicu jejak penghapusan
    docker_exec("rm -f /var/www/html/about.html")

    append_log(
        "syslog",
        [
            f"{ts} forensik-server app-monitor[770]: NOTICE configuration reload triggered for /etc/app/server.conf",
        ],
    )
    send_http_request("/.maint_note.txt", "203.0.113.45", "python-requests/2.31.0")
    mark_stage_done("3")
    print("  -> Selesai: modifikasi file, penambahan artefak dummy, chmod, dan penghapusan tercatat.")


def stage_4_defense_evasion() -> None:
    """Tahap 4: Simulasi fase Defense Evasion (timestomping & pemotongan log)."""
    print("\n[TAHAP 4/7] Mensimulasikan fase Defense Evasion (timestomping & manipulasi log)...")
    ts = now_syslog_ts()

    # 1) Timestomping: ubah mtime file artefak mundur 30 hari (ctime tetap waktu nyata)
    docker_exec('touch -d "30 days ago" /var/www/html/.maint_note.txt')
    time.sleep(0.3)

    # 2) Pemotongan sebagian baris pada auth.log (simulasi upaya menghapus jejak login)
    docker_exec(
        "grep -v 'Accepted password for websvc' /var/log/forensik/auth.log > /tmp/auth.tmp && "
        "cat /tmp/auth.tmp > /var/log/forensik/auth.log && rm -f /tmp/auth.tmp"
    )
    time.sleep(0.3)

    append_log(
        "syslog",
        [
            f"{ts} forensik-server log-watchdog[805]: WARNING size reduction or truncation detected on /var/log/forensik/auth.log",
        ],
    )
    mark_stage_done("4")
    print("  -> Selesai: manipulasi timestamp dan indikasi pemotongan log tercatat.")


def stage_5_web_asset_tampering() -> None:
    """Tahap 5: Simulasi Supply-Chain / Web Asset Tampering & manipulasi access.log."""
    print("\n[TAHAP 5/7] Mensimulasikan Supply-Chain / Web Asset Tampering & manipulasi access.log...")
    ts = now_syslog_ts()

    # 1) Injeksi skrip tambahan pada aset JavaScript produksi (/var/www/html/assets/app.js)
    docker_exec(
        "cat <<'EOF' >> /var/www/html/assets/app.js\n"
        "\n"
        "/* analytics-patch v2.4.1-hotfix */\n"
        "(function () {\n"
        "  var endpoint = \"https://198.51.100.77/collect\";\n"
        "  if (window && window.location) {\n"
        "    console.debug(\"telemetry_init\", endpoint);\n"
        "  }\n"
        "})();\n"
        "EOF"
    )
    time.sleep(0.3)

    # 2) Request aset JS oleh klien internal dan IP eksternal agar tercatat di access.log
    send_http_request("/assets/app.js", "192.168.10.21", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    send_http_request("/assets/app.js", "203.0.113.45", "python-requests/2.31.0")
    time.sleep(0.3)

    # 3) Manipulasi access.log: hapus jejak probing /admin-console & sisipkan entri spoofed
    docker_exec(
        "grep -v '/admin-console' /var/log/forensik/access.log > /tmp/access.tmp && "
        "cat /tmp/access.tmp > /var/log/forensik/access.log && rm -f /tmp/access.tmp"
    )
    time.sleep(0.2)

    access_ts = datetime.now().astimezone().strftime("%d/%b/%Y:%H:%M:%S %z")
    append_log(
        "access.log",
        [
            f'127.0.0.1 - - [{access_ts}] "GET /healthz HTTP/1.1" 200 - "kube-probe/1.28"',
        ],
    )
    append_log(
        "syslog",
        [
            f"{ts} forensik-server log-watchdog[812]: WARNING unexpected modification or line removal detected on /var/log/forensik/access.log",
        ],
    )
    mark_stage_done("5")
    print("  -> Selesai: injeksi marker pada assets/app.js dan manipulasi access.log tercatat.")


def stage_6_insider_threat() -> None:
    """Tahap 6: Simulasi Insider Threat (akses lokal sysadmin & penyalinan data sensitif)."""
    print("\n[TAHAP 6/7] Mensimulasikan Insider Threat (akses sysadmin & staging data sensitif)...")
    ts = now_syslog_ts()

    # 1) Aktivitas login & eskalasi sudo oleh akun internal sysadmin dari workstation lain
    append_log(
        "auth.log",
        [
            f"{ts} forensik-server sshd[1602]: Accepted publickey for sysadmin from 192.168.10.88 port 53910 ssh2",
            f"{ts} forensik-server sudo[1610]: sysadmin : TTY=pts/1 ; PWD=/home/sysadmin ; USER=root ; COMMAND=/bin/cp /etc/app/accounts.conf /home/sysadmin/.staging_insider/accounts.conf",
            f"{ts} forensik-server sudo[1614]: sysadmin : TTY=pts/1 ; PWD=/home/sysadmin ; USER=root ; COMMAND=/bin/cp /etc/app/server.conf /home/sysadmin/.staging_insider/server.conf",
        ],
    )

    # 2) Modifikasi file baseline di /home/sysadmin (notes.txt & .bashrc)
    docker_exec(
        "cat <<'EOF' >> /home/sysadmin/notes.txt\n"
        "# Catatan internal: arsip konfigurasi dipindahkan sementara ke .staging_insider\n"
        "EOF"
    )
    time.sleep(0.2)
    docker_exec(
        "cat <<'EOF' >> /home/sysadmin/.bashrc\n"
        "# Local backup helper\n"
        "alias pkg_cfg='tar -czf /tmp/.cfg_export.tar.gz /etc/app'\n"
        "EOF"
    )
    time.sleep(0.2)

    # 3) Penyalinan file konfigurasi sensitif ke folder staging tersembunyi
    docker_exec(
        "mkdir -p /home/sysadmin/.staging_insider && "
        "cp /etc/app/accounts.conf /home/sysadmin/.staging_insider/accounts.conf && "
        "cp /etc/app/server.conf /home/sysadmin/.staging_insider/server.conf && "
        "chmod 600 /home/sysadmin/.staging_insider/accounts.conf"
    )
    time.sleep(0.2)

    append_log(
        "syslog",
        [
            f"{ts} forensik-server insider-audit[842]: NOTICE sensitive config copied to /home/sysadmin/.staging_insider by uid=0 (sudo sysadmin)",
        ],
    )
    mark_stage_done("6")
    print("  -> Selesai: aktivitas insider sysadmin, modifikasi notes/.bashrc, dan staging data tercatat.")


def stage_7_persistence_and_exfil() -> None:
    """Tahap 7: Simulasi Persistensi Cron/SSH & Eksfiltrasi Arsip via HTTP."""
    print("\n[TAHAP 7/7] Mensimulasikan Persistensi Cron/SSH & Eksfiltrasi Data Arsip...")
    ts = now_syslog_ts()

    # 1) Artefak persistensi kunci SSH
    docker_exec(
        "mkdir -p /home/sysadmin/.ssh && chmod 700 /home/sysadmin/.ssh && "
        "cat <<'EOF' > /home/sysadmin/.ssh/authorized_keys\n"
        "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIK9xLm2pQ8rT4vW1yZ3bN5mC7xV9zB2nM4kL6jH8gF0d ops-recovery@203.0.113.45\n"
        "EOF\n"
        "chmod 600 /home/sysadmin/.ssh/authorized_keys"
    )
    time.sleep(0.2)

    # 2) Artefak persistensi cron
    docker_exec(
        "cat <<'EOF' > /etc/app/.cron_sync_job\n"
        "#!/bin/sh\n"
        "# Jadwal: */15 * * * * websvc /etc/app/.cron_sync_job --dry-run\n"
        "logger -t cron-sync \"heartbeat ok\"\n"
        "EOF\n"
        "chmod 755 /etc/app/.cron_sync_job"
    )
    time.sleep(0.2)

    # 3) Staging arsip terkompresi di direktori web lalu unduh (eksfiltrasi) & hapus arsip
    docker_exec(
        "tar -czf /var/www/html/assets/.backup_bundle.tar.gz "
        "/etc/app/accounts.conf /etc/app/server.conf /home/sysadmin/notes.txt 2>/dev/null"
    )
    time.sleep(0.3)
    send_http_request("/assets/.backup_bundle.tar.gz", "198.51.100.77", "curl/8.5.0")
    time.sleep(0.3)
    docker_exec("rm -f /var/www/html/assets/.backup_bundle.tar.gz")

    append_log(
        "syslog",
        [
            f"{ts} forensik-server cron[1920]: (websvc) CMD (/etc/app/.cron_sync_job --dry-run)",
            f"{ts} forensik-server net-monitor[901]: WARNING outbound archive download /assets/.backup_bundle.tar.gz to 198.51.100.77",
        ],
    )
    mark_stage_done("7")
    print("  -> Selesai: persistensi SSH/cron, staging arsip, unduhan eksfiltrasi HTTP, dan penghapusan arsip tercatat.")


STAGES = {
    "1": stage_1_normal_traffic,
    "2": stage_2_initial_access,
    "3": stage_3_file_changes,
    "4": stage_4_defense_evasion,
    "5": stage_5_web_asset_tampering,
    "6": stage_6_insider_threat,
    "7": stage_7_persistence_and_exfil,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simulasi insiden digital forensik pada container forensik-server."
    )
    parser.add_argument(
        "--manual",
        action="store_true",
        help="Berhenti di antara setiap tahap dan tunggu tombol Enter (cocok untuk rekaman video).",
    )
    parser.add_argument(
        "--stage",
        choices=["1", "2", "3", "4", "5", "6", "7", "all"],
        default="all",
        help="Jalankan tahap tertentu saja (1-7) atau semua tahap (all).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Izinkan menjalankan ulang tahap tanpa reset terlebih dahulu.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ensure_container_running()
    completed = get_completed_stages()

    target_stages = ["1", "2", "3", "4", "5", "6", "7"] if args.stage == "all" else [args.stage]

    if args.stage == "all" and completed and not args.force:
        print(
            "[PERINGATAN] Simulasi sudah pernah dijalankan pada container ini "
            f"(tahap selesai: {', '.join(sorted(completed))}).\n"
            "Untuk mengulang dari kondisi bersih, jalankan:\n"
            "  bash scripts/reset_lab.sh"
        )
        sys.exit(2)

    print("============================================================")
    print("  SIMULASI INSIDEN DIGITAL FORENSIK (Container: forensik-server)")
    print("============================================================")

    for idx, stage_id in enumerate(target_stages):
        if stage_id in completed and not args.force:
            print(f"[INFO] Tahap {stage_id} sudah dijalankan sebelumnya (lewati).")
            continue
        if args.manual and idx > 0:
            input("\n>>> Tekan [Enter] untuk melanjutkan ke tahap berikutnya...")
        STAGES[stage_id]()
        time.sleep(0.5)

    print("\n[SELESAI] Seluruh tahap yang diminta telah dieksekusi.")
    print("Langkah berikutnya: lakukan akuisisi & pelacakan bukti dengan:")
    print("  docker diff forensik-server")
    print("  bash scripts/run_manual.sh")


if __name__ == "__main__":
    main()
