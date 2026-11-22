"""
Kartu #08 (lanjutan): tren trending YouTube Indonesia Juli 2022 – Juni 2025 dari Global YouTube Trending
Dataset (Univ. Illinois, DOI 10.13012/B2IDB-9307654_V1), dibandingkan dengan data kita (Okt–Nov 2026).

Dataset Illinois direkam 4 kali sehari (00, 06, 12, 18 UTC) untuk banyak negara. Baris Indonesia sudah
disaring oleh dataset_pendukung/saring_indonesia_illinois.py. Dataset ini tidak punya kolom like dan durasi,
jadi yang dibandingkan: kategori, jam/hari upload, views, komentar, lama trending, judul, tag, bahasa.

Input : dataset_pendukung/illinois_ID/most_popular.csv  (wajib)
        dataset_pendukung/illinois_ID/tag.csv           (opsional, untuk jumlah tag & tag teratas)
        analisis/output/fitur_video.csv                 (hasil preprocessing_eda.py, data 2026)
Output: analisis/output/tren_*.csv dan grafik_tren_*.png

    python analisis/tren_2022_2025.py
"""

import os
import sys

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(ROOT, "analisis", "output")
FOLDER_IL = os.path.join(ROOT, "dataset_pendukung", "illinois_ID")
INPUT_IL = os.path.join(FOLDER_IL, "most_popular.csv")
INPUT_TAG = os.path.join(FOLDER_IL, "tag.csv")
INPUT_2026 = os.path.join(OUTPUT, "fitur_video.csv")

NAMA_HARI = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
URUT_HARI = NAMA_HARI[1:] + NAMA_HARI[:1]
# category_id YouTube -> nama kategori versi API hl=id (sama dengan data 2026)
KATEGORI = {
    "1": "Film & Animasi", "2": "Mobil & Otomotif", "10": "Musik", "15": "Hewan & Peliharaan",
    "17": "Olahraga", "19": "Perjalanan & Acara", "20": "Game", "22": "Blog & Orang", "23": "Komedi",
    "24": "Hiburan", "25": "Berita & Politik", "26": "Cara & Gaya", "27": "Pendidikan",
    "28": "Sains & Teknologi", "29": "Nonprofit & Aktivisme",
}
PERIODE = ["2022 (Jul–Des)", "2023", "2024", "2025 (Jan–Jun)", "2026 (Okt–Nov)"]


def buat_spark():
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    spark = (
        SparkSession.builder.appName("TrendingYouTubeID-Tren2022-2025")
        .master("local[*]")
        .config("spark.driver.memory", "4g")
        .config("spark.sql.session.timeZone", "Asia/Jakarta")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def utc(col):
    """String 'yyyy-MM-dd HH:mm:ss[.SSS]' dalam UTC -> timestamp (ditampilkan dalam WIB)."""
    return F.to_timestamp(F.concat(F.substring(col, 1, 19), F.lit("Z")), "yyyy-MM-dd HH:mm:ssX")


def baca_illinois(spark):
    if not os.path.exists(INPUT_IL):
        sys.exit(f"{INPUT_IL} belum ada. Lihat dataset_pendukung/README.md.")
    df = spark.read.csv([INPUT_IL], header=True, multiLine=True, escape='"', encoding="UTF-8")
    peta = F.create_map(*[F.lit(x) for kv in KATEGORI.items() for x in kv])
    return (
        df.select(
            F.col("collection_date").alias("collection_date"),
            F.col("rank").cast("int").alias("rank"),
            "video_id", "title", "channel_title",
            F.coalesce(F.element_at(peta, F.col("category_id")), F.lit("Lainnya")).alias("category_name"),
            utc(F.col("collection_date")).alias("snapshot_ts"),
            utc(F.col("published_at")).alias("publish_ts"),
            F.substring(F.coalesce(F.col("default_audio_language"), F.lit("")), 1, 2).alias("bahasa_audio"),
            F.col("view_count").cast("long").alias("view_count"),
            F.col("comment_count").cast("long").alias("comment_count"),
        )
        .filter(F.col("video_id").isNotNull() & F.col("snapshot_ts").isNotNull())
        .withColumn("tanggal", F.to_date("snapshot_ts"))
    )


def jumlah_tag(spark, raw):
    """Gabungkan tabel tag (collection_date, rank) ke video_id. None kalau tag.csv belum ada."""
    if not os.path.exists(INPUT_TAG):
        print("tag.csv belum ada, analisis tag dilewati.")
        return None, None
    tag = spark.read.csv([INPUT_TAG], header=True, escape='"', encoding="UTF-8").select(
        "collection_date", F.col("rank").cast("int").alias("rank"), F.lower(F.trim("tag")).alias("tag"))
    kunci = raw.select("collection_date", "rank", "video_id").distinct()
    vt = tag.join(kunci, ["collection_date", "rank"]).select("video_id", "tag").distinct().cache()
    per_video = vt.groupBy("video_id").agg(F.count("*").alias("jumlah_tag"))
    return per_video, vt


def fitur_illinois(raw, tag_per_video):
    w = Window.partitionBy("video_id").orderBy(F.col("snapshot_ts").desc())
    akhir = raw.withColumn("_n", F.row_number().over(w)).filter("_n = 1").drop("_n")
    agregat = raw.groupBy("video_id").agg(
        F.countDistinct("tanggal").alias("lama_trending_hari"),
        F.min("snapshot_ts").alias("pertama_ts"),
        F.min("rank").alias("rank_terbaik"),
    )
    v = akhir.join(agregat, "video_id")
    th = F.year("pertama_ts")
    f = v.select(
        "video_id", "title", "channel_title", "category_name", "bahasa_audio",
        "view_count", "comment_count", "lama_trending_hari", "rank_terbaik",
        F.date_format("pertama_ts", "yyyy-MM").alias("bulan"),
        F.when(th <= 2022, PERIODE[0]).when(th == 2023, PERIODE[1]).when(th == 2024, PERIODE[2])
        .otherwise(PERIODE[3]).alias("periode"),
        F.hour("publish_ts").alias("jam_upload"),
        F.element_at(F.array(*[F.lit(h) for h in NAMA_HARI]), F.dayofweek("publish_ts")).alias("hari_upload"),
        F.length("title").alias("panjang_judul"),
        F.round((F.col("pertama_ts").cast("long") - F.col("publish_ts").cast("long")) / 3600, 1)
        .alias("jam_sampai_trending"),
    )
    if tag_per_video is not None:
        f = f.join(tag_per_video, "video_id", "left").fillna(0, ["jumlah_tag"])
    else:
        f = f.withColumn("jumlah_tag", F.lit(None).cast("long"))
    return f


def fitur_2026(spark):
    if not os.path.exists(INPUT_2026):
        sys.exit(f"{INPUT_2026} belum ada. Jalankan dulu: python analisis/preprocessing_eda.py")
    df = spark.read.csv([INPUT_2026], header=True, inferSchema=True, multiLine=True, escape='"')
    df = df.toDF(*[c.lstrip("﻿") for c in df.columns])
    return df.select(
        "video_id", "title", "channel_title", "category_name",
        F.lit(None).cast("string").alias("bahasa_audio"),
        F.col("view_count").cast("long"), F.col("comment_count").cast("long"),
        F.col("lama_trending_hari").cast("long"), F.col("rank_terbaik").cast("int"),
        F.date_format(F.to_date("tanggal_pertama_trending"), "yyyy-MM").alias("bulan"),
        F.lit(PERIODE[4]).alias("periode"),
        F.col("jam_upload").cast("int"), "hari_upload",
        F.col("panjang_judul").cast("int"), F.col("jam_sampai_trending").cast("double"),
        F.col("jumlah_tag").cast("long"),
    )


def main():
    import pandas as pd

    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUTPUT, exist_ok=True)
    spark = buat_spark()
    raw = baca_illinois(spark).cache()
    n_snapshot = raw.count()
    hari_per_periode = (raw.select("tanggal").distinct()
                        .withColumn("th", F.year("tanggal")).groupBy("th").count().toPandas())
    hari = {PERIODE[0]: 0, PERIODE[1]: 0, PERIODE[2]: 0, PERIODE[3]: 0}
    for _, r in hari_per_periode.iterrows():
        hari[PERIODE[min(max(int(r["th"]) - 2022, 0), 3)]] += int(r["count"])
    hari[PERIODE[4]] = 28
    print(f"Illinois Indonesia: {n_snapshot:,} baris snapshot")

    tag_per_video, video_tag = jumlah_tag(spark, raw)
    f = fitur_illinois(raw, tag_per_video).unionByName(fitur_2026(spark)).cache()
    f = f.withColumn("rasio_komentar_view",
                     F.when(F.col("view_count") > 0, F.col("comment_count") / F.col("view_count")))

    # ---- ringkasan per periode ----
    med = lambda c: F.percentile_approx(c, 0.5)
    ring = f.groupBy("periode").agg(
        F.count("*").alias("video_unik"),
        med("view_count").alias("median_views"),
        med("comment_count").alias("median_komentar"),
        F.round(med("rasio_komentar_view") * 1000, 2).alias("median_komentar_per_1000_view"),
        F.round(F.avg("lama_trending_hari"), 2).alias("rata_lama_trending_hari"),
        F.round(med("jam_sampai_trending"), 1).alias("median_jam_sampai_trending"),
        med("panjang_judul").alias("median_panjang_judul"),
        med("jumlah_tag").alias("median_jumlah_tag"),
        F.round(F.avg((F.col("bahasa_audio") == "id").cast("int")) * 100, 1).alias("persen_audio_indonesia"),
        F.round(F.avg((F.col("bahasa_audio") == "ko").cast("int")) * 100, 1).alias("persen_audio_korea"),
        F.round(F.avg((F.col("category_name") == "Game").cast("int")) * 100, 1).alias("persen_game"),
    ).toPandas().set_index("periode").reindex(PERIODE)
    ring.insert(0, "jumlah_hari", [hari[p] for p in PERIODE])
    ring.insert(2, "video_baru_per_hari", (ring["video_unik"] / ring["jumlah_hari"]).round(1))
    ring.loc[PERIODE[4], ["persen_audio_indonesia", "persen_audio_korea"]] = None
    ring = ring.T.reset_index().rename(columns={"index": "metrik"})
    print("\n=== Ringkasan per periode ===")
    print(ring.to_string(index=False))
    ring.to_csv(os.path.join(OUTPUT, "tren_ringkasan.csv"), index=False, encoding="utf-8-sig")

    # ---- distribusi per periode (format panjang) ----
    def distribusi(kolom):
        total = Window.partitionBy("periode")
        t = (f.groupBy("periode", kolom).agg(F.count("*").alias("jumlah"),
                                              med("view_count").alias("median_views"))
             .withColumn("persen", F.round(F.col("jumlah") * 100 / F.sum("jumlah").over(total), 1))
             .toPandas())
        t["_p"] = t["periode"].map({p: i for i, p in enumerate(PERIODE)})
        return t

    kat = distribusi("category_name").sort_values(["_p", "persen"], ascending=[True, False]).drop(columns="_p")
    jam = distribusi("jam_upload").sort_values(["_p", "jam_upload"]).drop(columns="_p")
    hr = distribusi("hari_upload")
    hr["_h"] = hr["hari_upload"].map({h: i for i, h in enumerate(URUT_HARI)})
    hr = hr.sort_values(["_p", "_h"]).drop(columns=["_p", "_h"])
    for nama, t in [("kategori", kat), ("jam_upload", jam), ("hari_upload", hr)]:
        t.to_csv(os.path.join(OUTPUT, f"tren_{nama}.csv"), index=False, encoding="utf-8-sig")
    lebar = kat.pivot_table(index="category_name", columns="periode", values="persen").reindex(columns=PERIODE)
    print("\n=== % video per kategori ===")
    print(lebar.fillna(0).sort_values(PERIODE[-1], ascending=False).to_string())

    # ---- bulanan ----
    tw = Window.partitionBy("bulan")
    bk = (f.groupBy("bulan", "category_name").agg(F.count("*").alias("jumlah"))
          .withColumn("persen", F.round(F.col("jumlah") * 100 / F.sum("jumlah").over(tw), 1))
          .orderBy("bulan", F.desc("jumlah")).toPandas())
    bk.to_csv(os.path.join(OUTPUT, "tren_bulanan_kategori.csv"), index=False, encoding="utf-8-sig")
    bl = (f.groupBy("bulan").agg(F.count("*").alias("video_baru"), med("view_count").alias("median_views"),
                                 F.round(F.avg("lama_trending_hari"), 2).alias("rata_lama_trending_hari"))
          .orderBy("bulan").toPandas())
    bl.to_csv(os.path.join(OUTPUT, "tren_bulanan.csv"), index=False, encoding="utf-8-sig")

    # ---- channel & tag teratas per periode ----
    rk = Window.partitionBy("periode").orderBy(F.desc("video"), F.desc("median_views"))
    ch = (f.groupBy("periode", "channel_title").agg(F.count("*").alias("video"),
                                                    med("view_count").alias("median_views"))
          .withColumn("peringkat", F.row_number().over(rk)).filter("peringkat <= 10").toPandas())
    ch["_p"] = ch["periode"].map({p: i for i, p in enumerate(PERIODE)})
    ch = ch.sort_values(["_p", "peringkat"]).drop(columns="_p")
    ch.to_csv(os.path.join(OUTPUT, "tren_channel_teratas.csv"), index=False, encoding="utf-8-sig")

    if video_tag is not None:
        pv = f.select("video_id", "periode").filter(F.col("periode") != PERIODE[4])
        rt = Window.partitionBy("periode").orderBy(F.desc("video"))
        tg = (video_tag.join(pv, "video_id").groupBy("periode", "tag").agg(F.count("*").alias("video"))
              .withColumn("peringkat", F.row_number().over(rt)).filter("peringkat <= 20").toPandas())
        tg["_p"] = tg["periode"].map({p: i for i, p in enumerate(PERIODE)})
        tg = tg.sort_values(["_p", "peringkat"]).drop(columns="_p")
        tg.to_csv(os.path.join(OUTPUT, "tren_tag_teratas.csv"), index=False, encoding="utf-8-sig")
        print("\n=== 10 tag teratas per periode ===")
        for p, g in tg.groupby("periode", sort=False):
            print(p, ":", ", ".join(g["tag"].head(10)))

    print("\n=== Channel teratas per periode ===")
    for p, g in ch.groupby("periode", sort=False):
        print(p, ":", ", ".join(f"{a} ({b})" for a, b in zip(g["channel_title"].head(5), g["video"].head(5))))

    grafik(lebar, jam, bk)
    spark.stop()


def grafik(lebar, jam, bk):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    warna = ["#3b6fb6", "#e07b39", "#4c9a5f", "#b8475a", "#8064a2", "#9aa5b1"]
    top = lebar.fillna(0).assign(_m=lambda d: d.max(axis=1)).sort_values("_m", ascending=False).head(6).index

    fig, ax = plt.subplots(figsize=(10, 5.5))
    label = [p.replace(" (", "\n(") for p in PERIODE]
    for k, c in zip(top, warna):
        ax.plot(label, lebar.loc[k].fillna(0).values, marker="o", lw=2.2, color=c, label=k)
    ax.axvspan(3.5, 4.5, color="#3b6fb6", alpha=0.06)
    ax.set_ylabel("% video trending baru")
    ax.set_title("Porsi kategori video trending Indonesia 2022–2026")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(ncol=3, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT, "grafik_tren_kategori.png"), dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    piv = bk.pivot_table(index="bulan", columns="category_name", values="persen").fillna(0)
    bulan = list(piv.index)
    x = range(len(bulan))
    for k, c in zip(top[:5], warna):
        ax.plot(x, piv[k] if k in piv else [0] * len(bulan), lw=1.8, color=c, label=k, marker=".")
    tick = [i for i, b in enumerate(bulan) if b.endswith(("-01", "-07")) or b.startswith("2026")]
    ax.set_xticks(tick, [bulan[i] for i in tick], rotation=45, ha="right")
    if any(b.startswith("2026") for b in bulan):
        i26 = next(i for i, b in enumerate(bulan) if b.startswith("2026"))
        ax.axvline(i26 - 0.5, color="#555", ls="--", lw=1)
        ax.text(i26 - 0.6, ax.get_ylim()[1] * 0.95, "lompat ke data kita\n(Okt–Nov 2026)", ha="right",
                va="top", fontsize=8, color="#555")
    ax.set_ylabel("% video trending baru di bulan itu")
    ax.set_title("Porsi kategori per bulan: Jul 2022 – Jun 2025 (Illinois) dan Okt–Nov 2026 (data kita)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(ncol=5, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT, "grafik_tren_bulanan_kategori.png"), dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    for p, c in zip(PERIODE, ["#c9d1da", "#9aa5b1", "#6b7785", "#3d4652", "#e07b39"]):
        d = jam[jam["periode"] == p].set_index("jam_upload").reindex(range(24))["persen"].fillna(0)
        ax.plot(d.index, d.values, lw=2.4 if p.startswith("2026") else 1.6, color=c, label=p)
    ax.set_xticks(range(24))
    ax.set_xlabel("Jam upload (WIB)")
    ax.set_ylabel("% video")
    ax.set_title("Jam upload video trending Indonesia per periode")
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT, "grafik_tren_jam_upload.png"), dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
