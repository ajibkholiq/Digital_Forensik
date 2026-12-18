"""
Forensic20 - Pertemuan 20: Autonomous Vehicle Forensics (Opsi A: Analisis Kasus)
Membuat visualisasi forensik berdasarkan data resmi laporan NTSB/HAR-19/03
(Kecelakaan Uber ATG Volvo XC90 di Tempe, Arizona, 18 Maret 2018):
1. timeline_rekonstruksi_forensik.png : Rekonstruksi timeline multi-jalur (T-5.6s s.d. T+0.7s)
2. matriks_faktor_penyebab.png        : Diagram analisis faktor penyebab 5 lapis (Swiss-Cheese)
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = Path(__file__).resolve().parent


def create_timeline_chart() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12.5, 7.2), dpi=180, gridspec_kw={"height_ratios": [1.1, 1.55]}, sharex=True
    )

    # Panel 1: Profil Kecepatan Kendaraan (mph) dari EDR / ADS Log
    t_speed = [-6.0, -5.6, -4.2, -2.6, -1.5, -1.2, -0.2, 0.0, 0.7, 1.2]
    v_speed = [45.0, 45.0, 44.5, 44.0, 43.5, 43.0, 40.5, 39.0, 38.0, 26.0]

    ax1.plot(t_speed, v_speed, color="#1f4e79", linewidth=2.6, marker="o", markersize=5, label="Kecepatan Kendaraan (mph)")
    ax1.axvline(0.0, color="#c0392b", linestyle="--", linewidth=1.8, label="Impact (T = 0.0 s, 39 mph)")
    ax1.axvspan(-1.2, -0.2, color="#f39c12", alpha=0.22, label="Action Suppression Window (1.0 s)")

    ax1.annotate("Pendekatan: ~45 mph\n(Autopilot/ADS aktif)", xy=(-5.6, 45.0), xytext=(-5.8, 32),
                 arrowprops=dict(arrowstyle="->", color="#1f4e79"), fontsize=8.8, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#eaf2f8", ec="#1f4e79"))
    ax1.annotate("Impact: 39 mph\n(T = 0.0 s)", xy=(0.0, 39.0), xytext=(0.15, 43.5),
                 arrowprops=dict(arrowstyle="->", color="#c0392b"), fontsize=8.8, fontweight="bold", color="#c0392b",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#fdedec", ec="#c0392b"))
    ax1.annotate("Rem fisik baru diinjak\noleh operator (T + 0.7 s)", xy=(0.7, 38.0), xytext=(-0.25, 22.8),
                 arrowprops=dict(arrowstyle="->", color="#7d3c98"), fontsize=8.4, fontweight="bold", color="#7d3c98",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#f5eef8", ec="#7d3c98"))

    ax1.set_ylabel("Kecepatan (mph)", fontsize=10, fontweight="bold")
    ax1.set_ylim(18, 51)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(loc="lower left", fontsize=8.8, frameon=True)
    ax1.set_title(
        "Rekonstruksi Timeline Forensik Kecelakaan Uber ATG (NTSB/HAR-19/03 — Tempe, AZ, 18 Maret 2018)",
        fontsize=12.2,
        fontweight="bold",
        pad=12,
    )

    # Panel 2: Multi-track Event Reconstruction (ADS Perception vs Safety System vs Human Operator)
    ax2.set_ylim(0, 3.6)
    ax2.set_xlim(-6.2, 1.35)
    ax2.axvline(0.0, color="#c0392b", linestyle="--", linewidth=1.8)
    ax2.axvspan(-1.2, -0.2, color="#f39c12", alpha=0.18)

    # Track baselines
    tracks = [
        (2.8, "Jalur 1:\nPersepsi ADS\n(Radar & LiDAR)", "#1f4e79"),
        (1.7, "Jalur 2:\nKeputusan & AEB\n(Sistem Keselamatan)", "#d35400"),
        (0.6, "Jalur 3:\nOperator Manusia\n(Kamera Interior & Ponsel)", "#7d3c98"),
    ]
    for y, label, col in tracks:
        ax2.axhline(y, color=col, linewidth=1.2, alpha=0.35)

    ax2.set_yticks([2.8, 1.7, 0.6])
    ax2.set_yticklabels([t[1] for t in tracks], fontsize=9.2, fontweight="bold")

    # Events on Track 1 (ADS Perception)
    ads_events = [
        (-5.6, "T-5.6s\nRadar: 'Vehicle'\n(miss)", 0.34),
        (-5.2, "T-5.2s\nLiDAR: 'Other'\n(statis)", -0.44),
        (-4.2, "T-4.2s\nRe-klasifikasi:\n'Vehicle' (reset)", 0.34),
        (-2.6, "T-2.6s\nRe-klasifikasi:\n'Bicycle' (reset)", 0.34),
        (-1.5, "T-1.5s\n'Unknown'\n(statis)", -0.44),
    ]
    for t, txt, dy in ads_events:
        ax2.plot(t, 2.8, "o", color="#1f4e79", markersize=7, zorder=5)
        ax2.annotate(
            txt, xy=(t, 2.8), xytext=(t, 2.8 + dy),
            ha="center", va="center", fontsize=7.8,
            arrowprops=dict(arrowstyle="-", color="#1f4e79", lw=0.9),
            bbox=dict(boxstyle="round,pad=0.22", fc="#eaf2f8", ec="#1f4e79", lw=0.8),
        )

    # Events on Track 2 (Decision / Safety System)
    ax2.add_patch(patches.Rectangle((-6.0, 1.52), 4.8, 0.36, facecolor="#fadbd8", edgecolor="#c0392b", lw=1))
    ax2.text(-3.6, 1.7, "Volvo Factory AEB & FCW DINONAKTIFKAN oleh Uber (Mode ADS)",
             ha="center", va="center", fontsize=8.3, fontweight="bold", color="#922b21")

    ax2.add_patch(patches.Rectangle((-1.2, 1.52), 1.0, 0.36, facecolor="#f9e79f", edgecolor="#b7950b", lw=1.2))
    ax2.text(-0.7, 1.7, "Action Suppression\n(T-1.2s s.d. T-0.2s)", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#7d6608")

    ax2.plot(-0.2, 1.7, "s", color="#d35400", markersize=7, zorder=5)
    ax2.annotate("T-0.2s: Audio alert\n(terlalu lambat)", xy=(-0.2, 1.7), xytext=(0.45, 2.15),
                 ha="center", va="center", fontsize=7.9, fontweight="bold", color="#a04000",
                 arrowprops=dict(arrowstyle="->", color="#d35400"),
                 bbox=dict(boxstyle="round,pad=0.22", fc="#fef5e7", ec="#d35400"))

    # Events on Track 3 (Human Operator)
    ax2.add_patch(patches.Rectangle((-6.0, 0.42), 5.0, 0.36, facecolor="#ebdef0", edgecolor="#7d3c98", lw=1))
    ax2.text(-3.5, 0.6, "Operator menunduk melihat ponsel (streaming Hulu; 34% dari total perjalanan)",
             ha="center", va="center", fontsize=8.3, fontweight="bold", color="#512e5f")

    ax2.plot(-1.0, 0.6, "o", color="#7d3c98", markersize=7, zorder=5)
    ax2.annotate("T-1.0s: Mulai\nmelihat jalan", xy=(-1.0, 0.6), xytext=(-1.15, 1.08),
                 ha="center", va="center", fontsize=7.8,
                 arrowprops=dict(arrowstyle="->", color="#7d3c98"),
                 bbox=dict(boxstyle="round,pad=0.2", fc="#f5eef8", ec="#7d3c98"))

    ax2.plot(-0.02, 0.6, "^", color="#c0392b", markersize=8, zorder=5)
    ax2.annotate("T-0.02s: Kemudi\nbelok kiri", xy=(-0.02, 0.6), xytext=(0.55, 1.08),
                 ha="center", va="center", fontsize=7.8, fontweight="bold", color="#c0392b",
                 arrowprops=dict(arrowstyle="->", color="#c0392b"),
                 bbox=dict(boxstyle="round,pad=0.2", fc="#fdedec", ec="#c0392b"))

    ax2.plot(0.7, 0.6, "s", color="#512e5f", markersize=7, zorder=5)
    ax2.annotate("T+0.7s: Rem\ndiinjak", xy=(0.7, 0.6), xytext=(0.82, 0.2),
                 ha="center", va="center", fontsize=7.8, fontweight="bold", color="#512e5f",
                 arrowprops=dict(arrowstyle="->", color="#512e5f"),
                 bbox=dict(boxstyle="round,pad=0.2", fc="#f5eef8", ec="#512e5f"))

    ax2.set_xlabel("Waktu Relatif terhadap Impact (Detik)", fontsize=10, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(BASE_DIR / "timeline_rekonstruksi_forensik.png")
    plt.close()


def create_root_cause_chart() -> None:
    fig, ax = plt.subplots(figsize=(12.2, 5.2), dpi=180)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.text(
        5.3, 4.88,
        "Model Kegagalan Berlapis (Swiss-Cheese Analysis) — Kasus Uber ATG Tempe 2018",
        ha="center", va="center", fontsize=12.6, fontweight="bold", color="#1b2631",
    )

    layers = [
        ("Lapis 1\nRegulasi &\nLingkungan", "#5d6d7e",
         "• Minim pengawasan izin\n  uji AV (Arizona DOT)\n• Jalan malam gelap tanpa\n  crosswalk (jaywalking)\n• Korban terpengaruh zat\n  (temuan toksikologi)"),
        ("Lapis 2\nBudaya\nKeselamatan", "#2874a6",
         "• Tanpa Safety Management\n  System (SMS) formal\n• Pengurangan dari 2\n  menjadi 1 operator\n• Tanpa audit distraksi\n  DMS secara aktif"),
        ("Lapis 3\nDesain\nSistem AEB", "#d35400",
         "• Volvo City Safety (FCW\n  & AEB) dinonaktifkan\n• Action suppression 1,0 s\n  menahan pengereman\n• Peringatan audio baru\n  aktif pada T-0,2 s"),
        ("Lapis 4\nPersepsi AI\n(ADS Stack)", "#b03a2e",
         "• Klasifikasi berosilasi\n  (other/vehicle/bicycle)\n• Tracking history ter-reset\n  tiap ganti klasifikasi\n• Tidak ada model prediksi\n  pejalan kaki jaywalking"),
        ("Lapis 5\nFaktor\nManusia", "#7d3c98",
         "• Distraksi visual berat\n  (streaming Hulu di HP)\n• 34% durasi perjalanan\n  menunduk ke bawah\n• Automation complacency\n• Rem baru diinjak T+0,7 s"),
    ]

    x_positions = [0.22, 2.30, 4.38, 6.46, 8.54]
    box_w = 1.82

    for idx, (title, color, body) in enumerate(layers):
        x = x_positions[idx]
        # Header box
        ax.add_patch(patches.FancyBboxPatch((x, 3.55), box_w, 0.92, boxstyle="round,pad=0.05",
                                            facecolor=color, edgecolor="none"))
        ax.text(x + box_w / 2, 4.01, title, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color="white")

        # Body box
        ax.add_patch(patches.FancyBboxPatch((x, 1.32), box_w, 2.12, boxstyle="round,pad=0.05",
                                            facecolor="#f8f9f9", edgecolor=color, linewidth=1.4))
        ax.text(x + 0.08, 3.32, body, ha="left", va="top", fontsize=7.7, color="#1c2833", linespacing=1.42)

        # Arrow to next layer
        if idx < len(layers) - 1:
            ax.annotate("", xy=(x_positions[idx + 1] - 0.04, 2.40), xytext=(x + box_w + 0.04, 2.40),
                        arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=2.0, mutation_scale=13))

    # Bottom impact banner
    ax.add_patch(patches.FancyBboxPatch((0.22, 0.25), 10.14, 0.72, boxstyle="round,pad=0.06",
                                        facecolor="#c0392b", edgecolor="none"))
    ax.text(
        5.29, 0.61,
        "HASIL KEGAGALAN BERLAPIS: Tabrakan Fatal pada 39 mph (T = 0,0 s) — Kasus Fatal Pejalan Kaki Pertama Melibatkan AV",
        ha="center", va="center", fontsize=9.2, fontweight="bold", color="white",
    )

    plt.tight_layout()
    plt.savefig(BASE_DIR / "matriks_faktor_penyebab.png")
    plt.close()


if __name__ == "__main__":
    create_timeline_chart()
    create_root_cause_chart()
    print("Visualisasi forensik berhasil dibuat:")
    print("  - timeline_rekonstruksi_forensik.png")
    print("  - matriks_faktor_penyebab.png")
