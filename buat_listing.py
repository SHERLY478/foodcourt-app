import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

URUTAN = [
    "main.py",
    "widgets.py",
    "core/config.py",
    "core/security.py",
    "core/models.py",
    "core/storage.py",
    "core/gambar.py",
    "pages/__init__.py",
    "pages/auth.py",
    "pages/pembeli.py",
    "pages/penjual.py",
    "pages/admin.py",
    "tests/test_logika.py",
]


def atur_font(run, nama, ukuran):
    run.font.name = nama
    run.font.size = Pt(ukuran)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), nama)


def buat_listing(folder, keluaran):
    dokumen = Document()
    bagian = dokumen.sections[0]
    bagian.page_width = Cm(21)
    bagian.page_height = Cm(29.7)
    bagian.left_margin = Cm(2)
    bagian.right_margin = Cm(2)
    bagian.top_margin = Cm(2)
    bagian.bottom_margin = Cm(2)

    dokumen.add_heading("Appendix A. FoodEsa Source Code Listing", level=1)
    dokumen.add_paragraph(
        "The following are all program files of FoodEsa, arranged by the "
        "folder structure of the repository. They are identical to the code "
        "that is run.")

    nomor = 1
    for nama in URUTAN:
        path = Path(folder) / nama
        if not path.exists():
            print("Dilewati (tidak ditemukan):", nama)
            continue
        baris = path.read_text(encoding="utf-8").splitlines()
        dokumen.add_heading(f"A.{nomor} {nama}", level=2)
        for isi in baris:
            paragraf = dokumen.add_paragraph()
            paragraf.paragraph_format.space_after = Pt(0)
            paragraf.paragraph_format.space_before = Pt(0)
            paragraf.paragraph_format.line_spacing = 1.0
            run = paragraf.add_run(isi.replace("\t", "    "))
            atur_font(run, "Courier New", 8)
        nomor += 1

    dokumen.save(keluaran)
    print("Tersimpan:", keluaran, "(", nomor - 1, "berkas )")


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    keluaran = sys.argv[2] if len(sys.argv) > 2 else "Lampiran_A_Listing_Kode.docx"
    buat_listing(folder, keluaran)