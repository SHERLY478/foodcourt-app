"""Class backend FoodCourt: MenuItem, Kios, Pesanan, dan FoodCourt."""
import hashlib
import json
import os
import uuid
from datetime import datetime

import store

KATEGORI = ["Makanan", "Minuman", "Snack"]
MENUNGGU_KONFIRMASI = "Menunggu konfirmasi"
DITOLAK = "Ditolak"
MENUNGGU_BAYAR = "Menunggu pembayaran"
DIBAYAR = "Dibayar"
STATUS_BERIKUT = {DIBAYAR: "Diproses", "Diproses": "Siap diambil", "Siap diambil": "Selesai"}
KOLOM_PESANAN = ["kode", "nomor", "waktu", "pembeli", "kios_id", "kios_nama", "items", "rincian",
                 "total", "jam_ambil", "status"]


def hash_password(kios_id, password):
    return hashlib.sha256(f"{kios_id}:{password}".encode()).hexdigest()


def password_awal(kios_id):
    """Kata sandi awal: K01 -> kios01 (penjual bisa menggantinya)."""
    return "kios" + kios_id[1:]


class MenuItem:
    """Satu barang yang dijual sebuah kios. stok None = tidak dibatasi."""

    def __init__(self, nama, harga, stok, kategori, gambar="", id=None):
        self.id = id or uuid.uuid4().hex[:6]
        self.nama = nama
        self.harga = int(harga)
        self.stok = None if stok in (None, "") else int(stok)
        self.kategori = kategori
        self.gambar = gambar

    def tersedia(self, jumlah=1):
        return self.stok is None or self.stok >= jumlah

    def kurangi_stok(self, jumlah):
        if self.stok is None:
            return
        if jumlah > self.stok:
            raise ValueError(f"Stok {self.nama} tinggal {self.stok}")
        self.stok -= jumlah

    def to_dict(self):
        return {"id": self.id, "nama": self.nama, "harga": self.harga, "stok": self.stok,
                "kategori": self.kategori, "gambar": self.gambar}

    @classmethod
    def from_dict(cls, d):
        return cls(d.get("nama", "Menu"), d.get("harga", 0), d.get("stok"),
                   d.get("kategori", "Makanan"), d.get("gambar", ""), d.get("id"))


class Kios:
    """Satu kios dengan ID, kata sandi, dan daftar menunya."""

    def __init__(self, id, nama, menu=None, password_hash=None):
        self.id = id
        self.nama = nama
        self.menu = menu if menu is not None else []
        self.password_hash = password_hash or hash_password(id, password_awal(id))

    def cek_password(self, password):
        return self.password_hash == hash_password(self.id, password)

    def ganti_password(self, lama, baru):
        if not self.cek_password(lama):
            raise ValueError("Kata sandi lama salah.")
        if len(baru) < 6:
            raise ValueError("Kata sandi baru minimal 6 karakter.")
        if baru == lama:
            raise ValueError("Kata sandi baru harus berbeda dari yang lama.")
        self.password_hash = hash_password(self.id, baru)

    def cari_menu(self, menu_id):
        for m in self.menu:
            if m.id == menu_id:
                return m
        return None

    def menu_kategori(self, kategori):
        return [m for m in self.menu if m.kategori == kategori]

    def tambah_menu(self, item):
        self.menu.append(item)

    def hapus_menu(self, menu_id):
        self.menu = [m for m in self.menu if m.id != menu_id]

    def hitung_total(self, keranjang):
        """keranjang = {menu_id: jumlah}"""
        total = 0
        for menu_id, jumlah in keranjang.items():
            m = self.cari_menu(menu_id)
            if m:
                total += m.harga * jumlah
        return total

    def to_dict(self):
        return {"id": self.id, "nama": self.nama, "password_hash": self.password_hash,
                "menu": [m.to_dict() for m in self.menu]}

    @classmethod
    def from_dict(cls, d):
        menu = [MenuItem.from_dict(m) for m in d.get("menu", [])]
        return cls(d["id"], d.get("nama") or d.get("nama_kios", "Kios"), menu, d.get("password_hash"))


class Pesanan:
    """Satu pesanan pembeli. Nomor antrean baru ada setelah penjual menerima."""

    def __init__(self, kode, nomor, pembeli, kios_id, kios_nama, items, rincian, total, jam_ambil,
                 status=MENUNGGU_KONFIRMASI, waktu=None):
        self.kode = kode              # pengenal unik sejak pesanan dikirim
        self.nomor = nomor            # nomor antrean, kosong sampai diterima
        self.pembeli = pembeli
        self.kios_id = kios_id
        self.kios_nama = kios_nama
        self.items = items            # teks ringkasan, contoh: "Es Teh x2, Tahu x1"
        self.rincian = rincian        # {menu_id: jumlah}
        self.total = int(total)
        self.jam_ambil = jam_ambil
        self.status = status
        self.waktu = waktu or datetime.now().strftime("%Y-%m-%d %H:%M")

    def status_berikutnya(self):
        return STATUS_BERIKUT.get(self.status)

    def to_dict(self):
        return {"kode": self.kode, "nomor": self.nomor, "waktu": self.waktu, "pembeli": self.pembeli,
                "kios_id": self.kios_id, "kios_nama": self.kios_nama, "items": self.items,
                "rincian": json.dumps(self.rincian), "total": self.total,
                "jam_ambil": self.jam_ambil, "status": self.status}

    @classmethod
    def from_dict(cls, d):
        return cls(d.get("kode") or d.get("nomor"), d.get("nomor", ""), d["pembeli"], d["kios_id"],
                   d["kios_nama"], d["items"], json.loads(d.get("rincian") or "{}"), d["total"],
                   d["jam_ambil"], d["status"], d.get("waktu"))


def _seed():
    def m(nama, harga, stok, kat):
        return MenuItem(nama, harga, stok, kat)
    nama = ["Nasi Ayam Bu Tini", "Warung Mie Sedap", "Es & Jus Segar", "Snack Corner",
            "Kopi Kampus", "Soto & Bakso", "Ayam Geprek Mantap", "Roti Bakar 88",
            "Dimsum Kita", "Salad & Healthy"]
    menu = {
        0: [m("Nasi Ayam Geprek", 15000, 20, "Makanan"), m("Nasi Ayam Bakar", 17000, None, "Makanan"),
            m("Es Teh", 4000, None, "Minuman"), m("Tahu Crispy", 5000, 25, "Snack")],
        1: [m("Mie Goreng", 12000, None, "Makanan"), m("Mie Kuah", 12000, None, "Makanan"),
            m("Es Jeruk", 5000, None, "Minuman")],
        2: [m("Es Jeruk", 5000, None, "Minuman"), m("Jus Alpukat", 12000, 15, "Minuman"),
            m("Teh Tarik", 8000, None, "Minuman")],
        3: [m("Kentang Goreng", 10000, 20, "Snack"), m("Cireng", 7000, None, "Snack"),
            m("Risol Mayo", 6000, None, "Snack")],
    }
    return [Kios(f"K{i + 1:02d}", n, menu.get(i, [])) for i, n in enumerate(nama)]


class FoodCourt:
    """Pengelola utama: menyatukan kios, pesanan, dan penyimpanan file."""

    def __init__(self):
        store.siapkan_folder()
        self.kios, perlu_simpan = self._muat_kios()
        if perlu_simpan:
            self.simpan_kios()
        self.pesanan = [Pesanan.from_dict(d) for d in store.baca_csv(store.F_PESANAN)]

    def _muat_kios(self):
        data = store.baca_json(store.F_KIOS)
        if data is None:
            return _seed(), True
        perlu_simpan = False
        if isinstance(data, dict) and "kios" in data:       # format lama
            data = [{"id": f"K{i + 1:02d}", **k} for i, k in enumerate(data["kios"])]
            perlu_simpan = True
        daftar = []
        for d in data:
            if "password_hash" not in d:
                perlu_simpan = True
            daftar.append(Kios.from_dict(d))
        return daftar, perlu_simpan

    def simpan_kios(self):
        store.tulis_json(store.F_KIOS, [k.to_dict() for k in self.kios])

    def simpan_pesanan(self):
        store.tulis_csv(store.F_PESANAN, [p.to_dict() for p in self.pesanan], KOLOM_PESANAN)

    def cari_kios(self, kios_id):
        for k in self.kios:
            if k.id == kios_id:
                return k
        return None

    def cari_pesanan(self, kode):
        for p in self.pesanan:
            if p.kode == kode:
                return p
        return None

    def deteksi_peran(self, kode):
        """ID kios (K01-K10) = penjual, 11 angka (NIM) = pembeli."""
        kode = kode.strip().upper()
        for k in self.kios:
            if k.id.upper() == kode:
                return "penjual", k
        if kode.isdigit() and len(kode) == 11:
            return "pembeli", None
        return None, None

    def lokasi_gambar(self, item):
        return os.path.join(store.GAMBAR, item.gambar) if item.gambar else ""

    def tambah_menu(self, kios_id, nama, harga, stok, kategori, path_gambar=""):
        kios = self.cari_kios(kios_id)
        nama_file = store.salin_gambar(path_gambar, kios_id) if path_gambar else ""
        kios.tambah_menu(MenuItem(nama, harga, stok, kategori, nama_file))
        self.simpan_kios()

    def hapus_menu(self, kios_id, menu_id):
        self.cari_kios(kios_id).hapus_menu(menu_id)
        self.simpan_kios()

    def ganti_password(self, kios_id, lama, baru):
        self.cari_kios(kios_id).ganti_password(lama, baru)
        self.simpan_kios()

    # ---------- Alur pesanan: kirim -> penjual konfirmasi -> bayar -> proses ----------
    def kirim_pesanan(self, pembeli_id, kios_id, keranjang, jam_ambil):
        """Pembeli mengirim pesanan. Stok belum berkurang, nomor antrean belum terbit."""
        kios = self.cari_kios(kios_id)
        if kios is None:
            raise ValueError("Kios tidak ditemukan")
        if not keranjang:
            raise ValueError("Keranjang kosong")
        daftar = []
        for menu_id, jumlah in keranjang.items():
            m = kios.cari_menu(menu_id)
            if m is None:
                raise ValueError("Ada menu yang sudah tidak tersedia")
            if not m.tersedia(jumlah):
                raise ValueError(f"Stok {m.nama} tinggal {m.stok}")
            daftar.append(f"{m.nama} x{jumlah}")
        pesanan = Pesanan(uuid.uuid4().hex[:6].upper(), "", pembeli_id, kios.id, kios.nama,
                          ", ".join(daftar), dict(keranjang), kios.hitung_total(keranjang), jam_ambil)
        self.pesanan.append(pesanan)
        self.simpan_pesanan()
        return pesanan

    def _ambil(self, kode, status_syarat):
        p = self.cari_pesanan(kode)
        if p is None:
            raise ValueError("Pesanan tidak ditemukan")
        if p.status != status_syarat:
            raise ValueError(f"Status pesanan sudah berubah menjadi {p.status}")
        return p

    def terima_pesanan(self, kode):
        """Penjual menjawab 'ada': stok berkurang (jika dibatasi) dan nomor antrean terbit."""
        p = self._ambil(kode, MENUNGGU_KONFIRMASI)
        kios = self.cari_kios(p.kios_id)
        for menu_id, jumlah in p.rincian.items():
            m = kios.cari_menu(menu_id)
            if m is None:
                raise ValueError("Ada menu yang sudah dihapus dari kios")
            if not m.tersedia(jumlah):
                raise ValueError(f"Stok {m.nama} tinggal {m.stok}")
        for menu_id, jumlah in p.rincian.items():
            kios.cari_menu(menu_id).kurangi_stok(jumlah)
        urut = sum(1 for x in self.pesanan if x.kios_id == kios.id and x.nomor) + 1
        p.nomor = f"{kios.id}-{urut:03d}"
        p.status = MENUNGGU_BAYAR
        self.simpan_kios()
        self.simpan_pesanan()
        return p

    def tolak_pesanan(self, kode):
        """Penjual menjawab 'tidak ada'."""
        p = self._ambil(kode, MENUNGGU_KONFIRMASI)
        p.status = DITOLAK
        self.simpan_pesanan()
        return p

    def bayar_pesanan(self, kode):
        """Pembeli menekan 'Saya sudah bayar' (QRIS simulasi)."""
        p = self._ambil(kode, MENUNGGU_BAYAR)
        p.status = DIBAYAR
        self.simpan_pesanan()
        return p

    def ubah_status(self, kode, status_baru):
        p = self.cari_pesanan(kode)
        if p is None or p.status_berikutnya() != status_baru:
            raise ValueError("Perubahan status tidak valid")
        p.status = status_baru
        self.simpan_pesanan()
        return p

    def daftar_pesanan(self, kios_id=None, pembeli_id=None):
        """Terbaru di atas."""
        hasil = [p for p in self.pesanan
                 if (kios_id is None or p.kios_id == kios_id)
                 and (pembeli_id is None or p.pembeli == pembeli_id)]
        return hasil[::-1]