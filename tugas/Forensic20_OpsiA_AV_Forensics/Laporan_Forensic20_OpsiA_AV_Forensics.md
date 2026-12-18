# Laporan Tugas Individu — Digital Forensic (Pertemuan 20: Autonomous Vehicle Forensics)

**Opsi A: Analisis Kasus Kecelakaan Kendaraan Otonom Publik — Uber ATG (Tempe, Arizona, 18 Maret 2018)**

| Keterangan | Detail |
| :--- | :--- |
| **Mata Kuliah** | Digital Forensic |
| **Pertemuan / Topik** | Pertemuan 20 — Autonomous Vehicle Forensics |
| **Dosen Pengampu** | Dr. Arya Adhyaksa Waskita (Universitas Pamulang) |
| **Pilihan Tugas** | **Opsi A — Analisis Kasus** |
| **Kasus yang Dipilih** | Tabrakan Fatal Kendaraan Uji Otonom **Uber ATG (Modified 2017 Volvo XC90)** vs Pejalan Kaki (*Elaine Herzberg*), Tempe, Arizona, 18 Maret 2018 |
| **Laporan Resmi Acuan** | **NTSB Highway Accident Report HAR-19/03** (Diadopsi 19 November 2019) & Laporan Kepolisian Tempe |
| **Cakupan Tugas** | 1. Pemilihan kecelakaan AV publik · 2. Analisis laporan tersedia · 3. Identifikasi faktor penyebab · 4. Rekomendasi forensik |

---

## 1. Profil Kasus Kecelakaan AV Publik yang Dipilih

Kasus yang dipilih adalah kecelakaan fatal yang melibatkan kendaraan uji otonom milik **Uber Technologies, Inc. — Advanced Technologies Group (ATG)** di **Tempe, Arizona, Amerika Serikat pada 18 Maret 2018 sekitar pukul 21.58 MST**. Kasus ini merupakan **kecelakaan fatal pertama di dunia yang melibatkan kendaraan berpenggerak otonom (*Automated Driving System / ADS*) terhadap pejalan kaki** dan menjadi tolok ukur penting dalam bidang *Autonomous Vehicle Forensics*.

### Ringkasan Fakta Insiden

| Atribut Insiden | Detail Terverifikasi (NTSB/HAR-19/03) |
| :--- | :--- |
| **Tanggal & Waktu** | Minggu, 18 Maret 2018, pukul ±21.58 MST (malam hari, kondisi jalan gelap) |
| **Lokasi** | North Mill Avenue (dekat persimpangan Curry Road), Tempe, Arizona, AS |
| **Kendaraan** | SUV **2017 Volvo XC90** yang dimodifikasi dengan sistem ADS eksperimental Uber ATG |
| **Tingkat Otonomi** | Pengujian *Developmental ADS* (target SAE Level 3–4 dengan *human safety operator* di kursi pengemudi) |
| **Operator Keselamatan** | Rafaela Vasquez (bertugas memantau lingkungan jalan dan siap mengambil alih kendali) |
| **Korban** | Elaine Herzberg (49 tahun), mendorong sepeda menyeberangi N. Mill Avenue di luar *crosswalk* |
| **Kecepatan Kendaraan** | Pendekatan ~**45 mph** (~72 km/jam); kecepatan saat benturan (*impact*) **39 mph** (~63 km/jam) |
| **Hasil Investigasi Hukum** | Maricopa County (2019) tidak menuntut pidana korporasi Uber (penyelesaian perdata dengan keluarga korban); pada Juli 2023, operator keselamatan mengaku bersalah atas dakwaan *endangerment* dan dijatuhi hukuman 3 tahun masa percobaan (*supervised probation*) |

Kasus Uber ATG ini sangat relevan dengan materi *Autonomous Vehicle Forensics* karena melibatkan seluruh artefak bukti modern yang dibahas pada Pertemuan 20: **LiDAR, Radar, Kamera eksternal, Kamera interior (*Driver Monitoring*), GPS/IMU, Event Data Recorder (EDR) pabrikan Volvo, serta ADS Data Logger milik vendor**.

---

## 2. Analisis Laporan Forensik yang Tersedia (NTSB/HAR-19/03)

Investigasi independen dilakukan oleh **National Transportation Safety Board (NTSB)** dalam laporan resmi *Collision Between Vehicle Controlled by Developmental Automated Driving System and Pedestrian, Tempe, Arizona, March 18, 2018* (**NTSB/HAR-19/03**, diadopsi 19 November 2019), didukung hasil investigasi **Tempe Police Department**.

### 2.1. Sumber Bukti Digital & Akuisisi Data

Untuk merekonstruksi kejadian secara presisi hingga fraksi detik, penyelidik menggabungkan lima sumber bukti digital utama:

| Sumber Bukti Digital | Instrumen / Metode Akuisisi | Artefak Forensik yang Diperoleh |
| :--- | :--- | :--- |
| **1. Uber Proprietary ADS Data Logger** | Ekstraksi log internal ADS bersama vendor Uber ATG | Data mentah *point cloud* LiDAR atap, pantulan Radar, deteksi kamera, status klasifikasi objek AI, prediksi lintasan (*path prediction*), status *action suppression*, serta *timestamp* perintah peringatan. |
| **2. Volvo Factory EDR (Black Box)** | Ekstraksi data EDR pabrikan (termasuk evaluasi menggunakan **Bosch CDR**) | Kecepatan kendaraan dasar, status *throttle*, sudut kemudi (*steering angle*), status pengereman fisik, serta konfirmasi bahwa fitur keselamatan pabrikan Volvo (*City Safety* FCW & AEB) tidak aktif selama mode ADS. |
| **3. Kamera Eksternal & Interior Kabin** | Ekstraksi rekaman video dari penyimpanan internal kendaraan | Video pandangan depan (mengonfirmasi pencahayaan gelap & posisi korban) serta video menghadap kabin yang memperlihatkan arah pandangan operator (*gaze tracking* manual). |
| **4. Forensik Perangkat Seluler (*Mobile Forensics*)** | Akuisisi & analisis log perangkat seluler pribadi operator (oleh Kepolisian Tempe) | Konfirmasi aktivitas aplikasi *streaming* video (**Hulu** — tayangan *The Voice*) secara aktif pada rentang waktu perjalanan hingga detik-detik menjelang tabrakan. |
| **5. Pengukuran TKP & Simulasi Rekonstruksi** | Pemetaan geometri jalan N. Mill Avenue, jarak pandang lampu utama, & uji pencahayaan | Verifikasi jarak deteksi awal (±350 kaki / ~107 meter pada `T-5,6s`), jarak pengereman aman, dan bukti bahwa tabrakan dapat dicegah seandainya pengereman dimulai lebih dini. |

### 2.2. Rekonstruksi *Timeline* Forensik (`T-5,6s` s.d. `T+0,7s`)

Berdasarkan fusi log sensor ADS, EDR Volvo, kamera kabin, dan data forensik ponsel dari laporan NTSB/HAR-19/03, urutan kronologis detik demi detik adalah sebagai berikut:

| Waktu Relatif | Kecepatan | Status Persepsi ADS (Radar / LiDAR) | Status Sistem Keselamatan & AEB | Aktivitas Operator Manusia |
| :---: | :---: | :--- | :--- | :--- |
| **`T - 5,6 s`** | ~45 mph | **Radar** pertama kali mendeteksi objek (~350 kaki di depan), diklasifikasikan sebagai **kendaraan (*vehicle*)** di luar jalur tabrak (*predicted miss*). | Volvo Factory FCW & AEB **nonaktif** saat mode ADS. | Operator menunduk melihat ponsel di dekat konsol tengah (*streaming* Hulu). |
| **`T - 5,2 s`** | ~45 mph | **LiDAR** mulai mendeteksi objek dan mengklasifikasikannya sebagai **"other" (statis)** dengan prediksi *miss*. | Tidak ada intervensi sistem. | Operator masih melihat ke bawah (total **34%** durasi perjalanan menunduk). |
| **`T - 4,2 s`** | ~44,5 mph | LiDAR mengubah klasifikasi kembali menjadi **kendaraan (*vehicle*)** statis → **riwayat pelacakan ter-reset**. | Tidak ada intervensi sistem. | Operator masih teralihkan perhatiannya. |
| **`T - 2,6 s`** | ~44 mph | Sistem mengubah klasifikasi menjadi **sepeda (*bicycle*)** statis → **riwayat pelacakan kembali ter-reset**. | Tidak ada pengereman maupun peringatan. | Operator belum melihat ke jalan. |
| **`T - 1,5 s`** | ~43,5 mph | Sistem kembali mengklasifikasikan objek sebagai **unknown (statis)** → gagal membangun vektor gerak lintas jalur. | Tidak ada pengereman maupun peringatan. | Operator belum bereaksi. |
| **`T - 1,2 s`** | ~43 mph | ADS akhirnya menentukan **tabrakan tidak terelakkan (*imminent collision*)**. | **Action Suppression aktif selama 1,0 detik** — menahan pengereman otomatis untuk mencegah *false positive*. | Operator baru mulai mendongak melihat jalan (±`T-1,0s`). |
| **`T - 0,2 s`** | ~40,5 mph | Fase *action suppression* berakhir; ADS mulai rencana perlambatan. | **Peringatan audio (*audible alert*)** baru dibunyikan ke operator (terlalu terlambat). | Operator bereaksi panik melihat korban tepat di depan kendaraan. |
| **`T - 0,02 s`** | **39 mph** | Mode ADS terputus oleh intervensi kemudi manual. | Tidak ada pengereman otomatis. | Operator memutar kemudi ke kiri secara mendadak (*evasive steering*). |
| **`T = 0,0 s`** | **39 mph** | **IMPACT** — Kendaraan menabrak pejalan kaki di sisi kanan-depan. | — | Belum ada tekanan pedal rem. |
| **`T + 0,7 s`** | <38 mph | Pasca-benturan. | — | Operator baru menginjak pedal rem fisik **0,7 detik setelah benturan**. |

![Rekonstruksi Timeline Forensik Kecelakaan Uber ATG](./timeline_rekonstruksi_forensik.png)

### 2.3. Ringkasan Temuan Resmi NTSB (HAR-19/03)

- **Probable Cause (Penyebab Utama):** Kegagalan operator keselamatan untuk memantau lingkungan berkendara dan pengoperasian ADS karena mengalami distraksi visual berat oleh ponsel pribadinya sepanjang perjalanan.
- **Rekomendasi Keselamatan Utama NTSB:**
  - **H-19-47 & H-19-48 (kepada NHTSA):** Mewajibkan penyerahan dan evaluasi berkelanjutan *Safety Self-Assessment Reports* untuk pengujian ADS di jalan publik, termasuk mekanisme pengawasan keterlibatan operator.
  - **H-19-52 (kepada Uber ATG):** Mengimplementasikan *Safety Management System* (SMS) yang menyeluruh meliputi kebijakan keselamatan, manajemen risiko, jaminan keselamatan, dan budaya keselamatan.
  - **Kepada Negara Bagian Arizona & AAMVA:** Mewajibkan izin pengujian formal dengan evaluasi ahli independen atas rencana mitigasi kecelakaan dan pemantauan operator sebelum kendaraan uji diizinkan beroperasi di jalan umum.

---

## 3. Identifikasi Faktor Penyebab (Analisis Akar Masalah 5 Lapis)

Dari sudut pandang forensik sistem, tabrakan ini tidak disebabkan oleh satu kesalahan tunggal, melainkan penyelarasan kegagalan di lima lapisan (*Swiss-Cheese Model*):

![Model Kegagalan Berlapis Kasus Uber ATG Tempe 2018](./matriks_faktor_penyebab.png)

### 3.1. Faktor Teknis — Kegagalan Persepsi & Prediksi Perangkat Lunak ADS
1. **Osilasi Klasifikasi Objek (*Classification Flickering*):** Sistem berulang kali mengubah label korban antara *unknown/other*, *vehicle*, dan *bicycle* selama 4,1 detik penuh, dan **tidak pernah sekali pun mengklasifikasikannya sebagai pejalan kaki (*pedestrian*)**.
2. ***Bug* Reset Riwayat Pelacakan (*Tracking History Reset*):** Arsitektur perangkat lunak Uber ATG menghapus riwayat lintasan objek setiap kali label klasifikasi berubah. Akibatnya, objek selalu diperlakukan sebagai entitas baru yang diam, sehingga AI gagal menghitung vektor kecepatan menyilang jalan.
3. **Asumsi Desain *Jaywalking* yang Keliru:** Model persepsi dan prediksi lintasan tidak dirancang untuk memperhitungkan pejalan kaki yang menyeberang jalan raya di luar zona *crosswalk*.

### 3.2. Faktor Desain Sistem Keselamatan & Redundansi Perangkat Keras
1. **Penonaktifan Sistem Keselamatan Pabrikan (*Volvo City Safety*):** Uber ATG sengaja menonaktifkan fitur bawaan Volvo XC90 berupa *Forward Collision Warning* (FCW) dan *Automatic Emergency Braking* (AEB) selama mode ADS aktif guna mengurangi manuver *false positive*, tanpa menyediakan pengganti AEB yang setara pada tumpukan ADS mereka.
2. **Mekanisme *Action Suppression* 1,0 Detik:** Ketika ADS akhirnya mengenali ancaman tabrakan pada `T-1,2s`, desain perangkat lunak secara sengaja menahan tindakan pengereman darurat selama **1 detik penuh** dan menunda peringatan audio hingga `T-0,2s` — waktu yang secara fisiologis mustahil direspons oleh manusia (waktu reaksi rata-rata manusia ≥1,0–1,5 detik).

### 3.3. Faktor Manusia (*Human Factors*)
1. **Distraksi Visual Ekstrem:** Forensik video kabin dan ponsel membuktikan operator menunduk ke arah ponsel pribadi yang memutar *streaming* Hulu selama **34% dari total perjalanan**, termasuk pada periode kritis 5 detik sebelum tabrakan.
2. ***Automation Complacency* (Ketergantungan Berlebih pada Otomasi):** Pengujian rute berulang yang tampak mulus menumbuhkan rasa percaya berlebih terhadap ADS, menurunkan kewaspadaan pengemudi cadangan.

### 3.4. Faktor Organisasi & Budaya Keselamatan (*Safety Culture*)
1. **Ketiadaan *Safety Management System* (SMS):** NTSB menyoroti budaya keselamatan Uber ATG yang tidak memadai dan tidak adanya penilaian risiko sistematis terhadap keputusan teknis (seperti mematikan AEB pabrikan dan memperkenalkan *action suppression*).
2. **Pengurangan Operator Kabin & Lemahnya Pengawasan DMS:** Uber sebelumnya menempatkan **dua operator** di dalam kendaraan uji, lalu menguranginya menjadi **satu operator** sebelum insiden tanpa memasang sistem peringatan *Driver Monitoring System* (DMS) otomatis yang mendeteksi pandangan menunduk secara *real-time*.

### 3.5. Faktor Lingkungan, Korban, dan Regulasi
1. **Lingkungan & Perilaku Korban:** Jalan N. Mill Avenue berada dalam kondisi gelap pada malam hari; korban mengenakan pakaian gelap, mendorong sepeda tanpa reflektor samping yang memadai, menyeberang di luar *crosswalk* (*jaywalking*), serta dalam laporan NTSB ditemukan terpengaruh zat (*methamphetamine* dan ganja).
2. **Kekosongan Pengawasan Regulasi:** Pada tahun 2018, Negara Bagian Arizona mengizinkan uji jalan AV publik secara luas tanpa mewajibkan evaluasi protokol keselamatan pra-uji yang ketat.

---

## 4. Rekomendasi Forensik untuk Investigasi Kendaraan Otonom

Berdasarkan celah forensik dan teknis yang terungkap dalam kasus Uber ATG Tempe 2018 serta tantangan *Autonomous Vehicle Forensics* pada materi Pertemuan 20, berikut enam rekomendasi forensik komprehensif bagi praktisi forensik, vendor AV, dan regulator:

### 4.1. Standarisasi *Data Storage System for Automated Driving* (DSSAD)
- **Permasalahan:** EDR konvensional (berdasarkan standar NHTSA 49 CFR Part 563 / ISO 26021) hanya merekam parameter mekanis dasar (kecepatan, pedal rem, *airbag*, sudut kemudi selama 5 detik sebelum *impact*) dan **tidak mencatat proses pengambilan keputusan AI**.
- **Rekomendasi:** Regulator (NHTSA, UNECE R157, maupun Kemenhub/KNKT di Indonesia) wajib mengadopsi standar **DSSAD** pendamping EDR yang merekam secara terstruktur minimal **30 detik sebelum hingga 10 detik sesudah insiden**, mencakup: status aktif/nonaktif ADS, daftar objek terdeteksi beserta *bounding box* dan perubahan klasifikasi, nilai *confidence score*, status *action suppression* / penonaktifan AEB, serta *timestamp* setiap permintaan ambil alih (*Take-Over Request / TOR*).

### 4.2. Integritas Log & *Tamper-Evident Chain of Custody* Berbasis Kriptografi
- **Permasalahan:** Log ADS tersimpan pada penyimpanan internal vendor yang berisiko dimodifikasi, tertimpa (*ring-buffer overwrite*), atau diragukan keabsahannya di pengadilan.
- **Rekomendasi:** Terapkan *hardware-backed tamper-evident logging* (menggunakan TPM/HSM otomotif) dengan **rantai hash (*hash chaining*) SHA-512** dan **tanda tangan digital** (bermigrasi ke standar pasca-kuantum **ML-DSA / FIPS 204** untuk masa retensi hukum jangka panjang) pada setiap segmen log sensor dan DSSAD, sehingga setiap perubahan satu bit pun dapat langsung terdeteksi saat audit forensik.

### 4.3. Sinkronisasi Waktu Presisi Tinggi Antar-Sensor (*Timestamp Synchronization*)
- **Permasalahan:** Rekonstruksi fusi sensor (LiDAR, Radar, Kamera, GPS/IMU, CAN Bus, dan Volvo EDR) sering terhambat perbedaan *clock drift* antar-subsistem, padahal keputusan tabrakan ditentukan dalam hitungan puluhan milidetik (`T-1,2s`, `T-0,2s`, `T-0,02s`).
- **Rekomendasi:** Wajibkan sinkronisasi waktu terpadu berbasis **IEEE 802.1AS / Precision Time Protocol (PTP)** yang diselaraskan dengan **GPS PPS (*Pulse Per Second*)** pada seluruh ECU, LiDAR, kamera, dan modul EDR, serta catat *clock offset* pada metadata akuisisi.

### 4.4. Akses Forensik Independen & Menghilangkan *Vendor Lock-In*
- **Permasalahan:** Dalam banyak kecelakaan AV (Uber, Tesla, Waymo), log ADS menggunakan format biner *proprietary* dan terenkripsi sehingga penyelidik harus bergantung sepenuhnya pada vendor yang secara hukum juga berpotensi menjadi pihak tergugat (*conflict of interest*).
- **Rekomendasi:** Wajibkan antarmuka ekstraksi forensik terstandar (seperti perluasan protokol OBD-II / DoIP) dan skema ***key escrow*** atau *decoder* terbuka bagi otoritas investigasi independen (kepolisian, NTSB, KNKT) agar data DSSAD dan sensor dapat diekstrak dan diverifikasi secara independen tanpa campur tangan vendor.

### 4.5. Protokol Pembekuan *OTA Update* (*Forensic Hold*) & Reproduksi Simulasi
- **Permasalahan:** Pembaruan perangkat lunak *Over-The-Air* (OTA) dapat menimpa versi *firmware*, parameter *action suppression*, maupun bobot model AI segera setelah kecelakaan, sehingga menggagalkan verifikasi ulang (*reproducibility*).
- **Rekomendasi:** Terapkan SOP **Forensic Isolation & OTA Hold** segera di TKP: isolasi konektivitas seluler/Wi-Fi kendaraan (Faraday bag / pemutusan modul telematika terkendali), catat *cryptographic hash* seluruh citra *firmware* dan versi model persepsi AI, lalu gunakan salinan *read-only* tersebut untuk menjalankan ulang skenario di simulator (*CARLA* atau *Hardware-in-the-Loop*) guna membuktikan apakah sistem seharusnya mampu menghindari tabrakan.

### 4.6. Korelasi Forensik Multi-Sumber: *Driver Monitoring System* (DMS) & *Mobile Forensics*
- **Permasalahan:** Pada kendaraan SAE Level 2–3 yang masih membutuhkan pengawasan manusia, pembuktian tanggung jawab hukum memerlukan pembuktian objektif atas kondisi kewaspadaan pengemudi.
- **Rekomendasi:** Wajibkan pencatatan metrik DMS (*eye-gaze duration*, *head pose*, *hands-on torque*, peringatan distraksi) ke dalam DSSAD yang tersinkronisasi dengan EDR, dan tetapkan prosedur standar korelasi *timeline* antara log DMS/kamera interior kendaraan dengan artefak *mobile forensics* (log aplikasi, status layar aktif, dan jaringan seluler *smartphone* pengemudi) di bawah surat perintah hukum yang sah.

---

## 5. Kesimpulan

1. Kasus kecelakaan fatal **Uber ATG (Modified 2017 Volvo XC90)** di Tempe, Arizona pada 18 Maret 2018 (**NTSB/HAR-19/03**) membuktikan bahwa keberadaan sensor canggih (LiDAR, Radar, Kamera) tidak otomatis menjamin keselamatan apabila terjadi kegagalan pada fusi sensor, desain logika keputusan, dan budaya keselamatan.
2. Analisis forensik multi-sumber (ADS logger, Volvo EDR, kamera interior, dan *mobile forensics* ponsel) berhasil mengungkap kronologi presisi 5,6 detik sebelum *impact*: kegagalan klasifikasi objek yang berulang kali me-*reset* riwayat lintasan, penonaktifan Volvo *City Safety* AEB, jendela *action suppression* 1 detik, serta distraksi visual berat operator (34% waktu perjalanan menonton Hulu).
3. Kasus ini menegaskan urgensi reformasi **Autonomous Vehicle Forensics**, meliputi standardisasi **DSSAD**, jaminan integritas log berbasis kriptografi, sinkronisasi waktu PTP/GPS antar-sensor, akses ekstraksi independen bebas *vendor lock-in*, protokol *OTA forensic hold*, serta korelasi forensik DMS dengan perangkat seluler.

---

## Daftar Pustaka

1. National Transportation Safety Board (NTSB). (2019). *Collision Between Vehicle Controlled by Developmental Automated Driving System and Pedestrian, Tempe, Arizona, March 18, 2018* (Highway Accident Report **NTSB/HAR-19/03**). Washington, DC: NTSB.
2. National Transportation Safety Board (NTSB). (2018). *Preliminary Report Highway HWY18MH010 (Tempe, Arizona)*. Washington, DC: NTSB.
3. Waskita, A. A. (2026). *Digital Forensic — Pertemuan 20: Autonomous Vehicle Forensics*. Universitas Pamulang.
4. UNECE. (2021). *UN Regulation No. 157 — Uniform Provisions Concerning the Approval of Vehicles with Regard to Automated Lane Keeping Systems (ALKS) & DSSAD Requirements*. United Nations Economic Commission for Europe.
5. ISO. (2018). *ISO 26021: Road Vehicles — End-of-Life Activation of On-Board Pyrotechnic Devices / Event Data Recorder Standards*. International Organization for Standardization.
6. Tempe Police Department. (2018). *Vehicular Crimes Unit Crash Investigation Report — Incident #18-038184 (March 18, 2018)*. City of Tempe, Arizona.
