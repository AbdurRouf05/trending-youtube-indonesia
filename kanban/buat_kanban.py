"""
Membuat ulang Kanban_Trending_YouTube.pdf dari data kartu di file ini.

Cara pakai (dari root repo, butuh matplotlib dan pypdf):
    python kanban/buat_kanban.py

Untuk update progres: ubah TGL, kolom/catatan di K, CAT, CATATAN_BAWAH, dan DETAIL, lalu jalankan lagi.
Halaman "Cara Membuat Kanban di Kertas" (halaman 3) disalin dari PDF yang sudah ada.
"""

import io
import os
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle
from pypdf import PdfReader, PdfWriter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, "Kanban_Trending_YouTube.pdf")
HAL_CARA = 2  # indeks halaman "Cara Membuat Kanban di Kertas" di PDF lama

W, H = 11.69, 8.27
TGL = "23 November 2026"
WARNA = {"plan": "#FFF3A6", "data": "#C2E2FB", "prep": "#CBF1C6", "model": "#FFCADF", "lap": "#FFD9A6"}

# (no, fase, judul, keterangan, pic_tgl, catatan, kolom)
K = [
    (1, "plan", "Bentuk kelompok", "Tentukan ketua & bagi peran anggota", "PIC: Adam · Tgl: ____", "", "done"),
    (2, "plan", "Pilih topik", "Topik: trending YouTube Indonesia", "PIC: Semua · Tgl: ____", "", "done"),
    (3, "plan", "Tentukan judul", "Judul proyek disetujui kelompok", "PIC: Semua · Tgl: ____", "", "done"),
    (4, "plan", "Rumusan masalah", "5 pertanyaan analisis + tujuan & batasan", "PIC: Adam · Tgl: 23 Okt", "Rumusan_Masalah.md", "done"),
    (5, "data", "Buat API key", "YouTube Data API v3 aktif & teruji", "PIC: Rouf · Tgl: 23 Okt", "", "done"),
    (6, "data", "Script ambil data trending", "Python + YouTube Data API, regionCode=ID", "PIC: Rouf · Tgl: 23 Okt", "CSV pertama: 193 video", "done"),
    (7, "data", "Jadwal ambil data harian", "Otomatis tiap hari 12.00 WIB (Coolify VPS)", "PIC: Rouf · Tgl: 19 Nov", "28 file (23 Okt–19 Nov), tidak ada yang bolong", "done"),
    (8, "data", "Cari dataset pendukung", "Indonesia 2022 (Kaggle) + Illinois Jul 2022–Jun 2025", "PIC: Rouf · Tgl: 23 Nov", "47 rb + 868 rb baris Indonesia", "done"),
    (9, "data", "Simpan data ke storage", "Gabungkan file harian ke HDFS / Google Drive", "PIC: Rouf · Tgl: ____", "data_gabungan.csv siap; tinggal upload ke Drive", "doing"),
    (10, "prep", "Cleaning data", "Hapus duplikat, format durasi, tanggal & tag", "PIC: Rafi · Tgl: 10 Nov", "5.432 baris bersih (28 hari)", "done"),
    (11, "prep", "Feature engineering", "Jam upload, rasio like/view, panjang judul, jumlah tag", "PIC: Rafi · Tgl: 10 Nov", "4.081 video unik", "done"),
    (12, "prep", "EDA dengan PySpark", "Kategori terpopuler, jam upload terbaik, durasi", "PIC: Rafi · Tgl: 10 Nov", "6 tabel + 3 grafik", "done"),
    (13, "model", "Labeling popularitas", "Populer = views ≥ persentil 75", "PIC: Akmal · Tgl: 10 Nov", "Batas 400.816 views", "done"),
    (14, "model", "Training model", "Random Forest / Logistic Regression di Spark MLlib", "PIC: Akmal · Tgl: 10 Nov", "analisis/modeling.py", "done"),
    (15, "model", "Evaluasi model", "Akurasi, precision, recall, F1-score", "PIC: Akmal · Tgl: 10 Nov", "RF: akurasi 84%, AUC 0,90", "done"),
    (16, "lap", "Dashboard visualisasi", "Streamlit + Plotly", "PIC: Iklimatul · Tgl: 23 Nov", "dashboard/app.py (9 tab)", "done"),
    (17, "lap", "Interpretasi hasil", "Simpulkan faktor penentu popularitas", "PIC: Adam · Tgl: 23 Nov", "Interpretasi_Hasil.md + tren 2022–2025", "done"),
    (18, "lap", "Laporan akhir", "Bab 1–5 + lampiran kode", "PIC: Iklimatul · Tgl: 23 Nov", "laporan/*.docx; isi NIM", "done"),
    (19, "lap", "Slide presentasi", "Maks. 10–12 slide", "PIC: Iklimatul · Tgl: 23 Nov", "13 slide PDF + naskah", "done"),
    (20, "lap", "Latihan & demo", "Gladi presentasi + demo dashboard", "PIC: Semua · Tgl: ____", "Latihan pakai naskah", "todo"),
]

# Catatan progres di tabel halaman 2
CAT = {
    4: "Selesai 23 Okt", 5: "Selesai 23 Okt", 6: "Selesai 23 Okt (193 video)",
    7: "28 file, 23 Okt–19 Nov", 8: "2022 + Illinois 2022–25, 23 Nov",
    9: "Tinggal upload ke Drive", 10: "Diulang 19 Nov (28 hari)", 11: "Diulang 19 Nov", 12: "Diulang 19 Nov",
    13: "Diulang 19 Nov", 14: "Diulang 19 Nov", 15: "Diulang 19 Nov", 16: "Diperbarui 23 Nov (9 tab)",
    17: "Diperbarui 23 Nov", 18: "Diperbarui 23 Nov (isi NIM)", 19: "Diperbarui 23 Nov", 20: "Sebelum presentasi",
}
CATATAN_BAWAH = ("Catatan: pengambilan data selesai 19 Nov (28 hari, 23 Okt–19 Nov, tanpa hari bolong); scheduled task di VPS boleh dihentikan. "
                 "Semua analisis sudah dijalankan ulang dengan data 28 hari; 23 Nov ditambah tren 2022–2025 dari dataset Illinois. Sisa: upload data_gabungan.csv ke Drive (#09), "
                 "lengkapi NIM & identitas kampus di laporan, lalu latihan presentasi & demo dashboard (#20).")

KET = ["Tentukan ketua dan bagi peran anggota", "Sepakati topik trending YouTube Indonesia", "Rumuskan judul proyek",
       "5 pertanyaan: kategori, jam upload, durasi/judul/tag, lama trending, prediksi populer",
       "Aktifkan YouTube Data API v3 di Google Cloud Console", "Python mengambil video trending (chart=mostPopular, regionCode=ID)",
       "Jalankan script otomatis tiap hari 3–4 minggu", "Dataset trending Indonesia 2022 dan 2022–2025 sebagai pembanding",
       "Gabungkan seluruh data ke HDFS / Google Drive", "Hapus duplikat, ubah format durasi (ISO 8601), tanggal, tag",
       "Jam & hari upload, rasio like/view, panjang judul, jumlah tag, lama trending", "Statistik deskriptif dan grafik awal",
       "Tentukan kriteria \"populer\" (views di atas persentil 75)", "Random Forest / Logistic Regression di Spark MLlib",
       "Akurasi, precision, recall, F1-score, feature importance", "Streamlit + Plotly, filter kategori & tanggal",
       "Simpulkan faktor penentu popularitas video", "Bab 1–5 + lampiran kode", "10–12 slide", "Gladi presentasi dan demo dashboard"]
BUKTI = ["Daftar nama & peran", "Topik tercatat", "Judul final", "Rumusan_Masalah.md", "API key berfungsi", "trending_2026-10-23.csv",
         "Kumpulan file harian", "Dataset terunduh", "Satu dataset terpusat", "Dataset bersih", "Tabel fitur", "Tabel EDA + grafik",
         "Kolom label", "Model terlatih", "Tabel hasil evaluasi", "Link dashboard", "Poin kesimpulan", "File laporan", "File slide",
         "Siap presentasi"]

DETAIL_1 = [
    (1, "plan", "Bentuk kelompok", [
        ("Ketua", "Adam – koordinasi, jadwal, rumusan masalah (#04), interpretasi hasil (#17)."),
        ("Anggota", "Rouf – pengumpulan & penyimpanan data (#05–#09). Rafi – cleaning, feature engineering, EDA (#10–#12). "
                    "Akmal – labeling, training & evaluasi model (#13–#15). Iklimatul – dashboard, laporan & slide (#16, #18, #19)."),
        ("Tanggal", "____"),
        ("Bukti", "Daftar nama dan peran anggota."),
    ]),
    (2, "plan", "Pilih topik", [
        ("Topik", "Video trending (terpopuler) YouTube Indonesia."),
        ("Alasan", "Data gratis lewat YouTube Data API v3, bertambah setiap hari (cocok untuk Big Data), "
                   "dan relevan dengan konsumsi konten di Indonesia."),
        ("Tanggal", "____"),
    ]),
    (3, "plan", "Tentukan judul", [
        ("Judul", "Analisis Data Trending YouTube Indonesia untuk Mengidentifikasi Faktor Penentu Popularitas "
                  "Video Menggunakan Apache Spark."),
        ("Unsur", "Objek: trending YouTube ID · Tujuan: faktor penentu popularitas · Alat: Apache Spark (PySpark + MLlib)."),
        ("Tanggal", "____"),
    ]),
    (4, "plan", "Rumusan masalah", [
        ("Isi", "5 pertanyaan: (1) kategori dominan; (2) jam/hari upload terbaik; (3) pengaruh durasi, judul, tag; "
                "(4) cepat masuk & lama bertahan di trending; (5) bisakah populer diprediksi & faktor terpentingnya."),
        ("Cara jawab", "P1–P4 dijawab lewat EDA (#12); P5 lewat model Random Forest / Logistic Regression (#14–#15)."),
        ("Jawaban", "Jawaban akhir (data 28 hari) di Interpretasi_Hasil.md dan Bab 4–5 laporan."),
        ("Bukti", "Rumusan_Masalah.md. Selesai 23 Okt."),
    ]),
    (5, "data", "Buat API key", [
        ("Langkah", "Google Cloud Console → buat project → aktifkan YouTube Data API v3 → buat API key."),
        ("Keamanan", "Key dibatasi hanya untuk YouTube Data API v3; disimpan di api_key.txt / env var, tidak di-commit ke GitHub."),
        ("Kuota", "10.000 unit/hari; pemakaian ±5 unit per pengambilan."),
        ("Bukti", "Uji coba berhasil mengambil data. Selesai 23 Okt."),
    ]),
    (6, "data", "Script ambil data trending", [
        ("File", "pengumpulan_data/ambil_trending.py (hanya library bawaan Python)."),
        ("Cara kerja", "videos.list chart=mostPopular, regionCode=ID, 50 video/halaman + paginasi; "
                       "nama kategori dari videoCategories.list."),
        ("Output", "data/trending_YYYY-MM-DD.csv, 20 kolom (judul, channel, kategori, durasi, tag, views, like, komentar, dll)."),
        ("Bukti", "trending_2026-10-23.csv berisi 193 video. Selesai 23 Okt."),
    ]),
]

DETAIL_2 = [
    (10, "prep", "Cleaning data", [
        ("File", "analisis/preprocessing_eda.py, fungsi cleaning()."),
        ("Langkah", "Ubah tipe angka & tanggal; buang duplikat per (video, tanggal); durasi ISO 8601 → detik; "
                    "tag dipecah jadi daftar; baris tanpa views dibuang."),
        ("Hasil", "5.432 baris snapshot dari 28 hari (23 Okt–19 Nov), ±194 video per hari."),
        ("Bukti", "analisis/output/data_gabungan.csv. Diulang 19 Nov."),
    ]),
    (11, "prep", "Feature engineering", [
        ("Bentuk", "Satu baris per video (snapshot terakhir) + agregat selama trending."),
        ("Fitur", "Jam & hari upload (WIB), akhir pekan, durasi, panjang judul, jumlah kata & tag, panjang deskripsi, "
                  "HD, caption, jam sampai trending, lama trending, rank terbaik, rasio like/view & komentar/view."),
        ("Bukti", "analisis/output/fitur_video.csv (4.081 video unik). Diulang 19 Nov."),
    ]),
    (12, "prep", "EDA dengan PySpark", [
        ("Kategori", "Game mendominasi: 3.180 dari 4.081 video (78%). Musik bertahan paling lama (rata-rata 2 hari)."),
        ("Waktu", "Upload terbanyak jam 16–19 WIB (puncak 17.00); hari upload hampir merata."),
        ("Durasi", "Pola U: 1–4 menit (46%) dan > 60 menit (36%) paling sering populer; 10–20 menit terendah (9%)."),
        ("Bukti", "eda_*.csv + grafik_kategori/jam_upload/durasi.png. Diulang 19 Nov."),
    ]),
    (13, "model", "Labeling popularitas", [
        ("Aturan", "Populer = views ≥ persentil 75 = 400.816 views."),
        ("Hasil", "1.021 video populer, 3.060 tidak populer (25% : 75%)."),
        ("Beda", "Video populer rata-rata lebih panjang (123 vs 92 menit) dan judulnya lebih pendek (56 vs 62 karakter)."),
        ("Bukti", "Kolom populer di fitur_video.csv, eda_label.csv. Diulang 19 Nov."),
    ]),
    (14, "model", "Training model", [
        ("File", "analisis/modeling.py (Spark MLlib)."),
        ("Cara", "Split 80/20; 3-fold cross validation; bobot kelas karena data tidak seimbang. Fitur hanya karakteristik "
                 "video (views, like, komentar tidak dipakai agar label tidak bocor)."),
        ("Model", "Random Forest terbaik: 200 pohon, kedalaman 12. Logistic Regression sebagai pembanding."),
        ("Bukti", "Selesai 10 Nov, diulang 19 Nov (3.320 latih / 761 uji)."),
    ]),
    (15, "model", "Evaluasi model", [
        ("RF", "Akurasi 84,4% · precision 0,72 · recall 0,61 · F1 0,66 · AUC 0,90."),
        ("LR", "Akurasi 65,8% · precision 0,39 · recall 0,64 · F1 0,48 · AUC 0,68."),
        ("Baseline", "Selalu tebak tidak populer = 75,0%. RF jelas lebih baik, LR tidak."),
        ("Terpenting", "Durasi, panjang deskripsi, jam upload, jam sampai trending, panjang judul, jumlah tag."),
        ("Bukti", "model_evaluasi.csv, model_feature_importance.csv, grafik_feature_importance.png."),
    ]),
]

DETAIL_3 = [
    (7, "data", "Jadwal ambil data harian", [
        ("Cara", "Scheduled Task Coolify (Docker) di VPS, setiap hari 12.00 WIB."),
        ("Hasil", "28 file trending_YYYY-MM-DD.csv (23 Okt–19 Nov), tanpa hari bolong, ±194 video per hari."),
        ("Bukti", "pengumpulan_data/data/. Selesai 19 Nov; task di VPS boleh dihentikan."),
    ]),
    (8, "data", "Cari dataset pendukung", [
        ("Data", "Trending YouTube Indonesia 1 Jan–13 Sep 2022: 47.321 baris, 5.685 video (Kaggle Hamdani via GitHub tmtsmrsl)."),
        ("Temuan", "Game 11% → 78%; lama trending 8,3 → 1,3 hari; video > 60 menit 4,9% → 40%."),
        ("Data 2", "Univ. Illinois Jul 2022–Jun 2025: arsip 26 GB dibaca streaming, disaring 867.712 baris Indonesia."),
        ("Tren", "2022–2025 stabil (Game 11–15%, bertahan 11–15 hari); putus di 2026 setelah halaman Trending dihapus 21 Jul 2025."),
        ("Bukti", "dataset_pendukung/, perbandingan_2022.py, tren_2022_2025.py, banding_*.csv, tren_*.csv. Selesai 23 Nov."),
    ]),
    (16, "lap", "Dashboard visualisasi", [
        ("File", "dashboard/app.py (Streamlit + Plotly). Jalankan: streamlit run dashboard/app.py"),
        ("Isi", "9 tab: Ringkasan, Kategori, Waktu upload, Durasi/judul/tag, Lama trending, Model, "
                "Pembanding 2022, Tren 2022–2026, Data. Filter kategori & tanggal."),
        ("Bukti", "Selesai 19 Nov; 23 Nov ditambah tab Tren dan tampilan dirapikan (tab Ringkasan di depan)."),
    ]),
    (17, "lap", "Interpretasi hasil", [
        ("Isi", "Jawaban P1–P5, perbandingan 2022 vs 2026, tren 2022–2025, saran kreator, keterbatasan."),
        ("Inti", "Game & live panjang mendominasi; 24 jam pertama menentukan; durasi faktor terpenting."),
        ("Bukti", "Interpretasi_Hasil.md. Diperbarui 23 Nov."),
    ]),
    (18, "lap", "Laporan akhir", [
        ("File", "laporan/Laporan_Akhir_Trending_YouTube_Indonesia.docx, dibuat oleh laporan/buat_laporan.py."),
        ("Isi", "Ringkasan, Bab 1–5 (termasuk tren 2022–2025), pustaka, lampiran (tugas, cara menjalankan, kode)."),
        ("Sisa", "Isi NIM & identitas kampus; Update Field daftar isi di Word."),
    ]),
    (19, "lap", "Slide presentasi", [
        ("File", "presentasi/Presentasi_Akhir_Trending_YouTube.pdf + naskah, dibuat oleh buat_presentasi_akhir.py."),
        ("Isi", "13 slide: latar, data, metode, P1–P5, pembanding 2022, tren 2022–2025, kesimpulan, demo."),
        ("Bukti", "Selesai 19 Nov, diperbarui 23 Nov."),
    ]),
]


def kanvas():
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    return fig, ax


def kartu(ax, x, y, w, h, k):
    no, fase, judul, ket, pic, cat, kol = k
    ax.add_patch(Rectangle((x + .03, y + .04), w, h, color="#00000022", lw=0))
    ax.add_patch(Rectangle((x, y), w, h, color=WARNA[fase], lw=0))
    ax.text(x + w - .06, y + .08, f"#{no:02d}", fontsize=6, color="#666", ha="right", va="top")
    t = ("✔ " if kol == "done" else "") + judul
    yy = y + .08
    for b in textwrap.wrap(t, 15):
        ax.text(x + .07, yy, b, fontsize=7.6, weight="bold", color="#222", va="top"); yy += .14
    yy += .03
    for b in textwrap.wrap(ket, 24):
        ax.text(x + .07, yy, b, fontsize=6.3, color="#333", va="top"); yy += .11
    if cat:
        yy += .02
        warna = "#1d5d2c" if kol == "done" else "#8a4b00"
        for b in textwrap.wrap("▶ " + cat, 22):
            ax.text(x + .07, yy, b, fontsize=6, color=warna, style="italic", va="top"); yy += .105
    ly = y + h - .2
    ax.plot([x + .07, x + w - .07], [ly, ly], ls=(0, (2, 1.5)), lw=.5, color="#888")
    ax.text(x + .07, ly + .05, pic, fontsize=5.6, color="#555", va="top")


def halaman1(pdf):
    fig, ax = kanvas()
    ax.text(.45, .45, "Kanban Board – Analisis Trending YouTube Indonesia", fontsize=19, weight="bold", color="#222", va="top")
    ax.text(.45, .82, "Judul: ", fontsize=9, color="#555", va="top")
    ax.text(.85, .82, "Analisis Data Trending YouTube Indonesia untuk Mengidentifikasi Faktor Penentu Popularitas Video "
            "Menggunakan Apache Spark", fontsize=9, color="#555", style="italic", va="top")
    ax.text(.45, 1.0, f"Mata Kuliah Big Data (7ITA1) · Anggota: Adam (ketua), Rouf, Rafi, Akmal, Iklimatul · Update progres: {TGL}",
            fontsize=9, color="#555", va="top")
    lx = .45
    for kode, label in [("plan", "Kuning = Perencanaan"), ("data", "Biru = Pengumpulan Data"), ("prep", "Hijau = Preprocessing & EDA"),
                        ("model", "Pink = Modeling & Evaluasi"), ("lap", "Oranye = Visualisasi, Laporan & Presentasi")]:
        ax.add_patch(Rectangle((lx, 1.25), .16, .14, facecolor=WARNA[kode], edgecolor="#bbb", lw=.5))
        ax.text(lx + .22, 1.32, label, fontsize=7.5, color="#333", va="center")
        lx += .32 + len(label) * .062

    ax.add_patch(FancyBboxPatch((.45, 1.55), W - .9, 6.35, boxstyle="round,pad=0,rounding_size=.06",
                                fc="#EEE7DD", ec="#B9AC95", lw=1.2))
    cw, ch, gap = 1.24, 1.22, .08
    # (id, nama, warna header, jumlah kolom kartu)
    n_done = sum(k[6] == "done" for k in K)
    kolom = [("backlog", "BACKLOG", "#6B6B6B", 1), ("todo", "TO DO", "#2F6DB3", 1),
             ("doing", "DOING", "#D38A12", 1), ("done", "DONE", "#2E8B47", 5 if n_done > 16 else 4)]
    kolom = [c for c in kolom if c[0] != "backlog" or any(k[6] == "backlog" for k in K)]
    total = sum(n * cw + (n - 1) * gap + .24 for *_, n in kolom) + .12 * (len(kolom) - 1)
    x = (W - total) / 2
    for kid, nama, warna, n in kolom:
        pw = n * cw + (n - 1) * gap + .24
        ax.add_patch(FancyBboxPatch((x, 1.67), pw, 6.1, boxstyle="round,pad=0,rounding_size=.04",
                                    fc="#FAF7F1", ec="#C9BFAE", lw=.6, ls="--"))
        isi = [k for k in K if k[6] == kid]
        ax.add_patch(FancyBboxPatch((x + .1, 1.77), pw - .2, .3, boxstyle="round,pad=0,rounding_size=.03", fc=warna, ec="none"))
        ax.text(x + pw / 2, 1.92, f"{nama} ({len(isi)})", fontsize=10 if n == 1 else 11, weight="bold",
                color="white", ha="center", va="center")
        for i, k in enumerate(isi):
            r, c = divmod(i, n)
            kartu(ax, x + .12 + c * (cw + gap), 2.2 + r * (ch + .14), cw, ch, k)
        x += pw + .12
    for i, b in enumerate(textwrap.wrap(CATATAN_BAWAH, 210)):
        ax.text(.45, 7.98 + i * .13, b, fontsize=7, color="#666", va="top")
    pdf.savefig(fig); plt.close(fig)


def halaman2(pdf):
    fig, ax = kanvas()
    ax.text(.45, .45, "Isi Setiap Sticky Note", fontsize=19, weight="bold", color="#222", va="top")
    ax.text(.45, .82, f"Salin ke sticky note fisik. Warna kertas mengikuti fase. Kolom posisi menunjukkan progres per {TGL}.",
            fontsize=8.5, color="#555", va="top")
    POS = {"backlog": "Backlog", "todo": "To Do", "doing": "Doing", "done": "Done"}
    cols = [("", .28), ("No", .38), ("Judul (tulis besar)", 1.75), ("Keterangan singkat", 4.25), ("Hasil / bukti selesai", 1.55),
            ("Posisi", .65), ("Catatan progres", 1.93)]
    x0, y0, rh = .45, 1.1, .3
    x = x0
    for nama, w in cols:
        ax.add_patch(Rectangle((x, y0), w, rh, fc="#3A3A3A", ec="#aaa", lw=.6))
        ax.text(x + .07, y0 + rh / 2, nama, fontsize=7.3, weight="bold", color="white", va="center")
        x += w
    for i, k in enumerate(K):
        y = y0 + rh * (i + 1)
        vals = ["", f"{k[0]:02d}", k[2], KET[i], BUKTI[i], POS[k[6]], CAT.get(k[0], "")]
        x = x0
        for j, (nama, w) in enumerate(cols):
            ax.add_patch(Rectangle((x, y), w, rh, fc=WARNA[k[1]] if j == 0 else "white", ec="#aaa", lw=.6))
            tebal = j == 5 and k[6] in ("doing", "done")
            ax.text(x + .07, y + rh / 2, vals[j], fontsize=7, color="#222", va="center", weight="bold" if tebal else "normal")
            x += w
    pdf.savefig(fig); plt.close(fig)


def halaman_detail(pdf, judul, sub, detail, bh):
    fig, ax = kanvas()
    ax.text(.45, .45, judul, fontsize=19, weight="bold", color="#222", va="top")
    ax.text(.45, .82, sub, fontsize=8.5, color="#555", va="top")
    bw, gx, gy = 3.53, .1, .15
    for i, (no, fase, nama, isi) in enumerate(detail):
        r, c = divmod(i, 3)
        x, y = .45 + c * (bw + gx), 1.15 + r * (bh + gy)
        ax.add_patch(Rectangle((x, y), bw, bh, fc="white", ec="#bbb", lw=.7))
        ax.add_patch(Rectangle((x, y), bw, .32, fc=WARNA[fase], ec="#bbb", lw=.7))
        ax.text(x + .1, y + .16, f"✔ #{no:02d}  {nama}", fontsize=9, weight="bold", color="#222", va="center")
        yy = y + .45
        for label, teks in isi:
            ax.text(x + .1, yy, label, fontsize=7, weight="bold", color="#444", va="top")
            for b in textwrap.wrap(teks, 46):
                ax.text(x + 1.0, yy, b, fontsize=7, color="#222", va="top"); yy += .13
            yy += .07
    pdf.savefig(fig); plt.close(fig)


def main():
    with open(PDF, "rb") as f:
        lama = PdfReader(io.BytesIO(f.read()))
    repo = "Repo: github.com/AbdurRouf05/trending-youtube-indonesia"
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        halaman1(pdf)
        halaman2(pdf)
        halaman_detail(pdf, "Detail Kartu Done", f"Penjelasan singkat setiap kartu yang sudah selesai (per {TGL}). {repo}",
                       DETAIL_1, 2.15)
        halaman_detail(pdf, "Detail Kartu Done (lanjutan) – Hasil Analisis",
                       f"Kartu #10–#15 selesai 10 Nov dan dijalankan ulang {TGL} dengan data lengkap 28 hari (23 Okt–19 Nov).",
                       DETAIL_2, 2.6)
        halaman_detail(pdf, "Detail Kartu Done (lanjutan) – Data, Pembanding & Hasil Akhir",
                       f"Kartu yang selesai setelah 10 Nov (per {TGL}).", DETAIL_3, 2.75)
    baru = PdfReader(buf).pages
    w = PdfWriter()
    w.add_page(baru[0]); w.add_page(baru[1])
    w.add_page(lama.pages[HAL_CARA])
    w.add_page(baru[2]); w.add_page(baru[3]); w.add_page(baru[4])
    with open(PDF, "wb") as f:
        w.write(f)
    print(f"Tersimpan: {PDF} ({len(w.pages)} halaman)")


if __name__ == "__main__":
    main()
