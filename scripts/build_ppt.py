#!/usr/bin/env python3
"""Generator presentasi lengkap 32 slide DFIR UAS (.pptx).

Menggunakan palet konsisten Clean Light (#F8FAFC) + Navy (#1E3A8A) + Teal (#0D9488)
dengan sampul Dark Cybersecurity (#0B132B + Cyan #22D3EE), master slide seragam,
ikon vektor geometris konsisten, tipografi monospaced untuk hash/timestamp/command/log,
serta landasan teori DFIR terintegrasi.
"""

import re
import sys
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_diagrams import build_all_diagrams  # noqa: E402

ROOT_DIR = SCRIPT_DIR.parent
PPT_OUT = ROOT_DIR / "Langkah_Simulasi_Forensik.pptx"
DIAGRAMS_DIR = ROOT_DIR / "diagrams"

FONT_SANS = "DejaVu Sans"
FONT_MONO = "DejaVu Sans Mono"

# Palet warna konsisten DFIR UAS
DARK_BG = RGBColor(11, 19, 43)         # #0B132B (Cover / Terminal / Dark Panel)
NAVY = RGBColor(30, 58, 138)           # #1E3A8A (Primary Header / Table Header)
NAVY_DEEP = RGBColor(15, 23, 42)       # #0F172A (Dark Text / Header Contrast)
TEAL = RGBColor(13, 148, 136)          # #0D9488 (Secondary Accent / DFIR / Verified)
LIGHT_TEAL = RGBColor(240, 253, 250)   # #F0FDFA
CYAN = RGBColor(34, 211, 238)          # #22D3EE (Cybersecurity Dark Accent)
SKY = RGBColor(147, 197, 253)          # #93C5FD
CANVAS = RGBColor(248, 250, 252)       # #F8FAFC (Clean Light Master Canvas)
LIGHT_NAVY = RGBColor(239, 246, 255)   # #EFF6FF
RED = RGBColor(185, 28, 28)            # #B91C1C (Critical / Tampered / FAILED)
LIGHT_RED = RGBColor(254, 242, 242)    # #FEF2F2
AMBER = RGBColor(180, 83, 9)           # #B45309 (Warning / Evasion / Anomaly)
LIGHT_AMBER = RGBColor(255, 251, 235)  # #FFFBEB
GREEN = RGBColor(21, 128, 61)          # #15803D (OK Output)
BORDER = RGBColor(203, 213, 225)       # #CBD5E1
SHADOW_CLR = RGBColor(226, 232, 240)   # #E2E8F0
TEXT_DARK = RGBColor(15, 23, 42)       # #0F172A
TEXT_BODY = RGBColor(51, 65, 85)       # #334155
TEXT_MUTED = RGBColor(100, 116, 139)   # #64748B
TERM_BAR = RGBColor(30, 41, 59)        # #1E293B
TERM_BG = RGBColor(11, 19, 43)         # #0B132B
TERM_FG = RGBColor(226, 232, 240)      # #E2E8F0
TERM_CMD = RGBColor(103, 232, 249)     # #67E8F9
TERM_ERR = RGBColor(252, 165, 165)     # #FCA5A5
TERM_OK = RGBColor(110, 231, 183)      # #6EE7B7
TERM_WARN = RGBColor(252, 211, 77)     # #FCD34D
TERM_MUTED = RGBColor(148, 163, 184)   # #94A3B8
WHITE = RGBColor(255, 255, 255)

# Pola token teknis yang otomatis dirender menggunakan FONT_MONO
_TECH_PATTERN = re.compile(
    r"("
    r"https?://[^\s,);]+"
    r"|\./[A-Za-z0-9._/\-\*]+"
    r"|/(?:var|etc|home|tmp|usr|bin|dev|opt)[A-Za-z0-9._/\-\*]*"
    r"|\b\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:\s*[+-]\d{4})?)?\b"
    r"|\b\d{2}:\d{2}:\d{2}(?:[-–]\d{2})?\b"
    r"|\b(?:\d{1,3}\.){3}\d{1,3}\b"
    r"|\b[0-9a-f]{8}(?:[0-9a-f]{56}|\.\.\.)\b"
    r"|\b(?:sha256sum(?:\s+-c)?|docker\s+(?:diff|cp|exec|ps|compose)|stat(?:\s+-c)?|jq|grep|cat|chmod\s+\d+|touch\s+-d|sed\s+-i|sudo\s+cp|curl(?:/[0-9.]+)?|python-requests(?:/[0-9.]+)?|kube-probe(?:/[0-9.]+)?|inotifywait|sshd\[\d+\]|log-watchdog\[\d+\]|insider-audit\[\d+\]|net-monitor\[\d+\]|app-monitor\[\d+\]|systemd-logind(?:\[\d+\])?|cron\[\d+\])\b"
    r"|\b(?:auth\.log|access\.log|audit_fs\.jsonl|syslog|docker_diff\.txt|evidence_custody\.sha256|hashes\.sha256|metadata\.txt|forensik-server|server_app\.py|Laporan_Hasil_Temuan\.(?:docx|pdf))\b"
    r"|(?:^|\s)\.[a-zA-Z_][A-Za-z0-9._\-]*(?:/\*)?"
    r"|\b(?:index\.html|about\.html|app\.js|server\.conf|accounts\.conf|notes\.txt|authorized_keys|websvc|sysadmin)\b"
    r"|\b(?:allow_remote_debug=(?:true|false)|log_level=(?:DEBUG|INFO)|HISTCONTROL=ignoreboth|pkg_cfg|mode=\d+|atime|mtime|ctime|uid=0|pts/\d+|T\d{4}(?:\.\d{3})?|SHA-256|WORM|MACB)\b"
    r")"
)


def _no_shadow(shape) -> None:
    shape.shadow.inherit = False


def _set_margins(tf, left=0.08, right=0.08, top=0.05, bottom=0.05) -> None:
    tf.margin_left = Inches(left)
    tf.margin_right = Inches(right)
    tf.margin_top = Inches(top)
    tf.margin_bottom = Inches(bottom)


def set_canvas_bg(slide, color=CANVAS) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    _no_shadow(bg)


def add_rich_runs(
    paragraph,
    text: str,
    size_pt: float,
    base_color: RGBColor,
    base_bold: bool = False,
    mono_color: RGBColor | None = None,
) -> None:
    """Render teks campuran dengan otomatis memakai DejaVu Sans Mono untuk token teknis."""
    pos = 0
    for m in _TECH_PATTERN.finditer(text):
        start, end = m.span()
        if start > pos:
            r_txt = paragraph.add_run()
            r_txt.text = text[pos:start]
            r_txt.font.name = FONT_SANS
            r_txt.font.size = Pt(size_pt)
            r_txt.font.bold = base_bold
            r_txt.font.color.rgb = base_color
        tok = m.group(0)
        # Pertahankan spasi awal jika ikut tertangkap oleh pola dotfile
        if tok.startswith(" "):
            r_sp = paragraph.add_run()
            r_sp.text = " "
            r_sp.font.name = FONT_SANS
            r_sp.font.size = Pt(size_pt)
            r_sp.font.color.rgb = base_color
            tok = tok[1:]
        r_m = paragraph.add_run()
        r_m.text = tok
        r_m.font.name = FONT_MONO
        r_m.font.size = Pt(max(size_pt - 0.5, 7.5))
        r_m.font.bold = base_bold
        r_m.font.color.rgb = mono_color or base_color
        pos = end
    if pos < len(text):
        r_end = paragraph.add_run()
        r_end.text = text[pos:]
        r_end.font.name = FONT_SANS
        r_end.font.size = Pt(size_pt)
        r_end.font.bold = base_bold
        r_end.font.color.rgb = base_color


def draw_vector_icon(slide, left: float, top: float, size: float, kind: str, bg_color: RGBColor, fg_color: RGBColor) -> None:
    """Gambar ikon vektor geometris DFIR yang seragam di seluruh slide."""
    tile = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(size), Inches(size))
    tile.adjustments[0] = 0.22
    tile.fill.solid()
    tile.fill.fore_color.rgb = bg_color
    tile.line.color.rgb = fg_color
    tile.line.width = Pt(1.0)
    _no_shadow(tile)

    cx = left + size * 0.22
    cy = top + size * 0.22
    inner = size * 0.56

    if kind == "shield":
        shp = slide.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(cx), Inches(cy), Inches(inner), Inches(inner))
        shp.fill.solid()
        shp.fill.fore_color.rgb = fg_color
        shp.line.fill.background()
        _no_shadow(shp)
    elif kind == "alert":
        shp = slide.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(cx), Inches(cy), Inches(inner), Inches(inner))
        shp.fill.solid()
        shp.fill.fore_color.rgb = fg_color
        shp.line.fill.background()
        _no_shadow(shp)
    elif kind == "doc":
        shp = slide.shapes.add_shape(MSO_SHAPE.FLOWCHART_DOCUMENT, Inches(cx + 0.02), Inches(cy), Inches(inner - 0.04), Inches(inner))
        shp.fill.solid()
        shp.fill.fore_color.rgb = fg_color
        shp.line.fill.background()
        _no_shadow(shp)
    elif kind == "term":
        for idx, w_ratio in enumerate((0.95, 0.70, 0.85)):
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(cx),
                Inches(cy + idx * (inner * 0.34)),
                Inches(inner * w_ratio),
                Inches(inner * 0.20),
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = fg_color
            bar.line.fill.background()
            _no_shadow(bar)
    elif kind == "clock":
        ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy), Inches(inner), Inches(inner))
        ring.fill.background()
        ring.line.color.rgb = fg_color
        ring.line.width = Pt(1.8)
        _no_shadow(ring)
        hand = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx + inner * 0.45), Inches(cy + inner * 0.22), Inches(inner * 0.14), Inches(inner * 0.34))
        hand.fill.solid()
        hand.fill.fore_color.rgb = fg_color
        hand.line.fill.background()
        _no_shadow(hand)
    elif kind == "check":
        shp = slide.shapes.add_shape(MSO_SHAPE.OCTAGON, Inches(cx), Inches(cy), Inches(inner), Inches(inner))
        shp.fill.solid()
        shp.fill.fore_color.rgb = fg_color
        shp.line.fill.background()
        _no_shadow(shp)
    else:  # "flow" / chevron
        shp = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(cx), Inches(cy + inner * 0.12), Inches(inner), Inches(inner * 0.76))
        shp.fill.solid()
        shp.fill.fore_color.rgb = fg_color
        shp.line.fill.background()
        _no_shadow(shp)


def add_header(slide, title: str, badge: str, badge_color: RGBColor = TEAL, icon_kind: str = "shield") -> None:
    """Master header seragam: kanvas #F8FAFC, bar Navy #1E3A8A, garis aksen Teal #0D9488."""
    set_canvas_bg(slide, CANVAS)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.88))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    _no_shadow(bar)

    accent_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.88), Inches(13.333), Inches(0.045))
    accent_line.fill.solid()
    accent_line.fill.fore_color.rgb = TEAL
    accent_line.line.fill.background()
    _no_shadow(accent_line)

    draw_vector_icon(slide, 0.48, 0.22, 0.44, icon_kind, DARK_BG, CYAN)

    badge_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.02), Inches(0.24), Inches(1.38), Inches(0.40))
    badge_box.adjustments[0] = 0.18
    badge_box.fill.solid()
    badge_box.fill.fore_color.rgb = badge_color
    badge_box.line.fill.background()
    _no_shadow(badge_box)
    tf_b = badge_box.text_frame
    _set_margins(tf_b, 0.04, 0.04, 0.02, 0.02)
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_b.word_wrap = False
    p_b = tf_b.paragraphs[0]
    p_b.alignment = PP_ALIGN.CENTER
    r_b = p_b.add_run()
    r_b.text = badge
    r_b.font.name = FONT_MONO
    r_b.font.bold = True
    r_b.font.size = Pt(10.0)
    r_b.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(Inches(2.52), Inches(0.13), Inches(8.38), Inches(0.62))
    tf = tb.text_frame
    _set_margins(tf, 0.02, 0.02, 0.02, 0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = True
    p = tf.paragraphs[0]
    add_rich_runs(p, title, 18.0, WHITE, base_bold=True, mono_color=CYAN)

    case_pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.02), Inches(0.25), Inches(1.83), Inches(0.38))
    case_pill.adjustments[0] = 0.18
    case_pill.fill.solid()
    case_pill.fill.fore_color.rgb = DARK_BG
    case_pill.line.color.rgb = TEAL
    case_pill.line.width = Pt(0.8)
    _no_shadow(case_pill)
    tf_c = case_pill.text_frame
    _set_margins(tf_c, 0.02, 0.02, 0, 0)
    tf_c.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_c.word_wrap = False
    p_c = tf_c.paragraphs[0]
    p_c.alignment = PP_ALIGN.CENTER
    r_c = p_c.add_run()
    r_c.text = "#INC-2026-1217-01"
    r_c.font.name = FONT_MONO
    r_c.font.bold = True
    r_c.font.size = Pt(9.0)
    r_c.font.color.rgb = CYAN


def add_footer(slide, page_num: int, total: int) -> None:
    """Master footer seragam pada seluruh slide konten & diagram."""
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.48), Inches(7.04), Inches(12.373), Inches(0.012))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()
    _no_shadow(line)

    tb_l = slide.shapes.add_textbox(Inches(0.48), Inches(7.08), Inches(9.2), Inches(0.30))
    _set_margins(tb_l.text_frame, 0, 0, 0, 0)
    p_l = tb_l.text_frame.paragraphs[0]
    add_rich_runs(
        p_l,
        "Tim Teknis DFIR UAS  •  Kasus #INC-2026-1217-01  •  Target: forensik-server",
        9.0,
        TEXT_MUTED,
        mono_color=NAVY,
    )

    tb_r = slide.shapes.add_textbox(Inches(9.8), Inches(7.08), Inches(3.053), Inches(0.30))
    _set_margins(tb_r.text_frame, 0, 0, 0, 0)
    p_r = tb_r.text_frame.paragraphs[0]
    p_r.alignment = PP_ALIGN.RIGHT
    r_r = p_r.add_run()
    r_r.text = f"Slide {page_num:02d} / {total:02d}"
    r_r.font.name = FONT_MONO
    r_r.font.bold = True
    r_r.font.size = Pt(9.5)
    r_r.font.color.rgb = NAVY


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    bullets: list[str],
    fill_rgb: RGBColor = WHITE,
    accent_rgb: RGBColor = TEAL,
    font_pt: float = 11.2,
    space_after_pt: float = 5.0,
    icon_kind: str = "doc",
) -> None:
    """Kartu terstruktur dengan ikon vektor konsisten, garis aksen kiri, dan rich monospace."""
    shadow = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.03), Inches(top + 0.03), Inches(width), Inches(height))
    shadow.fill.solid()
    shadow.fill.fore_color.rgb = SHADOW_CLR
    shadow.line.fill.background()
    _no_shadow(shadow)

    card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = fill_rgb
    card.line.color.rgb = BORDER
    card.line.width = Pt(1.0)
    _no_shadow(card)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.075), Inches(height))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_rgb
    stripe.line.fill.background()
    _no_shadow(stripe)

    draw_vector_icon(slide, left + 0.16, top + 0.11, 0.28, icon_kind, fill_rgb, accent_rgb)

    h_tb = slide.shapes.add_textbox(Inches(left + 0.50), Inches(top + 0.09), Inches(width - 0.62), Inches(0.34))
    h_tf = h_tb.text_frame
    _set_margins(h_tf, 0.02, 0.02, 0, 0)
    h_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    h_tf.word_wrap = True
    p0 = h_tf.paragraphs[0]
    add_rich_runs(p0, heading, 13.0, accent_rgb, base_bold=True, mono_color=accent_rgb)

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.44), Inches(width - 0.28), Inches(height - 0.50))
    tf = tb.text_frame
    _set_margins(tf, 0.04, 0.04, 0.02, 0.02)
    tf.word_wrap = True

    for idx, item in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        if ":" in item and not item.startswith(("http", "/")):
            prefix, rest = item.split(":", 1)
            r_pre = p.add_run()
            r_pre.text = f"▸ {prefix}:"
            r_pre.font.name = FONT_SANS
            r_pre.font.bold = True
            r_pre.font.size = Pt(font_pt)
            r_pre.font.color.rgb = TEXT_DARK
            add_rich_runs(p, rest, font_pt, TEXT_BODY, mono_color=NAVY)
        else:
            r_bul = p.add_run()
            r_bul.text = "▸ "
            r_bul.font.name = FONT_SANS
            r_bul.font.bold = True
            r_bul.font.size = Pt(font_pt)
            r_bul.font.color.rgb = accent_rgb
            add_rich_runs(p, item, font_pt, TEXT_BODY, mono_color=NAVY)


def _line_color(line: str):
    stripped = line.strip()
    if stripped.startswith("#"):
        return TERM_MUTED, True
    if any(k in line for k in ("FAILED", "WARNING", "NOT match", "DELETE")):
        return TERM_ERR, False
    if stripped.endswith(": OK") or ": OK" in line:
        return TERM_OK, False
    if any(k in line for k in ("NOTICE", "kube-probe", "198.51.100.77", "203.0.113.45", "192.168.10.88", "allow_remote_debug=true", "mode=777")):
        return TERM_WARN, False
    if stripped.startswith(("docker ", "mkdir ", "find ", "sha256sum ", "jq ", "grep ", "cat ", "stat ", "tail ", "ls ", "rm ", "curl ")):
        return TERM_CMD, False
    return TERM_FG, False


def add_code_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    lines: list[str],
    font_pt: float = 9.4,
    space_after_pt: float = 2.0,
) -> None:
    """Jendela terminal konsisten (#0B132B) dengan font DejaVu Sans Mono."""
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = TERM_BG
    box.line.color.rgb = NAVY
    box.line.width = Pt(1.2)
    _no_shadow(box)

    header_h = 0.34
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(header_h))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TERM_BAR
    bar.line.fill.background()
    _no_shadow(bar)

    for idx, dot_rgb in enumerate((RGBColor(239, 68, 68), RGBColor(245, 158, 11), RGBColor(34, 197, 94))):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left + 0.14 + idx * 0.19), Inches(top + 0.115), Inches(0.11), Inches(0.11))
        dot.fill.solid()
        dot.fill.fore_color.rgb = dot_rgb
        dot.line.fill.background()
        _no_shadow(dot)

    t_tb = slide.shapes.add_textbox(Inches(left + 0.76), Inches(top + 0.02), Inches(width - 0.86), Inches(header_h - 0.04))
    t_tf = t_tb.text_frame
    _set_margins(t_tf, 0.02, 0.02, 0, 0)
    t_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    t_tf.word_wrap = False
    p_t = t_tf.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title
    r_t.font.name = FONT_MONO
    r_t.font.bold = True
    r_t.font.size = Pt(9.5)
    r_t.font.color.rgb = CYAN

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + header_h + 0.06), Inches(width - 0.24), Inches(height - header_h - 0.12))
    tf = tb.text_frame
    _set_margins(tf, 0.04, 0.04, 0.02, 0.02)
    tf.word_wrap = True

    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        color, is_italic = _line_color(line)
        r = p.add_run()
        r.text = line
        r.font.name = FONT_MONO
        r.font.size = Pt(font_pt)
        r.font.italic = is_italic
        r.font.color.rgb = color


def add_styled_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths_in: list[float] | None = None,
    font_pt: float = 9.0,
    mono_cols: set[int] | None = None,
) -> None:
    """Tabel berwibawa dengan header Navy, baris selang-seling, dan kolom monospace."""
    mono = mono_cols or set()
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = table_shape.table

    if col_widths_in:
        for idx, cw in enumerate(col_widths_in):
            tbl.columns[idx].width = Inches(cw)

    header_h = Inches(0.42)
    body_h = Inches((height - 0.42) / len(rows))
    tbl.rows[0].height = header_h

    for col_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, col_idx)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_SANS
        r.font.bold = True
        r.font.size = Pt(font_pt + 0.5)
        r.font.color.rgb = WHITE

    for r_idx, r_data in enumerate(rows, start=1):
        tbl.rows[r_idx].height = body_h
        for c_idx, val in enumerate(r_data):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else CANVAS
            p = cell.text_frame.paragraphs[0]

            is_alert = any(tok in val for tok in ("FAILED", "HILANG", "DIHAPUS", "Initial Access", "Defense Evasion", "Kritis", "Tinggi"))
            is_ok = "Baseline" in val or "(OK)" in val

            if c_idx in mono:
                r = p.add_run()
                r.text = val
                r.font.name = FONT_MONO
                r.font.size = Pt(max(font_pt - 0.5, 7.8))
                if is_alert:
                    r.font.bold = True
                    r.font.color.rgb = RED
                elif is_ok:
                    r.font.bold = True
                    r.font.color.rgb = TEAL
                elif c_idx == 0:
                    r.font.bold = True
                    r.font.color.rgb = NAVY
                else:
                    r.font.color.rgb = TEXT_DARK
            else:
                if is_alert:
                    add_rich_runs(p, val, font_pt, RED, base_bold=True, mono_color=RED)
                elif is_ok:
                    add_rich_runs(p, val, font_pt, TEAL, base_bold=True, mono_color=TEAL)
                elif c_idx == 0:
                    add_rich_runs(p, val, font_pt, NAVY, base_bold=True, mono_color=NAVY)
                elif c_idx == len(r_data) - 1 or val in ("A", "C", "D", "Transient"):
                    add_rich_runs(p, val, font_pt, NAVY, base_bold=(val in ("A", "C", "D", "Transient")), mono_color=NAVY)
                else:
                    add_rich_runs(p, val, font_pt, TEXT_BODY, mono_color=NAVY)


def add_diagram_slide(
    prs: Presentation,
    blank_layout,
    img_name: str,
    title: str,
    badge: str,
    badge_color: RGBColor,
    icon_kind: str,
    page_num: int,
    total: int,
) -> None:
    """Render slide diagram menggunakan master header & footer yang 100% seragam."""
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, title, badge, badge_color=badge_color, icon_kind=icon_kind)

    img_path = DIAGRAMS_DIR / img_name
    if img_path.exists():
        frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.48), Inches(1.06), Inches(12.373), Inches(5.84))
        frame.fill.solid()
        frame.fill.fore_color.rgb = CANVAS
        frame.line.color.rgb = BORDER
        frame.line.width = Pt(1.0)
        _no_shadow(frame)
        slide.shapes.add_picture(str(img_path), Inches(0.50), Inches(1.08), width=Inches(12.333), height=Inches(5.80))

    add_footer(slide, page_num, total)


def build_presentation(output_path: Path) -> None:
    build_all_diagrams()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    total = 32

    # =========================================================================
    # SLIDE 1: Cover Executive DFIR (Dark Cybersecurity #0B132B + Cyan #22D3EE)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_canvas_bg(s1, DARK_BG)

    deco1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.85), Inches(0), Inches(3.483), Inches(7.5))
    deco1.fill.solid()
    deco1.fill.fore_color.rgb = NAVY_DEEP
    deco1.line.fill.background()
    _no_shadow(deco1)

    deco2 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.85), Inches(0), Inches(0.06), Inches(7.5))
    deco2.fill.solid()
    deco2.fill.fore_color.rgb = TEAL
    deco2.line.fill.background()
    _no_shadow(deco2)

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.25), Inches(0.11), Inches(3.85))
    accent.fill.solid()
    accent.fill.fore_color.rgb = CYAN
    accent.line.fill.background()
    _no_shadow(accent)

    draw_vector_icon(s1, 1.10, 1.25, 0.44, "shield", NAVY, CYAN)

    pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.66), Inches(1.26), Inches(5.15), Inches(0.42))
    pill.adjustments[0] = 0.2
    pill.fill.solid()
    pill.fill.fore_color.rgb = NAVY
    pill.line.color.rgb = TEAL
    pill.line.width = Pt(1.0)
    _no_shadow(pill)
    tf_p = pill.text_frame
    _set_margins(tf_p, 0.08, 0.08, 0.02, 0.02)
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_p.word_wrap = False
    p_p = tf_p.paragraphs[0]
    p_p.alignment = PP_ALIGN.CENTER
    r_p = p_p.add_run()
    r_p.text = "DIGITAL FORENSICS & INCIDENT RESPONSE (DFIR)"
    r_p.font.name = FONT_MONO
    r_p.font.bold = True
    r_p.font.size = Pt(10.5)
    r_p.font.color.rgb = CYAN

    tb = s1.shapes.add_textbox(Inches(1.10), Inches(1.88), Inches(8.40), Inches(3.25))
    tf = tb.text_frame
    _set_margins(tf, 0.02, 0.02, 0.02, 0.02)
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.space_after = Pt(12)
    r1 = p1.add_run()
    r1.text = "INVESTIGASI FORENSIK DIGITAL & RESPONS INSIDEN PASCA-KOMPROMI"
    r1.font.name = FONT_SANS
    r1.font.bold = True
    r1.font.size = Pt(29)
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_after = Pt(10)
    r2 = p2.add_run()
    r2.text = "Korelasi Multi-Log, Integritas Filesystem, Analisis MACB & Rekonstruksi 7 Fase"
    r2.font.name = FONT_SANS
    r2.font.size = Pt(17.5)
    r2.font.color.rgb = SKY

    p3 = tf.add_paragraph()
    r3 = p3.add_run()
    r3.text = "Standar Acuan: NIST SP 800-86  •  ISO/IEC 27037  •  RFC 3227  •  MITRE ATT&CK"
    r3.font.name = FONT_MONO
    r3.font.size = Pt(10.5)
    r3.font.color.rgb = TERM_OK

    meta_items = [
        ("NOMOR KASUS", "#INC-2026-1217-01"),
        ("HOST TARGET", "forensik-server"),
        ("WAKTU AKUISISI", "2026-12-17 10:36 WIB"),
        ("CAKUPAN DECK", "32 SLIDE TEKNIS"),
    ]
    for idx, (lbl, val) in enumerate(meta_items):
        mx = 1.10 + idx * 2.12
        mbox = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(mx), Inches(5.72), Inches(2.00), Inches(0.96))
        mbox.fill.solid()
        mbox.fill.fore_color.rgb = NAVY_DEEP
        mbox.line.color.rgb = TEAL
        mbox.line.width = Pt(1.0)
        _no_shadow(mbox)
        mtf = mbox.text_frame
        _set_margins(mtf, 0.04, 0.04, 0.04, 0.04)
        mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
        mtf.word_wrap = False
        mp1 = mtf.paragraphs[0]
        mp1.alignment = PP_ALIGN.CENTER
        mp1.space_after = Pt(4)
        mr1 = mp1.add_run()
        mr1.text = lbl
        mr1.font.name = FONT_SANS
        mr1.font.bold = True
        mr1.font.size = Pt(8.5)
        mr1.font.color.rgb = CYAN
        mp2 = mtf.add_paragraph()
        mp2.alignment = PP_ALIGN.CENTER
        mr2 = mp2.add_run()
        mr2.text = val
        mr2.font.name = FONT_MONO
        mr2.font.bold = True
        mr2.font.size = Pt(10.0)
        mr2.font.color.rgb = WHITE

    rpanel = s1.shapes.add_textbox(Inches(10.16), Inches(1.25), Inches(2.92), Inches(5.6))
    rtf = rpanel.text_frame
    _set_margins(rtf, 0.04, 0.04, 0.02, 0.02)
    rtf.word_wrap = True
    rp0 = rtf.paragraphs[0]
    rp0.space_after = Pt(14)
    rr0 = rp0.add_run()
    rr0.text = "RINGKASAN METRIK TEMUAN"
    rr0.font.name = FONT_MONO
    rr0.font.bold = True
    rr0.font.size = Pt(11.5)
    rr0.font.color.rgb = CYAN

    for metric, desc in (
        ("4 Sumber Log (11,5 KB)", "auth.log, access.log, audit_fs.jsonl (68 event), syslog"),
        ("5 Berkas FAILED", "Hash SHA-256 menyimpang dari baseline produksi"),
        ("1 Berkas Dihapus", "/var/www/html/about.html (DELETE 10:36:21)"),
        ("7 Artefak Baru", ".maint_note.txt, .ssh/authorized_keys, .cron_sync_job, dll."),
        ("5 Teknik Evasion", "Timestomping -30d, log truncation, spoofing, sed swap, HISTCONTROL"),
    ):
        rp_m = rtf.add_paragraph()
        rp_m.space_after = Pt(2)
        rm = rp_m.add_run()
        rm.text = metric
        rm.font.name = FONT_SANS
        rm.font.bold = True
        rm.font.size = Pt(13.0)
        rm.font.color.rgb = WHITE

        rp_d = rtf.add_paragraph()
        rp_d.space_after = Pt(13)
        add_rich_runs(rp_d, desc, 9.8, TERM_MUTED, mono_color=TERM_OK)

    # =========================================================================
    # SLIDE 2: Ringkasan Eksekutif & Ruang Lingkup Investigasi
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Ringkasan Eksekutif & Ruang Lingkup Investigasi", "RINGKASAN", badge_color=TEAL, icon_kind="doc")
    add_card(
        s2, 0.48, 1.18, 6.02, 5.64,
        "Latar Belakang & Dampak Insiden",
        [
            "Pemicu Investigasi: Perubahan tampilan halaman utama portal (/var/www/html/index.html) disertai peringatan anomali pada syslog.",
            "Jendela Waktu Insiden: Seluruh kompromi berlangsung pada 2026-12-17 pukul 10:36:17 s.d. 10:36:28 WIB (durasi inti 11 detik).",
            "Vektor Masuk Awal: Akun layanan websvc diakses via SSH dari IP eksternal 203.0.113.45 (session 48) setelah brute-force gagal.",
            "Eskalasi & Eksfiltrasi: Injeksi telemetry JS ke 198.51.100.77, penyalahgunaan sysadmin (192.168.10.88), persistensi & unduh arsip.",
            "Penghindaran Deteksi: Timestomping -30 hari, pemotongan auth.log (-107 B), manipulasi access.log (-113 B / +91 B), dan hapus arsip.",
        ],
        fill_rgb=WHITE,
        accent_rgb=RED,
        font_pt=11.4,
        space_after_pt=7.5,
        icon_kind="alert",
    )
    add_card(
        s2, 6.83, 1.18, 6.02, 5.64,
        "Metodologi & Standar Penanganan Bukti",
        [
            "Tahap 1 (Triage & Baseline): Verifikasi status host serta perbandingan checksum SHA-256 pada /var/lib/baseline/hashes.sha256.",
            "Tahap 2 (Akuisisi Non-Destruktif): Salin log, baseline, dan direktori terdampak ke ./evidence_acquired/ dengan penguncian hash custody.",
            "Tahap 3 (Korelasi Multi-Log): Analisis silang auth.log, access.log, syslog, audit_fs.jsonl, dan docker_diff.txt.",
            "Tahap 4 (Analisis MACB): Perbandingan waktu Modify (mtime) vs Change (ctime) serta izin akses melalui perintah stat.",
            "Tahap 5–8 (Bedah Artefak & Pemulihan): Inspeksi isi berkas kompromi, pemetaan IoC, hardening SIEM WORM, dan pemulihan bersih.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=11.4,
        space_after_pt=7.5,
        icon_kind="shield",
    )
    add_footer(s2, 2, total)

    # =========================================================================
    # SLIDE 3: Landasan Teori I — Proses DFIR, Order of Volatility & CoC
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Landasan Teori DFIR I: Standar Proses, Volatilitas & Chain of Custody", "TEORI I", badge_color=NAVY, icon_kind="shield")
    add_card(
        s3, 0.48, 1.18, 4.00, 5.64,
        "1. Model Proses NIST SP 800-86",
        [
            "Collection (Pengumpulan): Identifikasi dan akuisisi artefak dari sumber host tanpa mengubah integritas bukti asli.",
            "Examination (Pemeriksaan): Ekstraksi dan pemilahan data terstruktur (parsing jq, grep, docker diff) dari bukti mentah.",
            "Analysis (Analisis): Korelasi antar-sumber bukti untuk menjawab siapa, kapan, bagaimana, dan dampak insiden.",
            "Reporting (Pelaporan): Penyusunan temuan objektif, bukti pendukung, IoC, serta rekomendasi mitigasi yang dapat diaudit.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="flow",
    )
    add_card(
        s3, 4.67, 1.18, 4.00, 5.64,
        "2. Order of Volatility (RFC 3227)",
        [
            "Prinsip Prioritas: Bukti digital harus diakuisisi dari yang paling mudah hilang (volatil) menuju penyimpanan permanen.",
            "Lapisan Volatil Tinggi: Sesi proses aktif, koneksi jaringan, berkas sementara/transien (seperti .backup_bundle.tar.gz), serta log aktif.",
            "Implementasi Lab: Menjalankan docker diff & docker cp sebelum menyentuh sistem berkas target atau merestart container.",
            "Risiko Pelanggaran: Restart atau inspeksi langsung tanpa salinan berisiko menimpa atime dan menghilangkan lapisan OverlayFS.",
        ],
        fill_rgb=WHITE,
        accent_rgb=AMBER,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="clock",
    )
    add_card(
        s3, 8.85, 1.18, 4.00, 5.64,
        "3. Chain of Custody & Hash SHA-256",
        [
            "Definisi Hukum & Teknis: Dokumentasi kronologis perpindahan dan pengamanan barang bukti agar terjamin keabsahannya (admissibility).",
            "Fungsi Hash Kriptografis: SHA-256 menghasilkan sidik jari 256-bit (64 hex) yang unik dan tahan kolisi (collision-resistant).",
            "Avalanche Effect: Perubahan 1 bit atau 1 baris pada auth.log maupun index.html langsung mengubah seluruh hash SHA-256.",
            "Verifikasi Ulang: Setiap tahap analisis diawali sha256sum -c evidence_custody.sha256 untuk memastikan bukti tidak rusak.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="check",
    )
    add_footer(s3, 3, total)

    # =========================================================================
    # SLIDE 4: Landasan Teori II — Multi-Log, OverlayFS vs Inotify & MACB
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Landasan Teori DFIR II: Korelasi Multi-Log, OverlayFS & Metadata MACB", "TEORI II", badge_color=NAVY, icon_kind="doc")
    add_card(
        s4, 0.48, 1.18, 4.00, 5.64,
        "1. Prinsip Korelasi Multi-Log",
        [
            "Kelemahan Bukti Tunggal: Penyerang sering menghapus atau memalsukan satu berkas log lokal (log truncation & spoofing).",
            "Triangulasi Silang: Membandingkan log autentikasi (auth.log), aplikasi web (access.log), kernel/daemon (syslog), dan audit FS.",
            "Deteksi Anomali: Ketidakhadiran baris Accepted di auth.log terbongkar lewat session 48 di syslog & delta byte di audit_fs.jsonl.",
            "Aturan Emas DFIR: Ketiadaan bukti pada satu log bukanlah bukti ketiadaan aktivitas (absence of evidence != evidence of absence).",
        ],
        fill_rgb=WHITE,
        accent_rgb=NAVY,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="doc",
    )
    add_card(
        s4, 4.67, 1.18, 4.00, 5.64,
        "2. OverlayFS vs Kernel inotify",
        [
            "Snapshot OverlayFS (docker diff): Memotret selisih kondisi akhir lapisan tulis container terhadap image dasar (A/C/D).",
            "Titik Buta Snapshot: Berkas yang dibuat lalu dihapus sebelum akuisisi (berkas transien) tidak muncul dalam docker diff.",
            "Event Stream (inotifywait): Memantau syscall kernel secara real-time (CREATE, MODIFY, ATTRIB, MOVED_TO, DELETE).",
            "Daya Ungkap: Menangkap rename atomik sed -i serta siklus 1 detik arsip eksfiltrasi .backup_bundle.tar.gz.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=TEAL,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="term",
    )
    add_card(
        s4, 8.85, 1.18, 4.00, 5.64,
        "3. Analisis Timestamp MACB (stat)",
        [
            "Komponen MACB POSIX: Modified (mtime - isi), Accessed (atime - baca), Changed (ctime - metadata inode), Born (btime - lahir).",
            "Celah User-Space: Nilai mtime dan atime dapat dimundurkan bebas oleh pengguna lewat perintah touch -d atau syscall utimensat.",
            "Otoritas Kernel (ctime): Setiap perubahan metadata atau pemalsuan mtime otomatis memperbarui ctime sesuai jam kernel nyata.",
            "Bukti Timestomping: Bila mtime < ctime secara drastis (selisih -30 hari pada .maint_note.txt), terbukti manipulasi waktu.",
        ],
        fill_rgb=LIGHT_AMBER,
        accent_rgb=AMBER,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="alert",
    )
    add_footer(s4, 4, total)

    # =========================================================================
    # SLIDE 5: Gambaran 7 Fase Serangan & Sumber Artefak
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "Gambaran 7 Fase Serangan & Sumber Artefak Bukti", "ARSITEKTUR", badge_color=TEAL, icon_kind="flow")
    add_card(
        s5, 0.48, 1.18, 6.02, 5.64,
        "Rangkaian 7 Fase Serangan Teridentifikasi",
        [
            "Fase 1 (Baseline): Trafik HTTP normal & login publickey sysadmin dari 192.168.10.15.",
            "Fase 2 (Initial Access): Brute-force & pembukaan sesi 48 SSH websvc oleh 203.0.113.45 + probing 404.",
            "Fase 3 (Modification): Defacement index.html, ubah server.conf, chmod 777 accounts.conf, hapus about.html.",
            "Fase 4 (Defense Evasion): Timestomping .maint_note.txt (-30 hari) & pemotongan baris auth.log.",
            "Fase 5 (Web Tampering): Injeksi JS di assets/app.js & penghapusan/spoofing baris access.log.",
            "Fase 6 (Insider Threat): Login sysadmin 192.168.10.88, sudo cp ke .staging_insider, ubah notes.txt/.bashrc.",
            "Fase 7 (Persistence & Exfil): Kunci SSH, .cron_sync_job, serta unduh & hapus .backup_bundle.tar.gz.",
        ],
        fill_rgb=WHITE,
        accent_rgb=RED,
        font_pt=11.0,
        space_after_pt=5.5,
        icon_kind="alert",
    )
    add_card(
        s5, 6.83, 1.18, 6.02, 5.64,
        "Sumber Artefak Bukti pada forensik-server",
        [
            "auth.log: Log autentikasi SSH, kegagalan login, pembukaan sesi PAM, dan eksekusi perintah sudo.",
            "access.log: Log permintaan HTTP layanan web (IP sumber via X-Forwarded-For, status, User-Agent).",
            "audit_fs.jsonl: Rekaman real-time inotifywait (CREATE, MODIFY, DELETE, MOVED, ATTRIB) berformat JSON Lines.",
            "syslog: Catatan sistem, systemd-logind, cron, app-monitor, log-watchdog, insider-audit & net-monitor.",
            "/var/lib/baseline/: Berkas hashes.sha256 dan metadata.txt (mode, size, mtime) sebelum insiden.",
            "OverlayFS (docker diff): Daftar perbedaan lapisan container (A = Added, C = Changed, D = Deleted).",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.0,
        space_after_pt=7.0,
        icon_kind="doc",
    )
    add_footer(s5, 5, total)

    # =========================================================================
    # SLIDE 6: Diagram 1 Arsitektur Forensik (Unified Master Header/Footer)
    # =========================================================================
    add_diagram_slide(
        prs, blank_layout,
        "01_arsitektur_forensik.png",
        "Arsitektur Sistem, Sumber Log & Alur Akuisisi Bukti Digital",
        "DIAGRAM 1", TEAL, "flow", 6, total,
    )

    # =========================================================================
    # SLIDE 7: Tahap 1A — Triage Awal Host & Verifikasi Baseline
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "Tahap 1A: Triage Awal Host & Pemeriksaan Baseline Awal", "TAHAP 1A", badge_color=NAVY, icon_kind="term")
    add_card(
        s7, 0.48, 1.14, 12.37, 1.32,
        "Tujuan Triage Awal Sebelum Akuisisi (RFC 3227)",
        [
            "Verifikasi Host & Baseline: Pastikan forensik-server aktif lalu baca daftar 7 berkas produksi pada /var/lib/baseline/hashes.sha256 dan metadata.txt tanpa mengubah state sistem.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.2,
        space_after_pt=2.5,
        icon_kind="shield",
    )
    add_code_box(
        s7, 0.48, 2.60, 5.88, 4.26,
        "Perintah Manual Triage & Baseline",
        [
            "docker ps --filter \"name=forensik-server\" \\",
            "  --format \"table {{.Names}}\\t{{.Status}}\\t{{.Ports}}\"",
            "",
            "docker exec forensik-server \\",
            "  cat /var/lib/baseline/hashes.sha256",
            "",
            "docker exec forensik-server \\",
            "  cat /var/lib/baseline/metadata.txt",
        ],
        font_pt=9.4,
        space_after_pt=3.5,
    )
    add_code_box(
        s7, 6.56, 2.60, 6.29, 4.26,
        "Output Aktual (docker ps & baseline/metadata.txt)",
        [
            "NAMES             STATUS         PORTS",
            "forensik-server   Up 8 minutes   127.0.0.1:8088->8080/tcp",
            "",
            "# /var/lib/baseline/metadata.txt (path|mode|size|mtime):",
            "/etc/app/accounts.conf|644|117|1797478559",
            "/etc/app/server.conf|644|143|1797478559",
            "/home/sysadmin/.bashrc|644|130|1797478559",
            "/home/sysadmin/notes.txt|644|154|1797478559",
            "/var/www/html/about.html|644|194|1797387757",
            "/var/www/html/assets/app.js|644|133|1797387757",
            "/var/www/html/index.html|644|217|1797387757",
        ],
        font_pt=8.9,
        space_after_pt=3.0,
    )
    add_footer(s7, 7, total)

    # =========================================================================
    # SLIDE 8: Tahap 1B — Output Pemeriksaan Checksum Baseline
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Tahap 1B: Deteksi Penyimpangan Integritas Baseline (sha256sum)", "TAHAP 1B", badge_color=RED, icon_kind="alert")
    add_code_box(
        s8, 0.48, 1.14, 12.37, 3.44,
        "Perintah & Output Aktual: docker exec forensik-server sha256sum -c /var/lib/baseline/hashes.sha256",
        [
            "docker exec forensik-server sha256sum -c /var/lib/baseline/hashes.sha256",
            "",
            "/etc/app/accounts.conf: OK",
            "/etc/app/server.conf: FAILED",
            "/home/sysadmin/.bashrc: FAILED",
            "/home/sysadmin/notes.txt: FAILED",
            "sha256sum: /var/www/html/about.html: No such file or directory",
            "/var/www/html/about.html: FAILED open or read",
            "/var/www/html/assets/app.js: FAILED",
            "/var/www/html/index.html: FAILED",
            "sha256sum: WARNING: 1 listed file could not be read",
            "sha256sum: WARNING: 5 computed checksums did NOT match",
        ],
        font_pt=9.5,
        space_after_pt=2.5,
    )
    add_card(
        s8, 0.48, 4.74, 12.37, 2.12,
        "Interpretasi Triage & Prinsip Integritas Konten vs Atribut",
        [
            "5 Berkas Berubah Isi (FAILED): index.html, assets/app.js, server.conf, notes.txt, dan .bashrc gagal verifikasi hash SHA-256.",
            "1 Berkas Hilang (FAILED open or read): /var/www/html/about.html terhapus dari direktori produksi web.",
            "Catatan Teori accounts.conf: Hash SHA-256 hanya memvalidasi muatan byte (data payload), tidak memvalidasi izin akses (chmod) maupun metadata inode.",
        ],
        fill_rgb=LIGHT_RED,
        accent_rgb=RED,
        font_pt=11.0,
        space_after_pt=4.5,
        icon_kind="alert",
    )
    add_footer(s8, 8, total)

    # =========================================================================
    # SLIDE 9: Tahap 2A — Akuisisi Bukti Non-Destruktif
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Tahap 2A: Akuisisi Bukti Non-Destruktif ke Media Investigasi", "TAHAP 2A", badge_color=TEAL, icon_kind="shield")
    add_card(
        s9, 0.48, 1.14, 12.37, 1.72,
        "Prinsip Preservasi Barang Bukti Digital (ISO/IEC 27037)",
        [
            "Isolasi Bukti: Seluruh analisis mendalam dikerjakan pada salinan lokal di ./evidence_acquired/ agar tidak mengubah timestamp akses (atime) sistem target.",
            "Cakupan Akuisisi: Daftar perubahan OverlayFS (docker diff), log (/var/log/forensik), baseline (/var/lib/baseline), serta 3 direktori terdampak.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=11.2,
        space_after_pt=4.5,
        icon_kind="shield",
    )
    add_code_box(
        s9, 0.48, 3.02, 12.37, 3.84,
        "Daftar Lengkap Perintah Manual Akuisisi Bukti",
        [
            "mkdir -p evidence_acquired/logs evidence_acquired/baseline \\",
            "  evidence_acquired/files/var/www evidence_acquired/files/etc evidence_acquired/files/home",
            "",
            "docker diff forensik-server | sort > evidence_acquired/docker_diff.txt",
            "docker cp forensik-server:/var/log/forensik/. evidence_acquired/logs/",
            "docker cp forensik-server:/var/lib/baseline/. evidence_acquired/baseline/",
            "docker cp forensik-server:/var/www/html evidence_acquired/files/var/www/",
            "docker cp forensik-server:/etc/app evidence_acquired/files/etc/",
            "docker cp forensik-server:/home/sysadmin evidence_acquired/files/home/",
        ],
        font_pt=10.3,
        space_after_pt=4.0,
    )
    add_footer(s9, 9, total)

    # =========================================================================
    # SLIDE 10: Tahap 2B — Penguncian & Verifikasi Chain of Custody
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Tahap 2B: Penguncian & Verifikasi Chain of Custody (SHA-256)", "TAHAP 2B", badge_color=TEAL, icon_kind="check")
    add_code_box(
        s10, 0.48, 1.14, 12.37, 1.78,
        "Perintah Manual Pembuatan & Verifikasi Hash Custody",
        [
            "find evidence_acquired/logs -type f | sort | xargs sha256sum > evidence_acquired/evidence_custody.sha256",
            "cat evidence_acquired/evidence_custody.sha256",
            "sha256sum -c evidence_acquired/evidence_custody.sha256",
        ],
        font_pt=10.0,
        space_after_pt=4.0,
    )
    add_code_box(
        s10, 0.48, 3.08, 12.37, 3.78,
        "Output Aktual: evidence_custody.sha256 & Verifikasi sha256sum -c (2026-12-17 10:36:48 +0700)",
        [
            "# Isi evidence_acquired/evidence_custody.sha256:",
            "d86471c65cef4ef81f66422baaa8f3d94ddf300b15544c718eb365959df83c26  ./evidence_acquired/logs/access.log",
            "e2afbcb2421263d6d0082123c33c228b91c33523fcbc538b6da6ee62ba24bcde  ./evidence_acquired/logs/audit_fs.jsonl",
            "cc9e348278cbbf4cef7db7948773a07a7e2758cf4f15e597ecdd79e714c94d1f  ./evidence_acquired/logs/auth.log",
            "fc232fe3b0509354fefc2691e97d5c6ee8f08663c1cdc7f61dbf5621124c6625  ./evidence_acquired/logs/syslog",
            "",
            "# Hasil Verifikasi Integritas Bukti:",
            "./evidence_acquired/logs/access.log: OK",
            "./evidence_acquired/logs/audit_fs.jsonl: OK",
            "./evidence_acquired/logs/auth.log: OK",
            "./evidence_acquired/logs/syslog: OK",
        ],
        font_pt=9.4,
        space_after_pt=2.5,
    )
    add_footer(s10, 10, total)

    # =========================================================================
    # SLIDE 11: Tahap 3A — Inspeksi Perubahan Layer Container (docker diff)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "Tahap 3A: Pemetaan Perubahan Filesystem via docker_diff.txt", "TAHAP 3A", badge_color=NAVY, icon_kind="term")
    add_code_box(
        s11, 0.48, 1.14, 6.28, 5.72,
        "Perintah & Output Lengkap docker_diff.txt (A/C/D)",
        [
            "grep -E '^(A|C|D) /(var/www|etc/app|home/sysadmin|var/log)' \\",
            "  evidence_acquired/docker_diff.txt",
            "",
            "A /etc/app/.cron_sync_job",
            "A /home/sysadmin/.profile_backup",
            "A /home/sysadmin/.ssh",
            "A /home/sysadmin/.ssh/authorized_keys",
            "A /home/sysadmin/.staging_insider",
            "A /home/sysadmin/.staging_insider/accounts.conf",
            "A /home/sysadmin/.staging_insider/server.conf",
            "A /var/log/forensik/access.log",
            "A /var/log/forensik/audit_fs.jsonl",
            "A /var/log/forensik/auth.log",
            "A /var/log/forensik/syslog",
            "A /var/www/html/.maint_note.txt",
            "C /etc/app/accounts.conf",
            "C /etc/app/server.conf",
            "C /home/sysadmin/.bashrc",
            "C /home/sysadmin/notes.txt",
            "C /var/www/html/assets/app.js",
            "C /var/www/html/index.html",
            "D /var/www/html/about.html",
        ],
        font_pt=9.1,
        space_after_pt=2.0,
    )
    add_card(
        s11, 6.96, 1.14, 5.89, 5.72,
        "Klasifikasi Temuan OverlayFS & Batasannya",
        [
            "Added (A) — 7 Artefak Non-Log: .cron_sync_job, .profile_backup, .ssh/authorized_keys, 2 berkas di .staging_insider/, dan .maint_note.txt.",
            "Changed (C) — 6 Berkas Produksi: 5 berkas FAILED sha256sum ditambah accounts.conf (akibat perubahan metadata chmod 777).",
            "Deleted (D) — 1 Berkas Produksi: /var/www/html/about.html terhapus dari lapisan aktif container.",
            "Prinsip Teori OverlayFS: docker diff hanya membandingkan kondisi akhir upperdir terhadap lowerdir. Berkas transien yang dibuat lalu dihapus (seperti .backup_bundle.tar.gz) hanya terlacak lewat audit_fs.jsonl.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.4,
        space_after_pt=8.0,
        icon_kind="doc",
    )
    add_footer(s11, 11, total)

    # =========================================================================
    # SLIDE 12: Tahap 3B — Analisis Log Autentikasi (auth.log)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "Tahap 3B: Analisis Log Autentikasi & Eskalasi (auth.log)", "TAHAP 3B", badge_color=RED, icon_kind="alert")
    add_code_box(
        s12, 0.48, 1.14, 12.37, 3.54,
        "Perintah & Output Lengkap: cat evidence_acquired/logs/auth.log (1.063 B)",
        [
            "cat evidence_acquired/logs/auth.log",
            "grep -iE 'Failed|session|websvc|sysadmin|sudo' evidence_acquired/logs/auth.log",
            "",
            "Dec 17 10:36:17 forensik-server sshd[1042]: Accepted publickey for sysadmin from 192.168.10.15 port 51204 ssh2",
            "Dec 17 10:36:17 forensik-server sudo[1055]: sysadmin : TTY=pts/0 ; PWD=/home/sysadmin ; USER=root ; COMMAND=/usr/bin/systemctl status web",
            "Dec 17 10:36:18 forensik-server sshd[1401]: Failed password for invalid user admin_test from 203.0.113.45 port 44102 ssh2",
            "Dec 17 10:36:18 forensik-server sshd[1403]: Failed password for websvc from 203.0.113.45 port 44118 ssh2",
            "Dec 17 10:36:18 forensik-server sshd[1409]: pam_unix(sshd:session): session opened for user websvc by (uid=0)",
            "Dec 17 10:36:25 forensik-server sshd[1602]: Accepted publickey for sysadmin from 192.168.10.88 port 53910 ssh2",
            "Dec 17 10:36:25 forensik-server sudo[1610]: sysadmin : TTY=pts/1 ; USER=root ; COMMAND=/bin/cp /etc/app/accounts.conf /home/sysadmin/.staging_insider/accounts.conf",
            "Dec 17 10:36:25 forensik-server sudo[1614]: sysadmin : TTY=pts/1 ; USER=root ; COMMAND=/bin/cp /etc/app/server.conf /home/sysadmin/.staging_insider/server.conf",
        ],
        font_pt=7.8,
        space_after_pt=2.5,
    )
    add_card(
        s12, 0.48, 4.84, 12.37, 2.02,
        "Temuan Forensik pada auth.log",
        [
            "Jejak Terhapus (Anti-Forensik): Baris Accepted password untuk websvc hilang (-107 B), tetapi pembukaan sesi PAM oleh sshd[1409] tetap tertinggal.",
            "Aktivitas Eksternal (10:36:18): Dua percobaan gagal (admin_test, websvc) dari 203.0.113.45 sebelum sesi websvc berhasil dibuka.",
            "Aktivitas Insider (10:36:25): Login sysadmin dari 192.168.10.88 (di luar workstation normal 192.168.10.15) mengeksekusi 2x sudo cp ke .staging_insider/.",
        ],
        fill_rgb=LIGHT_RED,
        accent_rgb=RED,
        font_pt=11.0,
        space_after_pt=4.5,
        icon_kind="alert",
    )
    add_footer(s12, 12, total)

    # =========================================================================
    # SLIDE 13: Tahap 3C — Analisis Log Layanan Web (access.log)
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_header(s13, "Tahap 3C: Analisis Log Layanan Web HTTP (access.log)", "TAHAP 3C", badge_color=NAVY, icon_kind="doc")
    add_code_box(
        s13, 0.48, 1.14, 12.37, 3.70,
        "Perintah & Output Lengkap: cat evidence_acquired/logs/access.log (1.239 B)",
        [
            "cat evidence_acquired/logs/access.log",
            "",
            "192.168.10.21 - - [17/Dec/2026:10:36:17 +0700] \"\"GET /index.html HTTP/1.1\" 200 -\" \"-\" \"Mozilla/5.0 (InternalBrowser)\"",
            "192.168.10.34 - - [17/Dec/2026:10:36:17 +0700] \"\"GET /about.html HTTP/1.1\" 200 -\" \"-\" \"Mozilla/5.0 (InternalBrowser)\"",
            "203.0.113.45  - - [17/Dec/2026:10:36:18 +0700] \"\"GET /index.html HTTP/1.1\" 200 -\" \"-\" \"python-requests/2.31.0\"",
            "203.0.113.45  - - [17/Dec/2026:10:36:18 +0700] \"code 404, message File not found\" \"-\" \"python-requests/2.31.0\"",
            "203.0.113.45  - - [17/Dec/2026:10:36:18 +0700] \"code 404, message File not found\" \"-\" \"python-requests/2.31.0\"",
            "203.0.113.45  - - [17/Dec/2026:10:36:18 +0700] \"\"GET /.env HTTP/1.1\" 404 -\" \"-\" \"python-requests/2.31.0\"",
            "203.0.113.45  - - [17/Dec/2026:10:36:21 +0700] \"\"GET /.maint_note.txt HTTP/1.1\" 200 -\" \"-\" \"python-requests/2.31.0\"",
            "192.168.10.21 - - [17/Dec/2026:10:36:23 +0700] \"\"GET /assets/app.js HTTP/1.1\" 200 -\" \"-\" \"Mozilla/5.0 (Windows NT 10.0; Win64; x64)\"",
            "203.0.113.45  - - [17/Dec/2026:10:36:23 +0700] \"\"GET /assets/app.js HTTP/1.1\" 200 -\" \"-\" \"python-requests/2.31.0\"",
            "127.0.0.1     - - [17/Dec/2026:10:36:24 +0700] \"GET /healthz HTTP/1.1\" 200 - \"kube-probe/1.28\"",
            "198.51.100.77 - - [17/Dec/2026:10:36:27 +0700] \"\"GET /assets/.backup_bundle.tar.gz HTTP/1.1\" 200 -\" \"-\" \"curl/8.5.0\"",
        ],
        font_pt=7.9,
        space_after_pt=2.0,
    )
    add_card(
        s13, 0.48, 5.00, 12.37, 1.86,
        "Anomali Forensik & Inkonsistensi Sintaks pada access.log",
        [
            "Probing & Spoofing Log: Permintaan /admin-console (404) dihapus (-113 B), menyisakan baris yatim code 404. Entri palsu 127.0.0.1 kube-probe/1.28 (+91 B) memakai kutip tunggal \"GET tanpa \"\"GET dan tanpa kolom referer \"-\" khas server_app.py.",
            "Eksfiltrasi via HTTP (10:36:27): IP eksternal 198.51.100.77 mengunduh /assets/.backup_bundle.tar.gz status 200 via curl/8.5.0.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=10.8,
        space_after_pt=4.5,
        icon_kind="doc",
    )
    add_footer(s13, 13, total)

    # =========================================================================
    # SLIDE 14: Tahap 3D — Analisis Log Sistem (syslog)
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_header(s14, "Tahap 3D: Analisis Log Sistem & Watchdog (syslog)", "TAHAP 3D", badge_color=AMBER, icon_kind="alert")
    add_code_box(
        s14, 0.48, 1.14, 12.37, 3.64,
        "Perintah & Output Lengkap: cat evidence_acquired/logs/syslog (1.121 B)",
        [
            "cat evidence_acquired/logs/syslog",
            "grep -E 'WARNING|NOTICE|insider-audit|net-monitor|log-watchdog|cron' evidence_acquired/logs/syslog",
            "",
            "Dec 17 10:36:00 forensik-server systemd[1]: Started Portal Layanan Web & Audit Filesystem.",
            "Dec 17 10:36:17 forensik-server cron[910]: (root) CMD (/usr/local/bin/healthcheck.sh --quiet)",
            "Dec 17 10:36:17 forensik-server healthcheck[912]: OK - disk_usage=34% memory_usage=41%",
            "Dec 17 10:36:18 forensik-server systemd-logind[512]: New session 48 of user websvc from 203.0.113.45.",
            "Dec 17 10:36:19 forensik-server app-monitor[770]: NOTICE configuration reload triggered for /etc/app/server.conf",
            "Dec 17 10:36:21 forensik-server log-watchdog[805]: WARNING size reduction or truncation detected on /var/log/forensik/auth.log",
            "Dec 17 10:36:23 forensik-server log-watchdog[812]: WARNING unexpected modification or line removal detected on /var/log/forensik/access.log",
            "Dec 17 10:36:25 forensik-server insider-audit[842]: NOTICE sensitive config copied to /home/sysadmin/.staging_insider by uid=0 (sudo sysadmin)",
            "Dec 17 10:36:26 forensik-server cron[1920]: (websvc) CMD (/etc/app/.cron_sync_job --dry-run)",
            "Dec 17 10:36:26 forensik-server net-monitor[901]: WARNING outbound archive download /assets/.backup_bundle.tar.gz to 198.51.100.77",
        ],
        font_pt=8.1,
        space_after_pt=2.0,
    )
    add_card(
        s14, 0.48, 4.94, 12.37, 1.92,
        "Nilai Korelasi Kritis dari syslog",
        [
            "Pembuktian Sesi websvc: systemd-logind[512] mengonfirmasi Session 48 milik websvc berasal dari 203.0.113.45 walau baris Accepted di auth.log terhapus.",
            "Deteksi Sabotase Log: log-watchdog[805] dan log-watchdog[812] merekam pemotongan auth.log dan penghapusan baris access.log.",
            "Konfirmasi Eskalasi & Eksfiltrasi: insider-audit[842], eksekusi cron[1920] (websvc), dan peringatan net-monitor[901] menjadi jangkar waktu fase akhir.",
        ],
        fill_rgb=LIGHT_AMBER,
        accent_rgb=AMBER,
        font_pt=10.8,
        space_after_pt=4.0,
        icon_kind="alert",
    )
    add_footer(s14, 14, total)

    # =========================================================================
    # SLIDE 15: Tahap 3E — Korelasi audit_fs.jsonl (Fase 1–4)
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_header(s15, "Tahap 3E: Audit Filesystem Real-Time Fase 1–4 (audit_fs.jsonl)", "TAHAP 3E", badge_color=TEAL, icon_kind="term")
    add_code_box(
        s15, 0.48, 1.14, 12.37, 3.70,
        "Perintah jq & Output Aktual Event Fase 1–4 (10:36:18 – 10:36:22 WIB)",
        [
            "jq -c '{timestamp, event, path, mode, size}' evidence_acquired/logs/audit_fs.jsonl",
            "",
            "{\"timestamp\":\"2026-12-17T10:36:18+0700\",\"event\":\"MODIFY\",\"path\":\"/var/log/forensik/auth.log\",\"mode\":\"644\",\"size\":693}",
            "{\"timestamp\":\"2026-12-17T10:36:19+0700\",\"event\":\"MODIFY\",\"path\":\"/var/www/html/index.html\",\"mode\":\"644\",\"size\":300}",
            "{\"timestamp\":\"2026-12-17T10:36:19+0700\",\"event\":\"CREATE\",\"path\":\"/var/www/html/.maint_note.txt\",\"mode\":\"644\",\"size\":109}",
            "{\"timestamp\":\"2026-12-17T10:36:20+0700\",\"event\":\"CREATE\",\"path\":\"/home/sysadmin/.profile_backup\",\"mode\":\"644\",\"size\":91}",
            "{\"timestamp\":\"2026-12-17T10:36:20+0700\",\"event\":\"MOVED_TO\",\"path\":\"/etc/app/server.conf\",\"mode\":\"644\",\"size\":143}",
            "{\"timestamp\":\"2026-12-17T10:36:20+0700\",\"event\":\"ATTRIB\",\"path\":\"/etc/app/accounts.conf\",\"mode\":\"777\",\"size\":117}",
            "{\"timestamp\":\"2026-12-17T10:36:21+0700\",\"event\":\"DELETE\",\"path\":\"/var/www/html/about.html\",\"mode\":\"-\",\"size\":0}",
            "{\"timestamp\":\"2026-12-17T10:36:21+0700\",\"event\":\"ATTRIB\",\"path\":\"/var/www/html/.maint_note.txt\",\"mode\":\"644\",\"size\":109}",
            "{\"timestamp\":\"2026-12-17T10:36:22+0700\",\"event\":\"MODIFY\",\"path\":\"/var/log/forensik/auth.log\",\"mode\":\"644\",\"size\":586}",
        ],
        font_pt=8.4,
        space_after_pt=2.5,
    )
    add_card(
        s15, 0.48, 5.00, 12.37, 1.86,
        "Pembuktian Teknis dari audit_fs.jsonl Fase 1–4",
        [
            "Pola Atomic Replacement (sed -i): Terlihat sebagai berkas sementara sedj8yyPa & sedMvnTQQ yang di-MOVED_TO ke /etc/app/server.conf.",
            "Delta Ukuran auth.log & Timestomping: Ukuran auth.log menyusut 693 -> 586 byte (-107 B) pada 10:36:22; event ATTRIB pada .maint_note.txt (10:36:21) merekam momen touch -d.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=11.0,
        space_after_pt=4.5,
        icon_kind="term",
    )
    add_footer(s15, 15, total)

    # =========================================================================
    # SLIDE 16: Tahap 3F — Korelasi audit_fs.jsonl (Fase 5–7)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    add_header(s16, "Tahap 3F: Audit Filesystem Real-Time Fase 5–7 (audit_fs.jsonl)", "TAHAP 3F", badge_color=TEAL, icon_kind="term")
    add_code_box(
        s16, 0.48, 1.14, 12.37, 3.90,
        "Perintah jq Filter Lanjutan & Output Aktual Event Fase 5–7 (10:36:23 – 10:36:28 WIB)",
        [
            "jq -c 'select(.path | contains(\"app.js\") or contains(\"access.log\") or contains(\"staging_insider\") \\",
            "  or contains(\".ssh\") or contains(\"cron_sync\") or contains(\"backup_bundle\"))' evidence_acquired/logs/audit_fs.jsonl",
            "",
            "{\"timestamp\":\"2026-12-17T10:36:23+0700\",\"event\":\"MODIFY\",\"path\":\"/var/www/html/assets/app.js\",\"mode\":\"644\",\"size\":327}",
            "{\"timestamp\":\"2026-12-17T10:36:23+0700\",\"event\":\"MODIFY\",\"path\":\"/var/log/forensik/access.log\",\"mode\":\"644\",\"size\":1144}",
            "{\"timestamp\":\"2026-12-17T10:36:24+0700\",\"event\":\"MODIFY\",\"path\":\"/var/log/forensik/access.log\",\"mode\":\"644\",\"size\":1031}",
            "{\"timestamp\":\"2026-12-17T10:36:24+0700\",\"event\":\"MODIFY\",\"path\":\"/var/log/forensik/access.log\",\"mode\":\"644\",\"size\":1122}",
            "{\"timestamp\":\"2026-12-17T10:36:25+0700\",\"event\":\"CREATE,ISDIR\",\"path\":\"/home/sysadmin/.staging_insider\",\"mode\":\"755\",\"size\":4096}",
            "{\"timestamp\":\"2026-12-17T10:36:25+0700\",\"event\":\"CREATE\",\"path\":\"/home/sysadmin/.staging_insider/accounts.conf\",\"mode\":\"600\",\"size\":117}",
            "{\"timestamp\":\"2026-12-17T10:36:26+0700\",\"event\":\"CREATE\",\"path\":\"/home/sysadmin/.ssh/authorized_keys\",\"mode\":\"600\",\"size\":107}",
            "{\"timestamp\":\"2026-12-17T10:36:27+0700\",\"event\":\"CREATE\",\"path\":\"/etc/app/.cron_sync_job\",\"mode\":\"755\",\"size\":109}",
            "{\"timestamp\":\"2026-12-17T10:36:27+0700\",\"event\":\"CREATE\",\"path\":\"/var/www/html/assets/.backup_bundle.tar.gz\",\"mode\":\"644\",\"size\":525}",
            "{\"timestamp\":\"2026-12-17T10:36:28+0700\",\"event\":\"DELETE\",\"path\":\"/var/www/html/assets/.backup_bundle.tar.gz\",\"mode\":\"-\",\"size\":0}",
        ],
        font_pt=7.9,
        space_after_pt=1.8,
    )
    add_card(
        s16, 0.48, 5.20, 12.37, 1.66,
        "Bukti Manipulasi access.log & Siklus Berkas Transien",
        [
            "Penyusutan Lalu Sisipan access.log: Ukuran turun 1144 -> 1031 byte (-113 B hapus /admin-console), lalu naik menjadi 1122 byte (+91 B sisipan kube-probe 127.0.0.1).",
            "Jejak .backup_bundle.tar.gz: Terbukti dibuat (525 byte, 10:36:27) dan langsung dihapus 1 detik kemudian (10:36:28) setelah diunduh oleh 198.51.100.77.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=10.8,
        space_after_pt=4.0,
        icon_kind="term",
    )
    add_footer(s16, 16, total)

    # =========================================================================
    # SLIDE 17: Diagram 3 Pembuktian Anti-Forensik (Unified Master)
    # =========================================================================
    add_diagram_slide(
        prs, blank_layout,
        "03_korelasi_log_dan_evasion.png",
        "Pembuktian Forensik: Triangulasi Anti-Forensik & Korelasi Multi-Log",
        "DIAGRAM 3", RED, "alert", 17, total,
    )

    # =========================================================================
    # SLIDE 18: Tahap 4A — Analisis Metadata MACB (stat) & Timestomping
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    add_header(s18, "Tahap 4A: Analisis Metadata MACB (stat) & Pembuktian Timestomping", "TAHAP 4A", badge_color=AMBER, icon_kind="clock")
    add_code_box(
        s18, 0.48, 1.14, 12.37, 3.44,
        "Perintah Manual stat -c & Output Aktual 5 Berkas Kritis",
        [
            "docker exec forensik-server stat -c '%n | mode=%a | size=%s | mtime=%y | ctime=%z' \\",
            "  /var/www/html/.maint_note.txt /etc/app/accounts.conf /var/www/html/assets/app.js \\",
            "  /home/sysadmin/.ssh/authorized_keys /etc/app/.cron_sync_job",
            "",
            "/var/www/html/.maint_note.txt       | mode=644 | size=109 | mtime=2026-11-17 10:36:22.001 +0700 | ctime=2026-12-17 10:36:21.999 +0700",
            "/etc/app/accounts.conf              | mode=777 | size=117 | mtime=2026-12-17 10:35:59.284 +0700 | ctime=2026-12-17 10:36:20.822 +0700",
            "/var/www/html/assets/app.js         | mode=644 | size=327 | mtime=2026-12-17 10:36:23.494 +0700 | ctime=2026-12-17 10:36:23.494 +0700",
            "/home/sysadmin/.ssh/authorized_keys | mode=600 | size=107 | mtime=2026-12-17 10:36:26.993 +0700 | ctime=2026-12-17 10:36:26.994 +0700",
            "/etc/app/.cron_sync_job             | mode=755 | size=109 | mtime=2026-12-17 10:36:27.291 +0700 | ctime=2026-12-17 10:36:27.293 +0700",
        ],
        font_pt=8.0,
        space_after_pt=2.5,
    )
    add_card(
        s18, 0.48, 4.74, 12.37, 2.12,
        "Analisis Perbedaan mtime vs ctime (Teori MACB POSIX)",
        [
            "Timestomping .maint_note.txt: Nilai mtime dimundurkan 30 hari ke 2026-11-17, tetapi ctime (kernel inode change time) tetap merekam waktu nyata 2026-12-17 10:36:21.",
            "Manipulasi Izin accounts.conf: Nilai mtime masih waktu build (10:35:59), sedangkan ctime berubah menjadi 10:36:20 saat izin diubah menjadi mode=777.",
            "Izin Persistensi: authorized_keys disetel mode=600 agar diterima sshd, dan .cron_sync_job disetel mode=755 agar dapat dieksekusi.",
        ],
        fill_rgb=LIGHT_AMBER,
        accent_rgb=AMBER,
        font_pt=10.8,
        space_after_pt=4.0,
        icon_kind="clock",
    )
    add_footer(s18, 18, total)

    # =========================================================================
    # SLIDE 19: Tahap 4B — Verifikasi Hash Penuh Seluruh Salinan Berkas
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    add_header(s19, "Tahap 4B: Inventaris Hash SHA-256 Penuh Seluruh Berkas Terdampak", "TAHAP 4B", badge_color=NAVY, icon_kind="check")
    add_code_box(
        s19, 0.48, 1.14, 12.37, 4.04,
        "Perintah & Output Aktual: find evidence_acquired/files -type f | sort | xargs sha256sum",
        [
            "find evidence_acquired/files -type f | sort | xargs sha256sum",
            "",
            "e4c086d37a765665c770dbfaee392c43165159d05c78f8715071eb5f41bcc511  evidence_acquired/files/etc/app/accounts.conf",
            "f3946d9080bad9de9b09ff65171bac26e2a84d5005138576e9c05625a4e5cc53  evidence_acquired/files/etc/app/.cron_sync_job",
            "dfc1fac345cbbe624dfcd739108bc9d456142c2e9a367f88553d8fe42b8f693b  evidence_acquired/files/etc/app/server.conf",
            "b6b820c3affee2d9005f86a026e9e4d3a8987478244fea8ed3ca089f69e5fa0c  evidence_acquired/files/home/sysadmin/.bashrc",
            "9c7987df36d8186f0a3bed4ca2a9b0750142d775bebff0c4e7bee5ec36870e16  evidence_acquired/files/home/sysadmin/notes.txt",
            "e45f1c0a625155a279661300ae8dc58a8627fcf2aad008ebdbc72df95a5b12f6  evidence_acquired/files/home/sysadmin/.profile_backup",
            "401884424bd28cd057bb6ad7faeb63cefbcfe50e253c50063bf1e9a2dfd91370  evidence_acquired/files/home/sysadmin/.ssh/authorized_keys",
            "e4c086d37a765665c770dbfaee392c43165159d05c78f8715071eb5f41bcc511  evidence_acquired/files/home/sysadmin/.staging_insider/accounts.conf",
            "dfc1fac345cbbe624dfcd739108bc9d456142c2e9a367f88553d8fe42b8f693b  evidence_acquired/files/home/sysadmin/.staging_insider/server.conf",
            "bad1199803c70b36aab5fd9bc463e4ffe96058e0d7e26972e218cf4bda59ee92  evidence_acquired/files/var/www/html/assets/app.js",
            "f9e2a53aee6ba4a4c3944c4fd7fecde68cd4cf7146634d0d0d7bf6e465b51fe6  evidence_acquired/files/var/www/html/index.html",
            "da646b42100c1eaeb8b3defa45cfc8a2d744a7df86cfc63b688bd126175e066d  evidence_acquired/files/var/www/html/.maint_note.txt",
        ],
        font_pt=8.0,
        space_after_pt=2.0,
    )
    add_card(
        s19, 0.48, 5.34, 12.37, 1.52,
        "Korelasi Identitas Hash Antar Berkas (Cryptographic Deduplication)",
        [
            "Kecocokan Hash 100%: Hash accounts.conf (e4c086d3...) dan server.conf (dfc1fac3...) di .staging_insider/ identik sempurna dengan berkas produksi di /etc/app/, membuktikan penyalinan dilakukan setelah modifikasi server.conf.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.0,
        space_after_pt=3.0,
        icon_kind="check",
    )
    add_footer(s19, 19, total)

    # =========================================================================
    # SLIDE 20: Tahap 5A — Bedah Artefak Web Defacement & Konfigurasi
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    add_header(s20, "Tahap 5A: Bedah Artefak Defacement Web & Konfigurasi Server", "TAHAP 5A", badge_color=RED, icon_kind="alert")
    add_code_box(
        s20, 0.48, 1.14, 6.26, 3.38,
        "Output: cat evidence_acquired/files/var/www/html/index.html",
        [
            "cat evidence_acquired/files/var/www/html/index.html",
            "",
            "<!DOCTYPE html>",
            "<html lang=\"id\">",
            "<head><meta charset=\"UTF-8\">",
            "  <title>Portal Internal Perusahaan</title></head>",
            "<body>",
            "  <!-- modified: unauthorized notice -->",
            "  <h1>Layanan Sedang Dalam Pemeliharaan Darurat</h1>",
            "  <p>Akses portal dialihkan. Hubungi admin sistem.</p>",
            "</body></html>",
        ],
        font_pt=8.5,
        space_after_pt=2.0,
    )
    add_code_box(
        s20, 6.94, 1.14, 5.91, 3.38,
        "Output: cat .maint_note.txt & server.conf",
        [
            "cat evidence_acquired/files/var/www/html/.maint_note.txt",
            "# Temporary maintenance diagnostics note",
            "node_id=srv-portal-01",
            "ref_addr=203.0.113.45",
            "sync_token=9f4a2c18e7b0",
            "",
            "cat evidence_acquired/files/etc/app/server.conf",
            "# Konfigurasi Layanan Portal Internal",
            "app_name=portal-internal  |  listen_port=8080",
            "log_level=DEBUG           |  maintenance_mode=false",
            "allow_remote_debug=true",
        ],
        font_pt=8.5,
        space_after_pt=2.0,
    )
    add_card(
        s20, 0.48, 4.68, 12.37, 2.18,
        "Analisis Dampak Perubahan Konfigurasi & Konten Web",
        [
            "Pengubahan Konten Portal: Halaman index.html diganti pesan pemeliharaan darurat tidak sah, sementara about.html dihapus untuk mengganggu navigasi.",
            "Pelemahan Keamanan Konfigurasi: Parameter server.conf diubah dari allow_remote_debug=false menjadi allow_remote_debug=true dan log_level=INFO menjadi log_level=DEBUG.",
            "Korelasi Atribusi: Berkas .maint_note.txt mencantumkan ref_addr=203.0.113.45 dan diunduh kembali oleh IP tersebut pada 10:36:21.",
        ],
        fill_rgb=LIGHT_RED,
        accent_rgb=RED,
        font_pt=11.0,
        space_after_pt=4.5,
        icon_kind="alert",
    )
    add_footer(s20, 20, total)

    # =========================================================================
    # SLIDE 21: Tahap 5B — Investigasi Supply-Chain (assets/app.js)
    # =========================================================================
    s21 = prs.slides.add_slide(blank_layout)
    add_header(s21, "Tahap 5B: Investigasi Supply-Chain Tampering pada assets/app.js", "TAHAP 5B", badge_color=RED, icon_kind="alert")
    add_code_box(
        s21, 0.48, 1.14, 6.02, 3.60,
        "Output: tail -n 8 evidence_acquired/files/var/www/html/assets/app.js",
        [
            "tail -n 8 evidence_acquired/files/var/www/html/assets/app.js",
            "",
            "/* analytics-patch v2.4.1-hotfix */",
            "(function () {",
            "  var endpoint = \"https://198.51.100.77/collect\";",
            "  if (window && window.location) {",
            "    console.debug(\"telemetry_init\", endpoint);",
            "  }",
            "})();",
        ],
        font_pt=9.1,
        space_after_pt=3.0,
    )
    add_code_box(
        s21, 6.72, 1.14, 6.13, 3.60,
        "Korelasi Akses JS: grep 'app\\.js' access.log",
        [
            "grep 'app\\.js' evidence_acquired/logs/access.log",
            "",
            "192.168.10.21 - - [17/Dec/2026:10:36:23 +0700]",
            "  \"GET /assets/app.js HTTP/1.1\" 200",
            "  UA: \"Mozilla/5.0 (Windows NT 10.0; Win64; x64)\"",
            "",
            "203.0.113.45 - - [17/Dec/2026:10:36:23 +0700]",
            "  \"GET /assets/app.js HTTP/1.1\" 200",
            "  UA: \"python-requests/2.31.0\"",
        ],
        font_pt=8.9,
        space_after_pt=3.0,
    )
    add_card(
        s21, 0.48, 4.90, 12.37, 1.96,
        "Temuan Teknis Supply-Chain pada Sisi Klien",
        [
            "Mekanisme Injeksi: Skrip produksi disusupi IIFE berlabel palsu analytics-patch v2.4.1-hotfix yang menginisialisasi endpoint C2 https://198.51.100.77/collect.",
            "Dampak Pengguna Internal: Klien internal 192.168.10.21 mengunduh skrip terinfeksi pada 10:36:23, bersamaan dengan verifikasi oleh 203.0.113.45.",
        ],
        fill_rgb=LIGHT_RED,
        accent_rgb=RED,
        font_pt=11.0,
        space_after_pt=5.0,
        icon_kind="alert",
    )
    add_footer(s21, 21, total)

    # =========================================================================
    # SLIDE 22: Tahap 5C — Investigasi Insider Threat (sysadmin)
    # =========================================================================
    s22 = prs.slides.add_slide(blank_layout)
    add_header(s22, "Tahap 5C: Investigasi Insider Threat & Staging Data Sensitif", "TAHAP 5C", badge_color=AMBER, icon_kind="alert")
    add_code_box(
        s22, 0.48, 1.14, 6.26, 3.68,
        "Output: cat notes.txt, .bashrc & .profile_backup",
        [
            "cat evidence_acquired/files/home/sysadmin/notes.txt",
            "Catatan Operasional Harian:",
            "- Jadwal backup konfigurasi: setiap Minggu 02:00 WIB.",
            "# Catatan internal: arsip dipindahkan ke .staging_insider",
            "",
            "cat evidence_acquired/files/home/sysadmin/.bashrc",
            "# Local backup helper",
            "alias pkg_cfg='tar -czf /tmp/.cfg_export.tar.gz /etc/app'",
            "",
            "cat evidence_acquired/files/home/sysadmin/.profile_backup",
            "export HISTCONTROL=ignoreboth",
            "export PATH=\"$PATH:/var/tmp/.bin\"",
        ],
        font_pt=8.3,
        space_after_pt=2.0,
    )
    add_code_box(
        s22, 6.94, 1.14, 5.91, 3.68,
        "Output: ls -la .staging_insider/ & Korelasi Sudo",
        [
            "ls -la evidence_acquired/files/home/sysadmin/.staging_insider/",
            "total 0",
            "drwxr-xr-x+ 1 ... Dec 17 10:36 .",
            "-rw-------+ 1 ... 117 Dec 17 10:36 accounts.conf",
            "-rw-r--r--+ 1 ... 143 Dec 17 10:36 server.conf",
            "",
            "# Korelasi auth.log & syslog (10:36:25):",
            "sshd[1602]: Accepted publickey sysadmin from 192.168.10.88",
            "sudo[1610]: COMMAND=/bin/cp /etc/app/accounts.conf ...",
            "insider-audit[842]: NOTICE sensitive config copied to",
            "  /home/sysadmin/.staging_insider by uid=0 (sudo sysadmin)",
        ],
        font_pt=8.3,
        space_after_pt=2.0,
    )
    add_card(
        s22, 0.48, 4.98, 12.37, 1.88,
        "Analisis Perilaku Penyalahgunaan Hak Akses Internal",
        [
            "Anomali Sumber & Perintah: Akses berasal dari 192.168.10.88 (bukan workstation rutin 192.168.10.15) untuk menyalin berkas akun ke direktori tersembunyi berizin ketat (mode=600).",
            "Upaya Penghindaran Histori: Penambahan HISTCONTROL=ignoreboth di .profile_backup serta alias pkg_cfg di .bashrc mengindikasikan persiapan pengemasan berulang.",
        ],
        fill_rgb=LIGHT_AMBER,
        accent_rgb=AMBER,
        font_pt=11.0,
        space_after_pt=4.5,
        icon_kind="alert",
    )
    add_footer(s22, 22, total)

    # =========================================================================
    # SLIDE 23: Tahap 5D — Investigasi Mekanisme Persistensi (SSH & Cron)
    # =========================================================================
    s23 = prs.slides.add_slide(blank_layout)
    add_header(s23, "Tahap 5D: Investigasi Artefak Persistensi (SSH Key & Cron Job)", "TAHAP 5D", badge_color=NAVY, icon_kind="shield")
    add_code_box(
        s23, 0.48, 1.14, 12.37, 1.82,
        "Output 1: cat evidence_acquired/files/home/sysadmin/.ssh/authorized_keys (mode 600)",
        [
            "cat evidence_acquired/files/home/sysadmin/.ssh/authorized_keys",
            "",
            "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIK9xLm2pQ8rT4vW1yZ3bN5mC7xV9zB2nM4kL6jH8gF0d ops-recovery@203.0.113.45",
        ],
        font_pt=9.2,
        space_after_pt=3.0,
    )
    add_code_box(
        s23, 0.48, 3.12, 12.37, 1.92,
        "Output 2: cat evidence_acquired/files/etc/app/.cron_sync_job (mode 755) & syslog cron",
        [
            "cat evidence_acquired/files/etc/app/.cron_sync_job",
            "#!/bin/sh",
            "# Jadwal: */15 * * * * websvc /etc/app/.cron_sync_job --dry-run",
            "logger -t cron-sync \"heartbeat ok\"",
            "# syslog (10:36:26): cron[1920]: (websvc) CMD (/etc/app/.cron_sync_job --dry-run)",
        ],
        font_pt=9.2,
        space_after_pt=2.5,
    )
    add_card(
        s23, 0.48, 5.20, 12.37, 1.66,
        "Analisis Mekanisme Akses Jangka Panjang Pelaku",
        [
            "Pintu Belakang SSH (T1098.004): Pelaku menanam kunci Ed25519 berlabel ops-recovery@203.0.113.45 pada sysadmin agar tetap bisa masuk meski password websvc ditutup.",
            "Eksekusi Terjadwal (T1053.003): Skrip tersembunyi .cron_sync_job dijalankan setiap 15 menit atas nama akun websvc untuk mempertahankan kontrol berkelanjutan.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.0,
        space_after_pt=4.0,
        icon_kind="shield",
    )
    add_footer(s23, 23, total)

    # =========================================================================
    # SLIDE 24: Tahap 5E — Rekonstruksi Eksfiltrasi (.backup_bundle.tar.gz)
    # =========================================================================
    s24 = prs.slides.add_slide(blank_layout)
    add_header(s24, "Tahap 5E: Rekonstruksi Eksfiltrasi (.backup_bundle.tar.gz)", "TAHAP 5E", badge_color=RED, icon_kind="alert")
    add_code_box(
        s24, 0.48, 1.14, 12.37, 3.54,
        "Bukti Korelasi 3 Sumber Log pada Siklus Hidup 1 Detik (10:36:27 – 10:36:28 WIB)",
        [
            "# 1. audit_fs.jsonl (Staging di web root & penghapusan segera):",
            "{\"timestamp\":\"2026-12-17T10:36:27+0700\",\"event\":\"CREATE\",\"path\":\"/var/www/html/assets/.backup_bundle.tar.gz\",\"mode\":\"644\",\"size\":525}",
            "{\"timestamp\":\"2026-12-17T10:36:27+0700\",\"event\":\"MODIFY\",\"path\":\"/var/www/html/assets/.backup_bundle.tar.gz\",\"mode\":\"644\",\"size\":525}",
            "{\"timestamp\":\"2026-12-17T10:36:28+0700\",\"event\":\"DELETE\",\"path\":\"/var/www/html/assets/.backup_bundle.tar.gz\",\"mode\":\"-\",\"size\":0}",
            "",
            "# 2. access.log (Pengunduhan eksternal status 200):",
            "198.51.100.77 - - [17/Dec/2026:10:36:27 +0700] \"\"GET /assets/.backup_bundle.tar.gz HTTP/1.1\" 200 -\" \"-\" \"curl/8.5.0\"",
            "",
            "# 3. syslog (Deteksi trafik keluar):",
            "Dec 17 10:36:26 forensik-server net-monitor[901]: WARNING outbound archive download /assets/.backup_bundle.tar.gz to 198.51.100.77",
        ],
        font_pt=8.3,
        space_after_pt=2.2,
    )
    add_card(
        s24, 0.48, 4.84, 12.37, 2.02,
        "Mengapa Korelasi Multi-Log & Inotify Bersifat Mutlak (Teori Volatilitas)",
        [
            "Kegagalan Deteksi Tunggal: Pemeriksaan folder /var/www/html/assets/ atau docker diff pasca-insiden tidak menemukan arsip tersebut karena telah dihapus di 10:36:28.",
            "Pembuktian Utuh: Penggabungan audit_fs.jsonl (ukuran 525 byte), access.log (198.51.100.77, HTTP 200, curl/8.5.0), dan syslog membuktikan pencurian data.",
        ],
        fill_rgb=LIGHT_RED,
        accent_rgb=RED,
        font_pt=11.0,
        space_after_pt=4.5,
        icon_kind="alert",
    )
    add_footer(s24, 24, total)

    # =========================================================================
    # SLIDE 25: Diagram 2 Kronologi Serangan 7 Fase (Unified Master)
    # =========================================================================
    add_diagram_slide(
        prs, blank_layout,
        "02_kronologi_serangan_7_fase.png",
        "Rekonstruksi Kronologi Serangan 7 Fase (2026-12-17 10:36 WIB)",
        "DIAGRAM 2", NAVY, "clock", 25, total,
    )

    # =========================================================================
    # SLIDE 26: Tahap 6A — Rekonstruksi Timeline Insiden Lengkap
    # =========================================================================
    s26 = prs.slides.add_slide(blank_layout)
    add_header(s26, "Tahap 6A: Rekonstruksi Timeline Insiden & Pemetaan MITRE ATT&CK", "TAHAP 6A", badge_color=NAVY, icon_kind="clock")
    add_styled_table(
        s26,
        0.48, 1.18, 12.37, 5.60,
        ["Waktu (WIB)", "Sumber Log", "Aktor / IP", "Temuan Aktivitas Terkorelasi", "Fase (MITRE ATT&CK)"],
        [
            ["10:36:17", "auth / access / syslog", "192.168.10.x (sysadmin)", "Login publickey, sudo status web, GET /index.html & /about.html", "Baseline"],
            ["10:36:18", "auth.log, syslog, access", "203.0.113.45 (websvc)", "2x Failed password, session 48 websvc; probing /admin-console & /.env", "Initial Access (T1078)"],
            ["10:36:19-21", "audit_fs.jsonl & syslog", "lokal (host)", "Defacement index.html; ubah server.conf; chmod 777; DELETE about.html", "Impact / Tamper (T1565)"],
            ["10:36:21-22", "access, audit_fs, syslog", "203.0.113.45 / lokal", "GET .maint_note.txt; mtime->2026-11-17; potong auth.log (693->586B)", "Defense Evasion (T1070)"],
            ["10:36:23-24", "audit_fs, access, syslog", "192.168.10.21 / .45", "Injeksi assets/app.js (327B); hapus /admin-console & sisip kube-probe", "Supply-Chain / Evasion"],
            ["10:36:25-26", "auth.log, audit_fs, syslog", "192.168.10.88 (sysadmin)", "sudo cp ke .staging_insider/, ubah notes.txt & .bashrc; insider-audit", "Privilege Abuse (T1005)"],
            ["10:36:26-28", "audit_fs, access, syslog", "198.51.100.77 / lokal", "SSH key & .cron_sync_job; .backup_bundle.tar.gz GET (200) -> DELETE", "Persist & Exfil (T1041)"],
        ],
        col_widths_in=[1.15, 2.05, 2.25, 4.92, 2.00],
        font_pt=9.0,
        mono_cols={0, 1, 2},
    )
    add_footer(s26, 26, total)

    # =========================================================================
    # SLIDE 27: Tahap 6B — Matriks Temuan Berkas Web & Konfigurasi
    # =========================================================================
    s27 = prs.slides.add_slide(blank_layout)
    add_header(s27, "Tahap 6B: Matriks Temuan Berkas Web (/var/www) & Konfigurasi (/etc/app)", "TAHAP 6B", badge_color=RED, icon_kind="doc")
    add_styled_table(
        s27,
        0.48, 1.18, 12.37, 5.60,
        ["Path Berkas", "Status", "Hash SHA-256 (Baseline -> Akhir)", "Anomali Metadata & Dampak"],
        [
            ["/var/www/html/index.html", "C", "114957f1... -> f9e2a53a... (FAILED)", "mode=644, 300B; konten portal diganti pesan pemeliharaan"],
            ["/var/www/html/about.html", "D", "bb4fb98a... -> HILANG", "Terhapus pada 10:36:21 (event DELETE di audit_fs.jsonl)"],
            ["/var/www/html/.maint_note.txt", "A", "Baru -> da646b42...", "mtime=2026-11-17 vs ctime=2026-12-17 (timestomping 30 hari)"],
            ["/var/www/html/assets/app.js", "C", "fd0f68dd... -> bad11998... (FAILED)", "mode=644, 327B; injeksi skrip ke https://198.51.100.77/collect"],
            ["/var/www/html/assets/.backup_bundle.tar.gz", "Transient", "Arsip 525B -> DIHAPUS", "Dibuat 10:36:27, diunduh 198.51.100.77 (200), hapus 10:36:28"],
            ["/etc/app/server.conf", "C", "514030d4... -> dfc1fac3... (FAILED)", "mode=644, 143B; allow_remote_debug=true & log_level=DEBUG"],
            ["/etc/app/accounts.conf", "C", "e4c086d3... (Isi OK)", "mode=777 (ATTRIB 10:36:20); izin diubah world-writable"],
            ["/etc/app/.cron_sync_job", "A", "Baru -> f3946d90...", "mode=755, 109B; skrip cron persistensi akun layanan websvc"],
        ],
        col_widths_in=[3.75, 0.90, 3.30, 4.42],
        font_pt=8.9,
        mono_cols={0, 1, 2},
    )
    add_footer(s27, 27, total)

    # =========================================================================
    # SLIDE 28: Tahap 6C — Matriks Temuan Berkas Pengguna (/home/sysadmin)
    # =========================================================================
    s28 = prs.slides.add_slide(blank_layout)
    add_header(s28, "Tahap 6C: Matriks Temuan Berkas Pengguna (/home/sysadmin) & Laporan", "TAHAP 6C", badge_color=NAVY, icon_kind="doc")
    add_styled_table(
        s28,
        0.48, 1.18, 12.37, 3.85,
        ["Path Berkas", "Status", "Hash SHA-256 (Baseline -> Akhir)", "Anomali Metadata & Dampak"],
        [
            ["/home/sysadmin/.profile_backup", "A", "Baru -> e45f1c0a...", "mode=644, 91B; setel HISTCONTROL=ignoreboth & PATH /var/tmp/.bin"],
            ["/home/sysadmin/notes.txt", "C", "1afe2aaf... -> 9c7987df... (FAILED)", "mode=644, 234B; catatan internal ke .staging_insider"],
            ["/home/sysadmin/.bashrc", "C", "2e327463... -> b6b820c3... (FAILED)", "mode=644, 210B; penambahan alias pkg_cfg (/etc/app)"],
            ["/home/sysadmin/.staging_insider/*", "A", "accounts (e4c086d3) & server (dfc1fac3)", "dir=755, accounts=600, server=644; salinan via sudo cp"],
            ["/home/sysadmin/.ssh/authorized_keys", "A", "Baru -> 40188442...", "dir=700, file=600, 107B; kunci ops-recovery@203.0.113.45"],
        ],
        col_widths_in=[3.65, 0.85, 3.40, 4.47],
        font_pt=9.0,
        mono_cols={0, 1, 2},
    )
    add_card(
        s28, 0.48, 5.18, 12.37, 1.68,
        "Dokumentasi Laporan Investigasi Resmi 10 Bagian (Word & PDF)",
        [
            "Berkas Laporan Lengkap: Seluruh temuan rinci (hash SHA-256 penuh, korelasi 7 fase, analisis anti-forensik, IoC & daftar periksa pemulihan) terdokumentasi di Laporan_Hasil_Temuan.docx dan Laporan_Hasil_Temuan.pdf.",
            "Verifikasi Custody Bukti: sha256sum -c evidence_acquired/evidence_custody.sha256 (seluruh 4 paket log berstatus OK).",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=10.9,
        space_after_pt=4.0,
        icon_kind="check",
    )
    add_footer(s28, 28, total)

    # =========================================================================
    # SLIDE 29: Tahap 7A — Katalog Indikator Kompromi (IoC)
    # =========================================================================
    s29 = prs.slides.add_slide(blank_layout)
    add_header(s29, "Tahap 7A: Katalog Indikator Kompromi (Indicators of Compromise)", "TAHAP 7A", badge_color=RED, icon_kind="alert")
    add_styled_table(
        s29,
        0.48, 1.18, 12.37, 5.60,
        ["Kategori IoC", "Nilai Indikator / Artefak", "Temuan Korelasi Forensik", "Risiko"],
        [
            ["IP Eksternal (Akses)", "203.0.113.45", "Brute-force & akses SSH websvc, probing 404, GET .maint_note & app.js", "Kritis"],
            ["IP Eksternal (Exfil)", "198.51.100.77", "Endpoint telemetry assets/app.js & pengunduh .backup_bundle.tar.gz", "Kritis"],
            ["IP Internal Anomali", "192.168.10.88", "Akses SSH sysadmin di luar IP rutin .15 & eksekusi sudo cp konfigurasi", "Tinggi"],
            ["Akun Terkompromi", "websvc & sysadmin", "websvc (SSH password + cron) & sysadmin (sudo + SSH authorized_keys)", "Kritis"],
            ["User-Agent Anomali", "python-requests/2.31.0, curl/8.5.0, kube-probe/1.28", "Probing otomatis, eksfiltrasi arsip, & entri palsu 127.0.0.1 access.log", "Tinggi"],
            ["Artefak Persistensi", ".ssh/authorized_keys, .cron_sync_job", "Kunci Ed25519 ops-recovery, cron 15 menitan & .staging_insider", "Kritis"],
            ["Anomali Log/MACB", "auth.log (586B), .maint_note.txt", "Pemotongan log (log-watchdog) & timestomping mtime -30 hari", "Tinggi"],
        ],
        col_widths_in=[2.15, 3.45, 5.67, 1.10],
        font_pt=8.9,
        mono_cols={1},
    )
    add_footer(s29, 29, total)

    # =========================================================================
    # SLIDE 30: Tahap 7B — Mitigasi Segera (2x2 Card Grid)
    # =========================================================================
    s30 = prs.slides.add_slide(blank_layout)
    add_header(s30, "Tahap 7B: Mitigasi Segera (Containment & Eradication)", "TAHAP 7B", badge_color=AMBER, icon_kind="shield")
    add_card(
        s30, 0.48, 1.18, 6.02, 2.70,
        "1. Isolasi Jaringan & Blokir IP",
        [
            "Blokir Egress & Ingress: Terapkan aturan firewall drop untuk IP 203.0.113.45 dan 198.51.100.77.",
            "Putus Sesi Aktif: Akhiri sesi SSH websvc serta karantina akses workstation 192.168.10.88.",
        ],
        fill_rgb=LIGHT_AMBER,
        accent_rgb=AMBER,
        font_pt=11.2,
        icon_kind="alert",
    )
    add_card(
        s30, 0.48, 4.08, 6.02, 2.74,
        "2. Penutupan Akses & Konfigurasi",
        [
            "Cabut Password SSH websvc: Nonaktifkan login interaktif dan password SSH pada seluruh akun layanan.",
            "Matikan Remote Debug: Kembalikan allow_remote_debug=false dan log_level=INFO di server.conf.",
        ],
        fill_rgb=WHITE,
        accent_rgb=AMBER,
        font_pt=11.2,
        icon_kind="shield",
    )
    add_card(
        s30, 6.83, 1.18, 6.02, 2.70,
        "3. Eradikasi Artefak Persistensi",
        [
            "Hapus Pintu Belakang: Hapus .ssh/authorized_keys tidak sah, /etc/app/.cron_sync_job, dan .profile_backup.",
            "Bersihkan Staging & Web: Hapus .staging_insider/ dan .maint_note.txt; pulihkan index.html, about.html, app.js.",
        ],
        fill_rgb=LIGHT_RED,
        accent_rgb=RED,
        font_pt=11.2,
        icon_kind="alert",
    )
    add_card(
        s30, 6.83, 4.08, 6.02, 2.74,
        "4. Perbaikan Izin & Rotasi Kredensial",
        [
            "Normalisasi Mode Izin: Kembalikan izin /etc/app/accounts.conf dari chmod 777 menjadi chmod 644.",
            "Rotasi Penuh Kredensial: Ganti seluruh password, sync_token, dan kunci SSH karena konfigurasi sempat terunduh.",
        ],
        fill_rgb=WHITE,
        accent_rgb=RED,
        font_pt=11.2,
        icon_kind="check",
    )
    add_footer(s30, 30, total)

    # =========================================================================
    # SLIDE 31: Tahap 7C — Strategi Hardening Jangka Panjang (2x2 Card Grid)
    # =========================================================================
    s31 = prs.slides.add_slide(blank_layout)
    add_header(s31, "Tahap 7C: Strategi Hardening Jangka Panjang (Prevention & SIEM)", "TAHAP 7C", badge_color=NAVY, icon_kind="shield")
    add_card(
        s31, 0.48, 1.18, 6.02, 2.70,
        "1. File Integrity Monitoring & Web SRI",
        [
            "FIM Real-Time: Aktifkan audit SHA-256 berkala pada /var/www/html, /etc/app, dan /home/sysadmin.",
            "Subresource Integrity (SRI): Pasang hash integritas & CSP pada aset app.js untuk mencegah injeksi JS.",
        ],
        fill_rgb=LIGHT_NAVY,
        accent_rgb=NAVY,
        font_pt=11.2,
        icon_kind="shield",
    )
    add_card(
        s31, 0.48, 4.08, 6.02, 2.74,
        "2. Kontrol Akses & Least-Privilege Sudo",
        [
            "Wajib MFA & Bastion: Terapkan MFA pada sysadmin dan batasi SSH hanya dari subnet manajemen resmi.",
            "Pembatasan Sudo: Terapkan whitelist perintah sudo spesifik serta proteksi read-only pada web root.",
        ],
        fill_rgb=WHITE,
        accent_rgb=NAVY,
        font_pt=11.2,
        icon_kind="check",
    )
    add_card(
        s31, 6.83, 1.18, 6.02, 2.70,
        "3. Sentralisasi Log Append-Only (WORM)",
        [
            "SIEM Real-Time: Kirim auth.log, access.log, syslog, dan audit_fs.jsonl langsung ke server log terpisah.",
            "Prinsip WORM (Write-Once-Read-Many): Mode append-only mencegah pelaku lokal memotong riwayat insiden.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=11.2,
        icon_kind="doc",
    )
    add_card(
        s31, 6.83, 4.08, 6.02, 2.74,
        "4. Aturan Korelasi & Deteksi Dini",
        [
            "Alert Sabotase & MACB: Trigger alarm saat ukuran log menyusut, chmod 777, atau mtime != ctime.",
            "Deteksi Egress Arsip: Blokir unduhan berkas .tar.gz/.zip dari direktori web menuju IP eksternal tak dikenal.",
        ],
        fill_rgb=WHITE,
        accent_rgb=TEAL,
        font_pt=11.2,
        icon_kind="alert",
    )
    add_footer(s31, 31, total)

    # =========================================================================
    # SLIDE 32: Tahap 8 — Prosedur Pemulihan Bersih & Verifikasi Ulang
    # =========================================================================
    s32 = prs.slides.add_slide(blank_layout)
    add_header(s32, "Tahap 8: Prosedur Pemulihan Bersih & Output Verifikasi Akhir", "TAHAP 8", badge_color=TEAL, icon_kind="check")
    add_card(
        s32, 0.48, 1.14, 12.37, 1.30,
        "Langkah Penutupan Insiden & Validasi Sebelum Produksi Dibuka Kembali",
        [
            "Validasi Integritas Akhir: Pulihkan host dari image baseline bersih, bersihkan artefak sementara, dan pastikan 7 berkas kritis berstatus OK serta layanan HTTP 200 OK.",
        ],
        fill_rgb=LIGHT_TEAL,
        accent_rgb=TEAL,
        font_pt=11.2,
        space_after_pt=2.5,
        icon_kind="check",
    )
    add_code_box(
        s32, 0.48, 2.58, 6.02, 4.28,
        "Perintah Manual Pemulihan & Verifikasi Ulang",
        [
            "docker compose down -v --remove-orphans -t 1",
            "rm -rf evidence_acquired",
            "docker compose up -d",
            "docker ps --filter \"name=forensik-server\"",
            "docker exec forensik-server \\",
            "  sha256sum -c /var/lib/baseline/hashes.sha256",
            "curl -sI http://127.0.0.1:8088/index.html | head -n 1",
        ],
        font_pt=9.2,
        space_after_pt=4.0,
    )
    add_code_box(
        s32, 6.72, 2.58, 6.13, 4.28,
        "Output Verifikasi Bersih Pasca-Remediasi (7x OK)",
        [
            "NAMES             STATUS            PORTS",
            "forensik-server   Up <1s            127.0.0.1:8088->8080/tcp",
            "",
            "/etc/app/accounts.conf: OK",
            "/etc/app/server.conf: OK",
            "/home/sysadmin/.bashrc: OK",
            "/home/sysadmin/notes.txt: OK",
            "/var/www/html/about.html: OK",
            "/var/www/html/assets/app.js: OK",
            "/var/www/html/index.html: OK",
            "HTTP/1.0 200 OK",
        ],
        font_pt=9.1,
        space_after_pt=2.5,
    )
    add_footer(s32, 32, total)

    prs.save(output_path)
    print(f"[OK] Presentasi PPT {total} slide dibuat: {output_path}")


if __name__ == "__main__":
    build_presentation(PPT_OUT)
