# Forensic 20 — Opsi A: Analisis Kasus Kecelakaan Autonomous Vehicle (Uber ATG Tempe, 2018)

Folder ini berisi seluruh berkas pengerjaan tugas individu **Pertemuan 20: Autonomous Vehicle Forensics (Opsi A — Analisis Kasus)**.

## Struktur Berkas

| Berkas | Deskripsi |
| :--- | :--- |
| `Laporan_Forensic20_OpsiA_AV_Forensics.md` | Laporan analisis kasus lengkap format Markdown |
| `Laporan_Forensic20_OpsiA_AV_Forensics.docx` | Laporan analisis kasus lengkap format Microsoft Word (siap kumpul) |
| `timeline_rekonstruksi_forensik.png` | Diagram rekonstruksi *timeline* forensik multi-jalur (`T-5,6s` s.d. `T+0,7s`) berdasarkan NTSB/HAR-19/03 |
| `matriks_faktor_penyebab.png` | Diagram analisis faktor penyebab 5 lapis (*Swiss-Cheese Model*) |
| `generate_timeline_chart.py` | Skrip Python pembuat kedua diagram forensik di atas |

## Cara Membuat Ulang Visualisasi

```powershell
python generate_timeline_chart.py
```
