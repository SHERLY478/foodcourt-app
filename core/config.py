from pathlib import Path

LEBAR = 390
TINGGI = 720

WARNA = {
    "tua": "#2B010B",
    "gelap": "#540012",
    "merah": "#8F001A",
    "utama": "#D4193C",
    "muda": "#FF6B7A",
    "pucat": "#FFE7EA",
    "putih": "#FFFFFF",
    "abu": "#8A6670",
}
FONT_UTAMA = "Segoe UI"

FOLDER_PROYEK = Path(__file__).resolve().parent.parent
FOLDER_DATA = FOLDER_PROYEK / "data"
FOLDER_GAMBAR = FOLDER_PROYEK / "gambar"

FILE_KIOS = "kios.json"
FILE_ADMIN = "admin.json"
FILE_PEMBELI = "pembeli.json"
FILE_PESANAN = "pesanan.csv"

ID_ADMIN = "ADMIN"
SANDI_AWAL_ADMIN = "admin123"
SANDI_AWAL_PEMBELI = "123456"
JUMLAH_KIOS = 10
PANJANG_SANDI = 6
PANJANG_NAMA_KIOS = 30

KATEGORI_PENGGUNA = ("Mahasiswa", "Dosen")
PANJANG_ID_MAHASISWA = (11,)
PANJANG_ID_DOSEN = (10, 18)

KATEGORI_MENU = ("Makanan", "Minuman", "Snack")

MENUNGGU_KONFIRMASI = "Menunggu konfirmasi"
MENUNGGU_BAYAR = "Menunggu pembayaran"
DITOLAK = "Ditolak"
DIBAYAR = "Dibayar"
DIPROSES = "Diproses"
SIAP = "Siap diambil"
SELESAI = "Selesai"
DIBATALKAN = "Dibatalkan"

ALUR_STATUS = {DIBAYAR: DIPROSES, DIPROSES: SIAP, SIAP: SELESAI}
STATUS_TERJUAL = (DIBAYAR, DIPROSES, SIAP, SELESAI)

JEDA_REFRESH_MS = 3000
AMBIL_SEKARANG = "Pickup now"

# Nilai di bawah ini tetap disimpan dalam bahasa Indonesia (file data & perbandingan),
# hanya TAMPILANNYA yang diterjemahkan lewat tampil().
TERJEMAH = {
    "Mahasiswa": "Student", "Dosen": "Lecturer",
    "Makanan": "Food", "Minuman": "Drinks", "Snack": "Snacks",
    "Menunggu konfirmasi": "Awaiting confirmation",
    "Menunggu pembayaran": "Awaiting payment",
    "Ditolak": "Rejected", "Dibayar": "Paid", "Diproses": "Preparing",
    "Siap diambil": "Ready for pickup", "Selesai": "Completed",
    "Dibatalkan": "Cancelled",
}


def tampil(teks):
    return TERJEMAH.get(teks, teks)


def rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")
