# Analisis Trending YouTube Indonesia

Proyek mata kuliah Big Data (7ITA1):
*Analisis Data Trending YouTube Indonesia untuk Mengidentifikasi Faktor Penentu Popularitas Video Menggunakan Apache Spark.*

Data diambil dari YouTube Data API v3 (`videos.list`, `chart=mostPopular`, `regionCode=ID`) sekali sehari selama 3–4 minggu.
Setiap pengambilan disimpan sebagai `trending_YYYY-MM-DD.csv` (±200 video per hari).

## Struktur repo

| Path | Isi |
|---|---|
| `Kanban_Trending_YouTube.pdf` | Kanban board proyek (20 tugas, Backlog → Done) |
| `kanban/buat_kanban.py` | Generator PDF Kanban; ubah isi kartu di file ini lalu jalankan ulang |
| `Rumusan_Masalah.md` | Pertanyaan penelitian, tujuan, batasan, dan manfaat (#04) |
| `Panduan_Pengumpulan_Data.md` | Panduan lengkap pengumpulan data (API key, script, jadwal, Coolify, dataset pendukung) |
| `analisis/preprocessing_eda.py` | PySpark: cleaning, feature engineering, EDA, dan labeling populer (#09–#13) |
| `analisis/modeling.py` | Spark MLlib: training & evaluasi Random Forest dan Logistic Regression (#14–#15) |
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

Setelah data terkumpul, jalankan analisis (butuh Java 17+ dan `pip install pyspark matplotlib`):

```bash
python analisis/preprocessing_eda.py
python analisis/modeling.py
```

Output (data gabungan, tabel fitur per video, tabel EDA, hasil evaluasi model, feature importance, dan grafik) tersimpan di `analisis/output/`.
CSV harian bisa diunduh dari file server VPS (lihat `Panduan_Pengumpulan_Data.md`) ke `pengumpulan_data/data/`.

## Kolom data

`trending_date`, `fetched_at`, `rank`, `video_id`, `title`, `channel_id`, `channel_title`, `category_id`, `category_name`,
`publish_time`, `tags` (dipisah `|`), `duration` (ISO 8601), `definition`, `caption`, `view_count`, `like_count`,
`comment_count`, `comments_disabled`, `thumbnail_link`, `description`.
