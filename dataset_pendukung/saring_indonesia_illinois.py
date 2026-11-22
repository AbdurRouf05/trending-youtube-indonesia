"""
Ambil baris Indonesia (region_code = ID) dari Global YouTube Trending Dataset (Univ. Illinois, 2022–2025).

1. Unduh arsip .tar.bz2 lewat browser dari https://doi.org/10.13012/B2IDB-9307654_V1 ke C:\\ (±26 GB).
2. python -I dataset_pendukung/saring_indonesia_illinois.py "C:\\path\\arsip.tar.bz2" [--hapus]

Arsip dibaca secara streaming (tidak diekstrak ke disk). Setiap CSV di dalamnya yang punya kolom region_code
disaring ke dataset_pendukung/illinois_ID/<nama>.csv. Opsi --hapus menghapus arsip setelah selesai.
"""

import csv
import io
import os
import sys
import tarfile
import time
from collections import Counter

csv.field_size_limit(2**31 - 1)
HASIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "illinois_ID")


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arsip = sys.argv[1]
    os.makedirs(HASIL, exist_ok=True)
    with tarfile.open(arsip, mode="r|bz2") as tar:
        for anggota in tar:
            if not (anggota.isfile() and anggota.name.lower().endswith(".csv")):
                continue
            # mode stream tidak mendukung seek, jadi baca per baris byte lalu decode
            f = (b.decode("utf-8", "replace") for b in tar.extractfile(anggota))
            baca = csv.reader(f)
            header = next(baca, [])
            nama = os.path.basename(anggota.name)
            if "region_code" not in header:
                print(f"lewati {nama} (tanpa region_code)")
                continue
            i = header.index("region_code")
            n = total = 0
            region = Counter()
            mulai = time.time()
            sementara = os.path.join(HASIL, nama + ".tmp")
            with open(sementara, "w", encoding="utf-8", newline="") as out:
                tulis = csv.writer(out)
                tulis.writerow(header)
                for baris in baca:
                    total += 1
                    kode = baris[i] if len(baris) > i else ""
                    region[kode] += 1
                    if kode == "ID":
                        tulis.writerow(baris)
                        n += 1
                    if total % 2_000_000 == 0:
                        tgl = baris[0] if baris else ""
                        print(f"  {total:,} baris dibaca, {n:,} Indonesia, tanggal {tgl}, {time.time() - mulai:.0f} dtk")
            os.replace(sementara, os.path.join(HASIL, nama))
            print(f"{nama}: {n:,} baris Indonesia dari {total:,} ({time.time() - mulai:.0f} dtk)")
            print("  region:", dict(region.most_common(15)))
    if "--hapus" in sys.argv:
        os.remove(arsip)
        print(f"Arsip dihapus: {arsip}")


if __name__ == "__main__":
    main()
