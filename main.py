import customtkinter as ctk

from core.config import LEBAR, TINGGI, WARNA
from core.models import Keranjang
from core.storage import Penyimpanan
from pages import BERANDA_PERAN, REGISTRI


class Aplikasi(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("FoodEsa")
        self.geometry(f"{LEBAR}x{TINGGI}")
        self.resizable(False, False)
        ctk.set_appearance_mode("light")    
        self.configure(fg_color=WARNA["pucat"])

        self.db = Penyimpanan()
        self.pengguna = None
        self.keranjang = Keranjang()
        self.halaman = None
        self.pindah("splash")

    def pindah(self, nama, **param):
        if self.halaman is not None:
            self.halaman.tutup()
            self.halaman.destroy()
        kelas = REGISTRI[nama]
        self.halaman = kelas(self, self, **param)
        self.halaman.pack(fill="both", expand=True)

    def masuk(self, pengguna):
        self.pengguna = pengguna
        self.keranjang = Keranjang()
        self.pindah(BERANDA_PERAN[pengguna.peran])

    def keluar(self):
        self.pengguna = None
        self.keranjang = Keranjang()
        self.pindah("splash")


if __name__ == "__main__":
    Aplikasi().mainloop()
