import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import config, security
from core.gambar import buat_logo, buat_qr, buat_struk, muat_gambar
from core.models import Keranjang, daftar_jam_ambil
from core.storage import Penyimpanan


def cek(kondisi, pesan):
    if kondisi:
        print("  OK    " + pesan)
    else:
        print("  GAGAL " + pesan)
        raise SystemExit(1)


with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    db = Penyimpanan(folder / "data", folder / "gambar")

    print("Data awal")
    cek(len(db.semua_kios()) == 10, "ada 10 kios")
    cek(all(len(k.daftar_menu) == 0 for k in db.semua_kios()), "tidak ada menu awal")
    isi_kios = (folder / "data" / "kios.json").read_text()
    cek("kios01" not in isi_kios, "sandi tidak tersimpan sebagai teks biasa")

    print("Masuk")
    k, _ = db.masuk("k01", "kios01")
    cek(k is not None and k.id_kios == "K01", "K01 dan kios01 (huruf kecil diterima)")
    k, pesan = db.masuk("K01", "salah")
    cek(k is None and pesan == "Kata sandi salah", "sandi salah ditolak")
    a, _ = db.masuk("ADMIN", "admin123")
    cek(a is not None and a.peran == "admin", "admin masuk")
    t, _ = db.masuk_tamu("Budi", "081234567890")
    cek(t is not None and t.peran == "tamu", "tamu masuk")
    t, _ = db.masuk_tamu("Budi", "12")
    cek(t is None, "no HP pendek ditolak")

    print("Daftar pembeli")
    ok, pesan = db.daftar_pembeli("Sari", "Mahasiswa", "12345", "abcdef")
    cek(not ok and pesan == "ID harus berupa 11 digit angka", pesan)
    ok, pesan = db.daftar_pembeli("Pak Dodi", "Dosen", "12345", "abcdef")
    cek(not ok and pesan == "ID harus berupa 10 atau 18 digit angka", pesan)
    ok, pesan = db.daftar_pembeli("Dewi", "Mahasiswa", "25031554002", "abcdefg")
    cek(not ok and "6 karakter" in pesan, "sandi 7 karakter ditolak")
    ok, pesan = db.daftar_pembeli("Sari", "Mahasiswa", "25031554001", "abcdef")
    cek(ok, pesan)
    ok, pesan = db.daftar_pembeli("Sari2", "Mahasiswa", "25031554001", "abcdef")
    cek(not ok and pesan == "ID sudah terdaftar", pesan)
    ok, pesan = db.daftar_pembeli("Pak Dodi", "Dosen", "1234567890", "abcdef")
    cek(ok, "NIDN 10 digit")
    ok, pesan = db.daftar_pembeli("Bu Rina", "Dosen", "123456789012345678", "abcdef")
    cek(ok, "NIP 18 digit")
    pembeli, _ = db.masuk("25031554001", "abcdef")
    cek(pembeli is not None and pembeli.nama == "Sari", "pembeli masuk lewat satu kolom ID")

    print("Menu")
    foto = folder / "contoh.png"
    muat_gambar(None, "Nasi Goreng", "Makanan", (200, 150)).convert("RGB").save(foto)
    ok, pesan = db.tambah_menu("K01", "Nasi Goreng", "15000", "", "Makanan", foto)
    cek(ok, pesan)
    ok, pesan = db.tambah_menu("K01", "Es Teh", "5000", "2", "Minuman")
    cek(ok, pesan)
    ok, pesan = db.tambah_menu("K01", "Keripik", "abc", "", "Snack")
    cek(not ok, pesan)
    ok, pesan = db.tambah_menu("K01", "Keripik", "3000", "", "Lainnya")
    cek(not ok, pesan)
    kios = db.cari_kios("K01")
    nasi = kios.daftar_menu[0]
    teh = kios.daftar_menu[1]
    cek(db.path_foto(nasi.foto) is not None, "foto tersalin ke folder gambar")
    cek(nasi.stok is None and teh.stok == 2, "stok kosong berarti tidak dibatasi")

    print("Keranjang")
    keranjang = Keranjang()
    cek(keranjang.tambah(kios, nasi)[0], "tambah nasi")
    cek(keranjang.tambah(kios, nasi)[0], "tambah nasi lagi")
    cek(keranjang.tambah(kios, teh)[0], "tambah es teh")
    cek(keranjang.tambah(kios, teh)[0], "tambah es teh lagi")
    ok, pesan = keranjang.tambah(kios, teh)
    cek(not ok, "melebihi stok ditolak: " + pesan)
    cek(keranjang.dari_kios_lain("K02"), "terdeteksi pindah kios")
    cek(keranjang.total == 2 * 15000 + 2 * 5000, "total keranjang benar")
    keranjang.atur_catatan(nasi.id_menu, "Tidak pedas")

    print("Pesanan")
    jam = daftar_jam_ambil()
    cek(jam[0] == config.AMBIL_SEKARANG and len(jam) == 9, "pilihan jam ambil")
    pesanan, pesan = db.buat_pesanan(pembeli, keranjang, jam[0])
    cek(pesanan is not None and pesanan.status == config.MENUNGGU_KONFIRMASI, pesan)
    ok, pesan = db.jawab_pesanan(pesanan.id_pesanan, True)
    cek(ok, pesan)
    cek(db.cari_kios("K01").cari_menu(teh.id_menu).habis, "stok es teh berkurang jadi habis")
    baru = db.cari_pesanan(pesanan.id_pesanan)
    cek(baru.antrean == 1 and baru.status == config.MENUNGGU_BAYAR, "antrean terbit, menunggu pembayaran")
    ok, _ = db.naikkan_status(pesanan.id_pesanan)
    cek(not ok, "belum bisa naik sebelum dibayar")
    ok, _ = db.tandai_dibayar(pesanan.id_pesanan)
    cek(ok, "pembeli menekan Saya Sudah Bayar")
    for i in range(3):
        ok, pesan = db.naikkan_status(pesanan.id_pesanan)
        cek(ok, "penjual menaikkan status menjadi " + pesan)
    ok, pesan = db.beri_rating(pesanan.id_pesanan, 5)
    cek(ok, pesan)
    cek(db.cari_pesanan(pesanan.id_pesanan).item[0].catatan == "Tidak pedas", "catatan tersimpan di csv")

    keranjang3 = Keranjang()
    keranjang3.tambah(db.cari_kios("K01"), nasi)
    pesanan2, _ = db.buat_pesanan(pembeli, keranjang3, "10:30")
    ok, pesan = db.jawab_pesanan(pesanan2.id_pesanan, False)
    cek(ok and db.cari_pesanan(pesanan2.id_pesanan).status == config.DITOLAK, "pesanan ditolak")
    ok, pesan = db.jawab_pesanan(pesanan2.id_pesanan, True)
    cek(not ok, "tidak bisa dijawab dua kali")

    print("Rekap")
    r = db.ringkasan_admin()
    cek(r["total_penjualan"] == 40000 and r["jumlah_pesanan"] == 2, "total penjualan dan jumlah pesanan")
    cek(r["selesai"] == 1 and r["ditolak"] == 1 and r["menunggu"] == 0, "selesai, ditolak, menunggu")
    cek(r["terlaris"][0] == ("Nasi Goreng", 2), "menu terlaris")
    cek(db.omzet_hari_ini("K01") == 40000, "omzet hari ini")
    rekap = db.rekap_penjual("K01", date.today(), date.today())
    cek(rekap["jumlah"] == 1 and len(rekap["per_menu"]) == 2, "rekap rentang tanggal")
    cek(db.menu_populer(3)[0][0].nama == "Nasi Goreng", "menu populer untuk beranda")
    omzet = {}
    for kios_x, uang, banyak in db.rekap_per_kios():
        omzet[kios_x.id_kios] = uang
    cek(omzet["K01"] == 40000 and omzet["K02"] == 0, "omzet per kios")

    print("Sandi dan nama kios")
    kios = db.cari_kios("K01")
    ok, pesan = db.ganti_sandi(kios, "kios01", "abc")
    cek(not ok, pesan)
    ok, pesan = db.ganti_sandi(kios, "kios01", "baru123")
    cek(not ok and "6 karakter" in pesan, "7 karakter ditolak")
    ok, pesan = db.ganti_sandi(kios, "kios01", "baru12")
    cek(ok, pesan)
    cek(db.masuk("K01", "baru12")[0] is not None, "sandi baru berlaku")
    cek(db.masuk("K01", "kios01")[0] is None, "sandi lama tidak berlaku")
    cek(db.reset_sandi_pembeli("25031554001"), "admin mereset sandi pembeli")
    cek(db.masuk("25031554001", config.SANDI_AWAL_PEMBELI)[0] is not None, "sandi pembeli kembali ke awal")
    cek(security.deteksi_peran("K10") == "penjual", "deteksi penjual")
    cek(security.deteksi_peran("ADMIN") == "admin", "deteksi admin")
    cek(security.deteksi_peran("abc") is None, "deteksi ID aneh")
    ok, pesan = db.ganti_nama_kios(kios, "   ")
    cek(not ok, pesan)
    ok, pesan = db.ganti_nama_kios(kios, "x" * 31)
    cek(not ok, pesan)
    ok, pesan = db.ganti_nama_kios(kios, "Warung Bu Tini")
    cek(ok and db.cari_kios("K01").nama == "Warung Bu Tini", pesan)

    print("Gambar")
    cek(buat_logo(600).size == (600, 432), "logo terbuat")
    cek(buat_qr("FoodEsa-P0001-40000").size == (260, 260), "QRIS simulasi terbuat")
    struk = buat_struk(db.cari_pesanan(pesanan.id_pesanan), folder / "struk.png")
    cek(struk.exists() and struk.stat().st_size > 1000, "struk PNG terbuat")
    cek(muat_gambar(db.path_foto(nasi.foto), nasi.nama, nasi.kategori, (160, 120)).size == (160, 120), "foto asli dimuat")
    cek(muat_gambar(None, "Es Teh", "Minuman", (160, 120)).size == (160, 120), "ilustrasi otomatis")

    print("Dua jendela saling melihat data")
    db_lain = Penyimpanan(folder / "data", folder / "gambar")
    db.hapus_menu("K01", nasi.id_menu)
    cek(db_lain.cari_kios("K01").cari_menu(nasi.id_menu) is None, "perubahan terlihat di jendela lain")

print("\nSemua uji lolos.")
