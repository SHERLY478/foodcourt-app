"""
config.py - Pengaturan umum aplikasi FOODESA.

Semua nilai tetap (konstanta) dikumpulkan di sini supaya mudah diubah
dan dipakai bersama oleh semua file lain.
"""
from pathlib import Path

# ---------------------------------------------------------------- Ukuran GUI
LEBAR = 390          # ukuran jendela seperti layar HP
TINGGI = 720

# ------------------------------------------------- Palet warna "Cherry Cola"
WARNA = {
    "tua": "#2B010B",     # paling gelap (teks utama, latar gelap)
    "gelap": "#540012",   # navbar, chip aktif
    "merah": "#8F001A",   # hover, judul
    "utama": "#D4193C",   # warna utama (tombol, banner)
    "muda": "#FF6B7A",    # aksen
    "pucat": "#FFE7EA",   # latar halaman
    "putih": "#FFFFFF",
    "abu": "#8A6670",     # teks pendukung
}
FONT_UTAMA = "Segoe UI"

# ------------------------------------------------------------ Lokasi file
FOLDER_PROYEK = Path(__file__).resolve().parent.parent   # folder induk core/
FOLDER_DATA = FOLDER_PROYEK / "data"
FOLDER_GAMBAR = FOLDER_PROYEK / "gambar"

FILE_KIOS = "kios.json"
FILE_ADMIN = "admin.json"
FILE_PEMBELI = "pembeli.json"
FILE_PESANAN = "pesanan.csv"

# ------------------------------------------------------- Akun & kata sandi
ID_ADMIN = "ADMIN"
SANDI_AWAL_ADMIN = "admin123"
JUMLAH_KIOS = 10
SANDI_AWAL_PEMBELI = "123456"   # dipakai saat admin menekan Reset sandi
PANJANG_SANDI = 6                # kata sandi harus tepat 6 karakter
PANJANG_NAMA_KIOS = 30

KATEGORI_PENGGUNA = ("Mahasiswa", "Dosen")
PANJANG_ID_MAHASISWA = (11,)          # NIM
PANJANG_ID_DOSEN = (10, 18)           # NIDN / NIP

# ----------------------------------------------------------------- Menu
KATEGORI_MENU = ("Makanan", "Minuman", "Snack")

# ------------------------------------------------------- Status pesanan
MENUNGGU_KONFIRMASI = "Menunggu konfirmasi"
MENUNGGU_BAYAR = "Menunggu pembayaran"
DITOLAK = "Ditolak"
DIBAYAR = "Dibayar"
DIPROSES = "Diproses"
SIAP = "Siap diambil"
SELESAI = "Selesai"

# status berikutnya yang boleh dinaikkan oleh penjual
ALUR_STATUS = {
    DIBAYAR: DIPROSES,
    DIPROSES: SIAP,
    SIAP: SELESAI,
}
# pesanan dihitung sebagai "terjual" (masuk omzet) jika sudah dibayar
STATUS_TERJUAL = (DIBAYAR, DIPROSES, SIAP, SELESAI)

JEDA_REFRESH_MS = 3000   # halaman admin memeriksa data tiap 3 detik

AMBIL_SEKARANG = "Ambil sekarang"


def rupiah(angka):
    """Ubah angka jadi tulisan rupiah, contoh 12500 -> 'Rp 12.500'."""
    return "Rp " + f"{int(angka):,}".replace(",", ".")