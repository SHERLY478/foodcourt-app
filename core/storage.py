"""
storage.py - Semua urusan membaca dan menulis file FOODESA.

File yang dipakai (di folder data/):
    kios.json     : akun kios + daftar menu tiap kios
    admin.json    : akun admin
    pembeli.json  : akun pembeli terdaftar
    pesanan.csv   : semua pesanan
Foto menu disalin ke folder gambar/.

Setiap perubahan SELALU membaca file lagi terlebih dahulu, sehingga
beberapa jendela aplikasi di komputer yang sama saling melihat data terbaru.
"""
import csv
import json
import os
import shutil
import uuid
from collections import Counter
from datetime import date
from pathlib import Path

from core import security
from core.config import (ALUR_STATUS, DIBAYAR, DITOLAK, FILE_ADMIN, FILE_KIOS,
                    FILE_PEMBELI, FILE_PESANAN, FOLDER_DATA, FOLDER_GAMBAR,
                    ID_ADMIN, JUMLAH_KIOS, KATEGORI_MENU, KATEGORI_PENGGUNA,
                    MENUNGGU_BAYAR, MENUNGGU_KONFIRMASI, SANDI_AWAL_ADMIN,
                    PANJANG_NAMA_KIOS, PANJANG_SANDI,
                    SANDI_AWAL_PEMBELI, SELESAI,
                    STATUS_TERJUAL)
from core.models import (Admin, ItemKeranjang, Kios, KOLOM_PESANAN, Menu,
                    Pembeli, Pesanan, Tamu)

EKSTENSI_FOTO = (".png", ".jpg", ".jpeg", ".webp", ".gif")


class Penyimpanan:
    def __init__(self, folder_data=FOLDER_DATA, folder_gambar=FOLDER_GAMBAR):
        self.folder_data = Path(folder_data)
        self.folder_gambar = Path(folder_gambar)
        self.f_kios = self.folder_data / FILE_KIOS
        self.f_admin = self.folder_data / FILE_ADMIN
        self.f_pembeli = self.folder_data / FILE_PEMBELI
        self.f_pesanan = self.folder_data / FILE_PESANAN
        self.siapkan()

    # ----------------------------------------------------------- dasar
    def siapkan(self):
        """Buat folder dan file awal bila belum ada (data awal kios+admin)."""
        self.folder_data.mkdir(parents=True, exist_ok=True)
        self.folder_gambar.mkdir(parents=True, exist_ok=True)
        if not self.f_kios.exists():
            kios = [Kios(f"K{n:02d}", f"Kios {n:02d}",
                         security.hash_sandi(f"kios{n:02d}"))
                    for n in range(1, JUMLAH_KIOS + 1)]
            self._simpan_kios(kios)
        if not self.f_admin.exists():
            admin = Admin(ID_ADMIN, "Admin Unesa",
                          security.hash_sandi(SANDI_AWAL_ADMIN))
            self._tulis_json(self.f_admin, {"admin": [admin.ke_dict()]})
        if not self.f_pembeli.exists():
            self._tulis_json(self.f_pembeli, {"pembeli": []})
        if not self.f_pesanan.exists():
            self._tulis_csv([])

    @staticmethod
    def _baca_json(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def _tulis_json(path, data):
        """Tulis lewat file sementara dulu agar file asli tidak rusak."""
        sementara = Path(str(path) + ".tmp")
        with open(sementara, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(sementara, path)

    def _tulis_csv(self, daftar_pesanan):
        sementara = Path(str(self.f_pesanan) + ".tmp")
        with open(sementara, "w", newline="", encoding="utf-8") as f:
            penulis = csv.DictWriter(f, fieldnames=KOLOM_PESANAN)
            penulis.writeheader()
            for p in daftar_pesanan:
                penulis.writerow(p.ke_baris())
        os.replace(sementara, self.f_pesanan)

    # ------------------------------------------------------------ kios
    def semua_kios(self):
        data = self._baca_json(self.f_kios)
        return [Kios.dari_dict(d) for d in data["kios"]]

    def _simpan_kios(self, daftar_kios):
        self._tulis_json(self.f_kios,
                         {"kios": [k.ke_dict() for k in daftar_kios]})

    def cari_kios(self, id_kios):
        for k in self.semua_kios():
            if k.id_kios == id_kios:
                return k
        return None

    def _ubah_kios(self, id_kios, fungsi):
        """Baca ulang -> terapkan fungsi(kios) -> simpan. Kembalikan hasil."""
        semua = self.semua_kios()
        for k in semua:
            if k.id_kios == id_kios:
                hasil = fungsi(k)
                self._simpan_kios(semua)
                return hasil
        return None

    def simpan_foto(self, path_sumber):
        """Salin foto pilihan penjual ke folder gambar. Kembalikan nama file."""
        path_sumber = Path(path_sumber)
        ekstensi = path_sumber.suffix.lower()
        if ekstensi not in EKSTENSI_FOTO:
            raise ValueError("Format foto harus PNG, JPG, JPEG, WEBP, atau GIF")
        nama_baru = f"{uuid.uuid4().hex[:10]}{ekstensi}"
        shutil.copy2(path_sumber, self.folder_gambar / nama_baru)
        return nama_baru

    def path_foto(self, nama_file):
        """Path lengkap foto, atau None bila tidak ada / file hilang."""
        if not nama_file:
            return None
        path = self.folder_gambar / nama_file
        return path if path.exists() else None

    def tambah_menu(self, id_kios, nama, harga_teks, stok_teks, kategori,
                    path_foto=None):
        """Validasi lalu tambah menu. Kembalian (berhasil, pesan)."""
        nama = nama.strip()
        if not nama:
            return False, "Nama menu belum diisi"
        if not harga_teks.strip().isdigit() or int(harga_teks) <= 0:
            return False, "Harga harus berupa angka lebih dari 0"
        stok = None
        if stok_teks.strip():
            if not stok_teks.strip().isdigit():
                return False, "Stok harus berupa angka (atau kosongkan)"
            stok = int(stok_teks)
        if kategori not in KATEGORI_MENU:
            return False, "Pilih kategori menu"
        foto = None
        if path_foto:
            try:
                foto = self.simpan_foto(path_foto)
            except (ValueError, OSError) as galat:
                return False, str(galat)
        menu = Menu("M" + uuid.uuid4().hex[:6], nama, int(harga_teks),
                    kategori, stok, foto)
        def tambah(kios):
            kios.daftar_menu.append(menu)
            return True
        if not self._ubah_kios(id_kios, tambah):
            return False, "Kios tidak ditemukan"
        return True, "Menu berhasil diposting"

    def ganti_nama_kios(self, kios, nama_baru):
        """Penjual mengganti nama kiosnya. Kembalian (berhasil, pesan)."""
        nama_baru = nama_baru.strip()
        if not nama_baru:
            return False, "Nama kios belum diisi"
        if len(nama_baru) > PANJANG_NAMA_KIOS:
            return False, f"Nama kios maksimal {PANJANG_NAMA_KIOS} karakter"
        def ganti(k):
            k.nama = nama_baru
            return True
        if not self._ubah_kios(kios.id_kios, ganti):
            return False, "Kios tidak ditemukan"
        kios.nama = nama_baru          # perbarui juga data penjual yang sedang masuk
        return True, "Nama kios berhasil diganti"

    def hapus_menu(self, id_kios, id_menu):
        def hapus(kios):
            kios.daftar_menu = [m for m in kios.daftar_menu
                                if m.id_menu != id_menu]
        self._ubah_kios(id_kios, hapus)

    # ---------------------------------------------------------- pembeli
    def semua_pembeli(self):
        data = self._baca_json(self.f_pembeli)
        return [Pembeli.dari_dict(d) for d in data["pembeli"]]

    def daftar_pembeli(self, nama, kategori, id_teks, sandi):
        """Daftar akun baru. Kembalian (berhasil, pesan)."""
        nama = nama.strip()
        id_teks = id_teks.strip()
        if not nama:
            return False, "Nama belum diisi"
        if kategori not in KATEGORI_PENGGUNA:
            return False, "Pilih kategori pengguna"
        benar, pesan = security.validasi_id_pembeli(kategori, id_teks)
        if not benar:
            return False, pesan
        if len(sandi) != PANJANG_SANDI:
            return False, f"Kata sandi harus {PANJANG_SANDI} karakter"
        daftar = self.semua_pembeli()          # baca ulang sebelum ubah
        if any(p.id_pengguna == id_teks for p in daftar):
            return False, "ID sudah terdaftar"
        daftar.append(Pembeli(id_teks, nama, kategori,
                              security.hash_sandi(sandi)))
        self._tulis_json(self.f_pembeli,
                         {"pembeli": [p.ke_dict() for p in daftar]})
        return True, "Akun sudah terdaftar"

    def reset_sandi_pembeli(self, id_pembeli):
        daftar = self.semua_pembeli()
        for p in daftar:
            if p.id_pengguna == id_pembeli:
                p.sandi_hash = security.hash_sandi(SANDI_AWAL_PEMBELI)
                self._tulis_json(self.f_pembeli,
                                 {"pembeli": [x.ke_dict() for x in daftar]})
                return True
        return False

    # --------------------------------------------------- masuk / sandi
    def masuk(self, id_teks, sandi):
        """
        Satu pintu masuk untuk semua peran (peran dideteksi dari ID).
        Kembalian (pengguna, pesan); pengguna None bila gagal.
        """
        id_teks = security.normalisasi_id(id_teks)
        if not id_teks:
            return None, "ID belum diisi"
        peran = security.deteksi_peran(id_teks)
        if peran is None:
            return None, "Format ID tidak dikenal"
        akun = None
        if peran == "admin":
            data = self._baca_json(self.f_admin)["admin"]
            akun = next((Admin.dari_dict(d) for d in data
                         if d["id"] == id_teks), None)
        elif peran == "penjual":
            akun = self.cari_kios(id_teks)
        else:
            akun = next((p for p in self.semua_pembeli()
                         if p.id_pengguna == id_teks), None)
        if akun is None:
            return None, "ID belum terdaftar"
        if not security.cek_sandi(sandi, akun.sandi_hash):
            return None, "Kata sandi salah"
        return akun, "Berhasil masuk"

    def masuk_tamu(self, nama, no_hp):
        nama = nama.strip()
        no_hp = no_hp.strip()
        if not nama:
            return None, "Nama belum diisi"
        if not security.hanya_angka(no_hp) or not 10 <= len(no_hp) <= 14:
            return None, "No HP harus 10 sampai 14 digit angka"
        return Tamu(nama, no_hp), "Berhasil masuk sebagai tamu"

    def ganti_sandi(self, pengguna, sandi_lama, sandi_baru):
        """Ganti sandi penjual atau admin. Kembalian (berhasil, pesan)."""
        if not security.cek_sandi(sandi_lama, pengguna.sandi_hash):
            return False, "Kata sandi lama salah"
        if len(sandi_baru) != PANJANG_SANDI:
            return False, f"Kata sandi baru harus {PANJANG_SANDI} karakter"
        baru = security.hash_sandi(sandi_baru)
        if pengguna.peran == "penjual":
            self._ubah_kios(pengguna.id_pengguna,
                            lambda k: setattr(k, "sandi_hash", baru))
        elif pengguna.peran == "admin":
            data = self._baca_json(self.f_admin)
            for d in data["admin"]:
                if d["id"] == pengguna.id_pengguna:
                    d["sandi"] = baru
            self._tulis_json(self.f_admin, data)
        else:
            return False, "Peran ini tidak punya kata sandi"
        pengguna.sandi_hash = baru
        return True, "Kata sandi berhasil diganti"

    # ---------------------------------------------------------- pesanan
    def semua_pesanan(self):
        with open(self.f_pesanan, "r", newline="", encoding="utf-8") as f:
            return [Pesanan.dari_baris(b) for b in csv.DictReader(f)]

    def cari_pesanan(self, id_pesanan):
        for p in self.semua_pesanan():
            if p.id_pesanan == id_pesanan:
                return p
        return None

    def pesanan_pembeli(self, id_pembeli):
        hasil = [p for p in self.semua_pesanan()
                 if p.id_pembeli == id_pembeli]
        return sorted(hasil, key=lambda p: p.waktu, reverse=True)

    def pesanan_kios(self, id_kios):
        hasil = [p for p in self.semua_pesanan() if p.id_kios == id_kios]
        return sorted(hasil, key=lambda p: p.waktu, reverse=True)

    def _ubah_pesanan(self, id_pesanan, fungsi):
        """Baca ulang -> fungsi(pesanan) -> simpan. Kembalikan hasil fungsi."""
        semua = self.semua_pesanan()
        for p in semua:
            if p.id_pesanan == id_pesanan:
                hasil = fungsi(p)
                self._tulis_csv(semua)
                return hasil
        return (False, "Pesanan tidak ditemukan")

    def buat_pesanan(self, pengguna, keranjang, jam_ambil):
        """
        Kirim isi keranjang ke penjual. Harga diambil ulang dari menu kios
        supaya tidak bisa berbeda. Kembalian (pesanan, pesan).
        """
        if keranjang.kosong:
            return None, "Keranjang masih kosong"
        kios = self.cari_kios(keranjang.id_kios)
        if kios is None:
            return None, "Kios tidak ditemukan"
        item = []
        for i in keranjang.item:
            menu = kios.cari_menu(i.id_menu)
            if menu is None:
                return None, f"Menu {i.nama} sudah tidak tersedia"
            item.append(ItemKeranjang(menu.id_menu, menu.nama, menu.harga,
                                      i.jumlah, i.catatan))
        semua = self.semua_pesanan()
        nomor = len(semua) + 1
        pesanan = Pesanan(
            f"P{nomor:04d}", pengguna.id_pengguna, pengguna.nama,
            getattr(pengguna, "no_hp", ""), kios.id_kios, kios.nama,
            item, jam_ambil)
        semua.append(pesanan)
        self._tulis_csv(semua)
        return pesanan, "Pesanan dikirim ke penjual"

    def jawab_pesanan(self, id_pesanan, ada):
        """
        Penjual menjawab: ada=True (terima) atau False (tolak).
        Jika diterima: stok dikurangi dan nomor antrean terbit.
        """
        def proses(p):
            if p.status != MENUNGGU_KONFIRMASI:
                return False, "Pesanan sudah dijawab"
            if not ada:
                p.status = DITOLAK
                return True, "Pesanan ditolak"
            kios = self.cari_kios(p.id_kios)
            for i in p.item:                       # cek stok dulu
                menu = kios.cari_menu(i.id_menu) if kios else None
                if menu is None:
                    return False, f"Menu {i.nama} sudah dihapus"
                if menu.stok is not None and menu.stok < i.jumlah:
                    return False, f"Stok {i.nama} tinggal {menu.stok}"
            def kurangi(k):
                for i in p.item:
                    menu = k.cari_menu(i.id_menu)
                    if menu.stok is not None:
                        menu.stok -= i.jumlah
            self._ubah_kios(p.id_kios, kurangi)
            hari_ini = [x for x in self.semua_pesanan()
                        if x.id_kios == p.id_kios and x.tanggal == p.tanggal]
            p.antrean = max([x.antrean for x in hari_ini] + [0]) + 1
            p.status = MENUNGGU_BAYAR
            return True, f"Pesanan diterima, antrean {p.teks_antrean()}"
        return self._ubah_pesanan(id_pesanan, proses)

    def tandai_dibayar(self, id_pesanan):
        """Pembeli menekan 'Saya Sudah Bayar'."""
        def proses(p):
            if p.status != MENUNGGU_BAYAR:
                return False, "Pesanan belum bisa dibayar"
            p.status = DIBAYAR
            return True, "Pembayaran tercatat"
        return self._ubah_pesanan(id_pesanan, proses)

    def naikkan_status(self, id_pesanan):
        """Penjual: Dibayar -> Diproses -> Siap diambil -> Selesai."""
        def proses(p):
            if p.status not in ALUR_STATUS:
                return False, "Status tidak bisa dinaikkan"
            p.status = ALUR_STATUS[p.status]
            return True, p.status
        return self._ubah_pesanan(id_pesanan, proses)

    def beri_rating(self, id_pesanan, bintang):
        def proses(p):
            if p.status != SELESAI:
                return False, "Pesanan belum selesai"
            if not 1 <= bintang <= 5:
                return False, "Rating harus 1 sampai 5"
            p.rating = bintang
            return True, "Terima kasih atas penilaiannya"
        return self._ubah_pesanan(id_pesanan, proses)

    # ------------------------------------------------------------ rekap
    @staticmethod
    def _terjual(daftar):
        return [p for p in daftar if p.status in STATUS_TERJUAL]

    def menu_terlaris(self, jumlah=5, id_kios=None):
        """Daftar [(nama menu, jumlah terjual)] dari yang paling laris."""
        hitung = Counter()
        for p in self._terjual(self.semua_pesanan()):
            if id_kios and p.id_kios != id_kios:
                continue
            for i in p.item:
                hitung[i.nama] += i.jumlah
        return hitung.most_common(jumlah)

    def menu_populer(self, jumlah=3):
        """
        Menu terlaris sebagai pasangan [(Menu, Kios)] untuk kartu beranda.
        Kosong bila belum ada penjualan.
        """
        hitung = Counter()
        for p in self._terjual(self.semua_pesanan()):
            for i in p.item:
                hitung[(p.id_kios, i.id_menu)] += i.jumlah
        hasil = []
        for (id_kios, id_menu), _ in hitung.most_common():
            kios = self.cari_kios(id_kios)
            menu = kios.cari_menu(id_menu) if kios else None
            if menu:
                hasil.append((menu, kios))
            if len(hasil) == jumlah:
                break
        return hasil

    def ringkasan_admin(self):
        semua = self.semua_pesanan()
        terjual = self._terjual(semua)
        return {
            "total_penjualan": sum(p.total for p in terjual),
            "jumlah_pesanan": len(semua),
            "menunggu": len([p for p in semua if p.status in
                             (MENUNGGU_KONFIRMASI, MENUNGGU_BAYAR)]),
            "selesai": len([p for p in semua if p.status == SELESAI]),
            "ditolak": len([p for p in semua if p.status == DITOLAK]),
            "terlaris": self.menu_terlaris(5),
        }

    def rekap_per_kios(self):
        """[(Kios, omzet, jumlah pesanan terjual)] untuk semua kios."""
        terjual = self._terjual(self.semua_pesanan())
        hasil = []
        for k in self.semua_kios():
            milik = [p for p in terjual if p.id_kios == k.id_kios]
            hasil.append((k, sum(p.total for p in milik), len(milik)))
        return hasil

    def rekap_penjual(self, id_kios, tgl_awal, tgl_akhir):
        """
        Rekap satu kios pada rentang tanggal (objek date, batas ikut dihitung).
        Kembalian dict: omzet, jumlah, per_menu [(nama, porsi, pendapatan)].
        """
        awal, akhir = tgl_awal.isoformat(), tgl_akhir.isoformat()
        milik = [p for p in self._terjual(self.pesanan_kios(id_kios))
                 if awal <= p.tanggal <= akhir]
        porsi, uang = Counter(), Counter()
        for p in milik:
            for i in p.item:
                porsi[i.nama] += i.jumlah
                uang[i.nama] += i.subtotal
        per_menu = [(n, porsi[n], uang[n]) for n, _ in porsi.most_common()]
        return {"omzet": sum(p.total for p in milik), "jumlah": len(milik),
                "per_menu": per_menu}

    def omzet_hari_ini(self, id_kios):
        hari = date.today()
        return self.rekap_penjual(id_kios, hari, hari)["omzet"]