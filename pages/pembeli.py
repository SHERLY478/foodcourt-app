from tkinter import filedialog

import customtkinter as ctk

from core.config import (AMBIL_SEKARANG, DITOLAK, DIBATALKAN, JEDA_REFRESH_MS,
                         KATEGORI_MENU, MENUNGGU_BAYAR, MENUNGGU_KONFIRMASI,
                         SELESAI, SIAP, WARNA, rupiah, tampil)
from core.gambar import buat_qr, buat_struk
from core.models import daftar_jam_ambil
from widgets import (Banner, BannerKios, ChipKategori, Halaman, KartuKios,
                     KartuMenu, NavbarPil, font, galat, gambar_ctk, ikat_klik,
                     info, kolom_isian, tanya, tombol_bulat, tombol_garis,
                     tombol_utama)

ITEM_NAV = [
    ("beranda", "🏠", "Home"),
    ("keranjang", "🛒", "Cart"),
    ("pesanan_saya", "🧾", "Orders"),
    ("keluar", "🚪", "Log out"),
]


def warna_status(status):
    if status in (SELESAI, DITOLAK, DIBATALKAN):
        return WARNA["abu"]
    return WARNA["utama"]


def teks_item(daftar_item):
    teks = ""
    for i in daftar_item:
        teks += f"{i.jumlah}x {i.nama}  -  {rupiah(i.subtotal)}\n"
        if i.catatan != "":
            teks += f"     Note: {i.catatan}\n"
    return teks.strip()


def baris_info(induk, kiri, kanan):
    baris = ctk.CTkFrame(induk, fg_color="transparent")
    baris.pack(fill="x", padx=14, pady=2)
    ctk.CTkLabel(baris, text=kiri, font=font(13),
                 text_color=WARNA["abu"]).pack(side="left")
    ctk.CTkLabel(baris, text=kanan, font=font(13, True),
                 text_color=WARNA["tua"]).pack(side="right")


class HalamanPembeli(Halaman):
    kode_nav = ""
    id_after = None
    tanda = None

    def kepala(self, judul, keterangan=""):
        self.banner = Banner(self, judul, keterangan)
        self.banner.pack(fill="x")

    def daftar_gulung(self):
        self.daftar = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.daftar.pack(fill="both", expand=True, padx=6, pady=(6, 0))

    def pasang_navbar(self):
        self.navbar = NavbarPil(self, ITEM_NAV, self.kode_nav, self.ke)
        self.navbar.tempatkan()

    def ke(self, kode):
        if kode == "keluar":
            if tanya("Log out", "Are you sure you want to log out?"):
                self.app.keluar()
        else:
            self.app.pindah(kode)

    def pasang_strip(self):
        self.strip = ctk.CTkButton(
            self, text="", width=340, height=44, corner_radius=22,
            fg_color=WARNA["gelap"], hover_color=WARNA["merah"],
            text_color=WARNA["putih"], font=font(13, True),
            command=lambda: self.app.pindah("keranjang"))
        self.perbarui_strip()

    def perbarui_strip(self):
        keranjang = self.app.keranjang
        if keranjang.kosong:
            self.strip.place_forget()
            return
        teks = (f"🛒  {keranjang.jumlah_total} item  •  "
                f"{rupiah(keranjang.total)}  •  View cart")
        self.strip.configure(text=teks)
        self.strip.place(relx=0.5, rely=1.0, y=-98, anchor="s")

    def kosongkan_daftar(self):
        for isi in self.daftar.winfo_children():
            isi.destroy()

    def spasi_bawah(self, tinggi=150):
        ctk.CTkLabel(self.daftar, text="", height=tinggi).pack()

    def teks_kosong(self, teks):
        ctk.CTkLabel(self.daftar, text=teks, font=font(14),
                     text_color=WARNA["abu"]).pack(pady=40)

    def kartu(self, judul=""):
        kartu = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=20)
        kartu.pack(fill="x", padx=6, pady=6)
        if judul != "":
            ctk.CTkLabel(kartu, text=judul, font=font(15, True),
                         text_color=WARNA["tua"], anchor="w"
                         ).pack(fill="x", padx=14, pady=(12, 8))
        return kartu

    def kartu_teks(self, judul, isi):
        kartu = self.kartu(judul)
        ctk.CTkLabel(kartu, text=isi, font=font(13), text_color=WARNA["tua"],
                     anchor="w", justify="left", wraplength=300
                     ).pack(fill="x", padx=14, pady=(0, 14))
        return kartu

    def mulai(self):
        self.segarkan()

    def segarkan(self):
        self.id_after = self.after(JEDA_REFRESH_MS, self.segarkan)
        self.tampilkan()

    def tampilkan(self):
        pass

    def tutup(self):
        if self.id_after is not None:
            self.after_cancel(self.id_after)


class Beranda(HalamanPembeli):
    judul = "Home"
    kode_nav = "beranda"

    def bangun(self):
        nama_depan = self.app.pengguna.nama.split()[0]
        self.kepala(f"Hi, {nama_depan}", "What would you like to eat today?")
        self.kolom_cari = kolom_isian(self.banner.isi, "Search outlet or menu")
        self.kolom_cari.pack(fill="x")
        self.kolom_cari.bind("<KeyRelease>", lambda event: self.tampilkan())
        self.daftar_gulung()
        self.gambar_daftar = []
        self.pasang_strip()
        self.pasang_navbar()
        self.tampilkan()

    def tampilkan(self):
        kata = self.kolom_cari.get().strip().lower()
        if kata == self.tanda:
            return
        self.tanda = kata
        self.kosongkan_daftar()
        self.gambar_daftar = []
        semua_kios = self.db.semua_kios()
        if kata == "":
            self.tampil_beranda(semua_kios)
        else:
            self.tampil_hasil(semua_kios, kata)
        self.spasi_bawah()

    def judul_bagian(self, teks):
        ctk.CTkLabel(self.daftar, text=teks, font=font(17, True),
                     text_color=WARNA["tua"], anchor="w"
                     ).pack(fill="x", padx=10, pady=(12, 4))

    def tampil_beranda(self, semua_kios):
        self.judul_bagian("Popular Menu")
        populer = self.db.menu_populer(3)
        if len(populer) == 0:
            kartu = self.kartu()
            ctk.CTkLabel(kartu, text="No popular menu yet", font=font(13),
                         text_color=WARNA["abu"]).pack(pady=22)
        else:
            baris = ctk.CTkFrame(self.daftar, fg_color="transparent")
            baris.pack(fill="x", padx=2)
            for menu, kios in populer:
                self.kartu_populer(baris, menu, kios)
        self.judul_bagian("Outlets")
        for kios in semua_kios:
            KartuKios(self.daftar, self.db, kios, self.buka_kios,
                      lebar=330).pack(padx=8, pady=6)

    def kartu_populer(self, induk, menu, kios):
        kartu = ctk.CTkFrame(induk, fg_color=WARNA["putih"], corner_radius=18)
        kartu.pack(side="left", expand=True, fill="x", padx=4)
        gambar = gambar_ctk(self.db, menu.foto, menu.nama, menu.kategori,
                            (100, 76), 14)
        self.gambar_daftar.append(gambar)
        ctk.CTkLabel(kartu, image=gambar, text="").pack(padx=6, pady=(6, 2))
        ctk.CTkLabel(kartu, text=menu.nama, font=font(12, True),
                     text_color=WARNA["tua"], wraplength=100
                     ).pack(padx=6)
        ctk.CTkLabel(kartu, text=rupiah(menu.harga), font=font(12),
                     text_color=WARNA["utama"]).pack(padx=6, pady=(0, 8))
        ikat_klik(kartu, lambda: self.buka_kios(kios, menu.kategori))

    def tampil_hasil(self, semua_kios, kata):
        kios_cocok = []
        menu_cocok = []
        for kios in semua_kios:
            if kata in kios.nama.lower() or kata in kios.id_kios.lower():
                kios_cocok.append(kios)
            for menu in kios.daftar_menu:
                if kata in menu.nama.lower():
                    menu_cocok.append((menu, kios))
        if len(kios_cocok) == 0 and len(menu_cocok) == 0:
            self.teks_kosong("No matching outlet or menu items")
        if len(kios_cocok) > 0:
            self.judul_bagian("Outlets")
            for kios in kios_cocok:
                KartuKios(self.daftar, self.db, kios, self.buka_kios,
                          lebar=330).pack(padx=8, pady=6)
        if len(menu_cocok) > 0:
            self.judul_bagian("Menu")
            for menu, kios in menu_cocok:
                self.baris_menu(menu, kios)

    def baris_menu(self, menu, kios):
        baris = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=18)
        baris.pack(fill="x", padx=6, pady=5)
        gambar = gambar_ctk(self.db, menu.foto, menu.nama, menu.kategori,
                            (60, 60), 12)
        self.gambar_daftar.append(gambar)
        ctk.CTkLabel(baris, image=gambar, text="").pack(side="left", padx=10,
                                                         pady=10)
        teks = ctk.CTkFrame(baris, fg_color="transparent")
        teks.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(teks, text=menu.nama, font=font(14, True),
                     text_color=WARNA["tua"], anchor="w").pack(fill="x")
        ctk.CTkLabel(teks, text=f"{rupiah(menu.harga)}  •  {kios.nama}",
                     font=font(12), text_color=WARNA["abu"], anchor="w"
                     ).pack(fill="x")
        ikat_klik(baris, lambda: self.buka_kios(kios, menu.kategori))

    def buka_kios(self, kios, kategori=KATEGORI_MENU[0]):
        self.app.pindah("menu_kios", id_kios=kios.id_kios, kategori=kategori)


class MenuKios(HalamanPembeli):
    judul = "Outlet Menu"
    kode_nav = "beranda"

    def bangun(self):
        self.kios = self.db.cari_kios(self.param["id_kios"])
        banner = BannerKios(self, self.db, self.kios,
                            kembali=lambda: self.app.pindah("beranda"))
        banner.pack(padx=16, pady=(14, 8))
        awal = self.param.get("kategori", KATEGORI_MENU[0])
        self.kategori = ChipKategori(self, KATEGORI_MENU, awal,
                                     self.pilih_kategori)
        self.kategori.pack(anchor="w", padx=14, pady=(0, 6))
        self.daftar_gulung()
        self.daftar.grid_columnconfigure((0, 1), weight=1)
        self.pasang_strip()
        self.pasang_navbar()
        self.tampilkan()

    def pilih_kategori(self, nama):
        self.tampilkan()

    def tampilkan(self):
        self.kosongkan_daftar()
        self.kios = self.db.cari_kios(self.kios.id_kios)
        daftar_menu = self.kios.menu_kategori(self.kategori.aktif)
        if len(daftar_menu) == 0:
            ctk.CTkLabel(self.daftar, text="No menu in this category yet",
                         font=font(14), text_color=WARNA["abu"]
                         ).grid(row=0, column=0, columnspan=2, pady=40)
        nomor = 0
        for menu in daftar_menu:
            KartuMenu(self.daftar, self.db, menu, self.tambah
                      ).grid(row=nomor // 2, column=nomor % 2, padx=5, pady=5)
            nomor += 1
        ctk.CTkLabel(self.daftar, text="", height=150
                     ).grid(row=nomor // 2 + 1, column=0, columnspan=2)

    def tambah(self, menu):
        keranjang = self.app.keranjang
        if keranjang.dari_kios_lain(self.kios.id_kios):
            pesan = (f"Your cart has items from {keranjang.nama_kios}. "
                     f"Clear it and switch to {self.kios.nama}?")
            if not tanya("Switch outlet?", pesan):
                return
            keranjang.kosongkan()
        berhasil, pesan = keranjang.tambah(self.kios, menu)
        if not berhasil:
            galat(pesan)
        self.perbarui_strip()


class KeranjangHalaman(HalamanPembeli):
    judul = "Cart"
    kode_nav = "keranjang"

    def bangun(self):
        keranjang = self.app.keranjang
        self.jam = self.param.get("jam_ambil", AMBIL_SEKARANG)
        if self.jam not in daftar_jam_ambil():
            self.jam = AMBIL_SEKARANG
        if keranjang.kosong:
            self.kepala("Cart", "No orders yet")
            ctk.CTkLabel(self, text="Your cart is empty", font=font(15),
                         text_color=WARNA["abu"]).pack(pady=(120, 12))
            tombol_utama(self, "Browse outlet",
                         lambda: self.app.pindah("beranda"), width=200).pack()
            self.pasang_navbar()
            return
        self.kepala("Cart", keranjang.nama_kios)

        panel = ctk.CTkFrame(self, fg_color=WARNA["putih"], corner_radius=24)
        panel.pack(side="bottom", fill="x", padx=10, pady=(0, 92))
        baris = ctk.CTkFrame(panel, fg_color="transparent")
        baris.pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(baris, text="Pickup time", font=font(14, True),
                     text_color=WARNA["tua"]).pack(side="left")
        self.pilih_jam = ctk.CTkOptionMenu(
            baris, values=daftar_jam_ambil(), command=self.ganti_jam,
            width=150, fg_color=WARNA["pucat"], button_color=WARNA["utama"],
            button_hover_color=WARNA["merah"], text_color=WARNA["tua"],
            dropdown_fg_color=WARNA["putih"],
            dropdown_text_color=WARNA["tua"],
            dropdown_hover_color=WARNA["pucat"])
        self.pilih_jam.pack(side="right")
        self.pilih_jam.set(self.jam)
        baris = ctk.CTkFrame(panel, fg_color="transparent")
        baris.pack(fill="x", padx=16, pady=(8, 8))
        ctk.CTkLabel(baris, text="Total", font=font(14, True),
                     text_color=WARNA["tua"]).pack(side="left")
        self.label_total = ctk.CTkLabel(baris, text="", font=font(18, True),
                                        text_color=WARNA["utama"])
        self.label_total.pack(side="right")
        tombol_utama(panel, "Continue to summary", self.lanjut, tinggi=46,
                     radius=10).pack(fill="x", padx=16, pady=(0, 14))

        self.daftar_gulung()
        self.tampilkan_item()
        self.pasang_navbar()

    def ganti_jam(self, pilihan):
        self.jam = pilihan

    def lanjut(self):
        self.app.pindah("ringkasan", jam_ambil=self.jam)

    def tampilkan_item(self):
        self.kosongkan_daftar()
        for item in self.app.keranjang.item:
            self.kartu_item(item)
        self.label_total.configure(text=rupiah(self.app.keranjang.total))

    def kartu_item(self, item):
        kartu = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=18)
        kartu.pack(fill="x", padx=6, pady=5)
        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=14, pady=(12, 6))
        kiri = ctk.CTkFrame(atas, fg_color="transparent")
        kiri.pack(side="left")
        ctk.CTkLabel(kiri, text=item.nama, font=font(14, True),
                     text_color=WARNA["tua"], anchor="w").pack(fill="x")
        ctk.CTkLabel(kiri, text=rupiah(item.subtotal), font=font(13),
                     text_color=WARNA["utama"], anchor="w").pack(fill="x")
        kanan = ctk.CTkFrame(atas, fg_color="transparent")
        kanan.pack(side="right")
        tombol_bulat(kanan, "-", lambda i=item.id_menu: self.ubah(i, -1),
                     30).pack(side="left")
        ctk.CTkLabel(kanan, text=str(item.jumlah), font=font(15, True),
                     text_color=WARNA["tua"], width=34).pack(side="left")
        tombol_bulat(kanan, "+", lambda i=item.id_menu: self.ubah(i, 1),
                     30).pack(side="left")
        kolom = kolom_isian(kartu, "Note for seller (optional)")
        if item.catatan != "":
            kolom.insert(0, item.catatan)
        kolom.pack(fill="x", padx=14, pady=(0, 12))
        kolom.bind("<KeyRelease>",
                   lambda event, i=item.id_menu, k=kolom:
                   self.app.keranjang.atur_catatan(i, k.get()))

    def ubah(self, id_menu, selisih):
        keranjang = self.app.keranjang
        if selisih < 0:
            keranjang.ubah_jumlah(id_menu, -1)
        else:
            kios = self.db.cari_kios(keranjang.id_kios)
            menu = None
            if kios is not None:
                menu = kios.cari_menu(id_menu)
            if menu is None:
                galat("This menu item is no longer available")
            else:
                berhasil, pesan = keranjang.tambah(kios, menu)
                if not berhasil:
                    galat(pesan)
        if keranjang.kosong:
            self.app.pindah("keranjang")
        else:
            self.tampilkan_item()


class Ringkasan(HalamanPembeli):
    judul = "Order Summary"
    kode_nav = "keranjang"

    def bangun(self):
        keranjang = self.app.keranjang
        self.jam_ambil = self.param.get("jam_ambil", AMBIL_SEKARANG)
        if keranjang.kosong:
            self.kepala("Order Summary", "Cart is empty")
            tombol_utama(self, "Browse outlets",
                         lambda: self.app.pindah("beranda"), width=200
                         ).pack(pady=(120, 0))
            self.pasang_navbar()
            return
        self.kepala("Order Summary", keranjang.nama_kios)
        self.daftar_gulung()

        kartu = self.kartu("Your order")
        ctk.CTkLabel(kartu, text=teks_item(keranjang.item), font=font(13),
                     text_color=WARNA["tua"], anchor="w", justify="left",
                     wraplength=300).pack(fill="x", padx=14, pady=(0, 12))

        kartu = self.kartu("Detail")
        baris_info(kartu, "Ordered by", self.app.pengguna.nama)
        baris_info(kartu, "Outlet", keranjang.nama_kios)
        baris_info(kartu, "Pickup time", self.jam_ambil)
        baris_info(kartu, "Total", rupiah(keranjang.total))
        ctk.CTkLabel(kartu, text="", height=6).pack()

        tombol_utama(self.daftar, "Send to seller", self.kirim, tinggi=50,
                     radius=10).pack(fill="x", padx=10, pady=(8, 0))
        tombol_garis(self.daftar, "Edit order", lambda: self.app.pindah("keranjang"),
                     tinggi=46, radius=10).pack(fill="x", padx=10, pady=(8, 0))
        self.spasi_bawah()
        self.pasang_navbar()

    def kirim(self):
        pesanan, pesan = self.db.buat_pesanan(self.app.pengguna,
                                              self.app.keranjang,
                                              self.jam_ambil)
        if pesanan is None:
            galat(pesan)
            return
        self.app.keranjang.kosongkan()
        self.app.pindah("pembayaran", id_pesanan=pesanan.id_pesanan)


class Pembayaran(HalamanPembeli):
    judul = "Orders"
    kode_nav = "pesanan_saya"

    def bangun(self):
        self.id_pesanan = self.param["id_pesanan"]
        self.kepala("Order", self.id_pesanan)
        self.daftar_gulung()
        self.pasang_navbar()
        self.mulai()

    def tampilkan(self):
        p = self.db.cari_pesanan(self.id_pesanan)
        if p is None:
            return
        tanda = (p.status, p.rating, p.antrean)
        if tanda == self.tanda:
            return
        status_lama = None
        if self.tanda is not None:
            status_lama = self.tanda[0]
        self.tanda = tanda
        self.kosongkan_daftar()
        if p.status == MENUNGGU_KONFIRMASI:
            self.tampil_menunggu(p)
        elif p.status == DITOLAK:
            self.tampil_ditolak(p)
        elif p.status == DIBATALKAN:
            self.tampil_batal(p)
        elif p.status == MENUNGGU_BAYAR:
            self.tampil_bayar(p)
        else:
            self.tampil_rekap(p)
        self.spasi_bawah()
        if status_lama is not None and status_lama != p.status:
            self.beri_tahu(p)

    def beri_tahu(self, p):
        if p.status == MENUNGGU_BAYAR:
            info("Order received", f"Queue number {p.teks_antrean()}. "
                                     "Please pay via QRIS.")
        elif p.status == DITOLAK:
            info("Order rejected", f"Sorry, {p.nama_kios} cannot "
                                    "prepare your order.")
        elif p.status == DIBATALKAN:
            info("Order cancelled", f"Sorry, {p.nama_kios} has cancelled your order.")
        elif p.status == SIAP:
            info("Ready for pickup", f"Order {p.id_pesanan} is ready for pickup "
                                 f"at {p.nama_kios}.")

    def tampil_menunggu(self, p):
        self.kartu_teks(
            "Waiting for seller confirmation",
            f"Your order has been sent to {p.nama_kios}. The seller is "
            "checking menu availability. This page will update by itself "
            "once the seller responds.")
        kartu = self.kartu("Your order")
        ctk.CTkLabel(kartu, text=teks_item(p.item), font=font(13),
                     text_color=WARNA["tua"], anchor="w", justify="left",
                     wraplength=300).pack(fill="x", padx=14, pady=(0, 6))
        baris_info(kartu, "Pickup time", p.jam_ambil)
        baris_info(kartu, "Total", rupiah(p.total))
        ctk.CTkLabel(kartu, text="", height=8).pack()
        tombol_garis(self.daftar, "View all orders",
                     lambda: self.app.pindah("pesanan_saya"), tinggi=46,
                     radius=10).pack(fill="x", padx=10, pady=(8, 0))
        tombol_garis(self.daftar, "Cancel order",
                     lambda: self.batal(p.id_pesanan), tinggi=46,
                     radius=10).pack(fill="x", padx=10, pady=(8, 0))

    def tampil_ditolak(self, p):
        self.kartu_teks(
            "Order rejected",
            f"Sorry, {p.nama_kios} says the menu you ordered is currently "
            "unavailable. Please choose another menu item or outlet.")
        tombol_utama(self.daftar, "Back to home",
                     lambda: self.app.pindah("beranda"), tinggi=48,
                     radius=10).pack(fill="x", padx=10, pady=(8, 0))

    def batal(self, id_pesanan):
        if not tanya("Cancel order", "Cancel this order?"):
            return
        berhasil, pesan = self.db.batalkan_pesanan(id_pesanan)
        if not berhasil:
            galat(pesan)
        self.tanda = None
        self.tampilkan()

    def tampil_batal(self, p):
        self.kartu_teks("Order cancelled",
                        f"Order {p.id_pesanan} has been cancelled.")
        tombol_utama(self.daftar, "Back to home",
                     lambda: self.app.pindah("beranda"), tinggi=48,
                     radius=10).pack(fill="x", padx=10, pady=(8, 0))

    def tampil_bayar(self, p):
        kartu = self.kartu("Order received")
        ctk.CTkLabel(kartu, text="Queue number", font=font(13),
                     text_color=WARNA["abu"]).pack()
        ctk.CTkLabel(kartu, text=p.teks_antrean(), font=font(40, True),
                     text_color=WARNA["utama"]).pack()
        try:
            gambar_qr = buat_qr(f"FoodEsa-{p.id_pesanan}-{p.total}", 240)
            self.gambar_qr = ctk.CTkImage(light_image=gambar_qr,
                                          dark_image=gambar_qr,
                                          size=(200, 200))
            ctk.CTkLabel(kartu, image=self.gambar_qr, text=""
                         ).pack(pady=(8, 4))
        except ImportError:
            ctk.CTkLabel(kartu, text="The qrcode library is not installed.\n"
                                     "Run: pip install qrcode",
                         font=font(12, True), text_color=WARNA["utama"]
                         ).pack(pady=12)
        ctk.CTkLabel(kartu, text=f"Total {rupiah(p.total)}",
                     font=font(18, True), text_color=WARNA["tua"]).pack()
        ctk.CTkLabel(kartu, text="Simulated QRIS for practice, no "
                                 "real money",
                     font=font(12), text_color=WARNA["abu"]
                     ).pack(pady=(2, 10))
        tombol_utama(kartu, "I Have Paid",
                     lambda: self.bayar(p.id_pesanan), tinggi=48,
                     radius=10).pack(fill="x", padx=14, pady=(0, 14))
        tombol_garis(kartu, "Cancel order",
                     lambda: self.batal(p.id_pesanan), tinggi=44,
                     radius=10).pack(fill="x", padx=14, pady=(0, 14))
        

    def bayar(self, id_pesanan):
        berhasil, pesan = self.db.tandai_dibayar(id_pesanan)
        if not berhasil:
            galat(pesan)
        self.tanda = None
        self.tampilkan()

    def tampil_rekap(self, p):
        kartu = self.kartu("Purchase summary")
        baris_info(kartu, "Outlet", p.nama_kios)
        baris_info(kartu, "Queue no.", p.teks_antrean())
        baris_info(kartu, "Order ID", p.id_pesanan)
        baris_info(kartu, "Pickup time", p.jam_ambil)
        baris_info(kartu, "Status", tampil(p.status))
        ctk.CTkLabel(kartu, text=teks_item(p.item), font=font(13),
                     text_color=WARNA["tua"], anchor="w", justify="left",
                     wraplength=300).pack(fill="x", padx=14, pady=(10, 4))
        baris_info(kartu, "Total", rupiah(p.total))
        ctk.CTkLabel(kartu, text="Pick up your order on time and do not forget "
                                 "to show your proof of payment.",
                     font=font(13, True), text_color=WARNA["merah"],
                     wraplength=300, justify="left"
                     ).pack(fill="x", padx=14, pady=(10, 10))
        tombol_utama(kartu, "Save Receipt", lambda: self.simpan_struk(p),
                     tinggi=44, radius=10).pack(fill="x", padx=14,
                                                pady=(0, 14))
        if p.status == SELESAI:
            self.bagian_nilai(p)

    def simpan_struk(self, p):
        path = filedialog.asksaveasfilename(
            title="Save receipt", defaultextension=".png",
            initialfile=f"struk-{p.id_pesanan}.png",
            filetypes=[("PNG image", "*.png")])
        if path == "":
            return
        try:
            buat_struk(p, path)
        except OSError:
            galat("Failed to save the receipt. Try another folder.")
            return
        info("Saved", "Receipt saved at:\n" + path)

    def bagian_nilai(self, p):
        kartu = self.kartu("Rating")
        if p.rating > 0:
            bintang = "★" * p.rating + "☆" * (5 - p.rating)
            ctk.CTkLabel(kartu, text="Your rating  " + bintang,
                         font=font(15), text_color=WARNA["muda"]
                         ).pack(padx=14, pady=(0, 14))
            return
        ctk.CTkLabel(kartu, text="How was your order?", font=font(13),
                     text_color=WARNA["abu"], anchor="w"
                     ).pack(fill="x", padx=14)
        baris = ctk.CTkFrame(kartu, fg_color="transparent")
        baris.pack(padx=14, pady=(6, 14))
        for n in range(1, 6):
            ctk.CTkButton(baris, text=f"{n}★", width=52, height=38,
                          corner_radius=10, fg_color=WARNA["pucat"],
                          hover_color=WARNA["muda"], text_color=WARNA["merah"],
                          font=font(14, True),
                          command=lambda b=n: self.nilai(p.id_pesanan, b)
                          ).pack(side="left", padx=3)

    def nilai(self, id_pesanan, bintang):
        berhasil, pesan = self.db.beri_rating(id_pesanan, bintang)
        if berhasil:
            info("Thank you", pesan)
            self.tanda = None
            self.tampilkan()
        else:
            galat(pesan)


class PesananSaya(HalamanPembeli):
    judul = "My Orders"
    kode_nav = "pesanan_saya"

    def bangun(self):
        self.kepala("My Orders", "Track your order status")
        self.daftar_gulung()
        self.pasang_navbar()
        self.mulai()

    def tampilkan(self):
        pesanan = self.db.pesanan_pembeli(self.app.pengguna.id_pengguna)
        tanda = []
        for p in pesanan:
            tanda.append((p.id_pesanan, p.status, p.rating))
        if tanda == self.tanda:
            return
        self.tanda = tanda
        self.kosongkan_daftar()
        if len(pesanan) == 0:
            self.teks_kosong("No orders yet")
        for p in pesanan:
            self.kartu_pesanan(p)
        self.spasi_bawah(120)

    def kartu_pesanan(self, p):
        kartu = self.kartu()
        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=14, pady=(12, 0))
        ctk.CTkLabel(atas, text=p.nama_kios, font=font(15, True),
                     text_color=WARNA["tua"]).pack(side="left")
        ctk.CTkLabel(atas, text=tampil(p.status), font=font(12, True),
                     text_color=warna_status(p.status)).pack(side="right")
        ctk.CTkLabel(kartu, text=f"Queue {p.teks_antrean()}  •  "
                                 f"{p.id_pesanan}  •  Pickup: {p.jam_ambil}",
                     font=font(12), text_color=WARNA["abu"], anchor="w"
                     ).pack(fill="x", padx=14)
        ringkas = []
        for i in p.item:
            ringkas.append(f"{i.jumlah}x {i.nama}")
        ctk.CTkLabel(kartu, text=", ".join(ringkas), font=font(13),
                     text_color=WARNA["tua"], anchor="w", justify="left",
                     wraplength=300).pack(fill="x", padx=14, pady=(6, 2))
        ctk.CTkLabel(kartu, text="Total " + rupiah(p.total),
                     font=font(14, True), text_color=WARNA["utama"],
                     anchor="w").pack(fill="x", padx=14)
        if p.rating > 0:
            bintang = "★" * p.rating + "☆" * (5 - p.rating)
            ctk.CTkLabel(kartu, text="Rating " + bintang, font=font(13),
                         text_color=WARNA["muda"], anchor="w"
                         ).pack(fill="x", padx=14)
        if p.status == MENUNGGU_BAYAR:
            tombol_utama(kartu, "Pay with QRIS",
                         lambda i=p.id_pesanan: self.buka(i), tinggi=40,
                         radius=10).pack(fill="x", padx=14, pady=(8, 14))
        else:
            tombol_garis(kartu, "View details",
                         lambda i=p.id_pesanan: self.buka(i), tinggi=40,
                         radius=10).pack(fill="x", padx=14, pady=(8, 14))

    def buka(self, id_pesanan):
        self.app.pindah("pembayaran", id_pesanan=id_pesanan)