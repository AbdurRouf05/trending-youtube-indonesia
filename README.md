# Analisis Trending YouTube Indonesia

Proyek mata kuliah Big Data (7ITA1):
*Analisis Data Trending YouTube Indonesia untuk Mengidentifikasi Faktor Penentu Popularitas Video Menggunakan Apache Spark.*

Data diambil dari YouTube Data API v3 (`videos.list`, `chart=mostPopular`, `regionCode=ID`) sekali sehari selama 28 hari (23 Okt – 19 Nov 2026).
Setiap pengambilan disimpan sebagai `trending_YYYY-MM-DD.csv` (±200 video per hari).

## Cari cepat

| Mau cari | Buka |
|---|---|
| **Laporan akhir** | [`laporan/Laporan_Akhir_Trending_YouTube_Indonesia.pdf`](laporan/Laporan_Akhir_Trending_YouTube_Indonesia.pdf) (versi Word: `.docx` di folder yang sama) |
| **Slide presentasi** | [`presentasi/Presentasi_Akhir_Trending_YouTube.pdf`](presentasi/Presentasi_Akhir_Trending_YouTube.pdf) |
| **Naskah presentasi + tanya jawab** | [`presentasi/Naskah_Presentasi_Akhir.pdf`](presentasi/Naskah_Presentasi_Akhir.pdf) |
| **Kanban (progres tugas)** | [`kanban/Kanban_Trending_YouTube.pdf`](kanban/Kanban_Trending_YouTube.pdf) |
| **Rumusan masalah** | [`dokumen/Rumusan_Masalah.md`](dokumen/Rumusan_Masalah.md) |
| **Jawaban & kesimpulan** | [`dokumen/Interpretasi_Hasil.md`](dokumen/Interpretasi_Hasil.md) |
| **Cara ambil data (API, jadwal, VPS)** | [`dokumen/Panduan_Pengumpulan_Data.md`](dokumen/Panduan_Pengumpulan_Data.md) |
| **Dashboard** | `streamlit run dashboard/app.py` |

Anggota: Adam Paundra Mahmud (ketua, 223140110), Abd. Rouf (223140118), Ahmad Rafi Hidayattullah (223140143),
Akmal Isyroqun Najah (223140101), Iklimatul Maulidia (223140156).
S1 Informatika, Fakultas Teknologi Informasi, Institut Teknologi dan Bisnis Widyagama Lumajang.

## Struktur folder

```
/
├── README.md                  ← mulai dari sini
├── dokumen/                   rumusan masalah, interpretasi hasil, panduan pengumpulan data
├── kanban/                    Kanban PDF + script pembuatnya
├── pengumpulan_data/          script ambil data YouTube + data/ (CSV harian, tidak di-commit)
├── dataset_pendukung/         dataset pembanding 2022 & 2022–2025 (CSV tidak di-commit)
├── analisis/                  script PySpark & MLlib + output/ (tabel & grafik, tidak di-commit)
├── dashboard/                 dashboard Streamlit
├── laporan/                   laporan akhir (.docx + .pdf) + script pembuatnya
├── presentasi/                slide & naskah akhir + script; progres_10nov/ = presentasi progres
└── Dockerfile                 container pengambil data di VPS (Coolify)
```

| Path | Isi |
|---|---|
| `kanban/buat_kanban.py` | Generator PDF Kanban (19 tugas); ubah isi kartu di file ini lalu jalankan ulang |
| `analisis/preprocessing_eda.py` | PySpark: cleaning, feature engineering, EDA, dan labeling populer (#09–#13) |
| `analisis/modeling.py` | Spark MLlib: training & evaluasi Random Forest dan Logistic Regression (#14–#15) |
| `analisis/perbandingan_2022.py` | PySpark: perbandingan dengan data trending Indonesia 2022 (#08) |
| `analisis/tren_2022_2025.py` | PySpark: tren trending Indonesia Jul 2022 – Jun 2025 (data Univ. Illinois) vs 2026 (#08) |
| `dataset_pendukung/` | Indonesia 2022 (Kaggle) dan Indonesia Jul 2022 – Jun 2025 (Univ. Illinois); cara mendapatkannya di README folder |
| `dashboard/app.py` | Dashboard Streamlit + Plotly, 9 tab (#16) |
| `laporan/buat_laporan.py` | Generator laporan akhir `.docx` Bab 1–5 + lampiran (#18) |
| `presentasi/buat_presentasi_akhir.py` | Generator slide akhir (13 slide) dan naskah pembicara (#19) |
| `presentasi/buat_presentasi.py` | Generator slide & naskah presentasi progres 10 Nov (hasil di `presentasi/progres_10nov/`) |
| `pengumpulan_data/ambil_trending.py` | Script pengambil data (hanya library bawaan Python 3) |
| `pengumpulan_data/jalankan_harian.bat` | Pemanggil script untuk Windows Task Scheduler |
| `Dockerfile` | Container untuk deploy di VPS (Coolify) + file server untuk mengunduh CSV |

## Menjalankan

1. Buat API key YouTube Data API v3 di Google Cloud Console.
2. Set environment variable `YOUTUBE_API_KEY`, atau buat file `pengumpulan_data/api_key.txt` berisi key tersebut (file ini tidak ikut di-commit).
3. Jalankan:

```bash
python pengumpulan_data/ambil_trending.py
```

Hasil tersimpan di `pengumpulan_data/data/`.

Setelah data terkumpul, jalankan analisis (butuh Java 17+):

```bash
pip install pyspark matplotlib pandas streamlit plotly python-docx reportlab pypdf
python analisis/preprocessing_eda.py
python analisis/modeling.py
python analisis/perbandingan_2022.py      # butuh dataset_pendukung/indonesia_2022/trending_2022_1.csv
python analisis/tren_2022_2025.py         # butuh dataset_pendukung/illinois_ID/most_popular.csv (+ tag.csv)
streamlit run dashboard/app.py            # dashboard di http://localhost:8501
python laporan/buat_laporan.py            # laporan/Laporan_Akhir_Trending_YouTube_Indonesia.docx
python presentasi/buat_presentasi_akhir.py
python kanban/buat_kanban.py
```

Output analisis (data gabungan, tabel fitur per video, tabel EDA, hasil evaluasi model, feature importance, dan grafik) tersimpan di `analisis/output/` (tidak di-commit; jalankan ulang script untuk membuatnya).
CSV harian bisa diunduh dari file server VPS (lihat `dokumen/Panduan_Pengumpulan_Data.md`) ke `pengumpulan_data/data/`.

## Kolom data

`trending_date`, `fetched_at`, `rank`, `video_id`, `title`, `channel_id`, `channel_title`, `category_id`, `category_name`,
`publish_time`, `tags` (dipisah `|`), `duration` (ISO 8601), `definition`, `caption`, `view_count`, `like_count`,
`comment_count`, `comments_disabled`, `thumbnail_link`, `description`.
