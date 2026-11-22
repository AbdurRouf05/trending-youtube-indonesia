# Interpretasi Hasil (Kartu #17)

Data final: **28 hari (23 Oktober – 19 November 2026)**, 5.432 baris snapshot, **4.081 video unik**.
Semua angka di bawah berasal dari `analisis/output/` (hasil `preprocessing_eda.py`, `modeling.py`, `perbandingan_2022.py`, `tren_2022_2025.py`).

## Ringkasan satu paragraf

Daftar video terpopuler YouTube Indonesia pada akhir 2026 **didominasi konten Game (78%)**, kebanyakan berupa siaran live yang panjang (40% video berdurasi lebih dari 60 menit). Video masuk daftar dengan sangat cepat (median 17,5 jam setelah upload) dan keluar dengan cepat pula: 75% hanya muncul satu hari. Popularitas video **bisa diprediksi cukup baik** dari karakteristiknya. Model Random Forest mencapai akurasi 84,4% dan AUC 0,895, jauh di atas tebakan dasar (75%). Faktor terpenting adalah **durasi video**, disusul panjang deskripsi, jam upload, dan umur video saat masuk trending. Dibandingkan data 2022, komposisi daftar populer berubah drastis. Data tiga tahun dari University of Illinois (Juli 2022 – Juni 2025) menunjukkan daftar trending Indonesia **stabil selama 2022–2025** dan baru **putus mendadak di 2026**. Ini menguatkan dugaan bahwa penyebabnya adalah YouTube menghapus halaman Trending pada 21 Juli 2025, bukan perubahan selera penonton.

---

## P1 – Kategori yang mendominasi dan paling banyak ditonton

| Kategori | Video | Porsi | Median views | Rata-rata like/view | Rata-rata lama trending |
|---|---:|---:|---:|---:|---:|
| Game | 3.180 | 77,9% | 130.624 | 1,46% | 1,21 hari |
| Musik | 514 | 12,6% | 88.345 | 2,39% | 2,05 hari |
| Blog & Orang | 220 | 5,4% | 132.149 | 1,84% | 1,36 hari |
| Hiburan | 71 | 1,7% | 526.723 | 2,24% | 1,49 hari |
| Film & Animasi | 56 | 1,4% | 134.174 | 1,14% | 1,32 hari |

**Jawaban:**
- **Paling mendominasi:** Game, dengan hampir 4 dari 5 video. Channel yang paling sering muncul juga channel game (Stresmen, Mister Cempreng Gaming, Kelvin Gaming, dan lainnya). Hampir separuh (48%) video Game berdurasi lebih dari 60 menit, umumnya siaran live (Free Fire, GTA, Minecraft, Roblox). Sebagian kontennya juga berasal dari kreator luar negeri, karena daftar *mostPopular* Indonesia berisi video yang populer **di** Indonesia, tidak harus **dari** Indonesia.
- **Views tertinggi** (median, kategori dengan minimal 10 video): **Hiburan** (±527 ribu), sekitar 4 kali lipat Game. Jumlah video Hiburan sedikit, tetapi yang berhasil masuk daftar umumnya rilisan besar: MV K-pop (TREASURE, RESCENE) dan trailer film (Avengers: Doomsday, Jumanji).
- **Engagement tertinggi** (like/view): **Musik** (2,39%) dan Hiburan (2,24%). Musik juga bertahan paling lama di trending (rata-rata 2 hari).
- **Kesimpulan:** Game menang di **jumlah**, sedangkan Hiburan dan Musik menang di **views dan engagement per video**.

## P2 – Waktu upload

- **Jam:** upload terbanyak pukul **16.00–19.00 WIB**, dengan puncak pukul 17.00 (335 video, 8,2%). Ini jam pulang sekolah/kerja dan jam mulai siaran live.
- **Hari:** distribusinya hampir rata (13–15% per hari). Kamis dan Jumat sedikit lebih banyak. Video yang diupload di akhir pekan tidak lebih sering populer (25,6% vs 24,8%).
- **Views:** median views justru tertinggi untuk video yang diupload **malam (21.00–23.00, median 190–240 ribu)** dan pagi (08.00–09.00, ±195 ribu). Sebagian efek ini terjadi karena data diambil pukul 12.00 WIB: video yang diupload malam sudah punya waktu lebih lama untuk mengumpulkan views saat diambil.
- **Kesimpulan:** jam paling **sering** menghasilkan video trending adalah sore (16–19 WIB). Untuk **views tertinggi**, upload malam lebih menguntungkan. Hari upload hampir tidak berpengaruh.

## P3 – Durasi, panjang judul, dan jumlah tag

| Durasi | Video | % populer | Median views | Rata-rata lama trending |
|---|---:|---:|---:|---:|
| ≤ 1 menit | 35 | 20% | 156.389 | 1,31 hari |
| 1–4 menit | 153 | 46% | 256.639 | 2,23 hari |
| 4–10 menit | 504 | 13% | 87.157 | 1,87 hari |
| 10–20 menit | 656 | 9% | 70.038 | 1,33 hari |
| 20–60 menit | 1.101 | 20% | 118.256 | 1,27 hari |
| > 60 menit | 1.632 | 36% | 218.546 | 1,12 hari |

- **Durasi berpengaruh, tetapi polanya berbentuk "U":** video sangat pendek (1–4 menit, kebanyakan video musik) dan sangat panjang (> 60 menit, kebanyakan live game) punya peluang populer tertinggi. Durasi 10–20 menit paling lemah. Karena hubungannya tidak lurus, Logistic Regression kurang cocok (lihat P5).
- **Lama trending:** semakin panjang video, semakin cepat keluar dari trending (korelasi Spearman durasi vs lama trending = −0,34). Video musik pendek bertahan paling lama.
- **Panjang judul:** video populer punya judul sedikit lebih pendek (median 55 vs 62 karakter, 9 vs 11 kata). Korelasinya lemah (−0,13).
- **Jumlah tag:** hampir tidak berpengaruh (korelasi −0,05 dengan views). Rata-rata jumlah tag video populer dan tidak populer hampir sama (10,6 vs 10,9).

## P4 – Kecepatan masuk dan lama bertahan

- **Cepat masuk:** median **17,5 jam** dari upload sampai pertama kali terlihat di daftar. **81%** video masuk dalam waktu kurang dari 24 jam, dan 93% dalam waktu kurang dari 48 jam. Angka ini adalah batas atas, karena data hanya diambil sekali sehari pukul 12.00.
- **Cepat keluar:** **75,5%** video hanya muncul 1 hari, 18% muncul 2 hari, dan hanya 1,7% yang bertahan 4 hari atau lebih. Paling lama 5 hari. Rata-rata 1,33 hari.
- **Per kategori:** Musik paling lambat masuk (median 41 jam), tetapi paling lama bertahan (2,05 hari). Game paling cepat masuk (16,5 jam) dan cepat keluar (1,21 hari).
- **Kesimpulan:** daftar populer 2026 berganti sangat cepat. Sekitar 146 video baru masuk setiap hari dari total ±194. Video harus ramai pada hari pertama.

## P5 – Prediksi popularitas

Label: **populer = views ≥ 400.816** (persentil 75). Fitur yang dipakai hanya karakteristik video (kategori, hari/jam upload, durasi, judul, tag, deskripsi, HD, caption, komentar dimatikan, umur saat masuk trending). Views, like, dan komentar tidak dipakai karena akan membocorkan label. Data dibagi 80% latih (3.320) dan 20% uji (761), dengan 3-fold cross validation.

| Model | Akurasi | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
| Tebakan dasar (selalu "tidak populer") | 75,0% | – | 0% | – | 0,50 |
| **Random Forest** (200 pohon, kedalaman 12) | **84,4%** | **72,0%** | **61,1%** | **0,661** | **0,895** |
| Logistic Regression | 65,8% | 38,9% | 64,2% | 0,484 | 0,680 |

**Faktor terpenting (feature importance Random Forest):**

1. Durasi video – 21,9%
2. Panjang deskripsi – 14,4%
3. Jam upload – 10,8%
4. Umur video saat masuk trending – 10,5%
5. Panjang judul – 9,4%
6. Jumlah tag – 9,0%
7. Jumlah kata judul – 8,3%
8. Ada caption – 3,3%

Kategori (Game 1,7%) dan hari upload (≤ 1% per hari) hampir tidak berpengaruh.

**Jawaban:**
- **Ya, popularitas bisa diprediksi.** Random Forest benar 84 dari 100 video. AUC 0,895 berarti model sangat baik membedakan video populer dari yang tidak. Dari video yang ditebak populer, 72% memang populer.
- Logistic Regression jauh lebih buruk, bahkan di bawah tebakan dasar. Ini menegaskan bahwa hubungan fitur dengan popularitas **tidak linear** (contohnya pola "U" pada durasi).
- **Faktor penentu utama adalah durasi**, lalu karakteristik teks (deskripsi, judul, tag) dan waktu (jam upload, umur saat trending). Kategori tidak membantu karena hampir semua video adalah Game.

---

## Pembanding: Indonesia 2022 vs 2026 (dataset pendukung #08)

Dataset pendukung berisi trending Indonesia 1 Jan – 13 Sep 2022 (246 hari, 47.321 baris, 5.685 video) dengan metode pengambilan yang sama.

| Metrik | 2022 | 2026 |
|---|---:|---:|
| Porsi Game | 11,4% | **77,9%** |
| Porsi Hiburan / Olahraga / Berita | 28,2% / 10,1% / 5,5% | 1,7% / 0,1% / 0% |
| Median durasi | 8,5 menit | **30,2 menit** |
| Video > 60 menit | 4,9% | **40,0%** |
| Video ≤ 1 menit (Shorts) | 12,3% | 0,9% |
| Video baru per hari | 23 | **146** |
| Rata-rata lama di trending | **8,3 hari** | 1,3 hari |
| Median jam sampai trending | 39 jam | 17,5 jam |
| Median like/view | 2,92% | 0,96% |
| Jam upload terbanyak | 16.00 dan 19.00 | 17.00 |

**Yang tetap sama:** jam upload favorit tetap sore hari (16–19 WIB), hari upload tetap merata, dan sebagian channel besar tetap muncul di kedua periode (90 channel, misalnya MiawAug, Jeje Adriel, Windah Basudara, Jonathan Liandi).

**Yang berubah drastis:**
- 2022: daftar trending berisi campuran Hiburan, Musik, Game, dan Olahraga. Videonya bertahan sekitar seminggu, dan hanya ±23 video baru masuk per hari.
- 2026: daftar *mostPopular* hampir seluruhnya Game/live stream dan berganti hampir total setiap hari.

**Interpretasi:** perubahan sebesar ini kemungkinan besar bukan karena selera penonton berubah total. Penyebabnya adalah **perubahan cara YouTube menyusun daftar**. Halaman Trending (yang dikurasi) dihapus pada Juli 2025, sehingga daftar `chart=mostPopular` di API kini lebih mencerminkan video yang sedang ramai ditonton saat itu, dan siaran live game sangat kuat dalam hal ini. Hal ini penting untuk ditulis di laporan: **hasil penelitian 2026 tidak bisa langsung disamakan dengan penelitian trending YouTube sebelum 2025.**

Catatan pembanding: median views tidak bisa dibandingkan langsung, karena video 2022 bertahan rata-rata 8 hari sehingga views terakhirnya jauh lebih besar. Video 2026 rata-rata hanya diamati 1 hari.

## Tren 3 tahun: Juli 2022 – Juni 2025 vs 2026 (dataset pendukung #08, Univ. Illinois)

Sumber: *Global YouTube Trending Dataset (2022–2025)*, Goncalves & Ng, University of Illinois (DOI 10.13012/B2IDB-9307654_V1).
Arsip 26 GB terkompresi (77 GB terbuka, 71,9 juta baris, 104 negara) dibaca secara streaming dan hanya baris Indonesia yang disimpan: **867.712 baris**, 4 snapshot per hari (00, 06, 12, 18 UTC).
Diolah oleh `analisis/tren_2022_2025.py` (PySpark) dan digabung dengan data kita (2026).

| Metrik | 2022 (Jul–Des) | 2023 | 2024 | 2025 (Jan–Jun) | 2026 (Okt–Nov) |
|---|---:|---:|---:|---:|---:|
| Video unik | 3.868 | 6.262 | 5.408 | 2.538 | 4.081 |
| Video baru per hari | 21,4 | 17,2 | 14,8 | 13,9 | **145,8** |
| Rata-rata lama di trending (hari) | 10,9 | 13,3 | 15,1 | 14,7 | **1,3** |
| Median jam sampai trending | 17,0 | 14,9 | 14,0 | 13,5 | 17,5 |
| Porsi Game | 10,8% | 12,9% | 15,3% | 14,3% | **77,9%** |
| Porsi Hiburan | 34,9% | 25,7% | 18,8% | 21,0% | 1,7% |
| Porsi Musik | 21,2% | 16,3% | 11,8% | 11,3% | 12,6% |
| Porsi Olahraga | 12,5% | 16,4% | 18,4% | 17,2% | 0,1% |
| Porsi Blog & Orang | 8,9% | 13,9% | 16,1% | 19,1% | 5,4% |
| Median jumlah tag | 17 | 15 | 12 | 10 | 6 |
| Audio bahasa Indonesia | 51,9% | 49,1% | 51,2% | 48,8% | – |

**Temuan:**
1. **2022–2025 berubah pelan dan bertahap.** Hiburan dan Musik turun, Olahraga, Blog & Orang, dan Game naik sedikit demi sedikit. Daftar trending tetap "lambat": ±14–21 video baru per hari, dan video bertahan dua minggu.
2. **2026 bukan kelanjutan tren itu.** Jumlah video baru per hari naik sekitar 10 kali lipat, lama bertahan turun dari ±15 hari ke 1 hari, dan Game melompat dari 14% ke 78% tanpa tanda kenaikan bertahap sebelumnya.
3. **Penjelasan paling masuk akal:** pada 21 Juli 2025 YouTube menghapus halaman Trending dan menggantinya dengan Charts per kategori (TechCrunch, 10 Juli 2025). Endpoint `chart=mostPopular` yang dipakai di kedua dataset tetap ada, tetapi isinya kini lebih mirip daftar "paling ramai ditonton saat ini", dan siaran live game sangat kuat di situ.
4. **Tag makin jarang dipakai:** median jumlah tag turun terus dari 17 (2022) ke 10 (2025) dan 6 (2026). Ini sejalan dengan temuan P3 bahwa jumlah tag tidak berpengaruh pada popularitas. Tag yang paling sering di 2022 adalah tag stasiun TV dan kata umum (*indonesia*, *trending*, *viral*).
5. **Yang konsisten di semua periode:** jam upload terbanyak tetap sore (16.00–19.00 WIB), hari upload tetap merata, dan median jam sampai trending tetap di kisaran 13–18 jam.
6. **Channel teratas ikut bergeser:** 2022 didominasi stasiun TV (RCTI, TRANS7, Indosiar), 2023–2024 oleh kreator (Dhot Design, Windah Basudara, Nadia Omara), sedangkan 2026 oleh channel live game.

**Konsekuensi untuk penelitian ini:** hasil 2026 menggambarkan daftar *Most Popular* versi baru, bukan halaman Trending lama. Model dan rekomendasi di dokumen ini berlaku untuk daftar versi baru tersebut.

Keterbatasan pembanding ini: data Illinois tidak punya kolom like dan durasi, waktu pengambilan 4× sehari (kita 1× sehari, sehingga "lama trending" dihitung sebagai jumlah tanggal berbeda), dan ada jeda Juli 2025 – Oktober 2026 tanpa data.

---

## Rekomendasi untuk kreator (manfaat praktis)

1. **Kreator game:** siaran live panjang (> 1 jam) yang dimulai sore sampai malam adalah format yang paling sering masuk daftar dan paling sering populer.
2. **Kreator non-game:** peluang masuk daftar kecil, tetapi video Musik/Hiburan pendek (1–4 menit) punya peluang populer tertinggi dan bertahan paling lama.
3. **Hindari durasi tanggung (10–20 menit).** Kelompok ini paling jarang populer.
4. **Judul ringkas** (±55 karakter) sedikit lebih baik. Menambah banyak tag tidak membantu.
5. **24 jam pertama menentukan.** Hampir semua video masuk daftar pada hari pertama setelah upload.

## Keterbatasan yang memengaruhi interpretasi

- Data hanya 28 hari, sekali sehari pukul 12.00 WIB. Video yang masuk dan keluar di antara dua pengambilan tidak tercatat.
- Views adalah nilai saat pengambilan, sehingga dipengaruhi umur video (efek jam upload pada views sebagian berasal dari sini).
- Label populer bersifat relatif (25% teratas dalam data kita).
- Dominasi Game membuat analisis kategori lain berbasis sampel kecil (misalnya Olahraga hanya 4 video).
- Dataset 2022 dikumpulkan dan dibersihkan pihak lain, dan tidak mencakup hari yang sama (Jan–Sep vs Okt–Nov).
- Dataset Illinois tidak punya kolom like dan durasi, dan ada jeda Juli 2025 – Oktober 2026 tanpa data.
