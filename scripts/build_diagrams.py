#!/usr/bin/env python3
"""Generator 3 diagram investigasi DFIR beresolusi tinggi (SVG -> PNG via PyQt6).

Didesain serasi dengan palet Clean Light (#F8FAFC), Navy (#1E3A8A), dan Teal (#0D9488)
serta proporsi kanvas konten slide 16:9 (12.33" x 5.80" -> 2466 x 1160 px).
"""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from xml.sax.saxutils import escape as _xml_esc

from PyQt6.QtCore import QByteArray, QRectF
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QApplication

ROOT_DIR = Path(__file__).resolve().parent.parent
DIAGRAMS_DIR = ROOT_DIR / "diagrams"

W = 2466
H = 1160


def _render_svg_to_png(svg_str: str, out_path: Path) -> None:
    app = QApplication.instance() or QApplication([])
    _ = app
    out_path.parent.mkdir(parents=True, exist_ok=True)
    renderer = QSvgRenderer(QByteArray(svg_str.encode("utf-8")))
    img = QImage(W, H, QImage.Format.Format_ARGB32)
    img.fill(QColor("#F8FAFC"))
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    renderer.render(painter, QRectF(0, 0, W, H))
    painter.end()
    img.save(str(out_path), "PNG")


def _common_defs() -> str:
    return """
    <defs>
      <style>
        .sans { font-family: 'DejaVu Sans', Arial, sans-serif; }
        .mono { font-family: 'DejaVu Sans Mono', monospace; }
        .title { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; }
      </style>
      <marker id="arr-navy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#1E3A8A"/>
      </marker>
      <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#0D9488"/>
      </marker>
      <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#B91C1C"/>
      </marker>
      <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#B45309"/>
      </marker>
      <marker id="arr-cyan" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#0284C7"/>
      </marker>
    </defs>
    """


def build_diagram_1(out_path: Path) -> None:
    """Diagram 1: Arsitektur Sistem, Sumber Log & Alur Akuisisi Non-Destruktif."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
    {_common_defs()}
    <rect width="{W}" height="{H}" fill="#F8FAFC"/>

    <!-- Top Stage Strip -->
    <rect x="30" y="18" width="490" height="44" rx="8" fill="#1E3A8A"/>
    <text x="275" y="47" text-anchor="middle" class="title" font-size="21" fill="#FFFFFF">1. SUMBER AKTIVITAS &amp; BASELINE</text>

    <rect x="610" y="18" width="1170" height="44" rx="8" fill="#0B132B"/>
    <text x="1195" y="47" text-anchor="middle" class="title" font-size="21" fill="#22D3EE">2. HOST TARGET: forensik-server (OverlayFS + Kernel Audit)</text>

    <rect x="1870" y="18" width="566" height="44" rx="8" fill="#0D9488"/>
    <text x="2153" y="47" text-anchor="middle" class="title" font-size="21" fill="#FFFFFF">3. MEDIA INVESTIGASI &amp; CUSTODY</text>

    <!-- COL 1: Aktor & Baseline -->
    <!-- Card 1A: Aktor Eksternal -->
    <rect x="30" y="88" width="490" height="292" rx="12" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2.5"/>
    <rect x="30" y="88" width="10" height="292" rx="4" fill="#B91C1C"/>
    <rect x="56" y="106" width="38" height="32" rx="6" fill="#B91C1C"/>
    <text x="75" y="128" text-anchor="middle" class="mono" font-size="17" font-weight="700" fill="#FFFFFF">EXT</text>
    <text x="108" y="129" class="title" font-size="23" fill="#B91C1C">Aktor Eksternal (Attacker)</text>
    <text x="56" y="172" class="mono" font-size="19" font-weight="700" fill="#0F172A">• 203.0.113.45</text>
    <text x="76" y="202" class="sans" font-size="18" fill="#334155">Brute-force &amp; SSH websvc (session 48),</text>
    <text x="76" y="228" class="sans" font-size="18" fill="#334155">probing 404, deface &amp; cek app.js</text>
    <text x="56" y="274" class="mono" font-size="19" font-weight="700" fill="#0F172A">• 198.51.100.77</text>
    <text x="76" y="304" class="sans" font-size="18" fill="#334155">Endpoint telemetry C2 &amp; pengunduh</text>
    <text x="76" y="330" class="mono" font-size="17" fill="#334155">.backup_bundle.tar.gz (curl/8.5.0)</text>

    <!-- Card 1B: Aktor Internal -->
    <rect x="30" y="408" width="490" height="292" rx="12" fill="#FFFBEB" stroke="#FCD34D" stroke-width="2.5"/>
    <rect x="30" y="408" width="10" height="292" rx="4" fill="#B45309"/>
    <rect x="56" y="426" width="38" height="32" rx="6" fill="#B45309"/>
    <text x="75" y="448" text-anchor="middle" class="mono" font-size="17" font-weight="700" fill="#FFFFFF">INT</text>
    <text x="108" y="449" class="title" font-size="23" fill="#B45309">Aktor Internal (Insider &amp; Normal)</text>
    <text x="56" y="494" class="mono" font-size="19" font-weight="700" fill="#0F172A">• 192.168.10.88 (sysadmin)</text>
    <text x="76" y="524" class="sans" font-size="18" fill="#334155">Login SSH pts/1 &amp; eskalasi sudo cp</text>
    <text x="76" y="550" class="mono" font-size="17" fill="#334155">konfigurasi ke .staging_insider/</text>
    <text x="56" y="596" class="mono" font-size="19" font-weight="700" fill="#0F172A">• 192.168.10.15 / .21 / .34</text>
    <text x="76" y="626" class="sans" font-size="18" fill="#334155">Trafik operasional normal (baseline)</text>
    <text x="76" y="652" class="sans" font-size="18" fill="#334155">sebagai pembanding noise</text>

    <!-- Card 1C: Baseline Integritas -->
    <rect x="30" y="728" width="490" height="304" rx="12" fill="#F0FDFA" stroke="#5EEAD4" stroke-width="2.5"/>
    <rect x="30" y="728" width="10" height="304" rx="4" fill="#0D9488"/>
    <rect x="56" y="746" width="46" height="32" rx="6" fill="#0D9488"/>
    <text x="79" y="768" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#FFFFFF">BASE</text>
    <text x="116" y="769" class="title" font-size="23" fill="#0D9488">Baseline Integritas Awal</text>
    <text x="56" y="814" class="mono" font-size="18" font-weight="700" fill="#0F172A">Lokasi: /var/lib/baseline/</text>
    <text x="56" y="852" class="mono" font-size="18" fill="#334155">• hashes.sha256  (7 berkas)</text>
    <text x="56" y="886" class="mono" font-size="18" fill="#334155">• metadata.txt   (mode|size|mtime)</text>
    <text x="56" y="942" class="sans" font-size="18" fill="#334155">Acuan wajib saat triage menggunakan</text>
    <text x="56" y="972" class="mono" font-size="18" font-weight="700" fill="#0D9488">sha256sum -c hashes.sha256</text>

    <!-- COL 2: Container Frame -->
    <rect x="610" y="88" width="1170" height="944" rx="16" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="3" stroke-dasharray="10,6"/>

    <!-- Web Server -->
    <rect x="642" y="114" width="510" height="270" rx="12" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
    <rect x="642" y="114" width="10" height="270" rx="4" fill="#1E3A8A"/>
    <text x="670" y="152" class="title" font-size="22" fill="#1E3A8A">Layanan Web (server_app.py)</text>
    <text x="670" y="192" class="mono" font-size="18" fill="#334155">Port 8080 (ThreadingHTTPServer)</text>
    <text x="670" y="226" class="sans" font-size="18" fill="#334155">Melayani konten statis /var/www/html</text>
    <text x="670" y="260" class="sans" font-size="18" fill="#334155">Mencatat IP (X-Forwarded-For), status</text>
    <text x="670" y="294" class="mono" font-size="18" fill="#1E3A8A">HTTP &amp; User-Agent -> access.log</text>

    <!-- Target Directories -->
    <rect x="1192" y="114" width="556" height="270" rx="12" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
    <rect x="1192" y="114" width="10" height="270" rx="4" fill="#B91C1C"/>
    <text x="1220" y="152" class="title" font-size="22" fill="#B91C1C">Direktori Produksi Terdampak</text>
    <text x="1220" y="194" class="mono" font-size="18" fill="#0F172A">• /var/www/html/ (index, about, app.js)</text>
    <text x="1220" y="232" class="mono" font-size="18" fill="#0F172A">• /etc/app/ (server, accounts, .cron)</text>
    <text x="1220" y="270" class="mono" font-size="18" fill="#0F172A">• /home/sysadmin/ (notes, .bashrc,</text>
    <text x="1240" y="302" class="mono" font-size="18" fill="#0F172A">.profile_backup, .ssh/, .staging*)</text>
    <text x="1220" y="346" class="sans" font-size="17" font-weight="700" fill="#B91C1C">Status OverlayFS: 7 A | 6 C | 1 D + 1 Transien</text>

    <!-- Kernel Audit inotifywait -->
    <rect x="920" y="454" width="828" height="190" rx="12" fill="#EFF6FF" stroke="#1E3A8A" stroke-width="2.2"/>
    <rect x="920" y="454" width="10" height="190" rx="4" fill="#0284C7"/>
    <text x="948" y="492" class="title" font-size="22" fill="#1E3A8A">Audit Filesystem Real-Time (inotifywait)</text>
    <text x="948" y="530" class="mono" font-size="18" fill="#334155">Pantau: /var/www/html  /etc/app  /home/sysadmin  /var/log/forensik</text>
    <text x="948" y="564" class="mono" font-size="18" fill="#334155">Event : CREATE | MODIFY | DELETE | MOVED_FROM/TO | ATTRIB</text>
    <text x="948" y="598" class="mono" font-size="18" font-weight="700" fill="#0284C7">Output: /var/log/forensik/audit_fs.jsonl (timestamp, mode, size)</text>

    <!-- Central Forensic Log Dir -->
    <rect x="642" y="718" width="1106" height="284" rx="12" fill="#0B132B" stroke="#1E3A8A" stroke-width="2.5"/>
    <rect x="642" y="718" width="10" height="284" rx="4" fill="#22D3EE"/>
    <text x="676" y="762" class="title" font-size="23" fill="#22D3EE">Direktori Log Forensik (/var/log/forensik/)</text>
    <text x="676" y="810" class="mono" font-size="19" fill="#E2E8F0">1. auth.log        (1.063 B |  8 baris)  -> SSH brute-force, session, sudo cp (693 -> 586 B)</text>
    <text x="676" y="852" class="mono" font-size="19" fill="#E2E8F0">2. access.log      (1.239 B | 11 baris)  -> HTTP request, 404 probe, spoof kube-probe, exfil</text>
    <text x="676" y="894" class="mono" font-size="19" fill="#6EE7B7">3. audit_fs.jsonl  (8.100 B | 68 event)  -> Inotify real-time (termasuk arsip transien 525 B)</text>
    <text x="676" y="936" class="mono" font-size="19" fill="#FCD34D">4. syslog          (1.121 B | 10 baris)  -> systemd-logind, log-watchdog, insider-audit, net-mon</text>

    <!-- COL 3: Evidence Acquired & Custody -->
    <rect x="1870" y="88" width="566" height="440" rx="12" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="2.5"/>
    <rect x="1870" y="88" width="10" height="440" rx="4" fill="#1E3A8A"/>
    <text x="1900" y="130" class="title" font-size="23" fill="#1E3A8A">Salinan Bukti (./evidence_acquired/)</text>
    <text x="1900" y="168" class="sans" font-size="19" font-weight="700" fill="#0F172A">Akuisisi Non-Destruktif (Read-Only Analysis):</text>
    <text x="1900" y="210" class="mono" font-size="17.5" fill="#334155">• docker diff    -> docker_diff.txt (117 baris)</text>
    <text x="1900" y="246" class="mono" font-size="17.5" fill="#334155">• docker cp      -> logs/ (4 berkas log)</text>
    <text x="1900" y="282" class="mono" font-size="17.5" fill="#334155">• docker cp      -> baseline/ (hashes &amp; metadata)</text>
    <text x="1900" y="318" class="mono" font-size="17.5" fill="#334155">• docker cp      -> files/ (www, app, sysadmin)</text>
    <rect x="1900" y="358" width="510" height="132" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
    <text x="1920" y="394" class="sans" font-size="18" font-weight="700" fill="#1E3A8A">Prinsip Preservasi (NIST SP 800-86):</text>
    <text x="1920" y="426" class="sans" font-size="17.5" fill="#334155">Seluruh perintah grep, jq, dan sha256sum hanya</text>
    <text x="1920" y="454" class="sans" font-size="17.5" fill="#334155">dijalankan pada salinan agar bukti asli tetap utuh.</text>

    <rect x="1870" y="592" width="566" height="440" rx="12" fill="#F0FDFA" stroke="#0D9488" stroke-width="2.5"/>
    <rect x="1870" y="592" width="10" height="440" rx="4" fill="#0D9488"/>
    <text x="1900" y="636" class="title" font-size="23" fill="#0D9488">Chain of Custody (SHA-256)</text>
    <text x="1900" y="678" class="mono" font-size="18" font-weight="700" fill="#0F172A">evidence_custody.sha256:</text>
    <rect x="1900" y="698" width="510" height="176" rx="8" fill="#0B132B"/>
    <text x="1918" y="734" class="mono" font-size="17" fill="#6EE7B7">access.log     : d86471c65cef4ef8... OK</text>
    <text x="1918" y="772" class="mono" font-size="17" fill="#6EE7B7">audit_fs.jsonl : e2afbcb2421263d6... OK</text>
    <text x="1918" y="810" class="mono" font-size="17" fill="#6EE7B7">auth.log       : cc9e348278cbbf4c... OK</text>
    <text x="1918" y="848" class="mono" font-size="17" fill="#6EE7B7">syslog         : fc232fe3b0509354... OK</text>
    <text x="1900" y="920" class="mono" font-size="18" font-weight="700" fill="#0D9488">Verifikasi : sha256sum -c -> 4/4 OK</text>
    <text x="1900" y="958" class="mono" font-size="18" fill="#334155">Akuisisi   : 2026-12-17 10:36:48 +0700</text>
    <text x="1900" y="996" class="sans" font-size="17" fill="#334155">Menjamin integritas barang bukti siap audit.</text>

    <!-- Orthogonal Connectors & Pills -->
    <!-- Attacker -> Web Server -->
    <line x1="520" y1="234" x2="634" y2="234" stroke="#B91C1C" stroke-width="3.2" marker-end="url(#arr-red)"/>
    <rect x="526" y="186" width="102" height="32" rx="6" fill="#FFFFFF" stroke="#B91C1C" stroke-width="1.8"/>
    <text x="577" y="207" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="#B91C1C">HTTP/SSH</text>

    <!-- Insider -> Log Dir -->
    <path d="M 520 554 L 568 554 L 568 830 L 634 830" fill="none" stroke="#B45309" stroke-width="3.2" marker-end="url(#arr-amber)"/>
    <rect x="518" y="646" width="104" height="32" rx="6" fill="#FFFFFF" stroke="#B45309" stroke-width="1.8"/>
    <text x="570" y="667" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="#B45309">sudo/auth</text>

    <!-- Web Server -> Log Dir -->
    <line x1="775" y1="384" x2="775" y2="710" stroke="#1E3A8A" stroke-width="3.2" marker-end="url(#arr-navy)"/>
    <rect x="708" y="530" width="134" height="34" rx="6" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="1.8"/>
    <text x="775" y="553" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#1E3A8A">access.log</text>

    <!-- Target Dirs -> inotifywait -->
    <line x1="1470" y1="384" x2="1470" y2="446" stroke="#0284C7" stroke-width="3.2" marker-end="url(#arr-cyan)"/>
    <rect x="1414" y="398" width="112" height="32" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.8"/>
    <text x="1470" y="419" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#0284C7">inotify</text>

    <!-- inotifywait -> Log Dir -->
    <line x1="1334" y1="644" x2="1334" y2="710" stroke="#0284C7" stroke-width="3.2" marker-end="url(#arr-cyan)"/>
    <rect x="1282" y="660" width="104" height="32" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.8"/>
    <text x="1334" y="681" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#0284C7">JSONL</text>

    <!-- Log Dir -> Evidence Acquired -->
    <path d="M 1748 860 L 1784 860 L 1784 228 L 1862 228" fill="none" stroke="#1E3A8A" stroke-width="3.2" marker-end="url(#arr-navy)"/>
    <rect x="1731" y="392" width="106" height="36" rx="6" fill="#FFFFFF" stroke="#1E3A8A" stroke-width="1.8"/>
    <text x="1784" y="416" text-anchor="middle" class="mono" font-size="15.5" font-weight="700" fill="#1E3A8A">docker cp</text>

    <!-- Baseline -> Evidence Acquired (bottom clean route) -->
    <path d="M 275 1032 L 275 1106 L 1848 1106 L 1848 336 L 1862 336" fill="none" stroke="#0D9488" stroke-width="3.2" marker-end="url(#arr-teal)"/>
    <rect x="970" y="1086" width="220" height="36" rx="6" fill="#FFFFFF" stroke="#0D9488" stroke-width="2"/>
    <text x="1080" y="1110" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#0D9488">Baseline Hash &amp; Diff</text>

    <!-- Evidence Acquired -> Custody -->
    <line x1="2153" y1="528" x2="2153" y2="584" stroke="#0D9488" stroke-width="3.2" marker-end="url(#arr-teal)"/>
    <rect x="2088" y="542" width="130" height="34" rx="6" fill="#FFFFFF" stroke="#0D9488" stroke-width="2"/>
    <text x="2153" y="564" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#0D9488">sha256sum</text>
    </svg>"""
    _render_svg_to_png(svg, out_path)


def build_diagram_2(out_path: Path) -> None:
    """Diagram 2: Rekonstruksi Kronologi Serangan 7 Fase (Clean Light + Navy + Teal)."""
    phases_top = [
        ("1", "FASE 1  •  10:36:17 WIB", "Baseline Normal", "Taktik: Operational Baseline",
         "#0D9488", "#F0FDFA", "#5EEAD4",
         ["Aktor: 192.168.10.15 / .21 / .34", "• Login publickey sysadmin", "• sudo systemctl status web", "• GET /index.html & /about.html", "Log: auth, access, syslog"]),
        ("2", "FASE 2  •  10:36:18 WIB", "Initial Access", "MITRE: Brute Force & Valid Acc (T1078)",
         "#B91C1C", "#FEF2F2", "#FCA5A5",
         ["Aktor: 203.0.113.45 (websvc)", "• 2x Failed password SSH", "• Session 48 websvc dibuka", "• Probing /admin-console & /.env", "Log: auth.log, syslog, access.log"]),
        ("3", "FASE 3  •  10:36:19–21 WIB", "Modification", "MITRE: Defacement & Tamper (T1565)",
         "#B91C1C", "#FEF2F2", "#FCA5A5",
         ["Aktor: Sesi websvc lokal", "• Deface /var/www/html/index.html", "• Drop .maint_note & .profile_backup", "• server.conf debug=true; chmod 777", "• DELETE /var/www/html/about.html"]),
        ("4", "FASE 4  •  10:36:21–22 WIB", "Defense Evasion", "MITRE: Timestomp & Log Del (T1070)",
         "#B45309", "#FFFBEB", "#FCD34D",
         ["Aktor: Sesi lokal / 203.0.113.45", "• touch -d 30d .maint_note.txt", "  (mtime mundur ke 2026-11-17)", "• Potong auth.log (693 -> 586 B)", "Log: audit_fs & log-watchdog[805]"]),
    ]

    phases_bot = [
        ("5", "FASE 5  •  10:36:23–24 WIB", "Web Tampering", "MITRE: Supply-Chain & Spoof (T1070.002)",
         "#B91C1C", "#FEF2F2", "#FCA5A5",
         ["Aktor: Lokal & 203.0.113.45", "• Injeksi JS assets/app.js (327 B)", "  beacon -> 198.51.100.77/collect", "• Hapus /admin-console (1144->1031 B)", "• Sisip spoofed 127.0.0.1 kube-probe"]),
        ("6", "FASE 6  •  10:36:25–26 WIB", "Insider Threat", "MITRE: Privilege & Collection (T1005)",
         "#B45309", "#FFFBEB", "#FCD34D",
         ["Aktor: 192.168.10.88 (sysadmin)", "• sudo cp accounts & server.conf", "  ke .staging_insider/ (chmod 600)", "• Ubah notes.txt & .bashrc (pkg_cfg)", "Log: auth.log, insider-audit[842]"]),
        ("7", "FASE 7  •  10:36:26–28 WIB", "Persist & Exfil", "MITRE: SSH/Cron & Exfil (T1098/T1041)",
         "#1E3A8A", "#EFF6FF", "#93C5FD",
         ["Aktor: 198.51.100.77 & lokal", "• + .ssh/authorized_keys (mode 600)", "• + /etc/app/.cron_sync_job (755)", "• Buat .backup_bundle.tar.gz (525 B)", "• GET 200 (curl/8.5.0) -> DELETE"]),
    ]

    cards_svg = []
    # Top row: 4 cards
    cw_top = 552
    gap_top = 52
    for i, (num, hdr, title, sub, acc, bg, brd, lines) in enumerate(phases_top):
        x = 46 + i * (cw_top + gap_top)
        y = 38
        ch = 418
        cards_svg.append(f"""
        <rect x="{x}" y="{y+34}" width="{cw_top}" height="{ch}" rx="12" fill="{bg}" stroke="{brd}" stroke-width="2.2"/>
        <rect x="{x}" y="{y+34}" width="9" height="{ch}" rx="4" fill="{acc}"/>
        <rect x="{x+24}" y="{y}" width="{cw_top-24}" height="46" rx="10" fill="{acc}"/>
        <circle cx="{x+24}" cy="{y+23}" r="23" fill="#0B132B" stroke="#FFFFFF" stroke-width="3"/>
        <text x="{x+24}" y="{y+30}" text-anchor="middle" class="mono" font-size="20" font-weight="700" fill="#FFFFFF">{_xml_esc(num)}</text>
        <text x="{x+64}" y="{y+30}" class="mono" font-size="18" font-weight="700" fill="#FFFFFF">{_xml_esc(hdr)}</text>
        <text x="{x+26}" y="{y+86}" class="title" font-size="25" fill="{acc}">{_xml_esc(title)}</text>
        <text x="{x+26}" y="{y+120}" class="sans" font-size="17" font-weight="700" fill="#475569">{_xml_esc(sub)}</text>
        <line x1="{x+26}" y1="{y+136}" x2="{x+cw_top-22}" y2="{y+136}" stroke="{brd}" stroke-width="1.5"/>
        """)
        for li, ln in enumerate(lines):
            cls = "mono" if any(k in ln for k in ("/", "10:", "192.", "203.", "198.", "693", "30d", "777", "auth")) else "sans"
            fw = "700" if li == 0 else "400"
            col = "#0F172A" if li == 0 else "#334155"
            cards_svg.append(f'<text x="{x+26}" y="{y+172 + li*44}" class="{cls}" font-size="17.5" font-weight="{fw}" fill="{col}">{_xml_esc(ln)}</text>')
        if i < 3:
            ax1 = x + cw_top + 4
            ax2 = x + cw_top + gap_top - 6
            cards_svg.append(f'<line x1="{ax1}" y1="{y+240}" x2="{ax2}" y2="{y+240}" stroke="#1E3A8A" stroke-width="3.5" marker-end="url(#arr-navy)"/>')

    # Connector Fase 4 -> Fase 5
    cards_svg.append("""
    <path d="M 2180 490 L 2180 532 L 490 532 L 490 572" fill="none" stroke="#B45309" stroke-width="3.5" marker-end="url(#arr-amber)"/>
    <rect x="1150" y="514" width="380" height="34" rx="8" fill="#FFFFFF" stroke="#B45309" stroke-width="2"/>
    <text x="1340" y="537" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#B45309">Eskalasi Lanjutan (10:36:23 - 10:36:28 WIB)</text>
    """)

    # Bottom row: 3 cards centered
    cw_bot = 680
    gap_bot = 74
    start_x_bot = 138
    for i, (num, hdr, title, sub, acc, bg, brd, lines) in enumerate(phases_bot):
        x = start_x_bot + i * (cw_bot + gap_bot)
        y = 574
        ch = 418
        cards_svg.append(f"""
        <rect x="{x}" y="{y+34}" width="{cw_bot}" height="{ch}" rx="12" fill="{bg}" stroke="{brd}" stroke-width="2.2"/>
        <rect x="{x}" y="{y+34}" width="9" height="{ch}" rx="4" fill="{acc}"/>
        <rect x="{x+24}" y="{y}" width="{cw_bot-24}" height="46" rx="10" fill="{acc}"/>
        <circle cx="{x+24}" cy="{y+23}" r="23" fill="#0B132B" stroke="#FFFFFF" stroke-width="3"/>
        <text x="{x+24}" y="{y+30}" text-anchor="middle" class="mono" font-size="20" font-weight="700" fill="#FFFFFF">{_xml_esc(num)}</text>
        <text x="{x+64}" y="{y+30}" class="mono" font-size="18" font-weight="700" fill="#FFFFFF">{_xml_esc(hdr)}</text>
        <text x="{x+26}" y="{y+86}" class="title" font-size="25" fill="{acc}">{_xml_esc(title)}</text>
        <text x="{x+26}" y="{y+120}" class="sans" font-size="17" font-weight="700" fill="#475569">{_xml_esc(sub)}</text>
        <line x1="{x+26}" y1="{y+136}" x2="{x+cw_bot-22}" y2="{y+136}" stroke="{brd}" stroke-width="1.5"/>
        """)
        for li, ln in enumerate(lines):
            cls = "mono" if any(k in ln for k in ("/", "10:", "192.", "203.", "198.", "327", "525", "1144", "600", "755", "auth")) else "sans"
            fw = "700" if li == 0 else "400"
            col = "#0F172A" if li == 0 else "#334155"
            cards_svg.append(f'<text x="{x+26}" y="{y+172 + li*44}" class="{cls}" font-size="18" font-weight="{fw}" fill="{col}">{_xml_esc(ln)}</text>')
        if i < 2:
            ax1 = x + cw_bot + 6
            ax2 = x + cw_bot + gap_bot - 8
            cards_svg.append(f'<line x1="{ax1}" y1="{y+240}" x2="{ax2}" y2="{y+240}" stroke="#1E3A8A" stroke-width="3.5" marker-end="url(#arr-navy)"/>')

    # Bottom Summary Ribbon
    cards_svg.append("""
    <rect x="46" y="1054" width="2374" height="74" rx="12" fill="#0B132B" stroke="#1E3A8A" stroke-width="2"/>
    <rect x="46" y="1054" width="12" height="74" rx="4" fill="#0D9488"/>
    <text x="1233" y="1099" text-anchor="middle" class="mono" font-size="22" font-weight="700" fill="#22D3EE">
      TOTAL DURASI: 11 DETIK (10:36:17–10:36:28 WIB)  |  5 FAILED HASH  |  1 DIHAPUS  |  7 ARTEFAK BARU  |  1 ARSIP TRANSIEN DIEKSFILTRASI
    </text>
    """)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
    {_common_defs()}
    <rect width="{W}" height="{H}" fill="#F8FAFC"/>
    {''.join(cards_svg)}
    </svg>"""
    _render_svg_to_png(svg, out_path)


def build_diagram_3(out_path: Path) -> None:
    """Diagram 3: Triangulasi Pembuktian Anti-Forensik & Korelasi Multi-Log."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
    {_common_defs()}
    <rect width="{W}" height="{H}" fill="#F8FAFC"/>

    <!-- Top Flow Header Bar -->
    <rect x="40" y="16" width="760" height="44" rx="8" fill="#1E3A8A"/>
    <text x="420" y="45" text-anchor="middle" class="title" font-size="20" fill="#FFFFFF">BUKTI A : TIMESTOMPING (MACB)</text>

    <rect x="853" y="16" width="760" height="44" rx="8" fill="#B91C1C"/>
    <text x="1233" y="45" text-anchor="middle" class="title" font-size="20" fill="#FFFFFF">BUKTI B : PEMOTONGAN &amp; SPOOFING LOG</text>

    <rect x="1666" y="16" width="760" height="44" rx="8" fill="#0D9488"/>
    <text x="2046" y="45" text-anchor="middle" class="title" font-size="20" fill="#FFFFFF">BUKTI C : BERKAS TRANSIEN EKSFILTRASI</text>

    <!-- ================= COLUMN A ================= -->
    <rect x="40" y="76" width="760" height="1058" rx="14" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2"/>
    <!-- Step A1: Target & Technique -->
    <rect x="64" y="98" width="712" height="104" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.8"/>
    <text x="84" y="132" class="title" font-size="20" fill="#1E3A8A">1. Target &amp; Teknik Pelaku</text>
    <text x="84" y="164" class="mono" font-size="17" fill="#0F172A">Target: /var/www/html/.maint_note.txt</text>
    <text x="84" y="190" class="mono" font-size="16.5" fill="#334155">Teknik: touch -d "30 days ago" (ubah mtime user-space)</text>

    <line x1="420" y1="202" x2="420" y2="238" stroke="#1E3A8A" stroke-width="3" marker-end="url(#arr-navy)"/>

    <!-- Step A2: Comparison Boxes -->
    <rect x="64" y="244" width="344" height="122" rx="10" fill="#FFFBEB" stroke="#FCD34D" stroke-width="2"/>
    <text x="84" y="278" class="title" font-size="19" fill="#B45309">Modify (mtime) - PALSU</text>
    <text x="84" y="314" class="mono" font-size="19" font-weight="700" fill="#0F172A">2026-11-17 10:36:22</text>
    <text x="84" y="346" class="sans" font-size="17" fill="#475569">Dimundurkan -30 hari</text>

    <rect x="432" y="244" width="344" height="122" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
    <text x="452" y="278" class="title" font-size="19" fill="#1E3A8A">Change (ctime) - KERNEL</text>
    <text x="452" y="314" class="mono" font-size="19" font-weight="700" fill="#0F172A">2026-12-17 10:36:21</text>
    <text x="452" y="346" class="sans" font-size="17" fill="#475569">Waktu nyata perubahan inode</text>

    <line x1="420" y1="366" x2="420" y2="402" stroke="#1E3A8A" stroke-width="3" marker-end="url(#arr-navy)"/>

    <!-- Step A3: Terminal Proof -->
    <rect x="64" y="408" width="712" height="466" rx="10" fill="#0B132B"/>
    <rect x="64" y="408" width="712" height="44" rx="10" fill="#1E293B"/>
    <circle cx="92" cy="430" r="7" fill="#EF4444"/>
    <circle cx="116" cy="430" r="7" fill="#F59E0B"/>
    <circle cx="140" cy="430" r="7" fill="#22C55E"/>
    <text x="166" y="437" class="mono" font-size="17" font-weight="700" fill="#FFFFFF">stat &amp; audit_fs.jsonl (.maint_note.txt)</text>
    <text x="86" y="492" class="mono" font-size="17" fill="#94A3B8"># stat -c '%n | mode=%a | mtime=%y | ctime=%z'</text>
    <text x="86" y="532" class="mono" font-size="17.5" fill="#E2E8F0">mode=644  |  size=109 byte</text>
    <text x="86" y="572" class="mono" font-size="17.5" fill="#FCD34D">mtime=2026-11-17 10:36:22.001 +0700</text>
    <text x="86" y="612" class="mono" font-size="17.5" fill="#6EE7B7">ctime=2026-12-17 10:36:21.999 +0700</text>
    <text x="86" y="662" class="mono" font-size="17" fill="#94A3B8"># Jejak inotifywait (audit_fs.jsonl):</text>
    <text x="86" y="702" class="mono" font-size="17.5" fill="#E2E8F0">10:36:19  CREATE  (size=109)</text>
    <text x="86" y="742" class="mono" font-size="17.5" fill="#E2E8F0">10:36:19  MODIFY  (size=109)</text>
    <text x="86" y="782" class="mono" font-size="17.5" fill="#FCA5A5">10:36:21  ATTRIB  (touch ubah mtime!)</text>
    <text x="86" y="836" class="mono" font-size="17" fill="#22D3EE"># Delta mtime vs ctime = tepat 30 Hari</text>

    <line x1="420" y1="874" x2="420" y2="912" stroke="#1E3A8A" stroke-width="3" marker-end="url(#arr-navy)"/>

    <!-- Step A4: Conclusion -->
    <rect x="64" y="918" width="712" height="190" rx="10" fill="#EFF6FF" stroke="#1E3A8A" stroke-width="2.2"/>
    <text x="84" y="956" class="title" font-size="20" fill="#1E3A8A">KESIMPULAN FORENSIK A</text>
    <text x="84" y="996" class="sans" font-size="18" fill="#0F172A">User-space biasa tidak dapat memundurkan ctime</text>
    <text x="84" y="1028" class="sans" font-size="18" fill="#0F172A">kernel Linux. Selisih 30 hari &amp; event ATTRIB</text>
    <text x="84" y="1060" class="sans" font-size="18" fill="#0F172A">membuktikan manipulasi timestamp pasca-insiden.</text>

    <!-- ================= COLUMN B ================= -->
    <rect x="853" y="76" width="760" height="1058" rx="14" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2"/>
    <rect x="877" y="98" width="712" height="104" rx="10" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="1.8"/>
    <text x="897" y="132" class="title" font-size="20" fill="#B91C1C">1. Target &amp; Teknik Sabotase Log</text>
    <text x="897" y="164" class="mono" font-size="17" fill="#0F172A">Target: auth.log &amp; access.log</text>
    <text x="897" y="190" class="sans" font-size="16.5" fill="#334155">Teknik: Hapus baris websvc, probing 404 &amp; sisip spoof</text>

    <line x1="1233" y1="202" x2="1233" y2="238" stroke="#B91C1C" stroke-width="3" marker-end="url(#arr-red)"/>

    <rect x="877" y="244" width="344" height="122" rx="10" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
    <text x="897" y="278" class="title" font-size="19" fill="#B91C1C">auth.log Menyusut</text>
    <text x="897" y="314" class="mono" font-size="19" font-weight="700" fill="#0F172A">693 B -> 586 B</text>
    <text x="897" y="346" class="mono" font-size="16.5" fill="#B91C1C">-107 B pada 10:36:22 WIB</text>

    <rect x="1245" y="244" width="344" height="122" rx="10" fill="#FFFBEB" stroke="#FCD34D" stroke-width="2"/>
    <text x="1265" y="278" class="title" font-size="19" fill="#B45309">Anomali access.log</text>
    <text x="1265" y="314" class="mono" font-size="19" font-weight="700" fill="#0F172A">1144 -> 1031 -> 1122 B</text>
    <text x="1265" y="346" class="mono" font-size="16.5" fill="#B45309">-113 B (404) +91 B (spoof)</text>

    <line x1="1233" y1="366" x2="1233" y2="402" stroke="#B91C1C" stroke-width="3" marker-end="url(#arr-red)"/>

    <rect x="877" y="408" width="712" height="466" rx="10" fill="#0B132B"/>
    <rect x="877" y="408" width="712" height="44" rx="10" fill="#1E293B"/>
    <circle cx="905" cy="430" r="7" fill="#EF4444"/>
    <circle cx="929" cy="430" r="7" fill="#F59E0B"/>
    <circle cx="953" cy="430" r="7" fill="#22C55E"/>
    <text x="979" y="437" class="mono" font-size="17" font-weight="700" fill="#FFFFFF">audit_fs.jsonl + syslog + access.log</text>
    <text x="899" y="492" class="mono" font-size="17" fill="#94A3B8"># audit_fs.jsonl (delta ukuran berkas log):</text>
    <text x="899" y="530" class="mono" font-size="17.5" fill="#E2E8F0">10:36:18 auth.log   size=693</text>
    <text x="899" y="568" class="mono" font-size="17.5" fill="#FCA5A5">10:36:22 auth.log   size=586  (-107B)</text>
    <text x="899" y="606" class="mono" font-size="17.5" fill="#E2E8F0">10:36:23 access.log size=1144</text>
    <text x="899" y="644" class="mono" font-size="17.5" fill="#FCD34D">10:36:24 access.log size=1031 -> 1122</text>
    <text x="899" y="692" class="mono" font-size="17" fill="#94A3B8"># syslog &amp; sintaks spoof (kutip tunggal):</text>
    <text x="899" y="730" class="mono" font-size="17" fill="#FCA5A5">10:36:21 log-watchdog WARNING auth.log</text>
    <text x="899" y="768" class="mono" font-size="17" fill="#FCA5A5">10:36:23 log-watchdog WARNING access.log</text>
    <text x="899" y="806" class="mono" font-size="17" fill="#6EE7B7">10:36:18 New session 48 user websvc</text>
    <text x="899" y="844" class="mono" font-size="16.5" fill="#FCD34D">Spoof: 127.0.0.1 "GET /healthz (tanpa ""GET)</text>

    <line x1="1233" y1="874" x2="1233" y2="912" stroke="#B91C1C" stroke-width="3" marker-end="url(#arr-red)"/>

    <rect x="877" y="918" width="712" height="190" rx="10" fill="#FEF2F2" stroke="#B91C1C" stroke-width="2.2"/>
    <text x="897" y="956" class="title" font-size="20" fill="#B91C1C">KESIMPULAN FORENSIK B</text>
    <text x="897" y="996" class="sans" font-size="18" fill="#0F172A">Meski baris Accepted websvc dihapus, korelasi</text>
    <text x="897" y="1028" class="sans" font-size="18" fill="#0F172A">audit_fs, log-watchdog, systemd-logind &amp; beda</text>
    <text x="897" y="1060" class="sans" font-size="18" fill="#0F172A">sintaks kutip membongkar manipulasi log.</text>

    <!-- ================= COLUMN C ================= -->
    <rect x="1666" y="76" width="760" height="1058" rx="14" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2"/>
    <rect x="1690" y="98" width="712" height="104" rx="10" fill="#F0FDFA" stroke="#5EEAD4" stroke-width="1.8"/>
    <text x="1710" y="132" class="title" font-size="20" fill="#0D9488">1. Target &amp; Teknik Staging Cepat</text>
    <text x="1710" y="164" class="mono" font-size="17" fill="#0F172A">Target: /var/www/html/assets/.backup_bundle.tar.gz</text>
    <text x="1710" y="190" class="sans" font-size="16.5" fill="#334155">Teknik: Kemas tar di web root, unduh curl, langsung hapus</text>

    <line x1="2046" y1="202" x2="2046" y2="238" stroke="#0D9488" stroke-width="3" marker-end="url(#arr-teal)"/>

    <rect x="1690" y="244" width="344" height="122" rx="10" fill="#FFFBEB" stroke="#FCD34D" stroke-width="2"/>
    <text x="1710" y="278" class="title" font-size="19" fill="#B45309">Status di Disk / Diff</text>
    <text x="1710" y="314" class="mono" font-size="19" font-weight="700" fill="#B91C1C">TIDAK DITEMUKAN</text>
    <text x="1710" y="346" class="mono" font-size="16.5" fill="#475569">Dihapus pada 10:36:28 WIB</text>

    <rect x="2058" y="244" width="344" height="122" rx="10" fill="#F0FDFA" stroke="#5EEAD4" stroke-width="2"/>
    <text x="2078" y="278" class="title" font-size="19" fill="#0D9488">Siklus Hidup 1 Detik</text>
    <text x="2078" y="314" class="mono" font-size="18.5" font-weight="700" fill="#0F172A">CREATE -> GET -> DEL</text>
    <text x="2078" y="346" class="mono" font-size="16.5" fill="#0D9488">525 B | 10:36:27–28 WIB</text>

    <line x1="2046" y1="366" x2="2046" y2="402" stroke="#0D9488" stroke-width="3" marker-end="url(#arr-teal)"/>

    <rect x="1690" y="408" width="712" height="466" rx="10" fill="#0B132B"/>
    <rect x="1690" y="408" width="712" height="44" rx="10" fill="#1E293B"/>
    <circle cx="1718" cy="430" r="7" fill="#EF4444"/>
    <circle cx="1742" cy="430" r="7" fill="#F59E0B"/>
    <circle cx="1766" cy="430" r="7" fill="#22C55E"/>
    <text x="1792" y="437" class="mono" font-size="17" font-weight="700" fill="#FFFFFF">audit_fs.jsonl + access.log + syslog</text>
    <text x="1712" y="492" class="mono" font-size="17" fill="#94A3B8"># 1. audit_fs.jsonl (inotify real-time):</text>
    <text x="1712" y="530" class="mono" font-size="17.5" fill="#E2E8F0">10:36:27 CREATE .backup_bundle.tar.gz</text>
    <text x="1712" y="568" class="mono" font-size="17.5" fill="#6EE7B7">10:36:27 MODIFY size=525 mode=644</text>
    <text x="1712" y="606" class="mono" font-size="17.5" fill="#FCA5A5">10:36:28 DELETE size=0</text>
    <text x="1712" y="654" class="mono" font-size="17" fill="#94A3B8"># 2. access.log (unduh eksternal HTTP 200):</text>
    <text x="1712" y="692" class="mono" font-size="17.5" fill="#FCD34D">10:36:27 198.51.100.77</text>
    <text x="1712" y="730" class="mono" font-size="17" fill="#E2E8F0">GET /assets/.backup_bundle.tar.gz 200</text>
    <text x="1712" y="768" class="mono" font-size="17" fill="#FCD34D">User-Agent: curl/8.5.0</text>
    <text x="1712" y="812" class="mono" font-size="17" fill="#94A3B8"># 3. syslog (deteksi egress):</text>
    <text x="1712" y="848" class="mono" font-size="17" fill="#FCA5A5">10:36:26 net-monitor[901] WARNING exfil</text>

    <line x1="2046" y1="874" x2="2046" y2="912" stroke="#0D9488" stroke-width="3" marker-end="url(#arr-teal)"/>

    <rect x="1690" y="918" width="712" height="190" rx="10" fill="#F0FDFA" stroke="#0D9488" stroke-width="2.2"/>
    <text x="1710" y="956" class="title" font-size="20" fill="#0D9488">KESIMPULAN FORENSIK C</text>
    <text x="1710" y="996" class="sans" font-size="18" fill="#0F172A">Audit real-time (inotify) menangkap berkas</text>
    <text x="1710" y="1028" class="sans" font-size="18" fill="#0F172A">transien yang lolos dari docker diff, dan</text>
    <text x="1710" y="1060" class="sans" font-size="18" fill="#0F172A">mengikatnya ke IP eksternal 198.51.100.77.</text>
    </svg>"""
    _render_svg_to_png(svg, out_path)


def build_all_diagrams() -> None:
    build_diagram_1(DIAGRAMS_DIR / "01_arsitektur_forensik.png")
    build_diagram_2(DIAGRAMS_DIR / "02_kronologi_serangan_7_fase.png")
    build_diagram_3(DIAGRAMS_DIR / "03_korelasi_log_dan_evasion.png")
    print(f"[OK] 3 diagram DFIR dirender ke: {DIAGRAMS_DIR}")


if __name__ == "__main__":
    build_all_diagrams()
