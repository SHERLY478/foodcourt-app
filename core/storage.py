import csv
import json
import shutil
import uuid
from datetime import date
from pathlib import Path

from core import security
from core.config import (ALUR_STATUS, DIBAYAR, DITOLAK, DIBATALKAN, FILE_ADMIN, FILE_KIOS,
                         FILE_PEMBELI, FILE_PESANAN, FOLDER_DATA,
                         FOLDER_GAMBAR, ID_ADMIN, JUMLAH_KIOS, KATEGORI_MENU,
                         KATEGORI_PENGGUNA, MENUNGGU_BAYAR,
                         MENUNGGU_KONFIRMASI, PANJANG_NAMA_KIOS,
                         PANJANG_SANDI, SANDI_AWAL_ADMIN, SANDI_AWAL_PEMBELI,
                         SELESAI, STATUS_TERJUAL)
from core.models import (Admin, ItemKeranjang, KOLOM_PESANAN, Kios, Menu,
                         Pembeli, Pesanan, Tamu)

EKSTENSI_FOTO = (".png", ".jpg", ".jpeg", ".webp", ".gif")


def baca_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def tulis_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def urutkan_hitungan(hitungan):
    daftar = list(hitungan.items())
    daftar.sort(key=lambda pasangan: pasangan[1], reverse=True)
    return daftar


class Penyimpanan:
    def __init__(self, folder_data=FOLDER_DATA, folder_gambar=FOLDER_GAMBAR):
        self.folder_data = Path(folder_data)
        self.folder_gambar = Path(folder_gambar)
        self.f_kios = self.folder_data / FILE_KIOS
        self.f_admin = self.folder_data / FILE_ADMIN
        self.f_pembeli = self.folder_data / FILE_PEMBELI
        self.f_pesanan = self.folder_data / FILE_PESANAN
        self.siapkan()

    def siapkan(self):
        self.folder_data.mkdir(parents=True, exist_ok=True)
        self.folder_gambar.mkdir(parents=True, exist_ok=True)
        if not self.f_kios.exists():
            semua = []
            for n in range(1, JUMLAH_KIOS + 1):
                sandi = security.hash_sandi(f"kios{n:02d}")
                semua.append(Kios(f"K{n:02d}", f"Kios {n:02d}", sandi))
            self.simpan_semua_kios(semua)
        if not self.f_admin.exists():
            admin = Admin(ID_ADMIN, "Admin Unesa",
                          security.hash_sandi(SANDI_AWAL_ADMIN))
            tulis_json(self.f_admin, {"admin": [admin.ke_dict()]})
        if not self.f_pembeli.exists():
            tulis_json(self.f_pembeli, {"pembeli": []})
        if not self.f_pesanan.exists():
            self.simpan_semua_pesanan([])

    def semua_kios(self):
        hasil = []
        for d in baca_json(self.f_kios)["kios"]:
            menu = []
            for m in d["menu"]:
                menu.append(Menu(m["id"], m["nama"], m["harga"],
                                 m["kategori"], m["stok"], m["foto"]))
            hasil.append(Kios(d["id"], d["nama"], d["sandi"], menu))
        return hasil

    def simpan_semua_kios(self, daftar_kios):
        data = [k.ke_dict() for k in daftar_kios]
        tulis_json(self.f_kios, {"kios": data})

    def cari_kios(self, id_kios):
        for k in self.semua_kios():
            if k.id_kios == id_kios:
                return k
        return None

    def simpan_foto(self, path_sumber):
        path_sumber = Path(path_sumber)
        ekstensi = path_sumber.suffix.lower()
        if ekstensi not in EKSTENSI_FOTO:
            raise ValueError("Photo format must be PNG, JPG, JPEG, WEBP, or GIF")
        nama_baru = uuid.uuid4().hex[:10] + ekstensi
        shutil.copy(path_sumber, self.folder_gambar / nama_baru)
        return nama_baru

    def path_foto(self, nama_file):
        if not nama_file:
            return None
        path = self.folder_gambar / nama_file
        if path.exists():
            return path
        return None

    def tambah_menu(self, id_kios, nama, harga_teks, stok_teks, kategori,
                    path_foto=None):
        nama = nama.strip()
        if nama == "":
            return False, "Menu name is required"
        if not harga_teks.strip().isdecimal() or int(harga_teks) <= 0:
            return False, "Price must be a number greater than 0"
        stok = None
        if stok_teks.strip() != "":
            if not stok_teks.strip().isdecimal():
                return False, "Stock must be a number (or leave empty)"
            stok = int(stok_teks)
        if kategori not in KATEGORI_MENU:
            return False, "Choose a menu category"
        foto = None
        if path_foto:
            try:
                foto = self.simpan_foto(path_foto)
            except (ValueError, OSError) as galat:
                return False, str(galat)
        menu = Menu("M" + uuid.uuid4().hex[:6], nama, int(harga_teks),
                    kategori, stok, foto)
        semua = self.semua_kios()
        for k in semua:
            if k.id_kios == id_kios:
                k.daftar_menu.append(menu)
                self.simpan_semua_kios(semua)
                return True, "Menu posted successfully"
        return False, "Outlet not found"

    def ganti_nama_kios(self, kios, nama_baru):
        nama_baru = nama_baru.strip()
        if nama_baru == "":
            return False, "Outlet name is required"
        if len(nama_baru) > PANJANG_NAMA_KIOS:
            return False, f"Outlet name must be at most {PANJANG_NAMA_KIOS} characters"
        semua = self.semua_kios()
        for k in semua:
            if k.id_kios == kios.id_kios:
                k.nama = nama_baru
                self.simpan_semua_kios(semua)
                kios.nama = nama_baru
                return True, "Outlet name changed successfully"
        return False, "Outlet not found"

    def ubah_menu(self, id_kios, id_menu, harga, stok):
        harga, stok = harga.strip(), stok.strip()
        if not harga.isdecimal() or int(harga) <= 0:
            return False, "Price must be a number greater than 0"
        if stok != "" and not stok.isdecimal():
            return False, "Stock must be a number (or leave empty)"
        semua = self.semua_kios()
        for k in semua:
            if k.id_kios == id_kios:
                menu = k.cari_menu(id_menu)
                if menu is not None:
                    menu.harga = int(harga)
                    menu.stok = int(stok) if stok else None
                    self.simpan_semua_kios(semua)
                    return True, "Menu updated"
        return False, "Menu not found"

    def hapus_menu(self, id_kios, id_menu):
        semua = self.semua_kios()
        for k in semua:
            if k.id_kios == id_kios:
                sisa = []
                for m in k.daftar_menu:
                    if m.id_menu != id_menu:
                        sisa.append(m)
                k.daftar_menu = sisa
        self.simpan_semua_kios(semua)

    def semua_pembeli(self):
        hasil = []
        for d in baca_json(self.f_pembeli)["pembeli"]:
            hasil.append(Pembeli(d["id"], d["nama"], d["kategori"], d["sandi"]))
        return hasil

    def simpan_semua_pembeli(self, daftar):
        data = [p.ke_dict() for p in daftar]
        tulis_json(self.f_pembeli, {"pembeli": data})

    def daftar_pembeli(self, nama, kategori, id_teks, sandi):
        nama = nama.strip()
        id_teks = id_teks.strip()
        if nama == "":
            return False, "Name is required"
        if kategori not in KATEGORI_PENGGUNA:
            return False, "Choose a user category"
        benar, pesan = security.validasi_id_pembeli(kategori, id_teks)
        if not benar:
            return False, pesan
        if len(sandi) != PANJANG_SANDI:
            return False, f"Password must be {PANJANG_SANDI} characters"
        daftar = self.semua_pembeli()
        for p in daftar:
            if p.id_pengguna == id_teks:
                return False, "ID is already registered"
        daftar.append(Pembeli(id_teks, nama, kategori,
                              security.hash_sandi(sandi)))
        self.simpan_semua_pembeli(daftar)
        return True, "Account registered successfully"

    def reset_sandi_pembeli(self, id_pembeli):
        daftar = self.semua_pembeli()
        for p in daftar:
            if p.id_pengguna == id_pembeli:
                p.sandi_hash = security.hash_sandi(SANDI_AWAL_PEMBELI)
                self.simpan_semua_pembeli(daftar)
                return True
        return False

    def cari_admin(self, id_admin):
        for d in baca_json(self.f_admin)["admin"]:
            if d["id"] == id_admin:
                return Admin(d["id"], d["nama"], d["sandi"])
        return None

    def cari_pembeli(self, id_pembeli):
        for p in self.semua_pembeli():
            if p.id_pengguna == id_pembeli:
                return p
        return None

    def masuk(self, id_teks, sandi):
        id_teks = security.normalisasi_id(id_teks)
        if id_teks == "":
            return None, "ID is required"
        peran = security.deteksi_peran(id_teks)
        if peran is None:
            return None, "Unrecognized ID format"
        if peran == "admin":
            akun = self.cari_admin(id_teks)
        elif peran == "penjual":
            akun = self.cari_kios(id_teks)
        else:
            akun = self.cari_pembeli(id_teks)
        if akun is None:
            return None, "ID is not registered"
        if not security.cek_sandi(sandi, akun.sandi_hash):
            return None, "Wrong password"
        return akun, "Logged in successfully"

    def masuk_tamu(self, nama, no_hp):
        nama = nama.strip()
        no_hp = no_hp.strip()
        if nama == "":
            return None, "Name is required"
        if not security.hanya_angka(no_hp) or not 10 <= len(no_hp) <= 14:
            return None, "Phone number must be 10 to 14 digits"
        return Tamu(nama, no_hp), "Logged in as guest"

    def ganti_sandi(self, pengguna, sandi_lama, sandi_baru):
        if not security.cek_sandi(sandi_lama, pengguna.sandi_hash):
            return False, "Current password is wrong"
        if len(sandi_baru) != PANJANG_SANDI:
            return False, f"New password must be {PANJANG_SANDI} characters"
        baru = security.hash_sandi(sandi_baru)
        if pengguna.peran == "penjual":
            semua = self.semua_kios()
            for k in semua:
                if k.id_kios == pengguna.id_pengguna:
                    k.sandi_hash = baru
            self.simpan_semua_kios(semua)
        elif pengguna.peran == "admin":
            data = baca_json(self.f_admin)
            for d in data["admin"]:
                if d["id"] == pengguna.id_pengguna:
                    d["sandi"] = baru
            tulis_json(self.f_admin, data)
        else:
            return False, "This role has no password"
        pengguna.sandi_hash = baru
        return True, "Password changed successfully"

    def semua_pesanan(self):
        hasil = []
        with open(self.f_pesanan, "r", newline="", encoding="utf-8") as f:
            for b in csv.DictReader(f):
                item = []
                for d in json.loads(b["item_json"]):
                    item.append(ItemKeranjang(d["id"], d["nama"], d["harga"],
                                              d["jumlah"], d["catatan"]))
                hasil.append(Pesanan(
                    b["id_pesanan"], b["id_pembeli"], b["nama_pembeli"],
                    b["no_hp"], b["id_kios"], b["nama_kios"], item,
                    b["jam_ambil"], b["status"], int(b["antrean"]),
                    b["waktu"], int(b["rating"])))
        return hasil

    def simpan_semua_pesanan(self, daftar_pesanan):
        with open(self.f_pesanan, "w", newline="", encoding="utf-8") as f:
            penulis = csv.DictWriter(f, fieldnames=KOLOM_PESANAN)
            penulis.writeheader()
            for p in daftar_pesanan:
                penulis.writerow(p.ke_baris())

    def cari_pesanan(self, id_pesanan):
        for p in self.semua_pesanan():
            if p.id_pesanan == id_pesanan:
                return p
        return None

    def pesanan_pembeli(self, id_pembeli):
        hasil = []
        for p in self.semua_pesanan():
            if p.id_pembeli == id_pembeli:
                hasil.append(p)
        hasil.sort(key=lambda p: p.waktu, reverse=True)
        return hasil

    def pesanan_kios(self, id_kios):
        hasil = []
        for p in self.semua_pesanan():
            if p.id_kios == id_kios:
                hasil.append(p)
        hasil.sort(key=lambda p: p.waktu, reverse=True)
        return hasil

    def buat_pesanan(self, pengguna, keranjang, jam_ambil):
        if keranjang.kosong:
            return None, "Your cart is empty"
        kios = self.cari_kios(keranjang.id_kios)
        if kios is None:
            return None, "Outlet not found"
        item = []
        for i in keranjang.item:
            menu = kios.cari_menu(i.id_menu)
            if menu is None:
                return None, f"{i.nama} is no longer available"
            item.append(ItemKeranjang(menu.id_menu, menu.nama, menu.harga,
                                      i.jumlah, i.catatan))
        semua = self.semua_pesanan()
        nomor = len(semua) + 1
        no_hp = ""
        if pengguna.peran == "tamu":
            no_hp = pengguna.no_hp
        pesanan = Pesanan(f"P{nomor:04d}", pengguna.id_pengguna,
                          pengguna.nama, no_hp, kios.id_kios, kios.nama,
                          item, jam_ambil)
        semua.append(pesanan)
        self.simpan_semua_pesanan(semua)
        return pesanan, "Order sent to the seller"

    def ambil_pesanan(self, semua, id_pesanan):
        for p in semua:
            if p.id_pesanan == id_pesanan:
                return p
        return None

    def jawab_pesanan(self, id_pesanan, ada):
        semua = self.semua_pesanan()
        pesanan = self.ambil_pesanan(semua, id_pesanan)
        if pesanan is None:
            return False, "Order not found"
        if pesanan.status != MENUNGGU_KONFIRMASI:
            return False, "This order has already been answered"
        if not ada:
            pesanan.status = DITOLAK
            self.simpan_semua_pesanan(semua)
            return True, "Order rejected"

        semua_kios = self.semua_kios()
        kios = None
        for k in semua_kios:
            if k.id_kios == pesanan.id_kios:
                kios = k
        if kios is None:
            return False, "Outlet not found"
        for i in pesanan.item:
            menu = kios.cari_menu(i.id_menu)
            if menu is None:
                return False, f"{i.nama} has been deleted"
            if menu.stok is not None and menu.stok < i.jumlah:
                return False, f"Only {menu.stok} of {i.nama} left"
        for i in pesanan.item:
            menu = kios.cari_menu(i.id_menu)
            if menu.stok is not None:
                menu.stok -= i.jumlah
        self.simpan_semua_kios(semua_kios)

        antrean_terakhir = 0
        for p in semua:
            if p.id_kios == pesanan.id_kios and p.tanggal == pesanan.tanggal:
                if p.antrean > antrean_terakhir:
                    antrean_terakhir = p.antrean
        pesanan.antrean = antrean_terakhir + 1
        pesanan.status = MENUNGGU_BAYAR
        self.simpan_semua_pesanan(semua)
        return True, f"Order received, queue {pesanan.teks_antrean()}"

    def batalkan_pesanan(self, id_pesanan):
        semua = self.semua_pesanan()
        pesanan = self.ambil_pesanan(semua, id_pesanan)
        if pesanan is None:
            return False, "Order not found"
        if pesanan.status not in (MENUNGGU_KONFIRMASI, MENUNGGU_BAYAR):
            return False, "This order can no longer be cancelled"
        if pesanan.status == MENUNGGU_BAYAR:
            semua_kios = self.semua_kios()
            for k in semua_kios:
                if k.id_kios == pesanan.id_kios:
                    for i in pesanan.item:
                        menu = k.cari_menu(i.id_menu)
                        if menu is not None and menu.stok is not None:
                            menu.stok += i.jumlah
            self.simpan_semua_kios(semua_kios)
        pesanan.status = DIBATALKAN
        self.simpan_semua_pesanan(semua)
        return True, "Order cancelled"
    
    def tandai_dibayar(self, id_pesanan):
        semua = self.semua_pesanan()
        pesanan = self.ambil_pesanan(semua, id_pesanan)
        if pesanan is None:
            return False, "Order not found"
        if pesanan.status != MENUNGGU_BAYAR:
            return False, "This order cannot be paid yet"
        pesanan.status = DIBAYAR
        self.simpan_semua_pesanan(semua)
        return True, "Payment recorded"

    def naikkan_status(self, id_pesanan):
        semua = self.semua_pesanan()
        pesanan = self.ambil_pesanan(semua, id_pesanan)
        if pesanan is None:
            return False, "Order not found"
        if pesanan.status not in ALUR_STATUS:
            return False, "Status cannot be advanced"
        pesanan.status = ALUR_STATUS[pesanan.status]
        self.simpan_semua_pesanan(semua)
        return True, pesanan.status

    def beri_rating(self, id_pesanan, bintang):
        semua = self.semua_pesanan()
        pesanan = self.ambil_pesanan(semua, id_pesanan)
        if pesanan is None:
            return False, "Order not found"
        if pesanan.status != SELESAI:
            return False, "Order is not completed yet"
        if bintang < 1 or bintang > 5:
            return False, "Rating must be 1 to 5"
        pesanan.rating = bintang
        self.simpan_semua_pesanan(semua)
        return True, "Thank you for your rating"

    def pesanan_terjual(self, daftar):
        hasil = []
        for p in daftar:
            if p.status in STATUS_TERJUAL:
                hasil.append(p)
        return hasil

    def menu_terlaris(self, jumlah=5, id_kios=None):
        hitungan = {}
        for p in self.pesanan_terjual(self.semua_pesanan()):
            if id_kios and p.id_kios != id_kios:
                continue
            for i in p.item:
                hitungan[i.nama] = hitungan.get(i.nama, 0) + i.jumlah
        return urutkan_hitungan(hitungan)[:jumlah]

    def menu_populer(self, jumlah=3):
        hitungan = {}
        for p in self.pesanan_terjual(self.semua_pesanan()):
            for i in p.item:
                kunci = (p.id_kios, i.id_menu)
                hitungan[kunci] = hitungan.get(kunci, 0) + i.jumlah
        hasil = []
        for (id_kios, id_menu), _ in urutkan_hitungan(hitungan):
            kios = self.cari_kios(id_kios)
            if kios is None:
                continue
            menu = kios.cari_menu(id_menu)
            if menu is not None:
                hasil.append((menu, kios))
            if len(hasil) == jumlah:
                break
        return hasil

    def ringkasan_admin(self):
        semua = self.semua_pesanan()
        terjual = self.pesanan_terjual(semua)
        total_penjualan = 0
        for p in terjual:
            total_penjualan += p.total
        menunggu = 0
        selesai = 0
        ditolak = 0
        for p in semua:
            if p.status in (MENUNGGU_KONFIRMASI, MENUNGGU_BAYAR):
                menunggu += 1
            elif p.status == SELESAI:
                selesai += 1
            elif p.status == DITOLAK:
                ditolak += 1
        return {"total_penjualan": total_penjualan,
                "jumlah_pesanan": len(semua), "menunggu": menunggu,
                "selesai": selesai, "ditolak": ditolak,
                "terlaris": self.menu_terlaris(5)}

    def rekap_per_kios(self):
        terjual = self.pesanan_terjual(self.semua_pesanan())
        hasil = []
        for k in self.semua_kios():
            omzet = 0
            jumlah = 0
            for p in terjual:
                if p.id_kios == k.id_kios:
                    omzet += p.total
                    jumlah += 1
            hasil.append((k, omzet, jumlah))
        return hasil

    def rekap_penjual(self, id_kios, tgl_awal, tgl_akhir):
        awal = tgl_awal.isoformat()
        akhir = tgl_akhir.isoformat()
        omzet = 0
        jumlah = 0
        porsi = {}
        uang = {}
        for p in self.pesanan_terjual(self.pesanan_kios(id_kios)):
            if p.tanggal < awal or p.tanggal > akhir:
                continue
            omzet += p.total
            jumlah += 1
            for i in p.item:
                porsi[i.nama] = porsi.get(i.nama, 0) + i.jumlah
                uang[i.nama] = uang.get(i.nama, 0) + i.subtotal
        per_menu = []
        for nama, banyak in urutkan_hitungan(porsi):
            per_menu.append((nama, banyak, uang[nama]))
        return {"omzet": omzet, "jumlah": jumlah, "per_menu": per_menu}

    def omzet_hari_ini(self, id_kios):
        hari = date.today()
        return self.rekap_penjual(id_kios, hari, hari)["omzet"]
