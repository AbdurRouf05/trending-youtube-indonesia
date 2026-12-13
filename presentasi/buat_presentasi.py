"""
Membuat slide presentasi progres (PDF) dan naskah pembicara (PDF) dari hasil di analisis/output/.

    python presentasi/buat_presentasi.py

Butuh: matplotlib, pandas, reportlab. Jalankan setelah preprocessing_eda.py dan modeling.py,
supaya semua angka di slide sama dengan hasil analisis terbaru.
"""

import os
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analisis", "output")
DIR = os.path.dirname(os.path.abspath(__file__))
SLIDE_PDF = os.path.join(DIR, "progres_10nov", "Presentasi_Progres_10Nov2026.pdf")
NASKAH_PDF = os.path.join(DIR, "progres_10nov", "Naskah_Presentasi_10Nov2026.pdf")

W, H = 13.33, 7.5
BG = "#fcfcfb"
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
BIRU = "#2a78d6"          # sorotan (data yang sedang dibahas)
ABU = "#c3c2b7"           # data pembanding
GRID = "#e4e3df"
AKSEN = "#c0392b"         # judul angka besar
FASE = {"plan": "#FFF3A6", "data": "#C2E2FB", "prep": "#CBF1C6", "model": "#FFCADF", "lap": "#FFD9A6"}

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "font.size": 12})


# ----------------------------------------------------------------- data
def baca(nama):
    return pd.read_csv(os.path.join(OUT, nama), encoding="utf-8-sig")


fitur = baca("fitur_video.csv")
kategori = baca("eda_kategori.csv")
jam = baca("eda_jam_upload.csv")
durasi = baca("eda_durasi.csv")
evaluasi = baca("model_evaluasi.csv").set_index("model")
importance = baca("model_feature_importance.csv")
gabungan = baca("data_gabungan.csv")

N_VIDEO = len(fitur)
N_BARIS = len(gabungan)
N_HARI = gabungan["trending_date"].nunique()
TGL_AWAL, TGL_AKHIR = gabungan["trending_date"].min(), gabungan["trending_date"].max()
BATAS_POP = int(fitur.loc[fitur["populer"] == 1, "view_count"].min())
N_POP = int(fitur["populer"].sum())
GAME = int(kategori.loc[kategori["category_name"] == "Game", "jumlah_video"].iloc[0])
PCT_GAME = GAME / N_VIDEO
LAMA = fitur["lama_trending_hari"].value_counts().sort_index()
PCT_1HARI = LAMA.get(1, 0) / N_VIDEO
RATA_LAMA = fitur["lama_trending_hari"].mean()
MED_JAM = fitur["jam_sampai_trending"].median()
PCT_24J = (fitur["jam_sampai_trending"] <= 24).mean()
RF, LR = evaluasi.loc["Random Forest"], evaluasi.loc["Logistic Regression"]
BASELINE = (RF["TN"] + RF["FP"]) / (RF["TN"] + RF["FP"] + RF["TP"] + RF["FN"])  # di data uji

NAMA_FITUR = {
    "durasi_menit": "Durasi video", "panjang_deskripsi": "Panjang deskripsi",
    "jam_sampai_trending": "Umur video saat masuk trending", "panjang_judul": "Panjang judul",
    "jumlah_tag": "Jumlah tag", "jam_upload": "Jam upload", "jumlah_kata_judul": "Jumlah kata di judul",
    "ada_caption": "Ada subtitle (caption)", "category_name = Game": "Kategori Game",
}


BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
         "Oktober", "November", "Desember"]


def tgl(iso):
    t, b, h = map(int, iso.split("-"))
    return f"{h} {BULAN[b]} {t}"


def rb(n):
    return f"{n / 1000:,.0f} rb".replace(",", ".")


def angka(n):
    return f"{n:,.0f}".replace(",", ".")


def persen(p, d=0):
    return f"{p * 100:.{d}f}%".replace(".", ",")


# ----------------------------------------------------------------- kerangka slide
class Slide:
    no = 0

    def __init__(self, judul, sub=None):
        Slide.no += 1
        self.fig = plt.figure(figsize=(W, H), facecolor=BG)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        ax = self.ax
        ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), .18, H, color=BIRU, lw=0))
        if judul:
            ax.text(.7, .75, judul, fontsize=28, weight="bold", color=INK, va="top")
        if sub:
            ax.text(.7, 1.45, sub, fontsize=15, color=INK2, va="top")
        ax.text(W - .5, H - .3, f"{Slide.no}", fontsize=11, color=MUTED, ha="right")
        ax.text(.7, H - .3, "Analisis Trending YouTube Indonesia · Big Data 7ITA1", fontsize=10, color=MUTED)

    def teks(self, x, y, s, size=16, color=INK, lebar=60, weight="normal", spasi=1.45):
        for b in textwrap.wrap(s, lebar):
            self.ax.text(x, y, b, fontsize=size, color=color, va="top", weight=weight)
            y += size / 72 * spasi
        return y

    def poin(self, x, y, daftar, size=17, lebar=55, jarak=.22):
        for p in daftar:
            self.ax.text(x, y, "•", fontsize=size, color=BIRU, va="top", weight="bold")
            y = self.teks(x + .35, y, p, size=size, lebar=lebar) + jarak
        return y

    def kotak_angka(self, x, y, w, h, nilai, label, warna=BIRU):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.12",
                                         fc="white", ec=GRID, lw=1.2))
        self.ax.text(x + w / 2, y + h * .42, nilai, fontsize=34, weight="bold", color=warna, ha="center", va="center")
        self.ax.text(x + w / 2, y + h * .78, label, fontsize=13, color=INK2, ha="center", va="center")

    def grafik(self, rect):
        ax = self.fig.add_axes(rect, facecolor=BG)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        return ax

    def simpan(self, pdf):
        pdf.savefig(self.fig, facecolor=BG)
        plt.close(self.fig)


def rapikan(ax, sumbu="x"):
    ax.grid(axis=sumbu, color=GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


# ----------------------------------------------------------------- slide-slide
def s_judul(pdf):
    s = Slide(None)
    ax = s.ax
    ax.text(.9, 2.0, "Analisis Data Trending YouTube Indonesia", fontsize=36, weight="bold", color=INK, va="top")
    s.teks(.9, 2.9, "untuk Mengidentifikasi Faktor Penentu Popularitas Video Menggunakan Apache Spark",
           size=20, color=INK2, lebar=70)
    ax.plot([.9, 5.5], [4.2, 4.2], color=BIRU, lw=4)
    ax.text(.9, 4.55, "Presentasi Progres · 10 November 2026", fontsize=17, color=INK, va="top", weight="bold")
    ax.text(.9, 5.1, "Kelompok: Adam (ketua), Rouf, Rafi, Akmal, Iklimatul", fontsize=16, color=INK2, va="top")
    ax.text(.9, 5.55, "Mata Kuliah Big Data (7ITA1)", fontsize=16, color=INK2, va="top")
    s.simpan(pdf)


def s_latar(pdf):
    s = Slide("Kenapa topik ini?", "Setiap hari YouTube punya daftar video paling populer di Indonesia")
    s.poin(.9, 2.3, [
        "Pertanyaannya: video seperti apa yang bisa masuk daftar itu?",
        "Apakah kategorinya, jam uploadnya, durasinya, atau judulnya yang berpengaruh?",
        "Datanya gratis dari YouTube Data API dan bertambah setiap hari, jadi cocok untuk Big Data.",
        "Kami mengolahnya dengan Apache Spark: PySpark untuk mengolah data, MLlib untuk model prediksi.",
    ], lebar=48)
    x0 = 8.3
    s.kotak_angka(x0, 2.2, 4.2, 1.6, "±192", "video populer per hari")
    s.kotak_angka(x0, 4.1, 4.2, 1.6, "12.00 WIB", "data diambil otomatis tiap hari")
    s.simpan(pdf)


def s_pertanyaan(pdf):
    s = Slide("5 pertanyaan yang ingin dijawab")
    daftar = [
        ("1", "Kategori apa yang paling mendominasi?", "EDA"),
        ("2", "Jam dan hari upload kapan yang paling sering trending?", "EDA"),
        ("3", "Apakah durasi, judul, dan tag berpengaruh?", "EDA"),
        ("4", "Seberapa cepat video masuk trending, dan berapa lama bertahan?", "EDA"),
        ("5", "Bisakah kita memprediksi video akan populer atau tidak?", "Model"),
    ]
    y = 1.85
    for no, q, cara in daftar:
        warna = FASE["prep"] if cara == "EDA" else FASE["model"]
        s.ax.add_patch(FancyBboxPatch((.9, y), 11.5, .76, boxstyle="round,pad=0,rounding_size=.1", fc="white", ec=GRID))
        s.ax.add_patch(plt.Circle((1.35, y + .38), .26, color=BIRU))
        s.ax.text(1.35, y + .38, no, fontsize=17, weight="bold", color="white", ha="center", va="center")
        s.ax.text(1.9, y + .38, q, fontsize=17, color=INK, va="center")
        s.ax.add_patch(FancyBboxPatch((11.0, y + .17), 1.2, .42, boxstyle="round,pad=0,rounding_size=.08", fc=warna, ec="none"))
        s.ax.text(11.6, y + .38, cara, fontsize=13, weight="bold", color=INK, ha="center", va="center")
        y += .9
    s.teks(.9, 6.45, "EDA = melihat pola di data lewat tabel dan grafik. Model = komputer belajar dari data untuk menebak.",
           size=13, color=INK2, lebar=120)
    s.simpan(pdf)


def s_alur(pdf):
    s = Slide("Alur kerja", "Dari YouTube sampai kesimpulan")
    tahap = [
        ("YouTube\nData API", "data", "Ambil ±192 video\npopuler"),
        ("Server VPS", "data", "Otomatis tiap hari\njam 12.00 WIB"),
        ("Cleaning\n(PySpark)", "prep", "Buang duplikat,\nrapikan format"),
        ("Fitur & EDA\n(PySpark)", "prep", "Hitung jam upload,\ndurasi, dll."),
        ("Model\n(Spark MLlib)", "model", "Tebak video\npopuler / tidak"),
        ("Dashboard\n& Laporan", "lap", "Sampaikan\nhasilnya"),
    ]
    bw, gap, y = 1.75, .32, 2.6
    for i, (nama, fase, ket) in enumerate(tahap):
        x = .9 + i * (bw + gap)
        s.ax.add_patch(FancyBboxPatch((x, y), bw, 1.5, boxstyle="round,pad=0,rounding_size=.14", fc=FASE[fase], ec="none"))
        s.ax.text(x + bw / 2, y + .75, nama, fontsize=15, weight="bold", color=INK, ha="center", va="center")
        s.ax.text(x + bw / 2, y + 2.0, ket, fontsize=12.5, color=INK2, ha="center", va="top")
        if i < len(tahap) - 1:
            s.ax.add_patch(FancyArrowPatch((x + bw + .03, y + .75), (x + bw + gap - .03, y + .75),
                                           arrowstyle="-|>", mutation_scale=18, color=MUTED, lw=1.5))
        if i == 5:
            s.ax.text(x + bw / 2, y - .25, "berikutnya", fontsize=11, color=MUTED, ha="center", style="italic")
    s.teks(.9, 5.7, "Lima tahap pertama sudah berjalan. Tahap terakhir (dashboard dan laporan) dikerjakan minggu ini.",
           size=15, color=INK, lebar=110)
    s.simpan(pdf)


def s_data(pdf):
    s = Slide("Data yang sudah terkumpul", f"Periode {tgl(TGL_AWAL)} sampai {tgl(TGL_AKHIR)}")
    kotak = [(f"{N_HARI}", "hari data, tanpa bolong"), (angka(N_BARIS), "baris data mentah"),
             (angka(N_VIDEO), "video berbeda"), ("20", "kolom informasi per video")]
    for i, (v, l) in enumerate(kotak):
        s.kotak_angka(.9 + i * 3.0, 2.1, 2.75, 1.7, v, l)
    s.poin(.9, 4.4, [
        "Setiap baris = satu video pada satu hari: judul, channel, kategori, jam upload, durasi, tag, views, like, komentar.",
        f"Satu video bisa muncul beberapa hari, jadi {angka(N_BARIS)} baris menjadi {angka(N_VIDEO)} video unik.",
        "Target 3–4 minggu, jadi pengambilan data masih berjalan sampai sekitar 13–20 November.",
    ], size=15, lebar=95)
    s.simpan(pdf)


def s_progres(pdf):
    s = Slide("Progres proyek (Kanban)", "20 tugas, posisi per 10 November 2026")
    kolom = [("Selesai", 12, "#2E8B47", "Perencanaan, script data, cleaning, fitur, EDA, label, model, evaluasi"),
             ("Sedang", 3, "#D38A12", "Ambil data harian, dataset pendukung, upload ke Google Drive"),
             ("Siap dikerjakan", 3, "#2F6DB3", "Dashboard, interpretasi hasil, laporan"),
             ("Belum", 2, "#6B6B6B", "Slide akhir, latihan & demo")]
    x = .9
    total = 11.5
    for nama, n, warna, ket in kolom:
        w = total * n / 20
        s.ax.add_patch(plt.Rectangle((x, 2.2), w - .04, .8, color=warna, lw=0))
        s.ax.text(x + .15, 2.6, f"{n}", fontsize=22, weight="bold", color="white", va="center")
        x += w
    y = 3.5
    for nama, n, warna, ket in kolom:
        s.ax.add_patch(plt.Rectangle((.9, y + .05), .3, .3, color=warna, lw=0))
        s.ax.text(1.4, y + .2, f"{nama} ({n})", fontsize=16, weight="bold", color=INK, va="center")
        s.ax.text(4.3, y + .2, ket, fontsize=15, color=INK2, va="center")
        y += .7
    s.teks(.9, 6.5, "Artinya: 60% tugas sudah selesai, dan semua bagian analisis inti sudah punya hasil.",
           size=15, color=INK, lebar=110, weight="bold")
    s.simpan(pdf)


def s_kategori(pdf):
    s = Slide(f"Temuan 1: {persen(PCT_GAME)} video trending adalah Game",
              "Jumlah video per kategori (18 hari)")
    k = kategori.sort_values("jumlah_video")
    ax = s.grafik([.15, .12, .46, .64])
    warna = [BIRU if c == "Game" else ABU for c in k["category_name"]]
    ax.barh(k["category_name"], k["jumlah_video"], color=warna, height=.62)
    rapikan(ax)
    ax.set_xlabel("Jumlah video")
    for i, (c, v) in enumerate(zip(k["category_name"], k["jumlah_video"])):
        if c in ("Game", "Musik", "Blog & Orang"):
            ax.text(v + 25, i, angka(v), va="center", fontsize=12, color=INK)
    s.poin(8.4, 2.2, [
        f"{angka(GAME)} dari {angka(N_VIDEO)} video adalah Game.",
        "Paling banyak live stream dan video game Indonesia (Roblox, Minecraft, GTA, dll.).",
        "Musik di urutan kedua, dan videonya bertahan paling lama (rata-rata 2 hari).",
    ], size=15, lebar=30)
    s.simpan(pdf)


def s_jam(pdf):
    s = Slide("Temuan 2: paling banyak diupload sore hari",
              "Jumlah video trending menurut jam upload (WIB)")
    ax = s.grafik([.08, .12, .56, .62])
    warna = [BIRU if h in (16, 17, 18) else ABU for h in jam["jam_upload"]]
    ax.bar(jam["jam_upload"], jam["jumlah_video"], color=warna, width=.72)
    rapikan(ax, "y")
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("Jam upload (WIB)")
    ax.set_ylabel("Jumlah video")
    puncak = jam.loc[jam["jumlah_video"].idxmax()]
    ax.text(puncak["jam_upload"], puncak["jumlah_video"] + 5, f"{int(puncak['jumlah_video'])}",
            ha="center", fontsize=12, color=INK)
    s.poin(8.9, 2.2, [
        "Puncaknya jam 16.00–18.00 WIB, saat orang pulang sekolah atau kerja.",
        "Hari paling ramai: Jumat, Minggu, Sabtu (menjelang dan saat akhir pekan).",
        "Tapi jam upload tidak terlalu menentukan jumlah views.",
    ], size=15, lebar=27)
    s.simpan(pdf)


def s_durasi(pdf):
    s = Slide("Temuan 3: video panjang justru paling banyak ditonton",
              "Median views per kelompok durasi")
    d = durasi.copy()
    d["kelompok_durasi"] = d["kelompok_durasi"].str.replace("�", "–")
    ax = s.grafik([.08, .12, .55, .62])
    warna = [BIRU if k.startswith(">") else ABU for k in d["kelompok_durasi"]]
    ax.bar(d["kelompok_durasi"], d["median_views"], color=warna, width=.62)
    rapikan(ax, "y")
    ax.set_ylabel("Median views")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: rb(v) if v else "0"))
    for i, v in enumerate(d["median_views"]):
        ax.text(i, v + 4000, rb(v), ha="center", fontsize=12, color=INK)
    s.poin(8.4, 2.2, [
        "Video lebih dari 60 menit (kebanyakan live stream) punya median views tertinggi.",
        "Video 10–20 menit justru paling rendah.",
        "Median = nilai tengah, supaya tidak terpengaruh satu-dua video yang viral.",
    ], size=15, lebar=30)
    s.simpan(pdf)


def s_cepat(pdf):
    s = Slide("Temuan 4: cepat masuk, cepat keluar",
              "Berapa hari sebuah video bertahan di daftar populer")
    ax = s.grafik([.08, .12, .5, .62])
    warna = [BIRU if h == 1 else ABU for h in LAMA.index]
    ax.bar([f"{h} hari" for h in LAMA.index], LAMA.values, color=warna, width=.62)
    rapikan(ax, "y")
    ax.set_ylabel("Jumlah video")
    for i, v in enumerate(LAMA.values):
        ax.text(i, v + 25, angka(v), ha="center", fontsize=12, color=INK)
    s.kotak_angka(8.0, 1.9, 2.4, 1.5, persen(PCT_1HARI), "hanya 1 hari")
    s.kotak_angka(10.6, 1.9, 2.4, 1.5, f"{MED_JAM:.0f} jam".replace(".", ","), "median sampai trending")
    s.poin(8.0, 3.8, [
        f"{persen(PCT_24J)} video masuk daftar populer kurang dari 24 jam setelah diupload.",
        f"Rata-rata hanya bertahan {RATA_LAMA:.1f} hari".replace(".", ",") + ", lalu diganti video baru.",
    ], size=15, lebar=34)
    s.simpan(pdf)


def s_model(pdf):
    s = Slide("Bisakah komputer menebak video populer?", f"Populer = views ≥ {angka(BATAS_POP)} (25% teratas)")
    ax = s.grafik([.08, .14, .45, .6])
    nama = ["Tebak asal\n(selalu 'tidak')", "Logistic\nRegression", "Random\nForest"]
    nilai = [BASELINE, LR["akurasi"], RF["akurasi"]]
    ax.bar(nama, [v * 100 for v in nilai], color=[ABU, ABU, BIRU], width=.58)
    rapikan(ax, "y")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Akurasi (%)")
    for i, v in enumerate(nilai):
        ax.text(i, v * 100 + 2, persen(v, 1), ha="center", fontsize=14, color=INK, weight="bold")
    s.poin(7.3, 2.2, [
        f"Model belajar dari 80% video, lalu diuji ke 20% video yang belum pernah dilihat.",
        f"Random Forest benar {persen(RF['akurasi'])} dan lebih baik dari tebak asal ({persen(BASELINE)}).",
        f"Dari video yang ditebak populer, {persen(RF['precision_populer'])} memang populer.",
        "Logistic Regression kalah dari tebak asal, jadi polanya tidak sederhana (tidak lurus).",
    ], size=15, lebar=40)
    s.simpan(pdf)


def s_faktor(pdf):
    s = Slide("Faktor yang paling menentukan", "Feature importance dari Random Forest (8 teratas)")
    imp = importance.head(8).iloc[::-1]
    label = [NAMA_FITUR.get(f, f) for f in imp["fitur"]]
    ax = s.grafik([.25, .12, .38, .62])
    warna = [BIRU if i >= len(imp) - 3 else ABU for i in range(len(imp))]
    ax.barh(label, imp["importance"] * 100, color=warna, height=.62)
    rapikan(ax)
    ax.set_xlabel("Tingkat pengaruh (%)")
    for i, v in enumerate(imp["importance"]):
        ax.text(v * 100 + .4, i, f"{v * 100:.0f}%", va="center", fontsize=12, color=INK)
    s.poin(8.9, 2.2, [
        "Durasi video paling berpengaruh.",
        "Deskripsi dan judul juga penting: video populer judulnya cenderung lebih pendek.",
        "Kategori dan hari upload hampir tidak berpengaruh.",
    ], size=15, lebar=27)
    s.simpan(pdf)


def s_kesimpulan(pdf):
    s = Slide("Kesimpulan sementara")
    s.poin(.9, 1.8, [
        f"Daftar video populer Indonesia didominasi Game ({persen(PCT_GAME)}).",
        "Video paling sering diupload sore hari (16.00–18.00 WIB) dan menjelang akhir pekan.",
        "Video panjang (> 60 menit, banyak live stream) punya views tertinggi.",
        f"Daftar berganti sangat cepat: {persen(PCT_1HARI)} video hanya muncul 1 hari.",
        f"Random Forest bisa menebak video populer dengan akurasi {persen(RF['akurasi'])}. "
        "Faktor terpenting: durasi, deskripsi, dan judul.",
    ], size=17, lebar=90, jarak=.3)
    s.ax.add_patch(FancyBboxPatch((.9, 5.75), 11.5, .75, boxstyle="round,pad=0,rounding_size=.1", fc="#FFF3A6", ec="none"))
    s.teks(1.15, 5.92, "Catatan: hasil ini dari 18 hari data. Angkanya bisa sedikit berubah setelah data lengkap.",
           size=15, color=INK, lebar=110)
    s.simpan(pdf)


def s_batasan(pdf):
    s = Slide("Keterbatasan")
    s.poin(.9, 1.8, [
        "Halaman Trending YouTube sudah dihapus sejak Juli 2025. Kami memakai daftar 'Most Popular' dari API sebagai gantinya.",
        "Jumlah dislike tidak tersedia, karena YouTube menyembunyikannya sejak 2021.",
        "Views yang tercatat adalah views saat data diambil, bukan views akhir.",
        "Label populer bersifat relatif (25% teratas di data kami), bukan ukuran mutlak.",
        "Model belum bisa disimpan sebagai file di laptop Windows, tapi bisa di server Linux.",
    ], size=17, lebar=90, jarak=.3)
    s.simpan(pdf)


def s_berikutnya(pdf):
    s = Slide("Langkah berikutnya")
    rencana = [
        ("Sampai ±20 Nov", "Rouf", "Lanjut ambil data 3–4 minggu, upload ke Google Drive"),
        ("Setelah data lengkap", "Rafi, Akmal", "Jalankan ulang analisis & model (cukup 2 perintah)"),
        ("Minggu ini", "Iklimatul", "Buat dashboard (Looker Studio / Streamlit)"),
        ("Minggu ini", "Adam", "Interpretasi hasil: jawab 5 pertanyaan penelitian"),
        ("Minggu depan", "Iklimatul", "Laporan akhir Bab 1–5 dan slide final"),
        ("Sebelum presentasi", "Semua", "Latihan dan demo dashboard"),
    ]
    y = 1.75
    s.ax.text(.9, y, "Kapan", fontsize=14, weight="bold", color=MUTED, va="top")
    s.ax.text(3.9, y, "Siapa", fontsize=14, weight="bold", color=MUTED, va="top")
    s.ax.text(6.0, y, "Apa", fontsize=14, weight="bold", color=MUTED, va="top")
    y += .5
    for kapan, siapa, apa in rencana:
        s.ax.plot([.9, 12.4], [y - .08, y - .08], color=GRID, lw=1)
        s.ax.text(.9, y + .05, kapan, fontsize=15, weight="bold", color=BIRU, va="top")
        s.ax.text(3.9, y + .05, siapa, fontsize=15, color=INK, va="top")
        s.teks(6.0, y + .05, apa, size=15, lebar=60)
        y += .72
    s.simpan(pdf)


def s_penutup(pdf):
    s = Slide(None)
    s.ax.text(W / 2, 3.1, "Terima kasih", fontsize=48, weight="bold", color=INK, ha="center", va="center")
    s.ax.text(W / 2, 4.1, "Ada pertanyaan?", fontsize=24, color=INK2, ha="center", va="center")
    s.ax.text(W / 2, 5.2, "github.com/AbdurRouf05/trending-youtube-indonesia", fontsize=15, color=BIRU,
              ha="center", va="center")
    s.simpan(pdf)


SLIDES = [s_judul, s_latar, s_pertanyaan, s_alur, s_data, s_progres, s_kategori, s_jam, s_durasi, s_cepat,
          s_model, s_faktor, s_kesimpulan, s_batasan, s_berikutnya, s_penutup]


# ----------------------------------------------------------------- naskah
NASKAH = [
    ("Judul", "±30 detik", [
        "Assalamualaikum / selamat pagi, Bapak/Ibu dan teman-teman.",
        "Kami dari kelompok Adam, Rouf, Rafi, Akmal, dan Iklimatul. Hari ini kami menyampaikan progres proyek "
        "Big Data kami, yaitu analisis video trending YouTube Indonesia menggunakan Apache Spark.",
    ]),
    ("Kenapa topik ini?", "±1 menit", [
        "Setiap hari YouTube punya daftar video paling populer untuk tiap negara, termasuk Indonesia.",
        "Pertanyaan kami sederhana: video seperti apa yang bisa masuk daftar itu? Apakah karena kategorinya, "
        "jam uploadnya, durasinya, atau judulnya?",
        "Kami memilih topik ini karena datanya gratis lewat YouTube Data API dan bertambah setiap hari, "
        "jadi cocok untuk mata kuliah Big Data. Setiap hari kami mengambil sekitar 192 video secara otomatis "
        "pada jam 12 siang.",
    ]),
    ("5 pertanyaan", "±1 menit", [
        "Ada lima pertanyaan yang ingin kami jawab. [Bacakan singkat nomor 1 sampai 5.]",
        "Pertanyaan 1 sampai 4 kami jawab lewat EDA. EDA itu singkatan Exploratory Data Analysis, artinya kita "
        "melihat pola di data lewat tabel dan grafik.",
        "Pertanyaan 5 kami jawab dengan model machine learning. Komputer belajar dari data, lalu mencoba menebak "
        "apakah sebuah video akan populer atau tidak.",
    ]),
    ("Alur kerja", "±1 menit", [
        "Ini alur kerja kami dari kiri ke kanan.",
        "Pertama, data diambil dari YouTube Data API. Script-nya berjalan otomatis setiap hari di server VPS.",
        "Lalu data dibersihkan dengan PySpark: buang data dobel dan ubah format durasi serta tanggal supaya bisa dihitung.",
        "Setelah itu kami membuat fitur, misalnya jam upload dan panjang judul, lalu melakukan EDA. "
        "Hasilnya dipakai untuk melatih model di Spark MLlib.",
        "Tahap terakhir, dashboard dan laporan, sedang kami kerjakan minggu ini.",
    ]),
    ("Data yang terkumpul", "±1 menit", [
        f"Sampai hari ini kami sudah punya {N_HARI} hari data, dari {tgl(TGL_AWAL)} sampai {tgl(TGL_AKHIR)}, dan tidak ada hari yang bolong.",
        f"Totalnya {angka(N_BARIS)} baris. Satu baris adalah satu video pada satu hari. Karena satu video bisa "
        f"muncul beberapa hari, jumlah video berbedanya {angka(N_VIDEO)}.",
        "Untuk setiap video kami punya 20 kolom informasi: judul, channel, kategori, jam upload, durasi, tag, "
        "views, like, dan komentar.",
        "Target kami 3 sampai 4 minggu, jadi pengambilan data masih berjalan sampai sekitar 20 November.",
    ]),
    ("Progres Kanban", "±45 detik", [
        "Dari 20 tugas di Kanban, 12 sudah selesai, 3 sedang dikerjakan, 3 siap dikerjakan, dan 2 belum mulai.",
        "Jadi sekitar 60 persen selesai, termasuk semua bagian analisis inti: cleaning, EDA, dan model.",
    ]),
    ("Temuan 1: Game", "±1 menit", [
        f"Temuan pertama yang paling mencolok: {persen(PCT_GAME)} video di daftar populer Indonesia adalah kategori Game, "
        f"yaitu {angka(GAME)} dari {angka(N_VIDEO)} video.",
        "Kebanyakan berupa live stream dan konten game seperti Roblox, Minecraft, dan GTA dari kreator Indonesia.",
        "Di urutan kedua ada Musik. Jumlahnya jauh lebih sedikit, tapi video musik bertahan paling lama di daftar, "
        "rata-rata 2 hari.",
    ]),
    ("Temuan 2: jam upload", "±1 menit", [
        "Grafik ini menunjukkan jam upload video yang masuk daftar populer. Bar biru adalah puncaknya, jam 4 sampai "
        "6 sore WIB, saat orang pulang sekolah atau kerja.",
        "Hari yang paling sering adalah Jumat, Minggu, dan Sabtu.",
        "Tapi ternyata jam upload tidak terlalu menentukan jumlah views. Itu terlihat nanti di hasil model.",
    ]),
    ("Temuan 3: durasi", "±1 menit", [
        "Di sini kami membandingkan median views per kelompok durasi. Median itu nilai tengah. Kami memakai median "
        "supaya hasilnya tidak terpengaruh satu atau dua video yang viral.",
        "Yang menarik, video lebih dari 60 menit justru punya views tertinggi, sekitar 247 ribu. Kebanyakan video "
        "itu live stream game.",
        "Video 10 sampai 20 menit justru paling rendah.",
    ]),
    ("Temuan 4: cepat masuk, cepat keluar", "±1 menit", [
        f"Temuan keempat: daftar populer berganti sangat cepat. {persen(PCT_1HARI)} video hanya muncul satu hari, "
        f"lalu hilang dari daftar.",
        f"Video juga cepat masuk. {persen(PCT_24J)} video masuk daftar kurang dari 24 jam setelah diupload, "
        f"dengan median sekitar {MED_JAM:.0f} jam.",
        "Artinya, kalau ingin masuk daftar populer, video harus langsung ramai di hari pertama.",
    ]),
    ("Model prediksi", "±1,5 menit", [
        f"Untuk pertanyaan kelima, kami membuat label. Video disebut populer kalau views-nya masuk 25 persen teratas, "
        f"yaitu minimal {angka(BATAS_POP)} views.",
        "Kami melatih dua model di Spark MLlib, yaitu Random Forest dan Logistic Regression. Model belajar dari 80 persen "
        "video, lalu diuji ke 20 persen video yang belum pernah dilihatnya.",
        f"Bar abu-abu paling kiri adalah pembanding: kalau kita selalu menebak 'tidak populer', kita sudah benar "
        f"{persen(BASELINE)}. Jadi model harus lebih baik dari angka itu.",
        f"Random Forest mendapat {persen(RF['akurasi'], 1)}, jadi jelas lebih baik. Dari semua video yang ditebak "
        f"populer, {persen(RF['precision_populer'])} memang benar populer.",
        "Logistic Regression justru di bawah pembanding. Ini menunjukkan polanya tidak sederhana atau tidak lurus, "
        "sehingga butuh model seperti Random Forest.",
        "Penting: views, like, dan komentar tidak kami masukkan ke model, karena label populer dihitung dari views. "
        "Kalau dimasukkan, model seperti menyontek.",
    ]),
    ("Faktor terpenting", "±1 menit", [
        "Random Forest juga bisa memberi tahu fitur mana yang paling dipakai untuk menebak. Ini disebut feature importance.",
        "Durasi video paling berpengaruh, diikuti panjang deskripsi dan umur video saat masuk trending.",
        "Panjang judul dan jumlah tag juga berpengaruh. Video populer cenderung punya judul lebih pendek.",
        "Sebaliknya, kategori dan hari upload hampir tidak berpengaruh. Ini masuk akal, karena hampir semuanya "
        "kategori Game, jadi kategori tidak bisa membedakan populer dan tidak populer.",
    ]),
    ("Kesimpulan sementara", "±1 menit", [
        "Kami rangkum jawabannya. [Bacakan lima poin di slide.]",
        "Ini masih kesimpulan sementara dari 18 hari data. Setelah data lengkap, kami cukup menjalankan ulang "
        "script-nya, dan angkanya mungkin berubah sedikit.",
    ]),
    ("Keterbatasan", "±45 detik", [
        "Ada beberapa keterbatasan. Yang paling penting: halaman Trending YouTube sudah dihapus sejak Juli 2025, "
        "jadi kami memakai daftar Most Popular dari API sebagai gantinya.",
        "Selain itu, dislike tidak tersedia, views yang tercatat adalah views saat data diambil, dan label populer "
        "bersifat relatif terhadap data kami sendiri.",
    ]),
    ("Langkah berikutnya", "±45 detik", [
        "Ke depan, pengambilan data tetap berjalan sampai sekitar 20 November. Setelah itu analisis dan model kami "
        "jalankan ulang.",
        "Minggu ini Iklimatul mulai membuat dashboard dan Adam menyusun interpretasi hasil. Setelah itu kami "
        "menulis laporan akhir, slide final, dan latihan demo.",
    ]),
    ("Penutup", "±15 detik", [
        "Sekian presentasi progres dari kami. Kode dan datanya ada di GitHub kami. Terima kasih, kami persilakan "
        "kalau ada pertanyaan.",
    ]),
]

TANYA_JAWAB = [
    ("Apa itu EDA?",
     "Exploratory Data Analysis, yaitu tahap mengenal data sebelum membuat model: statistik ringkas, tabel per "
     "kelompok, dan grafik. Dari EDA kami menjawab pertanyaan 1 sampai 4."),
    ("Kenapa pakai Spark, padahal datanya baru ribuan baris?",
     "Data ini terus bertambah setiap hari, dan pipeline-nya kami siapkan supaya bisa dipakai untuk data yang jauh "
     "lebih besar, misalnya dataset pembanding UIUC yang ukurannya ±26 GB. Kodenya sama, tinggal dijalankan di cluster."),
    ("Apa itu dataset UIUC?",
     "Dataset dari University of Illinois yang berisi video trending YouTube di 104 negara, termasuk Indonesia, "
     "dari 2022 sampai 2025. Cara pengambilannya sama dengan kami. Rencananya dipakai sebagai pembanding, tapi "
     "sifatnya opsional karena ukurannya besar (±26 GB)."),
    ("Kenapa akurasi saja tidak cukup?",
     "Karena 75% video tidak populer, menebak 'tidak populer' terus saja sudah benar sekitar 72–75%. Karena itu kami juga "
     "melihat precision, recall, F1, dan AUC, serta membandingkan dengan tebakan asal tersebut."),
    ("Apa itu Random Forest?",
     "Kumpulan banyak pohon keputusan. Setiap pohon membuat tebakan dengan aturan seperti 'kalau durasi > 60 menit "
     "dan judul pendek, maka populer'. Hasil akhirnya diambil dari suara terbanyak semua pohon. Kami memakai 200 pohon."),
    ("Kenapa views, like, dan komentar tidak dipakai di model?",
     "Karena label populer dihitung dari views. Kalau views ikut dimasukkan, model seperti melihat kunci jawaban, "
     "sehingga hasilnya tidak berarti."),
    ("Kenapa Game sangat dominan?",
     "Sejak halaman Trending dihapus pada 2025, daftar Most Popular di API banyak diisi konten game dan live stream "
     "di Indonesia. Ini akan kami bahas di interpretasi hasil."),
    ("Data disimpan di mana?",
     "File harian disimpan di server VPS (Coolify) dan bisa diunduh lewat browser. Data gabungannya akan diupload "
     "ke Google Drive kelompok."),
]


def buat_naskah(judul="Naskah Presentasi Progres",
                sub="Analisis Trending YouTube Indonesia · 10 November 2026 · total ±14 menit. "
                    "Teks dalam [kurung siku] adalah petunjuk, bukan untuk dibaca. Tidak harus dihafal kata per kata; "
                    "pahami poinnya lalu sampaikan dengan bahasa sendiri."):
    from matplotlib import font_manager
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer

    biasa = font_manager.findfont("DejaVu Sans")
    tebal = font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans", weight="bold"))
    pdfmetrics.registerFont(TTFont("DV", biasa))
    pdfmetrics.registerFont(TTFont("DVB", tebal))

    st = {
        "judul": ParagraphStyle("j", fontName="DVB", fontSize=18, leading=23, spaceAfter=4),
        "sub": ParagraphStyle("s", fontName="DV", fontSize=10, leading=14, textColor=HexColor(INK2), spaceAfter=12),
        "h": ParagraphStyle("h", fontName="DVB", fontSize=12, leading=16, textColor=HexColor(BIRU), spaceBefore=10, spaceAfter=3),
        "p": ParagraphStyle("p", fontName="DV", fontSize=10.5, leading=15.5, spaceAfter=4),
        "q": ParagraphStyle("q", fontName="DVB", fontSize=10.5, leading=15, spaceBefore=6),
    }
    isi = [
        Paragraph(judul, st["judul"]),
        Paragraph(sub, st["sub"]),
    ]
    for i, (judul, durasi_bicara, paragraf) in enumerate(NASKAH, 1):
        blok = [Paragraph(f"Slide {i} · {judul} <font name='DV' color='{MUTED}' size='9'>({durasi_bicara})</font>", st["h"])]
        blok += [Paragraph(p.replace("[", "<i><font color='#8a4b00'>[").replace("]", "]</font></i>"), st["p"])
                 for p in paragraf]
        isi.append(KeepTogether(blok))
    isi += [Spacer(1, 10), Paragraph("Persiapan tanya jawab", st["judul"])]
    for q, a in TANYA_JAWAB:
        isi.append(KeepTogether([Paragraph(f"T: {q}", st["q"]), Paragraph(f"J: {a}", st["p"])]))

    SimpleDocTemplate(NASKAH_PDF, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                      topMargin=2 * cm, bottomMargin=2 * cm, title=judul).build(isi)


def main():
    assert len(NASKAH) == len(SLIDES), "Jumlah naskah harus sama dengan jumlah slide"
    with PdfPages(SLIDE_PDF) as pdf:
        for buat in SLIDES:
            buat(pdf)
    buat_naskah()
    print(f"Slide : {SLIDE_PDF} ({len(SLIDES)} halaman)\nNaskah: {NASKAH_PDF}")


if __name__ == "__main__":
    main()
