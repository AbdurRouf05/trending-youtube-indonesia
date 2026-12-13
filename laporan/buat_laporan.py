"""
Kartu #18: membuat laporan akhir (Word .docx) dari hasil di analisis/output/.

    python laporan/buat_laporan.py

Butuh: python-docx, pandas, matplotlib. Jalankan setelah preprocessing_eda.py, modeling.py,
perbandingan_2022.py, dan tren_2022_2025.py supaya semua angka sama dengan hasil analisis terbaru.
Hasil: laporan/Laporan_Akhir_Trending_YouTube_Indonesia.docx
Setelah dibuka di Word: klik kanan Daftar Isi → Update Field.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analisis", "output")
DIR = os.path.dirname(os.path.abspath(__file__))
HASIL = os.path.join(DIR, "Laporan_Akhir_Trending_YouTube_Indonesia.docx")
GAMBAR = os.path.join(DIR, "gambar")

ANGGOTA = [
    ("Adam Paundra Mahmud", "223140110", "Ketua; rumusan masalah (#04), interpretasi hasil (#17)"),
    ("Abd. Rouf", "223140118", "API key, script & jadwal pengumpulan data, dataset pendukung, storage (#05–#09)"),
    ("Ahmad Rafi Hidayattullah", "223140143", "Cleaning, feature engineering, EDA (#10–#12)"),
    ("Akmal Isyroqun Najah", "223140101", "Labeling, training & evaluasi model (#13–#15)"),
    ("Iklimatul Maulidia", "223140156", "Dashboard, laporan, slide (#16, #18, #19)"),
]
BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
         "Oktober", "November", "Desember"]


# ----------------------------------------------------------------- data & angka
def baca(nama):
    return pd.read_csv(os.path.join(OUT, nama), encoding="utf-8-sig")


fitur = baca("fitur_video.csv")
gabungan = baca("data_gabungan.csv")
kategori = baca("eda_kategori.csv")
jam = baca("eda_jam_upload.csv")
hari = baca("eda_hari_upload.csv")
evaluasi = baca("model_evaluasi.csv").set_index("model")
importance = baca("model_feature_importance.csv")
ring = baca("banding_ringkasan.csv").set_index("metrik")
b_kat = baca("banding_kategori.csv")
b_dur = baca("banding_durasi.csv")
tren = baca("tren_ringkasan.csv").set_index("metrik")
t_kat = baca("tren_kategori.csv")
PERIODE = list(tren.columns)


def angka(n, d=0):
    return f"{n:,.{d}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def persen(p, d=1):
    return angka(p * 100, d) + "%"


def tgl(iso):
    t, b, h = map(int, str(iso)[:10].split("-"))
    return f"{h} {BULAN[b]} {t}"


N_VIDEO, N_BARIS = len(fitur), len(gabungan)
N_HARI = gabungan["trending_date"].nunique()
TGL_AWAL, TGL_AKHIR = gabungan["trending_date"].min(), gabungan["trending_date"].max()
BATAS = int(fitur.loc[fitur["populer"] == 1, "view_count"].min())
GAME = kategori.set_index("category_name").loc["Game"]
PCT_GAME = GAME["jumlah_video"] / N_VIDEO
LAMA = fitur["lama_trending_hari"].value_counts().sort_index()
PCT_1HARI = LAMA.get(1, 0) / N_VIDEO
MED_JST = fitur["jam_sampai_trending"].median()
PCT_24 = (fitur["jam_sampai_trending"] < 24).mean()
RF, LR = evaluasi.loc["Random Forest"], evaluasi.loc["Logistic Regression"]
N_UJI = int(RF["TP"] + RF["FP"] + RF["TN"] + RF["FN"])
BASELINE = (RF["TN"] + RF["FP"]) / N_UJI
PCT_60 = (fitur["durasi_detik"] > 3600).mean()
JAM_PUNCAK = jam.loc[jam["jumlah_video"].idxmax()]

NAMA_FITUR = {
    "durasi_menit": "Durasi video (menit)", "panjang_deskripsi": "Panjang deskripsi",
    "jam_sampai_trending": "Umur video saat masuk trending (jam)", "panjang_judul": "Panjang judul (karakter)",
    "jumlah_tag": "Jumlah tag", "jam_upload": "Jam upload (WIB)", "jumlah_kata_judul": "Jumlah kata judul",
    "ada_caption": "Ada caption/subtitle", "is_hd": "Video HD", "komentar_dimatikan": "Komentar dimatikan",
    "upload_akhir_pekan": "Upload akhir pekan",
}


# ----------------------------------------------------------------- gambar tambahan
def buat_gambar():
    os.makedirs(GAMBAR, exist_ok=True)
    biru, abu = "#3b6fb6", "#9aa5b1"

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar([f"{h} hari" for h in LAMA.index], LAMA.values, color=[biru if h == 1 else abu for h in LAMA.index])
    for i, v in enumerate(LAMA.values):
        ax.text(i, v + 20, angka(v), ha="center")
    ax.set_ylabel("Jumlah video")
    ax.set_title("Lama video bertahan di daftar trending")
    fig.tight_layout()
    fig.savefig(os.path.join(GAMBAR, "lama_trending.png"), dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.hist(fitur["jam_sampai_trending"].clip(0, 96), bins=48, color=biru)
    ax.axvline(MED_JST, color="#c0392b", ls="--")
    ax.text(MED_JST + 1, ax.get_ylim()[1] * .9, f"median {angka(MED_JST, 1)} jam", color="#c0392b")
    ax.set_xlabel("Jam sejak upload sampai pertama terlihat di trending (dipotong 96 jam)")
    ax.set_ylabel("Jumlah video")
    ax.set_title("Jeda upload sampai masuk trending")
    fig.tight_layout()
    fig.savefig(os.path.join(GAMBAR, "jeda_trending.png"), dpi=150)
    plt.close(fig)

    bins = [-1, 60, 240, 600, 1200, 3600, float("inf")]
    label = ["≤ 1 mnt", "1–4 mnt", "4–10 mnt", "10–20 mnt", "20–60 mnt", "> 60 mnt"]
    pop = fitur.groupby(pd.cut(fitur["durasi_detik"], bins, labels=label), observed=False)["populer"].mean() * 100
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(pop.index.astype(str), pop.values, color="#c2477a")
    for i, v in enumerate(pop.values):
        ax.text(i, v + 1, f"{angka(v, 0)}%", ha="center")
    ax.axhline(25, color="#555", ls=":", lw=1)
    ax.set_ylabel("% video populer")
    ax.set_title("Persentase video populer per kelompok durasi (garis = rata-rata 25%)")
    fig.tight_layout()
    fig.savefig(os.path.join(GAMBAR, "populer_durasi.png"), dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(jam["jam_upload"], jam["jumlah_video"], color=biru, label="Jumlah video")
    ax.set_xlabel("Jam upload (WIB)")
    ax.set_ylabel("Jumlah video")
    ax.set_xticks(range(24))
    ax2 = ax.twinx()
    ax2.plot(jam["jam_upload"], jam["median_views"] / 1000, color="#c0392b", marker="o", label="Median views (ribu)")
    ax2.set_ylabel("Median views (ribu)")
    ax.set_title("Jumlah video trending dan median views per jam upload")
    fig.legend(loc="upper left", bbox_to_anchor=(.08, .88))
    fig.tight_layout()
    fig.savefig(os.path.join(GAMBAR, "jam_upload.png"), dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------- helper docx
class Laporan:
    def __init__(self):
        self.doc = Document()
        self.no_gambar = 0
        self.no_tabel = 0
        self.bab = 0
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21)
        sec.left_margin, sec.top_margin, sec.right_margin, sec.bottom_margin = Cm(4), Cm(3), Cm(3), Cm(3)

        st = self.doc.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        pf = st.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)
        for nama, ukuran in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)]:
            h = self.doc.styles[nama]
            h.font.name = "Times New Roman"
            h.font.size = Pt(ukuran)
            h.font.bold = True
            h.font.color.rgb = RGBColor(0, 0, 0)
            h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            h.paragraph_format.space_before = Pt(12)
            h.paragraph_format.space_after = Pt(6)
        self.doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._nomor_halaman()

    def _nomor_halaman(self):
        p = self.doc.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._field(p, "PAGE")

    @staticmethod
    def _field(paragraph, instr):
        run = paragraph.add_run()
        for tag, teks in [("begin", None), (None, instr), ("separate", None), ("end", None)]:
            if tag:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), tag)
            else:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = teks
            run._r.append(el)
        return run

    def p(self, teks, rata=True, tebal=False, miring=False, indent=True, ukuran=None, tengah=False):
        par = self.doc.add_paragraph()
        self._isi(par, teks, tebal, miring, ukuran)
        if tengah:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif rata:
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if indent and not tengah:
            par.paragraph_format.first_line_indent = Cm(1)
        return par

    @staticmethod
    def _isi(par, teks, tebal=False, miring=False, ukuran=None):
        # **tebal** dan *miring* sederhana di dalam teks
        import re
        for bagian in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", teks):
            if not bagian:
                continue
            if bagian.startswith("**"):
                r = par.add_run(bagian[2:-2]); r.bold = True
            elif bagian.startswith("*"):
                r = par.add_run(bagian[1:-1]); r.italic = True
            else:
                r = par.add_run(bagian)
            r.bold = r.bold or tebal
            r.italic = r.italic or miring
            if ukuran:
                r.font.size = Pt(ukuran)

    def poin(self, daftar, nomor=False):
        for t in daftar:
            par = self.doc.add_paragraph(style="List Number" if nomor else "List Bullet")
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            self._isi(par, t)

    def judul_bab(self, judul):
        self.bab += 1
        self.sub = 0
        if self.bab > 1 or True:
            self.doc.add_page_break()
        self.doc.add_heading(f"BAB {['', 'I', 'II', 'III', 'IV', 'V'][self.bab]}\n{judul.upper()}", level=1)

    def judul_lain(self, judul):
        self.doc.add_page_break()
        self.doc.add_heading(judul.upper(), level=1)

    def subbab(self, judul):
        self.sub += 1
        self.subsub = 0
        self.doc.add_heading(f"{self.bab}.{self.sub} {judul}", level=2)

    def subsubbab(self, judul):
        self.subsub += 1
        self.doc.add_heading(f"{self.bab}.{self.sub}.{self.subsub} {judul}", level=3)

    def gambar(self, path, keterangan, lebar=15):
        self.no_gambar += 1
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.add_run().add_picture(path, width=Cm(lebar))
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"Gambar {self.bab}.{self.no_gambar} ")
        r.bold = True
        r.font.size = Pt(10)
        r = cap.add_run(keterangan)
        r.font.size = Pt(10)

    def tabel(self, keterangan, header, baris, lebar=None, ukuran=10):
        self.no_tabel += 1
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.keep_with_next = True
        r = cap.add_run(f"Tabel {self.bab}.{self.no_tabel} ")
        r.bold = True
        r.font.size = Pt(10)
        r = cap.add_run(keterangan)
        r.font.size = Pt(10)
        t = self.doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            sel = t.rows[0].cells[i]
            sel.text = ""
            run = sel.paragraphs[0].add_run(str(h))
            run.bold = True
            run.font.size = Pt(ukuran)
            shd = OxmlElement("w:shd")
            shd.set(qn("w:fill"), "D9E2F3")
            sel._tc.get_or_add_tcPr().append(shd)
        for b in baris:
            sel = t.add_row().cells
            for i, v in enumerate(b):
                sel[i].text = ""
                run = sel[i].paragraphs[0].add_run(str(v))
                run.font.size = Pt(ukuran)
        for row in t.rows:
            for c in row.cells:
                c.paragraphs[0].paragraph_format.line_spacing = 1.0
                c.paragraphs[0].paragraph_format.space_after = Pt(0)
            if lebar:
                for c, w in zip(row.cells, lebar):
                    c.width = Cm(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def kode(self, teks):
        par = self.doc.add_paragraph()
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.left_indent = Cm(0.5)
        r = par.add_run(teks)
        r.font.name = "Consolas"
        r.font.size = Pt(9)

    def daftar_isi(self):
        self.doc.add_page_break()
        self.doc.add_heading("DAFTAR ISI", level=1)
        par = self.doc.add_paragraph()
        self._field(par, 'TOC \\o "1-3" \\h \\z \\u')
        self.p("(Klik kanan di sini lalu pilih Update Field untuk menampilkan daftar isi.)", miring=True, indent=False)

    def simpan(self, path):
        self.doc.save(path)


# ----------------------------------------------------------------- isi laporan
def sampul(L):
    for _ in range(2):
        L.doc.add_paragraph()
    L.p("LAPORAN AKHIR PROYEK BIG DATA", tebal=True, ukuran=16, tengah=True)
    L.p("Analisis Data Trending YouTube Indonesia untuk Mengidentifikasi Faktor Penentu Popularitas Video "
        "Menggunakan Apache Spark", tebal=True, ukuran=14, tengah=True)
    L.doc.add_paragraph()
    L.p("Mata Kuliah Big Data (7ITA1)", tengah=True)
    L.doc.add_paragraph()
    L.p("Disusun oleh:", tengah=True)
    t = L.doc.add_table(rows=0, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for nama, nim, _ in ANGGOTA:
        sel = t.add_row().cells
        sel[0].text, sel[1].text = nama, nim
        sel[0].width, sel[1].width = Cm(6), Cm(4)
    for _ in range(4):
        L.doc.add_paragraph()
    L.p("PROGRAM STUDI S1 INFORMATIKA\nFAKULTAS TEKNOLOGI INFORMASI\nINSTITUT TEKNOLOGI DAN BISNIS WIDYAGAMA LUMAJANG\n2026", tebal=True, tengah=True)


def abstrak(L):
    L.doc.add_page_break()
    L.doc.add_heading("RINGKASAN", level=1)
    L.p(f"Penelitian ini menganalisis daftar video terpopuler YouTube Indonesia untuk mengetahui karakteristik "
        f"yang membuat sebuah video masuk daftar tersebut dan menjadi populer. Data dikumpulkan sendiri setiap hari "
        f"pukul 12.00 WIB melalui YouTube Data API v3 (*chart=mostPopular*, *regionCode=ID*) selama {N_HARI} hari "
        f"({tgl(TGL_AWAL)} – {tgl(TGL_AKHIR)}), menghasilkan {angka(N_BARIS)} baris data dan {angka(N_VIDEO)} video "
        f"unik. Data diolah dengan Apache Spark: PySpark untuk pembersihan, rekayasa fitur, dan analisis eksploratif, "
        f"serta Spark MLlib untuk model klasifikasi. Sebagai pembanding digunakan dua dataset pendukung: trending "
        f"Indonesia Januari–September 2022 (47.321 baris) dan baris Indonesia dari Global YouTube Trending Dataset "
        f"Juli 2022 – Juni 2025 (867.712 baris, disaring secara streaming dari arsip 77 GB).")
    L.p(f"Hasil menunjukkan daftar populer didominasi kategori Game ({persen(PCT_GAME)}), terutama siaran live "
        f"berdurasi panjang. Upload terbanyak terjadi pukul 16.00–19.00 WIB. Video masuk daftar dengan cepat "
        f"(median {angka(MED_JST, 1)} jam setelah upload) dan {persen(PCT_1HARI)} hanya bertahan satu hari. "
        f"Model Random Forest memprediksi video populer (views ≥ {angka(BATAS)}) dengan akurasi "
        f"{persen(RF['akurasi'])} dan AUC {angka(RF['auc_roc'], 3)}, lebih baik daripada Logistic Regression "
        f"(akurasi {persen(LR['akurasi'])}). Faktor terpenting adalah durasi video, diikuti panjang deskripsi, "
        f"jam upload, dan umur video saat masuk trending. Selama Juli 2022 – Juni 2025 daftar trending Indonesia "
        f"stabil (Game 11–15%, video bertahan 11–15 hari), sedangkan pada 2026 porsi Game melonjak menjadi 78% dan "
        f"rata-rata lama bertahan hanya 1,3 hari. Perubahan mendadak ini bertepatan dengan dihentikannya halaman "
        f"Trending YouTube pada 21 Juli 2025.")
    L.p("**Kata kunci:** Big Data, Apache Spark, YouTube, trending, Random Forest, popularitas video.", indent=False)


def bab1(L):
    L.judul_bab("Pendahuluan")
    L.subbab("Latar Belakang")
    L.p("YouTube adalah salah satu platform video yang paling banyak digunakan di Indonesia. Setiap hari YouTube "
        "menyusun daftar video terpopuler (*most popular*) untuk setiap negara. Daftar ini menunjukkan konten apa "
        "yang sedang paling banyak ditonton, sehingga menjadi incaran kreator konten, pemasar, dan pengiklan. "
        "Namun, belum jelas karakteristik apa yang membuat sebuah video masuk daftar tersebut dan bertahan lama di "
        "sana, misalnya kategori, waktu upload, durasi, judul, atau tag.")
    L.p("Data daftar populer bertambah setiap hari, memiliki banyak kolom (judul, deskripsi, tag, statistik), dan "
        "sebagian berupa teks bebas. Karakteristik ini sesuai dengan konsep Big Data, yaitu data yang terus bertambah "
        "(*velocity*), beragam (*variety*), dan berpotensi besar (*volume*) bila dikumpulkan dalam jangka panjang "
        "atau untuk banyak negara. Karena itu penelitian ini memakai Apache Spark, mesin pemrosesan data terdistribusi "
        "yang dapat dijalankan di satu laptop maupun di klaster tanpa mengubah kode.")
    L.p("Pada Juli 2025 YouTube menghentikan halaman Trending publik. Daftar yang masih tersedia adalah daftar "
        "*mostPopular* melalui YouTube Data API v3. Penelitian ini sekaligus melihat seperti apa isi daftar tersebut "
        "setelah perubahan itu, dengan membandingkannya dengan data trending Indonesia tahun 2022 sampai Juni 2025.")

    L.subbab("Rumusan Masalah")
    L.poin([
        "Kategori apa yang paling mendominasi video trending di Indonesia, dan kategori mana yang menghasilkan views "
        "serta engagement (rasio like/view) tertinggi?",
        "Kapan waktu upload (jam dan hari) yang paling sering menghasilkan video trending?",
        "Apakah durasi video, panjang judul, dan jumlah tag berpengaruh terhadap jumlah views dan lama video "
        "bertahan di trending?",
        "Seberapa cepat sebuah video masuk trending setelah diupload, dan berapa lama biasanya video bertahan di "
        "daftar trending?",
        "Apakah popularitas video (populer atau tidak populer) dapat diprediksi dari karakteristik video, dan faktor "
        "apa yang paling menentukan?",
    ], nomor=True)

    L.subbab("Tujuan")
    L.poin([
        "Mengidentifikasi kategori dan karakteristik konten yang mendominasi trending YouTube Indonesia.",
        "Menentukan waktu upload yang paling berpeluang menghasilkan video trending.",
        "Mengukur pengaruh durasi, judul, dan tag terhadap popularitas video.",
        "Membangun model klasifikasi popularitas video dengan Spark MLlib dan menemukan faktor yang paling berpengaruh.",
    ], nomor=True)

    L.subbab("Batasan Masalah")
    L.poin([
        f"Data utama hanya video dari daftar *chart=mostPopular* wilayah Indonesia (*regionCode=ID*), diambil sekali "
        f"sehari pukul 12.00 WIB selama {N_HARI} hari ({tgl(TGL_AWAL)} – {tgl(TGL_AKHIR)}).",
        "Istilah \"trending\" dalam penelitian ini berarti daftar *mostPopular* dari YouTube Data API v3, karena "
        "halaman Trending publik sudah dihentikan sejak Juli 2025.",
        "Jumlah dislike tidak tersedia karena disembunyikan dari API sejak Desember 2021.",
        "Views, like, dan komentar adalah nilai saat data diambil, bukan nilai akhir video.",
        "Label \"populer\" bersifat relatif terhadap video lain di dataset (persentil 75), bukan ukuran popularitas absolut.",
        "Dataset pembanding (2022 dan 2022–2025) hanya dipakai untuk perbandingan deskriptif, tidak digabung untuk "
        "melatih model. Dataset 2022–2025 tidak memiliki kolom like dan durasi.",
    ])

    L.subbab("Manfaat")
    L.poin([
        "**Bagi kreator konten:** acuan kapan sebaiknya upload, durasi yang efektif, dan kategori yang sedang diminati.",
        "**Bagi akademik:** contoh penerapan alur Big Data dengan Apache Spark, mulai dari pengumpulan data dari API, "
        "pemrosesan, analisis, sampai pemodelan dan visualisasi.",
    ])


def bab2(L):
    L.judul_bab("Tinjauan Pustaka")
    L.subbab("Big Data")
    L.p("Big Data adalah kumpulan data yang volumenya besar, bertambah dengan cepat, dan beragam bentuknya, sehingga "
        "sulit diolah dengan alat tradisional. Laney (2001) merumuskannya sebagai tiga V: *volume*, *velocity*, dan "
        "*variety*. Data daftar populer YouTube memenuhi ciri *velocity* (bertambah ±200 video per hari), *variety* "
        "(angka, tanggal, teks judul/deskripsi, daftar tag), dan dapat tumbuh menjadi *volume* besar bila dikumpulkan "
        "lebih lama atau untuk banyak negara.")
    L.subbab("Apache Spark, PySpark, dan Spark MLlib")
    L.p("Apache Spark adalah mesin pemrosesan data terdistribusi yang menyimpan data di memori sehingga jauh lebih "
        "cepat daripada MapReduce untuk proses berulang (Zaharia dkk., 2016). Spark menyediakan DataFrame, yaitu tabel "
        "terdistribusi yang dapat diolah dengan operasi mirip SQL. PySpark adalah antarmuka Python untuk Spark. Spark "
        "MLlib adalah pustaka *machine learning* Spark yang menyediakan algoritme klasifikasi, regresi, *pipeline*, "
        "dan validasi silang yang dapat berjalan paralel (Meng dkk., 2016). Pada penelitian ini Spark dijalankan dalam "
        "mode lokal (*local[\\*]*) yang memakai semua inti prosesor laptop. Kode yang sama dapat dijalankan di klaster.")
    L.subbab("YouTube Data API v3")
    L.p("YouTube Data API v3 adalah layanan resmi Google untuk mengambil data YouTube. Endpoint *videos.list* dengan "
        "parameter *chart=mostPopular* dan *regionCode=ID* mengembalikan daftar video terpopuler di Indonesia beserta "
        "metadata (*snippet*: judul, channel, kategori, waktu terbit, tag, deskripsi), detail konten (durasi dalam "
        "format ISO 8601, definisi HD/SD, caption), dan statistik (views, like, komentar). Setiap permintaan "
        "mengembalikan maksimal 50 video, sehingga diperlukan beberapa halaman untuk mengambil ±200 video.")
    L.subbab("Analisis Data Eksploratif (EDA)")
    L.p("EDA adalah tahap mengenal data melalui statistik ringkas, tabel per kelompok, dan grafik sebelum membuat "
        "model (Tukey, 1977). Pada penelitian ini EDA dipakai untuk menjawab pertanyaan 1–4. Median dipakai sebagai "
        "ukuran pusat views karena distribusi views sangat miring (beberapa video viral memiliki puluhan juta views).")
    L.subbab("Random Forest dan Logistic Regression")
    L.p("Random Forest adalah kumpulan banyak pohon keputusan yang masing-masing dilatih pada sampel acak data dan "
        "subset acak fitur. Prediksi akhir diambil dari suara terbanyak (Breiman, 2001). Random Forest dapat "
        "menangkap hubungan tidak linear dan menghasilkan ukuran *feature importance*. Logistic Regression adalah "
        "model linear yang memperkirakan peluang sebuah kelas melalui fungsi logistik. Model ini sederhana dan mudah "
        "ditafsirkan, tetapi hanya mampu menangkap hubungan linear antara fitur dan log-odds (Hastie dkk., 2009).")
    L.subbab("Metrik Evaluasi Klasifikasi")
    L.p("Karena kelas tidak seimbang (25% populer), akurasi saja tidak cukup. Penelitian ini juga memakai "
        "*precision* (dari yang ditebak populer, berapa yang benar), *recall* (dari yang benar-benar populer, berapa "
        "yang tertebak), *F1-score* (rata-rata harmonik precision dan recall), dan AUC-ROC (kemampuan model "
        "mengurutkan video populer di atas video tidak populer; 0,5 berarti acak, 1 berarti sempurna).")
    L.subbab("Penelitian Terkait")
    L.p("Analisis trending YouTube Indonesia tahun 2022 oleh Tamtama (tmtsmrsl, 2022) memakai ±47 ribu baris data "
        "dari dataset Kaggle *Indonesia's Trending YouTube Video Statistics* (Hamdani) untuk melihat kategori "
        "terpopuler, waktu upload optimal, dan engagement per kategori. Goncalves dan Ng (2026) mengumpulkan *Global "
        "YouTube Trending Dataset* 2022–2025 untuk 104 negara dengan metode yang sama (*chart=mostPopular*). "
        "Penelitian ini melanjutkan analisis tersebut dengan data periode setelah halaman Trending dihentikan, "
        "pemrosesan dengan Apache Spark, dan model prediksi popularitas.")


def bab3(L):
    L.judul_bab("Metodologi")
    L.subbab("Alur Penelitian")
    L.p("Penelitian dilakukan dalam enam tahap: (1) pengumpulan data harian dari YouTube Data API, (2) penyimpanan "
        "dan penggabungan data, (3) pembersihan data dengan PySpark, (4) rekayasa fitur dan EDA dengan PySpark, "
        "(5) pelabelan, pelatihan, dan evaluasi model dengan Spark MLlib, serta (6) interpretasi, dashboard, dan "
        "laporan. Pekerjaan dikelola dengan papan Kanban berisi 20 kartu tugas.")
    L.tabel("Alat dan teknologi yang digunakan", ["Komponen", "Alat", "Fungsi"], [
        ["Sumber data", "YouTube Data API v3", "Daftar video mostPopular Indonesia"],
        ["Pengambil data", "Python 3 (pustaka bawaan)", "Script ambil_trending.py"],
        ["Penjadwal", "Coolify (Docker) di VPS", "Menjalankan script setiap hari 12.00 WIB"],
        ["Pemrosesan", "Apache Spark 4.2 (PySpark)", "Cleaning, fitur, EDA, perbandingan 2022, tren 2022–2025"],
        ["Machine learning", "Spark MLlib", "Random Forest, Logistic Regression, cross validation"],
        ["Visualisasi", "Matplotlib, Streamlit + Plotly", "Grafik laporan dan dashboard interaktif"],
        ["Kolaborasi", "GitHub, Kanban", "Versi kode dan pembagian tugas"],
    ], lebar=[3.5, 5, 6.5])

    L.subbab("Pengumpulan Data")
    L.p(f"Script *ambil_trending.py* memanggil endpoint *videos.list* dengan *chart=mostPopular*, *regionCode=ID*, "
        f"*hl=id*, dan *maxResults=50* sampai seluruh halaman terambil (±200 video). Nama kategori diambil dari "
        f"endpoint *videoCategories*. Script dijalankan otomatis setiap hari pukul 12.00 WIB sebagai *Scheduled Task* "
        f"di Coolify pada sebuah VPS, dan hasilnya disimpan sebagai *trending_YYYY-MM-DD.csv*. Pengambilan berjalan "
        f"{N_HARI} hari tanpa hari yang terlewat ({tgl(TGL_AWAL)} – {tgl(TGL_AKHIR)}). Setiap file berisi 20 kolom: "
        f"trending_date, fetched_at, rank, video_id, title, channel_id, channel_title, category_id, category_name, "
        f"publish_time, tags, duration, definition, caption, view_count, like_count, comment_count, comments_disabled, "
        f"thumbnail_link, dan description.")

    L.subbab("Dataset Pendukung")
    L.p("Sebagai pembanding dipakai dataset trending YouTube Indonesia periode 1 Januari – 13 September 2022 "
        "(*trending_2022_1.csv*, 47.321 baris, 5.685 video unik, 246 hari, diambil sekitar pukul 13.00 WIB) dari "
        "repositori GitHub tmtsmrsl/TrendingYoutubeVideos, yang bersumber dari dataset Kaggle milik Hamdani. "
        "Dataset ini dipilih karena khusus Indonesia, memakai metode pengambilan yang sama, dan memiliki kolom like. "
        "Nama kategori 2022 yang berbahasa Inggris diterjemahkan ke nama kategori bahasa Indonesia yang dipakai API "
        "(*hl=id*).")
    L.p("Untuk melihat tren antartahun dipakai juga *Global YouTube Trending Dataset* dari University of Illinois "
        "(Goncalves & Ng, 2026), berisi daftar trending 104 negara yang diambil empat kali sehari (00.00, 06.00, "
        "12.00, dan 18.00 UTC) dari 1 Juli 2022 sampai 30 Juni 2025. Arsipnya berukuran 26,4 GB terkompresi "
        "(*bzip2*) dan 77 GB setelah dibuka, berisi tabel *most_popular* (71,9 juta baris) dan tabel *tag*. Karena "
        "ruang disk terbatas, arsip tidak diekstrak, tetapi dibaca secara *streaming* oleh script "
        "*saring_indonesia_illinois.py* yang hanya menyimpan baris *region_code = ID*. Hasilnya 867.712 baris "
        "snapshot dan 18.076 video unik Indonesia (911 MB), dan setelah itu arsip dihapus. Dataset ini tidak memiliki "
        "kolom like dan durasi, sehingga perbandingannya terbatas pada kategori, waktu upload, views, komentar, "
        "lama trending, judul, tag, dan bahasa audio. Kode kategori diubah ke nama kategori bahasa Indonesia, dan "
        "waktu UTC diubah ke WIB.")

    L.subbab("Pembersihan Data")
    L.poin([
        "Mengubah kolom angka (rank, views, like, komentar) dari teks ke bilangan; string kosong menjadi NULL.",
        "Mengubah waktu terbit dan waktu pengambilan ke tipe *timestamp* dengan zona waktu Asia/Jakarta (WIB).",
        "Menghapus duplikat per (video_id, trending_date), dengan mengambil pengambilan terakhir bila ada lebih dari satu.",
        "Mengubah durasi ISO 8601 (mis. PT1H2M3S, P0D untuk live) menjadi detik dengan ekspresi reguler.",
        "Memecah tag yang dipisah tanda | menjadi array, dan membuang baris tanpa views.",
    ])
    L.p(f"Hasil pembersihan: {angka(N_BARIS)} baris snapshot (rata-rata {angka(N_BARIS / N_HARI)} video per hari).")

    L.subbab("Rekayasa Fitur")
    L.p("Data snapshot harian diringkas menjadi satu baris per video. Nilai statistik diambil dari snapshot terakhir, "
        "sedangkan lama trending dan peringkat terbaik dihitung dari seluruh snapshot video tersebut.")
    L.tabel("Fitur yang dibuat per video", ["Fitur", "Keterangan"], [
        ["jam_upload, hari_upload", "Jam (0–23 WIB) dan hari video diterbitkan"],
        ["upload_akhir_pekan", "1 bila diterbitkan Sabtu/Minggu"],
        ["durasi_detik, durasi_menit", "Durasi video hasil konversi ISO 8601"],
        ["panjang_judul, jumlah_kata_judul", "Jumlah karakter dan kata pada judul"],
        ["jumlah_tag, panjang_deskripsi", "Banyaknya tag dan panjang deskripsi"],
        ["is_hd, ada_caption, komentar_dimatikan", "Indikator 0/1 dari detail konten"],
        ["jam_sampai_trending", "Jam sejak upload sampai pertama terlihat di daftar"],
        ["lama_trending_hari, rank_terbaik", "Jumlah hari muncul dan peringkat terbaik"],
        ["rasio_like_view, rasio_komentar_view", "Ukuran engagement"],
        ["populer (label)", f"1 bila views ≥ persentil 75 (≥ {angka(BATAS)} views)"],
    ], lebar=[6, 9])

    L.subbab("Pemodelan dan Evaluasi")
    L.p("Label *populer* dibuat dari views, sehingga views, like, komentar, dan rasionya **tidak** dipakai sebagai "
        "fitur untuk mencegah kebocoran label. Lama trending dan peringkat terbaik juga tidak dipakai karena baru "
        "diketahui setelah video masuk trending. Fitur yang dipakai: kategori dan hari upload (*one-hot encoding*), "
        "jam upload, upload akhir pekan, durasi, panjang judul, jumlah kata judul, jumlah tag, panjang deskripsi, HD, "
        "caption, komentar dimatikan, dan jam sampai trending.")
    L.p(f"Data dibagi acak 80% latih dan 20% uji (*seed* 42; {angka(N_VIDEO - N_UJI)} dan {angka(N_UJI)} video). "
        "Karena kelas tidak seimbang, setiap baris diberi bobot sehingga kelas populer dan tidak populer berkontribusi "
        "sama. Hiperparameter dipilih dengan *3-fold cross validation* berdasarkan AUC: Random Forest (jumlah pohon "
        "100/200, kedalaman 5/8/12) dan Logistic Regression (regParam 0/0,01/0,1, elasticNet 0/0,5, fitur distandarkan). "
        "Model terbaik dievaluasi pada data uji dengan akurasi, precision, recall, F1, AUC, dan *confusion matrix*.")


def bab4(L):
    L.judul_bab("Hasil dan Pembahasan")
    L.subbab("Gambaran Umum Data")
    L.tabel("Ringkasan data penelitian", ["Keterangan", "Nilai"], [
        ["Periode", f"{tgl(TGL_AWAL)} – {tgl(TGL_AKHIR)} ({N_HARI} hari)"],
        ["Baris snapshot", angka(N_BARIS)],
        ["Video unik", angka(N_VIDEO)],
        ["Video baru per hari (rata-rata)", angka(N_VIDEO / N_HARI, 1)],
        ["Median views / like / komentar", f"{angka(fitur['view_count'].median())} / "
                                            f"{angka(fitur['like_count'].median())} / {angka(fitur['comment_count'].median())}"],
        ["Median durasi", f"{angka(fitur['durasi_menit'].median(), 1)} menit"],
        ["Batas label populer (persentil 75)", f"{angka(BATAS)} views"],
    ], lebar=[7, 8])

    L.subbab("Kategori yang Mendominasi (P1)")
    k = kategori.copy()
    L.tabel("Statistik per kategori", ["Kategori", "Video", "Porsi", "Median views", "Like/view", "Lama trending (hari)"],
            [[r.category_name, angka(r.jumlah_video), persen(r.jumlah_video / N_VIDEO), angka(r.median_views),
              persen(r.rata_like_per_view, 2), angka(r.rata_lama_trending, 2)] for r in k.itertuples()],
            lebar=[3.8, 1.6, 1.8, 2.6, 2.2, 3])
    L.gambar(os.path.join(OUT, "grafik_kategori.png"), "Jumlah video trending per kategori")
    L.p(f"Kategori Game sangat mendominasi dengan {angka(GAME['jumlah_video'])} video ({persen(PCT_GAME)}), disusul "
        f"Musik ({persen(k.iloc[1].jumlah_video / N_VIDEO)}) dan Blog & Orang. Hampir separuh video Game berdurasi "
        f"lebih dari satu jam, umumnya siaran live Free Fire, GTA, Minecraft, dan Roblox. Meski kalah jumlah, kategori "
        f"Hiburan memiliki median views tertinggi (±{angka(k.set_index('category_name').loc['Hiburan', 'median_views'] / 1000)} "
        f"ribu) karena isinya rilisan besar seperti MV K-pop dan trailer film. Engagement tertinggi dimiliki Musik "
        f"(like/view {persen(k.set_index('category_name').loc['Musik', 'rata_like_per_view'], 2)}), yang juga bertahan "
        f"paling lama di daftar. Jadi Game unggul dalam jumlah, sedangkan Hiburan dan Musik unggul dalam views dan "
        f"engagement per video.")

    L.subbab("Waktu Upload (P2)")
    L.gambar(os.path.join(GAMBAR, "jam_upload.png"), "Jumlah video dan median views per jam upload (WIB)")
    h = hari.set_index("hari_upload")
    L.p(f"Upload terbanyak terjadi pukul 16.00–19.00 WIB dengan puncak pukul {int(JAM_PUNCAK['jam_upload'])}.00 "
        f"({angka(JAM_PUNCAK['jumlah_video'])} video). Ini adalah jam pulang sekolah/kerja dan jam mulai siaran live. "
        f"Distribusi hari upload hampir merata ({angka(h['jumlah_video'].min())}–{angka(h['jumlah_video'].max())} "
        f"video per hari), dan peluang populer video yang diupload akhir pekan hampir sama dengan hari kerja. Median "
        f"views tertinggi justru dimiliki video yang diupload pukul 21.00–23.00 WIB. Sebagian efek ini terjadi karena "
        f"data diambil pukul 12.00 WIB, sehingga video yang diupload malam sudah lebih lama mengumpulkan views saat "
        f"tercatat.")

    L.subbab("Durasi, Judul, dan Tag (P3)")
    L.gambar(os.path.join(OUT, "grafik_durasi.png"), "Median views per kelompok durasi")
    L.gambar(os.path.join(GAMBAR, "populer_durasi.png"), "Persentase video populer per kelompok durasi")
    kol = ["durasi_menit", "panjang_judul", "jumlah_kata_judul", "jumlah_tag", "panjang_deskripsi"]
    med = fitur.groupby("populer")[kol].median()
    kor = fitur[kol + ["view_count", "lama_trending_hari"]].corr(method="spearman")
    L.tabel("Median karakteristik dan korelasi Spearman", ["Fitur", "Median tidak populer", "Median populer",
                                                          "Korelasi dg views", "Korelasi dg lama trending"],
            [[NAMA_FITUR.get(c, c), angka(med.loc[0, c], 1), angka(med.loc[1, c], 1),
              angka(kor.loc[c, "view_count"], 3), angka(kor.loc[c, "lama_trending_hari"], 3)] for c in kol],
            lebar=[4.4, 2.6, 2.4, 2.6, 3])
    L.p(f"Durasi berpengaruh dengan pola berbentuk \"U\". Video sangat pendek (1–4 menit, kebanyakan video musik) "
        f"dan sangat panjang (lebih dari 60 menit, kebanyakan live game) memiliki peluang populer tertinggi, sedangkan "
        f"durasi 10–20 menit paling rendah. Video yang lebih panjang cenderung lebih cepat keluar dari daftar "
        f"(korelasi {angka(kor.loc['durasi_menit', 'lama_trending_hari'], 2)}). Video populer memiliki judul sedikit "
        f"lebih pendek ({angka(med.loc[1, 'panjang_judul'])} vs {angka(med.loc[0, 'panjang_judul'])} karakter), tetapi "
        f"korelasinya lemah. Jumlah tag hampir tidak berpengaruh terhadap views.")

    L.subbab("Kecepatan Masuk dan Lama Bertahan (P4)")
    L.gambar(os.path.join(GAMBAR, "jeda_trending.png"), "Jeda waktu dari upload sampai masuk daftar trending")
    L.gambar(os.path.join(GAMBAR, "lama_trending.png"), "Jumlah hari video bertahan di daftar trending")
    L.p(f"Video masuk daftar dengan sangat cepat: median {angka(MED_JST, 1)} jam setelah upload, dan "
        f"{persen(PCT_24)} video masuk dalam waktu kurang dari 24 jam. Angka ini adalah batas atas karena data hanya "
        f"diambil sekali sehari. Video juga cepat keluar: {persen(PCT_1HARI)} hanya muncul satu hari, rata-rata "
        f"{angka(fitur['lama_trending_hari'].mean(), 2)} hari, dan paling lama {int(LAMA.index.max())} hari. Musik "
        f"paling lambat masuk tetapi paling lama bertahan, sedangkan Game paling cepat masuk dan cepat keluar. "
        f"Artinya, 24 jam pertama setelah upload sangat menentukan.")

    L.subbab("Prediksi Popularitas (P5)")
    L.tabel("Hasil evaluasi model pada data uji", ["Model", "Akurasi", "Precision", "Recall", "F1", "AUC"], [
        ["Tebakan dasar (selalu tidak populer)", persen(BASELINE), "–", "0%", "–", "0,500"],
        *[[m, persen(r["akurasi"]), persen(r["precision_populer"]), persen(r["recall_populer"]),
           angka(r["f1_populer"], 3), angka(r["auc_roc"], 3)] for m, r in evaluasi.iterrows()],
    ], lebar=[5.4, 2, 2, 2, 1.8, 1.8])
    L.tabel("Confusion matrix Random Forest", ["", "Prediksi tidak populer", "Prediksi populer"], [
        ["Aktual tidak populer", angka(RF["TN"]), angka(RF["FP"])],
        ["Aktual populer", angka(RF["FN"]), angka(RF["TP"])],
    ], lebar=[5, 4.5, 4.5])
    L.gambar(os.path.join(OUT, "grafik_feature_importance.png"), "Feature importance Random Forest (15 teratas)")
    top = importance.head(4)
    L.p(f"Random Forest mencapai akurasi {persen(RF['akurasi'])} dan AUC {angka(RF['auc_roc'], 3)}, jauh di atas "
        f"tebakan dasar ({persen(BASELINE)}). Dari video yang ditebak populer, {persen(RF['precision_populer'])} "
        f"memang populer, dan model menemukan {persen(RF['recall_populer'])} dari seluruh video populer. Logistic "
        f"Regression hanya mencapai akurasi {persen(LR['akurasi'])} (di bawah tebakan dasar) dan AUC "
        f"{angka(LR['auc_roc'], 3)}. Ini menegaskan bahwa hubungan fitur dengan popularitas tidak linear, seperti "
        f"pola \"U\" pada durasi.")
    L.p("Fitur terpenting menurut Random Forest adalah " + ", ".join(
        f"{NAMA_FITUR.get(r.fitur, r.fitur).lower()} ({persen(r.importance)})" for r in top.itertuples())
        + ". Kategori dan hari upload hampir tidak berpengaruh karena hampir semua video adalah Game dan upload "
          "tersebar merata sepanjang minggu.")

    L.subbab("Perbandingan dengan Data Trending 2022")
    r = ring
    L.tabel("Perbandingan trending Indonesia 2022 dan 2026", ["Metrik", "2022", "2026"], [
        ["Jumlah hari / baris", f"{angka(r.loc['jumlah_hari', '2022'])} / {angka(r.loc['baris_snapshot', '2022'])}",
         f"{angka(r.loc['jumlah_hari', '2026'])} / {angka(r.loc['baris_snapshot', '2026'])}"],
        ["Video unik", angka(r.loc["video_unik", "2022"]), angka(r.loc["video_unik", "2026"])],
        ["Video baru per hari", angka(r.loc["video_baru_per_hari", "2022"], 1), angka(r.loc["video_baru_per_hari", "2026"], 1)],
        ["Rata-rata lama trending (hari)", angka(r.loc["rata_lama_trending_hari", "2022"], 2),
         angka(r.loc["rata_lama_trending_hari", "2026"], 2)],
        ["Median jam sampai trending", angka(r.loc["median_jam_sampai_trending", "2022"], 1),
         angka(r.loc["median_jam_sampai_trending", "2026"], 1)],
        ["Median durasi (menit)", angka(r.loc["median_durasi_menit", "2022"], 1), angka(r.loc["median_durasi_menit", "2026"], 1)],
        ["Video ≤ 60 detik", angka(r.loc["persen_shorts_60_detik", "2022"], 1) + "%",
         angka(r.loc["persen_shorts_60_detik", "2026"], 1) + "%"],
        ["Median like/view", angka(r.loc["median_like_per_view_persen", "2022"], 2) + "%",
         angka(r.loc["median_like_per_view_persen", "2026"], 2) + "%"],
        ["Median jumlah tag", angka(r.loc["median_jumlah_tag", "2022"]), angka(r.loc["median_jumlah_tag", "2026"])],
    ], lebar=[7, 4, 4])
    L.gambar(os.path.join(OUT, "grafik_banding_kategori.png"), "Porsi video per kategori, 2022 dan 2026")
    L.gambar(os.path.join(OUT, "grafik_banding_durasi.png"), "Porsi video per kelompok durasi, 2022 dan 2026")
    bk = b_kat.set_index("category_name")
    L.p(f"Komposisi daftar populer berubah drastis. Pada 2022 daftar berisi campuran Hiburan "
        f"({angka(bk.loc['Hiburan', 'persen_2022'], 1)}%), Musik ({angka(bk.loc['Musik', 'persen_2022'], 1)}%), Game "
        f"({angka(bk.loc['Game', 'persen_2022'], 1)}%), dan Olahraga ({angka(bk.loc['Olahraga', 'persen_2022'], 1)}%). "
        f"Pada 2026 porsi Game melonjak menjadi {angka(bk.loc['Game', 'persen_2026'], 1)}%, video lebih dari satu jam "
        f"naik dari 4,9% menjadi 40%, dan daftar berganti hampir total setiap hari (146 video baru per hari "
        f"dibandingkan 23 pada 2022). Pola yang tetap sama adalah jam upload favorit pada sore hari dan distribusi hari "
        f"upload yang merata. Sebanyak 90 channel muncul di kedua periode, misalnya MiawAug, Jeje Adriel, Windah "
        f"Basudara, dan Jonathan Liandi.")
    L.p("Perubahan sebesar ini kemungkinan besar bukan karena selera penonton berubah total, melainkan karena cara "
        "YouTube menyusun daftar berubah. Halaman Trending yang dikurasi dihentikan pada Juli 2025, sehingga daftar "
        "*mostPopular* di API kini lebih mencerminkan video yang sedang ramai ditonton saat itu, dan siaran live "
        "game sangat kuat dalam hal ini. Karena itu hasil penelitian ini tidak dapat langsung disamakan dengan "
        "penelitian trending YouTube sebelum 2025. Median views kedua periode juga tidak dibandingkan langsung, karena "
        "video 2022 diamati rata-rata delapan hari sehingga views terakhirnya jauh lebih besar.")

    L.subbab("Tren Trending Indonesia Juli 2022 – Juni 2025")
    t = tren
    P = PERIODE

    def baris(label, kunci, d=0, akhiran=""):
        return [label] + ["–" if pd.isna(t.loc[kunci, p]) else angka(float(t.loc[kunci, p]), d) + akhiran for p in P]

    L.p("Data Illinois dikelompokkan per periode berdasarkan tanggal pertama video masuk trending, lalu "
        "dibandingkan dengan data penelitian ini. Pengolahan dilakukan oleh *analisis/tren_2022_2025.py* (PySpark).")
    L.tabel("Ringkasan trending Indonesia per periode", ["Metrik"] + [p.replace(" (", "\n(") for p in P], [
        baris("Jumlah hari", "jumlah_hari"),
        baris("Video unik", "video_unik"),
        baris("Video baru per hari", "video_baru_per_hari", 1),
        baris("Rata-rata lama trending (hari)", "rata_lama_trending_hari", 1),
        baris("Median jam sampai trending", "median_jam_sampai_trending", 1),
        baris("Median komentar per 1.000 views", "median_komentar_per_1000_view", 2),
        baris("Median panjang judul", "median_panjang_judul"),
        baris("Median jumlah tag", "median_jumlah_tag"),
        baris("Audio bahasa Indonesia", "persen_audio_indonesia", 1, "%"),
        baris("Kategori Game", "persen_game", 1, "%"),
    ], lebar=[4.5, 2.1, 2.1, 2.1, 2.1, 2.1], ukuran=9)
    L.gambar(os.path.join(OUT, "grafik_tren_kategori.png"), "Porsi kategori video trending Indonesia per periode")
    L.gambar(os.path.join(OUT, "grafik_tren_bulanan_kategori.png"),
             "Porsi kategori per bulan, Juli 2022 – Juni 2025 dan Oktober–November 2026")
    L.gambar(os.path.join(OUT, "grafik_tren_jam_upload.png"), "Distribusi jam upload video trending per periode")
    tk = t_kat.pivot_table(index="category_name", columns="periode", values="persen").fillna(0)
    L.p(f"Selama tiga tahun, daftar trending Indonesia relatif stabil. Setiap hari hanya "
        f"{angka(float(t.loc['video_baru_per_hari', P[3]]))}–{angka(float(t.loc['video_baru_per_hari', P[0]]))} video "
        f"baru yang masuk, dan video bertahan rata-rata {angka(float(t.loc['rata_lama_trending_hari', P[0]]))}–"
        f"{angka(float(t.loc['rata_lama_trending_hari', P[2]]))} hari. Kategorinya beragam dan berubah pelan: Hiburan "
        f"turun dari {angka(tk.loc['Hiburan', P[0]], 1)}% menjadi {angka(tk.loc['Hiburan', P[3]], 1)}%, Musik dari "
        f"{angka(tk.loc['Musik', P[0]], 1)}% menjadi {angka(tk.loc['Musik', P[3]], 1)}%, sedangkan Olahraga "
        f"({angka(tk.loc['Olahraga', P[3]], 1)}%), Blog & Orang ({angka(tk.loc['Blog & Orang', P[3]], 1)}%), dan Game "
        f"({angka(tk.loc['Game', P[3]], 1)}%) naik. Sekitar separuh video memakai audio bahasa Indonesia dan ±7–9% "
        f"bahasa Korea. Channel yang paling sering muncul bergeser dari stasiun televisi (RCTI, TRANS7, Indosiar) "
        f"pada 2022 ke kreator seperti Dhot Design dan Windah Basudara pada 2023–2024. Median jumlah tag per video "
        f"juga turun terus dari {angka(float(t.loc['median_jumlah_tag', P[0]]))} (2022) ke "
        f"{angka(float(t.loc['median_jumlah_tag', P[3]]))} (2025) dan {angka(float(t.loc['median_jumlah_tag', P[4]]))} "
        f"(2026), sejalan dengan temuan P3 bahwa tag tidak berpengaruh pada popularitas.")
    L.p(f"Data penelitian ini (Oktober–November 2026) tidak melanjutkan tren tersebut, tetapi putus secara "
        f"mendadak: {angka(float(t.loc['video_baru_per_hari', P[4]]))} video baru per hari, lama trending "
        f"{angka(float(t.loc['rata_lama_trending_hari', P[4]]), 1)} hari, dan Game {angka(tk.loc['Game', P[4]], 1)}%. "
        f"Hingga Juni 2025 tidak terlihat tanda kenaikan Game sebesar itu. Pada 10 Juli 2025 YouTube mengumumkan "
        f"bahwa halaman Trending dan daftar Trending Now dihapus mulai 21 Juli 2025 dan diganti YouTube Charts per "
        f"kategori, sedangkan halaman Gaming tetap menjadi tempat video game yang sedang tren (TechCrunch, 2025). "
        f"Waktu perubahan ini tepat berada di antara akhir data Illinois dan awal data penelitian ini, sehingga "
        f"penjelasan paling kuat untuk perbedaan tersebut adalah perubahan cara YouTube menyusun daftar "
        f"*mostPopular*, bukan perubahan selera penonton. Temuan yang tetap konsisten di semua periode adalah jam "
        f"upload favorit pada sore hari (±16.00–19.00 WIB) dan hari upload yang merata.")
    L.p("Keterbatasan perbandingan ini: data Illinois diambil empat kali sehari sedangkan data penelitian ini "
        "sekali sehari (lama trending dihitung dari jumlah tanggal berbeda agar tetap sebanding), median views tidak "
        "sebanding karena lama pengamatan berbeda, dan tidak ada data antara Juli 2025 dan September 2026.")

    L.subbab("Dashboard Visualisasi")
    L.p("Hasil analisis disajikan dalam dashboard interaktif berbasis Streamlit (*dashboard/app.py*) dengan sembilan "
        "tab: Ringkasan (jawaban singkat P1–P5 dan saran untuk kreator), Kategori (P1), Waktu upload (P2, termasuk peta panas hari × jam), Durasi/judul/tag (P3), Lama trending "
        "(P4), Model prediksi (P5: metrik, feature importance, confusion matrix), Pembanding 2022, Tren 2022–2026 "
        "(grafik per periode dan per bulan, channel dan tag teratas), dan Data (tabel per video yang "
        "dapat dicari dan diunduh). Setiap tab dibuka dengan kotak 'jawaban singkat', lalu grafik dengan judul berupa pertanyaan, warna kategori yang konsisten, dan sorotan biru pada bagian terpenting. Sidebar menyediakan filter kategori dan rentang tanggal. Dashboard "
        "dijalankan dengan perintah *streamlit run dashboard/app.py*.")


def bab5(L):
    L.judul_bab("Penutup")
    L.subbab("Kesimpulan")
    L.poin([
        f"**P1:** Daftar video populer YouTube Indonesia periode {tgl(TGL_AWAL)} – {tgl(TGL_AKHIR)} didominasi "
        f"kategori Game ({persen(PCT_GAME)}). Hiburan memiliki median views tertinggi, dan Musik memiliki engagement "
        f"serta lama bertahan tertinggi.",
        "**P2:** Upload paling sering pukul 16.00–19.00 WIB. Hari upload hampir tidak berpengaruh. Video yang "
        "diupload malam (21.00–23.00) memiliki median views tertinggi saat tercatat.",
        "**P3:** Durasi berpengaruh dengan pola \"U\": video 1–4 menit dan lebih dari 60 menit paling sering populer, "
        "sedangkan 10–20 menit paling jarang. Judul pendek sedikit lebih baik. Jumlah tag tidak berpengaruh.",
        f"**P4:** Video masuk daftar dalam median {angka(MED_JST, 1)} jam ({persen(PCT_24)} kurang dari 24 jam) dan "
        f"{persen(PCT_1HARI)} hanya bertahan satu hari.",
        f"**P5:** Popularitas dapat diprediksi. Random Forest mencapai akurasi {persen(RF['akurasi'])} dan AUC "
        f"{angka(RF['auc_roc'], 3)}, jauh lebih baik daripada Logistic Regression. Faktor terpenting adalah durasi, "
        f"panjang deskripsi, jam upload, dan umur video saat masuk trending.",
        "**Pembanding:** Data 2022 dan Juli 2022 – Juni 2025 menunjukkan daftar trending yang stabil dan beragam "
        "(Game 11–15%, video bertahan 8–15 hari). Daftar populer 2026 jauh lebih didominasi Game dan video panjang, "
        "serta berganti hampir setiap hari. Perubahan mendadak ini terjadi setelah halaman Trending dihapus pada 21 "
        "Juli 2025, sehingga hasil penelitian ini menggambarkan daftar *mostPopular* era baru. Pola jam upload sore "
        "hari konsisten di semua periode.",
    ])
    L.subbab("Saran")
    L.poin([
        "**Bagi kreator:** kreator game dapat memanfaatkan siaran live panjang yang dimulai sore sampai malam. Kreator "
        "non-game sebaiknya membuat video pendek (1–4 menit) atau rilisan besar, menghindari durasi tanggung (10–20 "
        "menit), dan memaksimalkan promosi di 24 jam pertama.",
        "**Pengumpulan data:** ambil data beberapa kali sehari (misalnya tiap 6 jam) agar waktu masuk dan keluar "
        "trending lebih akurat, dan kumpulkan lebih lama (beberapa bulan) untuk melihat pola musiman.",
        "**Fitur tambahan:** tambahkan statistik channel (jumlah subscriber), penanda siaran live, bahasa judul, dan "
        "analisis teks judul (TF-IDF) untuk meningkatkan akurasi model.",
        "**Skala:** jalankan pipeline yang sama di klaster Spark untuk seluruh 104 negara Global YouTube Trending "
        "Dataset (77 GB) agar terlihat apakah perubahan setelah Juli 2025 juga terjadi di negara lain.",
    ])


def pustaka(L):
    L.judul_lain("Daftar Pustaka")
    daftar = [
        "Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32.",
        "Goncalves, A., & Ng, Y. M. M. (2026). Global YouTube Trending Dataset (2022–2025): Three years of "
        "platform-curated, cross-national trends in digital culture. *Proceedings of ICWSM 2026*. arXiv:2510.23645. "
        "https://doi.org/10.13012/B2IDB-9307654_V1",
        "Google. (n.d.). *YouTube Data API v3: Videos: list*. https://developers.google.com/youtube/v3/docs/videos/list",
        "Hamdani, S. B. (n.d.). *Indonesia's Trending YouTube Video Statistics* [Dataset]. Kaggle. "
        "https://www.kaggle.com/datasets/syahrulhamdani/indonesias-trending-youtube-video-statistics",
        "Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The Elements of Statistical Learning* (2nd ed.). Springer.",
        "Laney, D. (2001). *3D data management: Controlling data volume, velocity, and variety*. META Group.",
        "Meng, X., Bradley, J., Yavuz, B., Sparks, E., Venkataraman, S., Liu, D., ... & Talwalkar, A. (2016). MLlib: "
        "Machine learning in Apache Spark. *Journal of Machine Learning Research*, 17(34), 1–7.",
        "tmtsmrsl. (2022). *TrendingYoutubeVideos: An analysis about trending YouTube videos in Indonesia* [Repositori "
        "GitHub]. https://github.com/tmtsmrsl/TrendingYoutubeVideos",
        "TechCrunch. (2025, 10 Juli). *YouTube is getting rid of its Trending page and Trending Now list*. "
        "https://techcrunch.com/2025/07/10/youtube-is-getting-rid-of-its-trending-page-and-trending-now-list",
        "Tukey, J. W. (1977). *Exploratory Data Analysis*. Addison-Wesley.",
        "Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., ... & Stoica, I. (2016). Apache Spark: "
        "A unified engine for big data processing. *Communications of the ACM*, 59(11), 56–65.",
    ]
    for d in daftar:
        par = L.p(d, indent=False)
        par.paragraph_format.left_indent = Cm(1)
        par.paragraph_format.first_line_indent = Cm(-1)


def lampiran(L):
    L.judul_lain("Lampiran")
    L.doc.add_heading("Lampiran A. Pembagian Tugas", level=2)
    L.tabel("Pembagian tugas anggota", ["Nama", "NIM", "Tugas (kartu Kanban)"],
            [list(a) for a in ANGGOTA], lebar=[3, 2.5, 9.5])
    L.doc.add_heading("Lampiran B. Struktur Repositori dan Cara Menjalankan", level=2)
    L.p("Repositori: https://github.com/AbdurRouf05/trending-youtube-indonesia", indent=False)
    L.kode(
        "pengumpulan_data/ambil_trending.py   # ambil data harian dari YouTube Data API\n"
        "pengumpulan_data/data/               # trending_YYYY-MM-DD.csv (28 file)\n"
        "dataset_pendukung/                   # dataset 2022 + saring_indonesia_illinois.py\n"
        "analisis/preprocessing_eda.py        # #09–#13 cleaning, fitur, EDA, label (PySpark)\n"
        "analisis/modeling.py                 # #14–#15 Random Forest & Logistic Regression (MLlib)\n"
        "analisis/perbandingan_2022.py        # #08 perbandingan 2022 vs 2026 (PySpark)\n"
        "analisis/tren_2022_2025.py           # #08 tren Illinois 2022–2025 vs 2026 (PySpark)\n"
        "analisis/output/                     # tabel & grafik hasil\n"
        "dashboard/app.py                     # #16 dashboard Streamlit\n"
        "laporan/buat_laporan.py              # #18 membuat laporan ini\n"
        "presentasi/buat_presentasi_akhir.py  # #19 slide & naskah presentasi")
    L.kode(
        "pip install pyspark matplotlib pandas streamlit plotly python-docx reportlab\n"
        "python analisis/preprocessing_eda.py\n"
        "python analisis/modeling.py\n"
        "python analisis/perbandingan_2022.py\n"
        "python analisis/tren_2022_2025.py\n"
        "streamlit run dashboard/app.py")
    L.doc.add_heading("Lampiran C. Potongan Kode Inti", level=2)
    L.p("Konversi durasi ISO 8601 ke detik dengan PySpark:", indent=False)
    L.kode(
        'def bagian(pola):\n'
        '    return F.coalesce(ke_angka(F.regexp_extract("duration", pola, 1), "int"), F.lit(0))\n\n'
        'detik = (bagian(r"P(\\d+)D") * 86400 + bagian(r"T.*?(\\d+)H") * 3600\n'
        '         + bagian(r"T.*?(\\d+)M") * 60 + bagian(r"T.*?(\\d+)S"))')
    L.p("Pelatihan Random Forest dengan cross validation di Spark MLlib:", indent=False)
    L.kode(
        'rf = RandomForestClassifier(labelCol="label", featuresCol="features", weightCol="bobot", seed=42)\n'
        'grid = ParamGridBuilder().addGrid(rf.numTrees, [100, 200]).addGrid(rf.maxDepth, [5, 8, 12]).build()\n'
        'cv = CrossValidator(estimator=Pipeline(stages=tahap_fitur(False) + [rf]),\n'
        '                    estimatorParamMaps=grid, evaluator=auc, numFolds=3, seed=42)\n'
        'model = cv.fit(latih).bestModel')


def main():
    buat_gambar()
    L = Laporan()
    sampul(L)
    abstrak(L)
    L.daftar_isi()
    bab1(L)
    bab2(L)
    bab3(L)
    bab4(L)
    bab5(L)
    pustaka(L)
    lampiran(L)
    L.simpan(HASIL)
    print(f"Laporan tersimpan: {HASIL}")


if __name__ == "__main__":
    main()
