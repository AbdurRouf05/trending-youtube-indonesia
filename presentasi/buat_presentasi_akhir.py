"""
Kartu #19: slide presentasi akhir (PDF, 13 slide) dan naskah pembicara (PDF).

    python presentasi/buat_presentasi_akhir.py

Memakai kerangka slide dan data dari buat_presentasi.py (deck progres 10 Nov).
Jalankan setelah preprocessing_eda.py, modeling.py, perbandingan_2022.py, dan tren_2022_2025.py.
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import buat_presentasi as bp
from buat_presentasi import (ABU, BIRU, FASE, GRID, INK, INK2, MUTED, OUT, Slide, angka, persen, rapikan, rb, tgl)

DIR = os.path.dirname(os.path.abspath(__file__))
SLIDE_PDF = os.path.join(DIR, "Presentasi_Akhir_Trending_YouTube.pdf")
NASKAH_PDF = os.path.join(DIR, "Naskah_Presentasi_Akhir.pdf")
PINK = "#c2477a"

f = bp.fitur
ring = pd.read_csv(os.path.join(OUT, "banding_ringkasan.csv"), encoding="utf-8-sig").set_index("metrik")
b_kat = pd.read_csv(os.path.join(OUT, "banding_kategori.csv"), encoding="utf-8-sig").set_index("category_name")
kat = bp.kategori.set_index("category_name")
tren = pd.read_csv(os.path.join(OUT, "tren_ringkasan.csv"), encoding="utf-8-sig").set_index("metrik")
t_kat = (pd.read_csv(os.path.join(OUT, "tren_kategori.csv"), encoding="utf-8-sig")
         .pivot_table(index="category_name", columns="periode", values="persen").fillna(0))
PERIODE = list(tren.columns)
N_IL = 867712

BINS = [-1, 60, 240, 600, 1200, 3600, float("inf")]
LABEL_DUR = ["≤ 1 mnt", "1–4 mnt", "4–10 mnt", "10–20 mnt", "20–60 mnt", "> 60 mnt"]
POP_DUR = f.groupby(pd.cut(f["durasi_detik"], BINS, labels=LABEL_DUR), observed=False)["populer"].mean()
JAM_PUNCAK = bp.jam.loc[bp.jam["jumlah_video"].idxmax()]
MED_JUDUL = f.groupby("populer")["panjang_judul"].median()


def r(metrik, th, d=1):
    return angka(ring.loc[metrik, th]) if d == 0 else f"{ring.loc[metrik, th]:.{d}f}".replace(".", ",")


# ----------------------------------------------------------------- slide
def s_judul(pdf):
    s = Slide(None)
    ax = s.ax
    ax.text(.9, 2.0, "Analisis Data Trending YouTube Indonesia", fontsize=36, weight="bold", color=INK, va="top")
    s.teks(.9, 2.9, "untuk Mengidentifikasi Faktor Penentu Popularitas Video Menggunakan Apache Spark",
           size=20, color=INK2, lebar=70)
    ax.plot([.9, 5.5], [4.2, 4.2], color=BIRU, lw=4)
    ax.text(.9, 4.55, "Presentasi Hasil Akhir", fontsize=17, color=INK, va="top", weight="bold")
    ax.text(.9, 5.1, "Kelompok: Adam (ketua), Rouf, Rafi, Akmal, Iklimatul", fontsize=16, color=INK2, va="top")
    ax.text(.9, 5.55, "Mata Kuliah Big Data (7ITA1)", fontsize=16, color=INK2, va="top")
    s.simpan(pdf)


def s_pertanyaan(pdf):
    s = Slide("Latar belakang & 5 pertanyaan",
              "Video seperti apa yang masuk daftar video terpopuler YouTube Indonesia?")
    daftar = [
        ("1", "Kategori apa yang paling mendominasi?", "EDA"),
        ("2", "Jam dan hari upload kapan yang paling sering trending?", "EDA"),
        ("3", "Apakah durasi, judul, dan tag berpengaruh?", "EDA"),
        ("4", "Seberapa cepat video masuk trending, dan berapa lama bertahan?", "EDA"),
        ("5", "Bisakah kita memprediksi video akan populer atau tidak?", "Model"),
    ]
    y = 2.05
    for no, q, cara in daftar:
        warna = FASE["prep"] if cara == "EDA" else FASE["model"]
        s.ax.add_patch(FancyBboxPatch((.9, y), 11.5, .72, boxstyle="round,pad=0,rounding_size=.1", fc="white", ec=GRID))
        s.ax.add_patch(plt.Circle((1.35, y + .36), .25, color=BIRU))
        s.ax.text(1.35, y + .36, no, fontsize=16, weight="bold", color="white", ha="center", va="center")
        s.ax.text(1.9, y + .36, q, fontsize=16, color=INK, va="center")
        s.ax.add_patch(FancyBboxPatch((11.0, y + .15), 1.2, .42, boxstyle="round,pad=0,rounding_size=.08", fc=warna, ec="none"))
        s.ax.text(11.6, y + .36, cara, fontsize=13, weight="bold", color=INK, ha="center", va="center")
        y += .84
    s.teks(.9, 6.4, "Data YouTube bertambah setiap hari dan beragam (angka, waktu, teks, tag), jadi diolah dengan "
                    "Apache Spark: PySpark untuk EDA, Spark MLlib untuk model.", size=13, color=INK2, lebar=125)
    s.simpan(pdf)


def s_alur(pdf):
    s = Slide("Data & alur kerja", f"{tgl(bp.TGL_AWAL)} – {tgl(bp.TGL_AKHIR)}, diambil otomatis tiap hari 12.00 WIB")
    kotak = [(f"{bp.N_HARI}", "hari, tanpa bolong"), (angka(bp.N_BARIS), "baris data"),
             (angka(bp.N_VIDEO), "video unik"), (angka(N_IL + ring.loc["baris_snapshot", "2022"]), "baris pembanding\n2022–2025")]
    for i, (v, l) in enumerate(kotak):
        s.kotak_angka(.9 + i * 3.0, 1.95, 2.75, 1.45, v, l)
    tahap = [
        ("YouTube\nData API", "data", "chart=mostPopular\nregionCode=ID"),
        ("VPS\n(Coolify)", "data", "Jadwal harian\n12.00 WIB"),
        ("Cleaning\n(PySpark)", "prep", "Duplikat, durasi,\ntanggal, tag"),
        ("Fitur & EDA\n(PySpark)", "prep", "Jam upload, durasi,\njudul, lama trending"),
        ("Model\n(Spark MLlib)", "model", "Random Forest vs\nLogistic Regression"),
        ("Dashboard\n& Laporan", "lap", "Streamlit,\nlaporan, slide"),
    ]
    bw, gap, y = 1.62, .28, 3.95
    for i, (nama, fase, ket) in enumerate(tahap):
        x = .9 + i * (bw + gap)
        s.ax.add_patch(FancyBboxPatch((x, y), bw, 1.2, boxstyle="round,pad=0,rounding_size=.14", fc=FASE[fase], ec="none"))
        s.ax.text(x + bw / 2, y + .6, nama, fontsize=14, weight="bold", color=INK, ha="center", va="center")
        s.ax.text(x + bw / 2, y + 1.4, ket, fontsize=11.5, color=INK2, ha="center", va="top")
        if i < len(tahap) - 1:
            s.ax.add_patch(FancyArrowPatch((x + bw + .03, y + .6), (x + bw + gap - .03, y + .6),
                                           arrowstyle="-|>", mutation_scale=18, color=MUTED, lw=1.5))
    s.simpan(pdf)


def s_kategori(pdf):
    s = Slide(f"P1: {persen(bp.PCT_GAME)} video trending adalah Game", "Jumlah video per kategori (28 hari)")
    k = bp.kategori.sort_values("jumlah_video")
    ax = s.grafik([.15, .12, .46, .64])
    ax.barh(k["category_name"], k["jumlah_video"], color=[BIRU if c == "Game" else ABU for c in k["category_name"]],
            height=.62)
    rapikan(ax)
    ax.set_xlabel("Jumlah video")
    ax.set_xlim(0, k["jumlah_video"].max() * 1.15)
    for i, (c, v) in enumerate(zip(k["category_name"], k["jumlah_video"])):
        if c in ("Game", "Musik", "Blog & Orang", "Hiburan"):
            ax.text(v + 30, i, angka(v), va="center", fontsize=12, color=INK)
    s.poin(8.4, 2.1, [
        "Game: banyak siaran live panjang (Free Fire, GTA, Minecraft, Roblox).",
        f"Hiburan: sedikit video, tapi median views tertinggi (±{rb(kat.loc['Hiburan', 'median_views'])}): MV K-pop, "
        "trailer film.",
        f"Musik: engagement tertinggi (like/view {persen(kat.loc['Musik', 'rata_like_per_view'], 1)}) dan bertahan "
        "paling lama.",
    ], size=15, lebar=30)
    s.simpan(pdf)


def s_jam(pdf):
    s = Slide("P2: paling banyak diupload sore hari", "Jumlah video trending menurut jam upload (WIB)")
    j = bp.jam
    ax = s.grafik([.08, .12, .56, .62])
    ax.bar(j["jam_upload"], j["jumlah_video"], color=[BIRU if 16 <= h <= 19 else ABU for h in j["jam_upload"]], width=.72)
    rapikan(ax, "y")
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("Jam upload (WIB)")
    ax.set_ylabel("Jumlah video")
    ax.text(JAM_PUNCAK["jam_upload"], JAM_PUNCAK["jumlah_video"] + 5, angka(JAM_PUNCAK["jumlah_video"]),
            ha="center", fontsize=12, color=INK)
    s.poin(8.9, 2.1, [
        f"Puncak jam 16.00–19.00 WIB (tertinggi {int(JAM_PUNCAK['jam_upload'])}.00), jam pulang sekolah/kerja dan "
        "mulai live.",
        "Hari upload hampir merata; akhir pekan tidak lebih unggul.",
        "Upload malam (21.00–23.00) punya median views tertinggi saat tercatat.",
    ], size=15, lebar=27)
    s.simpan(pdf)


def s_durasi(pdf):
    s = Slide("P3: durasi berpengaruh, pola \"U\"", "Persentase video populer per kelompok durasi (rata-rata 25%)")
    ax = s.grafik([.08, .12, .55, .62])
    nilai = POP_DUR.values * 100
    ax.bar(LABEL_DUR, nilai, color=[BIRU if l in ("1–4 mnt", "> 60 mnt") else ABU for l in LABEL_DUR], width=.62)
    ax.axhline(25, color=MUTED, ls=":", lw=1.2)
    rapikan(ax, "y")
    ax.set_ylabel("% video populer")
    for i, v in enumerate(nilai):
        ax.text(i, v + 1, f"{v:.0f}%", ha="center", fontsize=12, color=INK)
    s.poin(8.4, 2.1, [
        "Video pendek 1–4 menit (banyak MV musik) dan > 60 menit (live game) paling sering populer.",
        "Durasi tanggung 10–20 menit paling jarang populer.",
        f"Judul populer sedikit lebih pendek ({MED_JUDUL[1]:.0f} vs {MED_JUDUL[0]:.0f} karakter). "
        "Jumlah tag tidak berpengaruh.",
    ], size=15, lebar=30)
    s.simpan(pdf)


def s_cepat(pdf):
    s = Slide("P4: cepat masuk, cepat keluar", "Berapa hari sebuah video bertahan di daftar populer")
    ax = s.grafik([.08, .12, .5, .62])
    lama = bp.LAMA
    ax.bar([f"{h} hari" for h in lama.index], lama.values, color=[BIRU if h == 1 else ABU for h in lama.index], width=.62)
    rapikan(ax, "y")
    ax.set_ylabel("Jumlah video")
    for i, v in enumerate(lama.values):
        ax.text(i, v + 30, angka(v), ha="center", fontsize=12, color=INK)
    s.kotak_angka(8.0, 1.9, 2.4, 1.5, persen(bp.PCT_1HARI), "hanya 1 hari")
    s.kotak_angka(10.6, 1.9, 2.4, 1.5, f"{bp.MED_JAM:.1f} jam".replace(".", ","), "median sampai trending")
    s.poin(8.0, 3.8, [
        f"{persen(bp.PCT_24J)} video masuk daftar dalam 24 jam setelah upload.",
        f"Rata-rata bertahan {bp.RATA_LAMA:.2f} hari".replace(".", ",") + "; Musik paling lama, Game paling cepat keluar.",
        "24 jam pertama sangat menentukan.",
    ], size=15, lebar=34)
    s.simpan(pdf)


def s_model(pdf):
    RF, LR = bp.RF, bp.LR
    s = Slide("P5: popularitas bisa diprediksi", f"Populer = views ≥ {angka(bp.BATAS_POP)} (25% teratas) · data uji 20%")
    ax = s.grafik([.08, .14, .42, .6])
    nama = ["Tebak asal\n(selalu 'tidak')", "Logistic\nRegression", "Random\nForest"]
    nilai = [bp.BASELINE, LR["akurasi"], RF["akurasi"]]
    ax.bar(nama, [v * 100 for v in nilai], color=[ABU, ABU, BIRU], width=.58)
    rapikan(ax, "y")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Akurasi (%)")
    for i, v in enumerate(nilai):
        ax.text(i, v * 100 + 2, persen(v, 1), ha="center", fontsize=14, color=INK, weight="bold")
    s.kotak_angka(7.0, 1.9, 1.9, 1.3, f"{RF['auc_roc']:.2f}".replace(".", ","), "AUC RF")
    s.kotak_angka(9.05, 1.9, 1.9, 1.3, persen(RF["precision_populer"]), "precision")
    s.kotak_angka(11.1, 1.9, 1.9, 1.3, persen(RF["recall_populer"]), "recall")
    s.poin(7.0, 3.6, [
        "Random Forest jelas lebih baik dari tebak asal; Logistic Regression tidak, karena polanya tidak lurus "
        "(seperti pola U durasi).",
        "Views, like, dan komentar tidak dipakai sebagai fitur agar model tidak \"menyontek\" label.",
    ], size=15, lebar=42)
    s.simpan(pdf)


def s_faktor(pdf):
    s = Slide("Faktor yang paling menentukan", "Feature importance Random Forest (8 teratas)")
    imp = bp.importance.head(8).iloc[::-1]
    label = [bp.NAMA_FITUR.get(x, x) for x in imp["fitur"]]
    ax = s.grafik([.25, .12, .38, .62])
    ax.barh(label, imp["importance"] * 100, color=[BIRU if i >= len(imp) - 4 else ABU for i in range(len(imp))],
            height=.62)
    rapikan(ax)
    ax.set_xlabel("Tingkat pengaruh (%)")
    for i, v in enumerate(imp["importance"]):
        ax.text(v * 100 + .4, i, f"{v * 100:.0f}%", va="center", fontsize=12, color=INK)
    s.poin(8.9, 2.1, [
        "Durasi paling berpengaruh.",
        "Lalu panjang deskripsi, jam upload, dan umur video saat masuk trending.",
        "Kategori dan hari upload hampir tidak berpengaruh: hampir semua video Game, upload merata.",
    ], size=15, lebar=27)
    s.simpan(pdf)


def s_banding(pdf):
    s = Slide("Pembanding: trending 2022 vs 2026", "Data trending Indonesia 1 Jan–13 Sep 2022 (Kaggle) vs data kami")
    urut = ["Game", "Hiburan", "Musik", "Blog & Orang", "Olahraga", "Komedi"]
    d = b_kat.reindex(urut).fillna(0)
    ax = s.grafik([.11, .14, .38, .6])
    y = range(len(urut))
    ax.barh([i + .2 for i in y], d["persen_2022"], height=.38, color=ABU, label="2022")
    ax.barh([i - .2 for i in y], d["persen_2026"], height=.38, color=BIRU, label="2026")
    ax.set_yticks(list(y), urut)
    ax.invert_yaxis()
    rapikan(ax)
    ax.set_xlabel("% video")
    ax.legend(frameon=False, loc="lower right")
    baris = [("Porsi Game", f"{d.loc['Game', 'persen_2022']:.0f}%", f"{d.loc['Game', 'persen_2026']:.0f}%"),
             ("Video baru per hari", r("video_baru_per_hari", "2022", 0), r("video_baru_per_hari", "2026", 0)),
             ("Rata-rata lama trending", r("rata_lama_trending_hari", "2022") + " hari",
              r("rata_lama_trending_hari", "2026") + " hari"),
             ("Median durasi", r("median_durasi_menit", "2022") + " mnt", r("median_durasi_menit", "2026") + " mnt"),
             ("Median like/view", r("median_like_per_view_persen", "2022", 2) + "%",
              r("median_like_per_view_persen", "2026", 2) + "%")]
    x0, y0 = 7.1, 2.0
    s.ax.text(x0 + 3.3, y0, "2022", fontsize=14, weight="bold", color=MUTED, ha="center", va="top")
    s.ax.text(x0 + 4.9, y0, "2026", fontsize=14, weight="bold", color=BIRU, ha="center", va="top")
    for i, (m, a, b) in enumerate(baris):
        yy = y0 + .5 + i * .5
        s.ax.plot([x0, x0 + 5.6], [yy - .07, yy - .07], color=GRID, lw=1)
        s.ax.text(x0, yy, m, fontsize=14, color=INK, va="top")
        s.ax.text(x0 + 3.3, yy, a, fontsize=14, color=INK2, ha="center", va="top")
        s.ax.text(x0 + 4.9, yy, b, fontsize=14, color=INK, ha="center", va="top", weight="bold")
    s.teks(x0, 5.0, "Yang tetap sama: jam upload favorit sore hari, dan 90 channel muncul di kedua periode "
                    "(MiawAug, Windah Basudara, Jeje Adriel).", size=13.5, color=INK, lebar=58)
    s.simpan(pdf)


def s_tren(pdf):
    s = Slide("Tren 3 tahun: stabil, lalu putus di 2026",
              "Univ. Illinois Jul 2022 – Jun 2025 (867 ribu baris Indonesia) vs data kami Okt–Nov 2026")
    ax = s.grafik([.07, .14, .5, .6])
    label = ["2022\n(Jul–Des)", "2023", "2024", "2025\n(Jan–Jun)", "2026\n(Okt–Nov)"]
    warna = {"Game": BIRU, "Hiburan": PINK, "Musik": "#e07b39", "Olahraga": "#4c9a5f", "Blog & Orang": "#8064a2"}
    for k, c in warna.items():
        v = t_kat.loc[k].reindex(PERIODE).values
        ax.plot(label, v, marker="o", lw=3 if k == "Game" else 2, color=c, label=k)
    ax.legend(frameon=False, fontsize=11, loc="upper left")
    ax.axvspan(3.5, 4.5, color=BIRU, alpha=.07)
    ax.axvline(3.5, color=MUTED, ls="--", lw=1.2)
    ax.text(3.55, 75, "21 Jul 2025:\nhalaman Trending\ndihapus", fontsize=10.5, color=INK2, va="top")
    rapikan(ax, "y")
    ax.set_ylabel("% video trending baru")
    baris = [("Video baru/hari", "video_baru_per_hari", 0, ""), ("Lama trending", "rata_lama_trending_hari", 1, " hr"),
             ("Kategori Game", "persen_game", 0, "%")]
    x0, y0 = 7.9, 2.0
    for j, (txt, w) in enumerate([("2023", MUTED), ("2025", MUTED), ("2026", BIRU)]):
        s.ax.text(x0 + 2.55 + j * 1.2, y0, txt, fontsize=13, weight="bold", color=w, ha="center", va="top")
    for i, (m, kunci, d, akh) in enumerate(baris):
        yy = y0 + .5 + i * .48
        s.ax.plot([x0, x0 + 5.0], [yy - .07, yy - .07], color=GRID, lw=1)
        s.ax.text(x0, yy, m, fontsize=13, color=INK, va="top")
        for j, p in enumerate([PERIODE[1], PERIODE[3], PERIODE[4]]):
            v = float(tren.loc[kunci, p])
            s.ax.text(x0 + 2.55 + j * 1.2, yy, f"{v:.{d}f}".replace(".", ",") + akh, fontsize=13,
                      color=INK if j == 2 else INK2, ha="center", va="top", weight="bold" if j == 2 else "normal")
    s.poin(x0, 4.0, [
        "2022–2025 berubah pelan: Hiburan & Musik turun, Olahraga, Blog, Game naik pelan.",
        "2026 bukan kelanjutan tren: daftar Most Popular setelah Juli 2025 sifatnya berbeda.",
        "Konsisten di semua periode: upload sore 16–19 WIB.",
    ], size=13, lebar=40)
    s.simpan(pdf)


def s_kesimpulan(pdf):
    s = Slide("Kesimpulan & saran")
    y = s.poin(.9, 1.6, [
        f"P1 Game mendominasi ({persen(bp.PCT_GAME)}); Hiburan views tertinggi, Musik engagement tertinggi.",
        "P2 Upload terbanyak 16.00–19.00 WIB; hari upload tidak berpengaruh.",
        "P3 Durasi pola U: 1–4 menit dan > 60 menit paling sering populer. Tag tidak berpengaruh.",
        f"P4 Masuk dalam median {bp.MED_JAM:.1f} jam".replace(".", ",") + f"; {persen(bp.PCT_1HARI)} hanya bertahan 1 hari.",
        f"P5 Random Forest akurasi {persen(bp.RF['akurasi'])}, AUC {bp.RF['auc_roc']:.2f}".replace(".", ",", 1)
        + "; faktor utama durasi, deskripsi, jam upload.",
    ], size=15.5, lebar=105, jarak=.16)
    s.ax.add_patch(FancyBboxPatch((.9, y + .1), 11.5, 1.05, boxstyle="round,pad=0,rounding_size=.1",
                                  fc=FASE["plan"], ec="none"))
    s.teks(1.15, y + .25, "Saran kreator: hindari durasi tanggung 10–20 menit, upload sore, dan maksimalkan promosi di "
                          "24 jam pertama. Kreator game bisa memanfaatkan live panjang.", size=14, lebar=100)
    s.teks(.9, y + 1.45, "Keterbatasan: data sekali sehari, 28 hari, label populer relatif, dislike tidak tersedia, "
                         "dan daftar setelah Juli 2025 tidak setara dengan halaman Trending lama (terbukti dari data 2022–2025).",
           size=12.5, color=INK2, lebar=135)
    s.simpan(pdf)


def s_penutup(pdf):
    s = Slide(None)
    s.ax.text(W / 2, 2.6, "Terima kasih", fontsize=48, weight="bold", color=INK, ha="center", va="center")
    s.ax.text(W / 2, 3.6, "Demo dashboard & tanya jawab", fontsize=24, color=INK2, ha="center", va="center")
    s.ax.add_patch(FancyBboxPatch((W / 2 - 3.4, 4.3), 6.8, .7, boxstyle="round,pad=0,rounding_size=.1",
                                  fc="#22252b", ec="none"))
    s.ax.text(W / 2, 4.65, "streamlit run dashboard/app.py", fontsize=16, color="white", ha="center", va="center",
              family="monospace")
    s.ax.text(W / 2, 5.5, "9 tab: Kategori · Waktu · Durasi/judul/tag · Lama trending · Model · Pembanding 2022 · Tren 2022–2026 · Kesimpulan · Data",
              fontsize=12.5, color=INK2, ha="center", va="center")
    s.ax.text(W / 2, 6.2, "github.com/AbdurRouf05/trending-youtube-indonesia", fontsize=15, color=BIRU,
              ha="center", va="center")
    s.simpan(pdf)


W = bp.W
SLIDES = [s_judul, s_pertanyaan, s_alur, s_kategori, s_jam, s_durasi, s_cepat, s_model, s_faktor, s_banding,
          s_tren, s_kesimpulan, s_penutup]


# ----------------------------------------------------------------- naskah
NASKAH = [
    ("Judul", "±30 detik", [
        "Assalamualaikum / selamat pagi, Bapak/Ibu dan teman-teman. Kami dari kelompok Adam, Rouf, Rafi, Akmal, dan "
        "Iklimatul. Hari ini kami menyampaikan hasil akhir proyek Big Data kami: analisis video trending YouTube "
        "Indonesia menggunakan Apache Spark.",
    ]),
    ("Latar belakang & 5 pertanyaan", "±1 menit", [
        "Setiap hari YouTube menyusun daftar video paling populer untuk Indonesia. Kami ingin tahu video seperti apa "
        "yang bisa masuk daftar itu.",
        "Ada lima pertanyaan. [Bacakan singkat 1–5.] Pertanyaan 1 sampai 4 dijawab lewat EDA, yaitu melihat pola di "
        "data lewat tabel dan grafik. Pertanyaan 5 dijawab dengan model machine learning.",
        "Datanya bertambah setiap hari dan bentuknya beragam, jadi kami mengolahnya dengan Apache Spark.",
    ]),
    ("Data & alur kerja", "±1 menit", [
        f"Data kami ambil sendiri lewat YouTube Data API setiap hari jam 12 siang selama {bp.N_HARI} hari, dari "
        f"{tgl(bp.TGL_AWAL)} sampai {tgl(bp.TGL_AKHIR)}, tanpa ada hari yang terlewat.",
        f"Totalnya {angka(bp.N_BARIS)} baris atau {angka(bp.N_VIDEO)} video berbeda. Sebagai pembanding kami memakai "
        f"dua dataset: trending Indonesia 2022 dari Kaggle (47 ribu baris) dan data trending global Univ. Illinois "
        f"Juli 2022 – Juni 2025. Arsip Illinois 77 GB kami baca secara streaming dan hanya kami ambil baris "
        f"Indonesia-nya, yaitu 867 ribu baris.",
        "Alurnya: data diambil otomatis di VPS, dibersihkan dan dibuat fitur dengan PySpark, lalu dipakai melatih "
        "model di Spark MLlib. Hasilnya kami tampilkan di dashboard dan laporan.",
    ]),
    ("P1: kategori", "±1 menit", [
        f"Temuan pertama paling mencolok: {persen(bp.PCT_GAME)} video adalah kategori Game, kebanyakan siaran live "
        f"panjang seperti Free Fire, GTA, Minecraft, dan Roblox.",
        "Tapi Game unggul di jumlah, bukan di views per video. Hiburan jumlahnya sedikit tapi median views-nya "
        "tertinggi, karena isinya rilisan besar seperti MV K-pop dan trailer film.",
        "Musik punya engagement tertinggi, artinya rasio like terhadap views paling besar, dan bertahan paling lama.",
    ]),
    ("P2: jam upload", "±45 detik", [
        "Video paling banyak diupload jam 4 sampai 7 sore, puncaknya jam 5 sore. Ini jam pulang sekolah atau kerja, "
        "dan jam kreator game mulai live.",
        "Hari upload hampir merata, jadi upload di akhir pekan tidak lebih menguntungkan.",
        "Video yang diupload malam punya median views tertinggi saat tercatat, sebagian karena data kami ambil jam "
        "12 siang, jadi video malam sudah lebih lama mengumpulkan views.",
    ]),
    ("P3: durasi, judul, tag", "±1 menit", [
        "Grafik ini menunjukkan berapa persen video yang populer di tiap kelompok durasi. Rata-ratanya 25 persen.",
        "Polanya seperti huruf U. Video pendek 1 sampai 4 menit, kebanyakan video musik, dan video lebih dari satu "
        "jam, kebanyakan live game, paling sering populer. Durasi tanggung 10 sampai 20 menit paling jarang.",
        "Judul video populer sedikit lebih pendek, sedangkan jumlah tag tidak berpengaruh.",
    ]),
    ("P4: cepat masuk, cepat keluar", "±1 menit", [
        f"Video masuk daftar sangat cepat: median {bp.MED_JAM:.1f}".replace(".", ",") + f" jam setelah upload, dan {persen(bp.PCT_24J)} masuk "
        f"dalam 24 jam.",
        f"Tapi juga cepat keluar: {persen(bp.PCT_1HARI)} video hanya muncul satu hari. Jadi 24 jam pertama sangat "
        f"menentukan.",
    ]),
    ("P5: model prediksi", "±1,5 menit", [
        f"Kami menyebut video populer kalau views-nya masuk 25 persen teratas, minimal {angka(bp.BATAS_POP)} views.",
        "Kami melatih Random Forest dan Logistic Regression di Spark MLlib, dengan 80 persen data untuk belajar dan "
        "20 persen untuk menguji.",
        f"Pembandingnya tebak asal: selalu menebak tidak populer sudah benar {persen(bp.BASELINE)}. Random Forest "
        f"mencapai {persen(bp.RF['akurasi'], 1)} dengan AUC {bp.RF['auc_roc']:.2f}, jadi jelas lebih baik.".replace(
            "0.", "0,"),
        "Logistic Regression di bawah tebak asal, karena hubungannya tidak lurus, misalnya pola U pada durasi.",
        "Views, like, dan komentar tidak kami pakai sebagai fitur, karena label dihitung dari views. Kalau dipakai, "
        "model seperti menyontek.",
    ]),
    ("Faktor terpenting", "±45 detik", [
        "Dari Random Forest, faktor terpenting adalah durasi, lalu panjang deskripsi, jam upload, dan umur video saat "
        "masuk trending.",
        "Kategori dan hari upload hampir tidak berpengaruh, karena hampir semua video adalah Game dan upload tersebar "
        "merata sepanjang minggu.",
    ]),
    ("Pembanding 2022", "±1,5 menit", [
        "Kami membandingkan dengan data trending Indonesia tahun 2022. Hasilnya berbeda jauh.",
        f"Porsi Game naik dari {b_kat.loc['Game', 'persen_2022']:.0f} persen menjadi "
        f"{b_kat.loc['Game', 'persen_2026']:.0f} persen. Dulu video bertahan rata-rata 8 hari, sekarang sekitar 1 hari. "
        "Video baru per hari naik dari 23 menjadi 146.",
        "Yang tetap sama: jam upload favorit sore hari, dan 90 channel muncul di kedua periode, seperti MiawAug dan "
        "Windah Basudara.",
        "Pertanyaannya: apakah ini perubahan pelan dari tahun ke tahun, atau perubahan mendadak? Itu kami jawab di "
        "slide berikutnya.",
    ]),
    ("Tren 2022–2025", "±1,5 menit", [
        "Ini data tiga tahun dari University of Illinois, Juli 2022 sampai Juni 2025, khusus Indonesia.",
        f"Selama tiga tahun itu daftar trending stabil: hanya sekitar 14 sampai 21 video baru per hari, video "
        f"bertahan 11 sampai 15 hari, dan Game hanya {t_kat.loc['Game', PERIODE[0]]:.0f} sampai "
        f"{t_kat.loc['Game', PERIODE[2]]:.0f} persen. Perubahannya pelan: Hiburan dan Musik turun, Olahraga dan Blog "
        f"naik.",
        "Lalu di data kami, 2026, polanya putus total: 146 video baru per hari, bertahan 1 hari, Game 78 persen.",
        "Di antara Juni 2025 dan data kami ada satu kejadian penting: tanggal 21 Juli 2025 YouTube menghapus halaman "
        "Trending dan menggantinya dengan Charts per kategori. Jadi menurut kami perubahan ini karena cara YouTube "
        "menyusun daftar, bukan karena selera penonton berubah mendadak.",
        "Satu hal yang konsisten di semua periode: jam upload favorit tetap sore hari.",
    ]),
    ("Kesimpulan & saran", "±1 menit", [
        "Kami rangkum jawaban lima pertanyaan. [Bacakan poin P1–P5.]",
        "Saran untuk kreator: hindari durasi tanggung, upload sore, dan maksimalkan promosi di hari pertama.",
        "Keterbatasan kami: data hanya diambil sekali sehari selama 28 hari, label populer bersifat relatif, dan "
        "daftar setelah 2025 tidak setara dengan halaman Trending lama.",
    ]),
    ("Penutup & demo", "±2 menit", [
        "Terakhir, kami tunjukkan dashboard-nya. [Buka dashboard: pilih kategori Musik di sidebar, buka tab Waktu "
        "upload, lalu tab Model dan Tren 2022–2026.]",
        "Sekian dari kami. Kode, data, dan laporan ada di GitHub kami. Terima kasih, silakan kalau ada pertanyaan.",
    ]),
]

TANYA_JAWAB = [
    ("Kenapa pakai Spark, padahal datanya hanya ribuan baris?",
     "Data ini terus bertambah setiap hari dan berbentuk beragam. Pipeline kami bisa dijalankan tanpa perubahan di "
     "klaster untuk data jauh lebih besar. Kami juga sudah memakainya untuk data Illinois (867 ribu baris "
     "Indonesia dari 71,9 juta baris global)."),
    ("Bagaimana mengolah dataset Illinois yang 77 GB?",
     "Arsipnya 26 GB terkompresi dan 77 GB kalau dibuka, lebih besar dari sisa disk. Jadi tidak kami ekstrak: kami baca "
     "secara streaming baris per baris dan hanya menyimpan baris Indonesia (±1%), lalu diolah dengan PySpark. "
     "Prosesnya ±2 jam untuk 71,9 juta baris."),
    ("Kenapa dataset Illinois tidak dipakai untuk melatih model?",
     "Tidak ada kolom like dan durasi, padahal durasi faktor terpenting. Selain itu sifat daftarnya berbeda sebelum "
     "dan sesudah Juli 2025, jadi kami pakai hanya sebagai pembanding."),
    ("Kenapa akurasi saja tidak cukup?",
     f"Karena 75% video tidak populer, menebak 'tidak populer' terus sudah benar {persen(bp.BASELINE)}. Karena itu kami "
     "juga melihat precision, recall, F1, dan AUC."),
    ("Apa itu AUC?",
     "Kemampuan model mengurutkan video populer di atas video tidak populer. 0,5 berarti acak, 1 berarti sempurna. "
     "Random Forest kami mendapat sekitar 0,9."),
    ("Apakah Game benar-benar dari kreator Indonesia?",
     "Sebagian besar ya, tapi ada juga kreator luar negeri. Daftar ini adalah video yang populer di Indonesia, belum "
     "tentu dibuat oleh kreator Indonesia."),
    ("Kenapa median views 2022 dan 2026 tidak dibandingkan?",
     "Video 2022 diamati rata-rata 8 hari sehingga views terakhirnya jauh lebih besar. Perbandingan langsung tidak adil."),
    ("Apakah model bisa dipakai sebelum video diupload?",
     "Sebagian besar fitur sudah diketahui sebelum upload (durasi, judul, deskripsi, jam upload), kecuali umur video "
     "saat masuk trending. Jadi model ini paling tepat untuk video yang sudah masuk daftar."),
]


def buat_naskah():
    bp.NASKAH, bp.TANYA_JAWAB, bp.NASKAH_PDF = NASKAH, TANYA_JAWAB, NASKAH_PDF
    bp.buat_naskah("Naskah Presentasi Hasil Akhir",
                   "Analisis Trending YouTube Indonesia · total ±13 menit termasuk demo. Teks dalam [kurung siku] adalah "
                   "petunjuk, bukan untuk dibaca. Pahami poinnya lalu sampaikan dengan bahasa sendiri.")


def main():
    assert len(NASKAH) == len(SLIDES), "Jumlah naskah harus sama dengan jumlah slide"
    Slide.no = 0
    with PdfPages(SLIDE_PDF) as pdf:
        for buat in SLIDES:
            buat(pdf)
    buat_naskah()
    print(f"Slide : {SLIDE_PDF} ({len(SLIDES)} halaman)\nNaskah: {NASKAH_PDF}")


if __name__ == "__main__":
    main()
