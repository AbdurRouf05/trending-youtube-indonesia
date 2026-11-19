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

## Kenapa bukan Global YouTube Trending Dataset (Univ. Illinois)?

Dataset itu (DOI 10.13012/B2IDB-9307654_V1) awalnya direkomendasikan di Panduan. Akhirnya tidak dipakai karena:
1. ukurannya ±26 GB terkompresi, lebih besar dari sisa ruang disk laptop, dan VPS tidak boleh dipakai untuk menyimpan data;
2. tidak ada kolom like, sehingga rasio like/view tidak bisa dibandingkan;
3. situs databank menolak unduhan otomatis.

Dataset Indonesia 2022 di atas lebih kecil, punya kolom like, dan khusus Indonesia, jadi lebih cocok sebagai pembanding.
