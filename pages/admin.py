import customtkinter as ctk

from core.config import JEDA_REFRESH_MS, SANDI_AWAL_PEMBELI, WARNA, rupiah, tampil
from widgets import (Banner, Halaman, KolomSandi, NavbarPil, font, galat,
                     ikat_klik, info, tanya, tombol_garis, tombol_utama)

ITEM_NAV = [
    ("admin_ringkasan", "📊", "Summary"),
    ("admin_kios", "🏪", "By Kiosk"),
    ("admin_pembeli", "👥", "Buyers"),
    ("admin_akun", "👤", "Account"),
]


class HalamanAdmin(Halaman):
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
        self.navbar = NavbarPil(self, ITEM_NAV, self.kode_nav, self.app.pindah)
        self.navbar.tempatkan()

    def spasi_bawah(self):
        ctk.CTkLabel(self.daftar, text="", height=90).pack()

    def teks_kosong(self, teks):
        ctk.CTkLabel(self.daftar, text=teks, font=font(14),
                     text_color=WARNA["abu"]).pack(pady=40)

    def kartu(self, judul):
        kartu = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=20)
        kartu.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(kartu, text=judul, font=font(15, True),
                     text_color=WARNA["tua"], anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 8))
        return kartu

    def kartu_teks(self, judul, isi):
        kartu = self.kartu(judul)
        label = ctk.CTkLabel(kartu, text=isi, font=font(13),
                             text_color=WARNA["tua"], anchor="w",
                             justify="left", wraplength=300)
        label.pack(fill="x", padx=14, pady=(0, 14))
        return label

    def kartu_angka(self, induk, judul, nilai="0"):
        kartu = ctk.CTkFrame(induk, fg_color=WARNA["putih"], corner_radius=20)
        kartu.pack(side="left", expand=True, fill="x", padx=4)
        angka = ctk.CTkLabel(kartu, text=nilai, font=font(24, True),
                             text_color=WARNA["utama"])
        angka.pack(pady=(14, 0))
        ctk.CTkLabel(kartu, text=judul, font=font(12),
                     text_color=WARNA["abu"]).pack(pady=(0, 14))
        return angka

    def baris_kartu(self):
        baris = ctk.CTkFrame(self.daftar, fg_color="transparent")
        baris.pack(fill="x", padx=2, pady=(8, 0))
        return baris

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

    def kosongkan_daftar(self):
        for isi in self.daftar.winfo_children():
            isi.destroy()


def teks_terlaris(daftar):
    if len(daftar) == 0:
        return "No sales yet"
    baris = []
    nomor = 1
    for nama, jumlah in daftar:
        baris.append(f"{nomor}. {nama} - {jumlah} portions")
        nomor += 1
    return "\n".join(baris)


class RingkasanAdmin(HalamanAdmin):
    judul = "Summary"
    kode_nav = "admin_ringkasan"

    def bangun(self):
        self.kepala("Summary", "Data from all Unesa  outlets")
        ctk.CTkLabel(self.banner.isi, text="Total sales", font=font(12),
                     text_color=WARNA["pucat"], anchor="w").pack(fill="x")
        self.label_total = ctk.CTkLabel(self.banner.isi, text="",
                                        font=font(26, True),
                                        text_color=WARNA["putih"], anchor="w")
        self.label_total.pack(fill="x")
        self.daftar_gulung()

        baris = self.baris_kartu()
        self.angka_pesanan = self.kartu_angka(baris, "Total orders")
        self.angka_menunggu = self.kartu_angka(baris, "Waiting")
        baris = self.baris_kartu()
        self.angka_selesai = self.kartu_angka(baris, "Done")
        self.angka_ditolak = self.kartu_angka(baris, "Rejected")
        self.label_terlaris = self.kartu_teks("Best sellers", "")

        self.spasi_bawah()
        self.pasang_navbar()
        self.mulai()

    def tampilkan(self):
        r = self.db.ringkasan_admin()
        self.label_total.configure(text=rupiah(r["total_penjualan"]))
        self.angka_pesanan.configure(text=str(r["jumlah_pesanan"]))
        self.angka_menunggu.configure(text=str(r["menunggu"]))
        self.angka_selesai.configure(text=str(r["selesai"]))
        self.angka_ditolak.configure(text=str(r["ditolak"]))
        self.label_terlaris.configure(text=teks_terlaris(r["terlaris"]))


class PerKios(HalamanAdmin):
    judul = "By  Outlet"
    kode_nav = "admin_kios"

    def bangun(self):
        self.id_kios = self.param.get("id_kios")
        if self.id_kios is None:
            self.kepala("By  Outlet", "Tap an  outlet to see its details")
        else:
            kios = self.db.cari_kios(self.id_kios)
            self.kepala(kios.nama, f"ID {kios.id_kios}")
            ctk.CTkButton(self.banner, text="‹", width=36, height=30,
                          fg_color="transparent", hover_color=WARNA["merah"],
                          text_color=WARNA["putih"], font=font(22, True),
                          command=lambda: self.app.pindah("admin_kios")
                          ).place(x=8, y=6)
        self.daftar_gulung()
        self.pasang_navbar()
        self.mulai()

    def tampilkan(self):
        if self.id_kios is None:
            self.tampilkan_daftar()
        else:
            self.tampilkan_detail()

    def tampilkan_daftar(self):
        rekap = self.db.rekap_per_kios()
        tanda = []
        for kios, omzet, jumlah in rekap:
            tanda.append((kios.id_kios, kios.nama, omzet, jumlah))
        if tanda == self.tanda:
            return
        self.tanda = tanda
        self.kosongkan_daftar()
        for kios, omzet, jumlah in rekap:
            self.baris_kios(kios, omzet, jumlah)
        self.spasi_bawah()

    def baris_kios(self, kios, omzet, jumlah):
        kartu = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=18)
        kartu.pack(fill="x", padx=6, pady=5)
        kiri = ctk.CTkFrame(kartu, fg_color="transparent")
        kiri.pack(side="left", padx=14, pady=12)
        ctk.CTkLabel(kiri, text=kios.nama, font=font(15, True),
                     text_color=WARNA["tua"], anchor="w").pack(fill="x")
        ctk.CTkLabel(kiri, text=f"ID {kios.id_kios}", font=font(12),
                     text_color=WARNA["abu"], anchor="w").pack(fill="x")
        kanan = ctk.CTkFrame(kartu, fg_color="transparent")
        kanan.pack(side="right", padx=14, pady=12)
        ctk.CTkLabel(kanan, text=rupiah(omzet), font=font(15, True),
                     text_color=WARNA["utama"], anchor="e").pack(fill="x")
        ctk.CTkLabel(kanan, text=f"{jumlah} orders", font=font(12),
                     text_color=WARNA["abu"], anchor="e").pack(fill="x")
        ikat_klik(kartu, lambda i=kios.id_kios: self.buka(i))

    def buka(self, id_kios):
        self.app.pindah("admin_kios", id_kios=id_kios)

    def tampilkan_detail(self):
        kios = self.db.cari_kios(self.id_kios)
        omzet = 0
        jumlah = 0
        for k, o, j in self.db.rekap_per_kios():
            if k.id_kios == self.id_kios:
                omzet = o
                jumlah = j
        semua = len(self.db.pesanan_kios(self.id_kios))
        terlaris = self.db.menu_terlaris(5, self.id_kios)
        menu = []
        for m in kios.daftar_menu:
            menu.append((m.nama, m.harga, m.stok))
        tanda = (omzet, jumlah, semua, terlaris, menu)
        if tanda == self.tanda:
            return
        self.tanda = tanda
        self.kosongkan_daftar()

        baris = self.baris_kartu()
        self.kartu_angka(baris, "Revenue", rupiah(omzet))
        self.kartu_angka(baris, "Orders sold", str(jumlah))
        baris = self.baris_kartu()
        self.kartu_angka(baris, "All orders", str(semua))
        self.kartu_angka(baris, "Menu items", str(len(menu)))
        self.kartu_teks("Best sellers", teks_terlaris(terlaris))

        if len(kios.daftar_menu) == 0:
            daftar_menu = "No menu yet"
        else:
            baris_menu = []
            for m in kios.daftar_menu:
                baris_menu.append(f"{m.nama} - {rupiah(m.harga)} - {m.teks_stok()}")
            daftar_menu = "\n".join(baris_menu)
        self.kartu_teks("Menu list", daftar_menu)
        self.spasi_bawah()


class DaftarPembeli(HalamanAdmin):
    judul = "Buyers"
    kode_nav = "admin_pembeli"

    def bangun(self):
        self.kepala("Buyers", "Registered accounts")
        self.label_jumlah = ctk.CTkLabel(self.banner.isi, text="",
                                         font=font(22, True),
                                         text_color=WARNA["putih"], anchor="w")
        self.label_jumlah.pack(fill="x")
        self.daftar_gulung()
        self.pasang_navbar()
        self.mulai()

    def tampilkan(self):
        pembeli = self.db.semua_pembeli()
        self.label_jumlah.configure(text=f"{len(pembeli)} buyers")
        tanda = []
        for p in pembeli:
            tanda.append(p.id_pengguna)
        if tanda == self.tanda:
            return
        self.tanda = tanda
        self.kosongkan_daftar()
        if len(pembeli) == 0:
            self.teks_kosong("No buyers have registered yet")
        for p in pembeli:
            self.baris_pembeli(p)
        self.spasi_bawah()

    def baris_pembeli(self, pembeli):
        baris = ctk.CTkFrame(self.daftar, fg_color=WARNA["putih"],
                             corner_radius=18)
        baris.pack(fill="x", padx=6, pady=5)
        tombol_garis(baris, "Reset password", lambda p=pembeli: self.reset(p),
                     tinggi=34, radius=10, width=100
                     ).pack(side="right", padx=12, pady=12)
        teks = ctk.CTkFrame(baris, fg_color="transparent")
        teks.pack(side="left", fill="x", expand=True, padx=14, pady=10)
        ctk.CTkLabel(teks, text=pembeli.nama, font=font(14, True),
                     text_color=WARNA["tua"], anchor="w", wraplength=170,
                     justify="left").pack(fill="x")
        ctk.CTkLabel(teks, text=f"{tampil(pembeli.kategori)}  •  {pembeli.id_pengguna}",
                     font=font(12), text_color=WARNA["abu"], anchor="w"
                     ).pack(fill="x")

    def reset(self, pembeli):
        if not tanya("Reset password",
                     f"Reset {pembeli.nama}'s password to the default?"):
            return
        if self.db.reset_sandi_pembeli(pembeli.id_pengguna):
            info("Success", f"{pembeli.nama}'s password is now "
                             f"{SANDI_AWAL_PEMBELI}")
        else:
            galat("Buyer not found")


class AkunAdmin(HalamanAdmin):
    judul = "Admin Account"
    kode_nav = "admin_akun"

    def bangun(self):
        admin = self.app.pengguna
        self.kepala("Account", f"{admin.nama}  •  {admin.id_pengguna}")
        self.daftar_gulung()

        kartu = self.kartu("Change password")
        self.sandi_lama = KolomSandi(kartu, "Current password")
        self.sandi_lama.pack(fill="x", padx=14, pady=(0, 8))
        self.sandi_baru = KolomSandi(kartu, "New password (6 characters)")
        self.sandi_baru.pack(fill="x", padx=14, pady=(0, 8))
        tombol_utama(kartu, "Save password", self.simpan_sandi, tinggi=42,
                     radius=10).pack(fill="x", padx=14, pady=(0, 14))

        tombol_garis(self.daftar, "Log out", self.app.keluar, tinggi=46,
                     radius=10).pack(fill="x", padx=14, pady=(8, 0))
        self.spasi_bawah()
        self.pasang_navbar()

    def simpan_sandi(self):
        berhasil, pesan = self.db.ganti_sandi(
            self.app.pengguna, self.sandi_lama.ambil(), self.sandi_baru.ambil())
        if berhasil:
            info("Success", pesan)
            self.sandi_lama.kosongkan()
            self.sandi_baru.kosongkan()
        else:
            galat(pesan)
