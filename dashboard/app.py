"""
Kartu #16: dashboard visualisasi hasil analisis trending YouTube Indonesia.

Membaca tabel hasil di analisis/output/ (jalankan dulu preprocessing_eda.py, modeling.py,
perbandingan_2022.py, dan tren_2022_2025.py). Jalankan dari folder utama repo:

    pip install streamlit plotly pandas
    streamlit run dashboard/app.py
"""

import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analisis", "output")

# ------------------------------------------------------------------ warna & gaya
BIRU, ABU, ABU_MUDA, MERAH, HIJAU = "#2a78d6", "#9aa5b1", "#d5dbe2", "#c2477a", "#3f9b6a"
WARNA_KAT = {
    "Game": BIRU, "Musik": "#e07b39", "Hiburan": MERAH, "Blog & Orang": "#8064a2", "Olahraga": HIJAU,
    "Film & Animasi": "#d4a017", "Komedi": "#17a2b8", "Berita & Politik": "#5b6b7a", "Cara & Gaya": "#b06a3b",
    "Pendidikan": "#6c8ebf", "Sains & Teknologi": "#4b6584", "Mobil & Otomotif": "#a0522d",
    "Hewan & Peliharaan": "#8fae5d", "Perjalanan & Acara": "#c98bb9", "Nonprofit & Aktivisme": "#999999",
}
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
PERIODE = ["2022 (Jul–Des)", "2023", "2024", "2025 (Jan–Jun)", "2026 (Okt–Nov)"]
WARNA_PERIODE = {"2022 (Jul–Des)": "#d5dbe2", "2023": "#aab4bf", "2024": "#7d8996",
                 "2025 (Jan–Jun)": "#4a5563", "2026 (Okt–Nov)": BIRU}
NAMA_FITUR = {
    "durasi_menit": "Durasi video", "panjang_deskripsi": "Panjang deskripsi", "jam_upload": "Jam upload",
    "jam_sampai_trending": "Umur video saat masuk daftar", "panjang_judul": "Panjang judul (huruf)",
    "jumlah_tag": "Jumlah tag", "jumlah_kata_judul": "Jumlah kata di judul", "ada_caption": "Ada subtitle",
    "upload_akhir_pekan": "Upload akhir pekan", "is_hd": "Video HD", "komentar_dimatikan": "Komentar dimatikan",
}

st.set_page_config(page_title="Trending YouTube Indonesia", page_icon=":material/bar_chart:", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 2.2rem; max-width: 1400px;}
h1 {font-size: 2.1rem !important; margin-bottom: 0 !important;}
[data-testid="stMetric"] {background: #f7f9fc; border: 1px solid #e3e8ef; border-radius: 12px; padding: 14px 16px;}
[data-testid="stMetricLabel"] p {font-size: .85rem; color: #52606d;}
[data-testid="stMetricValue"] {font-size: 1.6rem;}
.stTabs [data-baseweb="tab-list"] {gap: 4px; flex-wrap: wrap;}
.stTabs [data-baseweb="tab"] {background: #f4f6f9; border-radius: 8px 8px 0 0; padding: 8px 14px;}
.stTabs [aria-selected="true"] {background: #e8f1fc;}
.jawab {background: #eef5fd; border-left: 5px solid #2a78d6; border-radius: 8px; padding: 14px 18px; margin: 6px 0 18px;
        font-size: 1.02rem; line-height: 1.55;}
.jawab b.lbl {display: block; font-size: .78rem; letter-spacing: .06em; text-transform: uppercase; color: #2a78d6;
              margin-bottom: 4px;}
.awas {background: #fff7e6; border-left: 5px solid #e0a100; border-radius: 8px; padding: 14px 18px; margin: 6px 0 18px;
       line-height: 1.55;}
.subjudul {font-size: 1.08rem; font-weight: 700; margin: 18px 0 0; color: #1f2933;}
.cara {font-size: .86rem; color: #66727f; margin: 2px 0 4px;}
.grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; margin: 8px 0 20px;}
.kartu {background: #fff; border: 1px solid #e3e8ef; border-radius: 12px; padding: 16px; box-shadow: 0 1px 2px #0000000d;}
.kartu .p {display: inline-block; background: #2a78d6; color: #fff; border-radius: 6px; font-size: .75rem;
           font-weight: 700; padding: 2px 8px;}
.kartu .q {font-size: .86rem; color: #52606d; margin: 8px 0 6px; min-height: 2.4em;}
.kartu .a {font-size: 1.35rem; font-weight: 700; color: #1f2933; line-height: 1.25;}
.kartu .d {font-size: .85rem; color: #52606d; margin-top: 8px; line-height: 1.45;}
.kartu .t {font-size: .75rem; color: #2a78d6; margin-top: 10px;}
.kpi {background: #f7f9fc; border: 1px solid #e3e8ef; border-radius: 12px; padding: 14px 16px; height: 100%;}
.kpi .l {font-size: .85rem; color: #52606d;}
.kpi .v {font-size: 1.3rem; white-space: nowrap; font-weight: 600; color: #1f2933; margin: 2px 0;}
.kpi .c {font-size: .8rem; color: #66727f;}
.saran {background: #f3faf6; border: 1px solid #cfe9db; border-radius: 12px; padding: 14px 16px;}
.saran .n {font-weight: 700; color: #3f9b6a; font-size: 1.2rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def baca(nama):
    path = os.path.join(OUT, nama)
    return pd.read_csv(path, encoding="utf-8-sig") if os.path.exists(path) else None


def angka(x, desimal=0):
    return f"{x:,.{desimal}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def jawaban(teks, label="Jawaban singkat"):
    st.markdown(f'<div class="jawab"><b class="lbl">{label}</b>{teks}</div>', unsafe_allow_html=True)


def awas(teks):
    st.markdown(f'<div class="awas">{teks}</div>', unsafe_allow_html=True)


def subjudul(judul, cara=None, wadah=st):
    wadah.markdown(f'<div class="subjudul">{judul}</div>' + (f'<div class="cara">{cara}</div>' if cara else ""),
                   unsafe_allow_html=True)


def gaya(fig, tinggi=360, legenda=False):
    fig.update_layout(
        template="plotly_white", height=tinggi, margin=dict(l=8, r=8, t=12, b=8), title_text="",
        font=dict(family="Source Sans Pro, Segoe UI, sans-serif", size=13, color="#1f2933"),
        separators=",.", hoverlabel=dict(bgcolor="white", font_size=13), showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""),
        bargap=0.25,
    )
    fig.update_xaxes(showgrid=False, linecolor="#d5dbe2")
    fig.update_yaxes(gridcolor="#eef0f3", zeroline=False)
    for tr in fig.data:  # beri ruang untuk label di luar batang
        if tr.type == "bar" and tr.textposition == "outside":
            if tr.orientation == "h" and fig.layout.xaxis.range is None:
                fig.update_xaxes(range=[0, max(tr.x) * 1.18])
            elif tr.orientation != "h" and fig.layout.yaxis.range is None:
                fig.update_yaxes(range=[0, max(tr.y) * 1.18])
    return fig


def kpi(wadah, label, nilai, konteks):
    wadah.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{nilai}</div>'
                   f'<div class="c">{konteks}</div></div>', unsafe_allow_html=True)


def tampil(fig, wadah=st, **kw):
    wadah.plotly_chart(gaya(fig, **kw), width="stretch", config={"displayModeBar": False})


def warna_sorot(nilai, sorot, warna=BIRU):
    return [warna if s else ABU_MUDA for s in (sorot if isinstance(sorot, (list, pd.Series)) else nilai == sorot)]


# ------------------------------------------------------------------ data
fitur = baca("fitur_video.csv")
if fitur is None:
    st.error("analisis/output/fitur_video.csv belum ada. Jalankan dulu `python analisis/preprocessing_eda.py`.")
    st.stop()
gabungan = baca("data_gabungan.csv")
fitur["tanggal_pertama_trending"] = pd.to_datetime(fitur["tanggal_pertama_trending"])
ev = baca("model_evaluasi.csv")
imp = baca("model_feature_importance.csv")

# ------------------------------------------------------------------ sidebar
kategori_semua = fitur["category_name"].value_counts().index.tolist()
jumlah_kat = fitur["category_name"].value_counts()
tgl_min, tgl_max = fitur["tanggal_pertama_trending"].min().date(), fitur["tanggal_pertama_trending"].max().date()
if "kat" not in st.session_state:
    st.session_state.kat = kategori_semua
    st.session_state.tgl = (tgl_min, tgl_max)


def reset_filter():
    st.session_state.kat = kategori_semua
    st.session_state.tgl = (tgl_min, tgl_max)


st.sidebar.markdown("## :material/filter_alt: Filter")
st.sidebar.caption("Awalnya semua data dipakai. Klik kategori untuk mematikan atau menyalakannya.")
pilih_kat = st.sidebar.pills("Kategori", kategori_semua, selection_mode="multi", key="kat",
                             format_func=lambda k: f"{k} ({angka(jumlah_kat[k])})")
if not pilih_kat:
    st.sidebar.info("Tidak ada kategori dipilih, jadi semua kategori ditampilkan.", icon=":material/info:")
    pilih_kat = kategori_semua
rentang = st.sidebar.date_input("Tanggal pertama masuk daftar", key="tgl", min_value=tgl_min, max_value=tgl_max,
                                format="DD/MM/YYYY")
if isinstance(rentang, tuple) and len(rentang) == 2:
    awal, akhir = pd.Timestamp(rentang[0]), pd.Timestamp(rentang[1])
else:
    awal, akhir = pd.Timestamp(tgl_min), pd.Timestamp(tgl_max)
f = fitur[fitur["category_name"].isin(pilih_kat) & fitur["tanggal_pertama_trending"].between(awal, akhir)]
st.sidebar.button("Tampilkan semua lagi", icon=":material/restart_alt:", on_click=reset_filter,
                  width="stretch", disabled=len(f) == len(fitur))
st.sidebar.progress(len(f) / len(fitur), text=f"{angka(len(f))} dari {angka(len(fitur))} video")
st.sidebar.markdown("---")
st.sidebar.caption("Filter berlaku untuk tab Kategori sampai Model, dan tab Data. Tab Ringkasan, "
                   "Pembanding 2022, dan Tren 2022–2026 selalu memakai seluruh data.")
st.sidebar.markdown("**Tentang data**")
st.sidebar.caption("Daftar video terpopuler YouTube Indonesia, diambil lewat YouTube Data API v3 "
                   "(`chart=mostPopular`, `regionCode=ID`) setiap hari pukul 12.00 WIB, 23 Okt – 19 Nov 2026. "
                   "Diolah dengan Apache Spark (PySpark + MLlib).")
st.sidebar.caption("Kelompok Big Data 7ITA1")

if f.empty:
    st.warning("Tidak ada video untuk filter ini. Ubah pilihan kategori atau tanggal di sidebar.")
    st.stop()

# ------------------------------------------------------------------ header
st.title(":material/bar_chart: Analisis Trending YouTube Indonesia")
st.markdown("Apa yang membuat video masuk daftar terpopuler YouTube Indonesia, dan bisakah popularitasnya "
            "diprediksi? Mulai dari tab **Ringkasan**, lalu buka tab lain untuk detail tiap pertanyaan.")
n_hari = gabungan["trending_date"].nunique() if gabungan is not None else 28
k = st.columns(5)
k[0].metric("Video diamati", angka(len(f)), help="Jumlah video unik yang pernah masuk daftar (sesuai filter).")
k[1].metric("Hari pengamatan", f"{n_hari} hari", help="23 Oktober – 19 November 2026, sekali sehari.")
k[2].metric("Median views", angka(f["view_count"].median()),
            help="Nilai tengah: separuh video punya views di bawah angka ini.")
k[3].metric("Like per 100 views", angka(f["rasio_like_view"].median() * 100, 2),
            help="Median rasio like dibagi views, dikali 100.")
k[4].metric("Lama di daftar (rata-rata)", f"{angka(f['lama_trending_hari'].mean(), 1)} hari")

tab = st.tabs([":material/home: Ringkasan", ":material/category: Kategori", ":material/schedule: Waktu upload",
               ":material/timer: Durasi, judul & tag", ":material/trending_up: Lama trending",
               ":material/model_training: Model prediksi", ":material/compare_arrows: Pembanding 2022",
               ":material/timeline: Tren 2022–2026", ":material/table_view: Data"])

# ------------------------------------------------------------------ 0. ringkasan
with tab[0]:
    semua = fitur
    porsi = semua["category_name"].value_counts(normalize=True) * 100
    jam_top = semua["jam_upload"].value_counts().idxmax()
    sore = semua["jam_upload"].between(16, 19).mean() * 100
    rf = ev[ev["model"] == "Random Forest"].iloc[0] if ev is not None else None
    top_fitur = NAMA_FITUR.get(imp.iloc[0]["fitur"], imp.iloc[0]["fitur"]) if imp is not None else "Durasi video"
    satu_hari = (semua["lama_trending_hari"] == 1).mean() * 100
    kartu = [
        ("P1", "Kategori apa yang mendominasi?", f"Game {angka(porsi.iloc[0])}%",
         "Kebanyakan siaran live game yang panjang. Views per video tertinggi: Hiburan. Like per views tertinggi: Musik.",
         "Kategori"),
        ("P2", "Kapan waktu upload terbaik?", "Sore, 16.00–19.00 WIB",
         f"{angka(sore)}% video diunggah di jam ini, puncaknya {jam_top:02d}.00. Hari upload hampir tidak berpengaruh.",
         "Waktu upload"),
        ("P3", "Apakah durasi, judul, dan tag berpengaruh?", "Durasi paling berpengaruh",
         "Video 1–4 menit dan > 60 menit paling sering populer; 10–20 menit paling jarang. Judul pendek sedikit lebih baik; "
         "tag hampir tidak berpengaruh.", "Durasi, judul & tag"),
        ("P4", "Seberapa cepat masuk dan berapa lama bertahan?",
         f"{angka(semua['jam_sampai_trending'].median(), 1)} jam setelah upload",
         f"Itu waktu median sampai masuk daftar. {angka(satu_hari)}% video hanya bertahan 1 hari.", "Lama trending"),
        ("P5", "Bisakah popularitas diprediksi?",
         f"Ya, akurasi {angka(rf['akurasi'] * 100)}%" if rf is not None else "Ya",
         f"Random Forest, AUC {angka(rf['auc_roc'], 2)}. Faktor terpenting: {top_fitur.lower()}, panjang deskripsi, "
         f"jam upload." if rf is not None else "", "Model prediksi"),
    ]
    st.markdown("### Jawaban lima pertanyaan penelitian")
    st.markdown('<div class="grid">' + "".join(
        f'<div class="kartu"><span class="p">{p}</span><div class="q">{q}</div><div class="a">{a}</div>'
        f'<div class="d">{d}</div><div class="t">Detail: tab {t}</div></div>' for p, q, a, d, t in kartu) + "</div>",
        unsafe_allow_html=True)

    awas("<b>Konteks penting.</b> Data trending Indonesia 2022–2025 menunjukkan daftar yang stabil dan beragam: "
         "±14–21 video baru per hari, bertahan 11–15 hari, Game hanya 11–15%. Data kami (Okt–Nov 2026) sangat berbeda: "
         "146 video baru per hari, bertahan 1,3 hari, Game 78%. Perubahan ini terjadi setelah YouTube "
         "<b>menghapus halaman Trending pada 21 Juli 2025</b>. Jadi hasil kami menggambarkan daftar <i>Most Popular</i> "
         "versi baru. Detail di tab Tren 2022–2026.")

    st.markdown("### Saran untuk kreator")
    saran = [
        ("Kreator game", "Siaran live panjang (> 1 jam) yang dimulai sore sampai malam paling sering masuk daftar."),
        ("Kreator non-game", "Video Musik/Hiburan pendek (1–4 menit) punya peluang populer tertinggi."),
        ("Durasi", "Hindari durasi tanggung 10–20 menit, kelompok ini paling jarang populer."),
        ("Judul & tag", "Judul ringkas (±55 huruf) sedikit lebih baik; menambah banyak tag tidak membantu."),
        ("24 jam pertama", "Hampir semua video masuk daftar di hari pertama. Promosikan segera setelah upload."),
    ]
    st.markdown('<div class="grid">' + "".join(
        f'<div class="saran"><span class="n">{i}</span> <b>{j}</b><div class="d" style="margin-top:6px">{t}</div></div>'
        for i, (j, t) in enumerate(saran, 1)) + "</div>", unsafe_allow_html=True)

    with st.expander("Cara membaca dashboard ini"):
        st.markdown(
            "- **Masuk daftar / trending** = video muncul di daftar *Most Popular* YouTube Indonesia saat diambil.\n"
            "- **Populer** = video dengan views termasuk 25% teratas di data ini.\n"
            "- **Median** = nilai tengah; dipakai karena views sangat timpang (beberapa video punya puluhan juta views).\n"
            "- Arahkan kursor ke grafik untuk melihat angka persisnya. Filter di sidebar mengubah tab Kategori–Model dan Data.\n"
            "- Semua jam dalam WIB.")

# ------------------------------------------------------------------ 1. kategori
with tab[1]:
    st.markdown("### P1 · Kategori apa yang mendominasi dan paling banyak ditonton?")
    kat = (f.groupby("category_name")
           .agg(jumlah_video=("video_id", "count"), median_views=("view_count", "median"),
                like_per_view=("rasio_like_view", "median"))
           .reset_index().sort_values("jumlah_video", ascending=False))
    kat["porsi"] = kat["jumlah_video"] / kat["jumlah_video"].sum() * 100
    kat["like_100"] = kat["like_per_view"] * 100
    cukup = kat[kat["jumlah_video"] >= 10]
    if cukup.empty:
        cukup = kat
    top = kat.iloc[0]
    v_top = cukup.sort_values("median_views").iloc[-1]
    l_top = cukup.sort_values("like_100").iloc[-1]
    jawaban(f"<b>{top['category_name']}</b> menguasai <b>{angka(top['porsi'], 1)}%</b> video di daftar. "
            f"Tapi per video, yang paling banyak ditonton adalah <b>{v_top['category_name']}</b> "
            f"(median {angka(v_top['median_views'])} views), dan yang paling banyak di-like adalah "
            f"<b>{l_top['category_name']}</b> ({angka(l_top['like_100'], 2)} like per 100 views).")

    subjudul("Berapa banyak video dari tiap kategori?", "Persentase = porsi dari seluruh video di daftar.")
    fig = go.Figure(go.Bar(x=kat["jumlah_video"], y=kat["category_name"], orientation="h",
                           marker_color=[WARNA_KAT.get(c, ABU) for c in kat["category_name"]],
                           text=[f"{angka(p, 1)}%" for p in kat["porsi"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x} video<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Jumlah video")
    tampil(fig, tinggi=max(260, 34 * len(kat)))

    c1, c2 = st.columns(2)
    urut = cukup.sort_values("median_views")
    subjudul("Views per video", f"Median views. Hanya kategori dengan ≥ 10 video.", c1)
    fig = go.Figure(go.Bar(x=urut["median_views"], y=urut["category_name"], orientation="h",
                           marker_color=warna_sorot(urut["median_views"], urut["median_views"].max(), MERAH),
                           text=[angka(v) for v in urut["median_views"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:,.0f} views<extra></extra>"))
    tampil(fig, c1, tinggi=60 + 40 * len(urut))
    urut = cukup.sort_values("like_100")
    subjudul("Like per 100 views", "Ukuran keterlibatan penonton (median).", c2)
    fig = go.Figure(go.Bar(x=urut["like_100"], y=urut["category_name"], orientation="h",
                           marker_color=warna_sorot(urut["like_100"], urut["like_100"].max(), "#e07b39"),
                           text=[angka(v, 2) for v in urut["like_100"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.2f}<extra></extra>"))
    tampil(fig, c2, tinggi=60 + 40 * len(urut))

    with st.expander("Lihat tabel lengkap"):
        st.dataframe(kat[["category_name", "jumlah_video", "porsi", "median_views", "like_100"]], hide_index=True,
                     width="stretch", column_config={
                         "category_name": "Kategori", "jumlah_video": st.column_config.NumberColumn("Jumlah video"),
                         "porsi": st.column_config.ProgressColumn("Porsi", format="%.1f%%", min_value=0, max_value=100),
                         "median_views": st.column_config.NumberColumn("Median views", format="localized"),
                         "like_100": st.column_config.NumberColumn("Like per 100 views", format="%.2f")})

# ------------------------------------------------------------------ 2. waktu upload
with tab[2]:
    st.markdown("### P2 · Kapan waktu upload yang paling sering menghasilkan video trending?")
    jam = f.groupby("jam_upload").agg(jumlah_video=("video_id", "count"),
                                      median_views=("view_count", "median")).reindex(range(24), fill_value=0).reset_index()
    jam["persen"] = jam["jumlah_video"] / jam["jumlah_video"].sum() * 100
    hari = f.groupby("hari_upload").agg(jumlah_video=("video_id", "count")).reindex(HARI, fill_value=0).reset_index()
    hari["persen"] = hari["jumlah_video"] / hari["jumlah_video"].sum() * 100
    puncak = int(jam.loc[jam["jumlah_video"].idxmax(), "jam_upload"])
    sore = jam.loc[jam["jam_upload"].between(16, 19), "persen"].sum()
    jawaban(f"Paling banyak video trending diunggah <b>sore hari, 16.00–19.00 WIB</b> ({angka(sore)}% video, "
            f"padahal 4 jam itu hanya 17% dari sehari). Jam tersibuk: <b>{puncak:02d}.00</b>. "
            f"Hari upload hampir merata ({angka(hari['persen'].min())}–{angka(hari['persen'].max())}% per hari), "
            f"jadi harinya tidak terlalu penting.")

    subjudul("Jam upload video yang masuk daftar", "Batang biru = 16.00–19.00 WIB.")
    fig = go.Figure(go.Bar(x=[f"{j:02d}" for j in jam["jam_upload"]], y=jam["persen"],
                           marker_color=warna_sorot(None, jam["jam_upload"].between(16, 19).tolist()),
                           customdata=jam["jumlah_video"],
                           hovertemplate="Pukul %{x}.00: %{customdata} video (%{y:.1f}%)<extra></extra>"))
    fig.update_xaxes(title="Jam upload (WIB)")
    fig.update_yaxes(title="% video", ticksuffix="%")
    tampil(fig, tinggi=340)

    c1, c2 = st.columns([2, 3])
    subjudul("Hari upload", "Hampir rata: hari tidak terlalu berpengaruh.", c1)
    fig = go.Figure(go.Bar(x=hari["hari_upload"], y=hari["persen"], marker_color=ABU,
                           text=[f"{angka(p)}%" for p in hari["persen"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(ticksuffix="%", range=[0, hari["persen"].max() * 1.25])
    tampil(fig, c1, tinggi=320)
    subjudul("Peta hari × jam", "Makin gelap = makin banyak video yang diunggah pada hari dan jam itu.", c2)
    pivot = (f.pivot_table(index="hari_upload", columns="jam_upload", values="video_id", aggfunc="count")
             .reindex(index=HARI, columns=range(24)).fillna(0))
    fig = go.Figure(go.Heatmap(z=pivot.values, x=[f"{j:02d}" for j in pivot.columns], y=pivot.index,
                               colorscale="Blues", showscale=False,
                               hovertemplate="%{y} pukul %{x}.00: %{z:.0f} video<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    tampil(fig, c2, tinggi=320)
    st.caption("Catatan: jam upload yang sore juga dipengaruhi kebiasaan streamer game memulai live di sore hari.")

# ------------------------------------------------------------------ 3. durasi, judul, tag
with tab[3]:
    st.markdown("### P3 · Apakah durasi, panjang judul, dan jumlah tag berpengaruh?")
    bins = [-1, 60, 240, 600, 1200, 3600, float("inf")]
    label = ["≤ 1 menit", "1–4 menit", "4–10 menit", "10–20 menit", "20–60 menit", "> 60 menit"]
    g = f.assign(kelompok_durasi=pd.cut(f["durasi_detik"], bins, labels=label))
    dur = g.groupby("kelompok_durasi", observed=False).agg(
        jumlah_video=("video_id", "count"), persen_populer=("populer", "mean")).reset_index()
    dur["persen_populer"] = dur["persen_populer"].fillna(0) * 100
    dur["persen"] = dur["jumlah_video"] / dur["jumlah_video"].sum() * 100
    ada = dur[dur["jumlah_video"] >= 10]
    terbaik, terburuk = ada.loc[ada["persen_populer"].idxmax()], ada.loc[ada["persen_populer"].idxmin()]
    jawaban(f"<b>Durasi paling berpengaruh.</b> Peluang populer tertinggi ada di video <b>{terbaik['kelompok_durasi']}</b> "
            f"({angka(terbaik['persen_populer'])}% populer) dan terendah di <b>{terburuk['kelompok_durasi']}</b> "
            f"({angka(terburuk['persen_populer'])}%). Judul pendek sedikit lebih baik, sedangkan jumlah tag hampir "
            f"tidak berpengaruh.")

    c1, c2 = st.columns(2)
    subjudul("Berapa panjang video yang masuk daftar?", "Porsi video per kelompok durasi.", c1)
    fig = go.Figure(go.Bar(x=dur["kelompok_durasi"].astype(str), y=dur["persen"], marker_color=ABU,
                           text=[f"{angka(p)}%" for p in dur["persen"]], textposition="outside", cliponaxis=False,
                           customdata=dur["jumlah_video"], hovertemplate="%{x}: %{customdata} video<extra></extra>"))
    fig.update_yaxes(ticksuffix="%", range=[0, dur["persen"].max() * 1.2])
    tampil(fig, c1)
    subjudul("Durasi mana yang paling sering populer?",
             "% video di kelompok itu yang views-nya masuk 25% teratas. Garis putus = rata-rata 25%.", c2)
    sorot = (dur["kelompok_durasi"] == terbaik["kelompok_durasi"]).tolist()
    fig = go.Figure(go.Bar(x=dur["kelompok_durasi"].astype(str), y=dur["persen_populer"],
                           marker_color=[MERAH if s else "#e9b6c9" for s in sorot],
                           text=[f"{angka(p)}%" for p in dur["persen_populer"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: %{y:.1f}% populer<extra></extra>"))
    fig.add_hline(y=25, line_dash="dot", line_color=ABU)
    fig.update_yaxes(ticksuffix="%", range=[0, dur["persen_populer"].max() * 1.2])
    tampil(fig, c2)

    kolom = {"durasi_menit": "Durasi (menit)", "panjang_judul": "Panjang judul (huruf)", "jumlah_tag": "Jumlah tag",
             "panjang_deskripsi": "Panjang deskripsi (huruf)", "jam_sampai_trending": "Jam sampai masuk daftar"}
    c1, c2 = st.columns(2)
    subjudul("Video populer vs tidak populer", "Nilai tengah (median) tiap karakteristik.", c1)
    banding = f.groupby("populer")[list(kolom)].median().T
    banding = banding.reindex(columns=[1, 0]).rename(columns={1: "Populer", 0: "Tidak populer"})
    banding.index = [kolom[i] for i in banding.index]
    c1.dataframe(banding, width="stretch", column_config={
        "Populer": st.column_config.NumberColumn(format="%.1f"),
        "Tidak populer": st.column_config.NumberColumn(format="%.1f")})
    subjudul("Seberapa kuat hubungannya dengan views?",
             "Korelasi Spearman: 0 = tidak berhubungan, makin jauh dari 0 makin kuat. Negatif = makin besar, views makin kecil.",
             c2)
    kor = f[list(kolom) + ["view_count"]].corr(method="spearman")["view_count"].drop("view_count")
    kor = kor.reindex(kor.abs().sort_values().index)
    fig = go.Figure(go.Bar(x=kor.values, y=[kolom[i] for i in kor.index], orientation="h",
                           marker_color=[BIRU if v > 0 else MERAH for v in kor.values],
                           text=[angka(v, 2) for v in kor.values], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fig.update_xaxes(range=[-0.5, 0.5], zeroline=True, zerolinecolor="#9aa5b1")
    tampil(fig, c2, tinggi=260)

# ------------------------------------------------------------------ 4. lama trending
with tab[4]:
    st.markdown("### P4 · Seberapa cepat video masuk trending dan berapa lama bertahan?")
    med = f["jam_sampai_trending"].median()
    satu = (f["lama_trending_hari"] == 1).mean() * 100
    jawaban(f"Video masuk daftar dengan <b>cepat</b>: median <b>{angka(med, 1)} jam</b> setelah upload. Tapi juga "
            f"<b>cepat keluar</b>: <b>{angka(satu)}%</b> video hanya muncul 1 hari. Artinya 24 jam pertama setelah "
            f"upload paling menentukan.")
    m = st.columns(4)
    m[0].metric("Median waktu sampai masuk", f"{angka(med, 1)} jam")
    m[1].metric("Masuk dalam < 24 jam", f"{angka((f['jam_sampai_trending'] < 24).mean() * 100)}%")
    m[2].metric("Hanya 1 hari di daftar", f"{angka(satu)}%")
    m[3].metric("Paling lama di daftar", f"{int(f['lama_trending_hari'].max())} hari")

    c1, c2 = st.columns(2)
    batas = [-1, 6, 12, 24, 48, 72, 168, float("inf")]
    lbl = ["< 6 jam", "6–12 jam", "12–24 jam", "1–2 hari", "2–3 hari", "3–7 hari", "> 7 hari"]
    jeda = pd.cut(f["jam_sampai_trending"], batas, labels=lbl).value_counts(normalize=True).reindex(lbl) * 100
    subjudul("Berapa lama dari upload sampai masuk daftar?", "Batang biru = kurang dari 24 jam.", c1)
    fig = go.Figure(go.Bar(x=lbl, y=jeda.values, marker_color=[BIRU] * 3 + [ABU_MUDA] * 4,
                           text=[f"{angka(v)}%" for v in jeda.values], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(ticksuffix="%", range=[0, jeda.max() * 1.2])
    tampil(fig, c1)
    lama = f["lama_trending_hari"].value_counts(normalize=True).sort_index() * 100
    subjudul("Berapa hari video bertahan di daftar?", "Jumlah hari berbeda video terlihat di daftar.", c2)
    fig = go.Figure(go.Bar(x=[f"{int(i)} hari" for i in lama.index], y=lama.values,
                           marker_color=[BIRU] + [ABU_MUDA] * (len(lama) - 1),
                           text=[f"{angka(v)}%" if v >= 0.5 else "" for v in lama.values], textposition="outside",
                           cliponaxis=False, hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(ticksuffix="%", range=[0, lama.max() * 1.2])
    tampil(fig, c2)

    subjudul("10 video paling lama bertahan", "Klik tautan untuk membuka videonya di YouTube.")
    t10 = f.nlargest(10, "lama_trending_hari").assign(link=lambda d: "https://youtu.be/" + d["video_id"])
    st.dataframe(t10[["title", "channel_title", "category_name", "lama_trending_hari", "rank_terbaik", "view_count", "link"]],
                 hide_index=True, width="stretch", column_config={
                     "title": st.column_config.TextColumn("Judul", width="large"), "channel_title": "Channel",
                     "category_name": "Kategori", "lama_trending_hari": st.column_config.NumberColumn("Hari di daftar"),
                     "rank_terbaik": st.column_config.NumberColumn("Peringkat terbaik"),
                     "view_count": st.column_config.NumberColumn("Views", format="localized"),
                     "link": st.column_config.LinkColumn("Video", display_text="Buka")})

# ------------------------------------------------------------------ 5. model
with tab[5]:
    st.markdown("### P5 · Bisakah popularitas diprediksi, dan faktor apa yang paling menentukan?")
    if ev is None or imp is None:
        st.info("Jalankan `python analisis/modeling.py` untuk menampilkan hasil model.")
    else:
        rf = ev[ev["model"] == "Random Forest"].iloc[0]
        lr = ev[ev["model"] == "Logistic Regression"].iloc[0]
        batas = fitur.loc[fitur["populer"] == 1, "view_count"].min()
        dasar = (rf["TN"] + rf["FP"]) / (rf["TN"] + rf["FP"] + rf["TP"] + rf["FN"]) * 100
        fit = imp.copy()
        fit["nama"] = fit["fitur"].map(lambda x: NAMA_FITUR.get(x, x.replace("category_name = ", "Kategori: ")
                                                                .replace("hari_upload = ", "Hari: ")))
        jawaban(f"<b>Ya.</b> Model <b>Random Forest</b> menebak benar <b>{angka(rf['akurasi'] * 100)}%</b> video "
                f"(AUC {angka(rf['auc_roc'], 2)}), lebih baik dari tebakan asal \"semua tidak populer\" "
                f"({angka(dasar)}%). Faktor terpenting: <b>{', '.join(fit['nama'].head(3).str.lower())}</b>.")
        st.caption(f"Video disebut **populer** jika views-nya termasuk 25% teratas (≥ {angka(batas)} views). Model hanya "
                   "melihat ciri video yang diketahui sebelum ditonton (durasi, judul, tag, jam upload, kategori, dll.), "
                   "bukan views/like/komentar. Data dibagi 80% untuk melatih dan 20% untuk menguji.")
        m = st.columns(4)
        m[0].metric("Akurasi", f"{angka(rf['akurasi'] * 100, 1)}%", f"+{angka(rf['akurasi'] * 100 - dasar, 1)} poin "
                    "dari tebakan asal", help="Persentase tebakan yang benar di data uji.")
        m[1].metric("Precision (populer)", f"{angka(rf['precision_populer'] * 100, 1)}%",
                    help="Dari video yang ditebak populer, berapa persen yang benar-benar populer.")
        m[2].metric("Recall (populer)", f"{angka(rf['recall_populer'] * 100, 1)}%",
                    help="Dari semua video populer, berapa persen yang berhasil ditemukan model.")
        m[3].metric("AUC", angka(rf["auc_roc"], 3),
                    help="Kemampuan membedakan populer vs tidak. 0,5 = menebak acak, 1 = sempurna.")

        c1, c2 = st.columns([3, 2])
        top = fit.head(10).iloc[::-1]
        subjudul("Faktor apa yang paling dipakai model?", "Feature importance Random Forest (makin panjang makin penting).",
                 c1)
        fig = go.Figure(go.Bar(x=top["importance"] * 100, y=top["nama"], orientation="h",
                               marker_color=[MERAH if i >= len(top) - 3 else "#e9b6c9" for i in range(len(top))],
                               text=[f"{angka(v * 100, 1)}%" for v in top["importance"]], textposition="outside",
                               cliponaxis=False, hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
        fig.update_xaxes(ticksuffix="%")
        tampil(fig, c1, tinggi=400)
        subjudul("Random Forest vs Logistic Regression", "Random Forest unggul di hampir semua ukuran.", c2)
        ukuran = ["akurasi", "precision_populer", "recall_populer", "f1_populer", "auc_roc"]
        nama_u = ["Akurasi", "Precision", "Recall", "F1", "AUC"]
        fig = go.Figure([go.Bar(name=n, x=nama_u, y=[r[u] * 100 for u in ukuran], marker_color=w,
                                hovertemplate="%{x}: %{y:.1f}<extra>" + n + "</extra>")
                         for n, r, w in [("Random Forest", rf, BIRU), ("Logistic Regression", lr, ABU_MUDA)]])
        fig.update_layout(barmode="group")
        fig.update_yaxes(range=[0, 100])
        tampil(fig, c2, tinggi=400, legenda=True)

        with st.expander("Detail tebakan model (confusion matrix)"):
            cm = pd.DataFrame([[rf["TN"], rf["FP"]], [rf["FN"], rf["TP"]]],
                              index=["Sebenarnya tidak populer", "Sebenarnya populer"],
                              columns=["Ditebak tidak populer", "Ditebak populer"])
            fig = px.imshow(cm, text_auto=True, color_continuous_scale="Blues")
            fig.update_layout(coloraxis_showscale=False)
            fig.update_traces(textfont_size=18)
            tampil(fig, tinggi=300)
            st.caption(f"Dari {int(rf['TP'] + rf['FN'])} video populer di data uji, {int(rf['TP'])} berhasil ditebak. "
                       f"Dari {int(rf['TN'] + rf['FP'])} video tidak populer, {int(rf['TN'])} ditebak benar.")

# ------------------------------------------------------------------ 6. pembanding 2022
with tab[6]:
    st.markdown("### Pembanding: trending Indonesia 2022 vs data kami 2026")
    ring = baca("banding_ringkasan.csv")
    if ring is None:
        st.info("Jalankan `python analisis/perbandingan_2022.py` untuk menampilkan perbandingan.")
    else:
        r = ring.set_index("metrik")
        kb = baca("banding_kategori.csv").set_index("category_name")
        jawaban(f"Isi daftar berubah drastis. Tahun 2022 daftarnya <b>campuran</b> (Hiburan, Musik, Game, Olahraga) dan "
                f"video bertahan ±{angka(r.loc['rata_lama_trending_hari', '2022'])} hari. Tahun 2026 hampir semuanya "
                f"<b>Game/live</b> dan berganti hampir setiap hari. Yang tetap sama: jam upload favorit tetap sore.")
        st.caption("Data 2022: 1 Jan – 13 Sep 2022 (246 hari, 47.321 baris), dataset Kaggle *Indonesia's Trending YouTube "
                   "Video Statistics* (github.com/tmtsmrsl/TrendingYoutubeVideos), diambil dengan cara yang sama.")
        m = st.columns(5)
        for kol, (judul, kunci, d, akh) in zip(m, [
                ("Porsi Game", None, 1, "%"), ("Median durasi (menit)", "median_durasi_menit", 1, ""),
                ("Lama di daftar (hari)", "rata_lama_trending_hari", 1, ""),
                ("Video baru per hari", "video_baru_per_hari", 0, ""),
                ("Like per 100 views", "median_like_per_view_persen", 2, "")]):
            a, b = (kb.loc["Game", "persen_2022"], kb.loc["Game", "persen_2026"]) if kunci is None else \
                (r.loc[kunci, "2022"], r.loc[kunci, "2026"])
            kpi(kol, judul, f"{angka(a, d)}{akh} → <span style='color:#2a78d6'>{angka(b, d)}{akh}</span>", "2022 → 2026")

        def grup(nama, x, judul, cara, wadah, urut=None, n=None):
            t = baca(f"banding_{nama}.csv")
            if t is None:
                return
            if n:
                t = t.sort_values("persen_2026", ascending=False).head(n)
            sumbu = [str(v) for v in (urut or t[x].tolist())]
            t = t.set_index(t[x].astype(str)).reindex(sumbu)
            fig = go.Figure([go.Bar(name=th, x=sumbu, y=t[f"persen_{th}"], marker_color=w,
                                    hovertemplate="%{x}: %{y:.1f}%<extra>" + th + "</extra>")
                             for th, w in [("2022", ABU_MUDA), ("2026", BIRU)]])
            fig.update_layout(barmode="group")
            fig.update_yaxes(ticksuffix="%")
            subjudul(judul, cara, wadah)
            tampil(fig, wadah, legenda=True)

        c1, c2 = st.columns(2)
        grup("kategori", "category_name", "Kategori", "Porsi video per kategori (8 terbesar di 2026).", c1, n=8)
        grup("durasi", "kelompok_durasi", "Durasi", "2026 jauh lebih banyak video > 60 menit (live).", c2)
        c1, c2 = st.columns(2)
        grup("jam_upload", "jam_upload", "Jam upload (WIB)", "Pola sore hari tetap ada di kedua tahun.", c1)
        grup("hari_upload", "hari_upload", "Hari upload", "Sama-sama hampir rata.", c2, urut=HARI)

        with st.expander("Tabel ringkasan lengkap"):
            nama = {"jumlah_hari": "Jumlah hari data", "baris_snapshot": "Baris data", "video_baru_per_hari":
                    "Video baru per hari", "video_unik": "Video unik", "median_views": "Median views",
                    "median_like": "Median like", "median_like_per_view_persen": "Like per 100 views (median)",
                    "median_durasi_menit": "Median durasi (menit)", "persen_shorts_60_detik": "% video ≤ 60 detik",
                    "median_panjang_judul": "Median panjang judul", "median_jumlah_tag": "Median jumlah tag",
                    "rata_lama_trending_hari": "Rata-rata hari di daftar",
                    "median_jam_sampai_trending": "Median jam sampai masuk daftar", "persen_hd": "% video HD",
                    "persen_ada_caption": "% ada subtitle"}
            t = r.copy()
            t.index = [nama.get(i, i) for i in t.index]
            st.dataframe(t.map(lambda v: "–" if pd.isna(v) else angka(v, 0 if float(v).is_integer() else 2)),
                         width="stretch")
            st.caption("Median views tidak bisa dibandingkan langsung: video 2022 bertahan ±8 hari sehingga "
                       "views terakhirnya jauh lebih besar.")

# ------------------------------------------------------------------ 7. tren 2022-2026
with tab[7]:
    st.markdown("### Tren 3 tahun: stabil 2022–2025, lalu berubah total di 2026")
    ring = baca("tren_ringkasan.csv")
    if ring is None:
        st.info("Jalankan `python analisis/tren_2022_2025.py` untuk menampilkan tren.")
    else:
        r = ring.set_index("metrik")
        jawaban("Selama Juli 2022 – Juni 2025 daftar trending Indonesia <b>stabil</b> dan hanya berubah pelan. "
                "Data kami (Okt–Nov 2026) <b>putus total</b> dari pola itu. Di antara keduanya, pada "
                "<b>21 Juli 2025 YouTube menghapus halaman Trending</b> dan menggantinya dengan YouTube Charts. "
                "Jadi perubahan ini kemungkinan besar karena cara YouTube menyusun daftar, bukan karena selera penonton "
                "berubah mendadak.", label="Inti temuan")
        st.caption("Sumber 2022–2025: *Global YouTube Trending Dataset*, University of Illinois "
                   "(doi.org/10.13012/B2IDB-9307654_V1). Baris Indonesia saja: 867.712 baris, 18.076 video, "
                   "diambil 4 kali sehari. Dataset ini tidak punya kolom like dan durasi.")
        m = st.columns(4)
        def rentang(kunci, d=0):
            v = r.loc[kunci, PERIODE[:4]].astype(float)
            return f"{angka(v.min(), d)}–{angka(v.max(), d)}"
        kpi(m[0], "Porsi Game", f"{rentang('persen_game')}% → <span style='color:#2a78d6'>"
            f"{angka(r.loc['persen_game', PERIODE[4]])}%</span>", "2022–2025 → 2026")
        kpi(m[1], "Hari di daftar (rata-rata)", f"{rentang('rata_lama_trending_hari')} → <span style='color:#2a78d6'>"
            f"{angka(r.loc['rata_lama_trending_hari', PERIODE[4]], 1)}</span>", "2022–2025 → 2026")
        kpi(m[2], "Video baru per hari", f"{rentang('video_baru_per_hari')} → <span style='color:#2a78d6'>"
            f"{angka(r.loc['video_baru_per_hari', PERIODE[4]])}</span>", "2022–2025 → 2026")
        kpi(m[3], "Jumlah tag per video", f"{angka(r.loc['median_jumlah_tag', PERIODE[0]])} → <span style='color:#2a78d6'>"
            f"{angka(r.loc['median_jumlah_tag', PERIODE[4]])}</span>", "median, 2022 → 2026")

        kat = baca("tren_kategori.csv")
        if kat is not None:
            utama = ["Game", "Hiburan", "Musik", "Olahraga", "Blog & Orang"]
            subjudul("Porsi kategori per periode",
                     "% video yang baru masuk daftar. Area biru = setelah halaman Trending dihapus.")
            fig = go.Figure()
            for c in utama:
                d = kat[kat["category_name"] == c].set_index("periode").reindex(PERIODE)
                fig.add_trace(go.Scatter(x=PERIODE, y=d["persen"], name=c, mode="lines+markers",
                                         line=dict(color=WARNA_KAT[c], width=4 if c == "Game" else 2.5),
                                         hovertemplate="%{x}: %{y:.1f}%<extra>" + c + "</extra>"))
            fig.add_vrect(x0=3.5, x1=4.5, fillcolor=BIRU, opacity=.07, line_width=0)
            fig.add_annotation(x=3.5, y=80, text="21 Jul 2025:<br>halaman Trending dihapus", showarrow=False,
                               xanchor="right", align="right", font=dict(size=12, color="#52606d"))
            fig.update_xaxes(type="category")
            fig.update_yaxes(ticksuffix="%", range=[0, 85])
            tampil(fig, tinggi=400, legenda=True)

        bk = baca("tren_bulanan_kategori.csv")
        bl = baca("tren_bulanan.csv")
        if bk is not None and bl is not None:
            c1, c2 = st.columns(2)
            subjudul("Porsi kategori per bulan", "Garis putus = tidak ada data Juli 2025 – September 2026.", c1)
            fig = go.Figure()
            for c in ["Game", "Hiburan", "Musik", "Olahraga", "Blog & Orang"]:
                d = bk[bk["category_name"] == c]
                fig.add_trace(go.Scatter(x=d["bulan"], y=d["persen"], name=c, mode="lines",
                                         line=dict(color=WARNA_KAT[c], width=3 if c == "Game" else 1.8),
                                         hovertemplate="%{x}: %{y:.1f}%<extra>" + c + "</extra>"))
            fig.update_xaxes(type="category", categoryorder="category ascending", nticks=10)
            fig.add_vline(x="2025-06", line_dash="dot", line_color=ABU)
            fig.update_yaxes(ticksuffix="%")
            tampil(fig, c1, legenda=True)
            subjudul("Video yang baru masuk daftar per bulan",
                     "Okt 2026 hanya 9 hari data dan Nov 19 hari, tapi jumlahnya tetap jauh lebih banyak.", c2)
            fig = go.Figure(go.Bar(x=bl["bulan"], y=bl["video_baru"],
                                   marker_color=[BIRU if b >= "2026" else ABU_MUDA for b in bl["bulan"]],
                                   hovertemplate="%{x}: %{y} video<extra></extra>"))
            fig.update_xaxes(type="category", nticks=10)
            tampil(fig, c2, legenda=False)

        jam = baca("tren_jam_upload.csv")
        if jam is not None:
            subjudul("Yang tidak berubah: jam upload favorit tetap sore",
                     "% video per jam upload (WIB). Area kuning = 16.00–19.00.")
            fig = go.Figure()
            for p in PERIODE:
                d = jam[jam["periode"] == p].sort_values("jam_upload")
                fig.add_trace(go.Scatter(x=d["jam_upload"], y=d["persen"], name=p, mode="lines",
                                         line=dict(color=WARNA_PERIODE[p], width=3.5 if p == PERIODE[4] else 2),
                                         hovertemplate="Pukul %{x}.00: %{y:.1f}%<extra>" + p + "</extra>"))
            fig.add_vrect(x0=15.5, x1=19.5, fillcolor="#e0a100", opacity=.1, line_width=0)
            fig.update_xaxes(dtick=2, title="Jam upload (WIB)")
            fig.update_yaxes(ticksuffix="%")
            tampil(fig, tinggi=340, legenda=True)

        c1, c2 = st.columns(2)
        ch = baca("tren_channel_teratas.csv")
        if ch is not None:
            subjudul("Channel paling sering masuk daftar", None, c1)
            p = c1.selectbox("Periode", PERIODE, index=4, key="ch")
            c1.dataframe(ch[ch["periode"] == p][["peringkat", "channel_title", "video", "median_views"]]
                         .assign(median_views=lambda d: d["median_views"].map(angka)),
                         hide_index=True, width="stretch", column_config={
                             "peringkat": st.column_config.NumberColumn("#", width="small"), "channel_title": "Channel",
                             "video": "Jumlah video", "median_views": st.column_config.TextColumn("Median views")})
        tg = baca("tren_tag_teratas.csv")
        if tg is not None:
            subjudul("Tag paling sering dipakai", None, c2)
            p = c2.selectbox("Periode", [x for x in PERIODE if x in set(tg["periode"])], index=0, key="tg")
            c2.dataframe(tg[tg["periode"] == p][["peringkat", "tag", "video"]], hide_index=True, width="stretch",
                         column_config={"peringkat": st.column_config.NumberColumn("#", width="small"),
                                        "tag": "Tag", "video": "Jumlah video"})

        with st.expander("Tabel ringkasan lengkap per periode"):
            nama_metrik = {
                "jumlah_hari": "Jumlah hari data", "video_unik": "Video unik", "video_baru_per_hari": "Video baru per hari",
                "median_views": "Median views", "median_komentar": "Median komentar",
                "median_komentar_per_1000_view": "Komentar per 1.000 views (median)",
                "rata_lama_trending_hari": "Rata-rata hari di daftar",
                "median_jam_sampai_trending": "Median jam sampai masuk daftar",
                "median_panjang_judul": "Median panjang judul", "median_jumlah_tag": "Median jumlah tag",
                "persen_audio_indonesia": "% audio bahasa Indonesia", "persen_audio_korea": "% audio bahasa Korea",
                "persen_game": "% kategori Game"}
            t = r.copy()
            t.index = [nama_metrik.get(i, i) for i in t.index]
            st.dataframe(t.map(lambda v: "–" if pd.isna(v) else angka(v, 0 if float(v).is_integer() else 2)),
                         width="stretch")
        with st.expander("Catatan metode dan keterbatasan"):
            st.markdown(
                "- Data Illinois diambil 4 kali sehari (00/06/12/18 UTC), data kami sekali sehari 12.00 WIB. "
                "Lama di daftar dihitung sebagai jumlah **tanggal berbeda** video terlihat, jadi tetap sebanding.\n"
                "- Views adalah nilai pada pengambilan terakhir. Video 2022–2025 diamati jauh lebih lama, sehingga "
                "median views antar periode tidak sebanding langsung.\n"
                "- Periode ditentukan dari tanggal pertama video masuk daftar. 2022 dan 2025 hanya setengah tahun.\n"
                "- Tidak ada data Juli 2025 – September 2026, jadi titik tepat perubahan diketahui dari pengumuman "
                "YouTube, bukan dari data.\n"
                "- Baris Indonesia disaring dari arsip 77 GB (semua negara) dengan "
                "`dataset_pendukung/saring_indonesia_illinois.py`, lalu diolah dengan PySpark di "
                "`analisis/tren_2022_2025.py`.")

# ------------------------------------------------------------------ 8. data
with tab[8]:
    st.markdown("### Data per video")
    st.caption("Satu baris = satu video (sesuai filter di sidebar). Diurutkan dari views terbanyak.")
    cari = st.text_input("Cari judul atau channel", placeholder="mis. Windah, Mobile Legends, ...")
    d = f
    if cari:
        d = d[d["title"].str.contains(cari, case=False, na=False) | d["channel_title"].str.contains(cari, case=False, na=False)]
    d = d.sort_values("view_count", ascending=False).assign(link=lambda x: "https://youtu.be/" + x["video_id"])
    st.caption(f"{angka(len(d))} video")
    st.dataframe(
        d[["title", "channel_title", "category_name", "view_count", "like_count", "durasi_menit", "jam_upload",
           "hari_upload", "lama_trending_hari", "rank_terbaik", "populer", "link"]],
        hide_index=True, width="stretch", height=520, column_config={
            "title": st.column_config.TextColumn("Judul", width="large"), "channel_title": "Channel",
            "category_name": "Kategori", "view_count": st.column_config.NumberColumn("Views", format="localized"),
            "like_count": st.column_config.NumberColumn("Like", format="localized"),
            "durasi_menit": st.column_config.NumberColumn("Durasi (menit)", format="%.1f"),
            "jam_upload": st.column_config.NumberColumn("Jam upload", format="%d.00"), "hari_upload": "Hari upload",
            "lama_trending_hari": "Hari di daftar", "rank_terbaik": "Peringkat terbaik",
            "populer": st.column_config.CheckboxColumn("Populer"),
            "link": st.column_config.LinkColumn("Video", display_text="Buka")})
    st.download_button("Unduh semua kolom (CSV)", d.drop(columns="link").to_csv(index=False).encode("utf-8-sig"),
                       "fitur_video_filter.csv", "text/csv", icon=":material/download:")
