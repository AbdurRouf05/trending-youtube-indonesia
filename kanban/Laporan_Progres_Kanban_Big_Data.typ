#set document(
  title: "Laporan Progres Proyek Big Data - Kelompok Trending YouTube Indonesia",
  author: "Kelompok Big Data 7ITA1",
)
#set page(paper: "a4", margin: 2.2cm, numbering: "1")
#set text(font: "Times New Roman", size: 12pt, lang: "id")
#set par(justify: true, first-line-indent: (amount: 1.5em, all: true), leading: 0.95em, spacing: 1.1em)

#align(center)[
  #text(size: 13pt, weight: "bold")[Laporan Progres Proyek Big Data (7ITA1)]
  #v(0.2em)
  #text(size: 12pt)[
    Analisis Data Trending YouTube Indonesia untuk Mengidentifikasi Faktor Penentu Popularitas Video Menggunakan Apache Spark
  ]
]

#v(0.5em)

#grid(
  columns: (auto, auto, 1fr),
  column-gutter: 0.5em,
  row-gutter: 0.95em,
  [Status Progres], [:], [100% Selesai (19 / 19 Tugas Done, To Do: 0, Doing: 0) per 1 Desember 2026],
  [Anggota], [:], [Adam Paundra Mahmud (Ketua, 223140110), Abd. Rouf (223140118), Ahmad Rafi Hidayattullah (223140143), Akmal Isyroqun Najah (223140101), Iklimatul Maulidia (223140156)],
  [Repositori], [:], [github.com/AbdurRouf05/trending-youtube-indonesia],
)

#v(0.5em)

Seluruh 19 kartu tugas pada papan Kanban telah selesai dikerjakan. Pengambilan data harian berjalan otomatis selama 28 hari penuh (23 Okt – 19 Nov 2026) menghasilkan 5.432 baris snapshot (4.081 video unik) yang telah digabung ke Google Drive beserta dataset pembanding 2022 dan 2022–2025. Pemrosesan PySpark, pemodelan Random Forest (akurasi 84,4%, AUC 0,90), dashboard Streamlit (9 tab), laporan akhir, dan slide presentasi akhir sudah rampung.

#v(0.5em)

#set par(first-line-indent: 0em, leading: 0.7em, spacing: 0.7em)
#set text(size: 10.5pt)
#table(
  columns: (24pt, 74pt, 108pt, 50pt, 38pt, 1fr),
  inset: 5pt,
  align: (center, left, left, left, center, left),
  stroke: 0.5pt + black,
  table.header(
    [*No*], [*Fase*], [*Tugas Kanban*], [*PIC*], [*Status*], [*Capaian & Bukti Selesai*],
  ),
  [01], [Perencanaan], [Bentuk kelompok], [Adam], [Done], [Pembagian peran seluruh anggota selesai],
  [02], [Perencanaan], [Pilih topik], [Semua], [Done], [Topik trending YouTube Indonesia disepakati],
  [03], [Perencanaan], [Tentukan judul], [Semua], [Done], [Judul final proyek disetujui kelompok],
  [04], [Perencanaan], [Rumusan masalah], [Adam], [Done], [Dokumen Rumusan Masalah (5 pertanyaan, 23 Okt)],
  [05], [Pengumpulan Data], [Buat API key], [Rouf], [Done], [YouTube Data API v3 aktif & teruji (23 Okt)],
  [06], [Pengumpulan Data], [Script ambil data trending], [Rouf], [Done], [Script ambil_trending.py (193 video awal, 23 Okt)],
  [07], [Pengumpulan Data], [Jadwal ambil data harian], [Rouf], [Done], [28 file harian (23 Okt–19 Nov), tanpa bolong],
  [08], [Pengumpulan Data], [Cari dataset pendukung], [Rouf], [Done], [Kaggle 2022 (47 rb) & Illinois 2022–25 (868 rb)],
  [09], [Pengumpulan Data], [Simpan data ke storage], [Rouf], [Done], [data_gabungan.csv tersimpan di Google Drive (1 Des)],
  [10], [Preprocessing & EDA], [Cleaning data], [Rafi], [Done], [5.432 baris bersih 28 hari (data_gabungan.csv)],
  [11], [Preprocessing & EDA], [Feature engineering], [Rafi], [Done], [4.081 video unik dengan fitur lengkap (fitur_video.csv)],
  [12], [Preprocessing & EDA], [EDA dengan PySpark], [Rafi], [Done], [6 tabel EDA + grafik (Game 78%, puncak 17.00 WIB)],
  [13], [Modeling & Evaluasi], [Labeling popularitas], [Akmal], [Done], [Batas persentil 75 = 400.816 views (1.021 populer)],
  [14], [Modeling & Evaluasi], [Training model], [Akmal], [Done], [Random Forest & Logistic Regression (modeling.py)],
  [15], [Modeling & Evaluasi], [Evaluasi model], [Akmal], [Done], [RF terbaik: akurasi 84,4%, F1 0,66, AUC 0,90],
  [16], [Visualisasi & Laporan], [Dashboard visualisasi], [Iklimatul], [Done], [Dashboard Streamlit + Plotly 9 tab (dashboard/app.py)],
  [17], [Visualisasi & Laporan], [Interpretasi hasil], [Adam], [Done], [Dokumen Interpretasi Hasil + tren 2022–2025],
  [18], [Visualisasi & Laporan], [Laporan akhir], [Iklimatul], [Done], [Laporan Akhir Bab 1–5 + lampiran (.pdf & .docx)],
  [19], [Visualisasi & Laporan], [Slide presentasi], [Iklimatul], [Done], [Presentasi Akhir (13 slide PDF) + naskah],
)
