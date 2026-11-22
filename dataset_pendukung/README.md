# Dataset pendukung (#08)

Folder ini berisi data dari pihak lain yang dipakai sebagai **pembanding** data trending kita (23 Okt – 19 Nov 2026).
File CSV di sini tidak ikut di-commit (ukurannya besar), jadi unduh ulang dengan perintah di bawah kalau folder ini kosong.

## indonesia_2022/

| | |
|---|---|
| File | `trending_2022_1.csv` (±72 MB, 47.321 baris, 5.685 video unik) |
| Periode | 1 Januari – 13 September 2022 (246 hari), satu snapshot per hari sekitar 13.00 WIB |
| Wilayah | Indonesia (`regionCode=ID`), ±200 video per hari |
| Sumber | <https://github.com/tmtsmrsl/TrendingYoutubeVideos>, data asli dari dataset Kaggle *Indonesia's Trending YouTube Video Statistics* (Syahrul B. Hamdani) |
| Metode | YouTube Data API v3 `chart=mostPopular`, sama dengan script kita |
| Kolom | `videoId, publishedAt, channelId, videoTitle, description, thumbnails, channelTitle, tags, definition, caption, viewCount, likeCount, commentCount, trendingAt, durationSec, categoryTitle, defaultAudioLanguage` |

Unduh ulang:

```bash
mkdir -p dataset_pendukung/indonesia_2022
curl -L -o dataset_pendukung/indonesia_2022/trending_2022_1.csv \
  https://raw.githubusercontent.com/tmtsmrsl/TrendingYoutubeVideos/main/trending_2022_1.csv
```

Diolah oleh `analisis/perbandingan_2022.py` (PySpark). Hasilnya ada di `analisis/output/banding_*.csv` dan `grafik_banding_*.png`.

Catatan perbedaan dengan data kita:
- Nama kategori di data 2022 berbahasa Inggris (mis. *Gaming*, *Entertainment*), sedangkan data kita berbahasa Indonesia (mis. *Game*, *Hiburan*), karena API mengikuti parameter `hl`. Script perbandingan menyamakan nama kategori ke bahasa Indonesia.
- Data 2022 sudah dibersihkan oleh pembuatnya; kolom tag kosong ditulis `Not written`.
- Repo sumber tidak mencantumkan lisensi. Dataset hanya dipakai untuk keperluan akademik dan sumbernya disebutkan di laporan.

## illinois_ID/

| | |
|---|---|
| File | `most_popular.csv` (±911 MB, 867.712 baris) dan `tag.csv` (tag per video per snapshot) |
| Periode | 1 Juli 2022 – 30 Juni 2025, 4 snapshot per hari (00, 06, 12, 18 UTC) |
| Wilayah | Indonesia saja (`region_code=ID`), disaring dari 104 negara |
| Sumber | *Global YouTube Trending Dataset (2022–2025)*, Goncalves & Ng, University of Illinois Data Bank, DOI <https://doi.org/10.13012/B2IDB-9307654_V1> (arXiv:2510.23645, ICWSM 2026) |
| Metode | YouTube Data API v3 `chart=mostPopular` + `regionCode`, sama dengan script kita |
| Kolom `most_popular.csv` | `collection_date, region_code, rank, video_id, title, description, published_at, channel_id, channel_title, category_id, default_language, default_audio_language, live_broadcast_content, view_count, comment_count` |
| Kolom `tag.csv` | `collection_date, region_code, rank, tag` |

Cara mendapatkan ulang (di laptop, **bukan** di VPS):
1. Unduh `youtube_trends.tar.bz2` (±26 GB) secara manual lewat browser dari halaman DOI di atas (situs menolak unduhan otomatis).
2. Saring baris Indonesia tanpa mengekstrak arsip (butuh ±1,5 GB ruang kosong, ±2–3 jam):

```bash
python -I dataset_pendukung/saring_indonesia_illinois.py "C:/lokasi/youtube_trends.tar.bz2"
# tambahkan --hapus untuk menghapus arsip setelah selesai
```

Diolah oleh `analisis/tren_2022_2025.py` (PySpark). Hasilnya ada di `analisis/output/tren_*.csv` dan `grafik_tren_*.png`.

Catatan:
- Waktu `collection_date` dan `published_at` dalam UTC; script analisis mengubahnya ke WIB.
- Tidak ada kolom like dan durasi, jadi dataset ini hanya dipakai untuk tren kategori, jam upload, lama trending, dan channel, tidak untuk melatih model.
- Data berakhir 30 Juni 2025, tiga minggu sebelum YouTube menghapus halaman Trending (21 Juli 2025).
- Lisensi mengikuti halaman Illinois Data Bank; dipakai untuk keperluan akademik dan sumbernya disebutkan di laporan.
