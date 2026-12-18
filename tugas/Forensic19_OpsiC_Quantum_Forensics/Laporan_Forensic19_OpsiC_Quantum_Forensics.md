# Laporan Tugas Individu — Digital Forensic (Pertemuan 19: Quantum Forensics)

**Opsi C: Implementasi Sederhana Post-Quantum Cryptography (Kyber / ML-KEM dengan `liboqs`)**

| Keterangan | Detail |
| :--- | :--- |
| **Mata Kuliah** | Digital Forensic |
| **Pertemuan / Topik** | Pertemuan 19 — Quantum Forensics |
| **Dosen Pengampu** | Dr. Arya Adhyaksa Waskita (Universitas Pamulang) |
| **Pilihan Tugas** | **Opsi C — Implementasi Sederhana** |
| **Lingkungan Eksekusi** | Windows x64, Python 3.14.0, `liboqs` 0.17.0, `liboqs-python` 0.17.0, `cryptography` 51.0.1 |
| **Cakupan Tugas** | 1. Instalasi `liboqs` · 2. Implementasi Kyber Key Exchange sederhana · 3. Perbandingan ukuran kunci dengan RSA-2048 dan ECC-256 |

---

## 1. Pendahuluan dan Latar Belakang

Perkembangan komputasi kuantum menghadirkan ancaman fundamental terhadap kriptografi kunci publik klasik yang selama ini menopang kerahasiaan data, komunikasi TLS/SSL, tanda tangan digital barang bukti, dan *chain of custody* dalam investigasi forensik digital:

- **Shor's Algorithm** mampu memecahkan masalah faktorisasi bilangan prima besar (**RSA-2048**) serta *Elliptic Curve Discrete Logarithm Problem* (**ECC-256 / secp256r1 / secp256k1**) dalam waktu polinomial ketika *Cryptanalytically Relevant Quantum Computer* (CRQC) tersedia.
- **Grover's Algorithm** mempercepat pencarian *brute-force* terhadap fungsi hash dan enkripsi simetris secara kuadratik (dari $2^n$ menjadi $2^{n/2}$), sehingga migrasi ke AES-256 dan SHA-512 sangat dianjurkan.
- **Harvest Now, Decrypt Later (HNDL)** menjadi ancaman langsung bagi praktisi forensik: data atau arsip barang bukti terenkripsi yang disadap atau disimpan saat ini dengan RSA/ECC dapat didekripsi secara retroaktif di masa depan.

Sebagai solusi, **NIST** telah menstandarisasi algoritma **Post-Quantum Cryptography (PQC)** pada tahun 2024 melalui **FIPS 203**, yaitu **ML-KEM** (*Module-Lattice-Based Key-Encapsulation Mechanism*) yang berasal dari **CRYSTALS-Kyber**. Keamanan ML-KEM/Kyber bertumpu pada masalah matematis *Module Learning With Errors* (**Module-LWE**) yang tahan terhadap serangan komputer klasik maupun kuantum.

Pada tugas **Opsi C** ini dilakukan:
1. Instalasi dan verifikasi library **Open Quantum Safe (`liboqs`)** beserta *binding* Python (`liboqs-python`).
2. Implementasi protokol **Kyber / ML-KEM Key Exchange** secara end-to-end beserta contoh proteksi manifest bukti digital menggunakan **AES-256-GCM**.
3. Pengukuran empiris dan perbandingan ukuran kunci, ukuran *ciphertext*, *wire overhead*, serta waktu eksekusi antara **Kyber / ML-KEM (512, 768, 1024)** dengan **RSA-2048** dan **ECC-256 (P-256 & X25519)**.

---

## 2. Instalasi dan Verifikasi `liboqs`

### 2.1. Instalasi pada Lingkungan Windows x64 (Digunakan pada Pengujian)

Pada lingkungan Windows x64 (Python 3.14.0), instalasi dilakukan dalam dua tahap:

1. **Instalasi binding Python (`liboqs-python`) dan pustaka kriptografi klasik (`cryptography`):**
   ```powershell
   pip install liboqs-python cryptography
   ```
   Versi terpasang: `liboqs-python 0.17.0` dan `cryptography 51.0.1`.

2. **Pemasangan pustaka native C `liboqs` (`oqs.dll` versi 0.17.0) dan verifikasi integritas SHA-256:**
   - Binary resmi lintas-platform untuk `liboqs 0.17.0` (`liboqs-0.17.0-windows-x64.zip`) diunduh dan diverifikasi kecocokan *checksum*-nya terhadap berkas `SHA256SUMS.txt`:
     - **SHA-256 Terhitung**: `0c0465131a2d811dafc4be2a1751f3de32d4fa76e1b9453d049b971048bd68f0`
     - **Status Verifikasi**: **VALID (`True`)**
   - Diekstrak ke direktori lokal `liboqs_bin/` (`bin/oqs.dll`, `include/oqs/`, `lib/oqs.lib`) dan diarahkan melalui variabel lingkungan `OQS_INSTALL_PATH`.

3. **Verifikasi aktifnya mekanisme Kyber & ML-KEM:**
   ```text
   liboqs version        : 0.17.0
   liboqs-python version : 0.17.0
   Kyber / ML-KEM aktif  : ['Kyber512', 'Kyber768', 'Kyber1024',
                            'ML-KEM-512', 'ML-KEM-768', 'ML-KEM-1024']
   ```

### 2.2. Referensi Instalasi dari Source Code (Linux / macOS — Sesuai Slide 27)

Untuk lingkungan berbasis Linux/macOS dengan toolchain CMake & GCC/Clang, `liboqs` dapat dikompilasi langsung dari repositori resmi:
```bash
git clone https://github.com/open-quantum-safe/liboqs
cd liboqs && mkdir build && cd build
cmake -DBUILD_SHARED_LIBS=ON .. && make -j && sudo make install
./tests/test_kem ML-KEM-768
```

---

## 3. Implementasi Kyber / ML-KEM Key Exchange Sederhana

### 3.1. Alur Protokol Key Encapsulation Mechanism (KEM)

Berbeda dengan pertukaran kunci Diffie-Hellman klasik yang simetris secara interaktif, **Kyber / ML-KEM** menggunakan paradigma **KEM** tiga langkah:

```text
  Alice (Penerima / Server)                       Bob (Pengirim / Klien)
  -------------------------                       ----------------------
  1. (pk, sk) = ML_KEM.keygen()
     Kirim pk (public key)  ───────────────────►  2. (ct, ss_B) = ML_KEM.encaps(pk)
                                                     Kirim ct (ciphertext)
  3. ss_A = ML_KEM.decaps(sk, ct)  ◄───────────────
  4. Verifikasi: assert ss_A == ss_B (32-byte Shared Secret identik)
     Gunakan ss untuk enkripsi simetris AES-256-GCM terhadap bukti digital
```

### 3.2. Cuplikan Kode Implementasi (`kyber_key_exchange.py`)

Implementasi lengkap tersedia pada berkas [`kyber_key_exchange.py`](./kyber_key_exchange.py). Berikut bagian inti pertukaran kunci menggunakan API `liboqs`:

```python
with oqs.KeyEncapsulation(algorithm) as alice:
    # 1. Key Generation oleh Alice
    public_key = alice.generate_keypair()
    secret_key = alice.export_secret_key()

    # 2. Encapsulation oleh Bob menggunakan Public Key Alice
    with oqs.KeyEncapsulation(algorithm) as bob:
        ciphertext, shared_secret_bob = bob.encap_secret(public_key)

    # 3. Decapsulation oleh Alice menggunakan Secret Key miliknya
    shared_secret_alice = alice.decap_secret(ciphertext)

    # 4. Verifikasi kesesuaian shared secret (32 bytes / 256-bit)
    assert shared_secret_alice == shared_secret_bob
```

Selanjutnya, *shared secret* 256-bit hasil kesepakatan `ML-KEM-768` diturunkan menjadi kunci **AES-256-GCM** untuk menyegel *manifest* barang bukti digital (`disk_image_01.E01` beserta hash `SHA-512`) guna menjamin kerahasiaan dan integritas forensik dari serangan HNDL.

### 3.3. Hasil Eksekusi Nyata

Rekaman lengkap keluaran eksekusi tersimpan di [`output_eksekusi.txt`](./output_eksekusi.txt). Ringkasan hasil uji keempat varian Kyber/ML-KEM:

| Algoritma | NIST Level | IND-CCA | Public Key | Secret Key | Ciphertext | Shared Secret | Status Verifikasi |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Kyber768** *(Draft R3)* | Level 3 | `True` | 1.184 B | 2.400 B | 1.088 B | 32 B | **COCOK 100%** |
| **ML-KEM-512** *(FIPS 203)* | Level 1 | `True` | 800 B | 1.632 B | 768 B | 32 B | **COCOK 100%** |
| **ML-KEM-768** *(FIPS 203)* | Level 3 | `True` | 1.184 B | 2.400 B | 1.088 B | 32 B | **COCOK 100%** |
| **ML-KEM-1024** *(FIPS 203)* | Level 5 | `True` | 1.568 B | 3.168 B | 1.568 B | 32 B | **COCOK 100%** |

Pada pengujian proteksi bukti forensik (`ML-KEM-768 + AES-256-GCM`), proses enkripsi *manifest chain of custody* menghasilkan *ciphertext + authentication tag* berukuran **196 bytes** dan dekripsi beserta validasi tag autentikasi GCM dinyatakan **VALID (COCOK 100%)**.

---

## 4. Perbandingan Ukuran Kunci & Performa: Kyber (ML-KEM) vs RSA-2048 vs ECC-256

Skrip [`compare_key_sizes.py`](./compare_key_sizes.py) membangkitkan pasangan kunci nyata dan menjalankan benchmark pertukaran kunci (200 iterasi untuk ML-KEM & ECC-256; 20 iterasi untuk RSA-2048) untuk menghasilkan data terukur pada [`perbandingan_ukuran_key.csv`](./perbandingan_ukuran_key.csv) dan [`hasil_benchmark.json`](./hasil_benchmark.json).

### 4.1. Tabel Perbandingan Ukuran Kunci, Ciphertext, dan Kecepatan

| Algoritma | Kategori & Basis Matematika | Tahan Kuantum? | Public Key (Raw / DER) | Private Key (Raw / DER) | Ciphertext / Payload Pertukaran | Total *Wire* (PubKey + Payload) | Shared Secret | Rata-rata Waktu Total |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **ML-KEM-512** *(Kyber-512)* | PQC — Module-LWE (NIST Lv 1) | **Ya** | 800 B | 1.632 B | 768 B | 1.568 B | 32 B | **0,1551 ms** |
| **ML-KEM-768** *(Kyber-768)* | PQC — Module-LWE (NIST Lv 3) | **Ya** | **1.184 B** | **2.400 B** | **1.088 B** | **2.272 B** | 32 B | **0,2103 ms** |
| **ML-KEM-1024** *(Kyber-1024)* | PQC — Module-LWE (NIST Lv 5) | **Ya** | **1.568 B** | **3.168 B** | **1.568 B** | **3.136 B** | 32 B | **0,3112 ms** |
| **RSA-2048** *(OAEP-SHA256)* | Klasik — Integer Factorization (~112-bit) | **Tidak** | 256 B / 294 B | 256 B* / 1.217 B | 256 B | 550 B | 32 B | 52,4159 ms |
| **ECC-256** *(P-256 / secp256r1)* | Klasik — Elliptic Curve DLP (128-bit) | **Tidak** | 65 B / 91 B | 32 B / 138 B | 65 B | 130 B | 32 B | 0,2706 ms |
| **ECC-256** *(X25519)* | Klasik — Montgomery ECDLP (~128-bit) | **Tidak** | 32 B / 44 B | 32 B / 48 B | 32 B | 64 B | 32 B | 0,4180 ms |

*\*Catatan: Pada RSA-2048, ukuran modulus mentah adalah 256 bytes (2048 bit), sedangkan format standar penyimpanan PKCS#8 DER memuat komponen CRT $(n, e, d, p, q, d_p, d_q, q^{-1})$ sebesar 1.217 bytes dan SubjectPublicKeyInfo DER sebesar 294 bytes. Pada ECC P-256, titik publik tidak terkompresi berukuran 65 bytes (33 bytes terkompresi).*

### 4.2. Visualisasi Perbandingan Ukuran Kunci & Kecepatan

![Perbandingan Ukuran Kunci & Ciphertext](./grafik_perbandingan_ukuran_key.png)

![Perbandingan Waktu Total Key Exchange](./grafik_perbandingan_kecepatan.png)

### 4.3. Analisis Kritis Hasil Perbandingan

1. **Trade-off Utama PQC adalah Ukuran Kunci dan Bandwidth (*Wire Overhead*):**
   - **ML-KEM-768** (rekomendasi standar NIST Level 3) memiliki *public key* **1.184 bytes**:
     - **4,03× lebih besar** dibanding *public key* RSA-2048 DER (294 bytes).
     - **18,22× lebih besar** dibanding *public key* ECC P-256 mentah (65 bytes).
     - **37,00× lebih besar** dibanding *public key* ECC X25519 mentah (32 bytes).
   - **ML-KEM-1024** (NIST Level 5) memiliki *public key* **1.568 bytes**, yakni **49,00× lebih besar** dibanding X25519 (32 bytes) — temuan ini konsisten persis dengan angka referensi pada materi perkuliahan Slide 20 (*"Kyber: 1568 bytes vs ECC: 32 bytes"*).
   - Total data yang dikirim lewat jaringan (*wire bytes* = `public_key + ciphertext`) meningkat dari **64 bytes (X25519)** dan **130 bytes (P-256)** menjadi **2.272 bytes (ML-KEM-768)** atau **3.136 bytes (ML-KEM-1024)**.

2. **Kecepatan Komputasi Kyber / ML-KEM Sangat Unggul terhadap RSA-2048:**
   - Meskipun ukuran kuncinya lebih besar, operasi aritmetika polinomial berbasis *Number Theoretic Transform* (NTT) pada ML-KEM sangat efisien pada CPU modern.
   - Rata-rata total waktu pertukaran kunci **ML-KEM-768 (0,2103 ms)** tercatat **249,2× lebih cepat** dibanding **RSA-2048 (52,4159 ms)** yang membutuhkan pencarian bilangan prima besar saat *key generation*.
   - Bahkan dibanding ECDH klasik pada Python/OpenSSL, kecepatan ML-KEM-768 (0,2103 ms) setara dan sedikit lebih cepat daripada ECC P-256 (0,2706 ms) dan X25519 (0,4180 ms).

3. **Ukuran *Shared Secret* Tetap Kompatibel (32 Bytes / 256-bit):**
   - Seluruh varian ML-KEM menghasilkan *shared secret* tetap sebesar **32 bytes**, sama persis dengan output ECDH-256 sehingga dapat langsung diintegrasikan ke lapisan enkripsi simetris **AES-256-GCM** atau **ChaCha20-Poly1305** tanpa mengubah arsitektur enkripsi data.

---

## 5. Implikasi bagi Praktik Digital Forensics

Berdasarkan hasil eksperimen di atas dan materi Pertemuan 19, migrasi dari RSA/ECC ke Kyber/ML-KEM membawa beberapa implikasi strategis bagi forensik digital:

1. **Forensik Jaringan & Analisis PCAP (TLS 1.3 Hybrid):**
   Karena ukuran *ClientHello* dan *ServerHello* pada pertukaran kunci hibrida (misalnya `X25519MLKEM768` di Chrome/Cloudflare/OpenSSL 3.5+) melampaui satu paket MTU Ethernet standar (1.500 bytes), *handshake* TLS kini sering terfragmentasi ke beberapa segmen TCP. Alat forensik jaringan (Wireshark, Zeek, Suricata) harus diperbarui agar mampu mem-parsing *extension* ML-KEM dan tidak salah mengklasifikasikan *ClientHello* berukuran besar sebagai anomali.
2. **Arsip Barang Bukti Jangka Panjang (*Long-Term Evidence Archiving*):**
   Barang bukti digital yang memiliki masa retensi hukum 10–30 tahun sangat rentan terhadap serangan **Harvest Now, Decrypt Later (HNDL)**. Arsip *disk image* (`.E01`, `.AFF4`) dan dokumen *chain of custody* harus mulai dienkripsi ulang menggunakan skema hibrida (`X25519 + ML-KEM-768`) bersama `AES-256-GCM` dan integritas hash `SHA-512` (atau `SHA3-512`).
3. **Alokasi Penyimpanan & *Key Management* Forensik:**
   *Secret key* ML-KEM-768 berukuran **2.400 bytes** (vs 32 bytes pada ECC-256), sehingga *Hardware Security Module* (HSM), *smart card*, dan sistem manajemen kunci laboratorium forensik perlu memastikan kapasitas memori dan dukungan *crypto-agility* agar penggantian algoritma dapat dilakukan tanpa perombakan arsitektur besar.

---

## 6. Kesimpulan

1. Pustaka **Open Quantum Safe (`liboqs` 0.17.0)** dan wrapper **`liboqs-python` 0.17.0** berhasil diinstal, diverifikasi keutuhannya melalui hash SHA-256, dan diuji secara aktif untuk mekanisme `Kyber768` serta standar NIST FIPS 203 (`ML-KEM-512`, `ML-KEM-768`, `ML-KEM-1024`).
2. Implementasi pertukaran kunci **Kyber / ML-KEM** antara Alice dan Bob berjalan dengan verifikasi kesesuaian *shared secret* **100% berhasil**, dan terbukti siap dipakai untuk menyegel *manifest* bukti digital dengan **AES-256-GCM**.
3. Perbandingan empiris membuktikan bahwa meskipun ukuran *public key* ML-KEM-768 (**1.184 B**) dan ML-KEM-1024 (**1.568 B**) jauh lebih besar dibandingkan RSA-2048 (**294 B DER**) dan ECC-256 (**32–65 B raw**), waktu eksekusi pertukaran kunci ML-KEM-768 (**0,2103 ms**) justru **249× lebih cepat** dibanding RSA-2048 (**52,4159 ms**) dan setara dengan ECC-256, sehingga sangat layak diadopsi secara hibrida sejak sekarang untuk menghadapi era pasca-kuantum.

---

## Daftar Pustaka

1. Waskita, A. A. (2026). *Digital Forensic — Pertemuan 19: Quantum Forensics*. Universitas Pamulang.
2. National Institute of Standards and Technology (NIST). (2024). *FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM)*. U.S. Department of Commerce.
3. Open Quantum Safe Project. (2026). *liboqs (v0.17.0) & liboqs-python: C Library for Quantum-Resistant Cryptographic Algorithms*. https://openquantumsafe.org / https://github.com/open-quantum-safe/liboqs
4. Bos, J., Ducas, L., Kiltz, E., Lepoint, T., Lyubashevsky, V., Schanck, J. M., Schwabe, P., Seiler, G., & Stehlé, D. (2018). *CRYSTALS-Kyber: A CCA-Secure Module-Lattice-Based KEM*. IEEE European Symposium on Security and Privacy (EuroS&P).
