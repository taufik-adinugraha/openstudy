#!/usr/bin/env python3
"""Build the sample .docx, .xlsx and .sqlite that the library ships with.

WHY A GENERATOR AND NOT THREE COMMITTED BINARIES. The demo needs a Word file, a
spreadsheet and a live database so that every source type on the shelf has something
real behind it — a "0 DATABASES" card and no .docx made the library look like a
markdown folder with ambitions. Binaries in git cannot be diffed or reviewed; this
script can, and it regenerates them byte-for-byte on any machine that has the two
libraries the ingest already depends on.

THE THREE SOURCES SHARE THEIR PEOPLE ON PURPOSE. The same twelve employees appear in
the spreadsheet and in the database, and the leave rules they are measured against live
in the markdown memos. That is what makes a question like "siapa yang cutinya paling
banyak tersisa, dan bolehkah dibawa ke tahun depan?" need all three at once — which is
the whole claim of the product, and it could not be demonstrated before.

    python3 make-samples.py            # writes into company/ and samples/
"""
from __future__ import annotations

import pathlib
import sqlite3

HERE = pathlib.Path(__file__).resolve().parent

# One roster, used by the spreadsheet and the database alike.
STAFF = [
    ("2019-0114", "Rina Kartika",       "Manajer",   "Keuangan",   "2019-03-04", 12, 9),
    ("2020-0231", "Bagus Prasetyo",     "Staf",      "Operasional", "2020-07-13", 12, 12),
    ("2018-0087", "Sari Wulandari",     "GM",        "Komersial",  "2018-01-08", 15, 4),
    ("2021-0402", "Andi Nugroho",       "Staf",      "IT",         "2021-02-15", 12, 3),
    ("2017-0043", "Dewi Lestari",       "Direktur",  "Direksi",    "2017-05-02", 18, 6),
    ("2022-0518", "Fajar Ramadhan",     "Staf",      "Keuangan",   "2022-09-05", 12, 11),
    ("2020-0290", "Putri Handayani",    "Manajer",   "HRD",        "2020-11-16", 12, 7),
    ("2023-0611", "Yoga Saputra",       "Staf",      "Operasional", "2023-04-03", 12, 2),
    ("2019-0156", "Maya Anggraini",     "Manajer",   "IT",         "2019-08-19", 12, 12),
    ("2021-0377", "Rizky Hidayat",      "Staf",      "Komersial",  "2021-01-11", 12, 5),
    ("2018-0102", "Nurul Aisyah",       "GM",        "Keuangan",   "2018-06-25", 15, 10),
    ("2024-0733", "Bimo Wicaksono",     "Staf",      "IT",         "2024-02-05", 12, 0),
]

NDA = [
    ("heading", "PERJANJIAN KERAHASIAAN VENDOR (NDA)"),
    ("meta", "Dokumen: LGL-NDA-02 · Rev. 1 · Berlaku sejak / Effective: 1 Maret 2026 "
             "· Pemilik: Legal"),
    ("h2", "1. Definisi Informasi Rahasia"),
    ("p", "1.1 Informasi Rahasia adalah seluruh data dan dokumen yang diklasifikasikan "
          "RAHASIA atau TERBATAS menurut SOP-IT-007, termasuk data pribadi karyawan dan "
          "pelanggan, harga pengadaan, dan rancangan sistem."),
    ("p", "1.2 Informasi yang telah tersedia untuk umum tanpa pelanggaran perjanjian ini "
          "tidak termasuk Informasi Rahasia."),
    ("h2", "2. Jangka Waktu"),
    ("p", "2.1 Kewajiban menjaga kerahasiaan berlaku selama 5 (lima) tahun terhitung "
          "sejak perjanjian berakhir atau diakhiri."),
    ("p", "2.2 Untuk data pribadi, kewajiban berlaku tanpa batas waktu sepanjang data "
          "tersebut masih disimpan oleh Vendor."),
    ("h2", "3. Akses"),
    ("p", "3.1 Akses Vendor ke sistem internal mengikuti SOP-IT-007 butir 3.3: paling "
          "lama 90 (sembilan puluh) hari kalender per pengajuan."),
    ("p", "3.2 Perpanjangan hanya dapat diberikan atas persetujuan tertulis Pemilik "
          "Sistem dan IT Security, dan tidak dapat diberikan lebih dari 2 (dua) kali "
          "berturut-turut."),
    ("h2", "4. Pengembalian dan Penghapusan"),
    ("p", "4.1 Vendor wajib mengembalikan atau menghapus seluruh Informasi Rahasia "
          "paling lambat 14 (empat belas) hari kalender setelah perjanjian berakhir."),
    ("p", "4.2 Vendor menyerahkan surat pernyataan penghapusan kepada Legal dalam "
          "tenggat yang sama."),
    ("h2", "5. Sanksi"),
    ("p", "5.1 Pelanggaran atas perjanjian ini dapat dikenakan ganti rugi sebesar nilai "
          "kontrak berjalan, dan tidak menghapus tanggung jawab pidana menurut UU No. "
          "27/2022 tentang Pelindungan Data Pribadi."),
    ("p", "5.2 Perusahaan berhak memutus akses seketika tanpa pemberitahuan sebelumnya "
          "apabila terdapat dugaan pelanggaran."),
]


def build_docx() -> pathlib.Path:
    import docx
    from docx.shared import Pt

    d = docx.Document()
    for kind, text in NDA:
        if kind == "heading":
            d.add_heading(text, level=1)
        elif kind == "h2":
            d.add_heading(text, level=2)
        elif kind == "meta":
            p = d.add_paragraph(text)
            p.runs[0].font.size = Pt(9)
        else:
            d.add_paragraph(text)
    out = HERE / "company" / "lgl-nda-02-vendor.docx"
    d.save(str(out))
    return out


def build_xlsx() -> pathlib.Path:
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "saldo_cuti_2026"
    ws.append(["nip", "nama", "jabatan", "unit", "hak_cuti", "cuti_terpakai",
               "cuti_sisa", "carry_over_disetujui"])
    for nip, nama, jab, unit, _masuk, hak, dipakai in STAFF:
        sisa = hak - dipakai
        ws.append([nip, nama, jab, unit, hak, dipakai, sisa, min(sisa, 6)])
    for col, width in zip("ABCDEFGH", (12, 20, 12, 14, 10, 14, 11, 22)):
        ws.column_dimensions[col].width = width
    out = HERE / "company" / "saldo-cuti-2026.xlsx"
    wb.save(str(out))
    return out


def build_sqlite() -> pathlib.Path:
    # git does not track an empty directory, so samples/ is absent on a fresh clone and
    # sqlite3.connect() fails with "unable to open database file" — which reads like a
    # permissions problem and is not one.
    (HERE / "samples").mkdir(parents=True, exist_ok=True)
    out = HERE / "samples" / "hr-demo.sqlite"
    if out.exists():
        out.unlink()
    con = sqlite3.connect(out)
    con.executescript("""
        CREATE TABLE karyawan (
            nip TEXT PRIMARY KEY, nama TEXT, jabatan TEXT, unit TEXT,
            tanggal_masuk TEXT);
        CREATE TABLE kehadiran (
            nip TEXT, bulan TEXT, hadir INTEGER, izin INTEGER,
            sakit INTEGER, hari_wfh INTEGER);
    """)
    con.executemany("INSERT INTO karyawan VALUES (?,?,?,?,?)",
                    [(n, nm, j, u, m) for n, nm, j, u, m, _h, _d in STAFF])
    rows = []
    for i, (nip, *_rest) in enumerate(STAFF):
        for m in range(1, 7):
            hadir = 20 - ((i + m) % 3)
            izin = (i + m) % 2
            sakit = (i * m) % 3
            # SK Direksi 03/2026 sets the hybrid pattern; this is what people did.
            wfh = 8 if (i + m) % 4 else 6
            rows.append((nip, f"2026-{m:02d}", hadir, izin, sakit, wfh))
    con.executemany("INSERT INTO kehadiran VALUES (?,?,?,?,?,?)", rows)
    con.commit()
    con.close()
    return out


if __name__ == "__main__":
    for f in (build_docx(), build_xlsx(), build_sqlite()):
        print(f"  wrote {f.relative_to(HERE)}  ({f.stat().st_size:,} bytes)")
