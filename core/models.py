import json
from datetime import datetime, timedelta

from core.config import AMBIL_SEKARANG, MENUNGGU_KONFIRMASI


class Pengguna:
    peran = "pengguna"

    def __init__(self, id_pengguna, nama):
        self.id_pengguna = id_pengguna
        self.nama = nama


class Pembeli(Pengguna):
    peran = "pembeli"

    def __init__(self, id_pengguna, nama, kategori, sandi_hash):
        super().__init__(id_pengguna, nama)
        self.kategori = kategori
        self.sandi_hash = sandi_hash

    def ke_dict(self):
        return {"id": self.id_pengguna, "nama": self.nama,
                "kategori": self.kategori, "sandi": self.sandi_hash}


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


class Menu:
    def __init__(self, id_menu, nama, harga, kategori, stok=None, foto=None):
        self.id_menu = id_menu
        self.nama = nama
        self.harga = int(harga)
        self.kategori = kategori
        self.stok = stok
        self.foto = foto

    @property
    def habis(self):
        return self.stok is not None and self.stok <= 0

    def teks_stok(self):
        if self.stok is None:
            return "In stock"
        if self.stok <= 0:
            return "Sold out"
        return f"{self.stok} left"

    def ke_dict(self):
        return {"id": self.id_menu, "nama": self.nama, "harga": self.harga,
                "kategori": self.kategori, "stok": self.stok,
                "foto": self.foto}


class Kios(Pengguna):
    peran = "penjual"

    def __init__(self, id_kios, nama, sandi_hash, daftar_menu=None):
        super().__init__(id_kios, nama)
        self.sandi_hash = sandi_hash
        if daftar_menu is None:
            daftar_menu = []
        self.daftar_menu = daftar_menu

    @property
    def id_kios(self):
        return self.id_pengguna

    def cari_menu(self, id_menu):
        for menu in self.daftar_menu:
            if menu.id_menu == id_menu:
                return menu
        return None

    def menu_kategori(self, kategori):
        hasil = []
        for menu in self.daftar_menu:
            if kategori is None or menu.kategori == kategori:
                hasil.append(menu)
        return hasil

    def ke_dict(self):
        menu = [m.ke_dict() for m in self.daftar_menu]
        return {"id": self.id_pengguna, "nama": self.nama,
                "sandi": self.sandi_hash, "menu": menu}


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


class Keranjang:
    def __init__(self):
        self.id_kios = None
        self.nama_kios = ""
        self.item = []

    @property
    def kosong(self):
        return len(self.item) == 0

    @property
    def total(self):
        total = 0
        for i in self.item:
            total += i.subtotal
        return total

    @property
    def jumlah_total(self):
        jumlah = 0
        for i in self.item:
            jumlah += i.jumlah
        return jumlah

    def dari_kios_lain(self, id_kios):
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
        if self.dari_kios_lain(kios.id_kios):
            return False, "Your cart has items from another  outlet"
        if menu.habis:
            return False, "This menu item is sold out"
        item = self.cari_item(menu.id_menu)
        sudah = 0
        if item:
            sudah = item.jumlah
        if menu.stok is not None and sudah + 1 > menu.stok:
            return False, f"Only {menu.stok} of {menu.nama} in stock"
        if item:
            item.jumlah += 1
        else:
            self.id_kios = kios.id_kios
            self.nama_kios = kios.nama
            self.item.append(ItemKeranjang(menu.id_menu, menu.nama, menu.harga))
        return True, ""

    def ubah_jumlah(self, id_menu, selisih):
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


KOLOM_PESANAN = ["id_pesanan", "antrean", "id_pembeli", "nama_pembeli",
                 "no_hp", "id_kios", "nama_kios", "item_json", "total",
                 "jam_ambil", "status", "waktu", "rating"]


class Pesanan:
    def __init__(self, id_pesanan, id_pembeli, nama_pembeli, no_hp, id_kios,
                 nama_kios, item, jam_ambil, status=MENUNGGU_KONFIRMASI,
                 antrean=0, waktu=None, rating=0):
        self.id_pesanan = id_pesanan
        self.antrean = antrean
        self.id_pembeli = id_pembeli
        self.nama_pembeli = nama_pembeli
        self.no_hp = no_hp
        self.id_kios = id_kios
        self.nama_kios = nama_kios
        self.item = item
        if jam_ambil == "Ambil sekarang":
            jam_ambil = AMBIL_SEKARANG
        self.jam_ambil = jam_ambil
        self.status = status
        if waktu is None:
            waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.waktu = waktu
        self.rating = rating

    @property
    def total(self):
        total = 0
        for i in self.item:
            total += i.subtotal
        return total

    @property
    def tanggal(self):
        return self.waktu[:10]

    def teks_antrean(self):
        if self.antrean == 0:
            return "-"
        return f"{self.antrean:03d}"

    def ke_baris(self):
        item = [i.ke_dict() for i in self.item]
        return {"id_pesanan": self.id_pesanan, "antrean": self.antrean,
                "id_pembeli": self.id_pembeli,
                "nama_pembeli": self.nama_pembeli, "no_hp": self.no_hp,
                "id_kios": self.id_kios, "nama_kios": self.nama_kios,
                "item_json": json.dumps(item), "total": self.total,
                "jam_ambil": self.jam_ambil, "status": self.status,
                "waktu": self.waktu, "rating": self.rating}


def daftar_jam_ambil(jumlah=8):
    pilihan = [AMBIL_SEKARANG]
    sekarang = datetime.now().replace(second=0, microsecond=0)
    waktu = sekarang + timedelta(minutes=15 - sekarang.minute % 15)
    for i in range(jumlah):
        pilihan.append(waktu.strftime("%H:%M"))
        waktu += timedelta(minutes=15)
    return pilihan
