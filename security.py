import hashlib
import re
import uuid

from core.config import (ID_ADMIN, KATEGORI_PENGGUNA, PANJANG_ID_DOSEN,
                         PANJANG_ID_MAHASISWA)


def hash_sandi(sandi):
    garam = uuid.uuid4().hex[:8]
    hasil = hashlib.sha256((garam + sandi).encode()).hexdigest()
    return garam + "$" + hasil


def cek_sandi(sandi, tersimpan):
    if tersimpan.count("$") != 1:
        return False
    garam, hasil = tersimpan.split("$")
    return hashlib.sha256((garam + sandi).encode()).hexdigest() == hasil


def normalisasi_id(teks):
    return teks.strip().upper()


def hanya_angka(teks):
    return re.fullmatch(r"[0-9]+", teks) is not None


def validasi_id_pembeli(kategori, id_teks):
    if kategori == KATEGORI_PENGGUNA[0]:
        panjang = PANJANG_ID_MAHASISWA
    else:
        panjang = PANJANG_ID_DOSEN
    if hanya_angka(id_teks) and len(id_teks) in panjang:
        return True, ""
    daftar = " atau ".join(str(p) for p in panjang)
    return False, f"ID harus berupa {daftar} digit angka"


def deteksi_peran(id_teks):
    id_teks = normalisasi_id(id_teks)
    if id_teks == ID_ADMIN:
        return "admin"
    if re.fullmatch(r"K[0-9]{2}", id_teks):
        return "penjual"
    if hanya_angka(id_teks):
        return "pembeli"
    return None
