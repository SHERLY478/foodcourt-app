from datetime import date, timedelta
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from core.config import (ALUR_STATUS, DITOLAK, DIBATALKAN, JEDA_REFRESH_MS, KATEGORI_MENU,
                         MENUNGGU_BAYAR, MENUNGGU_KONFIRMASI, SELESAI, WARNA,
                         rupiah, tampil)
from core.gambar import muat_gambar
from widgets import (Banner, ChipKategori, Halaman, KolomSandi, NavbarPil,
                     font, galat, gambar_ctk, info, kolom_isian, tanya,
                     tombol_garis, tombol_utama)

ITEM_NAV = [
    ("penjual_pesanan", "🧾", ""),
    ("penjual_tambah", "➕", ""),
    ("penjual_barang", "📦", ""),
    ("penjual_akun", "👤", ""),
]


class HalamanPenjual(Halaman):
    kode_nav = ""

    def kepala(self, judul, keterangan=""):
        self.banner = Banner(self, judul, keterangan)
        self.banner.pack(fill="x")

    def daftar_gulung(self):
        self.daftar = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.daftar.pack(fill="both", expand=True, padx=6, pady=(6, 0))

    def pasang_navbar(self):
        self.navbar = NavbarPil(self, ITEM_NAV, self.kode_nav, self.app.pindah)
        self.navbar.tempatkan()

    def spasi_bawah(self):
        ctk.CTkLabel(self.daftar, text="", height=90).pack()

    def teks_kosong(self, teks):
        ctk.CTkLabel(self.daftar, text=teks, font=font(14),
                     text_color=WARNA["abu"]).pack(pady=40)


class PesananPenjual(HalamanPenjual):
    judul = "Orders"
    kode_nav = "penjual_pesanan"

    def bangun(self):
        self.id_after = None
        self.tanda = None
        self.kepala("Orders", self.app.pengguna.nama)
        ctk.CTkLabel(self.banner.isi, text="Today's revenue", font=font(12),
                     text_color=WARNA["pucat"], anchor="w").pack(fill="x")
        self.label_omzet = ctk.CTkLabel(self.banner.isi, text="",
                                        font=font(26, True),
                                        text_color=WARNA["putih"], anchor="w")
        self.label_omzet.pack(fill="x")
        self.daftar_gulung()
        self.pasang_navbar()
        self.segarkan()

    def segarkan(self):
        self.id_after = self.after(JEDA_REFRESH_MS, self.segarkan)
        self.tampilkan()

    def tutup(self):
        if self.id_after is not None:
            self.after_cancel(self.id_after)

    def tampilkan(self, paksa=False):
        id_kios = self.app.pengguna.id_kios
        self.label_omzet.configure(text=rupiah(self.db.omzet_hari_ini(id_kios)))
        pesanan = self.db.pesanan_kios(id_kios)
        tanda = [(p.id_pesanan, p.status, p.rating) for p in pesanan]
        if tanda == self.tanda and not paksa:
            return
        self.tanda = tanda
        for isi in self.daftar.winfo_children():
            isi.destroy()
        if len(pesanan) == 0:
            self.teks_kosong("No orders yet")
        for p in pesanan:
            self.kartu_pesanan(p)
        self.spasi_bawah()

    def kartu_pesanan(self, p):
        kartu = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=20)
        kartu.pack(fill="x", padx=6, pady=6)

        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=14, pady=(12, 0))
        ctk.CTkLabel(atas, text=f"Queue {p.teks_antrean()}  •  {p.id_pesanan}",
                     font=font(15, True), text_color=WARNA["tua"]
                     ).pack(side="left")
        warna = WARNA["utama"]
        if p.status in (SELESAI, DITOLAK, DIBATALKAN):
            warna = WARNA["abu"]
        ctk.CTkLabel(atas, text=tampil(p.status), font=font(12, True),
                     text_color=warna).pack(side="right")

        pembeli = p.nama_pembeli
        if p.no_hp != "":
            pembeli += " (" + p.no_hp + ")"
        ctk.CTkLabel(kartu, text=f"{pembeli}  •  Pickup: {p.jam_ambil}",
                     font=font(12), text_color=WARNA["abu"], anchor="w"
                     ).pack(fill="x", padx=14)

        isi = ""
        for i in p.item:
            isi += f"{i.jumlah}x {i.nama}  -  {rupiah(i.subtotal)}\n"
            if i.catatan != "":
                isi += f"     Note: {i.catatan}\n"
        ctk.CTkLabel(kartu, text=isi.strip(), font=font(13),
                     text_color=WARNA["tua"], anchor="w", justify="left",
                     wraplength=300).pack(fill="x", padx=14, pady=(8, 4))
        ctk.CTkLabel(kartu, text="Total " + rupiah(p.total),
                     font=font(14, True), text_color=WARNA["utama"],
                     anchor="w").pack(fill="x", padx=14, pady=(0, 4))
        if p.rating > 0:
            bintang = "★" * p.rating + "☆" * (5 - p.rating)
            ctk.CTkLabel(kartu, text="Rating " + bintang, font=font(13),
                         text_color=WARNA["muda"], anchor="w"
                         ).pack(fill="x", padx=14)

        if p.status == MENUNGGU_KONFIRMASI:
            bawah = ctk.CTkFrame(kartu, fg_color="transparent")
            bawah.pack(fill="x", padx=14, pady=(6, 14))
            tombol_utama(bawah, "Available",
                         lambda i=p.id_pesanan: self.jawab(i, True),
                         tinggi=40, radius=10, width=150
                         ).pack(side="left", padx=(0, 8))
            tombol_garis(bawah, "Unavailable",
                         lambda i=p.id_pesanan: self.jawab(i, False),
                         tinggi=40, radius=10, width=150).pack(side="left")
        elif p.status == MENUNGGU_BAYAR:
            ctk.CTkLabel(kartu, text="Waiting for the buyer to pay via QRIS",
                         font=font(12), text_color=WARNA["abu"], anchor="w"
                         ).pack(fill="x", padx=14, pady=(2, 14))
        elif p.status in ALUR_STATUS:
            tombol_utama(kartu, "Change to " + tampil(ALUR_STATUS[p.status]),
                         lambda i=p.id_pesanan: self.naikkan(i),
                         tinggi=40, radius=10
                         ).pack(fill="x", padx=14, pady=(6, 14))
        else:
            ctk.CTkLabel(kartu, text="", height=6).pack()

    def jawab(self, id_pesanan, ada):
        berhasil, pesan = self.db.jawab_pesanan(id_pesanan, ada)
        if not berhasil:
            galat(pesan)
        self.tampilkan(True)

    def naikkan(self, id_pesanan):
        berhasil, pesan = self.db.naikkan_status(id_pesanan)
        if not berhasil:
            galat(pesan)
        self.tampilkan(True)


class TambahMenu(HalamanPenjual):
    judul = "Add Menu"
    kode_nav = "penjual_tambah"

    def bangun(self):
        self.path_foto = None
        self.kepala("Add Menu", "Post a new menu item to your  outlet")
        self.daftar_gulung()

        self.kolom_nama = kolom_isian(self.daftar, "Menu name")
        self.kolom_nama.pack(fill="x", padx=14, pady=(14, 8))
        self.kolom_harga = kolom_isian(self.daftar, "Price (numbers only, e.g. 15000)")
        self.kolom_harga.pack(fill="x", padx=14, pady=(0, 8))
        self.kolom_stok = kolom_isian(self.daftar,
                                      "Stock (leave empty if unlimited)")
        self.kolom_stok.pack(fill="x", padx=14, pady=(0, 8))

        self.kategori = ChipKategori(self.daftar, KATEGORI_MENU,
                                     KATEGORI_MENU[0], lambda nama: None)
        self.kategori.pack(anchor="w", padx=11, pady=(0, 10))

        tombol_garis(self.daftar, "Choose photo", self.pilih_foto, tinggi=44,
                     radius=10).pack(fill="x", padx=14)
        self.label_foto = ctk.CTkLabel(
            self.daftar, text="No photo yet, an illustration will be used",
            font=font(12), text_color=WARNA["abu"])
        self.label_foto.pack(pady=(6, 0))
        self.pratinjau = ctk.CTkLabel(self.daftar, text="")
        self.pratinjau.pack(pady=(0, 6))

        self.label_pesan = ctk.CTkLabel(self.daftar, text="",
                                        font=font(12, True),
                                        text_color=WARNA["utama"],
                                        wraplength=320)
        self.label_pesan.pack()
        tombol_utama(self.daftar, "Post", self.posting, tinggi=50,
                     radius=10).pack(fill="x", padx=14, pady=(4, 0))
        self.spasi_bawah()
        self.pasang_navbar()

    def pilih_foto(self):
        path = filedialog.askopenfilename(
            title="Choose menu photo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.gif")])
        if path == "":
            return
        self.path_foto = path
        self.label_foto.configure(text=Path(path).name)
        pil = muat_gambar(path, "", "Makanan", (160, 110), 16)
        self.gambar_pratinjau = ctk.CTkImage(light_image=pil, dark_image=pil,
                                             size=(160, 110))
        self.pratinjau.configure(image=self.gambar_pratinjau)

    def posting(self):
        berhasil, pesan = self.db.tambah_menu(
            self.app.pengguna.id_kios, self.kolom_nama.get(),
            self.kolom_harga.get(), self.kolom_stok.get(),
            self.kategori.aktif, self.path_foto)
        if berhasil:
            info("Success", pesan)
            self.app.pindah("penjual_tambah")
        else:
            self.label_pesan.configure(text=pesan)


class BarangPenjual(HalamanPenjual):
    judul = "Items"
    kode_nav = "penjual_barang"

    def bangun(self):
        self.gambar_daftar = []
        self.kepala("Items", "Menu list at your  outlet")
        self.daftar_gulung()
        self.pasang_navbar()
        self.tampilkan()

    def tampilkan(self):
        for isi in self.daftar.winfo_children():
            isi.destroy()
        self.gambar_daftar = []
        kios = self.db.cari_kios(self.app.pengguna.id_kios)
        if len(kios.daftar_menu) == 0:
            self.teks_kosong("No menu yet. Add one with the ➕ button")
        for menu in kios.daftar_menu:
            self.baris_menu(menu)
        self.spasi_bawah()

    def baris_menu(self, menu):
        baris = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=18)
        baris.pack(fill="x", padx=6, pady=5)
        gambar = gambar_ctk(self.db, menu.foto, menu.nama, menu.kategori,
                            (72, 72), 14)
        self.gambar_daftar.append(gambar)
        ctk.CTkLabel(baris, image=gambar, text="", fg_color="transparent"
                     ).pack(side="left", padx=10, pady=10)
        aksi = ctk.CTkFrame(baris, fg_color="transparent")
        aksi.pack(side="right", padx=10)
        tombol_garis(aksi, "Edit", lambda m=menu: self.ubah(m), tinggi=30,
                     radius=10, width=70).pack(pady=(0, 6))
        tombol_garis(aksi, "Delete", lambda m=menu: self.hapus(m), tinggi=30,
                     radius=10, width=70).pack()
        teks = ctk.CTkFrame(baris, fg_color="transparent")
        teks.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(teks, text=menu.nama, font=font(14, True),
                     text_color=WARNA["tua"], anchor="w").pack(fill="x")
        ctk.CTkLabel(teks, text=f"{tampil(menu.kategori)}  •  {rupiah(menu.harga)}",
                     font=font(12), text_color=WARNA["utama"], anchor="w"
                     ).pack(fill="x")
        ctk.CTkLabel(teks, text=menu.teks_stok(), font=font(12),
                     text_color=WARNA["abu"], anchor="w").pack(fill="x")

    def ubah(self, menu):
        harga = ctk.CTkInputDialog(
            title="Edit menu",
            text=f"New price (now {menu.harga})").get_input()
        if harga is None:
            return
        stok = ctk.CTkInputDialog(
            title="Edit menu",
            text=f"New stock ({menu.teks_stok()}). Empty = unlimited").get_input()
        if stok is None:
            return
        berhasil, pesan = self.db.ubah_menu(
            self.app.pengguna.id_kios, menu.id_menu, harga, stok)
        if not berhasil:
            galat(pesan)
        self.tampilkan()

    def hapus(self, menu):
        if tanya("Delete menu", f"Delete {menu.nama} from your  outlet?"):
            self.db.hapus_menu(self.app.pengguna.id_kios, menu.id_menu)
            self.tampilkan()


class AkunPenjual(HalamanPenjual):
    judul = "Account"
    kode_nav = "penjual_akun"

    def bangun(self):
        kios = self.app.pengguna
        self.kepala("Account", f"{kios.nama}  •  {kios.id_kios}")
        self.daftar_gulung()
        self.bagian_nama()
        self.bagian_sandi()
        self.bagian_rekap()
        tombol_garis(self.daftar, "Log out", self.app.keluar, tinggi=46,
                     radius=10).pack(fill="x", padx=14, pady=(8, 0))
        self.spasi_bawah()
        self.pasang_navbar()

    def kartu(self, judul):
        kartu = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=20)
        kartu.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(kartu, text=judul, font=font(15, True),
                     text_color=WARNA["tua"], anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 8))
        return kartu

    def bagian_nama(self):
        kartu = self.kartu("Outlet name")
        self.kolom_nama = kolom_isian(kartu, "Outlet name")
        self.kolom_nama.insert(0, self.app.pengguna.nama)
        self.kolom_nama.pack(fill="x", padx=14, pady=(0, 8))
        tombol_utama(kartu, "Save name", self.simpan_nama, tinggi=42,
                     radius=10).pack(fill="x", padx=14, pady=(0, 14))

    def simpan_nama(self):
        berhasil, pesan = self.db.ganti_nama_kios(self.app.pengguna,
                                                  self.kolom_nama.get())
        if berhasil:
            info("Success", pesan)
            self.app.pindah("penjual_akun")
        else:
            galat(pesan)

    def bagian_sandi(self):
        kartu = self.kartu("Change password")
        self.sandi_lama = KolomSandi(kartu, "Current password")
        self.sandi_lama.pack(fill="x", padx=14, pady=(0, 8))
        self.sandi_baru = KolomSandi(kartu, "New password (6 characters)")
        self.sandi_baru.pack(fill="x", padx=14, pady=(0, 8))
        tombol_utama(kartu, "Save password", self.simpan_sandi, tinggi=42,
                     radius=10).pack(fill="x", padx=14, pady=(0, 14))

    def simpan_sandi(self):
        berhasil, pesan = self.db.ganti_sandi(
            self.app.pengguna, self.sandi_lama.ambil(), self.sandi_baru.ambil())
        if berhasil:
            info("Success", pesan)
            self.sandi_lama.kosongkan()
            self.sandi_baru.kosongkan()
        else:
            galat(pesan)

    def bagian_rekap(self):
        kartu = self.kartu("Sales summary")
        ChipKategori(kartu, ("Today", "7 days", "This month"), "Today",
                     self.pilih_rentang).pack(anchor="w", padx=11, pady=(0, 8))
        baris = ctk.CTkFrame(kartu, fg_color="transparent")
        baris.pack(fill="x", padx=14, pady=(0, 8))
        self.kolom_awal = kolom_isian(baris, "From (YYYY-MM-DD)", width=150)
        self.kolom_awal.pack(side="left")
        self.kolom_akhir = kolom_isian(baris, "To (YYYY-MM-DD)", width=150)
        self.kolom_akhir.pack(side="right")
        tombol_utama(kartu, "View summary", self.lihat_rekap, tinggi=42,
                     radius=10).pack(fill="x", padx=14, pady=(0, 8))
        self.hasil_rekap = ctk.CTkLabel(kartu, text="", font=font(13),
                                        text_color=WARNA["tua"], anchor="w",
                                        justify="left", wraplength=300)
        self.hasil_rekap.pack(fill="x", padx=14, pady=(0, 14))
        self.pilih_rentang("Today")

    def isi_kolom(self, kolom, teks):
        kolom.delete(0, "end")
        kolom.insert(0, teks)

    def pilih_rentang(self, nama):
        hari_ini = date.today()
        if nama == "Today":
            awal = hari_ini
        elif nama == "7 days":
            awal = hari_ini - timedelta(days=6)
        else:
            awal = hari_ini.replace(day=1)
        self.isi_kolom(self.kolom_awal, awal.isoformat())
        self.isi_kolom(self.kolom_akhir, hari_ini.isoformat())
        self.lihat_rekap()

    def lihat_rekap(self):
        try:
            awal = date.fromisoformat(self.kolom_awal.get().strip())
            akhir = date.fromisoformat(self.kolom_akhir.get().strip())
        except ValueError:
            galat("Date format must be YYYY-MM-DD, e.g. 2026-12-09")
            return
        if awal > akhir:
            galat("The start date cannot be after the end date")
            return
        hasil = self.db.rekap_penjual(self.app.pengguna.id_kios, awal, akhir)
        teks = f"Revenue: {rupiah(hasil['omzet'])}\n"
        teks += f"Orders sold: {hasil['jumlah']}"
        for nama, porsi, uang in hasil["per_menu"]:
            teks += f"\n- {nama}: {porsi} portions, {rupiah(uang)}"
        self.hasil_rekap.configure(text=teks)
