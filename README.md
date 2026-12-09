# FoodEsa

Aplikasi pemesanan makanan kantin Unesa berukuran layar HP (390 x 720),
dibuat dengan Python dan CustomTkinter, bertema warna Cherry Cola.
Tugas Proyek Pemrograman Dasar 2026.

Peran: pembeli (mahasiswa, dosen, tamu), penjual (kios K01-K10), dan admin.
Pembayaran memakai QRIS simulasi.

## Menjalankan

```
pip install -r requirements.txt
python main.py
```

Folder data dan gambar dibuat otomatis saat pertama dijalankan.

## Akun awal

| Peran   | ID        | Kata sandi        |
|---------|-----------|-------------------|
| Penjual | K01 - K10 | kios01 - kios10   |
| Admin   | ADMIN     | admin123          |

Pembeli mendaftar sendiri: mahasiswa memakai NIM 11 angka, dosen memakai
NIDN atau NIP 10 atau 18 angka. Kata sandi pembeli tepat 6 karakter.

## Struktur

```
main.py          jendela utama dan perpindahan halaman
widgets.py       komponen tampilan bersama
core/            config, models, storage, security, gambar
pages/           auth, pembeli, penjual, admin
tests/           test_logika.py
```

## Uji logika

```
python tests/test_logika.py
```
