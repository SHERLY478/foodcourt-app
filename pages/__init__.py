from pages.admin import AkunAdmin, DaftarPembeli, PerKios, RingkasanAdmin
from pages.auth import Daftar, Masuk, MasukTamu, Splash
from pages.pembeli import (Beranda, KeranjangHalaman, MenuKios, Pembayaran,
                           PesananSaya, Ringkasan)
from pages.penjual import (AkunPenjual, BarangPenjual, PesananPenjual,
                           TambahMenu)

REGISTRI = {
    "splash": Splash,
    "daftar": Daftar,
    "masuk": Masuk,
    "tamu": MasukTamu,
    "beranda": Beranda,
    "menu_kios": MenuKios,
    "keranjang": KeranjangHalaman,
    "ringkasan": Ringkasan,
    "pembayaran": Pembayaran,
    "pesanan_saya": PesananSaya,
    "penjual_pesanan": PesananPenjual,
    "penjual_tambah": TambahMenu,
    "penjual_barang": BarangPenjual,
    "penjual_akun": AkunPenjual,
    "admin_ringkasan": RingkasanAdmin,
    "admin_kios": PerKios,
    "admin_pembeli": DaftarPembeli,
    "admin_akun": AkunAdmin,
}   

BERANDA_PERAN = {
    "pembeli": "beranda",
    "tamu": "beranda",
    "penjual": "penjual_pesanan",
    "admin": "admin_ringkasan",
}
