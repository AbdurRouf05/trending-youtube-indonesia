"""
Kartu #08: perbandingan data trending Indonesia 2026 (data kita) dengan dataset pendukung 2022.

Dataset pendukung: trending_2022_1.csv dari https://github.com/tmtsmrsl/TrendingYoutubeVideos
(daftar trending YouTube Indonesia 1 Jan – 13 Sep 2022, ±200 video/hari, diambil sekitar 13.00 WIB,
berasal dari dataset Kaggle "Indonesia's Trending YouTube Video Statistics" oleh Syahrul B. Hamdani).
Metodenya sama dengan data kita: YouTube Data API v3, chart=mostPopular, regionCode=ID, sekali sehari.

Input : dataset_pendukung/indonesia_2022/trending_2022_1.csv
        analisis/output/fitur_video.csv            (hasil preprocessing_eda.py, data 2026)
Output: analisis/output/banding_*.csv dan grafik_banding_*.png

Jalankan setelah preprocessing_eda.py:
    python analisis/perbandingan_2022.py
"""

import os
import sys

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(ROOT, "analisis", "output")
INPUT_2022 = os.path.join(ROOT, "dataset_pendukung", "indonesia_2022", "trending_2022_1.csv")
INPUT_2026 = os.path.join(OUTPUT, "fitur_video.csv")
NAMA_HARI = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
# Data 2022 memakai nama kategori bahasa Inggris; samakan dengan nama dari API (hl=id) di data 2026
KATEGORI_ID = {
    "Entertainment": "Hiburan", "Music": "Musik", "People & Blogs": "Blog & Orang", "Gaming": "Game",
    "Sports": "Olahraga", "News & Politics": "Berita & Politik", "Film & Animation": "Film & Animasi",
    "Comedy": "Komedi", "Autos & Vehicles": "Mobil & Otomotif", "Education": "Pendidikan",
    "Science & Technology": "Sains & Teknologi", "Howto & Style": "Cara & Gaya",
    "Pets & Animals": "Hewan & Peliharaan", "Travel & Events": "Perjalanan & Acara",
    "Nonprofits & Activism": "Nonprofit & Aktivisme",
}
URUT_DURASI = ["< 1 menit (Shorts)", "1–4 menit", "4–10 menit", "10–20 menit", "20–60 menit", "> 60 menit"]


def buat_spark():
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    spark = (
        SparkSession.builder.appName("TrendingYouTubeID-Banding2022")
        .master("local[*]")
        .config("spark.sql.session.timeZone", "Asia/Jakarta")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def fitur_2022(spark):
    """Bersihkan data 2022 dan ubah ke satu baris per video dengan nama kolom yang sama seperti 2026."""
    if not os.path.exists(INPUT_2022):
        sys.exit(f"{INPUT_2022} belum ada. Lihat dataset_pendukung/README.md untuk cara mengunduh.")
    df = spark.read.csv([INPUT_2022], header=True, multiLine=True, escape='"', encoding="UTF-8")
    angka = lambda c: F.when(F.trim(F.col(c)) != "", F.col(c).cast("double")).cast("long")

    # Kolom tags berbentuk list Python, mis. "['a', 'b']"; "Not written" berarti tidak ada tag
    isi_tag = F.regexp_replace(F.col("tags"), r"^\[|\]$", "")
    jumlah_tag = F.when(~F.col("tags").startswith("[") | (isi_tag == ""), 0).otherwise(
        F.size(F.split(isi_tag, r"""['"], ['"]""")))

    df = (
        df.select(
            F.col("videoId").alias("video_id"),
            F.col("videoTitle").alias("title"),
            F.col("channelTitle").alias("channel_title"),
            F.coalesce(F.element_at(F.create_map(*[F.lit(x) for kv in KATEGORI_ID.items() for x in kv]),
                                    F.col("categoryTitle")), F.col("categoryTitle")).alias("category_name"),
            F.to_timestamp("publishedAt").alias("publish_ts"),
            F.to_timestamp("trendingAt").alias("trending_ts"),
            angka("durationSec").alias("durasi_detik"),
            angka("viewCount").alias("view_count"),
            angka("likeCount").alias("like_count"),
            angka("commentCount").alias("comment_count"),
            jumlah_tag.alias("jumlah_tag"),
            (F.col("definition") == "hd").cast("int").alias("is_hd"),
            (F.col("caption") == "True").cast("int").alias("ada_caption"),
        )
        .withColumn("trending_date", F.to_date("trending_ts"))
        .filter(F.col("video_id").isNotNull() & F.col("view_count").isNotNull())
        .dropDuplicates(["video_id", "trending_date"])
    )
    n_snapshot = df.count()
    n_hari = df.select("trending_date").distinct().count()

    w = Window.partitionBy("video_id").orderBy(F.col("trending_date").desc())
    akhir = df.withColumn("_n", F.row_number().over(w)).filter("_n = 1").drop("_n")
    agregat = df.groupBy("video_id").agg(
        F.countDistinct("trending_date").alias("lama_trending_hari"),
        F.min("trending_ts").alias("pertama_terlihat_ts"),
    )
    v = akhir.join(agregat, "video_id")
    views = F.col("view_count")
    fitur = v.select(
        "video_id", "title", "channel_title", "category_name", "durasi_detik", "jumlah_tag",
        "is_hd", "ada_caption", "lama_trending_hari", "view_count", "like_count", "comment_count",
        F.hour("publish_ts").alias("jam_upload"),
        F.element_at(F.array(*[F.lit(h) for h in NAMA_HARI]), F.dayofweek("publish_ts")).alias("hari_upload"),
        F.length("title").alias("panjang_judul"),
        F.round((F.col("pertama_terlihat_ts").cast("long") - F.col("publish_ts").cast("long")) / 3600, 1)
        .alias("jam_sampai_trending"),
        F.when(views > 0, F.col("like_count") / views).alias("rasio_like_view"),
    )
    return fitur, n_snapshot, n_hari


def fitur_2026(spark):
    if not os.path.exists(INPUT_2026):
        sys.exit(f"{INPUT_2026} belum ada. Jalankan dulu: python analisis/preprocessing_eda.py")
    df = spark.read.csv([INPUT_2026], header=True, inferSchema=True, multiLine=True, escape='"')
    return df.toDF(*[c.lstrip("﻿") for c in df.columns])


def kelompok_durasi(col):
    return (
        F.when(col <= 60, URUT_DURASI[0]).when(col < 240, URUT_DURASI[1])
        .when(col < 600, URUT_DURASI[2]).when(col < 1200, URUT_DURASI[3])
        .when(col < 3600, URUT_DURASI[4]).otherwise(URUT_DURASI[5])
    )


def distribusi(df, kolom, tahun):
    """Persentase video per nilai kolom + median views, untuk satu tahun."""
    total = df.count()
    return df.groupBy(kolom).agg(
        F.count("*").alias(f"jumlah_{tahun}"),
        F.round(F.count("*") * 100 / total, 1).alias(f"persen_{tahun}"),
        F.percentile_approx("view_count", 0.5).alias(f"median_views_{tahun}"),
    )


def ringkasan(f, n_snapshot, n_hari):
    med = lambda c: F.percentile_approx(c, 0.5)
    r = f.agg(
        F.count("*").alias("video_unik"),
        med("view_count").alias("median_views"),
        med("like_count").alias("median_like"),
        F.round(med("rasio_like_view") * 100, 2).alias("median_like_per_view_persen"),
        F.round(med("durasi_detik") / 60, 1).alias("median_durasi_menit"),
        F.round(F.avg((F.col("durasi_detik") <= 60).cast("int")) * 100, 1).alias("persen_shorts_60_detik"),
        med("panjang_judul").alias("median_panjang_judul"),
        med("jumlah_tag").alias("median_jumlah_tag"),
        F.round(F.avg("lama_trending_hari"), 2).alias("rata_lama_trending_hari"),
        F.round(med("jam_sampai_trending"), 1).alias("median_jam_sampai_trending"),
        F.round(F.avg("is_hd") * 100, 1).alias("persen_hd"),
        F.round(F.avg("ada_caption") * 100, 1).alias("persen_ada_caption"),
    ).first().asDict()
    return {"jumlah_hari": n_hari, "baris_snapshot": n_snapshot,
            "video_baru_per_hari": round(r["video_unik"] / n_hari, 1), **r}


def grafik(kat, jam, dur):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError:
        return

    def batang(nama, label, a, b, judul, ylabel, horizontal=False):
        x = np.arange(len(label))
        fig, ax = plt.subplots(figsize=(10, 5.5))
        w = 0.4
        if horizontal:
            ax.barh(x - w / 2, a, w, label="2022", color="#9aa5b1")
            ax.barh(x + w / 2, b, w, label="2026", color="#3b6fb6")
            ax.set_yticks(x, label)
            ax.invert_yaxis()
            ax.set_xlabel(ylabel)
        else:
            ax.bar(x - w / 2, a, w, label="2022", color="#9aa5b1")
            ax.bar(x + w / 2, b, w, label="2026", color="#3b6fb6")
            ax.set_xticks(x, label)
            ax.set_ylabel(ylabel)
        ax.set_title(judul)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(OUTPUT, f"grafik_banding_{nama}.png"), dpi=120)
        plt.close(fig)

    k = kat.head(10)
    batang("kategori", k["category_name"], k["persen_2022"], k["persen_2026"],
           "Porsi video trending per kategori: 2022 vs 2026", "% video", horizontal=True)
    batang("jam_upload", jam["jam_upload"].astype(int).astype(str), jam["persen_2022"], jam["persen_2026"],
           "Jam upload video trending (WIB): 2022 vs 2026", "% video")
    batang("durasi", dur["kelompok_durasi"], dur["persen_2022"], dur["persen_2026"],
           "Durasi video trending: 2022 vs 2026", "% video")


def main():
    os.makedirs(OUTPUT, exist_ok=True)
    spark = buat_spark()
    f22, snap22, hari22 = fitur_2022(spark)
    f22 = f22.cache()
    f26 = fitur_2026(spark).cache()

    d26 = spark.read.csv([os.path.join(OUTPUT, "data_gabungan.csv")], header=True, multiLine=True, escape='"')
    snap26 = d26.count()
    hari26 = d26.select(d26.columns[0]).distinct().count()

    r22, r26 = ringkasan(f22, snap22, hari22), ringkasan(f26, snap26, hari26)
    import pandas as pd
    ring = pd.DataFrame({"metrik": list(r22), "2022": list(r22.values()), "2026": [r26[k] for k in r22]})
    print("\n=== Ringkasan 2022 vs 2026 ===")
    print(ring.to_string(index=False))
    ring.to_csv(os.path.join(OUTPUT, "banding_ringkasan.csv"), index=False, encoding="utf-8-sig")

    def gabung(kolom, f_tambahan=None):
        a, b = f22, f26
        if f_tambahan:
            a, b = f_tambahan(a), f_tambahan(b)
        t = distribusi(a, kolom, 2022).join(distribusi(b, kolom, 2026), kolom, "full").fillna(0)
        return t.toPandas()

    kat = gabung("category_name")
    kat["selisih_persen"] = (kat["persen_2026"] - kat["persen_2022"]).round(1)
    kat = kat.sort_values("persen_2026", ascending=False)
    jam = gabung("jam_upload").sort_values("jam_upload")
    hari = gabung("hari_upload")
    hari["_u"] = hari["hari_upload"].map({h: i for i, h in enumerate(NAMA_HARI[1:] + NAMA_HARI[:1])})
    hari = hari.sort_values("_u").drop(columns="_u")
    dur = gabung("kelompok_durasi",
                 lambda d: d.withColumn("kelompok_durasi", kelompok_durasi(F.col("durasi_detik"))))
    dur["_u"] = dur["kelompok_durasi"].map({k: i for i, k in enumerate(URUT_DURASI)})
    dur = dur.sort_values("_u").drop(columns="_u")

    for nama, t in [("kategori", kat), ("jam_upload", jam), ("hari_upload", hari), ("durasi", dur)]:
        print(f"\n=== {nama} ===")
        print(t.to_string(index=False))
        t.to_csv(os.path.join(OUTPUT, f"banding_{nama}.csv"), index=False, encoding="utf-8-sig")

    # Channel yang trending di kedua periode
    ch = (f22.groupBy("channel_title").agg(F.count("*").alias("video_2022"))
          .join(f26.groupBy("channel_title").agg(F.count("*").alias("video_2026")), "channel_title")
          .orderBy(F.desc(F.col("video_2022") + F.col("video_2026"))).toPandas())
    print(f"\nChannel yang trending di 2022 dan 2026: {len(ch)}")
    print(ch.head(15).to_string(index=False))
    ch.to_csv(os.path.join(OUTPUT, "banding_channel_bertahan.csv"), index=False, encoding="utf-8-sig")

    grafik(kat, jam, dur)
    spark.stop()


if __name__ == "__main__":
    main()
