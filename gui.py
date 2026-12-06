"""FoodCourt Unesa - tampilan ukuran HP (CustomTkinter). Jalankan file ini."""
import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps

try:
    import qrcode
except ImportError:
    qrcode = None

import models

APP_NAMA = "FoodCourt Unesa"
LEBAR, TINGGI = 390, 720          # ukuran jendela (seperti layar HP)
BG = "#F6F3F2"
PRIMARY = "#9B0A0A"
PRIMARY_HOVER = "#7A0808"
PRIMARY_DARK = "#7A0808"
SOFT = "#FBE3E3"
TEXT = "#1F2937"
GRAY = "#6B7280"
CARD = "#FFFFFF"
CHIP = "#E8E4E3"
KUNING = "#FFB020"
WARNA_KIOS = ["#9B0A0A", "#B45309", "#0F766E", "#1D4ED8", "#6D28D9", "#BE185D"]
WARNA_STATUS = {"Menunggu konfirmasi": "#B45309", "Menunggu pembayaran": "#1D4ED8", "Ditolak": "#B91C1C",
                "Dibayar": "#6B7280", "Diproses": "#B45309", "Siap diambil": "#047857", "Selesai": "#374151"}
JAM_AMBIL = [f"{j}.{m:02d}" for j in range(10, 15) for m in (0, 15, 30, 45)]

ctk.set_appearance_mode("light")


def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def potong(teks, maks):
    return teks if len(teks) <= maks else teks[:maks - 1] + "..."


def teks_stok(m, penjual=False):
    if m.stok is None:
        return "Stok tidak dibatasi" if penjual else "Tersedia"
    return f"Stok {m.stok}" if penjual else f"Stok: {m.stok}"


WARNA_BG_KAT = {"Makanan": "#FDE8D8", "Minuman": "#DDF1F7", "Snack": "#FFF1C9"}


def bulatkan(img, radius):
    img = img.convert("RGBA")
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=radius, fill=255)
    img.putalpha(mask)
    return img


def ilustrasi(nama, kategori, px):
    """Gambar ilustrasi makanan (tanpa file) untuk barang yang belum punya foto."""
    s = px * 4
    u = s / 100
    bg = WARNA_BG_KAT.get(kategori, "#F3F4F6")
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(18 * u), fill=bg)
    w = max(2, int(1.6 * u))

    def P(*v):
        return [x * u for x in v]

    def poligon(titik, isi, tepi):
        pts = P(*titik)
        d.polygon(pts, fill=isi)
        xy = list(zip(pts[0::2], pts[1::2]))
        d.line(xy + [xy[0]], fill=tepi, width=w, joint="curve")

    k = nama.lower()
    if "ayam" in k:
        d.ellipse(P(22, 26, 64, 66), fill="#C8742E", outline="#8A4A17", width=w)
        d.ellipse(P(30, 32, 42, 42), fill="#E39A57")
        d.line(P(54, 56, 76, 78), fill="#F5E6C8", width=int(6 * u))
        d.ellipse(P(68, 74, 80, 86), fill="#F5E6C8")
        d.ellipse(P(76, 68, 88, 80), fill="#F5E6C8")
    elif kategori == "Minuman" or any(x in k for x in ("teh", "kopi", "jus", "jeruk")):
        isi, tepi = "#7FD1E8", "#3A9BB8"
        if "kopi" in k:
            isi, tepi = "#8B5A2B", "#5B3A1A"
        elif "teh" in k:
            isi, tepi = "#E0932B", "#A8641A"
        elif "jeruk" in k:
            isi, tepi = "#F6A623", "#B7791F"
        elif "alpukat" in k:
            isi, tepi = "#9BC46B", "#5E8A32"
        d.line(P(54, 24, 63, 11), fill="#E63946", width=int(3.5 * u))
        poligon((30, 30, 70, 30, 64, 84, 36, 84), isi, tepi)
        d.rounded_rectangle(P(27, 24, 73, 31), radius=int(2 * u), fill="#FFFFFF", outline=tepi, width=w)
        d.rectangle(P(40, 44, 50, 54), fill="#E8F8FC")
        d.rectangle(P(52, 58, 62, 68), fill="#E8F8FC")
    elif "burger" in k or "roti" in k:
        d.pieslice(P(20, 26, 80, 68), 180, 360, fill="#F4A261", outline="#C97B3A", width=w)
        for x in (38, 50, 62):
            d.ellipse(P(x - 2.2, 35, x + 2.2, 38.5), fill="#FFF3D6")
        d.rectangle(P(17, 47, 83, 53), fill="#6BBF59")
        d.rectangle(P(20, 53, 80, 63), fill="#6B3E26")
        d.rounded_rectangle(P(20, 63, 80, 73), radius=int(4 * u), fill="#F4A261", outline="#C97B3A", width=w)
    elif "donat" in k:
        d.ellipse(P(20, 20, 80, 80), fill="#F28DB2", outline="#C95C8A", width=w)
        d.ellipse(P(40, 40, 60, 60), fill=bg, outline="#C95C8A", width=w)
        for x, y, c in [(30, 38, "#FFD166"), (66, 32, "#06D6A0"), (52, 70, "#FFD166"), (34, 62, "#118AB2"), (70, 56, "#FFFFFF")]:
            d.rounded_rectangle(P(x - 3, y - 1.2, x + 3, y + 1.2), radius=int(u), fill=c)
    elif kategori == "Snack":
        for i, atas in enumerate((30, 24, 32, 26, 30)):
            x = 33 + i * 8.5
            d.rectangle(P(x, atas, x + 6, 58), fill="#F9C74F", outline="#D9A21B", width=max(1, int(0.8 * u)))
        poligon((24, 56, 76, 56, 69, 86, 31, 86), "#9B0A0A", "#7A0808")
        d.ellipse(P(43, 64, 57, 78), fill="#FFF3D6")
    else:
        isi = "#F2C14E" if "mie" in k else ("#F9D56E" if "soto" in k else "#FFF6E0")
        d.pieslice(P(16, 30, 84, 90), 0, 180, fill="#9B0A0A", outline="#7A0808", width=w)
        d.pieslice(P(24, 38, 76, 78), 180, 360, fill=isi, outline="#D9B25A", width=max(1, int(0.8 * u)))
        for x, y in ((40, 47), (54, 44), (63, 51)):
            d.ellipse(P(x - 3, y - 3, x + 3, y + 3), fill="#6BBF59")
        d.rounded_rectangle(P(36, 88, 64, 94), radius=int(2 * u), fill="#7A0808")
    resample = getattr(Image, "Resampling", Image).LANCZOS
    return img.resize((px, px), resample)


def ikon_pil(nama, warna, px):
    """Ikon menu bawah (digambar sendiri, tanpa file gambar)."""
    s = px * 4
    u = s / 100
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = int(7 * u)

    def P(*v):
        return [x * u for x in v]

    kosong = (0, 0, 0, 0)
    if nama == "home":
        d.polygon(P(50, 12, 90, 46, 80, 46, 80, 86, 20, 86, 20, 46, 10, 46), fill=warna)
        d.rectangle(P(43, 60, 57, 86), fill=kosong)
    elif nama == "cart":
        d.line(P(8, 16, 22, 16, 32, 62, 80, 62), fill=warna, width=w, joint="curve")
        d.polygon(P(26, 28, 92, 28, 84, 54, 33, 54), fill=warna)
        d.ellipse(P(33, 70, 49, 86), fill=warna)
        d.ellipse(P(65, 70, 81, 86), fill=warna)
    elif nama == "pesanan":
        d.rounded_rectangle(P(20, 10, 80, 90), radius=int(8 * u), fill=warna)
        for y in (30, 48, 66):
            d.rounded_rectangle(P(32, y, 68, y + 7), radius=int(3 * u), fill=kosong)
    elif nama == "keluar":
        d.line(P(46, 16, 20, 16, 20, 84, 46, 84), fill=warna, width=w, joint="curve")
        d.line(P(38, 50, 78, 50), fill=warna, width=w)
        d.polygon(P(76, 30, 96, 50, 76, 70), fill=warna)
    elif nama == "tambah":
        d.rounded_rectangle(P(42, 14, 58, 86), radius=int(5 * u), fill=warna)
        d.rounded_rectangle(P(14, 42, 86, 58), radius=int(5 * u), fill=warna)
    elif nama == "barang":
        d.rounded_rectangle(P(16, 32, 84, 90), radius=int(8 * u), fill=warna)
        d.arc(P(32, 8, 68, 52), start=180, end=360, fill=warna, width=w)
    elif nama == "akun":
        d.ellipse(P(32, 10, 68, 46), fill=warna)
        d.pieslice(P(14, 54, 86, 126), 180, 360, fill=warna)
    resample = getattr(Image, "Resampling", Image).LANCZOS
    return img.resize((px, px), resample)


# ---------- Ikon makanan (digambar dengan Canvas) ----------
def gambar_burger(c, x, y, s, t):
    c.create_arc(x - s, y - 0.4 * s, x + s, y + 1.4 * s, start=0, extent=180,
                 fill="#F4A261", outline="#C97B3A", width=2, tags=t)
    for dx in (-0.45, 0, 0.45):
        c.create_oval(x + dx * s - 3, y - 0.1 * s - 2, x + dx * s + 3, y - 0.1 * s + 2, fill="#FFF3D6", outline="", tags=t)
    c.create_rectangle(x - 1.05 * s, y + 0.5 * s, x + 1.05 * s, y + 0.68 * s, fill="#6BBF59", outline="", tags=t)
    c.create_rectangle(x - s, y + 0.68 * s, x + s, y + 0.95 * s, fill="#6B3E26", outline="", tags=t)
    c.create_rectangle(x - s, y + 0.95 * s, x + s, y + 1.2 * s, fill="#F4A261", outline="#C97B3A", width=2, tags=t)


def gambar_minuman(c, x, y, s, t):
    c.create_line(x + 0.1 * s, y - s, x + 0.45 * s, y - 1.6 * s, fill="#E63946", width=4, tags=t)
    c.create_polygon(x - 0.6 * s, y - s, x + 0.6 * s, y - s, x + 0.45 * s, y + 1.2 * s, x - 0.45 * s, y + 1.2 * s,
                     fill="#7FD1E8", outline="#3A9BB8", width=2, tags=t)
    c.create_rectangle(x - 0.7 * s, y - 1.15 * s, x + 0.7 * s, y - s, fill="#FFFFFF", outline="", tags=t)
    for dx, dy in ((-0.2, -0.4), (0.15, 0.1)):
        c.create_rectangle(x + dx * s - 5, y + dy * s - 5, x + dx * s + 5, y + dy * s + 5, fill="#E8F8FC", outline="", tags=t)


def gambar_kentang(c, x, y, s, t):
    for i in range(5):
        px = x - 0.5 * s + i * 0.25 * s
        c.create_rectangle(px - 0.09 * s, y - s * (0.9 + 0.15 * (i % 2)), px + 0.09 * s, y,
                           fill="#F9C74F", outline="#D9A21B", tags=t)
    c.create_polygon(x - 0.65 * s, y - 0.1 * s, x + 0.65 * s, y - 0.1 * s, x + 0.5 * s, y + 1.1 * s, x - 0.5 * s, y + 1.1 * s,
                     fill="#E63946", outline="#B91C2B", width=2, tags=t)
    c.create_oval(x - 0.2 * s, y + 0.2 * s, x + 0.2 * s, y + 0.6 * s, fill="#FFF3D6", outline="", tags=t)


def gambar_donat(c, x, y, s, t):
    c.create_oval(x - s, y - s, x + s, y + s, fill="#F28DB2", outline="#C95C8A", width=2, tags=t)
    c.create_oval(x - 0.35 * s, y - 0.35 * s, x + 0.35 * s, y + 0.35 * s, fill="", outline="#C95C8A", width=2, tags=t)
    for dx, dy, warna in [(-0.7, -0.2, "#FFD166"), (0.6, -0.4, "#06D6A0"), (0.2, 0.7, "#FFD166"),
                          (-0.4, 0.6, "#118AB2"), (0.7, 0.4, "#FFFFFF")]:
        c.create_rectangle(x + dx * s - 4, y + dy * s - 2, x + dx * s + 4, y + dy * s + 2, fill=warna, outline="", tags=t)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAMA)
        self.geometry(f"{LEBAR}x{TINGGI}")
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self.fc = models.FoodCourt()
        self.cache = []
        self.cache_img = {}
        self.anim_id = None
        self.user_id = ""
        self.keranjang = {}          # {menu_id: jumlah}
        self.kios_keranjang = None
        self.kios_login = None
        self.jam = "12.00"
        self.wadah = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.wadah.pack(fill="both", expand=True)
        self.layar_home()

    # ---------- Bantuan tampilan ----------
    def bersihkan(self):
        if self.anim_id:
            self.after_cancel(self.anim_id)
            self.anim_id = None
        for w in self.wadah.winfo_children():
            w.destroy()

    def tombol(self, parent, teks, perintah, warna=PRIMARY, teks_warna="#FFFFFF", **kw):
        kw.setdefault("corner_radius", 22)
        kw.setdefault("height", 44)
        return ctk.CTkButton(parent, text=teks, command=perintah, fg_color=warna, text_color=teks_warna,
                             hover_color=PRIMARY_HOVER if warna == PRIMARY else warna,
                             font=("Arial", 15, "bold"), **kw)

    def header(self, judul, sub="", back=None, kanan=None):
        bar = ctk.CTkFrame(self.wadah, fg_color=BG, corner_radius=0, height=64)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        if back:
            ctk.CTkButton(bar, text="<", width=36, height=36, corner_radius=18, fg_color=CARD, text_color=PRIMARY,
                          hover_color=SOFT, font=("Arial", 16, "bold"), command=back).pack(side="left", padx=(14, 8))
        kotak = ctk.CTkFrame(bar, fg_color="transparent")
        kotak.pack(side="left", padx=(0 if back else 18, 0))
        ctk.CTkLabel(kotak, text=judul, font=("Arial", 19, "bold"), text_color=TEXT, anchor="w").pack(anchor="w")
        if sub:
            ctk.CTkLabel(kotak, text=sub, font=("Arial", 12), text_color=GRAY, anchor="w").pack(anchor="w")
        if kanan:
            ctk.CTkButton(bar, text=kanan[0], width=84, height=34, corner_radius=17, fg_color=SOFT, text_color=PRIMARY,
                          hover_color=SOFT, font=("Arial", 13, "bold"), command=kanan[1]).pack(side="right", padx=14)

    def ikon(self, nama, warna, ukuran=24):
        kunci = ("ikon", nama, warna, ukuran)
        ci = self.cache_img.get(kunci)
        if ci is None:
            ci = ctk.CTkImage(light_image=ikon_pil(nama, warna, ukuran * 2), size=(ukuran, ukuran))
            self.cache_img[kunci] = ci
        return ci

    def nav(self, item, aktif):
        """Menu bawah melayang berbentuk pil, berisi ikon. item = [(kunci, nama_ikon, perintah)]."""
        luar = ctk.CTkFrame(self.wadah, fg_color="transparent", height=76)
        luar.pack(side="bottom", fill="x")
        luar.pack_propagate(False)
        pil = ctk.CTkFrame(luar, fg_color=PRIMARY, corner_radius=28, height=56)
        pil.pack(fill="x", padx=16, pady=10)
        pil.grid_propagate(False)
        pil.grid_rowconfigure(0, weight=1)
        tombol = {}
        self.nav_ikon = {}
        for i, (kunci, nama, perintah) in enumerate(item):
            pil.grid_columnconfigure(i, weight=1, uniform="nav")   # semua kolom sama lebar
            on = kunci == aktif
            b = ctk.CTkButton(pil, text="", image=self.ikon(nama, PRIMARY if on else "#FFFFFF"), width=10,
                              height=40, corner_radius=20, fg_color="#FFFFFF" if on else PRIMARY,
                              hover_color=SOFT if on else PRIMARY_HOVER, command=perintah)
            b.grid(row=0, column=i, sticky="ew", padx=4, pady=8)
            tombol[kunci] = b
            self.nav_ikon[kunci] = nama
        return tombol

    def nav_pembeli(self, aktif):
        self.nav([("home", "home", self.layar_kios_pembeli), ("cart", "cart", self.layar_keranjang),
                  ("pesanan", "pesanan", self.layar_pesanan_saya), ("keluar", "keluar", self.keluar)], aktif)

    def bar_bawah(self, teks, perintah):
        """Tombol pil lebar di bagian bawah (seperti 'Oformyty zamovlennia' di referensi)."""
        luar = ctk.CTkFrame(self.wadah, fg_color="transparent", height=70)
        luar.pack(side="bottom", fill="x")
        luar.pack_propagate(False)
        self.btn_bar = ctk.CTkButton(luar, text=teks, height=50, corner_radius=25, fg_color=PRIMARY,
                                     hover_color=PRIMARY_HOVER, text_color="#FFFFFF", font=("Arial", 15, "bold"),
                                     command=perintah)
        self.btn_bar.pack(fill="x", padx=16, pady=10)

    def badan(self):
        f = ctk.CTkScrollableFrame(self.wadah, fg_color="transparent")
        f.pack(fill="both", expand=True, padx=8, pady=(0, 4))
        return f

    def kartu(self, parent):
        f = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=16)
        f.pack(fill="x", pady=6, padx=4)
        return f

    def teks_bar(self, awalan="Keranjang"):
        kios = self.fc.cari_kios(self.kios_keranjang) if self.kios_keranjang else None
        total = kios.hitung_total(self.keranjang) if kios else 0
        jumlah = sum(self.keranjang.values())
        return f"{awalan} ({jumlah})  |  {rupiah(total)}"

    def gambar_item(self, m, ukuran):
        """CTkImage: foto yang diunggah penjual, atau ilustrasi makanan kalau belum ada foto."""
        path = self.fc.lokasi_gambar(m)
        ada_foto = bool(path) and os.path.exists(path)
        kunci = (path if ada_foto else (m.nama, m.kategori), ukuran)
        ci = self.cache_img.get(kunci)
        if ci is None:
            try:
                if ada_foto:
                    img = ImageOps.fit(Image.open(path).convert("RGB"), (ukuran * 2, ukuran * 2))
                    img = bulatkan(img, int(0.18 * ukuran * 2))
                else:
                    img = ilustrasi(m.nama, m.kategori, ukuran * 2)
                ci = ctk.CTkImage(light_image=img, size=(ukuran, ukuran))
                self.cache_img[kunci] = ci
            except Exception:
                ci = None
        return ci

    def thumb(self, parent, m, ukuran):
        ci = self.gambar_item(m, ukuran)
        if ci is not None:
            return ctk.CTkLabel(parent, image=ci, text="")
        kotak = ctk.CTkFrame(parent, width=ukuran, height=ukuran, fg_color=SOFT, corner_radius=14)
        kotak.pack_propagate(False)
        ctk.CTkLabel(kotak, text=m.nama[:1].upper(), font=("Arial", ukuran // 2, "bold"),
                     text_color=PRIMARY).pack(expand=True)
        return kotak

    def keluar(self):
        self.user_id = ""
        self.keranjang = {}
        self.kios_keranjang = None
        self.layar_masuk()

    # ---------- 1. Home (splash beranimasi) ----------
    def layar_home(self):
        self.bersihkan()
        c = tk.Canvas(self.wadah, width=LEBAR, height=TINGGI, highlightthickness=0, bg=PRIMARY)
        c.pack(fill="both", expand=True)
        self.canvas = c
        ikon = [(gambar_burger, 195, 200, 58), (gambar_donat, 68, 110, 26), (gambar_minuman, 326, 130, 26),
                (gambar_kentang, 64, 330, 30), (gambar_donat, 328, 335, 22), (gambar_burger, 70, 630, 20),
                (gambar_minuman, 330, 625, 20)]
        self.anim_items = []
        for i, (fungsi, x, y, s) in enumerate(ikon):
            tag = f"ikon{i}"
            fungsi(c, x, y, s, tag)
            self.anim_items.append({"tag": tag, "amp": 8 + s * 0.2, "speed": 0.08 + 0.01 * (i % 4),
                                    "fase": i * 0.9, "dx": 0, "dy": 0})
        c.create_text(195, 410, text=APP_NAMA, font=("Arial", 32, "bold"), fill="#FFFFFF")
        c.create_text(195, 455, text="Pesan dulu, ambil tanpa antre", font=("Arial", 15), fill="#FBE3E3")
        mulai = ctk.CTkButton(c, text="Mulai", width=240, height=52, corner_radius=26, fg_color="#FFFFFF",
                              text_color=PRIMARY, hover_color=SOFT, font=("Arial", 18, "bold"),
                              bg_color=PRIMARY, command=self.layar_masuk)
        c.create_window(195, 560, window=mulai)
        self.t = 0
        self.animasi()

    def animasi(self):
        self.t += 1
        for it in self.anim_items:
            dy = it["amp"] * math.sin(self.t * it["speed"] + it["fase"])
            dx = it["amp"] * 0.4 * math.cos(self.t * it["speed"] * 0.7 + it["fase"])
            self.canvas.move(it["tag"], dx - it["dx"], dy - it["dy"])
            it["dx"], it["dy"] = dx, dy
        self.anim_id = self.after(40, self.animasi)

    # ---------- 2. Masuk: ID, lalu kata sandi untuk penjual ----------
    def layar_masuk(self):
        self.bersihkan()
        ctk.CTkLabel(self.wadah, text="Masuk", font=("Arial", 32, "bold"), text_color=PRIMARY_DARK).pack(pady=(130, 4))
        ctk.CTkLabel(self.wadah, text="Masukkan ID kamu", text_color=GRAY).pack(pady=(0, 20))
        self.entry_id = ctk.CTkEntry(self.wadah, width=320, height=48, corner_radius=24, font=("Arial", 16),
                                     placeholder_text="NIM atau ID kios")
        self.entry_id.pack()
        self.entry_id.bind("<Return>", lambda e: self.proses_masuk())
        self.label_error = ctk.CTkLabel(self.wadah, text="", text_color="#B91C1C", wraplength=320)
        self.label_error.pack(pady=10)
        self.tombol(self.wadah, "Lanjut", self.proses_masuk, width=320, height=48, corner_radius=24).pack()
        ctk.CTkLabel(self.wadah, text="Pembeli: NIM (11 angka)\nPenjual: ID kios (K01 - K10)",
                     text_color=GRAY, justify="center").pack(pady=20)
        ctk.CTkButton(self.wadah, text="Kembali ke Home", fg_color="transparent", text_color=GRAY,
                      hover_color=BG, command=self.layar_home).pack()

    def proses_masuk(self):
        kode = self.entry_id.get()
        peran, kios = self.fc.deteksi_peran(kode)
        if peran == "penjual":
            self.layar_sandi(kios)
        elif peran == "pembeli":
            self.user_id = kode.strip()
            self.keranjang = {}
            self.kios_keranjang = None
            self.layar_kios_pembeli()
        else:
            self.label_error.configure(text="ID tidak dikenali. Pembeli: NIM 11 angka. Penjual: ID kios (contoh K01).")

    def layar_sandi(self, kios):
        self.bersihkan()
        self.kios_login = kios
        ctk.CTkLabel(self.wadah, text="Kata Sandi", font=("Arial", 32, "bold"), text_color=PRIMARY_DARK).pack(pady=(130, 4))
        ctk.CTkLabel(self.wadah, text=f"{kios.nama}  (ID {kios.id})", text_color=GRAY).pack(pady=(0, 20))
        self.entry_pw = ctk.CTkEntry(self.wadah, width=320, height=48, corner_radius=24, font=("Arial", 16),
                                     show="*", placeholder_text="Kata sandi kios")
        self.entry_pw.pack()
        self.entry_pw.bind("<Return>", lambda e: self.proses_sandi())
        self.label_error = ctk.CTkLabel(self.wadah, text="", text_color="#B91C1C", wraplength=320)
        self.label_error.pack(pady=10)
        self.tombol(self.wadah, "Masuk", self.proses_sandi, width=320, height=48, corner_radius=24).pack()
        ctk.CTkButton(self.wadah, text="Kembali", fg_color="transparent", text_color=GRAY,
                      hover_color=BG, command=self.layar_masuk).pack(pady=20)

    def proses_sandi(self):
        if not self.kios_login.cek_password(self.entry_pw.get()):
            self.label_error.configure(text="Kata sandi salah.")
            return
        self.user_id = self.kios_login.id
        self.layar_penjual()

    # ---------- 3. Pembeli ----------
    def layar_kios_pembeli(self):
        self.bersihkan()
        self.nav_pembeli("home")
        # --- bagian atas: judul dan sapaan, rata tengah
        atas = ctk.CTkFrame(self.wadah, fg_color="transparent")
        atas.pack(fill="x", pady=(16, 0))
        judul = ctk.CTkFrame(atas, fg_color="transparent")
        judul.pack()
        logo = tk.Canvas(judul, width=36, height=30, bg=BG, highlightthickness=0)
        logo.pack(side="left")
        gambar_burger(logo, 18, 8, 11, "l")
        ctk.CTkLabel(judul, text=APP_NAMA, font=("Arial", 20, "bold"), text_color=PRIMARY).pack(side="left", padx=(4, 0))
        ctk.CTkLabel(atas, text=f"Halo, {self.user_id}", font=("Arial", 13), text_color=GRAY).pack(pady=(6, 0))
        ctk.CTkLabel(atas, text="Mau makan apa hari ini?", font=("Arial", 22, "bold"),
                     text_color=TEXT).pack(pady=(0, 10))
        # --- seluruh isi di bawahnya bisa digulir
        halaman = ctk.CTkScrollableFrame(self.wadah, fg_color="transparent")
        halaman.pack(fill="both", expand=True, padx=10, pady=(0, 4))
        banner = ctk.CTkFrame(halaman, fg_color=PRIMARY, corner_radius=22, height=96)
        banner.pack(fill="x", padx=10, pady=(0, 12))
        banner.pack_propagate(False)
        teks = ctk.CTkFrame(banner, fg_color="transparent")
        teks.pack(side="left", padx=20)
        ctk.CTkLabel(teks, text="Pesan dulu,\nambil tanpa antre", font=("Arial", 18, "bold"),
                     text_color="#FFFFFF", justify="left").pack(anchor="w")
        ctk.CTkLabel(teks, text=" Tanpa antre ", fg_color=KUNING, text_color="#5A3A00", corner_radius=9,
                     font=("Arial", 11, "bold")).pack(anchor="w", pady=(5, 0))
        ikon = tk.Canvas(banner, width=120, height=90, bg=PRIMARY, highlightthickness=0)
        ikon.pack(side="right", padx=8)
        gambar_burger(ikon, 46, 28, 22, "b")
        gambar_minuman(ikon, 102, 40, 13, "m")
        self.entry_cari = ctk.CTkEntry(halaman, height=42, corner_radius=21, placeholder_text="Cari kios...")
        self.entry_cari.pack(fill="x", padx=10, pady=(0, 14))
        self.entry_cari.bind("<KeyRelease>", lambda e: self.isi_daftar_kios())
        # --- menu populer: tiga kartu bergambar, sama lebar
        populer = [(k, k.menu[0]) for k in self.fc.kios if k.menu][:3]
        if populer:
            ctk.CTkLabel(halaman, text="Menu Populer", font=("Arial", 16, "bold"), text_color=TEXT,
                         anchor="w").pack(fill="x", padx=14, pady=(0, 4))
            baris = ctk.CTkFrame(halaman, fg_color="transparent")
            baris.pack(fill="x", padx=5, pady=(0, 14))
            for i, (k, m) in enumerate(populer):
                baris.grid_columnconfigure(i, weight=1, uniform="pop")
                b = ctk.CTkButton(baris, text=f"{potong(m.nama, 13)}\n{rupiah(m.harga)}",
                                  image=self.gambar_item(m, 84), compound="top", width=10, height=152,
                                  corner_radius=20, fg_color=CARD, text_color=TEXT, hover_color=SOFT,
                                  font=("Arial", 12, "bold"),
                                  command=lambda kid=k.id, kat=m.kategori: self.layar_menu(kid, kat))
                b.grid(row=0, column=i, sticky="ew", padx=5)
        ctk.CTkLabel(halaman, text="Pilih Kios", font=("Arial", 16, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x", padx=14, pady=(0, 2))
        self.daftar_kios = ctk.CTkFrame(halaman, fg_color="transparent")
        self.daftar_kios.pack(fill="x", padx=6)
        self.isi_daftar_kios()

    def isi_daftar_kios(self):
        for w in self.daftar_kios.winfo_children():
            w.destroy()
        kata = self.entry_cari.get().strip().lower()
        ada = False
        for i, k in enumerate(self.fc.kios):
            if kata and kata not in k.nama.lower() and kata not in k.id.lower():
                continue
            ada = True
            warna = WARNA_KIOS[i % len(WARNA_KIOS)]
            kartu = self.kartu(self.daftar_kios)
            banner = ctk.CTkFrame(kartu, fg_color=warna, corner_radius=16, height=60)
            banner.pack(fill="x")
            banner.pack_propagate(False)
            ctk.CTkLabel(banner, text=k.nama, font=("Arial", 16, "bold"), text_color="#FFFFFF").pack(side="left", padx=16)
            ctk.CTkLabel(banner, text=f" ID {k.id} ", fg_color="#FFFFFF", text_color=warna, corner_radius=10,
                         font=("Arial", 12, "bold")).pack(side="right", padx=14)
            bawah = ctk.CTkFrame(kartu, fg_color="transparent")
            bawah.pack(fill="x", padx=16, pady=10)
            ctk.CTkLabel(bawah, text=f"{len(k.menu)} menu", text_color=GRAY).pack(side="left")
            self.tombol(bawah, "Lihat Menu", lambda kid=k.id: self.layar_menu(kid), warna=warna,
                        width=110, height=34, corner_radius=17).pack(side="right")
        if not ada:
            ctk.CTkLabel(self.daftar_kios, text="Kios tidak ditemukan.", text_color=GRAY).pack(pady=40)

    def layar_menu(self, kios_id, kategori="Makanan"):
        self.bersihkan()
        kios = self.fc.cari_kios(kios_id)
        self.header(kios.nama, f"ID {kios.id}", back=self.layar_kios_pembeli)
        self.bar_bawah(self.teks_bar(), self.layar_keranjang)
        chips = ctk.CTkFrame(self.wadah, fg_color="transparent")
        chips.pack(fill="x", padx=14, pady=(0, 6))
        for kat in models.KATEGORI:
            on = kat == kategori
            ctk.CTkButton(chips, text=kat, width=92, height=34, corner_radius=17,
                          fg_color=PRIMARY if on else CHIP, text_color="#FFFFFF" if on else TEXT,
                          hover_color=PRIMARY_HOVER if on else "#DDD6D4", font=("Arial", 13, "bold"),
                          command=lambda k=kat: self.layar_menu(kios_id, k)).pack(side="left", padx=(0, 8))
        daftar = self.badan()
        item_kat = kios.menu_kategori(kategori)
        if not item_kat:
            ctk.CTkLabel(daftar, text=f"Belum ada menu {kategori.lower()}.", text_color=GRAY).pack(pady=40)
        for m in item_kat:
            kartu = self.kartu(daftar)
            self.thumb(kartu, m, 80).pack(side="left", padx=10, pady=10)
            info = ctk.CTkFrame(kartu, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info, text=m.nama, font=("Arial", 15, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
            ctk.CTkLabel(info, text=rupiah(m.harga), font=("Arial", 14, "bold"), text_color=PRIMARY, anchor="w").pack(fill="x")
            ctk.CTkLabel(info, text=teks_stok(m), font=("Arial", 12), text_color=GRAY, anchor="w").pack(fill="x")
            ada = m.stok is None or m.stok > 0
            ctk.CTkButton(kartu, text="+", width=38, height=38, corner_radius=19, font=("Arial", 20, "bold"),
                          fg_color=PRIMARY if ada else "#D1D5DB", hover_color=PRIMARY_HOVER,
                          state="normal" if ada else "disabled",
                          command=lambda mm=m: self.tambah(kios_id, mm)).pack(side="right", padx=12)

    def tambah(self, kios_id, m):
        if self.keranjang and self.kios_keranjang != kios_id:
            if not messagebox.askyesno("Ganti kios?", "Keranjangmu berisi pesanan dari kios lain.\n"
                                       "Kosongkan dan mulai pesanan baru di kios ini?"):
                return
            self.keranjang = {}
        self.kios_keranjang = kios_id
        if m.stok is not None and self.keranjang.get(m.id, 0) >= m.stok:
            messagebox.showinfo("Stok", "Stok tidak cukup untuk menambah lagi.")
            return
        self.keranjang[m.id] = self.keranjang.get(m.id, 0) + 1
        self.btn_bar.configure(text=self.teks_bar())

    def isi_keranjang(self, kios):
        hasil = []
        for menu_id, jumlah in list(self.keranjang.items()):
            m = kios.cari_menu(menu_id)
            if m is None:
                del self.keranjang[menu_id]
            else:
                hasil.append((m, jumlah))
        return hasil

    def balik(self):
        if self.kios_keranjang:
            self.layar_menu(self.kios_keranjang)
        else:
            self.layar_kios_pembeli()

    def layar_keranjang(self):
        self.bersihkan()
        self.header("Keranjang", back=self.balik)
        if not self.keranjang:
            self.nav_pembeli("cart")
            ctk.CTkLabel(self.wadah, text="Keranjang masih kosong", font=("Arial", 18), text_color=GRAY).pack(pady=(140, 14))
            self.tombol(self.wadah, "Pilih Kios", self.layar_kios_pembeli, width=200).pack()
            return
        kios = self.fc.cari_kios(self.kios_keranjang)
        self.bar_bawah(f"Lanjut  |  {rupiah(kios.hitung_total(self.keranjang))}", self.layar_ringkasan)
        ctk.CTkLabel(self.wadah, text=f"Pesanan dari {kios.nama} (ID {kios.id})", font=("Arial", 13, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=18)
        jam = ctk.CTkFrame(self.wadah, fg_color="transparent")
        jam.pack(fill="x", padx=18, pady=6)
        ctk.CTkLabel(jam, text="Jam ambil", text_color=GRAY).pack(side="left")
        om = ctk.CTkOptionMenu(jam, values=JAM_AMBIL, width=120, fg_color=PRIMARY, button_color=PRIMARY_HOVER,
                               command=lambda v: setattr(self, "jam", v))
        om.set(self.jam)
        om.pack(side="right")
        daftar = self.badan()
        for m, jumlah in self.isi_keranjang(kios):
            kartu = self.kartu(daftar)
            self.thumb(kartu, m, 60).pack(side="left", padx=10, pady=10)
            info = ctk.CTkFrame(kartu, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info, text=m.nama, font=("Arial", 14, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
            ctk.CTkLabel(info, text=rupiah(m.harga * jumlah), font=("Arial", 13, "bold"), text_color=PRIMARY,
                         anchor="w").pack(fill="x")
            step = ctk.CTkFrame(kartu, fg_color="transparent")
            step.pack(side="right", padx=10)
            ctk.CTkButton(step, text="-", width=30, height=30, corner_radius=15, fg_color=SOFT, text_color=PRIMARY,
                          hover_color=SOFT, font=("Arial", 16, "bold"),
                          command=lambda mm=m: self.ubah_jumlah(mm, -1)).pack(side="left")
            ctk.CTkLabel(step, text=str(jumlah), width=28, font=("Arial", 14, "bold")).pack(side="left")
            ctk.CTkButton(step, text="+", width=30, height=30, corner_radius=15, fg_color=PRIMARY,
                          hover_color=PRIMARY_HOVER, font=("Arial", 16, "bold"),
                          command=lambda mm=m: self.ubah_jumlah(mm, 1)).pack(side="left")

    def ubah_jumlah(self, m, delta):
        baru = self.keranjang.get(m.id, 0) + delta
        if baru <= 0:
            self.keranjang.pop(m.id, None)
        elif m.stok is not None and baru > m.stok:
            messagebox.showinfo("Stok", "Stok tidak cukup.")
            return
        else:
            self.keranjang[m.id] = baru
        if not self.keranjang:
            self.kios_keranjang = None
        self.layar_keranjang()

    def layar_ringkasan(self):
        self.bersihkan()
        self.header("Ringkasan Pesanan", back=self.layar_keranjang)
        kios = self.fc.cari_kios(self.kios_keranjang)
        total = kios.hitung_total(self.keranjang)
        self.bar_bawah(f"Kirim ke Penjual  |  {rupiah(total)}", self.kirim_ke_penjual)
        kartu = self.kartu(self.wadah)

        def baris(kiri, kanan, tebal=False):
            r = ctk.CTkFrame(kartu, fg_color="transparent")
            r.pack(fill="x", padx=16, pady=3)
            font = ("Arial", 15, "bold") if tebal else ("Arial", 14)
            ctk.CTkLabel(r, text=kiri, font=font, text_color=TEXT if tebal else GRAY).pack(side="left")
            ctk.CTkLabel(r, text=kanan, font=font, text_color=TEXT).pack(side="right")

        ctk.CTkFrame(kartu, height=6, fg_color="transparent").pack()
        baris("Kios", f"{kios.nama} ({kios.id})")
        baris("Pembeli", self.user_id)
        baris("Jam ambil", self.jam)
        ctk.CTkFrame(kartu, height=2, fg_color=SOFT).pack(fill="x", padx=16, pady=6)
        for m, jumlah in self.isi_keranjang(kios):
            baris(f"{m.nama} x{jumlah}", rupiah(m.harga * jumlah))
        ctk.CTkFrame(kartu, height=2, fg_color=SOFT).pack(fill="x", padx=16, pady=6)
        baris("Total", rupiah(total), tebal=True)
        ctk.CTkFrame(kartu, height=6, fg_color="transparent").pack()
        ctk.CTkLabel(self.wadah, text="Penjual akan mengonfirmasi ketersediaan barang dulu.\n"
                     "QRIS tampil setelah pesananmu diterima.", text_color=GRAY, justify="center").pack(pady=10)

    def kirim_ke_penjual(self):
        try:
            p = self.fc.kirim_pesanan(self.user_id, self.kios_keranjang, dict(self.keranjang), self.jam)
        except ValueError as e:
            messagebox.showerror("Pesanan gagal", str(e))
            self.layar_keranjang()
            return
        self.keranjang = {}
        self.kios_keranjang = None
        self.layar_terkirim(p)

    def layar_terkirim(self, p):
        self.bersihkan()
        ctk.CTkLabel(self.wadah, text="Pesanan Terkirim", font=("Arial", 28, "bold"),
                     text_color="#047857").pack(pady=(150, 8))
        ctk.CTkLabel(self.wadah, text=f"{p.kios_nama}\nTotal {rupiah(p.total)}  |  Ambil jam {p.jam_ambil}",
                     text_color=GRAY, justify="center").pack()
        ctk.CTkLabel(self.wadah, text="Menunggu penjual mengonfirmasi ketersediaan.\n"
                     "Setelah diterima, nomor antrean dan QRIS\nmuncul di Pesanan Saya.",
                     justify="center", text_color=TEXT).pack(pady=16)
        self.tombol(self.wadah, "Pesanan Saya", self.layar_pesanan_saya, width=240).pack(pady=4)
        self.tombol(self.wadah, "Pesan Lagi", self.layar_kios_pembeli, warna=SOFT, teks_warna=PRIMARY, width=240).pack(pady=4)

    def layar_bayar(self, kode):
        self.bersihkan()
        p = self.fc.cari_pesanan(kode)
        self.header("Pembayaran QRIS", back=self.layar_pesanan_saya)
        ctk.CTkLabel(self.wadah, text=f"Nomor antrean {p.nomor}", font=("Arial", 22, "bold"),
                     text_color=PRIMARY_DARK).pack(pady=(14, 2))
        ctk.CTkLabel(self.wadah, text=f"{p.kios_nama}\nTotal {rupiah(p.total)}  |  Ambil jam {p.jam_ambil}",
                     text_color=GRAY, justify="center").pack(pady=(0, 12))
        isi = f"FOODCOURT|{p.kios_id}|{p.nomor}|{p.total}"
        if qrcode:
            qr = qrcode.make(isi)
            pil = qr.get_image() if hasattr(qr, "get_image") else qr
            ci = ctk.CTkImage(light_image=pil.convert("RGB").resize((210, 210)), size=(210, 210))
            self.cache.append(ci)
            ctk.CTkLabel(self.wadah, image=ci, text="").pack()
        else:
            ctk.CTkLabel(self.wadah, text="[QR] (library qrcode belum terpasang)", text_color=GRAY).pack(pady=30)
        ctk.CTkLabel(self.wadah, text="QRIS simulasi, bukan pembayaran sungguhan", text_color=GRAY).pack(pady=8)
        self.tombol(self.wadah, "Saya Sudah Bayar", lambda: self.konfirmasi_bayar(kode), width=280, height=48).pack(pady=10)

    def konfirmasi_bayar(self, kode):
        try:
            p = self.fc.bayar_pesanan(kode)
        except ValueError as e:
            messagebox.showerror("Pembayaran gagal", str(e))
            self.layar_pesanan_saya()
            return
        self.layar_sukses(p.nomor, p.jam_ambil)

    def layar_sukses(self, nomor, jam):
        self.bersihkan()
        ctk.CTkLabel(self.wadah, text="Pembayaran Berhasil!", font=("Arial", 28, "bold"),
                     text_color="#047857").pack(pady=(130, 8))
        ctk.CTkLabel(self.wadah, text="Nomor antreanmu", text_color=GRAY).pack()
        ctk.CTkLabel(self.wadah, text=nomor, font=("Arial", 52, "bold"), text_color=PRIMARY_DARK).pack(pady=6)
        ctk.CTkLabel(self.wadah, text=f"Ambil pesanan jam {jam}.\nTunjukkan nomor ini ke penjual.",
                     justify="center").pack(pady=10)
        self.tombol(self.wadah, "Pesanan Saya", self.layar_pesanan_saya, width=240).pack(pady=4)
        self.tombol(self.wadah, "Pesan Lagi", self.layar_kios_pembeli, warna=SOFT, teks_warna=PRIMARY, width=240).pack(pady=4)

    def kartu_pesanan(self, parent, p, awal, aksi=()):
        kartu = self.kartu(parent)
        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=14, pady=(10, 2))
        judul = f"No. {p.nomor}" if p.nomor else f"Pesanan {p.kode}"
        ctk.CTkLabel(atas, text=judul, font=("Arial", 16, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(atas, text=f"  {p.status}  ", fg_color=WARNA_STATUS.get(p.status, GRAY), text_color="#FFFFFF",
                     corner_radius=10, font=("Arial", 12, "bold")).pack(side="right")
        ctk.CTkLabel(kartu, text=p.items, text_color=TEXT, anchor="w", justify="left",
                     wraplength=320).pack(fill="x", padx=14)
        ctk.CTkLabel(kartu, text=f"{awal}\nAmbil jam {p.jam_ambil}  |  Total {rupiah(p.total)}", text_color=GRAY,
                     font=("Arial", 12), anchor="w", justify="left").pack(fill="x", padx=14, pady=(2, 8))
        if aksi:
            baris = ctk.CTkFrame(kartu, fg_color="transparent")
            baris.pack(fill="x", padx=11, pady=(0, 12))
            for a in aksi:                 # a = (teks, perintah) atau (teks, perintah, warna)
                warna = a[2] if len(a) > 2 else PRIMARY
                self.tombol(baris, a[0], a[1], warna=warna, height=36, corner_radius=18).pack(
                    side="left", expand=True, fill="x", padx=3)

    def layar_pesanan_saya(self):
        self.bersihkan()
        self.header("Pesanan Saya", kanan=("Muat Ulang", self.layar_pesanan_saya))
        self.nav_pembeli("pesanan")
        daftar = self.badan()
        pesanan = self.fc.daftar_pesanan(pembeli_id=self.user_id)
        if not pesanan:
            ctk.CTkLabel(daftar, text="Belum ada pesanan.", text_color=GRAY).pack(pady=50)
        for p in pesanan:
            aksi = []
            if p.status == models.MENUNGGU_BAYAR:
                aksi = [("Bayar QRIS", lambda k=p.kode: self.layar_bayar(k))]
            self.kartu_pesanan(daftar, p, p.kios_nama, aksi)

    # ---------- 4. Penjual ----------
    def layar_penjual(self):
        self.bersihkan()
        kios = self.fc.cari_kios(self.user_id)
        self.header(kios.nama, f"Dasbor penjual  |  ID {kios.id}", kanan=("Keluar", self.keluar))
        self.nav_btn = self.nav([("pesanan", "pesanan", lambda: self.tampil_tab("pesanan")),
                                 ("tambah", "tambah", lambda: self.tampil_tab("tambah")),
                                 ("barang", "barang", lambda: self.tampil_tab("barang")),
                                 ("akun", "akun", lambda: self.tampil_tab("akun"))], "pesanan")
        isi = ctk.CTkFrame(self.wadah, fg_color="transparent")
        isi.pack(fill="both", expand=True, padx=8)
        self.tab_pesanan = ctk.CTkFrame(isi, fg_color="transparent")
        self.tab_tambah = ctk.CTkFrame(isi, fg_color="transparent")
        self.tab_barang = ctk.CTkFrame(isi, fg_color="transparent")
        self.tab_akun = ctk.CTkFrame(isi, fg_color="transparent")
        self.tabs = {"pesanan": self.tab_pesanan, "tambah": self.tab_tambah,
                     "barang": self.tab_barang, "akun": self.tab_akun}
        self.isi_tambah()
        self.isi_akun()
        self.tampil_tab("pesanan")

    def tampil_tab(self, kunci):
        for k, f in self.tabs.items():
            f.pack_forget()
            self.nav_btn[k].configure(fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
                                      image=self.ikon(self.nav_ikon[k], "#FFFFFF"))
        if kunci == "pesanan":
            self.isi_pesanan()
        elif kunci == "barang":
            self.isi_barang()
        self.tabs[kunci].pack(fill="both", expand=True)
        self.nav_btn[kunci].configure(fg_color="#FFFFFF", hover_color=SOFT,
                                      image=self.ikon(self.nav_ikon[kunci], PRIMARY))

    def isi_pesanan(self):
        for w in self.tab_pesanan.winfo_children():
            w.destroy()
        self.tombol(self.tab_pesanan, "Muat Ulang", self.isi_pesanan, warna=SOFT, teks_warna=PRIMARY,
                    width=110, height=32, corner_radius=16).pack(anchor="e", padx=8, pady=(0, 4))
        daftar = ctk.CTkScrollableFrame(self.tab_pesanan, fg_color="transparent")
        daftar.pack(fill="both", expand=True)
        pesanan = self.fc.daftar_pesanan(kios_id=self.user_id)
        if not pesanan:
            ctk.CTkLabel(daftar, text="Belum ada pesanan masuk.", text_color=GRAY).pack(pady=50)
        for p in pesanan:
            if p.status == models.MENUNGGU_KONFIRMASI:
                aksi = [("Ada", lambda k=p.kode: self.terima(k), "#047857"),
                        ("Tidak ada", lambda k=p.kode: self.tolak(k), "#B91C1C")]
            elif p.status_berikutnya():
                aksi = [(p.status_berikutnya(), lambda k=p.kode, b=p.status_berikutnya(): self.ganti_status(k, b))]
            else:
                aksi = []
            self.kartu_pesanan(daftar, p, f"Pembeli {p.pembeli}", aksi)

    def terima(self, kode):
        try:
            self.fc.terima_pesanan(kode)
        except ValueError as e:
            messagebox.showerror("Tidak bisa diterima", str(e))
        self.isi_pesanan()
        self.isi_barang()

    def tolak(self, kode):
        if messagebox.askyesno("Tolak pesanan", "Barang tidak ada? Pesanan akan dibatalkan dan pembeli diberi tahu."):
            try:
                self.fc.tolak_pesanan(kode)
            except ValueError as e:
                messagebox.showerror("Gagal", str(e))
        self.isi_pesanan()

    def ganti_status(self, kode, status):
        try:
            self.fc.ubah_status(kode, status)
        except ValueError as e:
            messagebox.showerror("Gagal", str(e))
        self.isi_pesanan()

    def isi_tambah(self):
        for w in self.tab_tambah.winfo_children():
            w.destroy()
        self.path_gambar = ""
        form = ctk.CTkFrame(self.tab_tambah, fg_color="transparent")
        form.pack(pady=6)
        ctk.CTkLabel(form, text="Tambah Barang", font=("Arial", 18, "bold"), text_color=TEXT).pack(pady=(0, 8))
        opsi = dict(width=320, height=42, corner_radius=21)
        self.e_nama = ctk.CTkEntry(form, placeholder_text="Nama barang", **opsi)
        self.e_nama.pack(pady=4)
        self.e_harga = ctk.CTkEntry(form, placeholder_text="Harga (angka, contoh 15000)", **opsi)
        self.e_harga.pack(pady=4)
        self.e_stok = ctk.CTkEntry(form, placeholder_text="Stok (opsional)", **opsi)
        self.e_stok.pack(pady=4)
        self.om_kat = ctk.CTkOptionMenu(form, values=models.KATEGORI, width=320, height=42, corner_radius=21,
                                        fg_color=PRIMARY, button_color=PRIMARY_HOVER)
        self.om_kat.pack(pady=4)
        gbr = ctk.CTkFrame(form, fg_color="transparent")
        gbr.pack(pady=6)
        self.tombol(gbr, "Pilih Gambar", self.pilih_gambar, warna=SOFT, teks_warna=PRIMARY, width=130, height=36,
                    corner_radius=18).pack(side="left", padx=6)
        self.lbl_prev = ctk.CTkLabel(gbr, text="Belum ada gambar", text_color=GRAY, width=150)
        self.lbl_prev.pack(side="left")
        self.tombol(form, "Posting", self.posting, width=320, height=46, corner_radius=23).pack(pady=10)

    def pilih_gambar(self):
        path = filedialog.askopenfilename(title="Pilih foto barang",
                                          filetypes=[("Gambar", "*.png *.jpg *.jpeg *.webp")])
        if not path:
            return
        self.path_gambar = path
        img = Image.open(path).convert("RGB")
        img.thumbnail((110, 110))
        ci = ctk.CTkImage(light_image=img, size=img.size)
        self.cache.append(ci)
        self.lbl_prev.configure(image=ci, text="")

    def posting(self):
        nama = self.e_nama.get().strip()
        teks_stok_input = self.e_stok.get().strip()
        try:
            harga = int(self.e_harga.get())
            stok = int(teks_stok_input) if teks_stok_input else None
        except ValueError:
            messagebox.showwarning("Cek input", "Harga harus berupa angka. Stok boleh dikosongkan atau diisi angka.")
            return
        if not nama or harga <= 0 or (stok is not None and stok < 0):
            messagebox.showwarning("Cek input", "Nama harus diisi, harga lebih dari 0, stok tidak boleh negatif.")
            return
        self.fc.tambah_menu(self.user_id, nama, harga, stok, self.om_kat.get(), self.path_gambar)
        messagebox.showinfo("Berhasil", f"{nama} berhasil diposting.")
        self.isi_tambah()
        self.isi_barang()

    def isi_barang(self):
        for w in self.tab_barang.winfo_children():
            w.destroy()
        daftar = ctk.CTkScrollableFrame(self.tab_barang, fg_color="transparent")
        daftar.pack(fill="both", expand=True)
        kios = self.fc.cari_kios(self.user_id)
        if not kios.menu:
            ctk.CTkLabel(daftar, text="Belum ada barang.\nTambahkan lewat menu Tambah.", text_color=GRAY).pack(pady=50)
        for m in kios.menu:
            kartu = self.kartu(daftar)
            self.thumb(kartu, m, 56).pack(side="left", padx=10, pady=10)
            info = ctk.CTkFrame(kartu, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info, text=m.nama, font=("Arial", 14, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
            ctk.CTkLabel(info, text=f"{m.kategori}  |  {rupiah(m.harga)}", font=("Arial", 12), text_color=GRAY,
                         anchor="w").pack(fill="x")
            ctk.CTkLabel(info, text=teks_stok(m, True), font=("Arial", 12), text_color=GRAY, anchor="w").pack(fill="x")
            ctk.CTkButton(kartu, text="Hapus", width=62, height=32, corner_radius=16, fg_color="#B91C1C",
                          hover_color="#991B1B", command=lambda mm=m: self.hapus(mm)).pack(side="right", padx=10)

    def hapus(self, m):
        if messagebox.askyesno("Hapus barang", f"Hapus {m.nama}?"):
            self.fc.hapus_menu(self.user_id, m.id)
            self.isi_barang()

    def isi_akun(self):
        for w in self.tab_akun.winfo_children():
            w.destroy()
        form = ctk.CTkFrame(self.tab_akun, fg_color="transparent")
        form.pack(pady=10)
        ctk.CTkLabel(form, text="Ganti Kata Sandi", font=("Arial", 18, "bold"), text_color=TEXT).pack()
        ctk.CTkLabel(form, text=f"ID kios: {self.user_id}", text_color=GRAY).pack(pady=(0, 10))
        opsi = dict(width=320, height=42, corner_radius=21, show="*")
        self.pw_lama = ctk.CTkEntry(form, placeholder_text="Kata sandi lama", **opsi)
        self.pw_lama.pack(pady=4)
        self.pw_baru = ctk.CTkEntry(form, placeholder_text="Kata sandi baru (min. 6 karakter)", **opsi)
        self.pw_baru.pack(pady=4)
        self.pw_ulang = ctk.CTkEntry(form, placeholder_text="Ulangi kata sandi baru", **opsi)
        self.pw_ulang.pack(pady=4)
        self.lbl_pw = ctk.CTkLabel(form, text="", wraplength=320)
        self.lbl_pw.pack(pady=6)
        self.tombol(form, "Simpan Kata Sandi", self.ganti_password, width=320, height=46, corner_radius=23).pack()

    def ganti_password(self):
        if self.pw_baru.get() != self.pw_ulang.get():
            self.lbl_pw.configure(text="Konfirmasi kata sandi baru tidak sama.", text_color="#B91C1C")
            return
        try:
            self.fc.ganti_password(self.user_id, self.pw_lama.get(), self.pw_baru.get())
        except ValueError as e:
            self.lbl_pw.configure(text=str(e), text_color="#B91C1C")
            return
        messagebox.showinfo("Berhasil", "Kata sandi berhasil diganti. Pakai kata sandi baru saat masuk berikutnya.")
        self.isi_akun()


if __name__ == "__main__":
    App().mainloop()