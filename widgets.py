import customtkinter as ctk
from tkinter import messagebox

from core.config import FONT_UTAMA, WARNA, rupiah, tampil
from core.gambar import (buat_ikon, buat_logo, muat_gambar,
                         tambah_tombol_kembali)


def font(ukuran=14, tebal=False):
    if tebal:
        return ctk.CTkFont(family=FONT_UTAMA, size=ukuran, weight="bold")
    return ctk.CTkFont(family=FONT_UTAMA, size=ukuran)


def info(judul, pesan):
    messagebox.showinfo(judul, pesan)


def galat(pesan):
    messagebox.showerror("Notice", pesan)


def tanya(judul, pesan):
    return messagebox.askyesno(judul, pesan)


def ikat_klik(widget, perintah):
    widget.bind("<Button-1>", lambda event: perintah(), add="+")
    for anak in widget.winfo_children():
        ikat_klik(anak, perintah)


def gambar_ctk(db, foto, nama, kategori, ukuran, radius=18):
    pil = muat_gambar(db.path_foto(foto), nama, kategori, ukuran, radius)
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=ukuran)

IKON_DARI_EMOJI = {
    "🏠": "beranda", "🛒": "keranjang", "🧾": "pesanan", "🚪": "keluar",
    "➕": "tambah", "📦": "barang", "👤": "akun", "📊": "ringkasan",
    "🏪": "kios", "👥": "pembeli",
}


def ikon_ctk(nama, warna, ukuran=22):
    pil = buat_ikon(nama, ukuran * 3, warna)
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=(ukuran, ukuran))


def logo_ctk(lebar=300):
    pil = buat_logo(lebar * 2)
    return ctk.CTkImage(light_image=pil, dark_image=pil,
                        size=(lebar, int(lebar * 0.72)))


def tombol_utama(master, teks, perintah, tinggi=46, radius=None, **opsi):
    if radius is None:
        radius = tinggi // 2
    return ctk.CTkButton(master, text=teks, command=perintah, height=tinggi,
                         corner_radius=radius, font=font(15, True),
                         fg_color=WARNA["utama"], hover_color=WARNA["merah"],
                         text_color=WARNA["putih"], **opsi)


def tombol_garis(master, teks, perintah, tinggi=46, radius=None, **opsi):
    if radius is None:
        radius = tinggi // 2
    return ctk.CTkButton(master, text=teks, command=perintah, height=tinggi,
                         corner_radius=radius, font=font(15, True),
                         fg_color="transparent", border_width=2,
                         border_color=WARNA["utama"],
                         hover_color=WARNA["pucat"],
                         text_color=WARNA["utama"], **opsi)


def tombol_bulat(master, teks, perintah, ukuran=34, **opsi):
    return ctk.CTkButton(master, text=teks, command=perintah, width=ukuran,
                         height=ukuran, corner_radius=ukuran // 2,
                         font=font(18, True), fg_color=WARNA["utama"],
                         hover_color=WARNA["merah"],
                         text_color=WARNA["putih"], **opsi)


def kolom_isian(master, placeholder, **opsi):
    return ctk.CTkEntry(master, placeholder_text=placeholder, height=44,
                        corner_radius=14, border_width=1,
                        border_color=WARNA["muda"], fg_color=WARNA["putih"],
                        text_color=WARNA["tua"], font=font(14), **opsi)


class KolomSandi(ctk.CTkFrame):
    def __init__(self, master, placeholder="Password"):
        super().__init__(master, fg_color="transparent")
        self.tampak = False
        self.kolom = kolom_isian(self, placeholder, show="•")
        self.kolom.pack(side="left", fill="x", expand=True)
        self.tombol = ctk.CTkButton(
            self, text="Show", width=62, height=44, corner_radius=14,
            font=font(12, True), fg_color=WARNA["pucat"],
            hover_color=WARNA["muda"], text_color=WARNA["merah"],
            command=self.ubah)
        self.tombol.pack(side="left", padx=(6, 0))

    def ubah(self):
        self.tampak = not self.tampak
        if self.tampak:
            self.kolom.configure(show="")
            self.tombol.configure(text="Hide")
        else:
            self.kolom.configure(show="•")
            self.tombol.configure(text="Show")

    def ambil(self):
        return self.kolom.get()

    def kosongkan(self):
        self.kolom.delete(0, "end")


class Banner(ctk.CTkFrame):
    def __init__(self, master, judul, subjudul=""):
        super().__init__(master, fg_color=WARNA["utama"], corner_radius=32)
        ctk.CTkFrame(self, fg_color=WARNA["utama"], corner_radius=0,
                     height=34).place(x=0, y=0, relwidth=1)
        ctk.CTkLabel(self, text=judul, font=font(24, True),
                     text_color=WARNA["putih"], anchor="w"
                     ).pack(fill="x", padx=22, pady=(26, 0))
        if subjudul:
            ctk.CTkLabel(self, text=subjudul, font=font(13),
                         text_color=WARNA["pucat"], anchor="w"
                         ).pack(fill="x", padx=22)
        self.isi = ctk.CTkFrame(self, fg_color="transparent", height=1)
        self.isi.pack(fill="x", padx=18, pady=(12, 18))


class ChipKategori(ctk.CTkFrame):
    def __init__(self, master, daftar, awal, perintah):
        super().__init__(master, fg_color="transparent")
        self.perintah = perintah
        self.aktif = awal
        self.tombol = {}
        for nama in daftar:
            tombol = ctk.CTkButton(
                self, text=tampil(nama), width=92, height=36, corner_radius=18,
                font=font(13, True), command=lambda n=nama: self.pilih(n))
            tombol.pack(side="left", padx=3)
            self.tombol[nama] = tombol
        self.warnai()

    def warnai(self):
        for nama, tombol in self.tombol.items():
            if nama == self.aktif:
                tombol.configure(fg_color=WARNA["gelap"],
                                 hover_color=WARNA["gelap"], border_width=1,
                                 border_color=WARNA["gelap"],
                                 text_color=WARNA["putih"])
            else:
                tombol.configure(fg_color=WARNA["putih"],
                                 hover_color=WARNA["pucat"], border_width=1,
                                 border_color=WARNA["muda"],
                                 text_color=WARNA["abu"])

    def pilih(self, nama):
        self.aktif = nama
        self.warnai()
        self.perintah(nama)


class KartuKios(ctk.CTkFrame):
    def __init__(self, master, db, kios, perintah, lebar=340):
        super().__init__(master, fg_color=WARNA["putih"], corner_radius=30)
        self.gambar = gambar_ctk(db, None, kios.nama, "Kios",
                                 (lebar - 16, 110), 24)
        ctk.CTkLabel(self, image=self.gambar, text="", fg_color="transparent"
                     ).pack(padx=8, pady=(8, 4))
        baris = ctk.CTkFrame(self, fg_color="transparent")
        baris.pack(fill="x", padx=16, pady=(0, 12))
        ctk.CTkLabel(baris, text=kios.nama, font=font(16, True),
                     text_color=WARNA["tua"]).pack(side="left")
        ctk.CTkLabel(baris, text=f"ID {kios.id_kios}", font=font(12),
                     text_color=WARNA["abu"]).pack(side="right")
        ikat_klik(self, lambda: perintah(kios))


class BannerKios(ctk.CTkFrame):
    def __init__(self, master, db, kios, lebar=358, kembali=None):
        super().__init__(master, fg_color="transparent")
        self.lebar = lebar
        self.kembali = kembali
        # gambar dibuat 2x lebih besar supaya tajam, ikon digeser ke kanan
        pil = muat_gambar(db.path_foto(None), kios.nama, "Kios",
                          (lebar * 2, 260), 52, posisi=0.84)
        if kembali is not None:
            pil = tambah_tombol_kembali(pil, (58, 58), 76)
        self.gambar = ctk.CTkImage(light_image=pil, dark_image=pil,
                                   size=(lebar, 130))
        self.label = ctk.CTkLabel(self, image=self.gambar, text=kios.nama,
                                  compound="center", font=font(24, True),
                                  text_color=WARNA["putih"])
        self.label.pack()
        if kembali is not None:
            self.label.bind("<Button-1>", self.klik, add="+")

    def klik(self, event):
        x = event.x / max(event.widget.winfo_width(), 1) * self.lebar
        y = event.y / max(event.widget.winfo_height(), 1) * 130
        if (x - 29) ** 2 + (y - 29) ** 2 <= 22 ** 2:
            self.kembali()


class KartuMenu(ctk.CTkFrame):
    def __init__(self, master, db, menu, perintah_tambah, lebar=164):
        super().__init__(master, fg_color=WARNA["putih"], corner_radius=22)
        self.gambar = gambar_ctk(db, menu.foto, menu.nama, menu.kategori,
                                 (lebar - 14, 100), 18)
        ctk.CTkLabel(self, image=self.gambar, text="", fg_color="transparent"
                     ).pack(padx=7, pady=(7, 2))
        ctk.CTkLabel(self, text=menu.nama, font=font(13, True),
                     text_color=WARNA["tua"], anchor="w",
                     wraplength=lebar - 24, justify="left"
                     ).pack(fill="x", padx=12)
        bawah = ctk.CTkFrame(self, fg_color="transparent")
        bawah.pack(fill="x", padx=12, pady=(0, 10))
        kiri = ctk.CTkFrame(bawah, fg_color="transparent")
        kiri.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(kiri, text=rupiah(menu.harga), font=font(13, True),
                     text_color=WARNA["utama"], anchor="w").pack(fill="x")
        ctk.CTkLabel(kiri, text=menu.teks_stok(), font=font(11),
                     text_color=WARNA["abu"], anchor="w").pack(fill="x")
        status = "normal"
        if menu.habis:
            status = "disabled"
        tombol_bulat(bawah, "+", lambda: perintah_tambah(menu), 32,
                     state=status).pack(side="right")


class NavbarPil(ctk.CTkFrame):
    def __init__(self, master, item, aktif, perintah):
        lebar = len(item) * 76 + 30
        super().__init__(master, fg_color=WARNA["putih"], corner_radius=35,
                         width=lebar, height=72, border_width=2,
                         border_color=WARNA["pucat"])
        self.pack_propagate(False)
        self.tombol = {}
        for nomor, (kode, ikon, keterangan) in enumerate(item):
            nama_ikon = IKON_DARI_EMOJI.get(ikon, ikon)
            wadah = ctk.CTkFrame(self, fg_color="transparent",
                                 corner_radius=27, width=70, height=54)
            kiri = 18 if nomor == 0 else 3
            kanan = 18 if nomor == len(item) - 1 else 3
            wadah.pack(side="left", padx=(kiri, kanan), pady=6)
            wadah.pack_propagate(False)
            gambar_aktif = ikon_ctk(nama_ikon, WARNA["putih"])
            gambar_biasa = ikon_ctk(nama_ikon, WARNA["abu"])
            lbl_ikon = ctk.CTkLabel(wadah, text="", image=gambar_biasa)
            lbl_teks = ctk.CTkLabel(wadah, text=keterangan, font=font(10))
            if keterangan == "":
                lbl_ikon.pack(expand=True)
            else:
                lbl_ikon.pack(pady=(7, 0))
                lbl_teks.pack()
            ikat_klik(wadah, lambda k=kode: perintah(k))
            self.tombol[kode] = (wadah, lbl_ikon, lbl_teks, gambar_aktif,
                                 gambar_biasa)
        self.atur_aktif(aktif)

    def atur_aktif(self, kode):
        for k, isi in self.tombol.items():
            wadah, lbl_ikon, lbl_teks, gambar_aktif, gambar_biasa = isi
            if k == kode:
                wadah.configure(fg_color=WARNA["utama"])
                lbl_ikon.configure(image=gambar_aktif)
                lbl_teks.configure(text_color=WARNA["putih"])
            else:
                wadah.configure(fg_color="transparent")
                lbl_ikon.configure(image=gambar_biasa)
                lbl_teks.configure(text_color=WARNA["abu"])

    def tempatkan(self):
        self.place(relx=0.5, rely=1.0, y=-16, anchor="s")


class Halaman(ctk.CTkFrame):
    judul = "Halaman"

    def __init__(self, master, app, **param):
        super().__init__(master, fg_color=WARNA["pucat"], corner_radius=0)
        self.app = app
        self.db = app.db
        self.param = param
        self.bangun()

    def bangun(self):
        ctk.CTkLabel(self, text=self.judul, font=font(22, True),
                     text_color=WARNA["tua"]).pack(pady=(240, 6))
        ctk.CTkLabel(self, text="This page has not been built yet", font=font(14),
                     text_color=WARNA["abu"]).pack()
        tombol_utama(self, "Back to start",
                     lambda: self.app.pindah("splash"), width=200
                     ).pack(pady=20)

    def tutup(self):
        pass