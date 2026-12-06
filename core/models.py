"""
models.py - Class-class (objek) yang dipakai FOODESA.

Pengguna (induk)
 ├─ Pembeli   : mahasiswa / dosen yang sudah daftar
 ├─ Tamu      : pembeli umum (hanya nama + no HP)
 ├─ Admin     : admin Unesa
 └─ Kios      : akun penjual sekaligus pemilik daftar Menu
Menu, ItemKeranjang, Keranjang, Pesanan : data dagangan dan transaksi

Setiap class punya ke_dict() / dari_dict() supaya mudah disimpan ke JSON.
"""
import json
from datetime import datetime, timedelta

from core.config import AMBIL_SEKARANG, MENUNGGU_KONFIRMASI


# ============================================================ PENGGUNA
class Pengguna:
    """Class induk semua jenis pengguna."""
    peran = "pengguna"

    def __init__(self, id_pengguna, nama):
        self.id_pengguna = id_pengguna
        self.nama = nama


class Pembeli(Pengguna):
    peran = "pembeli"

    def __init__(self, id_pengguna, nama, kategori, sandi_hash):
        super().__init__(id_pengguna, nama)
        self.kategori = kategori          # "Mahasiswa" / "Dosen"
        self.sandi_hash = sandi_hash

    def ke_dict(self):
        return {"id": self.id_pengguna, "nama": self.nama,
                "kategori": self.kategori, "sandi": self.sandi_hash}

    @classmethod
    def dari_dict(cls, d):
        return cls(d["id"], d["nama"], d["kategori"], d["sandi"])


class Tamu(Pengguna):
    peran = "tamu"

    def __init__(self, nama, no_hp):
        super().__init__("TAMU-" + no_hp, nama)
        self.no_hp = no_hp


class Admin(Pengguna):
    peran = "admin"

    def __init__(self, id_pengguna, nama, sandi_hash):
        super().__init__(id_pengguna, nama)
        self.sandi_hash = sandi_hash

    def ke_dict(self):
        return {"id": self.id_pengguna, "nama": self.nama,
                "sandi": self.sandi_hash}

    @classmethod
    def dari_dict(cls, d):
        return cls(d["id"], d["nama"], d["sandi"])


# ================================================================ MENU
class Menu:
    """Satu barang dagangan. stok=None berarti tidak dibatasi."""

    def __init__(self, id_menu, nama, harga, kategori, stok=None, foto=None):
        self.id_menu = id_menu
        self.nama = nama
        self.harga = int(harga)
        self.kategori = kategori
        self.stok = stok
        self.foto = foto          # nama file di folder gambar, atau None

    @property
    def habis(self):
        return self.stok is not None and self.stok <= 0

    def teks_stok(self):
        if self.stok is None:
            return "Stok tersedia"
        return "Habis" if self.stok <= 0 else f"Sisa {self.stok}"

    def ke_dict(self):
        return {"id": self.id_menu, "nama": self.nama, "harga": self.harga,
                "kategori": self.kategori, "stok": self.stok,
                "foto": self.foto}

    @classmethod
    def dari_dict(cls, d):
        return cls(d["id"], d["nama"], d["harga"], d["kategori"],
                   d.get("stok"), d.get("foto"))


class Kios(Pengguna):
    """Akun penjual. Satu kios punya banyak Menu."""
    peran = "penjual"

    def __init__(self, id_kios, nama, sandi_hash, daftar_menu=None):
        super().__init__(id_kios, nama)
        self.sandi_hash = sandi_hash
        self.daftar_menu = daftar_menu if daftar_menu is not None else []

    @property
    def id_kios(self):
        return self.id_pengguna

    def cari_menu(self, id_menu):
        for menu in self.daftar_menu:
            if menu.id_menu == id_menu:
                return menu
        return None

    def menu_kategori(self, kategori):
        """Daftar menu pada satu kategori; kategori None = semua."""
        return [m for m in self.daftar_menu
                if kategori is None or m.kategori == kategori]

    def ke_dict(self):
        return {"id": self.id_pengguna, "nama": self.nama,
                "sandi": self.sandi_hash,
                "menu": [m.ke_dict() for m in self.daftar_menu]}

    @classmethod
    def dari_dict(cls, d):
        menu = [Menu.dari_dict(m) for m in d.get("menu", [])]
        return cls(d["id"], d["nama"], d["sandi"], menu)


# ========================================================== KERANJANG
class ItemKeranjang:
    def __init__(self, id_menu, nama, harga, jumlah=1, catatan=""):
        self.id_menu = id_menu
        self.nama = nama
        self.harga = int(harga)
        self.jumlah = jumlah
        self.catatan = catatan

    @property
    def subtotal(self):
        return self.harga * self.jumlah

    def ke_dict(self):
        return {"id": self.id_menu, "nama": self.nama, "harga": self.harga,
                "jumlah": self.jumlah, "catatan": self.catatan}

    @classmethod
    def dari_dict(cls, d):
        return cls(d["id"], d["nama"], d["harga"], d["jumlah"],
                   d.get("catatan", ""))


class Keranjang:
    """Keranjang hanya boleh berisi menu dari SATU kios."""

    def __init__(self):
        self.id_kios = None
        self.nama_kios = ""
        self.item = []                 # daftar ItemKeranjang

    @property
    def kosong(self):
        return len(self.item) == 0

    @property
    def total(self):
        return sum(i.subtotal for i in self.item)

    @property
    def jumlah_total(self):
        return sum(i.jumlah for i in self.item)

    def dari_kios_lain(self, id_kios):
        """True jika keranjang sudah berisi dari kios yang berbeda."""
        return (not self.kosong) and self.id_kios != id_kios

    def kosongkan(self):
        self.id_kios = None
        self.nama_kios = ""
        self.item = []

    def cari_item(self, id_menu):
        for i in self.item:
            if i.id_menu == id_menu:
                return i
        return None

    def tambah(self, kios, menu):
        """
        Tambah 1 porsi. Kembalian (berhasil, pesan).
        Gagal bila menu habis, stok terlampaui, atau beda kios
        (pindah kios harus lewat kosongkan() setelah konfirmasi).
        """
        if self.dari_kios_lain(kios.id_kios):
            return False, "Keranjang berisi menu dari kios lain"
        if menu.habis:
            return False, "Menu sedang habis"
        item = self.cari_item(menu.id_menu)
        sudah = item.jumlah if item else 0
        if menu.stok is not None and sudah + 1 > menu.stok:
            return False, f"Stok {menu.nama} hanya {menu.stok}"
        if item:
            item.jumlah += 1
        else:
            self.id_kios = kios.id_kios
            self.nama_kios = kios.nama
            self.item.append(ItemKeranjang(menu.id_menu, menu.nama,
                                           menu.harga))
        return True, ""

    def ubah_jumlah(self, id_menu, selisih):
        """Tambah/kurangi jumlah; jika jadi 0 item dihapus."""
        item = self.cari_item(id_menu)
        if item is None:
            return
        item.jumlah += selisih
        if item.jumlah <= 0:
            self.item.remove(item)
        if self.kosong:
            self.kosongkan()

    def atur_catatan(self, id_menu, catatan):
        item = self.cari_item(id_menu)
        if item:
            item.catatan = catatan.strip()


# =========================================================== PESANAN
KOLOM_PESANAN = ["id_pesanan", "antrean", "id_pembeli", "nama_pembeli",
                 "no_hp", "id_kios", "nama_kios", "item_json", "total",
                 "jam_ambil", "status", "waktu", "rating"]


class Pesanan:
    def __init__(self, id_pesanan, id_pembeli, nama_pembeli, no_hp, id_kios,
                 nama_kios, item, jam_ambil, status=MENUNGGU_KONFIRMASI,
                 antrean=0, waktu=None, rating=0):
        self.id_pesanan = id_pesanan
        self.antrean = antrean              # 0 = belum terbit
        self.id_pembeli = id_pembeli
        self.nama_pembeli = nama_pembeli
        self.no_hp = no_hp
        self.id_kios = id_kios
        self.nama_kios = nama_kios
        self.item = item                    # daftar ItemKeranjang
        self.jam_ambil = jam_ambil
        self.status = status
        self.waktu = waktu or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.rating = rating                # 0 = belum dinilai

    @property
    def total(self):
        return sum(i.subtotal for i in self.item)

    @property
    def tanggal(self):
        return self.waktu[:10]

    def teks_antrean(self):
        return f"{self.antrean:03d}" if self.antrean else "-"

    def ke_baris(self):
        """Ubah jadi dict satu baris untuk ditulis ke pesanan.csv."""
        return {
            "id_pesanan": self.id_pesanan, "antrean": self.antrean,
            "id_pembeli": self.id_pembeli, "nama_pembeli": self.nama_pembeli,
            "no_hp": self.no_hp, "id_kios": self.id_kios,
            "nama_kios": self.nama_kios,
            "item_json": json.dumps([i.ke_dict() for i in self.item],
                                    ensure_ascii=False),
            "total": self.total, "jam_ambil": self.jam_ambil,
            "status": self.status, "waktu": self.waktu,
            "rating": self.rating,
        }

    @classmethod
    def dari_baris(cls, b):
        item = [ItemKeranjang.dari_dict(d) for d in json.loads(b["item_json"])]
        return cls(b["id_pesanan"], b["id_pembeli"], b["nama_pembeli"],
                   b["no_hp"], b["id_kios"], b["nama_kios"], item,
                   b["jam_ambil"], b["status"], int(b["antrean"] or 0),
                   b["waktu"], int(b["rating"] or 0))


# ============================================================= LAIN
def daftar_jam_ambil(jumlah=8):
    """
    Pilihan jam ambil: 'Ambil sekarang' lalu kelipatan 15 menit berikutnya.
    Contoh jam 10:07 -> Ambil sekarang, 10:15, 10:30, 10:45, ...
    """
    pilihan = [AMBIL_SEKARANG]
    sekarang = datetime.now().replace(second=0, microsecond=0)
    sisa = 15 - (sekarang.minute % 15)
    waktu = sekarang + timedelta(minutes=sisa)
    for _ in range(jumlah):
        pilihan.append(waktu.strftime("%H:%M"))
        waktu += timedelta(minutes=15)
    return pilihan