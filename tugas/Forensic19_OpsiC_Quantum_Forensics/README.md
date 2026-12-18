# Forensic 19 — Opsi C: Implementasi Sederhana Kyber (ML-KEM) dengan `liboqs`

Folder ini berisi seluruh berkas pengerjaan tugas individu **Pertemuan 19: Quantum Forensics (Opsi C — Implementasi Sederhana)**.

## Struktur Berkas

| Berkas / Folder | Deskripsi |
| :--- | :--- |
| `Laporan_Forensic19_OpsiC_Quantum_Forensics.md` | Laporan lengkap format Markdown |
| `Laporan_Forensic19_OpsiC_Quantum_Forensics.docx` | Laporan lengkap format Microsoft Word (siap kumpul) |
| `kyber_key_exchange.py` | Implementasi Kyber / ML-KEM Key Exchange (`liboqs`) + demo enkripsi bukti digital AES-256-GCM |
| `compare_key_sizes.py` | Benchmark ukuran kunci, ciphertext, wire overhead, & kecepatan (ML-KEM vs RSA-2048 vs ECC-256) |
| `output_eksekusi.txt` | Log hasil eksekusi nyata kedua skrip |
| `perbandingan_ukuran_key.csv` | Tabel hasil benchmark dalam format CSV |
| `hasil_benchmark.json` | Data benchmark lengkap dalam format JSON |
| `grafik_perbandingan_ukuran_key.png` | Grafik perbandingan ukuran Public Key, Private Key, dan Ciphertext |
| `grafik_perbandingan_kecepatan.png` | Grafik perbandingan waktu total pertukaran kunci (ms) |
| `liboqs_bin/` | Binary `liboqs 0.17.0` (Windows x64 `bin/oqs.dll`, header `include/oqs/`, `SHA256SUMS.txt`) |

## Cara Menjalankan Ulang

1. Pastikan dependensi Python terpasang:
   ```powershell
   pip install liboqs-python cryptography matplotlib numpy
   ```
2. Jalankan simulasi Kyber / ML-KEM Key Exchange:
   ```powershell
   python kyber_key_exchange.py
   ```
3. Jalankan benchmark perbandingan ukuran kunci & performa:
   ```powershell
   python compare_key_sizes.py
   ```

> **Catatan:** Kedua skrip otomatis mendeteksi `liboqs_bin/bin/oqs.dll` melalui variabel lingkungan `OQS_INSTALL_PATH`, sehingga langsung dapat dijalankan di Windows x64 tanpa perlu kompilasi CMake ulang.
