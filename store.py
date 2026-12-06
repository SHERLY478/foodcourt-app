"""Penyimpanan file: baca/tulis JSON dan CSV, serta menyalin gambar.
File ini tidak berisi logika aplikasi (logikanya ada di models.py)."""
import csv
import json
import os
import shutil
import uuid

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
GAMBAR = os.path.join(DATA, "gambar")
F_KIOS = os.path.join(DATA, "kios.json")
F_PESANAN = os.path.join(DATA, "pesanan.csv")


def siapkan_folder():
    os.makedirs(GAMBAR, exist_ok=True)


def baca_json(path):
    """Mengembalikan isi file JSON, atau None kalau file belum ada."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def tulis_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def baca_csv(path):
    """Mengembalikan daftar baris (dictionary), atau [] kalau file belum ada."""
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tulis_csv(path, baris, kolom):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(baris)


def salin_gambar(path_asal, awalan):
    """Menyalin foto ke folder data/gambar dan mengembalikan nama file barunya."""
    os.makedirs(GAMBAR, exist_ok=True)
    ext = os.path.splitext(path_asal)[1].lower()
    nama_file = f"{awalan}_{uuid.uuid4().hex[:8]}{ext}"
    shutil.copy(path_asal, os.path.join(GAMBAR, nama_file))
    return nama_file