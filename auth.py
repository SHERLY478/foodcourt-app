import customtkinter as ctk

from core.config import KATEGORI_PENGGUNA, WARNA
from widgets import (ChipKategori, Halaman, KolomSandi, font, info,
                     kolom_isian, logo_ctk, tombol_utama)

PETUNJUK_ID = {
    "Mahasiswa": "Masukkan NIM (11 angka)",
    "Dosen": "Masukkan NIDN atau NIP (10 atau 18 angka)",
}


class Splash(Halaman):
    judul = "FoodEsa"
    SAPAAN = "Welcome to FoodEsa!"
    PENJELASAN = ("Skip the queue. Order from your favorite campus kiosks, "
                  "pay with QRIS, and pick up when it's ready.")

    def bangun(self):
        self.configure(fg_color=WARNA["putih"])
        self.logo = logo_ctk(300)
        ctk.CTkLabel(self, image=self.logo, text="").pack(pady=(60, 0))
        ctk.CTkLabel(self, text=self.SAPAAN, font=font(22, True),
                     text_color=WARNA["tua"]).pack(pady=(34, 8))
        ctk.CTkLabel(self, text=self.PENJELASAN, font=font(13),
                     text_color=WARNA["abu"], wraplength=290,
                     justify="center").pack()
        tombol_utama(self, "Login", lambda: self.app.pindah("masuk"),
                     tinggi=50, radius=10, width=330).pack(pady=(46, 0))
        tombol_utama(self, "Create Account",
                     lambda: self.app.pindah("daftar"),
                     tinggi=50, radius=10, width=330).pack(pady=(12, 0))
        ctk.CTkButton(self, text="or continue as guest", width=330,
                      height=40, fg_color="transparent",
                      hover_color=WARNA["pucat"], text_color=WARNA["abu"],
                      font=font(13),
                      command=lambda: self.app.pindah("tamu")
                      ).pack(pady=(22, 0))


class HalamanAuth(Halaman):
    def kepala(self, judul, keterangan):
        self.configure(fg_color=WARNA["putih"])
        ctk.CTkButton(self, text="‹", width=40, height=40,
                      fg_color="transparent", hover_color=WARNA["pucat"],
                      text_color=WARNA["tua"], font=font(26, True),
                      command=lambda: self.app.pindah("splash")
                      ).place(x=14, y=14)
        self.logo = logo_ctk(170)
        ctk.CTkLabel(self, image=self.logo, text="").pack(pady=(28, 0))
        ctk.CTkLabel(self, text=judul, font=font(22, True),
                     text_color=WARNA["tua"]).pack(pady=(14, 2))
        ctk.CTkLabel(self, text=keterangan, font=font(13),
                     text_color=WARNA["abu"]).pack()
        self.formulir = ctk.CTkFrame(self, fg_color="transparent")
        self.formulir.pack(fill="x", padx=30, pady=(22, 0))

    def buat_pesan(self):
        self.label_pesan = ctk.CTkLabel(self.formulir, text="",
                                        font=font(12, True),
                                        text_color=WARNA["utama"],
                                        wraplength=320, anchor="w")
        self.label_pesan.pack(fill="x", pady=(0, 6))

    def tautan_bawah(self, teks, tujuan):
        ctk.CTkButton(self, text=teks, height=36, fg_color="transparent",
                      hover_color=WARNA["pucat"], text_color=WARNA["abu"],
                      font=font(13),
                      command=lambda: self.app.pindah(tujuan)
                      ).place(relx=0.5, rely=1.0, y=-24, anchor="s")


class Daftar(HalamanAuth):
    judul = "Buat Akun"

    def bangun(self):
        self.kepala("Buat Akun", "Isi data dirimu untuk mendaftar")
        self.kolom_nama = kolom_isian(self.formulir, "Nama lengkap")
        self.kolom_nama.pack(fill="x", pady=(0, 10))
        self.kategori = ChipKategori(self.formulir, KATEGORI_PENGGUNA,
                                     KATEGORI_PENGGUNA[0], self.ganti_kategori)
        self.kategori.pack(anchor="w", pady=(0, 6))
        self.petunjuk = ctk.CTkLabel(self.formulir, font=font(12),
                                     text=PETUNJUK_ID[KATEGORI_PENGGUNA[0]],
                                     text_color=WARNA["abu"], anchor="w")
        self.petunjuk.pack(fill="x")
        self.kolom_id = kolom_isian(self.formulir, "NIM / NIDN / NIP")
        self.kolom_id.pack(fill="x", pady=(2, 10))
        self.kolom_sandi = KolomSandi(self.formulir, "Kata sandi (6 karakter)")
        self.kolom_sandi.pack(fill="x", pady=(0, 6))
        self.buat_pesan()
        tombol_utama(self.formulir, "Daftar", self.proses, tinggi=50,
                     radius=10).pack(fill="x")
        self.tautan_bawah("Sudah punya akun? Masuk", "masuk")

    def ganti_kategori(self, nama):
        self.petunjuk.configure(text=PETUNJUK_ID[nama])

    def proses(self):
        berhasil, pesan = self.db.daftar_pembeli(
            self.kolom_nama.get(), self.kategori.aktif,
            self.kolom_id.get(), self.kolom_sandi.ambil())
        if berhasil:
            info("Berhasil", pesan)
            self.app.pindah("splash")
        else:
            self.label_pesan.configure(text=pesan)


class Masuk(HalamanAuth):
    judul = "Masuk"

    def bangun(self):
        self.kepala("Masuk", "Pembeli, penjual, dan admin masuk di sini")
        self.kolom_id = kolom_isian(self.formulir,
                                    "ID (NIM / NIDN / NIP / ID kios / admin)")
        self.kolom_id.pack(fill="x", pady=(0, 10))
        self.kolom_sandi = KolomSandi(self.formulir)
        self.kolom_sandi.pack(fill="x", pady=(0, 6))
        self.buat_pesan()
        tombol_utama(self.formulir, "Masuk", self.proses, tinggi=50,
                     radius=10).pack(fill="x")
        self.kolom_sandi.kolom.bind("<Return>", lambda event: self.proses())
        self.tautan_bawah("Belum punya akun? Daftar", "daftar")

    def proses(self):
        pengguna, pesan = self.db.masuk(self.kolom_id.get(),
                                        self.kolom_sandi.ambil())
        if pengguna is None:
            self.label_pesan.configure(text=pesan)
        else:
            self.app.masuk(pengguna)


class MasukTamu(HalamanAuth):
    judul = "Masuk sebagai Tamu"

    def bangun(self):
        self.kepala("Masuk sebagai Tamu", "Isi nama dan nomor HP-mu")
        self.kolom_nama = kolom_isian(self.formulir, "Nama")
        self.kolom_nama.pack(fill="x", pady=(0, 10))
        self.kolom_hp = kolom_isian(self.formulir, "Nomor HP")
        self.kolom_hp.pack(fill="x", pady=(0, 6))
        self.buat_pesan()
        tombol_utama(self.formulir, "Lanjut", self.proses, tinggi=50,
                     radius=10).pack(fill="x")
        self.kolom_hp.bind("<Return>", lambda event: self.proses())

    def proses(self):
        tamu, pesan = self.db.masuk_tamu(self.kolom_nama.get(),
                                         self.kolom_hp.get())
        if tamu is None:
            self.label_pesan.configure(text=pesan)
        else:
            self.app.masuk(tamu)
