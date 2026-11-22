"""
Kartu #16: dashboard visualisasi hasil analisis trending YouTube Indonesia.

Membaca tabel hasil di analisis/output/ (jalankan dulu preprocessing_eda.py, modeling.py,
perbandingan_2022.py, dan tren_2022_2025.py). Jalankan:

    pip install streamlit plotly pandas
    streamlit run dashboard/app.py
"""

import os

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analisis", "output")
BIRU, ABU, MERAH = "#2a78d6", "#a9b1bb", "#c2477a"
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

st.set_page_config(page_title="Trending YouTube Indonesia", page_icon="📊", layout="wide")


@st.cache_data
def baca(nama):
    path = os.path.join(OUT, nama)
    return pd.read_csv(path, encoding="utf-8-sig") if os.path.exists(path) else None


fitur = baca("fitur_video.csv")
if fitur is None:
    st.error("analisis/output/fitur_video.csv belum ada. Jalankan dulu `python analisis/preprocessing_eda.py`.")
    st.stop()
gabungan = baca("data_gabungan.csv")
fitur["tanggal_pertama_trending"] = pd.to_datetime(fitur["tanggal_pertama_trending"])

# ------------------------------------------------------------------ sidebar
st.sidebar.title("Filter")
kategori_semua = fitur["category_name"].value_counts().index.tolist()
pilih_kat = st.sidebar.multiselect("Kategori", kategori_semua, default=kategori_semua)
tgl_min, tgl_max = fitur["tanggal_pertama_trending"].min().date(), fitur["tanggal_pertama_trending"].max().date()
rentang = st.sidebar.date_input("Tanggal pertama trending", (tgl_min, tgl_max), min_value=tgl_min, max_value=tgl_max)
if isinstance(rentang, tuple) and len(rentang) == 2:
    awal, akhir = pd.Timestamp(rentang[0]), pd.Timestamp(rentang[1])
else:
    awal, akhir = pd.Timestamp(tgl_min), pd.Timestamp(tgl_max)
f = fitur[fitur["category_name"].isin(pilih_kat) & fitur["tanggal_pertama_trending"].between(awal, akhir)]
st.sidebar.caption(f"{len(f):,} dari {len(fitur):,} video".replace(",", "."))
st.sidebar.markdown("---")
st.sidebar.caption("Sumber: YouTube Data API v3, `chart=mostPopular`, `regionCode=ID`, diambil tiap hari 12.00 WIB.")

if f.empty:
    st.warning("Tidak ada video untuk filter ini.")
    st.stop()


def angka(x, desimal=0):
    return f"{x:,.{desimal}f}".replace(",", "#").replace(".", ",").replace("#", ".")


# ------------------------------------------------------------------ header
st.title("Analisis Trending YouTube Indonesia")
st.caption("Faktor penentu popularitas video · Apache Spark (PySpark + MLlib) · Kelompok Big Data 7ITA1")

n_hari = gabungan["trending_date"].nunique() if gabungan is not None else None
k = st.columns(5)
k[0].metric("Video unik", angka(len(f)))
k[1].metric("Hari pengamatan", n_hari if n_hari else "-")
k[2].metric("Median views", angka(f["view_count"].median()))
k[3].metric("Median like/view", f"{angka(f['rasio_like_view'].median() * 100, 2)}%")
k[4].metric("Rata-rata lama trending", f"{angka(f['lama_trending_hari'].mean(), 2)} hari")

tab = st.tabs(["Kategori", "Waktu upload", "Durasi, judul & tag", "Lama trending",
               "Model prediksi", "Pembanding 2022", "Tren 2022–2026", "Kesimpulan", "Data"])

# ------------------------------------------------------------------ 1. kategori
with tab[0]:
    st.subheader("P1 · Kategori apa yang mendominasi dan paling banyak ditonton?")
    kat = (f.groupby("category_name")
           .agg(jumlah_video=("video_id", "count"), median_views=("view_count", "median"),
                like_per_view=("rasio_like_view", "mean"))
           .reset_index().sort_values("jumlah_video", ascending=False))
    kat["porsi"] = kat["jumlah_video"] / kat["jumlah_video"].sum() * 100
    c1, c2 = st.columns(2)
    fig = px.bar(kat, x="jumlah_video", y="category_name", orientation="h", text=kat["porsi"].round(1).astype(str) + "%",
                 labels={"jumlah_video": "Jumlah video", "category_name": ""}, title="Jumlah video per kategori")
    fig.update_traces(marker_color=BIRU)
    fig.update_yaxes(autorange="reversed")
    c1.plotly_chart(fig, width="stretch")
    kat_cukup = kat[kat["jumlah_video"] >= 10]
    fig = px.scatter(kat_cukup, x="median_views", y=kat_cukup["like_per_view"] * 100, size="jumlah_video",
                     text="category_name", labels={"median_views": "Median views", "y": "Rata-rata like/view (%)"},
                     title="Views vs engagement (kategori ≥ 10 video)")
    fig.update_traces(marker_color=BIRU, textposition="top center")
    c2.plotly_chart(fig, width="stretch")
    st.dataframe(kat.rename(columns={"category_name": "Kategori", "jumlah_video": "Jumlah video",
                                     "median_views": "Median views", "like_per_view": "Rata-rata like/view",
                                     "porsi": "Porsi (%)"}).round(4), hide_index=True, width="stretch")

# ------------------------------------------------------------------ 2. waktu upload
with tab[1]:
    st.subheader("P2 · Kapan waktu upload yang paling sering menghasilkan video trending?")
    c1, c2 = st.columns(2)
    jam = f.groupby("jam_upload").agg(jumlah_video=("video_id", "count"),
                                      median_views=("view_count", "median")).reindex(range(24), fill_value=0).reset_index()
    fig = px.bar(jam, x="jam_upload", y="jumlah_video", labels={"jam_upload": "Jam upload (WIB)", "jumlah_video": "Jumlah video"},
                 title="Jumlah video trending per jam upload")
    fig.update_traces(marker_color=BIRU)
    c1.plotly_chart(fig, width="stretch")
    hari = f.groupby("hari_upload").agg(jumlah_video=("video_id", "count"),
                                        median_views=("view_count", "median")).reindex(HARI).reset_index()
    fig = px.bar(hari, x="hari_upload", y="jumlah_video", labels={"hari_upload": "", "jumlah_video": "Jumlah video"},
                 title="Jumlah video trending per hari upload")
    fig.update_traces(marker_color=BIRU)
    c2.plotly_chart(fig, width="stretch")
    pivot = f.pivot_table(index="hari_upload", columns="jam_upload", values="video_id", aggfunc="count").reindex(HARI)
    fig = px.imshow(pivot, color_continuous_scale="Blues", aspect="auto",
                    labels={"x": "Jam upload (WIB)", "y": "", "color": "Video"}, title="Peta panas hari × jam upload")
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ 3. durasi, judul, tag
with tab[2]:
    st.subheader("P3 · Apakah durasi, panjang judul, dan jumlah tag berpengaruh?")
    bins = [-1, 60, 240, 600, 1200, 3600, float("inf")]
    label = ["≤ 1 menit", "1–4 menit", "4–10 menit", "10–20 menit", "20–60 menit", "> 60 menit"]
    g = f.assign(kelompok_durasi=pd.cut(f["durasi_detik"], bins, labels=label))
    dur = g.groupby("kelompok_durasi", observed=False).agg(
        jumlah_video=("video_id", "count"), median_views=("view_count", "median"),
        rata_lama_trending=("lama_trending_hari", "mean"), persen_populer=("populer", "mean")).reset_index()
    dur["persen_populer"] *= 100
    c1, c2 = st.columns(2)
    fig = px.bar(dur, x="kelompok_durasi", y="jumlah_video", labels={"kelompok_durasi": "", "jumlah_video": "Jumlah video"},
                 title="Jumlah video per kelompok durasi")
    fig.update_traces(marker_color=BIRU)
    c1.plotly_chart(fig, width="stretch")
    fig = px.bar(dur, x="kelompok_durasi", y="persen_populer", labels={"kelompok_durasi": "", "persen_populer": "% populer"},
                 title="Persentase video populer per kelompok durasi")
    fig.update_traces(marker_color=MERAH)
    c2.plotly_chart(fig, width="stretch")

    kolom = ["durasi_menit", "panjang_judul", "jumlah_tag", "panjang_deskripsi", "jam_sampai_trending"]
    banding = f.groupby("populer")[kolom].median().T
    banding.columns = ["Tidak populer" if c == 0 else "Populer" for c in banding.columns]
    st.markdown("**Median karakteristik: video populer vs tidak populer**")
    st.dataframe(banding.round(1), width="stretch")
    korelasi = f[kolom + ["view_count", "lama_trending_hari"]].corr(method="spearman")[["view_count", "lama_trending_hari"]]
    st.markdown("**Korelasi Spearman dengan views dan lama trending**")
    st.dataframe(korelasi.drop(["view_count", "lama_trending_hari"]).round(3), width="stretch")

# ------------------------------------------------------------------ 4. lama trending
with tab[3]:
    st.subheader("P4 · Seberapa cepat video masuk trending dan berapa lama bertahan?")
    c1, c2 = st.columns(2)
    jst = f["jam_sampai_trending"].clip(upper=24 * 14)
    fig = px.histogram(jst, nbins=56, labels={"value": "Jam sejak upload sampai masuk trending (dipotong 14 hari)"},
                       title="Jeda upload → trending")
    fig.update_traces(marker_color=BIRU)
    fig.update_layout(showlegend=False, yaxis_title="Jumlah video")
    c1.plotly_chart(fig, width="stretch")
    lama = f["lama_trending_hari"].value_counts().sort_index().reset_index()
    lama.columns = ["lama_trending_hari", "jumlah_video"]
    fig = px.bar(lama, x="lama_trending_hari", y="jumlah_video",
                 labels={"lama_trending_hari": "Lama di trending (hari)", "jumlah_video": "Jumlah video"},
                 title="Berapa hari video bertahan di trending")
    fig.update_traces(marker_color=BIRU)
    c2.plotly_chart(fig, width="stretch")
    m = st.columns(4)
    m[0].metric("Median jeda upload → trending", f"{angka(f['jam_sampai_trending'].median(), 1)} jam")
    m[1].metric("Masuk trending < 24 jam", f"{angka((f['jam_sampai_trending'] < 24).mean() * 100, 1)}%")
    m[2].metric("Hanya 1 hari di trending", f"{angka((f['lama_trending_hari'] == 1).mean() * 100, 1)}%")
    m[3].metric("Terlama di trending", f"{int(f['lama_trending_hari'].max())} hari")
    st.markdown("**Video paling lama bertahan di trending**")
    st.dataframe(f.nlargest(10, "lama_trending_hari")[["title", "channel_title", "category_name", "lama_trending_hari",
                                                      "rank_terbaik", "view_count"]], hide_index=True, width="stretch")

# ------------------------------------------------------------------ 5. model
with tab[4]:
    st.subheader("P5 · Bisakah popularitas diprediksi, dan faktor apa yang paling menentukan?")
    ev = baca("model_evaluasi.csv")
    imp = baca("model_feature_importance.csv")
    if ev is None or imp is None:
        st.info("Jalankan `python analisis/modeling.py` untuk menampilkan hasil model.")
    else:
        batas = fitur.loc[fitur["populer"] == 1, "view_count"].min()
        st.caption(f"Label populer = views ≥ persentil 75 (≥ {angka(batas)} views). Fitur views/like/komentar tidak dipakai "
                   "agar tidak terjadi kebocoran label. Data dibagi 80% latih / 20% uji.")
        tampil = ev.set_index("model")[["akurasi", "precision_populer", "recall_populer", "f1_populer", "auc_roc"]]
        st.dataframe((tampil * 100).round(1).rename(columns=lambda c: c.replace("_", " ") + " (%)"), width="stretch")
        c1, c2 = st.columns([3, 2])
        top = imp.head(15)
        fig = px.bar(top, x="importance", y="fitur", orientation="h", labels={"importance": "Feature importance", "fitur": ""},
                     title="15 fitur terpenting (Random Forest)")
        fig.update_traces(marker_color=MERAH)
        fig.update_yaxes(autorange="reversed")
        c1.plotly_chart(fig, width="stretch")
        rf = ev[ev["model"] == "Random Forest"].iloc[0]
        cm = pd.DataFrame([[rf["TN"], rf["FP"]], [rf["FN"], rf["TP"]]],
                          index=["Aktual: tidak populer", "Aktual: populer"],
                          columns=["Prediksi: tidak populer", "Prediksi: populer"])
        fig = px.imshow(cm, text_auto=True, color_continuous_scale="Blues", title="Confusion matrix Random Forest")
        fig.update_layout(coloraxis_showscale=False)
        c2.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ 6. pembanding 2022
with tab[5]:
    st.subheader("Pembanding: trending Indonesia 2022 (dataset pendukung) vs 2026 (data kami)")
    ring = baca("banding_ringkasan.csv")
    if ring is None:
        st.info("Jalankan `python analisis/perbandingan_2022.py` untuk menampilkan perbandingan.")
    else:
        st.caption("2022: 1 Jan–13 Sep 2022, sumber github.com/tmtsmrsl/TrendingYoutubeVideos. Filter di sidebar tidak berlaku di tab ini.")
        st.dataframe(ring, hide_index=True, width="stretch")
        for nama, judul, x in [("kategori", "Porsi video per kategori (%)", "category_name"),
                               ("durasi", "Porsi video per kelompok durasi (%)", "kelompok_durasi"),
                               ("jam_upload", "Porsi video per jam upload WIB (%)", "jam_upload"),
                               ("hari_upload", "Porsi video per hari upload (%)", "hari_upload")]:
            t = baca(f"banding_{nama}.csv")
            if t is None:
                continue
            if nama == "kategori":
                t = t.head(10)
            panjang = t.melt(id_vars=x, value_vars=["persen_2022", "persen_2026"], var_name="tahun", value_name="persen")
            panjang["tahun"] = panjang["tahun"].str[-4:]
            fig = px.bar(panjang, x=x, y="persen", color="tahun", barmode="group", title=judul,
                         color_discrete_map={"2022": ABU, "2026": BIRU}, labels={x: "", "persen": "%"})
            st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ 7. tren 2022-2026
PERIODE = ["2022 (Jul–Des)", "2023", "2024", "2025 (Jan–Jun)", "2026 (Okt–Nov)"]
WARNA_PERIODE = {"2022 (Jul–Des)": "#c9d1da", "2023": "#9aa5b1", "2024": "#6b7785",
                 "2025 (Jan–Jun)": "#3d4652", "2026 (Okt–Nov)": BIRU}

with tab[6]:
    st.subheader("Tren trending Indonesia Juli 2022 – Juni 2025 (Univ. Illinois) dibanding data kami 2026")
    ring = baca("tren_ringkasan.csv")
    if ring is None:
        st.info("Jalankan `python analisis/tren_2022_2025.py` untuk menampilkan tren.")
    else:
        st.caption("Sumber 2022–2025: Global YouTube Trending Dataset, University of Illinois "
                   "(doi.org/10.13012/B2IDB-9307654_V1), baris Indonesia saja: 867.712 snapshot, 18.076 video, "
                   "4 kali sehari. Dataset ini tidak punya kolom like dan durasi. Filter di sidebar tidak berlaku di tab ini.")
        st.info(
            "**Inti temuan.** Selama tiga tahun (Jul 2022 – Jun 2025) daftar trending Indonesia **stabil**: "
            "±14–21 video baru per hari, video bertahan rata-rata 11–15 hari, dan kategorinya campuran "
            "(Hiburan, Olahraga, Blog, Musik, Game). Perubahannya pelan: Hiburan dan Musik turun, sedangkan "
            "Game, Olahraga, dan Blog naik. Data kami (Okt–Nov 2026) **putus total** dari pola itu: "
            "146 video baru per hari, 1,3 hari di trending, Game 78%. Putusnya terjadi setelah Juni 2025, "
            "bertepatan dengan YouTube **menghapus halaman Trending pada 21 Juli 2025** dan menggantinya dengan "
            "YouTube Charts per kategori. Artinya daftar `chart=mostPopular` yang kami ambil di 2026 sudah "
            "berbeda sifatnya: bukan lagi daftar Trending, melainkan daftar video yang paling ramai ditonton "
            "saat itu (didominasi live game)."
        )
        nama_metrik = {
            "jumlah_hari": "Jumlah hari data", "video_unik": "Video unik", "video_baru_per_hari": "Video baru per hari",
            "median_views": "Median views", "median_komentar": "Median komentar",
            "median_komentar_per_1000_view": "Komentar per 1.000 views (median)",
            "rata_lama_trending_hari": "Rata-rata lama trending (hari)",
            "median_jam_sampai_trending": "Median jam upload → trending", "median_panjang_judul": "Median panjang judul",
            "median_jumlah_tag": "Median jumlah tag", "persen_audio_indonesia": "% audio bahasa Indonesia",
            "persen_audio_korea": "% audio bahasa Korea", "persen_game": "% kategori Game",
        }
        r = ring.set_index("metrik")
        tampil = r.copy()
        tampil.index = [nama_metrik.get(i, i) for i in tampil.index]
        st.dataframe(tampil, width="stretch")
        k = st.columns(4)
        k[0].metric("Game 2022 → 2025 → 2026", f"{angka(r.loc['persen_game', PERIODE[0]], 1)}% → "
                    f"{angka(r.loc['persen_game', PERIODE[3]], 1)}% → {angka(r.loc['persen_game', PERIODE[4]], 1)}%")
        k[1].metric("Lama trending 2025 → 2026", f"{angka(r.loc['rata_lama_trending_hari', PERIODE[3]], 1)} → "
                    f"{angka(r.loc['rata_lama_trending_hari', PERIODE[4]], 1)} hari")
        k[2].metric("Video baru/hari 2025 → 2026", f"{angka(r.loc['video_baru_per_hari', PERIODE[3]])} → "
                    f"{angka(r.loc['video_baru_per_hari', PERIODE[4]])}")
        k[3].metric("Audio bahasa Indonesia 2022–2025",
                    f"±{angka(r.loc['persen_audio_indonesia', PERIODE[:4]].astype(float).mean())}%")

        kat = baca("tren_kategori.csv")
        if kat is not None:
            utama = kat.groupby("category_name")["persen"].max().sort_values(ascending=False).head(7).index
            fig = px.line(kat[kat["category_name"].isin(utama)], x="periode", y="persen", color="category_name",
                          markers=True, category_orders={"periode": PERIODE},
                          title="Porsi kategori per periode (% video yang baru masuk trending)",
                          labels={"periode": "", "persen": "%", "category_name": "Kategori"})
            st.plotly_chart(fig, width="stretch")
            st.markdown("Hiburan turun dari 35% (2022) ke 21% (2025) dan Musik dari 21% ke 11%, sementara Olahraga, "
                        "Blog & Orang, dan Game naik pelan. Lonjakan Game ke 78% di 2026 jauh melampaui tren itu.")

        bk = baca("tren_bulanan_kategori.csv")
        bl = baca("tren_bulanan.csv")
        if bk is not None and bl is not None:
            c1, c2 = st.columns(2)
            top5 = bk.groupby("category_name")["jumlah"].sum().sort_values(ascending=False).head(5).index
            fig = px.line(bk[bk["category_name"].isin(top5)], x="bulan", y="persen", color="category_name",
                          title="Porsi kategori per bulan", labels={"bulan": "", "persen": "%", "category_name": "Kategori"})
            fig.update_xaxes(type="category")
            c1.plotly_chart(fig, width="stretch")
            fig = px.bar(bl, x="bulan", y="video_baru", title="Jumlah video yang baru masuk trending per bulan",
                         labels={"bulan": "", "video_baru": "Video baru"})
            fig.update_traces(marker_color=BIRU)
            fig.update_xaxes(type="category")
            c2.plotly_chart(fig, width="stretch")
            st.caption("Sumbu bulan melompat dari 2025-06 ke 2026-10 karena tidak ada data di antaranya. Oktober 2026 "
                       "hanya berisi 9 hari dan November 19 hari, tetapi jumlah video barunya tetap jauh lebih banyak.")

        jam = baca("tren_jam_upload.csv")
        hr = baca("tren_hari_upload.csv")
        if jam is not None and hr is not None:
            c1, c2 = st.columns(2)
            fig = px.line(jam, x="jam_upload", y="persen", color="periode", category_orders={"periode": PERIODE},
                          color_discrete_map=WARNA_PERIODE, title="Jam upload (WIB) per periode",
                          labels={"jam_upload": "Jam upload (WIB)", "persen": "% video", "periode": ""})
            c1.plotly_chart(fig, width="stretch")
            fig = px.bar(hr, x="hari_upload", y="persen", color="periode", barmode="group",
                         category_orders={"periode": PERIODE, "hari_upload": HARI}, color_discrete_map=WARNA_PERIODE,
                         title="Hari upload per periode", labels={"hari_upload": "", "persen": "% video", "periode": ""})
            c2.plotly_chart(fig, width="stretch")
            st.markdown("**Yang tetap sama dari 2022 sampai 2026:** jam upload favorit selalu sore hari "
                        "(±16.00–19.00 WIB) dan hari upload hampir merata. Pola waktu upload adalah temuan "
                        "yang paling konsisten di semua periode.")

        c1, c2 = st.columns(2)
        ch = baca("tren_channel_teratas.csv")
        if ch is not None:
            p = c1.selectbox("Channel teratas pada periode", PERIODE, index=4)
            c1.dataframe(ch[ch["periode"] == p][["peringkat", "channel_title", "video", "median_views"]],
                         hide_index=True, width="stretch")
        tg = baca("tren_tag_teratas.csv")
        if tg is not None:
            p = c2.selectbox("Tag teratas pada periode", PERIODE[:4], index=3)
            c2.dataframe(tg[tg["periode"] == p][["peringkat", "tag", "video"]], hide_index=True, width="stretch")

        with st.expander("Catatan metode dan keterbatasan"):
            st.markdown(
                "- Data Illinois diambil 4 kali sehari (00/06/12/18 UTC), data kami sekali sehari 12.00 WIB. "
                "Lama trending dihitung sebagai jumlah **tanggal berbeda** video terlihat, jadi tetap sebanding.\n"
                "- Views adalah nilai pada snapshot terakhir video. Video 2022–2025 diamati jauh lebih lama, sehingga "
                "views-nya lebih besar; median views antar periode tidak sebanding langsung.\n"
                "- Periode ditentukan dari tanggal pertama video masuk trending. 2022 dan 2025 hanya setengah tahun.\n"
                "- Tidak ada data Juli 2025 – September 2026, jadi titik tepat perubahan tidak bisa dipastikan dari data, "
                "hanya dari waktu pengumuman YouTube.\n"
                "- Baris Indonesia disaring dari arsip 77 GB (semua negara) dengan "
                "`dataset_pendukung/saring_indonesia_illinois.py`, lalu diolah dengan PySpark di "
                "`analisis/tren_2022_2025.py`."
            )

# ------------------------------------------------------------------ 8. kesimpulan
with tab[7]:
    st.subheader("Kesimpulan: jawaban lima pertanyaan penelitian")
    st.markdown("""
| | Pertanyaan | Jawaban singkat |
|---|---|---|
| P1 | Kategori apa yang mendominasi? | **Game (78%)**, kebanyakan siaran live panjang. Views per video tertinggi: Hiburan. Engagement (like/view) tertinggi: Musik. |
| P2 | Kapan waktu upload terbaik? | **Sore, 16.00–19.00 WIB** (puncak 17.00). Hari upload hampir tidak berpengaruh. Pola ini sama sejak 2022. |
| P3 | Apakah durasi, judul, tag berpengaruh? | **Durasi paling berpengaruh**, polanya "U": 1–4 menit dan > 60 menit paling sering populer, 10–20 menit paling jarang. Judul pendek sedikit lebih baik. Tag hampir tidak berpengaruh. |
| P4 | Seberapa cepat masuk dan berapa lama bertahan? | Median **17,5 jam** setelah upload sudah masuk; **75%** hanya bertahan 1 hari. |
| P5 | Bisakah popularitas diprediksi? | **Ya.** Random Forest akurasi **84,4%**, AUC **0,895** (tebakan dasar 75%). Faktor utama: durasi, panjang deskripsi, jam upload, umur saat trending. |
""")
    st.markdown("#### Konteks dari dataset pendukung")
    st.markdown(
        "- **Jan–Sep 2022 (Kaggle/GitHub)** dan **Jul 2022 – Jun 2025 (Univ. Illinois)** menunjukkan daftar trending "
        "yang stabil dan beragam: ±14–23 video baru per hari, bertahan 8–15 hari, Game hanya 11–15%.\n"
        "- **Okt–Nov 2026 (data kami)** sangat berbeda: 146 video baru per hari, bertahan 1,3 hari, Game 78%.\n"
        "- Perubahan ini terjadi setelah YouTube menghapus halaman Trending (21 Juli 2025). Jadi hasil penelitian "
        "kami menggambarkan daftar *mostPopular* era baru dan tidak bisa langsung disamakan dengan penelitian "
        "trending YouTube sebelum pertengahan 2025.\n"
        "- Yang konsisten di semua periode: **jam upload sore** dan **hari upload yang merata**."
    )
    st.markdown("#### Rekomendasi untuk kreator")
    st.markdown(
        "1. Kreator game: siaran live panjang (> 1 jam) yang dimulai sore sampai malam paling sering masuk daftar.\n"
        "2. Kreator non-game: video Musik/Hiburan pendek (1–4 menit) punya peluang populer tertinggi dan bertahan paling lama.\n"
        "3. Hindari durasi tanggung 10–20 menit.\n"
        "4. Judul ringkas (±55 karakter); menambah banyak tag tidak membantu.\n"
        "5. 24 jam pertama menentukan: hampir semua video masuk daftar pada hari pertama."
    )

# ------------------------------------------------------------------ 9. data
with tab[8]:
    st.subheader("Tabel fitur per video")
    cari = st.text_input("Cari judul atau channel")
    d = f
    if cari:
        d = d[d["title"].str.contains(cari, case=False, na=False) | d["channel_title"].str.contains(cari, case=False, na=False)]
    st.dataframe(d.sort_values("view_count", ascending=False), hide_index=True, width="stretch")
    st.download_button("Unduh CSV", d.to_csv(index=False).encode("utf-8-sig"), "fitur_video_filter.csv", "text/csv")
