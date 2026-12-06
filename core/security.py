"""
security.py - Kata sandi (hash) dan pengecekan ID.

Kata sandi TIDAK disimpan sebagai teks biasa, tetapi sebagai hash PBKDF2
yang diberi 'garam' (salt) acak, sehingga sandi yang sama menghasilkan
hash yang berbeda.
"""
import hashlib
import hmac
import os
import re

from core.config import (ID_ADMIN, KATEGORI_PENGGUNA, PANJANG_ID_DOSEN,
                    PANJANG_ID_MAHASISWA)

ITERASI = 100_000


def hash_sandi(sandi):
    """Kembalikan teks 'pbkdf2$iterasi$salt$hash' dari sebuah sandi."""
    salt = os.urandom(16)
    hasil = hashlib.pbkdf2_hmac("sha256", sandi.encode("utf-8"), salt, ITERASI)
    return f"pbkdf2${ITERASI}${salt.hex()}${hasil.hex()}"


def cek_sandi(sandi, tersimpan):
    """True jika 'sandi' cocok dengan hash yang tersimpan."""
    try:
        _, iterasi, salt_hex, hash_hex = tersimpan.split("$")
        hasil = hashlib.pbkdf2_hmac("sha256", sandi.encode("utf-8"),
                                    bytes.fromhex(salt_hex), int(iterasi))
        return hmac.compare_digest(hasil.hex(), hash_hex)
    except (ValueError, AttributeError):
        return False


def normalisasi_id(teks):
    """Hapus spasi di tepi dan jadikan huruf besar (K01, ADMIN)."""
    return teks.strip().upper()


def hanya_angka(teks):
    """True jika teks tidak kosong dan seluruhnya angka 0-9."""
    return re.fullmatch(r"[0-9]+", teks) is not None


def validasi_id_pembeli(kategori, id_teks):
    """
    Cek NIM (mahasiswa, 11 angka) atau NIDN/NIP (dosen, 10 atau 18 angka).
    Kembalian: (True, "") jika benar, atau (False, pesan galat).
    """
    if kategori == KATEGORI_PENGGUNA[0]:
        panjang = PANJANG_ID_MAHASISWA
    else:
        panjang = PANJANG_ID_DOSEN
    if hanya_angka(id_teks) and len(id_teks) in panjang:
        return True, ""
    daftar = " atau ".join(str(p) for p in panjang)
    return False, f"ID harus berupa {daftar} digit angka"


def deteksi_peran(id_teks):
    """
    Tebak peran dari bentuk ID:
      ADMIN        -> admin
      K01 .. K10   -> penjual (huruf K + 2 angka)
      angka saja   -> pembeli
      lainnya      -> None
    """
    id_teks = normalisasi_id(id_teks)
    if id_teks == ID_ADMIN:
        return "admin"
    if re.fullmatch(r"K[0-9]{2}", id_teks):
        return "penjual"
    if hanya_angka(id_teks):
        return "pembeli"
    return None