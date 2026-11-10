"""
Tahap #14–#15: training dan evaluasi model klasifikasi popularitas dengan Spark MLlib.

Input : analisis/output/fitur_video.csv   (hasil preprocessing_eda.py)
Output: analisis/output/model_evaluasi.csv
        analisis/output/model_confusion_matrix.csv
        analisis/output/model_feature_importance.csv
        analisis/output/model_koefisien_lr.csv
        analisis/output/grafik_feature_importance.png
        analisis/output/model_rf/ (model Random Forest tersimpan, kalau Spark bisa menulis di mesin ini)

Jalankan setelah preprocessing_eda.py:
    python analisis/modeling.py

Catatan pemilihan fitur:
label `populer` dibuat dari view_count, jadi view_count, like_count, comment_count, dan rasio
turunannya TIDAK dipakai sebagai fitur (kebocoran label). lama_trending_hari dan rank_terbaik juga
tidak dipakai karena baru diketahui setelah video trending. Yang dipakai hanya karakteristik
video yang sudah ada saat video masuk trending.
"""

import os
import sys

from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.feature import OneHotEncoder, StandardScaler, StringIndexer, VectorAssembler
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(ROOT, "analisis", "output")
INPUT = os.path.join(OUTPUT, "fitur_video.csv")
SEED = 42

FITUR_KATEGORI = ["category_name", "hari_upload"]
FITUR_NUMERIK = [
    "jam_upload", "upload_akhir_pekan", "durasi_menit", "panjang_judul", "jumlah_kata_judul",
    "jumlah_tag", "panjang_deskripsi", "is_hd", "ada_caption", "komentar_dimatikan",
    "jam_sampai_trending",
]


def buat_spark():
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    spark = (
        SparkSession.builder.appName("TrendingYouTubeID-Model")
        .master("local[*]")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def baca_fitur(spark):
    if not os.path.exists(INPUT):
        sys.exit(f"{INPUT} belum ada. Jalankan dulu: python analisis/preprocessing_eda.py")
    df = spark.read.csv([INPUT], header=True, inferSchema=True, multiLine=True, escape='"')
    df = df.toDF(*[c.lstrip("﻿") for c in df.columns])
    df = df.select(*FITUR_KATEGORI, *FITUR_NUMERIK, F.col("populer").cast("double").alias("label"))
    for c in FITUR_NUMERIK:
        df = df.withColumn(c, F.col(c).cast("double"))
    df = df.fillna(0, subset=FITUR_NUMERIK).fillna("Tidak diketahui", subset=FITUR_KATEGORI)

    # Kelas tidak seimbang (25% populer): beri bobot supaya model tidak hanya menebak "tidak populer"
    p = df.agg(F.avg("label")).first()[0]
    return df.withColumn("bobot", F.when(F.col("label") == 1, 0.5 / p).otherwise(0.5 / (1 - p)))


def tahap_fitur(skala):
    idx = [StringIndexer(inputCol=c, outputCol=f"{c}_idx", handleInvalid="keep") for c in FITUR_KATEGORI]
    ohe = OneHotEncoder(inputCols=[f"{c}_idx" for c in FITUR_KATEGORI],
                        outputCols=[f"{c}_ohe" for c in FITUR_KATEGORI], dropLast=False)
    rakit = VectorAssembler(inputCols=[f"{c}_ohe" for c in FITUR_KATEGORI] + FITUR_NUMERIK,
                            outputCol="fitur_mentah" if skala else "features")
    tahap = idx + [ohe, rakit]
    if skala:
        tahap.append(StandardScaler(inputCol="fitur_mentah", outputCol="features"))
    return tahap


def evaluasi(nama, pred):
    cm = {(int(r["label"]), int(r["prediction"])): r["count"]
          for r in pred.groupBy("label", "prediction").count().collect()}
    tp, tn = cm.get((1, 1), 0), cm.get((0, 0), 0)
    fp, fn = cm.get((0, 1), 0), cm.get((1, 0), 0)
    total = tp + tn + fp + fn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    auc = BinaryClassificationEvaluator(metricName="areaUnderROC").evaluate(pred)
    return {
        "model": nama, "akurasi": round((tp + tn) / total, 4),
        "precision_populer": round(precision, 4), "recall_populer": round(recall, 4),
        "f1_populer": round(f1, 4), "auc_roc": round(auc, 4),
        "TP": tp, "FP": fp, "TN": tn, "FN": fn,
    }


def nama_fitur(pred):
    """Nama setiap slot di vektor fitur, diambil dari metadata VectorAssembler."""
    attrs = pred.schema["features"].metadata.get("ml_attr", {}).get("attrs", {})
    if not attrs:  # setelah StandardScaler metadata hilang, ambil dari kolom sebelum diskalakan
        attrs = pred.schema["fitur_mentah"].metadata["ml_attr"]["attrs"]
    slot = {}
    for daftar in attrs.values():
        for a in daftar:
            slot[a["idx"]] = a["name"].replace("_ohe_", " = ")
    return [slot[i] for i in range(len(slot))]


def grafik_importance(imp):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    top = imp.head(15)
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top["fitur"], top["importance"], color="#c2477a")
    ax.invert_yaxis()
    ax.set_title("15 fitur terpenting (Random Forest)")
    ax.set_xlabel("Feature importance")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT, "grafik_feature_importance.png"), dpi=120)
    plt.close(fig)


def main():
    import pandas as pd

    spark = buat_spark()
    df = baca_fitur(spark).cache()
    latih, uji = df.randomSplit([0.8, 0.2], seed=SEED)
    n_latih, n_uji = latih.count(), uji.count()
    print(f"\nData latih: {n_latih} video, data uji: {n_uji} video")
    print(f"Proporsi populer: {df.agg(F.avg('label')).first()[0]:.1%} "
          f"(baseline selalu tebak 'tidak populer' = akurasi {1 - uji.agg(F.avg('label')).first()[0]:.1%})")

    auc = BinaryClassificationEvaluator(metricName="areaUnderROC")

    # Random Forest + 3-fold cross validation untuk memilih jumlah pohon dan kedalaman
    rf = RandomForestClassifier(labelCol="label", featuresCol="features", weightCol="bobot", seed=SEED)
    grid_rf = (ParamGridBuilder().addGrid(rf.numTrees, [100, 200])
               .addGrid(rf.maxDepth, [5, 8, 12]).build())
    cv_rf = CrossValidator(estimator=Pipeline(stages=tahap_fitur(False) + [rf]),
                           estimatorParamMaps=grid_rf, evaluator=auc, numFolds=3, seed=SEED)
    model_rf = cv_rf.fit(latih).bestModel
    rf_terbaik = model_rf.stages[-1]
    print(f"RF terbaik: numTrees={rf_terbaik.getNumTrees}, maxDepth={rf_terbaik.getOrDefault('maxDepth')}")

    # Logistic Regression (fitur diskalakan) + CV untuk regularisasi
    lr = LogisticRegression(labelCol="label", featuresCol="features", weightCol="bobot", maxIter=100)
    grid_lr = (ParamGridBuilder().addGrid(lr.regParam, [0.0, 0.01, 0.1])
               .addGrid(lr.elasticNetParam, [0.0, 0.5]).build())
    cv_lr = CrossValidator(estimator=Pipeline(stages=tahap_fitur(True) + [lr]),
                           estimatorParamMaps=grid_lr, evaluator=auc, numFolds=3, seed=SEED)
    model_lr = cv_lr.fit(latih).bestModel

    pred_rf, pred_lr = model_rf.transform(uji), model_lr.transform(uji)
    hasil = pd.DataFrame([evaluasi("Random Forest", pred_rf), evaluasi("Logistic Regression", pred_lr)])
    print("\n=== Evaluasi di data uji ===")
    print(hasil.to_string(index=False))
    hasil.to_csv(os.path.join(OUTPUT, "model_evaluasi.csv"), index=False, encoding="utf-8-sig")
    hasil[["model", "TP", "FP", "TN", "FN"]].to_csv(
        os.path.join(OUTPUT, "model_confusion_matrix.csv"), index=False, encoding="utf-8-sig")

    imp = pd.DataFrame({"fitur": nama_fitur(pred_rf),
                        "importance": rf_terbaik.featureImportances.toArray()})
    imp = imp.sort_values("importance", ascending=False)
    print("\n=== Feature importance (Random Forest, 15 teratas) ===")
    print(imp.head(15).to_string(index=False))
    imp.to_csv(os.path.join(OUTPUT, "model_feature_importance.csv"), index=False, encoding="utf-8-sig")
    grafik_importance(imp)

    koef = pd.DataFrame({"fitur": nama_fitur(pred_lr),
                         "koefisien": model_lr.stages[-1].coefficients.toArray()})
    koef = koef.reindex(koef["koefisien"].abs().sort_values(ascending=False).index)
    koef.to_csv(os.path.join(OUTPUT, "model_koefisien_lr.csv"), index=False, encoding="utf-8-sig")
    print("\n=== Koefisien Logistic Regression (10 terbesar, fitur sudah diskalakan) ===")
    print(koef.head(10).to_string(index=False))

    # Di Windows, Spark butuh winutils (HADOOP_HOME) untuk menulis model; di Linux/VPS langsung bisa
    if os.name == "nt" and not os.environ.get("HADOOP_HOME"):
        print("\n(Model tidak disimpan: HADOOP_HOME belum di-set di Windows. Hasil evaluasi tetap di CSV.)")
    else:
        model_rf.write().overwrite().save(os.path.join(OUTPUT, "model_rf"))
        print("\nModel Random Forest tersimpan di analisis/output/model_rf")
    spark.stop()


if __name__ == "__main__":
    main()
