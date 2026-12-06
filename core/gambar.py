"""
gambar.py - Semua pengolahan gambar (memakai Pillow).

 - buat_logo         : logo FoodEsa (emoji makanan + tulisan) untuk halaman depan
 - ilustrasi_makanan : gambar pengganti otomatis bila menu belum punya foto
 - muat_gambar       : foto asli (dipotong pas) atau ilustrasi, sudut melengkung
 - buat_qr           : QRIS simulasi (library qrcode; cadangan: pola kotak)
 - buat_struk        : struk pembelian berupa gambar PNG
"""
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from core.config import KATEGORI_MENU, WARNA, rupiah

# Pasangan warna gradasi per kategori (dari palet Cherry Cola)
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
    """Cari font yang tersedia di komputer (Windows lalu Linux)."""
    daftar = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if tebal
              else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
    for nama in daftar:
        try:
            return ImageFont.truetype(nama, ukuran)
        except OSError:
            continue
    return ImageFont.load_default(ukuran)


def _font_emoji(ukuran):
    try:
        return ImageFont.truetype("seguiemj.ttf", ukuran)   # Windows
    except OSError:
        return None


def pilih_emoji(nama, kategori):
    for kata in nama.lower().split():
        if kata in EMOJI_KATA:
            return EMOJI_KATA[kata]
    return EMOJI_KATEGORI.get(kategori, "🍽️")


def _gradasi(ukuran, warna_atas, warna_bawah):
    lebar, tinggi = ukuran
    gambar = Image.new("RGB", ukuran, warna_atas)
    pena = ImageDraw.Draw(gambar)
    atas = tuple(int(warna_atas[i:i + 2], 16) for i in (1, 3, 5))
    bawah = tuple(int(warna_bawah[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(tinggi):
        t = y / max(tinggi - 1, 1)
        warna = tuple(int(atas[k] + (bawah[k] - atas[k]) * t)
                      for k in range(3))
        pena.line([(0, y), (lebar, y)], fill=warna)
    return gambar


def ilustrasi_makanan(nama, kategori, ukuran=(300, 200)):
    """Gambar gradasi dengan emoji makanan; huruf awal bila emoji gagal."""
    atas, bawah = GRADASI.get(kategori, GRADASI["Makanan"])
    gambar = _gradasi(ukuran, atas, bawah)
    pena = ImageDraw.Draw(gambar)
    tengah = (ukuran[0] // 2, ukuran[1] // 2)
    font = _font_emoji(int(min(ukuran) * 0.5))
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
    """
    Logo FoodEsa: kumpulan emoji makanan di atas, tulisan 'FoodEsa' di bawah
    dengan garis lengkung di bawahnya. Hasil RGBA berlatar transparan.
    Bila font emoji tidak ada, diganti piring sederhana berhuruf F.
    """
    tinggi = int(lebar * 0.72)
    gambar = Image.new("RGBA", (lebar, tinggi), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)

    # ---- bagian atas: kumpulan makanan
    tengah_y = int(tinggi * 0.32)
    emoji_ok = False
    for teks, x, ukuran in (("🍕", 0.29, 0.30), ("🥤", 0.71, 0.30),
                            ("🍔", 0.50, 0.42)):
        font = _font_emoji(int(tinggi * ukuran))
        if font is None:
            break
        try:
            pena.text((int(lebar * x), tengah_y), teks, font=font,
                      embedded_color=True, anchor="mm")
            emoji_ok = True
        except (OSError, ValueError):
            break
    if not emoji_ok:
        r = int(tinggi * 0.24)
        cx = lebar // 2
        pena.ellipse([cx - r, tengah_y - r, cx + r, tengah_y + r],
                     fill=WARNA["utama"])
        r2 = int(r * 0.72)
        pena.ellipse([cx - r2, tengah_y - r2, cx + r2, tengah_y + r2],
                     fill=WARNA["pucat"])
        pena.text((cx, tengah_y), "F", font=cari_font(int(r * 1.1), True),
                  fill=WARNA["utama"], anchor="mm")

    # ---- bagian bawah: tulisan Food (tua) + Esa (merah)
    font = cari_font(int(lebar * 0.15), True)
    lebar_food = pena.textlength("Food", font=font)
    lebar_esa = pena.textlength("Esa", font=font)
    x0 = (lebar - (lebar_food + lebar_esa)) / 2
    y_teks = int(tinggi * 0.78)
    pena.text((x0, y_teks), "Food", font=font, fill=WARNA["tua"], anchor="ls")
    pena.text((x0 + lebar_food, y_teks), "Esa", font=font,
              fill=WARNA["utama"], anchor="ls")

    # ---- garis lengkung di bawah tulisan
    kiri, kanan = int(lebar * 0.22), int(lebar * 0.78)
    atas = y_teks + int(tinggi * 0.02)
    pena.arc([kiri, atas - int(tinggi * 0.10), kanan, atas + int(tinggi * 0.10)],
             start=20, end=160, fill=WARNA["muda"], width=max(4, lebar // 90))
    return gambar


def bulatkan(gambar, radius):
    """Buat sudut gambar melengkung (hasil RGBA dengan sudut transparan)."""
    gambar = gambar.convert("RGBA")
    topeng = Image.new("L", gambar.size, 0)
    ImageDraw.Draw(topeng).rounded_rectangle(
        [0, 0, gambar.size[0] - 1, gambar.size[1] - 1], radius, fill=255)
    gambar.putalpha(topeng)
    return gambar


def muat_gambar(path_foto, nama, kategori, ukuran, radius=18):
    """
    Foto asli bila ada (dipotong supaya pas ukuran), kalau tidak ada atau
    rusak dipakai ilustrasi otomatis. Hasilnya bersudut melengkung.
    """
    gambar = None
    if path_foto:
        try:
            with Image.open(path_foto) as sumber:
                gambar = ImageOps.fit(sumber.convert("RGB"), ukuran)
        except (OSError, ValueError):
            gambar = None
    if gambar is None:
        gambar = ilustrasi_makanan(nama, kategori, ukuran)
    return bulatkan(gambar, radius)


# ------------------------------------------------------------------- QRIS
def _qr_cadangan(teks, ukuran):
    """Pola kotak 25x25 berbasis hash teks (dipakai bila qrcode belum ada)."""
    kotak = 25
    hash_ = hashlib.sha256(teks.encode("utf-8")).digest()
    bit = [(hash_[i // 8] >> (i % 8)) & 1 for i in range(len(hash_) * 8)]
    px = ukuran // kotak
    gambar = Image.new("RGB", (px * kotak, px * kotak), "white")
    pena = ImageDraw.Draw(gambar)

    def penanda(x0, y0):
        pena.rectangle([x0 * px, y0 * px, (x0 + 7) * px - 1, (y0 + 7) * px - 1],
                       fill=WARNA["tua"])
        pena.rectangle([(x0 + 1) * px, (y0 + 1) * px, (x0 + 6) * px - 1,
                        (y0 + 6) * px - 1], fill="white")
        pena.rectangle([(x0 + 2) * px, (y0 + 2) * px, (x0 + 5) * px - 1,
                        (y0 + 5) * px - 1], fill=WARNA["tua"])

    n = 0
    for y in range(kotak):
        for x in range(kotak):
            terlarang = ((x < 8 and y < 8) or (x >= kotak - 8 and y < 8)
                         or (x < 8 and y >= kotak - 8))
            if not terlarang and bit[n % len(bit)]:
                pena.rectangle([x * px, y * px, (x + 1) * px - 1,
                                (y + 1) * px - 1], fill=WARNA["tua"])
            n += 1
    penanda(0, 0)
    penanda(kotak - 7, 0)
    penanda(0, kotak - 7)
    return gambar.resize((ukuran, ukuran), Image.NEAREST)


def buat_qr(teks, ukuran=260):
    """QR code untuk QRIS simulasi. Memakai library qrcode bila terpasang."""
    try:
        import qrcode
        qr = qrcode.QRCode(border=2, box_size=10)
        qr.add_data(teks)
        qr.make(fit=True)
        hasil = qr.make_image(fill_color=WARNA["tua"], back_color="white")
        gambar = hasil.get_image() if hasattr(hasil, "get_image") else hasil
        return gambar.convert("RGB").resize((ukuran, ukuran), Image.NEAREST)
    except ImportError:
        return _qr_cadangan(teks, ukuran)


# ------------------------------------------------------------------ Struk
def buat_struk(pesanan, path_simpan):
    """Gambar struk pembelian PNG (lebar 390) untuk pembeli."""
    lebar, tepi = 390, 24
    f_judul, f_tebal, f_biasa, f_kecil = (cari_font(26, True),
                                          cari_font(16, True),
                                          cari_font(15), cari_font(13))
    baris = []     # (teks_kiri, teks_kanan, font, warna, jarak_bawah)
    for i in pesanan.item:
        baris.append((f"{i.jumlah}x {i.nama}", rupiah(i.subtotal), f_biasa,
                      WARNA["tua"], 4))
        if i.catatan:
            baris.append((f"   Catatan: {i.catatan}", "", f_kecil,
                          WARNA["abu"], 4))
    tinggi = 520 + len(baris) * 26      # kanvas longgar, dipotong di akhir
    gambar = Image.new("RGB", (lebar, tinggi), WARNA["putih"])
    pena = ImageDraw.Draw(gambar)
    pena.rectangle([0, 0, lebar, 110], fill=WARNA["utama"])
    pena.text((lebar // 2, 42), "FOODESA", font=f_judul,
              fill=WARNA["putih"], anchor="mm")
    pena.text((lebar // 2, 78), "Struk Pembelian", font=f_biasa,
              fill=WARNA["pucat"], anchor="mm")

    y = 130
    for kiri, kanan in (("Kios", pesanan.nama_kios),
                        ("No. antrean", pesanan.teks_antrean()),
                        ("Pesanan", pesanan.id_pesanan),
                        ("Tanggal", pesanan.waktu),
                        ("Jam ambil", pesanan.jam_ambil),
                        ("Pembeli", pesanan.nama_pembeli)):
        pena.text((tepi, y), kiri, font=f_biasa, fill=WARNA["abu"])
        pena.text((lebar - tepi, y), kanan, font=f_tebal,
                  fill=WARNA["tua"], anchor="ra")
        y += 26
    y += 8
    pena.line([(tepi, y), (lebar - tepi, y)], fill=WARNA["muda"], width=2)
    y += 14
    for kiri, kanan, font, warna, _ in baris:
        pena.text((tepi, y), kiri, font=font, fill=warna)
        if kanan:
            pena.text((lebar - tepi, y), kanan, font=font, fill=warna,
                      anchor="ra")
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
    pena.text((lebar // 2, y + 20), "LUNAS  -  QRIS (simulasi)", font=f_tebal,
              fill=WARNA["merah"], anchor="mm")
    y += 62
    pena.text((lebar // 2, y), "Ambil pesanan tepat waktu dan tunjukkan struk ini",
              font=f_kecil, fill=WARNA["abu"], anchor="mm")
    gambar = gambar.crop((0, 0, lebar, y + 30))
    gambar.save(Path(path_simpan), "PNG")
    return Path(path_simpan)