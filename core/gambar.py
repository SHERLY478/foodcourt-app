from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from core.config import WARNA, rupiah

GRADASI = {
    "Makanan": ("#D4193C", "#540012"),
    "Minuman": ("#FF6B7A", "#8F001A"),
    "Snack": ("#8F001A", "#2B010B"),
    "Kios": ("#D4193C", "#2B010B"),
}
EMOJI_KATEGORI = {"Makanan": "🍛", "Minuman": "🧋", "Snack": "🍟",
                  "Kios": "🍽️"}
EMOJI_KATA = {"ayam": "🍗", "mie": "🍜", "mi": "🍜", "bakso": "🍲",
              "soto": "🍲", "sate": "🍢", "burger": "🍔", "pizza": "🍕",
              "roti": "🍞", "kopi": "☕", "teh": "🍵", "jus": "🥤",
              "nasi": "🍚", "telur": "🍳", "kentang": "🍟", "es": "🧋"}


def cari_font(ukuran, tebal=False):
    if tebal:
        daftar = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    else:
        daftar = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    for nama in daftar:
        try:
            return ImageFont.truetype(nama, ukuran)
        except OSError:
            pass
    return ImageFont.load_default(ukuran)


def font_emoji(ukuran):
    try:
        return ImageFont.truetype("seguiemj.ttf", ukuran)
    except OSError:
        return None


def pilih_emoji(nama, kategori):
    for kata in nama.lower().split():
        if kata in EMOJI_KATA:
            return EMOJI_KATA[kata]
    return EMOJI_KATEGORI.get(kategori, "🍽️")


def hex_ke_rgb(kode):
    return (int(kode[1:3], 16), int(kode[3:5], 16), int(kode[5:7], 16))


def gradasi(ukuran, warna_atas, warna_bawah):
    lebar, tinggi = ukuran
    gambar = Image.new("RGB", ukuran)
    pena = ImageDraw.Draw(gambar)
    atas = hex_ke_rgb(warna_atas)
    bawah = hex_ke_rgb(warna_bawah)
    for y in range(tinggi):
        t = y / max(tinggi - 1, 1)
        warna = (int(atas[0] + (bawah[0] - atas[0]) * t),
                 int(atas[1] + (bawah[1] - atas[1]) * t),
                 int(atas[2] + (bawah[2] - atas[2]) * t))
        pena.line([(0, y), (lebar, y)], fill=warna)
    return gambar


def ilustrasi_makanan(nama, kategori, ukuran=(300, 200), posisi=0.5):
    atas, bawah = GRADASI.get(kategori, GRADASI["Makanan"])
    gambar = gradasi(ukuran, atas, bawah)
    pena = ImageDraw.Draw(gambar)
    tengah = (int(ukuran[0] * posisi), ukuran[1] // 2)
    font = font_emoji(int(min(ukuran) * 0.5))
    if font is not None:
        try:
            pena.text(tengah, pilih_emoji(nama, kategori), font=font,
                      embedded_color=True, anchor="mm")
            return gambar
        except (OSError, ValueError):
            pass
    huruf = (nama.strip()[:1] or "F").upper()
    pena.text(tengah, huruf, font=cari_font(int(min(ukuran) * 0.5), True),
              fill=WARNA["pucat"], anchor="mm")
    return gambar


def buat_logo(lebar=600):
    tinggi = int(lebar * 0.72)
    gambar = Image.new("RGBA", (lebar, tinggi), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)

    tengah_y = int(tinggi * 0.32)
    emoji_berhasil = False
    for teks, x, ukuran in (("🍕", 0.29, 0.30), ("🥤", 0.71, 0.30),
                            ("🍔", 0.50, 0.42)):
        font = font_emoji(int(tinggi * ukuran))
        if font is None:
            break
        try:
            pena.text((int(lebar * x), tengah_y), teks, font=font,
                      embedded_color=True, anchor="mm")
            emoji_berhasil = True
        except (OSError, ValueError):
            break
    if not emoji_berhasil:
        cx = lebar // 2
        r = int(tinggi * 0.24)
        pena.ellipse([cx - r, tengah_y - r, cx + r, tengah_y + r],
                     fill=WARNA["utama"])
        r2 = int(r * 0.72)
        pena.ellipse([cx - r2, tengah_y - r2, cx + r2, tengah_y + r2],
                     fill=WARNA["pucat"])
        pena.text((cx, tengah_y), "F", font=cari_font(int(r * 1.1), True),
                  fill=WARNA["utama"], anchor="mm")

    font = cari_font(int(lebar * 0.15), True)
    lebar_food = pena.textlength("Food", font=font)
    lebar_esa = pena.textlength("Esa", font=font)
    x_awal = (lebar - (lebar_food + lebar_esa)) / 2
    y_teks = int(tinggi * 0.78)
    pena.text((x_awal, y_teks), "Food", font=font, fill=WARNA["tua"],
              anchor="ls")
    pena.text((x_awal + lebar_food, y_teks), "Esa", font=font,
              fill=WARNA["utama"], anchor="ls")

    kiri = int(lebar * 0.22)
    kanan = int(lebar * 0.78)
    atas = y_teks + int(tinggi * 0.02)
    pena.arc([kiri, atas - int(tinggi * 0.10), kanan, atas + int(tinggi * 0.10)],
             start=20, end=160, fill=WARNA["muda"], width=max(4, lebar // 90))
    return gambar


def garis_ikon(pena, titik, skala, warna, tebal):
    daftar = [(x * skala, y * skala) for x, y in titik]
    pena.line(daftar, fill=warna, width=tebal, joint="curve")
    jari = tebal / 2
    for x, y in (daftar[0], daftar[-1]):
        pena.ellipse([x - jari, y - jari, x + jari, y + jari], fill=warna)


def buat_ikon(nama, ukuran=66, warna="#FFFFFF"):
    besar = 8
    sisi = ukuran * besar
    skala = sisi / 24
    tebal = int(2.2 * skala)
    kanvas = Image.new("RGBA", (sisi, sisi), (0, 0, 0, 0))
    pena = ImageDraw.Draw(kanvas)

    if nama == "beranda":
        garis_ikon(pena, [(3, 11), (12, 3), (21, 11)], skala, warna, tebal)
        garis_ikon(pena, [(5.5, 10), (5.5, 20.5), (18.5, 20.5), (18.5, 10)],
                   skala, warna, tebal)
        garis_ikon(pena, [(10, 20.5), (10, 15), (14, 15), (14, 20.5)],
                   skala, warna, tebal)
    elif nama == "keranjang":
        garis_ikon(pena, [(2, 4), (5, 4), (7.5, 15), (18.5, 15), (21, 7),
                          (6, 7)], skala, warna, tebal)
        for x in (9.5, 17):
            pena.ellipse([(x - 1.7) * skala, 17.8 * skala,
                          (x + 1.7) * skala, 21.2 * skala], fill=warna)
    elif nama == "pesanan":
        pena.rounded_rectangle([5 * skala, 3 * skala, 19 * skala, 21 * skala],
                               int(2.5 * skala), outline=warna, width=tebal)
        garis_ikon(pena, [(8.5, 8), (15.5, 8)], skala, warna, tebal)
        garis_ikon(pena, [(8.5, 12), (15.5, 12)], skala, warna, tebal)
        garis_ikon(pena, [(8.5, 16), (12.5, 16)], skala, warna, tebal)
    elif nama == "keluar":
        garis_ikon(pena, [(10, 4), (5, 4), (5, 20), (10, 20)],
                   skala, warna, tebal)
        garis_ikon(pena, [(9, 12), (20, 12)], skala, warna, tebal)
        garis_ikon(pena, [(16, 8), (20, 12), (16, 16)], skala, warna, tebal)
    elif nama == "tambah":
        pena.ellipse([3 * skala, 3 * skala, 21 * skala, 21 * skala],
                     outline=warna, width=tebal)
        garis_ikon(pena, [(12, 7.5), (12, 16.5)], skala, warna, tebal)
        garis_ikon(pena, [(7.5, 12), (16.5, 12)], skala, warna, tebal)
    elif nama == "barang":
        garis_ikon(pena, [(12, 3), (20, 7.5), (20, 16.5), (12, 21),
                          (4, 16.5), (4, 7.5), (12, 3)], skala, warna, tebal)
        garis_ikon(pena, [(4, 7.5), (12, 12), (20, 7.5)], skala, warna, tebal)
        garis_ikon(pena, [(12, 12), (12, 21)], skala, warna, tebal)
    elif nama == "akun":
        pena.ellipse([8 * skala, 3.5 * skala, 16 * skala, 11.5 * skala],
                     outline=warna, width=tebal)
        pena.arc([4 * skala, 13.5 * skala, 20 * skala, 29 * skala],
                 start=180, end=360, fill=warna, width=tebal)
    elif nama == "ringkasan":
        for kiri, atas in ((4.5, 12), (10, 7), (15.5, 3.5)):
            pena.rounded_rectangle(
                [kiri * skala, atas * skala, (kiri + 4) * skala, 20.5 * skala],
                int(1 * skala), fill=warna)
    elif nama == "kios":
        garis_ikon(pena, [(3, 9), (5, 4), (19, 4), (21, 9), (3, 9)],
                   skala, warna, tebal)
        garis_ikon(pena, [(5, 9), (5, 20.5), (19, 20.5), (19, 9)],
                   skala, warna, tebal)
        garis_ikon(pena, [(10, 20.5), (10, 14), (14, 14), (14, 20.5)],
                   skala, warna, tebal)
    elif nama == "pembeli":
        pena.ellipse([5 * skala, 4.5 * skala, 12 * skala, 11.5 * skala],
                     outline=warna, width=tebal)
        pena.arc([2 * skala, 14 * skala, 15 * skala, 27 * skala],
                 start=180, end=360, fill=warna, width=tebal)
        pena.ellipse([14 * skala, 6 * skala, 19.5 * skala, 11.5 * skala],
                     outline=warna, width=tebal)
        pena.arc([13.5 * skala, 15 * skala, 22.5 * skala, 24 * skala],
                 start=180, end=360, fill=warna, width=tebal)
    return kanvas.resize((ukuran, ukuran), Image.LANCZOS)


def bulatkan(gambar, radius):
    gambar = gambar.convert("RGBA")
    topeng = Image.new("L", gambar.size, 0)
    ImageDraw.Draw(topeng).rounded_rectangle(
        [0, 0, gambar.size[0] - 1, gambar.size[1] - 1], radius, fill=255)
    gambar.putalpha(topeng)
    return gambar


def muat_gambar(path_foto, nama, kategori, ukuran, radius=18, posisi=0.5):
    gambar = None
    if path_foto:
        try:
            with Image.open(path_foto) as sumber:
                gambar = ImageOps.fit(sumber.convert("RGB"), ukuran)
        except (OSError, ValueError):
            gambar = None
    if gambar is None:
        gambar = ilustrasi_makanan(nama, kategori, ukuran, posisi)
    return bulatkan(gambar, radius)


def tambah_tombol_kembali(gambar, pusat, diameter):
    besar = 4
    lebar, tinggi = gambar.size
    lapisan = Image.new("RGBA", (lebar * besar, tinggi * besar), (0, 0, 0, 0))
    pena = ImageDraw.Draw(lapisan)
    cx = pusat[0] * besar
    cy = pusat[1] * besar
    r = diameter * besar / 2
    pena.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WARNA["putih"])
    titik = [(cx + r * 0.16, cy - r * 0.42), (cx - r * 0.2, cy),
             (cx + r * 0.16, cy + r * 0.42)]
    tebal = int(r * 0.2)
    pena.line(titik, fill=WARNA["merah"], width=tebal, joint="curve")
    jari = tebal / 2
    for x, y in (titik[0], titik[-1]):
        pena.ellipse([x - jari, y - jari, x + jari, y + jari],
                     fill=WARNA["merah"])
    lapisan = lapisan.resize((lebar, tinggi), Image.LANCZOS)
    return Image.alpha_composite(gambar.convert("RGBA"), lapisan)


def buat_qr(teks, ukuran=260):
    import qrcode
    qr = qrcode.QRCode(border=2, box_size=10)
    qr.add_data(teks)
    qr.make(fit=True)
    hasil = qr.make_image(fill_color=WARNA["tua"], back_color="white")
    gambar = hasil.get_image().convert("RGB")
    return gambar.resize((ukuran, ukuran), Image.NEAREST)


def buat_struk(pesanan, path_simpan):
    lebar = 390
    tepi = 24
    f_judul = cari_font(26, True)
    f_tebal = cari_font(16, True)
    f_biasa = cari_font(15)
    f_kecil = cari_font(13)

    jumlah_baris = len(pesanan.item)
    for i in pesanan.item:
        if i.catatan:
            jumlah_baris += 1
    gambar = Image.new("RGB", (lebar, 520 + jumlah_baris * 26), WARNA["putih"])
    pena = ImageDraw.Draw(gambar)

    pena.rectangle([0, 0, lebar, 110], fill=WARNA["utama"])
    pena.text((lebar // 2, 42), "FoodEsa", font=f_judul, fill=WARNA["putih"],
              anchor="mm")
    pena.text((lebar // 2, 78), "Purchase Receipt", font=f_biasa,
              fill=WARNA["pucat"], anchor="mm")

    y = 130
    keterangan = [("Outlet", pesanan.nama_kios),
                  ("Queue no.", pesanan.teks_antrean()),
                  ("Order ID", pesanan.id_pesanan),
                  ("Date", pesanan.waktu),
                  ("Pickup time", pesanan.jam_ambil),
                  ("Buyer", pesanan.nama_pembeli)]
    for kiri, kanan in keterangan:
        pena.text((tepi, y), kiri, font=f_biasa, fill=WARNA["abu"])
        pena.text((lebar - tepi, y), kanan, font=f_tebal, fill=WARNA["tua"],
                  anchor="ra")
        y += 26

    y += 8
    pena.line([(tepi, y), (lebar - tepi, y)], fill=WARNA["muda"], width=2)
    y += 14
    for i in pesanan.item:
        pena.text((tepi, y), f"{i.jumlah}x {i.nama}", font=f_biasa,
                  fill=WARNA["tua"])
        pena.text((lebar - tepi, y), rupiah(i.subtotal), font=f_biasa,
                  fill=WARNA["tua"], anchor="ra")
        y += 26
        if i.catatan:
            pena.text((tepi + 12, y), "Note: " + i.catatan, font=f_kecil,
                      fill=WARNA["abu"])
            y += 26

    y += 6
    pena.line([(tepi, y), (lebar - tepi, y)], fill=WARNA["muda"], width=2)
    y += 14
    pena.text((tepi, y), "TOTAL", font=f_tebal, fill=WARNA["tua"])
    pena.text((lebar - tepi, y), rupiah(pesanan.total), font=f_tebal,
              fill=WARNA["utama"], anchor="ra")

    y += 40
    pena.rounded_rectangle([tepi, y, lebar - tepi, y + 40], 20,
                           fill=WARNA["pucat"])
    pena.text((lebar // 2, y + 20), "PAID - QRIS (simulated)", font=f_tebal,
              fill=WARNA["merah"], anchor="mm")
    y += 62
    pena.text((lebar // 2, y), "Show this receipt when picking up your order",
              font=f_kecil, fill=WARNA["abu"], anchor="mm")

    gambar = gambar.crop((0, 0, lebar, y + 30))
    gambar.save(Path(path_simpan), "PNG")
    return Path(path_simpan)