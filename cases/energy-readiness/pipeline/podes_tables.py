"""Village counts read from BPS's free village-census books (Statistik Potensi Desa, "Podes").

Plan: docs/proposal-energy-readiness.md, sections 3 and 4. Research note on the books:
docs/energy-readiness/research/open-village-data.md, section 1.

The books
- National: "Statistik Potensi Desa Indonesia 2021 / 2024 / 2025". One row per province, then INDONESIA.
- Provincial: "Statistik Potensi Desa Provinsi ... 2021 / 2024 / 2025" (DKI Jakarta: "Statistik Potensi Kelurahan").
  One row per regency or city (BPS order, or not: Papua Tengah 2024 is not), then the province total, printed as the
  province's name, "PROVINSI" (also 'PRO VINSI', 'P ROV I N SI'), in capitals, or once "INDONESIA" (Sulawesi Barat
  2024).
- Every cell counts villages (desa, kelurahan and transmigration units, UPT/SPT) with a feature. Zeros print as a
  dash ('-', '–', '─', 'ʹ', '-─'), '0' or a blank cell. Numbers group thousands with '.' (1.208), ',' (1,605), a
  space (6 511) or nothing (1180), and a letter-spaced book breaks them up ('1 .5 1 1', Bengkulu 2021).
- Tables run over several pages; each page repeats the name column. The column numbers '(1) (2) ...' printed under
  the headings carry on from page to page, or start again at (2) on each continuation page (West Java, Kalimantan
  Utara, Sulawesi Tenggara 2021 ...).
- Layouts seen in the 105 books (29 for 2021, 37 for 2024, 39 for 2025; see corpus()):
  - 2021 and 2024: capitalised titles with 'TABEL' and the number on lines of their own, continued pages headed
    'Lanjutan Tabel/Continued Table n', 'TABEL : n (Sambungan - Continuation)' or 'TABEL: n LANJUTAN';
  - 2025: 'Tabel <title>' / 'Table n <title>' in sentence case, footnote digits glued to names ('Papua Tengah1') or
    set after them ('Nduga   1');
  - titles letter-spaced ('B A N Y A K N Y A'), hyphenated over lines ('KE- BERADAAN'), interleaved with the English
    title, or printed in a font whose glyph codes sit 29 below the letters ('%DQ\\DNQ\\D', Bengkulu 2024);
  - names wrapped over two or three lines, above, below or around their figures ('Kota' / 'Palangka' / 'Raya');
    bilingual names ('Kabupaten Paser' / 'Paser Regency', Kalimantan Timur 2024); 'Kabupaten/Regency' and
    'Kota/Municipality' section lines with the cities named without 'Kota' (Kalimantan Timur 2025); row numbers
    ('1. Paser') or regency codes ('01 Pacitan') before names;
  - a page with a garbled copy of a table's first half beside its second (Bengkulu 2021, 3.8);
  - tables whose columns differ from the national layout: these are ALTERNATIVES, each named in checks['layout'].
- Not readable without OCR: Papua Barat 2024 and Sulawesi Tenggara 2025 (every page an image); DKI Jakarta 2024 (its
  tables are images); one table printed without a text layer (Sumatera Utara 2024, 3.1).
- Not printed: Kepulauan Riau 2024, 3.1 (3.2 is printed twice in its place); Jawa Tengah 2021, 2.1 (its first page
  is missing and its second printed twice); Maluku Utara 2021 is a short book with the units table and families'
  electricity use only.

How every reader works
- `pdftotext -layout -nodiag` once per book (cached). `-nodiag` drops the diagonal "https://www.bps.go.id"
  watermark, which otherwise lands inside table rows and splits them. Column headings come from word boxes
  (`pdftotext -bbox`) of the table's pages, because the layout text shifts headings sideways off their columns.
- A table is found by its title (never by its number, which is checked against the plan's numbering and recorded),
  matched without spaces, and followed onto its continuation blocks. Its columns are the printed column numbers,
  which must be exactly those of the national layout or of one ALTERNATIVES layout; each column's printed heading is
  kept in checks['columns'] and must match a pattern for the item it is read as, and group headings ('Sistem
  Keuangan Desa', 'Energi Baru Terbarukan') must sit over the right columns.
- A row's figures are its trailing numbers, one per column. A row with fewer has blank cells: its figures go, in
  order, each to its own nearest column, and the blanks read as zero (counted in checks['blank_cells_read_as_zero']);
  a row printed with no figures at all is all blanks. A row with more is an error unless every mark is a zero.
- Row names are matched to BPS codes: provinces to 2-digit codes, regencies to 4-digit codes, from BPS's own domain
  list (below). A provincial book must list every regency of its province exactly once; a national book every
  province. A name the list does not know raises, naming it; REGENCY_ALIASES takes other spellings. A name printed
  twice in place of another is repaired only by the book's own row order (_reconcile), and listed in
  checks['names_repaired'].
- Printing errors that the national book or the book's own tables settle are listed, book by book, in MISPRINTS;
  each is applied to that book only and recorded in checks['misprints'].
- Checks, each raising CheckFailed on any mismatch (strict=True) or recording it (strict=False):
  - columns add up to the printed row total, where the table prints one ('Jumlah');
  - column groups that count the same villages add up to the same number (10.1: information system and financial
    system; 2.8 (2025): each 'Ada' / 'Tidak Ada' pair);
  - regency rows add up to the printed province total, and province rows to the printed INDONESIA total, in every
    column. Each column's pair (sum of rows, printed total) is kept in checks['vertical'] for check R-1;
  - read_book adds checks across tables (income total = units; financial-system base = desa + UPT/SPT; no count
    above its row's units; 2025 lighting and renewable totals = income total).
- Returns tidy frames: counts (wave, level, code, name, table, item, count) and units (wave, level, code, name,
  desa, kelurahan, upt_spt, total). The INDONESIA row is not a row of either frame; its figures are in
  checks['national_total']. Printed row totals ('Jumlah') are not items either (a table's items add up to it),
  except in units. Names are as printed, with footnote marks removed. An item a book's layout does not print is
  absent from its counts.
- `python podes_tables.py --corpus <folder>` reads every book in <folder>/<wave>/*.pdf and prints, per wave, the
  books read, the regency rows per table, every failure, and the province total rows that differ from the national
  book's; without arguments it runs the self-test on the books in docs/energy-readiness/research/.

Facts the checks found, for whoever uses the counts
- The financial-system table (10.1; 6.2 in 2025) counts desa and UPT/SPT together: its three columns add up to
  desa + upt_spt in every row of every 2021 and 2024 book read, not to desa. Kepulauan Bangka Belitung 2025 also
  counts its kelurahan, as 'none'.
- The 2025 tables count enumerated units only: 152 units were not enumerated (Papua 25, Papua Tengah 38, Papua
  Pegunungan 89), so their 2025 totals fall short of table 1.2's by that much.
- Some provincial books disagree with the national book, or with themselves; corpus() lists every province total
  row that differs from the national book's.

Codes. BPS's web API domain list (`domain/type/kab`, read 9 October 2026) has 514 regencies on 4-digit codes. BPS
kept the Papua regencies on their pre-2022 codes (91xx, 94xx) after the split; the four provinces created in 2022 are
92 Papua Barat Daya, 95 Papua Selatan, 96 Papua Tengah and 97 Papua Pegunungan, as the 2024 national tables of the
same API number them (var 950).
"""

from __future__ import annotations

import dataclasses
import functools
import html
import re
import shutil
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd


class CheckFailed(ValueError):
    """A parsed table disagrees with itself, with a total printed in the same book, or with the expected layout."""


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise CheckFailed(message)


# --------------------------------------------------------------------------------------------------
# Provinces and regencies, with BPS codes
# --------------------------------------------------------------------------------------------------

PROVINCES = {
    "11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat", "14": "Riau", "15": "Jambi",
    "16": "Sumatera Selatan", "17": "Bengkulu", "18": "Lampung", "19": "Kepulauan Bangka Belitung",
    "21": "Kepulauan Riau", "31": "DKI Jakarta", "32": "Jawa Barat", "33": "Jawa Tengah", "34": "DI Yogyakarta",
    "35": "Jawa Timur", "36": "Banten", "51": "Bali", "52": "Nusa Tenggara Barat", "53": "Nusa Tenggara Timur",
    "61": "Kalimantan Barat", "62": "Kalimantan Tengah", "63": "Kalimantan Selatan", "64": "Kalimantan Timur",
    "65": "Kalimantan Utara", "71": "Sulawesi Utara", "72": "Sulawesi Tengah", "73": "Sulawesi Selatan",
    "74": "Sulawesi Tenggara", "75": "Gorontalo", "76": "Sulawesi Barat", "81": "Maluku", "82": "Maluku Utara",
    "91": "Papua Barat", "92": "Papua Barat Daya", "94": "Papua", "95": "Papua Selatan", "96": "Papua Tengah",
    "97": "Papua Pegunungan",
}
_PROVINCE_ALIASES = {   # other printed names, by code
    "11": ["Nanggroe Aceh Darussalam"], "19": ["Kep. Bangka Belitung", "Bangka Belitung"],
    "21": ["Kep. Riau"], "31": ["Jakarta", "Daerah Khusus Ibukota Jakarta", "Daerah Khusus Jakarta"],
    "34": ["D.I. Yogyakarta", "Daerah Istimewa Yogyakarta", "Yogyakarta"],
}
SPLIT_2022 = {   # provinces created in 2022 and the BPS regency codes they took from Papua Barat (91) and Papua (94)
    "92": ("9106", "9107", "9108", "9109", "9110", "9171"),
    "95": ("9401", "9413", "9414", "9415"),
    "96": ("9404", "9410", "9411", "9412", "9433", "9434", "9435", "9436"),
    "97": ("9402", "9416", "9417", "9418", "9429", "9430", "9431", "9432"),
}

# BPS web API, domain/type/kab (514 regencies), read 9 October 2026: province code, then 'nn name' per regency.
# Codes 71 and above are cities (kota). The names are BPS's own, spacing included ('S I A K').
_REGENCY_LIST = """
11: 01 Simeulue; 02 Aceh Singkil; 03 Aceh Selatan; 04 Aceh Tenggara; 05 Aceh Timur; 06 Aceh Tengah; 07 Aceh
    Barat; 08 Aceh Besar; 09 Pidie; 10 Bireuen; 11 Aceh Utara; 12 Aceh Barat Daya; 13 Gayo Lues; 14 Aceh
    Tamiang; 15 Nagan Raya; 16 Aceh Jaya; 17 Bener Meriah; 18 Pidie Jaya; 71 Banda Aceh; 72 Sabang; 73 Langsa;
    74 Lhokseumawe; 75 Subulussalam
12: 01 Nias; 02 Mandailing Natal; 03 Tapanuli Selatan; 04 Tapanuli Tengah; 05 Tapanuli Utara; 06 Toba; 07
    Labuhan Batu; 08 Asahan; 09 Simalungun; 10 Dairi; 11 Karo; 12 Deli Serdang; 13 Langkat; 14 Nias Selatan; 15
    Humbang Hasundutan; 16 Pakpak Bharat; 17 Samosir; 18 Serdang Bedagai; 19 Batu Bara; 20 Padang Lawas Utara;
    21 Padang Lawas; 22 Labuhan Batu Selatan; 23 Labuhan Batu Utara; 24 Nias Utara; 25 Nias Barat; 71 Sibolga;
    72 Tanjung Balai; 73 Pematang Siantar; 74 Tebing Tinggi; 75 Medan; 76 Binjai; 77 Padangsidimpuan; 78
    Gunungsitoli
13: 01 Kepulauan Mentawai; 02 Pesisir Selatan; 03 Solok; 04 Sijunjung; 05 Tanah Datar; 06 Padang Pariaman; 07
    Agam; 08 Lima Puluh Kota; 09 Pasaman; 10 Solok Selatan; 11 Dharmasraya; 12 Pasaman Barat; 71 Padang; 72
    Solok; 73 Sawah Lunto; 74 Padang Panjang; 75 Bukittinggi; 76 Payakumbuh; 77 Pariaman
14: 01 Kuantan Singingi; 02 Indragiri Hulu; 03 Indragiri Hilir; 04 Pelalawan; 05 S I A K; 06 Kampar; 07 Rokan
    Hulu; 08 Bengkalis; 09 Rokan Hilir; 10 Kepulauan Meranti; 71 Pekanbaru; 73 D U M A I
15: 01 Kerinci; 02 Merangin; 03 Sarolangun; 04 Batang Hari; 05 Muaro Jambi; 06 Tanjung Jabung Timur; 07 Tanjung
    Jabung Barat; 08 Tebo; 09 Bungo; 71 Jambi; 72 Sungai Penuh
16: 01 Ogan Komering Ulu; 02 Ogan Komering Ilir; 03 Muara Enim; 04 Lahat; 05 Musi Rawas; 06 Musi Banyuasin; 07
    Banyu Asin; 08 Ogan Komering Ulu Selatan; 09 Ogan Komering Ulu Timur; 10 Ogan Ilir; 11 Empat Lawang; 12
    Penukal Abab Lematang Ilir; 13 Musi Rawas Utara; 71 Palembang; 72 Prabumulih; 73 Pagar Alam; 74 Lubuklinggau
17: 01 Bengkulu Selatan; 02 Rejang Lebong; 03 Bengkulu Utara; 04 Kaur; 05 Seluma; 06 Mukomuko; 07 Lebong; 08
    Kepahiang; 09 Bengkulu Tengah; 71 Bengkulu
18: 01 Lampung Barat; 02 Tanggamus; 03 Lampung Selatan; 04 Lampung Timur; 05 Lampung Tengah; 06 Lampung Utara;
    07 Way Kanan; 08 Tulangbawang; 09 Pesawaran; 10 Pringsewu; 11 Mesuji; 12 Tulang Bawang Barat; 13 Pesisir
    Barat; 71 Bandar Lampung; 72 Metro
19: 01 Bangka; 02 Belitung; 03 Bangka Barat; 04 Bangka Tengah; 05 Bangka Selatan; 06 Belitung Timur; 71 Pangkal
    Pinang
21: 01 Karimun; 02 Bintan; 03 Natuna; 04 Lingga; 05 Kepulauan Anambas; 71 B A T A M; 72 Tanjung Pinang
31: 01 Kepulauan Seribu; 71 Jakarta Selatan; 72 Jakarta Timur; 73 Jakarta Pusat; 74 Jakarta Barat; 75 Jakarta
    Utara
32: 01 Bogor; 02 Sukabumi; 03 Cianjur; 04 Bandung; 05 Garut; 06 Tasikmalaya; 07 Ciamis; 08 Kuningan; 09 Cirebon;
    10 Majalengka; 11 Sumedang; 12 Indramayu; 13 Subang; 14 Purwakarta; 15 Karawang; 16 Bekasi; 17 Bandung
    Barat; 18 Pangandaran; 71 Bogor; 72 Sukabumi; 73 Bandung; 74 Cirebon; 75 Bekasi; 76 Depok; 77 Cimahi; 78
    Tasikmalaya; 79 Banjar
33: 01 Cilacap; 02 Banyumas; 03 Purbalingga; 04 Banjarnegara; 05 Kebumen; 06 Purworejo; 07 Wonosobo; 08
    Magelang; 09 Boyolali; 10 Klaten; 11 Sukoharjo; 12 Wonogiri; 13 Karanganyar; 14 Sragen; 15 Grobogan; 16
    Blora; 17 Rembang; 18 Pati; 19 Kudus; 20 Jepara; 21 Demak; 22 Semarang; 23 Temanggung; 24 Kendal; 25 Batang;
    26 Pekalongan; 27 Pemalang; 28 Tegal; 29 Brebes; 71 Magelang; 72 Surakarta; 73 Salatiga; 74 Semarang; 75
    Pekalongan; 76 Tegal
34: 01 Kulon Progo; 02 Bantul; 03 Gunung Kidul; 04 Sleman; 71 Yogyakarta
35: 01 Pacitan; 02 Ponorogo; 03 Trenggalek; 04 Tulungagung; 05 Blitar; 06 Kediri; 07 Malang; 08 Lumajang; 09
    Jember; 10 Banyuwangi; 11 Bondowoso; 12 Situbondo; 13 Probolinggo; 14 Pasuruan; 15 Sidoarjo; 16 Mojokerto;
    17 Jombang; 18 Nganjuk; 19 Madiun; 20 Magetan; 21 Ngawi; 22 Bojonegoro; 23 Tuban; 24 Lamongan; 25 Gresik; 26
    Bangkalan; 27 Sampang; 28 Pamekasan; 29 Sumenep; 71 Kediri; 72 Blitar; 73 Malang; 74 Probolinggo; 75
    Pasuruan; 76 Mojokerto; 77 Madiun; 78 Surabaya; 79 Batu
36: 01 Pandeglang; 02 Lebak; 03 Tangerang; 04 Serang; 71 Tangerang; 72 Cilegon; 73 Serang; 74 Tangerang Selatan
51: 01 Jembrana; 02 Tabanan; 03 Badung; 04 Gianyar; 05 Klungkung; 06 Bangli; 07 Karang Asem; 08 Buleleng; 71
    Denpasar
52: 01 Lombok Barat; 02 Lombok Tengah; 03 Lombok Timur; 04 Sumbawa; 05 Dompu; 06 Bima; 07 Sumbawa Barat; 08
    Lombok Utara; 71 Mataram; 72 Bima
53: 01 Sumba Barat; 02 Sumba Timur; 03 Kupang; 04 Timor Tengah Selatan; 05 Timor Tengah Utara; 06 Belu; 07 Alor;
    08 Lembata; 09 Flores Timur; 10 Sikka; 11 Ende; 12 Ngada; 13 Manggarai; 14 Rote Ndao; 15 Manggarai Barat; 16
    Sumba Tengah; 17 Sumba Barat Daya; 18 Nagekeo; 19 Manggarai Timur; 20 Sabu Raijua; 21 Malaka; 71 Kupang
61: 01 Sambas; 02 Bengkayang; 03 Landak; 04 Mempawah; 05 Sanggau; 06 Ketapang; 07 Sintang; 08 Kapuas Hulu; 09
    Sekadau; 10 Melawi; 11 Kayong Utara; 12 Kubu Raya; 71 Pontianak; 72 Singkawang
62: 01 Kotawaringin Barat; 02 Kotawaringin Timur; 03 Kapuas; 04 Barito Selatan; 05 Barito Utara; 06 Sukamara; 07
    Lamandau; 08 Seruyan; 09 Katingan; 10 Pulang Pisau; 11 Gunung Mas; 12 Barito Timur; 13 Murung Raya; 71
    Palangka Raya
63: 01 Tanah Laut; 02 Kota Baru; 03 Banjar; 04 Barito Kuala; 05 Tapin; 06 Hulu Sungai Selatan; 07 Hulu Sungai
    Tengah; 08 Hulu Sungai Utara; 09 Tabalong; 10 Tanah Bumbu; 11 Balangan; 71 Banjarmasin; 72 Banjar Baru
64: 01 Paser; 02 Kutai Barat; 03 Kutai Kartanegara; 04 Kutai Timur; 05 Berau; 09 Penajam Paser Utara; 11 Mahakam
    Ulu; 71 Balikpapan; 72 Samarinda; 74 Bontang
65: 01 Malinau; 02 Bulungan; 03 Tana Tidung; 04 Nunukan; 71 Tarakan
71: 01 Bolaang Mongondow; 02 Minahasa; 03 Kepulauan Sangihe; 04 Kepulauan Talaud; 05 Minahasa Selatan; 06
    Minahasa Utara; 07 Bolaang Mongondow Utara; 08 Siau Tagulandang Biaro; 09 Minahasa Tenggara; 10 Bolaang
    Mongondow Selatan; 11 Bolaang Mongondow Timur; 71 Manado; 72 Bitung; 73 Tomohon; 74 Kotamobagu
72: 01 Banggai Kepulauan; 02 Banggai; 03 Morowali; 04 Poso; 05 Donggala; 06 Toli-Toli; 07 Buol; 08 Parigi
    Moutong; 09 Tojo Una-Una; 10 Sigi; 11 Banggai Laut; 12 Morowali Utara; 71 Palu
73: 01 Kepulauan Selayar; 02 Bulukumba; 03 Bantaeng; 04 Jeneponto; 05 Takalar; 06 Gowa; 07 Sinjai; 08 Maros; 09
    Pangkajene Dan Kepulauan; 10 Barru; 11 Bone; 12 Soppeng; 13 Wajo; 14 Sidenreng Rappang; 15 Pinrang; 16
    Enrekang; 17 Luwu; 18 Tana Toraja; 22 Luwu Utara; 25 Luwu Timur; 26 Toraja Utara; 71 Makassar; 72 Parepare;
    73 Palopo
74: 01 Buton; 02 Muna; 03 Konawe; 04 Kolaka; 05 Konawe Selatan; 06 Bombana; 07 Wakatobi; 08 Kolaka Utara; 09
    Buton Utara; 10 Konawe Utara; 11 Kolaka Timur; 12 Konawe Kepulauan; 13 Muna Barat; 14 Buton Tengah; 15 Buton
    Selatan; 71 Kendari; 72 Baubau
75: 01 Boalemo; 02 Gorontalo; 03 Pohuwato; 04 Bone Bolango; 05 Gorontalo Utara; 71 Gorontalo
76: 01 Majene; 02 Polewali Mandar; 03 Mamasa; 04 Mamuju; 05 Pasangkayu; 06 Mamuju Tengah
81: 01 Maluku Tenggara Barat; 02 Maluku Tenggara; 03 Maluku Tengah; 04 Buru; 05 Kepulauan Aru; 06 Seram Bagian
    Barat; 07 Seram Bagian Timur; 08 Maluku Barat Daya; 09 Buru Selatan; 71 Ambon; 72 Tual
82: 01 Halmahera Barat; 02 Halmahera Tengah; 03 Kepulauan Sula; 04 Halmahera Selatan; 05 Halmahera Utara; 06
    Halmahera Timur; 07 Pulau Morotai; 08 Pulau Taliabu; 71 Ternate; 72 Tidore Kepulauan
91: 01 Fakfak; 02 Kaimana; 03 Teluk Wondama; 04 Teluk Bintuni; 05 Manokwari; 06 Sorong Selatan; 07 Sorong; 08
    Raja Ampat; 09 Tambrauw; 10 Maybrat; 11 Manokwari Selatan; 12 Pegunungan Arfak; 71 Sorong
94: 01 Merauke; 02 Jayawijaya; 03 Jayapura; 04 Nabire; 08 Kepulauan Yapen; 09 Biak Numfor; 10 Paniai; 11 Puncak
    Jaya; 12 Mimika; 13 Boven Digoel; 14 Mappi; 15 Asmat; 16 Yahukimo; 17 Pegunungan Bintang; 18 Tolikara; 19
    Sarmi; 20 Keerom; 26 Waropen; 27 Supiori; 28 Mamberamo Raya; 29 Nduga; 30 Lanny Jaya; 31 Mamberamo Tengah;
    32 Yalimo; 33 Puncak; 34 Dogiyai; 35 Intan Jaya; 36 Deiyai; 71 Jayapura
"""


def _parse_regencies(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for prov, body in re.findall(r"(?m)^(\d{2}): (.*(?:\n    .*)*)", text):
        for entry in " ".join(body.split()).split(";"):
            num, name = entry.strip().split(" ", 1)
            out[prov + num] = name
    return out


REGENCIES = _parse_regencies(_REGENCY_LIST)
assert len(REGENCIES) == 514, len(REGENCIES)

# A printed regency name (normalised by _key) that BPS's list spells differently. Add here when a book's name is
# not recognised; the reader names it.
REGENCY_ALIASES = {
    "TOBASAMOSIR": "TOBA",
    "MAMUJUUTARA": "PASANGKAYU",
    "KEPULAUANTANIMBAR": "MALUKUTENGGARABARAT",
    "PADANGSIDEMPUAN": "PADANGSIDIMPUAN",
    "LIMAPULUHKOTO": "LIMAPULUHKOTA",
    "PAKPAKBARAT": "PAKPAKBHARAT",
    "KUTAIKERTANEGARA": "KUTAIKARTANEGARA",
    "PANGKALANPINANG": "PANGKALPINANG",
    "PALI": "PENUKALABABLEMATANGILIR",
    "OKU": "OGANKOMERINGULU",
    "OKI": "OGANKOMERINGILIR",
    "OKUSELATAN": "OGANKOMERINGULUSELATAN",
    "OKUTIMUR": "OGANKOMERINGULUTIMUR",
    "MURATARA": "MUSIRAWASUTARA",
    "MAHAKAMHULU": "MAHAKAMULU",            # Kalimantan Timur 2021
    "PULAUTALILABU": "PULAUTALIABU",        # Maluku Utara 2024
    "SINJUNJUNG": "SIJUNJUNG",              # Sumatera Barat 2024
}
# Names that only make sense inside one province: misprints in that province's books.
PROVINCE_REGENCY_ALIASES = {
    "13": {"SELATAN": "PESISIRSELATAN"},    # Sumatera Barat 2024 prints 'Kabupaten Selatan' for Pesisir Selatan
}


def provinces_of(wave: int) -> list[str]:
    """BPS province codes for a wave: 34 before the 2022 Papua split, 38 after."""
    new = set(SPLIT_2022) if wave < 2022 else set()
    return [c for c in PROVINCES if c not in new]


def regencies_of(province: str, wave: int) -> list[str]:
    """BPS regency codes of a province as it stood in the wave year."""
    if wave >= 2022 and province in SPLIT_2022:
        return list(SPLIT_2022[province])
    moved = {c for p in SPLIT_2022 for c in SPLIT_2022[p]} if wave >= 2022 else set()
    return [c for c in REGENCIES if c[:2] == province and c not in moved]


def _key(name: str) -> str:
    """Upper case, 'Kep.' spelled out, 'Kab.'/'Kabupaten' and 'Provinsi' dropped, letters and digits only."""
    s = name.upper().replace("KEP.", "KEPULAUAN ")
    s = re.sub(r"\b(KABUPATEN|KAB|PROVINSI|PROV|ADMINISTRASI|ADM)\b\.?", " ", s)
    return re.sub(r"[^A-Z0-9]", "", s)


def _forms(key: str, province: str | None = None) -> set[str]:
    out = {key, REGENCY_ALIASES.get(key, key), key.replace("DAN", "")}
    if province in PROVINCE_REGENCY_ALIASES and key in PROVINCE_REGENCY_ALIASES[province]:
        out.add(PROVINCE_REGENCY_ALIASES[province][key])
    for k in list(out):
        for prefix in ("KEPULAUAN", "PULAU"):
            if k.startswith(prefix) and len(k) > len(prefix) + 2:
                out.add(k[len(prefix):])
    return out


@functools.lru_cache(maxsize=None)
def _province_keys() -> dict[str, str]:
    keys = {}
    for c, name in PROVINCES.items():
        for n in (name, *_PROVINCE_ALIASES.get(c, [])):
            keys[_key(n)] = c
    return keys


def province_code(printed: str) -> str | None:
    """BPS 2-digit code of a printed province name, or None."""
    return _province_keys().get(_key(_clean_label(printed)))


def regency_code(printed: str, candidates: list[str]) -> str | None:
    """BPS 4-digit code of a printed regency name among `candidates` (one province's), or None. 'Kota X' is a city
    (code 71 and up); a name without it is a regency, except where only a regency fits ('Kota Baru', Kalimantan
    Selatan) or only a city ('Tarakan')."""
    s = re.sub(r"(?i)^(kota\s+)+", "Kota ", _clean_label(printed))      # 'Kota Kota Ternate' (Maluku Utara 2024)
    if not candidates:
        return None
    province = candidates[0][:2]
    cities = [c for c in candidates if int(c[2:]) >= 71]
    kabs = [c for c in candidates if int(c[2:]) < 71]
    m = re.match(r"(?i)kota\s+(?:adm(?:inistrasi)?\.?\s+)?(.+)", s)
    tries = [(m.group(1), cities), (s, kabs)] if m else [(s, kabs), (s, cities)]
    for text, pool in tries:
        f = _forms(_key(text), province)
        hits = [c for c in pool if _forms(_key(REGENCIES[c])) & f]
        if len(hits) == 1:
            return hits[0]
    return None


def _clean_label(label: str) -> str:
    """A printed row name without footnote marks glued to it ('Papua Tengah1', 'Papua*')."""
    s = re.sub(r"(?<=[A-Za-z)])[\d*]+$", "", label.strip())
    return " ".join(s.split())


# --------------------------------------------------------------------------------------------------
# Text
# --------------------------------------------------------------------------------------------------

def _pdftotext() -> str:
    exe = shutil.which("pdftotext") or "/opt/homebrew/bin/pdftotext"
    if not Path(exe).exists():
        raise FileNotFoundError("pdftotext (poppler) not found on PATH or in /opt/homebrew/bin")
    return exe


@functools.lru_cache(maxsize=None)
def _pages_of(path: str) -> tuple[str, ...]:
    out = subprocess.run([_pdftotext(), "-layout", "-nodiag", "-enc", "UTF-8", path, "-"],
                         capture_output=True, check=True)
    return tuple(out.stdout.decode("utf-8").replace("\u200b", "").replace("\u00a0", " ").split("\f"))


def _pages(pdf_path) -> tuple[str, ...]:
    """The PDF's pages as text; index i is PDF page i + 1."""
    path = Path(pdf_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    return _pages_of(str(path))


@functools.lru_cache(maxsize=None)
def _bbox_page(path: str, page: int) -> tuple[tuple[float, float, float, float, str], ...]:
    """Word boxes (xMin, yMin, xMax, yMax, text) of one PDF page (1-based), from `pdftotext -bbox -nodiag`."""
    out = subprocess.run([_pdftotext(), "-bbox", "-nodiag", "-enc", "UTF-8", "-f", str(page), "-l", str(page), path,
                          "-"], capture_output=True, check=True)
    found = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',
                       out.stdout.decode("utf-8"))
    return tuple((float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in found)


def _flat(text: str) -> str:
    return " ".join(text.split())


def _compact(text: str) -> str:
    """Upper case, with line-end hyphenation joined ('KE- BERADAAN') and every space removed, so that letter-spaced
    ('B A N Y A K N Y A'), hyphenated and wrapped titles and headings compare as their words."""
    s = re.sub(r"(?<=\w)[-\u00ad]\s+(?=\w)", "", text.upper())
    return re.sub(r"\s+", "", s)


def _matches(pattern: str, text: str) -> bool:
    """A heading or title pattern against printed text: on the text with hyphenation joined, or (the same words
    without spaces) on its compact form."""
    spaced = " ".join(re.sub(r"(?<=\w)[-\u00ad]\s+(?=\w)", "", text.upper()).split())
    return re.search(pattern, spaced) is not None or re.search(re.sub(r"\s+", "", pattern), _compact(text)) is not None


# Zeros print as a dash; some books use other glyphs for it (box-drawing '─', modifier prime 'ʹ').
_DASHES = {"-", "\u2013", "\u2014", "\u2212", "\u2500", "\u02b9", "\u0374", "\u2010", "\u2011", "\u2012", "\u2015"}
_DASH_CLASS = "".join(re.escape(d) for d in sorted(_DASHES))
_NUM_WORD = re.compile(r"\d{1,3}(?:[.,]\d{3})+|\d+")          # 1.208, 1,605 (Riau 2021), 1180
_PIECE = re.compile(rf"\d{{1,3}}(?:[.,]\d{{3}})+|\d+|[{_DASH_CLASS}]")


def _words(line: str, split: bool = True) -> list[tuple[int, int, str]]:
    """(start column, end column, text) for each run of non-spaces.

    - A run of dash glyphs is one zero ('-─', Jawa Tengah 2024).
    - A figure glued to a dash ('1–') is two words; with split=False it is the figure alone, the dash a stray mark
      (Jawa Barat 2024: 'Indramayu ... 1–' in the last column).
    - A figure broken by single spaces around its thousands point ('1 .5 1 1', '1. 223'; Bengkulu 2021) is joined.
    """
    raw = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", line)]
    joined: list[tuple[int, int, str]] = []
    i = 0
    while i < len(raw):
        x0, x1, w = raw[i]
        j, text = i, w
        while j + 1 < len(raw) and raw[j + 1][0] == raw[j][1] + 1 and re.fullmatch(r"[\d.]+", raw[j + 1][2]) \
                and re.fullmatch(r"[\d.]+", text):
            j += 1
            text += raw[j][2]
        if j > i and "." in text and re.fullmatch(r"\d{1,3}(?:\.\d{3})+", text):
            joined.append((x0, raw[j][1], text))
            i = j + 1
            continue
        joined.append((x0, x1, w))
        i += 1
    out = []
    for x0, x1, w in joined:
        parts = _PIECE.findall(w)
        if len(parts) > 1 and "".join(parts) == w and any(p in _DASHES for p in parts) \
                and not all(p in _DASHES for p in parts):
            if split:
                for p in parts:
                    out.append((x0, x0 + len(p), p))
                    x0 += len(p)
            else:
                out.append((x0, x1, "".join(p for p in parts if p not in _DASHES)))
        else:
            out.append((x0, x1, w))
    return out


def _is_number(word: str) -> bool:
    return (word != "" and all(ch in _DASHES for ch in word)) or _NUM_WORD.fullmatch(word) is not None


def _value(word: str) -> int:
    return 0 if all(ch in _DASHES for ch in word) else int(word.replace(".", "").replace(",", ""))


def _groupings(words: list[tuple[int, int, str]], n: int) -> list[list[tuple[int, int, int]]]:
    """Ways to read a row's numeric words as `n` numbers, each (x0, x1, value). A number is one word, or (national
    2021 book) a 1-3 digit word followed by 3-digit words one space apart ('6 511', '11 454')."""
    out: list[list[tuple[int, int, int]]] = []

    def walk(i: int, acc: list):
        if len(acc) > n or len(out) > 8:
            return
        if i == len(words):
            if len(acc) == n:
                out.append(list(acc))
            return
        x0, x1, w = words[i]
        acc.append((x0, x1, _value(w)))
        walk(i + 1, acc)
        acc.pop()
        if re.fullmatch(r"\d{1,3}", w):
            j, digits, end = i, w, x1
            while j + 1 < len(words) and re.fullmatch(r"\d{3}", words[j + 1][2]) and words[j + 1][0] == end + 1:
                j += 1
                digits += words[j][2]
                end = words[j][1]
                acc.append((x0, end, int(digits)))
                walk(j + 1, acc)
                acc.pop()
    walk(0, [])
    return out


def _place(words: list[tuple[int, int, str]], centres: list[float]) -> list[int] | None:
    """Columns for a row with blank cells: each figure to a column, in order, each figure in its own nearest column;
    None if that is impossible."""
    n, m = len(words), len(centres)
    if n > m:
        return None
    inf = float("inf")
    best = [[0.0] * (m + 1)] + [[inf] * (m + 1) for _ in range(n)]
    for i in range(1, n + 1):
        for j in range(i, m + 1):
            mid = (words[i - 1][0] + words[i - 1][1]) / 2
            best[i][j] = min(best[i][j - 1], best[i - 1][j - 1] + abs(mid - centres[j - 1]))
    cols, i, j = [], n, m
    while i > 0:
        if j > i and best[i][j] == best[i][j - 1]:
            j -= 1
            continue
        cols.append(j - 1)
        i -= 1
        j -= 1
    cols = cols[::-1]
    for (x0, x1, _w), c in zip(words, cols):
        mid = (x0 + x1) / 2
        if min(range(m), key=lambda k: abs(mid - centres[k])) != c:
            return None
    return cols


# --------------------------------------------------------------------------------------------------
# Table layouts (national numbering; the provincial books use the same numbers)
# --------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Spec:
    key: str                               # the table's role: income, electricity, river, ...
    number: str                            # the plan's table number for this wave
    title: str                             # regex on the page's title (capitals; matched without spaces)
    columns: dict                          # printed column number -> (item, regex its printed heading must match)
    total: int | None = None               # column number of a printed row total, if any
    groups: tuple = ()                     # tuples of column-number tuples whose row sums must be equal
    spans: tuple = ()                      # (column numbers, regex): a group heading printed over those columns
    layout: str = "national"               # the layout's name, recorded in the checks


def _variant(spec: Spec, layout: str, columns: dict, title: str | None = None, groups: tuple = (),
             spans: tuple = ()) -> Spec:
    """The same table with other printed columns; the row-total column is found again by its item."""
    total = next((k for k, (item, _p) in columns.items() if item == "total"), None)
    return Spec(spec.key, spec.number, title or spec.title, columns, total=total, groups=groups, spans=spans,
                layout=layout)


def _without(columns: dict, *items: str) -> dict:
    """The columns without some items, numbered on from (2) as such a book prints them."""
    kept = [v for _k, v in sorted(columns.items()) if v[0] not in items]
    return {i + 2: v for i, v in enumerate(kept)}


_UNITS = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN|SUBDISTRICT"),
          4: ("upt_spt", r"UPT|TRANSMIGRA"), 5: ("total", r"JUMLAH|TOTAL")}
# West Sumatra prints its nagari (the province's village-level units, which BPS counts as desa nationally) in a
# column of their own; units() adds them to desa.
_UNITS_NAGARI = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN|SUBDISTRICT"),
                 4: ("nagari", r"NAGARI"), 5: ("upt_spt", r"UPT|TRANSMIGRA"), 6: ("total", r"JUMLAH|TOTAL")}
# ... and in 2024 and 2025 after UPT/SPT.
_UNITS_NAGARI_LAST = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN|SUBDISTRICT"),
                      4: ("upt_spt", r"UPT|TRANSMIGRA"), 5: ("nagari", r"NAGARI"), 6: ("total", r"JUMLAH|TOTAL")}
# Jawa Tengah 2021 prints no UPT/SPT column (the province has none): desa + kelurahan = total in every row.
_UNITS_NO_UPT = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN"), 4: ("total", r"JUMLAH|TOTAL")}
# Maluku Utara 2021 numbers its columns (1) (2) (3) (5) (6).
_UNITS_NO_4 = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN|SUBDISTRICT"),
               5: ("upt_spt", r"UPT|TRANSMIGRA"), 6: ("total", r"JUMLAH|TOTAL")}

_CONSTRUCTION = r"KONS?TRUKSI|CONSTRUCTION"             # 'Kontruksi' in Kalimantan Utara 2021
_INCOME_2024 = {
    2: ("income_agriculture", r"PERTANIAN|AGRICULTURE"), 3: ("income_mining", r"PERTAMBANGAN|MINING"),
    4: ("income_manufacturing", r"INDUSTRI|MANUFACTURING"), 5: ("income_electricity_gas", r"LISTRIK|ELECTRICITY"),
    6: ("income_water_waste", r"AIR|WATER|SAMPAH|WASTE"), 7: ("income_construction", _CONSTRUCTION),
    8: ("income_trade", r"PERDAGANGAN|TRADE"), 9: ("income_transport", r"PENGANGKUTAN|TRANSPORT"),
    10: ("income_accommodation_food", r"AKOMODASI|ACCOMMODATION"),
    11: ("income_information_communication", r"INFORMASI|INFORMATION"),
    12: ("income_finance_insurance", r"KEUANGAN|FINANCIAL"), 13: ("income_real_estate", r"REAL ESTAT"),
    14: ("income_professional", r"PROFESIONAL|PROFESSIONAL"), 15: ("income_business_support", r"PENYEWAAN|RENTAL"),
    16: ("income_public_administration", r"ADMINISTRASI|PUBLIC"), 17: ("income_education", r"PENDIDIKAN|EDUCATION"),
    18: ("income_health_social", r"KESEHATAN|HEALTH"), 19: ("income_arts_recreation", r"KESENIAN|ARTS"),
    20: ("income_other_services", r"JASA LAINNYA|OTHER SERVICE"),
    21: ("income_household_employer", r"KELUARGA|FAMILY"),
    22: ("income_extraterritorial", r"INTERNASIONAL|INTERNATIONAL"), 23: ("total", r"JUMLAH|TOTAL"),
}
_INCOME_2021 = {
    2: ("income_agriculture", r"PERTANIAN|AGRICULTURE"), 3: ("income_mining", r"PERTAMBANGAN|MINING"),
    4: ("income_manufacturing", r"INDUSTRI|MANUFACTURING"), 5: ("income_electricity_gas", r"LISTRIK|ELECTRICITY"),
    6: ("income_water_waste", r"AIR|WATER|SAMPAH|WASTE"), 7: ("income_construction", _CONSTRUCTION),
    8: ("income_trade", r"PERDAGANGAN|TRADE"), 9: ("income_transport", r"TRANSPORTASI|TRANSPORT"),
    10: ("income_accommodation_food", r"AKOMODASI|ACCOMMODATION"),
    11: ("income_information_communication", r"INFORMASI|INFORMATION"),
    12: ("income_finance_insurance", r"KEUANGAN|FINANCIAL"), 13: ("income_real_estate", r"REAL ESTAT"),
    14: ("income_business_services", r"PERUSAHAAN|BUSIN"),
    15: ("income_public_administration", r"ADMINISTRASI|PUBLIC|SECURITY"),
    16: ("income_education", r"PENDIDIKAN|EDUCATION"), 17: ("income_health_social", r"KESEHATAN|HEALTH"),
    18: ("income_other_services", r"JASA LAINNYA|OTHER"), 19: ("total", r"JUMLAH|TOTAL"),
}
_INCOME_2025 = {2: ("income_agriculture", r"PERTANIAN|AGRICULTURE"),
                3: ("income_manufacturing", r"INDUSTRI|MANUFACTURING"),
                4: ("income_services", r"JASA|SERVICE"), 5: ("total", r"JUMLAH|TOTAL")}

_FAMILIES = {2: ("families_pln", r"(?<!NON )\bPLN\b|(?<!NON- )STATE ELECTRICITY"),
             3: ("families_non_pln", r"NON[- ]*(PLN|STATE)"),
             4: ("families_not_using_electricity", r"BUKAN|NON[- ]*ELECTRIC")}
_ELECTRICITY_2024 = {**_FAMILIES,
                     5: ("lighting_electric_government", r"(?<!NON )PEMERINTAH|(?<!NON-)STATE ELECTRICITY"),
                     6: ("lighting_electric_other", r"NON PEMERINTAH|NON-STATE"),
                     7: ("lighting_non_electric", r"NON LISTRIK|NON ELECTRIC")}
_LIGHTING_2025 = {2: ("lighting_electric_government", r"(?<!NON )PEMERINTAH|(?<!NON )GOVERNMENT"),
                  3: ("lighting_electric_other", r"NON PEMERINTAH|NON GOVERNMENT"),
                  4: ("lighting_non_electric", r"NON LISTRIK|NON ELECTRICITY"),
                  5: ("lighting_none", r"TIDAK ADA|NO LIGHTING"), 6: ("total", r"JUMLAH|TOTAL")}

_RIVER = {2: ("river_bathing_washing", r"MANDI|BATHING"), 3: ("river_drinking_cooking", r"MINUM|DRINKING|MASAK"),
          4: ("river_drinking_water_source", r"BAHAN BAKU|SOURCE|AIR MINUM"),
          5: ("river_irrigation", r"PENGAIRAN|IRIGASI|IRRIGATION"), 6: ("river_tourism", r"PARIWISATA|TOURISM"),
          7: ("river_fishery", r"PERIKANAN|FISHERY"), 8: ("river_transport", r"TRANSPORT"),
          9: ("river_power", r"PEMBANGKIT|POWER"), 10: ("river_industry", r"INDUSTRI|INDUSTRIES|PABRIK"),
          11: ("river_other", r"LAINNYA|OTHERS"), 12: ("river_not_used", r"TIDAK|NOT USED|DIMANFAATKAN")}

_COURSES = {2: ("course_language", r"BAHASA|LANGUAGE|FOREIGN"), 3: ("course_computer", r"KOMPUTER|COMPUTER"),
            4: ("course_sewing_fashion", r"MENJAHIT|BUSANA|FASHION"), 5: ("course_beauty", r"KECANTIKAN|BEAUTY"),
            6: ("course_automotive", r"MONTIR|MOTOR|AUTOMOTIVE"), 7: ("course_electronics", r"ELEKTRONIKA|ELECTRONICS"),
            8: ("course_other", r"LAINNYA|OTHERS"), 9: ("course_none", r"TIDAK ADA|NO SKILLS|KETERAM")}

_CREDIT = {2: ("kur_yes", r"KUR|USAHA RAKYAT"), 3: ("kkpe_yes", r"KKP-?E|KETAHANAN PANGAN"),
           4: ("kuk_yes", r"KUK|USAHA KECIL"), 5: ("kube_yes", r"KUBE|KELOMPOK USAHA")}

_UPDATED = r"(?<!TIDAK )DIPERBAHARUI|(?<!NOT )UPDATE"
_NOT_UPDATED = r"TIDAK DIPERBAHARUI|NOT UPDATE"
_FINANCE_2024 = {2: ("sid_updated", _UPDATED), 3: ("sid_not_updated", _NOT_UPDATED), 4: ("sid_none", r"TIDAK ADA|NONE"),
                 5: ("siskeudes_updated", _UPDATED), 6: ("siskeudes_not_updated", _NOT_UPDATED),
                 7: ("siskeudes_none", r"TIDAK ADA|NONE")}
_FINANCE_2025 = {2: ("siskeudes_updated", _UPDATED), 3: ("siskeudes_not_updated", _NOT_UPDATED),
                 4: ("siskeudes_none", r"TIDAK ADA|NONE")}

_CRIME = {2: ("crime_theft", r"PENCURIAN|THEFT"), 3: ("crime_robbery", r"KEKERASAN|ROBBERY"),
          4: ("crime_fraud", r"PENIPUAN|FRAUD|PENGGELAPAN"), 5: ("crime_assault", r"PENGANIAYAAN|PERSECUTION"),
          6: ("crime_arson", r"PEMBAKARAN|ARSON"), 7: ("crime_sexual", r"PERKOSAAN|RAPE|KESUSILAAN"),
          8: ("crime_drugs", r"NARKOBA|DRUG"), 9: ("crime_gambling", r"PERJUDIAN|GAMBLING"),
          10: ("crime_murder", r"PEMBUNUHAN|MURDER"), 11: ("crime_trafficking", r"PERDAGANGAN|TRAFFICKING"),
          12: ("corruption_yes", r"KORUPSI|CORRUPTION"), 13: ("crime_none", r"TIDAK ADA|NO INCIDENT")}

_YES, _NO = r"(?<!TIDAK )\bADA\b|(?<!NOT )EXIST", r"TIDAK ADA|NOT EXIST"
_CLIMATE_2025 = {2: ("biopore_yes", _YES), 3: ("biopore_no", _NO),
                 4: ("renewables_yes", _YES), 5: ("renewables_no", _NO),
                 6: ("cropping_pattern_yes", _YES), 7: ("cropping_pattern_no", _NO),
                 8: ("rainwater_harvesting_yes", _YES), 9: ("rainwater_harvesting_no", _NO),
                 10: ("terraces_yes", _YES), 11: ("terraces_no", _NO)}

_SPANS_31 = (((2, 3), r"PENGGUNA|CONSUMER"), ((5, 6, 7), r"PENERANGAN|ILLUMINATION"))   # one word: group headings
                                                                                         # fall across columns
_SPANS_101 = (((2, 3, 4), r"INFORMASI|INFORMATION"), ((5, 6, 7), r"KEUANGAN|FINANCIAL"))

# Titles, matched on the page's title text in capitals with spaces removed (some books space their letters out or
# split words over lines), so each is the shortest phrase that names the table and no other.
# '... Wilayah Administrasi (Pemerintahan) Terendah Menurut (Kabupaten/Kota dan) Klasifikasi (Status) Pemerintahan'
_T_UNITS = (r"ADMINISTRASI (PEMERINTAHAN )?TERENDAH"           # Kalimantan Barat 2024 prints no more of the title
            r"|(TERENDAH|ADMINISTRASI PEMERINTAHAN) MENURUT .{0,40}(KLASIFIKASI|STATUS) PEMERINTAHAN")   # Riau 2024
_T_INCOME = r"SUMBER PENGHASILAN"
_T_RIVER = r"DILALUI SUNGAI"
_T_COURSES = r"LEMBAGA KETERAMPILAN"
_T_CREDIT = r"FASILITAS PERKREDITAN"
_T_CRIME = r"TINDAK KEJAHATAN SELAMA SETAHUN TERAKHIR MENURUT (KABUPATEN.{0,12}DAN )?JENIS"   # Papua Barat Daya 2024
_T_ELECTRICITY = r"KELUARGA PENGGUNA LISTRIK (DAN )?SUMBER PENERANGAN"      # Bali 2024: 'Listrik, Sumber ...'
_T_FINANCE = r"SISTEM INFORMASI DESA (DAN )?SISTEM KEUANGAN DESA"

SPECS: dict[int, dict[str, Spec]] = {
    2021: {
        "units": Spec("units", "1.2", _T_UNITS, _UNITS, total=5),
        "units_nagari": Spec("units", "1.2", _T_UNITS, _UNITS_NAGARI, total=6, layout="nagari"),
        "income": Spec("income", "2.1", _T_INCOME, _INCOME_2021, total=19),
        "electricity": Spec("electricity", "3.1", _T_ELECTRICITY, _ELECTRICITY_2024, spans=_SPANS_31),
        "river": Spec("river", "3.8", _T_RIVER, _RIVER),
        "courses": Spec("courses", "4.1", _T_COURSES, _COURSES),
        "credit": Spec("credit", "9.2", _T_CREDIT, _CREDIT),
        "finance": Spec("finance", "10.1", _T_FINANCE, _FINANCE_2024, groups=(((2, 3, 4), (5, 6, 7)),),
                        spans=_SPANS_101),
        "crime": Spec("crime", "18.4", _T_CRIME, _CRIME),
    },
    2024: {
        "units": Spec("units", "1.2", _T_UNITS, _UNITS, total=5),
        "units_nagari": Spec("units", "1.2", _T_UNITS, _UNITS_NAGARI, total=6, layout="nagari"),
        "income": Spec("income", "2.1", _T_INCOME, _INCOME_2024, total=23),
        "electricity": Spec("electricity", "3.1", _T_ELECTRICITY, _ELECTRICITY_2024, spans=_SPANS_31),
        "river": Spec("river", "3.8", _T_RIVER, _RIVER),
        "courses": Spec("courses", "4.2", _T_COURSES, _COURSES),
        "credit": Spec("credit", "9.5", _T_CREDIT, _CREDIT),
        "finance": Spec("finance", "10.1", _T_FINANCE, _FINANCE_2024, groups=(((2, 3, 4), (5, 6, 7)),),
                        spans=_SPANS_101),
        "crime": Spec("crime", "18.4", _T_CRIME, _CRIME),
    },
    2025: {
        "units": Spec("units", "1.2", _T_UNITS, _UNITS, total=5),
        "units_nagari": Spec("units", "1.2", _T_UNITS, _UNITS_NAGARI, total=6, layout="nagari"),
        "income": Spec("income", "1.5", _T_INCOME, _INCOME_2025, total=5),
        "electricity": Spec("electricity", "2.1", r"PENGGUNA LISTRIK DAN BUKAN PENGGUNA LISTRIK", _FAMILIES),
        "street_lighting": Spec("street_lighting", "2.2", r"SUMBER PENERANGAN JALAN UTAMA", _LIGHTING_2025, total=6),
        "renewables": Spec("renewables", "2.8", r"ADAPTASI DAN MITIGASI PERUBAHAN IKLIM", _CLIMATE_2025,
                           groups=(((2, 3), (4, 5), (6, 7), (8, 9), (10, 11)),),
                           spans=(((4, 5), r"TERBARUKAN|RENEWABLE"), ((2, 3), r"BIOPORI|BIOPORE"))),
        "credit": Spec("credit", "5.5", _T_CREDIT, _CREDIT),
        "finance": Spec("finance", "6.2", r"KEBERADAAN SISTEM KEUANGAN DESA", _FINANCE_2025),
    },
}

# Layouts some provincial books print instead of the national one, tried in order after it. A layout is chosen only
# if its printed column numbers are exactly its own and every heading fits its item; items keep their keys, and an
# item the book does not print is simply absent from its counts.
ALTERNATIVES: dict[tuple[int, str], list[Spec]] = {}
for _w in SPECS:
    _u = SPECS[_w]["units"]
    ALTERNATIVES[(_w, "units")] = [SPECS[_w]["units_nagari"],
                                   _variant(_u, "nagari after UPT/SPT", _UNITS_NAGARI_LAST),
                                   _variant(_u, "no UPT/SPT column", _UNITS_NO_UPT),
                                   _variant(_u, "columns numbered without (4)", _UNITS_NO_4)]
for _w in (2021, 2024):
    # Sulawesi Tengah 2024 prints no tourism column on its river table; Riau and Kalimantan Timur 2021 print no
    # 'no crime' column on the crime table.
    ALTERNATIVES[(_w, "river")] = [_variant(SPECS[_w]["river"], "no tourism column", _without(_RIVER, "river_tourism"))]
    ALTERNATIVES[(_w, "crime")] = [_variant(SPECS[_w]["crime"], "no 'no crime' column", _without(_CRIME, "crime_none"))]

# Sulawesi Tengah 2024 prints education and public administration as one income column.
_INCOME_2024_EDU_ADMIN = {k: v for k, v in _INCOME_2024.items() if k <= 15}
_INCOME_2024_EDU_ADMIN[16] = ("income_education_public_administration",
                              r"PENDIDIKAN DAN ADMINISTRASI|EDUCATION AND PUBLIC")
_INCOME_2024_EDU_ADMIN.update({k - 1: v for k, v in _INCOME_2024.items() if k >= 18})
ALTERNATIVES[(2024, "income")] = [_variant(SPECS[2024]["income"], "education and public administration as one column",
                                           _INCOME_2024_EDU_ADMIN)]
# Jawa Tengah 2024 prints no 'Tidak Ada' columns on 10.1; Sulawesi Tengah 2024's 10.1 has the information system only.
ALTERNATIVES[(2024, "finance")] = [
    _variant(SPECS[2024]["finance"], "no 'none' columns",
             {2: _FINANCE_2024[2], 3: _FINANCE_2024[3], 4: _FINANCE_2024[5], 5: _FINANCE_2024[6]},
             spans=(((2, 3), r"INFORMASI|INFORMATION"), ((4, 5), r"KEUANGAN|FINANCIAL"))),
    _variant(SPECS[2024]["finance"], "village information system only",
             {2: _FINANCE_2024[2], 3: _FINANCE_2024[3], 4: _FINANCE_2024[4]}, title=r"KEBERADAAN SISTEM INFORMASI DESA",
             spans=(((2, 3, 4), r"INFORMASI|INFORMATION"),)),
]
# Maluku Utara 2021 prints families by electricity use only ('Banyaknya Desa Menurut Keberadaan Keluarga Pengguna
# Listrik'), without street lighting.
ALTERNATIVES[(2021, "electricity")] = [_variant(SPECS[2021]["electricity"], "families only", _FAMILIES,
                                                title=r"KEBERADAAN KELUARGA PENGGUNA LISTRIK")]

# Printing errors in single books, each checked against the national book or the book's own tables; applied only to
# that book and recorded in its checks. {(wave, province, table): {"headings": {column: heading as printed},
# "cells": {(row code or 'total', column): (as printed, read as)}, "rows": {name as printed: code}, "why": ...}}
MISPRINTS: dict[tuple[int, str, str], dict] = {
    (2024, "75", "income"): {
        "headings": {9: "Industri Pengolahan Manufacturing",
                     10: "Pengangkutan dan Pergudangan Transportation and Storage",
                     11: "Penyediaan Akomodasi dan Makan Minum Accommodation and Food Service Activities"},
        "why": "Gorontalo 2024 heads columns (9)-(11) one sector late (Industri Pengolahan is column (4)); the figures "
               "follow the national order: the province row equals the national book's Gorontalo row (transport 6, "
               "accommodation 0, information 0) and the sectors add up to the printed totals"},
    (2021, "71", "river"): {
        "headings": {8: "Perikanan Fishery"},
        "why": "Sulawesi Utara 2021 heads column (8) 'Perikanan' a second time; its figures are transport: the "
               "province total, 11, is the national book's Sulawesi Utara transport figure"},
    (2024, "33", "electricity"): {
        "cells": {("total", 3): (152, 52)},
        "why": "Jawa Tengah 2024 prints 152 villages with non-PLN users in its total row; its regencies add up to 52, "
               "the national book's figure for Jawa Tengah"},
    (2024, "32", "income"): {
        "cells": {("3212", 7): (1, 10)},
        "why": "Jawa Barat 2024 prints '1-' (a dash glued to the 1) in Indramayu's construction cell; Indramayu's "
               "sectors add up to its printed total (317), and the construction column to the province's (231, the "
               "national book's figure too), only if it is 10"},
    (2024, "72", "finance"): {
        "rows": {"Banggai": "7203", "Morowali": "7202"},
        "why": "Sulawesi Tengah 2024 prints Banggai's and Morowali's rows of 10.1 under each other's names: the row "
               "named Banggai adds up to 126 desa, Morowali's number in table 1.2, and the row named Morowali to "
               "291, Banggai's; every other row adds up to its own regency's desa"},
    (2024, "36", "crime"): {
        "cells": {("3603", 2): (0, 147)},
        "why": "Banten 2024 prints '-' for Kabupaten Tangerang's theft cell; the province total, 781 (the national "
               "book's figure too), less the other regencies is 147"},
}


# --------------------------------------------------------------------------------------------------
# Pages of a table
# --------------------------------------------------------------------------------------------------

_MARKER = re.compile(r"\((\d{1,2})\)")
_CONTINUED = re.compile(r"LANJUTAN|SAMBUNGAN|CONTINU")
_FURNITURE = re.compile(r"(?i)statistik\s+potensi|potential\s+statistics")
_NUMBER = re.compile(r"(?<![\d.,])(\d{1,2})\s?\.\s?(\d{1,2})(?![\d.,])")     # 2.1, 1. 2 (Bengkulu), 02. 1
_SECTION = re.compile(r"(?i)^\s*(kabupaten|kota)\s*/\s*(regency|municipality)\s*$")
_ENGLISH = re.compile(r"(?i)\b(regency|municipality|province)\s*$")     # 'Paser Regency' under 'Kabupaten Paser'


def _is_title_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    c = _compact(s)
    if re.search(r"TABEL|TABLE|LANJUTAN|CONTINU|SAMBUNGAN|BANYAKNYA|NUMBEROF", c) or _FURNITURE.search(s) \
            or re.fullmatch(r":?\d{1,2}\.\d{1,2}", c):
        return True
    words = [w for w in s.split() if re.search(r"[A-Za-z]", w)]
    if words and all(w == w.upper() for w in words) and re.search(r"(?<![(A-Z])[A-Z]{4,}", s):
        return True            # 2021/2024 titles and chapter names, in capitals (not 'PLN', '(KUR)', 'UPT/SPT')
    return bool(re.search(r",\s*20\d\d\s*$|\b(by|Menurut)\s+(Province|Provinsi|Regency|Kabupaten)", s))  # 2025


def _looks_like_row(line: str) -> bool:
    words = _words(line)
    return len(words) >= 2 and _is_number(words[-1][2]) and re.search(r"[A-Za-z]{3,}", line) is not None


@dataclass
class _Row:
    label: str                 # name as printed (footnote marks removed)
    line: int
    values: dict = field(default_factory=dict)    # printed column number -> count
    code: str | None = None
    level: str = ""            # 'province', 'regency', or 'national' (the INDONESIA row)
    total: bool = False        # the table's total row
    blanks: int = 0            # cells printed blank, read as zero
    stray_zeros: int = 0       # more zero marks than columns in an all-zero row
    stray_dashes: int = 0      # a dash glued to a figure, read as a stray mark


@dataclass
class _Page:
    index: int
    head: str                  # flattened text above the column headings (running head and title)
    number: str | None         # the printed table number
    continued: bool
    markers: dict              # column number -> x centre in the layout text (renumbered on restarted pages)
    first_data_line: int
    lines: list
    printed_page: str | None = None
    offset: int = 0            # added to the printed column numbers on a page that numbers its columns from (2)


def _page_layout(text: str, index: int) -> list[_Page]:
    """The blocks of columns on a page, each with its column numbers and title; none if the page has no '(1)' column
    number. A page has two blocks where a book prints a garbled copy of a table's first half beside its second
    (Bengkulu 2021, 3.8)."""
    lines = text.split("\n")
    ones = [i for i, ln in enumerate(lines) if re.search(r"\(1\)", ln) and not re.search(r"[A-Za-z]{3,}.*\(1\)", ln)
            and i > 0]
    blocks = []
    for one in ones:
        block = _block(lines, one, index, first=not blocks)
        if block is not None:
            blocks.append(block)
    return blocks


def _block(lines: list[str], one: int, index: int, first: bool = True) -> _Page | None:
    markers: dict[int, float] = {}
    last = one
    for i in range(one, min(one + 6, len(lines))):   # '(1) (14)' then '(15) (16) ...' a line or two below (2021)
        if i > one and _looks_like_row(lines[i]):
            break
        found = [(int(m.group(1)), (m.start() + m.end()) / 2) for m in _MARKER.finditer(lines[i])]
        for n, x in found:
            markers.setdefault(n, x)
        if found:
            last = i
    if 1 not in markers or len(markers) < 2:
        return None
    top = one                  # the headings run up from the column numbers to the title (or another block's rows)
    while top > 0 and not _is_title_line(lines[top - 1]) and not _looks_like_row(lines[top - 1]):
        top -= 1
    start = 0                  # a block below another has the lines after the other's rows as its head
    if not first:
        start = top
        while start > 0 and not _looks_like_row(lines[start - 1]):
            start -= 1
    title_text = _flat("\n".join(lines[start:top]))
    m = _NUMBER.search(title_text)
    number = f"{int(m.group(1))}.{int(m.group(2))}" if m else None
    # The printed page number sits beside the running head or the chapter name, at the top or the bottom.
    page_no = None
    tail = [ln for ln in lines[last + 1:] if ln.strip()][-4:]
    for ln in lines[:top] + tail[::-1]:
        m = re.fullmatch(r"\s*(\d{1,3})\s{2,}([A-Za-z].*)|(.*[A-Za-z].*?)\s{2,}(\d{1,3})\s*", ln)
        text = (m.group(2) or m.group(3)) if m else ""
        figures = [w for w in text.split() if _is_number(w) and not re.fullmatch(r"20\d\d", w)]
        if m and len(re.findall(r"[A-Za-z]{3,}", text)) >= 2 and not figures:     # not a table row
            page_no = m.group(1) or m.group(4)
            break
    return _Page(index=index, head=title_text, number=number, continued=bool(_CONTINUED.search(_compact(title_text))),
                 markers=markers, first_data_line=last + 1, lines=lines, printed_page=page_no)


def _headings(path: str, page: _Page) -> dict[int, str]:
    """Each printed column's heading, from word boxes: the layout text shifts headings sideways (Papua Tengah 2024,
    4.2: 'Motor' sits nearer column 5 than 6), while in the PDF each heading is centred over its column number."""
    words = _bbox_page(path, page.index + 1)
    marks = []
    for x0, y0, x1, _y1, t in words:
        m = re.match(r"\((\d{1,2})\)", t)
        if m and len(t) <= 6:                   # '(4)l' (Sulawesi Utara 2025)
            n = int(m.group(1))
            marks.append((n + page.offset if n > 1 else n, (x0 + x1) / 2, y0))
    ones = [y for n, _x, y in marks if n == 1 and any(abs(y2 - y) < 3 for n2, _x2, y2 in marks if n2 != 1)]
    _require(bool(ones), f"PDF page {page.index + 1}: no column numbers among the word boxes")
    own = [y for y in ones if set(page.markers) <= {n for n, _x, y2 in marks if y - 3 <= y2 <= y + 30}]
    y_one = (own or ones)[0]
    centres: dict[int, float] = {}
    bottom = y_one
    for n, x, y in marks:
        if y_one - 3 <= y <= y_one + 30 and n not in centres:
            centres[n] = x
            bottom = max(bottom, y)
    _require(set(centres) == set(page.markers), f"PDF page {page.index + 1}: column numbers {sorted(centres)} in the "
                                                f"word boxes, {sorted(page.markers)} in the text")
    above = sorted((w for w in words if w[1] <= bottom + 2 and not re.match(r"\(\d{1,2}\)", w[4])),
                   key=lambda w: (w[1], w[0]))
    lines: list[list] = []
    for w in above:
        if lines and abs(w[1] - lines[-1][0][1]) <= 2.5:
            lines[-1].append(w)
        else:
            lines.append([w])
    heads: list = []
    for ln in reversed(lines):                 # up from the column numbers to the title
        if _is_title_line(" ".join(w[4] for w in sorted(ln))):
            break
        heads = ln + heads
    out: dict[int, list] = {n: [] for n in centres}
    for x0, y0, x1, _y1, t in sorted(heads, key=lambda w: (round(w[1]), w[0])):
        n = min(centres, key=lambda k: abs(centres[k] - (x0 + x1) / 2))
        out[n].append(t)
    return {n: " ".join(ws) for n, ws in out.items()}


def _printed_title(head: str) -> str:
    """The table's title as printed (Indonesian, then English), without the running head, 'TABEL'/'TABLE' and the
    number."""
    m = re.search(r"(?i)\bbanyaknya\b", head)
    s = head[m.start():] if m else head
    s = re.sub(r"\b(TABEL|TABLE|Tabel|Table)\b\s*:?", " ", s)
    s = _NUMBER.sub(" ", s)
    s = re.sub(r"\s:\s|\(\s*Sambungan[^)]*\)", " ", f" {s} ")
    return " ".join(s.split())


def _unshift(text: str) -> str:
    """Text in a font without a Unicode map whose glyph codes sit 29 below the characters ('%DQ\\DNQ\\D' is
    'Banyaknya'; 'À' the 'fi' ligature), as some titles are printed (Bengkulu 2024, Sulawesi Selatan 2025)."""
    return "".join("fi" if ch == "\u00c0" else chr(ord(ch) + 29) if 16 <= ord(ch) < 98 and ch != " " else ch
                   for ch in text)


def _title_key(head: str) -> str:
    """A page head for title matching: capitals, no running head, no table number, no 'TABEL'/'TABLE', no spaces."""
    s = re.sub(r"(STATISTIK\s+POTENSI\s+(DESA|KELURAHAN)|VILLAGE\s+POTENTIAL\s+STATISTICS|SUBDISTRICT\s+POTENTIAL\s+"
               r"STATISTICS).*?\b20\d\d\b", " ", head.upper())
    s = _NUMBER.sub(" ", s)
    return re.sub(r"TABEL|TABLE", "", re.sub(r"[^A-Z0-9]", "", _compact(s)))


@functools.lru_cache(maxsize=None)
def _layouts(path: str) -> tuple:
    """Each page's blocks of columns (a list, usually of one)."""
    return tuple(_page_layout(t, i) for i, t in enumerate(_pages_of(path)))


def _data_text(p: _Page) -> str:
    return _flat("\n".join(ln for ln in p.lines[p.first_data_line:] if not _FURNITURE.search(ln)))


@functools.lru_cache(maxsize=None)
def _table_pages_cached(path: str, title: str) -> tuple:
    lays = _layouts(path)
    pattern = re.sub(r"\s+", "", title)
    starts = []                # a table's first page: its head is a table title ('Banyaknya ...', 'Tabel n')
    for p in (b for blocks in lays for b in blocks if not b.continued):
        for head in (p.head, _unshift(p.head)):
            if re.search(r"TABEL|TABLE|BANYAKNYA", _compact(head)) and re.search(pattern, _title_key(head)):
                starts.append(p)
                break
    if not starts:
        return ()
    if len(starts) > 1:        # printed twice (Kalimantan Selatan 2021, 4.1): fine if the two are the same table
        _require(len({_data_text(p) for p in starts}) == 1, f"the title {title!r} heads different tables on PDF "
                                                             f"pages {[p.index + 1 for p in starts]}")
    first = starts[0]
    pages = [first]
    nxt = max(first.markers) + 1
    # Continuation blocks: further down the same page, or on the pages after. A block carries on the column numbers,
    # or (West Java, Kalimantan Utara 2021 ...) says it continues the table and numbers its columns from (2) again.
    page_no = first.index
    rest = lays[page_no][lays[page_no].index(first) + 1:]
    while True:
        p = next((b for b in rest if min(k for k in b.markers if k > 1) == nxt), None)
        if p is None:
            p = next((b for b in rest if min(k for k in b.markers if k > 1) == 2 and b.continued
                      and b.number in (None, first.number)), None)
            if p is not None:
                p_orig = p
                p = dataclasses.replace(p, markers={(k + nxt - 2 if k > 1 else k): x for k, x in p.markers.items()},
                                        offset=nxt - 2)
        else:
            p_orig = p
        if p is None:
            if page_no == first.index or page_no == pages[-1].index:
                page_no += 1                     # look on the next page
                if page_no >= len(lays):
                    break
                rest = lays[page_no]
                continue
            break
        _require(p.number in (None, first.number), f"PDF page {p.index + 1} continues table {p.number}, not "
                                                   f"{first.number}")
        pages.append(p)
        nxt = max(p.markers) + 1
        blocks = lays[p.index]
        rest = blocks[blocks.index(p_orig) + 1:]
    return tuple(pages) + tuple(("also printed on PDF page", s.index + 1) for s in starts[1:])


def _table_pages(pdf_path, spec: Spec) -> list[_Page]:
    """The pages of one table: the page whose title matches, then its continuation pages."""
    path = str(Path(pdf_path).resolve())
    _pages(pdf_path)
    found = [p for p in _table_pages_cached(path, spec.title) if isinstance(p, _Page)]
    if not found:
        _require(False, _missing_table_message(path, spec))
    return found


def _also_printed(path: str, spec: Spec) -> list[int]:
    return [p[1] for p in _table_pages_cached(path, spec.title) if not isinstance(p, _Page)]


def _missing_table_message(path: str, spec: Spec) -> str:
    pages = _pages_of(path)
    blank = sum(1 for t in pages if len(re.sub(r"\s|\d", "", t)) < 40)
    numbered = [b.index + 1 for blocks in _layouts(path) for b in blocks if b.number == spec.number]
    msg = f"{spec.key}: no page carries the title {spec.title!r} with column numbers under it"
    if numbered:
        msg += (f"; only continuation pages numbered {spec.number} are printed (PDF pages {numbered}): the table's "
                "first page is missing")
    elif blank:
        msg += (f"; no page is numbered {spec.number}, and {blank} of {len(pages)} pages carry no text (printed as "
                "images or outlines, which this reader does not read: no OCR)")
    return msg


# --------------------------------------------------------------------------------------------------
# Rows
# --------------------------------------------------------------------------------------------------

@dataclass
class _Book:
    path: str
    wave: int
    kind: str                  # 'national' or 'provincial'
    province: str | None       # BPS code of a provincial book's province
    title: str | None          # the book's title as printed on its first pages


def _split_line(line: str, split: bool = True) -> tuple[str, list[tuple[int, int, str]]]:
    """A row line's label and its trailing numeric words."""
    words = _words(line, split)
    k = len(words)
    while k > 0 and _is_number(words[k - 1][2]):
        k -= 1
    label = line[:words[k][0]] if k < len(words) else line
    return _clean_label(label), words[k:]


def _printed_code(label: str) -> tuple[str, str | None]:
    """A label without a BPS code or a row number printed before the name ('1101 Simeulue', '01 Pacitan', '1. Paser'),
    and the code."""
    m = re.match(r"(\d{4}|\d{2})\s+(?=[A-Za-z])", label)
    if m:
        return label[m.end():], m.group(1)
    return re.sub(r"^\d{1,2}\.\s*(?=[A-Za-z])", "", label), None


class _Resolver:
    """Names a row: a province or regency (with its code), or the table's total row."""

    def __init__(self, book: _Book):
        self.book = book
        self.notes: list[str] = []
        if book.kind == "national":
            self.candidates = provinces_of(book.wave)
        else:
            self.candidates = regencies_of(book.province, book.wave)

    def __call__(self, label: str, section: str | None = None) -> tuple[str, str | None] | None:
        if not label:
            return None
        k = _key(label)
        if self.book.kind == "national":
            if k == "INDONESIA":
                return ("national", None)
            c = province_code(label)
            return ("province", c) if c in self.candidates else None
        if k in ("", "JUMLAH", "TOTAL", "PROVINSI"):     # 'PROVINSI', also printed 'PRO VINSI' and 'P ROV I N SI'
            return ("province", self.book.province)
        if k == "INDONESIA":                             # Sulawesi Barat 2024 labels its total row INDONESIA
            return ("province", self.book.province)
        if section == "kota" and not re.match(r"(?i)kota\s", label):
            c = regency_code(f"Kota {label}", self.candidates)
            if c is not None:
                return ("regency", c)
        c = regency_code(label, self.candidates)
        if c is not None:
            return ("regency", c)
        if province_code(label) == self.book.province:
            return ("province", self.book.province)
        return None


def _page_rows(page: _Page, resolve: _Resolver, where: str) -> list[_Row]:
    """The rows of a table page down to its total row, with each printed column's count.

    Names may wrap over lines above or below their figures, or both ('Kota' / 'Palangka' / 'Raya'); a name is the
    shortest run of neighbouring text lines that names a regency not yet listed. Footnote marks printed after a name
    ('Nduga   1') are not figures. A row with fewer figures than columns has blank cells, placed by position (each
    figure in its own nearest column) and read as zero; a row with more zero marks than columns is all zeros."""
    cols = sorted(k for k in page.markers if k > 1)
    n = len(cols)
    centres = [page.markers[c] for c in cols]
    first_left = (page.markers[1] + centres[0]) / 2
    rows: list[_Row] = []
    pending: list[tuple[int, str]] = []          # text-only lines: parts of a wrapped name
    section = None                               # 'kab' or 'kota' under a 'Kabupaten/Regency' or 'Kota/...' line
    lines = list(page.lines)
    used: set[str] = set()

    def res(text: str):
        hit = resolve(text, section)
        if hit and hit[0] == "regency" and hit[1] in used and province_code(text) == resolve.book.province:
            return ("province", resolve.book.province)  # 'Gorontalo': the regency first, then the province total
        return hit

    def following_texts(i: int) -> list[tuple[int, str]]:
        out = []
        for j in range(i + 1, min(i + 5, len(lines))):
            ln = lines[j]
            if not ln.strip():
                continue
            if _FURNITURE.search(ln) or _SECTION.match(ln):
                break
            lb, nums = _split_line(ln)
            if nums or not lb:
                break
            if _ENGLISH.search(lb):
                continue
            out.append((j, _printed_code(lb)[0]))
        return out

    i = page.first_data_line
    while i < len(lines):
        line = lines[i]
        if re.search(r"[\x10-\x1f]", line):    # a row in the shifted font (Bengkulu 2024, 18.4: its total row)
            line = lines[i] = _unshift(line)
        if not line.strip() or _FURNITURE.search(line):
            i += 1
            continue
        sec = _SECTION.match(line)
        if sec:
            section = "kota" if sec.group(1).lower() == "kota" else "kab"
            i += 1
            continue
        _require(not (re.search(r"\(1\)", line) and _MARKER.findall(line)[1:]),
                 f"{where}, line {i + 1}: a second block of columns on the page")
        label, nums = _split_line(line)
        label, printed = _printed_code(label)
        if nums and len(nums) != n and re.fullmatch(r"[1-9]", nums[0][2]) and nums[0][1] < first_left:
            nums = nums[1:]                      # a footnote mark after the name
        if not nums:
            if label and not _ENGLISH.search(label):
                pending.append((i, label))
            i += 1
            continue

        # The row's name: pending text above (part of it may end the row above's name), the label, text below.
        texts = [p[1] for p in pending]
        below = following_texts(i)
        choice = fallback = None
        for k in range(len(below) + 1):
            tail = " ".join(t for _j, t in below[:k])
            for j in range(len(texts) + 1):
                ext = None
                if j:
                    if not rows:
                        continue
                    prev = rows[-1]
                    ext = res(f"{prev.label} {' '.join(texts[:j])}")
                    if ext is None or ext[0] != prev.level or (ext[0] == "regency" and ext[1] in used - {prev.code}):
                        continue
                own_label = " ".join(x for x in (" ".join(texts[j:]), label, tail) if x)
                own = res(own_label)
                if own is None:
                    continue
                cand = (k, j, ext, own_label, own)
                if own[0] == "regency" and own[1] in used:
                    fallback = fallback or cand          # a name printed twice: kept for _reconcile to judge
                    continue
                choice = cand
                break
            if choice:
                break
        choice = choice or fallback
        if choice is None and texts:
            # Rows printed with no figures at all (Bangka Belitung 2024: 'Bangka Selatan'; Kalimantan Barat 2024:
            # the cities on 10.1): the first j pending lines each name a regency of their own, and the rest, with
            # the label and the text below, name this row.
            for k in range(len(below) + 1):
                tail = " ".join(t for _j, t in below[:k])
                for j in range(len(texts), 0, -1):
                    hits = [res(t) for t in texts[:j]]
                    codes = [h[1] for h in hits if h and h[0] == "regency"]
                    if len(codes) != j or len(set(codes)) != j or set(codes) & used:
                        continue
                    own_label = " ".join(x for x in (" ".join(texts[j:]), label, tail) if x)
                    own = res(own_label)
                    if own is None or (own[0] == "regency" and own[1] in used | set(codes)):
                        continue
                    for t, h in zip(texts[:j], hits):
                        rows.append(_Row(label=t, line=i, code=h[1], level=h[0], values={c: 0 for c in cols},
                                         blanks=n))
                        used.add(h[1])
                    texts, choice = texts[j:], (k, 0, None, own_label, own)
                    break
                if choice:
                    break
        _require(choice is not None, f"{where}, line {i + 1}: row name {label!r} is not a known "
                                     f"{'province' if resolve.book.kind == 'national' else 'regency'} "
                                     f"(line {line.strip()!r}; text above {texts}, below {[t for _j, t in below]})")
        k, j, ext, label, hit = choice
        if j:
            prev = rows[-1]
            used.discard(prev.code)
            prev.label, prev.code = f"{prev.label} {' '.join(texts[:j])}", ext[1]
            used.add(prev.code)
        for jj, _t in below[:k]:
            lines[jj] = ""
        pending = []
        level, code = hit
        _require(printed in (None, code, (code or "")[2:]),
                 f"{where}, line {i + 1}: {label!r} is printed with code {printed}, BPS's list gives {code}")

        # The row's figures, one per column.
        row = _Row(label=label, line=i, code=code, level=level,
                   total=level == "national" or (resolve.book.kind == "provincial" and level == "province"))
        options = _groupings(nums, n)
        if not options and len(nums) != n:
            unsplit = _split_line(line, split=False)[1]
            if len(unsplit) != len(nums) and _groupings(unsplit, n):
                nums, options = unsplit, _groupings(unsplit, n)
                row.stray_dashes = 1
        if options:
            if len(options) > 1:     # several readings of space-grouped thousands: the closest to the column numbers
                options.sort(key=lambda g: sum(abs((a + b) / 2 - page.markers[c]) for (a, b, _v), c in zip(g, cols)))
            row.values = {c: v for c, (_a, _b, v) in zip(cols, options[0])}
        elif len(nums) < n:
            placed = _place(nums, centres)
            _require(placed is not None, f"{where}, line {i + 1}: {len(nums)} figures for {n} columns in "
                                         f"{line.strip()!r}, and their positions do not place them")
            row.values = {c: 0 for c in cols}
            for (_x0, _x1, w), ci in zip(nums, placed):
                row.values[cols[ci]] = _value(w)
            row.blanks = n - len(nums)
        else:
            _require(all(_value(w) == 0 for _x0, _x1, w in nums),
                     f"{where}, line {i + 1}: {len(nums)} figures for {n} columns in {line.strip()!r}")
            row.values = {c: 0 for c in cols}
            row.stray_zeros = len(nums) - n
        rows.append(row)
        if level == "regency":
            used.add(code)
        if row.total:
            break
        i += 1
    _require(rows and rows[-1].total, f"{where}: no total row found")
    return rows


def _reconcile(rows: list[_Row], reference: list[str] | None, expected: list[str]) -> list[dict]:
    """A name printed twice in place of another (Papua 2021, 3.1: 'Keerom' twice and no Sarmi). Repaired only when
    the page lists as many rows as the province has regencies, every row whose name differs from the book's own row
    order (`reference`, read from its other tables) carries a name printed twice, and the regencies missing are
    exactly the ones that order puts in those places. Returns the repairs made."""
    body = [r for r in rows if not r.total]
    codes = [r.code for r in body]
    if sorted(codes) == sorted(expected) and len(set(codes)) == len(codes):
        return []
    if reference is None or len(codes) != len(reference) or sorted(reference) != sorted(expected):
        return []
    diff = [i for i, (c, r) in enumerate(zip(codes, reference)) if c != r]
    missing = sorted(set(expected) - set(codes))
    if not diff or any(codes.count(codes[i]) < 2 for i in diff) or sorted(reference[i] for i in diff) != missing:
        return []
    fixes = []
    for i in diff:
        city = int(reference[i][2:]) >= 71
        fixes.append({"printed": body[i].label, "read_as": ("Kota " if city else "") + REGENCIES[reference[i]],
                      "code": reference[i], "row": i + 1})
        body[i].code = reference[i]
    return fixes


@functools.lru_cache(maxsize=None)
def _book(path: str, wave: int) -> _Book:
    """Whether a book is national or provincial, and which province, from the first table of this case found in it
    (the units table, else the others); and that it is the wave's book with a text layer."""
    name = Path(path).name
    pages = _pages_of(path)
    texty = sum(1 for t in pages if len(re.sub(r"\s", "", t)) > 200)
    _require(texty >= 10, f"{name}: {len(pages) - texty} of {len(pages)} pages carry no text: the book is printed as "
                          "images, which this reader does not read (no OCR)")
    title = None
    for t in pages[:6]:
        m = re.search(r"(STATISTIK POTENSI (?:DESA|KELURAHAN)[A-Z .]*?\b(?:19|20)\d\d)", _flat(t).upper())
        if m:
            title = m.group(1)
            break
    # The wave: the year most running heads print ('Statistik Potensi Desa Provinsi X 2024'); a stray template
    # footer ('... Provinsi Xxxx Xxxx 2018', Banten 2021) does not outvote them.
    years = Counter(re.findall(r"(?:STATISTIK POTENSI (?:DESA|KELURAHAN)|POTENTIAL STATISTICS)[A-Z .]{0,60}?\b"
                               r"(20\d\d)\b", "\n".join(_flat(t).upper() for t in pages)))
    if years:
        _require(int(years.most_common(1)[0][0]) == wave,
                 f"{name}: the running heads name {years.most_common(1)[0][0]}, not {wave}")
    else:
        _require(any(re.search(rf"\b{wave}\b", _flat(t)) for t in pages[:6]),
                 f"{name}: the year {wave} is not on the book's first pages")
    page, label_head, last = None, "", None
    for key in ["units", *[k for k in SPECS[wave] if k not in ("units", "units_nagari")]]:
        try:
            page = _table_pages(path, SPECS[wave][key])[0]
            label_head = _headings(path, page).get(1, "").upper()
            break
        except CheckFailed as e:
            page, last = None, e
    _require(page is not None, f"{name}: none of this case's tables is found ({last})")
    if re.search(r"PROVIN", label_head):
        return _Book(path, wave, "national", None, title)
    _require(not re.search(r"KECAMATAN|SUB-?DISTRICT", label_head),
             f"{name}: a regency book (one row per kecamatan); this module reads the national and provincial books "
             "only")
    _require(re.search(r"KABUPATEN|REGENCY", label_head) is not None,
             f"{name}: the name column of PDF page {page.index + 1} is headed {label_head!r}")
    labels = []
    for line in page.lines[page.first_data_line:]:
        if _FURNITURE.search(line) or _SECTION.match(line):
            continue
        label = _printed_code(_split_line(line)[0])[0]
        if label and not _ENGLISH.search(label):
            labels.append(label)
    scores = {}
    for p in provinces_of(wave):
        cands = regencies_of(p, wave)
        scores[p] = sum(1 for lb in labels if regency_code(lb, cands) is not None)
    best = max(scores, key=scores.get)     # every row of each table is checked against this province's list later
    _require(scores[best] >= len(regencies_of(best, wave)) / 2 and sorted(scores.values())[-2] < scores[best],
             f"{name}: cannot tell the province from the regency names {labels}")
    if title:
        named = province_code(re.sub(r".*PROVINSI\s+|\s*\d{4}$", "", title)) if "PROVINSI" in title else None
        _require(named in (None, best), f"{name}: the title names {named}, the regencies are {best}'s")
    return _Book(path, wave, "provincial", best, title)


@functools.lru_cache(maxsize=None)
def _reference_order(path: str, wave: int) -> tuple | None:
    """The book's own order of its regencies: the first of its tables whose first page names every regency once."""
    book = _book(path, wave)
    if book.kind != "provincial":
        return None
    expected = sorted(regencies_of(book.province, wave))
    for key in ["units", *[k for k in SPECS[wave] if k not in ("units", "units_nagari")]]:
        try:
            _spec, pages, _h, _n = _layout(path, wave, key, book)
            rows = _page_rows(pages[0], _Resolver(book), "reference")
        except CheckFailed:
            continue
        codes = [r.code for r in rows if not r.total]
        if sorted(codes) == expected and len(set(codes)) == len(codes):
            return tuple(codes)
    return None


# --------------------------------------------------------------------------------------------------
# One table
# --------------------------------------------------------------------------------------------------

def _layout(path: str, wave: int, key: str, book: _Book) -> tuple[Spec, list[_Page], dict, list[str]]:
    """The table's layout: the national one, else the first alternative whose printed column numbers are exactly its
    own and whose every heading fits its item. Returns the layout, the pages, each column's heading and the notes
    on misprinted headings accepted for this book (MISPRINTS)."""
    errors = []
    for spec in [SPECS[wave][key], *ALTERNATIVES.get((wave, key), [])]:
        try:
            pages = _table_pages(path, spec)
            found = sorted(k for p in pages for k in p.markers if k > 1)
            _require(found == sorted(spec.columns), f"{spec.key}: printed columns {found}, expected "
                                                    f"{sorted(spec.columns)}")
            headers: dict[int, str] = {}
            for p in pages:
                h = _headings(path, p)
                headers.update({k: h[k] for k in p.markers if k > 1})
            known = MISPRINTS.get((wave, book.province or "ID", key), {})
            notes = []
            for k, (item, pattern) in spec.columns.items():
                if _matches(pattern, headers[k]):
                    continue
                _require(known.get("headings", {}).get(k) == headers[k],
                         f"{spec.key}: column ({k}) is read as {item!r}, but its heading is {headers[k]!r}")
                notes.append(f"column ({k}) read as {item} though headed {headers[k]!r}: {known['why']}")
            for cols, pattern in spec.spans:
                over = " ".join(headers[k] for k in cols)
                _require(_matches(pattern, over), f"{spec.key}: columns {cols} should sit under a heading matching "
                                                  f"{pattern!r}; they read {over!r}")
            return spec, pages, headers, notes
        except CheckFailed as e:
            if str(e) not in errors:
                errors.append(str(e))
    raise CheckFailed(errors[0] + (f" (other layouts tried: {'; '.join(errors[1:])})" if len(errors) > 1 else ""))


def _read(pdf_path, wave: int, key: str, strict: bool = True) -> tuple[list[_Row], dict]:
    """Rows (one per province or regency, then the total row) with every printed column, and the checks."""
    _require(wave in SPECS, f"no layout for wave {wave}; known: {sorted(SPECS)}")
    _require(key in SPECS[wave], f"wave {wave} has no table {key!r}; it has {sorted(SPECS[wave])}")
    path = str(Path(pdf_path).resolve())
    _pages(pdf_path)
    name = Path(path).name
    book = _book(path, wave)
    try:
        spec, pages, headers, notes = _layout(path, wave, key, book)
    except CheckFailed as e:
        raise CheckFailed(f"{name} {e}") from None
    resolve = _Resolver(book)
    expected = provinces_of(wave) if book.kind == "national" else regencies_of(book.province, wave)

    # Rows: the same names, in the same order, on every page of the table.
    merged: list[_Row] | None = None
    repairs = []
    for p in pages:
        rows = _page_rows(p, resolve, f"{name} {spec.key}, PDF page {p.index + 1}")
        if book.kind == "provincial":
            for fix in _reconcile(rows, _reference_order(path, wave), expected):
                repairs.append({**fix, "pdf_page": p.index + 1})
        if merged is None:
            merged = rows
            continue
        _require([(r.level, r.code) for r in rows] == [(r.level, r.code) for r in merged],
                 f"{name} {spec.key}: PDF page {p.index + 1} lists other rows than PDF page {pages[0].index + 1}")
        for a, b in zip(merged, rows):
            a.values.update(b.values)
            a.blanks += b.blanks
            a.stray_zeros += b.stray_zeros
            a.stray_dashes += b.stray_dashes
    known = MISPRINTS.get((wave, book.province or "ID", key), {})
    for r in merged:
        if r.label in known.get("rows", {}):
            notes.append(f"row printed as {r.label!r} read as {REGENCIES[known['rows'][r.label]]} "
                         f"({known['rows'][r.label]}): {known['why']}")
            r.code = known["rows"][r.label]
    body = [r for r in merged if not r.total]
    total = merged[-1]
    for (code, k), (printed, read_as) in known.get("cells", {}).items():
        row = total if code == "total" else next((r for r in body if r.code == code), None)
        _require(row is not None and row.values.get(k) == printed,
                 f"{name} {spec.key}: MISPRINTS expects {printed} in row {code}, column ({k}); the book prints "
                 f"{row.values.get(k) if row else None}")
        row.values[k] = read_as
        notes.append(f"row {row.label!r}, column ({k}): printed {printed}, read as {read_as}: {known['why']}")

    # Every province (national book) or every regency of the province (provincial book), once.
    got = [r.code for r in body]
    _require(sorted(got) == sorted(expected) and len(set(got)) == len(got),
             f"{name} {spec.key}: rows {sorted(set(got) ^ set(expected))} missing or unexpected, or "
             f"{sorted({c for c in got if got.count(c) > 1})} listed twice; {len(got)} rows for {len(expected)}")

    mismatches: list[str] = []

    def fail(msg: str) -> None:
        if strict:
            raise CheckFailed(f"{name} {spec.key}: {msg}")
        mismatches.append(msg)

    # Columns add up to the printed row total; groups of columns add up to the same number.
    if spec.total is not None:
        parts = [k for k in spec.columns if k != spec.total]
        for r in merged:
            s = sum(r.values[k] for k in parts)
            if s != r.values[spec.total]:
                fail(f"row {r.label!r}: columns sum to {s}, the printed total is {r.values[spec.total]}")
    for group in spec.groups:
        for r in merged:
            sums = [sum(r.values[k] for k in g) for g in group]
            if len(set(sums)) != 1:
                fail(f"row {r.label!r}: column groups {group} sum to {sums}, which should be equal")
    # Rows add up to the printed total row, in every column.
    vertical = {}
    for k, (item, _pattern) in spec.columns.items():
        s = sum(r.values[k] for r in body)
        vertical[item] = [s, total.values[k]]
        if s != total.values[k]:
            fail(f"column ({k}) {item}: {'regencies' if book.kind == 'provincial' else 'provinces'} sum to {s}, "
                 f"the printed {total.label!r} row says {total.values[k]}")

    checks = {
        "book": name, "book_title": book.title, "wave": wave, "kind": book.kind, "province": book.province,
        "table": spec.number, "printed_number": pages[0].number, "layout": spec.layout,
        "title": _printed_title(pages[0].head), "pdf_pages": [p.index + 1 for p in pages],
        "printed_pages": [p.printed_page for p in pages],
        "columns": {item: {"column": k, "heading": headers[k]} for k, (item, _p) in spec.columns.items()},
        "rows": len(body), "total_row": total.label,
        "row_totals_checked": spec.total is not None, "groups_checked": [list(map(list, g)) for g in spec.groups],
        "vertical": vertical, "mismatches": mismatches,
    }
    if pages[0].number != spec.number:
        checks["renumbered"] = f"printed as {pages[0].number}; the plan's number {spec.number} is kept"
    if any(p.offset for p in pages):
        checks["columns_numbered_per_page"] = True
    if _also_printed(path, spec):
        checks["also_printed_on_pdf_pages"] = _also_printed(path, spec)
    if repairs:
        checks["names_repaired"] = repairs
    if notes:
        checks["misprints"] = notes
    blanks = sum(r.blanks for r in merged)
    if blanks:
        checks["blank_cells_read_as_zero"] = blanks
    stray = sum(r.stray_zeros for r in merged)
    if stray:
        checks["extra_zero_marks"] = stray
    glued = [r.label for r in merged if r.stray_dashes]
    if glued:
        checks["stray_dash_glued_to_figure"] = glued
    if total.level == "province" and _key(total.label) == "INDONESIA":
        checks["total_row_labelled_indonesia"] = True
    return merged, checks


def _counts_frame(rows: list[_Row], spec: Spec, wave: int) -> pd.DataFrame:
    out = []
    for r in rows:
        if r.level == "national":
            continue
        for k, (item, _p) in spec.columns.items():
            if k == spec.total:
                continue
            out.append({"wave": wave, "level": r.level, "code": r.code, "name": r.label, "table": spec.number,
                        "item": item, "count": int(r.values[k])})
    return pd.DataFrame(out, columns=["wave", "level", "code", "name", "table", "item", "count"])


def _spec_of(checks: dict, wave: int, key: str) -> Spec:
    """The layout a table was read with (named in its checks)."""
    for spec in [SPECS[wave][key], *ALTERNATIVES.get((wave, key), [])]:
        if spec.layout == checks.get("layout", "national"):
            return spec
    raise KeyError(checks.get("layout"))


def read_table(pdf_path, wave: int, key: str, strict: bool = True) -> tuple[pd.DataFrame, dict]:
    """One table of a Podes book as tidy counts (wave, level, code, name, table, item, count), and its checks.

    `key` is the table's role in this case (config.PODES_TABLES): income, electricity, street_lighting (2025),
    river, courses, credit, finance, crime, renewables (2025). level is 'province' for the national book's rows
    and a provincial book's total row, 'regency' for a provincial book's other rows; the INDONESIA row is in
    checks['national_total'] only. Printed row totals ('Jumlah') are left out of the items. checks['layout'] names
    the layout read (an item a book's own layout does not print is absent).
    """
    _require(key not in ("units", "units_nagari"), "use units() for the units table")
    rows, checks = _read(pdf_path, wave, key, strict)
    spec = _spec_of(checks, wave, key)
    if checks["kind"] == "national":
        checks["national_total"] = {item: rows[-1].values[k] for k, (item, _p) in spec.columns.items()}
    return _counts_frame(rows, spec, wave), checks


def units(pdf_path, wave: int, strict: bool = True) -> tuple[pd.DataFrame, dict]:
    """Table 1.2: desa, kelurahan, transmigration units (UPT/SPT) and all units, per row.

    Returns columns wave, level, code, name, desa, kelurahan, upt_spt, total (total = all units, UPT/SPT included).
    Checks: the kinds add up to the printed total in every row; rows add up to the printed total row. Books that
    print West Sumatra's nagari in a column of their own (before or after UPT/SPT) have them added to desa; a book
    that prints no UPT/SPT column (Jawa Tengah 2021) has upt_spt 0, its desa and kelurahan adding up to the total.
    """
    rows, checks = _read(pdf_path, wave, "units", strict)
    col = {item: v["column"] for item, v in checks["columns"].items()}
    nagari = col.get("nagari")
    if nagari:
        checks["nagari_counted_as_desa"] = sum(r.values[nagari] for r in rows if r.level == "regency")
    if "upt_spt" not in col:
        checks["upt_spt_not_printed"] = True

    def desa(r):
        return r.values[col["desa"]] + (r.values[nagari] if nagari else 0)

    def upt(r):
        return r.values[col["upt_spt"]] if "upt_spt" in col else 0
    out = [{"wave": wave, "level": r.level, "code": r.code, "name": r.label, "desa": desa(r),
            "kelurahan": r.values[col["kelurahan"]], "upt_spt": upt(r), "total": r.values[col["total"]]}
           for r in rows if r.level != "national"]
    if rows[-1].level == "national":
        checks["national_total"] = {"desa": desa(rows[-1]), "kelurahan": rows[-1].values[col["kelurahan"]],
                                    "upt_spt": upt(rows[-1]), "total": rows[-1].values[col["total"]]}
    return pd.DataFrame(out, columns=["wave", "level", "code", "name", "desa", "kelurahan", "upt_spt", "total"]), checks


# Named readers, one per table role.

def income(pdf_path, wave: int, strict: bool = True):
    """Villages by the main income source of most residents: 2.1 (2021, 2024; KBLI sections), 1.5 (2025:
    agriculture, manufacturing, services). Checks the sectors against the printed row total."""
    return read_table(pdf_path, wave, "income", strict)


def electricity(pdf_path, wave: int, strict: bool = True):
    """Villages with families using PLN power, non-PLN power, and families not using electricity; in 2021 and 2024
    (3.1) also the main street lighting (government electric, other electric, non-electric). 2025: 2.1."""
    return read_table(pdf_path, wave, "electricity", strict)


def street_lighting(pdf_path, wave: int, strict: bool = True):
    """2025 only (2.2): villages by main street lighting, with 'none' and a printed total."""
    return read_table(pdf_path, wave, "street_lighting", strict)


def river(pdf_path, wave: int, strict: bool = True):
    """3.8 (2021, 2024): villages crossed by a river, by use; river_power is 'Pembangkit Listrik'."""
    return read_table(pdf_path, wave, "river", strict)


def courses(pdf_path, wave: int, strict: bool = True):
    """4.1 (2021) / 4.2 (2024): villages with each kind of skills course, and with none."""
    return read_table(pdf_path, wave, "courses", strict)


def credit(pdf_path, wave: int, strict: bool = True):
    """9.2 (2021) / 9.5 (2024) / 5.5 (2025): villages where residents received KUR, KKP-E, KUK, KUBE credit."""
    return read_table(pdf_path, wave, "credit", strict)


def finance(pdf_path, wave: int, strict: bool = True):
    """10.1 (2021, 2024): desa by village information system and village financial system (updated / not updated /
    none; the two systems' columns must add up to the same number of villages). 6.2 (2025): financial system."""
    return read_table(pdf_path, wave, "finance", strict)


def crime(pdf_path, wave: int, strict: bool = True):
    """18.4 (2021, 2024): villages with each kind of crime in the past year; corruption_yes is 'Korupsi'."""
    return read_table(pdf_path, wave, "crime", strict)


def renewables(pdf_path, wave: int, strict: bool = True):
    """2.8 (2025 only): villages with climate adaptation and mitigation activities, as Ada / Tidak Ada pairs;
    renewables_yes is 'Pemanfaatan Energi Baru Terbarukan', Ada. Each pair must add up to the same number."""
    return read_table(pdf_path, wave, "renewables", strict)


# --------------------------------------------------------------------------------------------------
# A whole book
# --------------------------------------------------------------------------------------------------

def read_book(pdf_path, wave: int, strict: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Every table this case uses from one book: counts, units, and checks by table.

    With strict=False a table that cannot be read, or whose sums disagree, does not stop the others: an unreadable
    table (the units table included) is left out and its error recorded in checks[key]['error']; a sum that
    disagrees is kept and listed in checks[key]['mismatches']. A book that cannot be read at all (printed as images;
    not this wave's book) raises CheckFailed either way.

    Checks across tables:
    - the income table's printed row total equals the units table's total, row by row (2021, 2024). In 2025 the
      income total counts only enumerated units, and the difference is recorded;
    - the financial-system base equals desa + UPT/SPT (2021, 2024);
    - no count exceeds its row's number of units;
    - 2025: street lighting's printed total, and each climate-activity pair, equal the income table's total.
    """
    _book(str(Path(pdf_path).resolve()), wave)          # a book that cannot be read at all raises here
    frames, checks = [], {}
    try:
        u, checks["units"] = units(pdf_path, wave, strict)
    except CheckFailed as e:
        if strict:
            raise
        u = pd.DataFrame(columns=["wave", "level", "code", "name", "desa", "kelurahan", "upt_spt", "total"])
        checks["units"] = {"error": str(e)}
    unit_total = {(r.level, r.code): r.total for r in u.itertuples()}
    row_totals = {}
    for key in SPECS[wave]:
        if key in ("units", "units_nagari"):
            continue
        try:
            rows, c = _read(pdf_path, wave, key, strict)
        except CheckFailed as e:
            if strict:
                raise
            checks[key] = {"error": str(e)}
            continue
        spec = _spec_of(c, wave, key)
        if c["kind"] == "national":
            c["national_total"] = {item: rows[-1].values[k] for k, (item, _p) in spec.columns.items()}
        df = _counts_frame(rows, spec, wave)
        checks[key] = c
        frames.append(df)
        if spec.total is not None:
            row_totals[key] = {(r.level, r.code): r.values[spec.total] for r in rows if r.level != "national"}
        if unit_total:
            over = df.assign(units=[unit_total.get((lv, cd), 10 ** 9) for lv, cd in zip(df["level"], df["code"])])
            over = over[over["count"] > over["units"]]
            if len(over):
                msg = f"{key}: counts above the row's number of units: {over.head(5).to_dict('records')}"
                _require(not strict, msg)
                c["mismatches"].append(msg)
    cross = {}
    if "income" in row_totals and unit_total:
        diff = {k: unit_total[k] - v for k, v in row_totals["income"].items() if k in unit_total and unit_total[k] != v}
        cross["income_total_vs_units"] = {"rows": len(row_totals["income"]), "differences": diff}
        if wave != 2025 and diff:
            msg = f"income totals differ from the units table in rows {diff}"
            _require(not strict, msg)
            checks["income"]["mismatches"].append(msg)
        if wave == 2025:
            _require(all(v >= 0 for v in diff.values()) or not strict, f"2025 income totals exceed units in {diff}")
    if wave == 2025 and "income" in row_totals:
        if "street_lighting" in row_totals:
            d = {k: v for k, v in row_totals["street_lighting"].items() if v != row_totals["income"].get(k)}
            cross["street_lighting_total_vs_income_total"] = d
            if d:
                _require(not strict, f"street-lighting totals differ from income totals in {d}")
                checks["street_lighting"]["mismatches"].append(f"totals differ from income totals in {d}")
        if "renewables" in checks and "error" not in checks["renewables"]:
            r = pd.concat(frames)
            r = r[r["table"] == SPECS[wave]["renewables"].number]
            pair = r[r["item"].isin(["renewables_yes", "renewables_no"])].groupby(["level", "code"])["count"].sum()
            d = {k: int(v) for k, v in pair.items() if v != row_totals["income"].get(k)}
            cross["renewables_pair_vs_income_total"] = d
            if d:
                _require(not strict, f"renewables yes + no differ from income totals in {d}")
                checks["renewables"]["mismatches"].append(f"yes + no differ from income totals in {d}")
    if "finance" in checks and "error" not in checks["finance"] and unit_total:
        # The financial-system columns count desa and transmigration units (UPT/SPT) together: in 2021 and 2024 they
        # add up to desa + upt_spt in every row; in 2025 to that less the units not enumerated. One book (Kepulauan
        # Bangka Belitung 2025) counts its kelurahan as 'none', its columns adding up to all units in every row.
        f = pd.concat(frames)
        f = f[(f["table"] == SPECS[wave]["finance"].number) & f["item"].str.startswith("siskeudes")]
        if set(f["item"]) >= {"siskeudes_updated", "siskeudes_not_updated", "siskeudes_none"}:
            base = f.groupby(["level", "code"])["count"].sum()
            du = {(r.level, r.code): r.desa + r.upt_spt for r in u.itertuples()}
            d = {k: int(du[k] - v) for k, v in base.items() if k in du and du[k] != v}
            every = {k: int(unit_total[k] - v) for k, v in base.items() if k in unit_total and unit_total[k] != v}
            if d and not every:
                cross["finance_base"] = "all units: the book counts kelurahan as having no financial system"
            else:
                cross["finance_vs_desa_plus_upt"] = {"rows": len(base), "differences": d}
                if d and (wave != 2025 or any(v < 0 for v in d.values())):
                    msg = f"financial-system columns differ from desa + UPT/SPT in rows {d}"
                    _require(not strict, msg)
                    checks["finance"]["mismatches"].append(msg)
        else:
            cross["finance_base"] = "not checked: the book prints no 'none' column"
    checks["cross"] = cross
    counts = pd.concat(frames, ignore_index=True) if frames else _counts_frame([], SPECS[wave]["credit"], wave)
    return counts, u, checks


# --------------------------------------------------------------------------------------------------
# Every book of a corpus
# --------------------------------------------------------------------------------------------------

_NOTED = ("names_repaired", "misprints", "blank_cells_read_as_zero", "stray_dash_glued_to_figure",
          "columns_numbered_per_page", "also_printed_on_pdf_pages", "total_row_labelled_indonesia", "extra_zero_marks")


def _corpus_book(job: tuple[str, int]) -> dict:
    """One book of a corpus, read with strict=False: tables read, their regency rows, failures, province totals."""
    path, wave = job
    out = {"book": Path(path).name, "wave": wave, "tables": {}, "failures": []}
    try:
        counts, u, checks = read_book(path, wave, strict=False)
    except CheckFailed as e:
        out["book_error"] = str(e)
        return out
    except Exception as e:                       # a reader bug: reported, never hidden
        out["book_error"] = f"{type(e).__name__}: {e}"
        return out
    out["kind"], out["province"] = checks["units"].get("kind"), checks["units"].get("province")
    for key, c in checks.items():
        if key == "cross":
            continue
        if "error" in c:
            out["failures"].append((key, c["error"]))
            continue
        if out["kind"] is None:
            out["kind"], out["province"] = c.get("kind"), c.get("province")
        for m in c.get("mismatches", []):
            out["failures"].append((key, m))
        if key == "units":
            reg = int((u["level"] == "regency").sum())
        else:
            t = SPECS[wave][key].number
            reg = int(counts.loc[(counts["table"] == t) & (counts["level"] == "regency"), "code"].nunique())
        out["tables"][key] = {"regency_rows": reg, "layout": c.get("layout"),
                              **{k: c[k] for k in _NOTED if k in c}}
    prov = counts[counts["level"] == "province"]
    out["province_rows"] = {f"{t}|{i}": int(v) for t, i, v in zip(prov["table"], prov["item"], prov["count"])}
    if checks["units"].get("national_total") is None and len(u):
        out["province_units"] = u[u["level"] == "province"][["desa", "kelurahan", "upt_spt", "total"]].iloc[0].to_dict()
    if out["kind"] == "national":
        out["national_rows"] = {f"{c}|{t}|{i}": int(v) for c, t, i, v in
                                zip(prov["code"], prov["table"], prov["item"], prov["count"])}
    return out


def corpus(folder, workers: int = 4) -> dict:
    """Read every book in folder/<wave>/<code>_<pub id>.pdf ('ID_' is the national book) and print, per wave, the
    books read, the regency rows per table, every failure, and how many province total rows differ from the
    national book's row for the province. Returns the per-book results."""
    from concurrent.futures import ProcessPoolExecutor

    folder = Path(folder)
    jobs = [(str(p), int(w.name)) for w in sorted(folder.iterdir()) if w.is_dir() and w.name.isdigit()
            for p in sorted(w.glob("*.pdf"))]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_corpus_book, jobs))
    for wave in sorted({w for _p, w in jobs}):
        res = [r for r in results if r["wave"] == wave]
        keys = [k for k in SPECS[wave] if k != "units_nagari"]
        whole = [r for r in res if "book_error" not in r and not r["failures"] and set(r["tables"]) == set(keys)]
        none = [r for r in res if "book_error" in r]
        print(f"\n=== {wave}: {len(res)} books; {len(whole)} read in full, {len(res) - len(whole) - len(none)} in "
              f"part, {len(none)} not at all")
        provincial = [r for r in res if r.get("kind") == "provincial"]
        expected = sum(len(regencies_of(r["province"], wave)) for r in provincial)
        print(f"  regency rows per table (of {expected} regencies in the {len(provincial)} provincial books "
              f"identified):")
        for key in keys:
            ok = [r for r in provincial if key in r["tables"]]
            rows = sum(r["tables"][key]["regency_rows"] for r in ok)
            layouts = Counter(r["tables"][key]["layout"] for r in ok)
            other = {k: v for k, v in layouts.items() if k != "national"}
            print(f"    {key:<16} {len(ok):>2} books, {rows:>4} regency rows"
                  + (f"   other layouts: {other}" if other else ""))
        nat = next((r for r in res if r.get("kind") == "national"), None)
        if nat:
            gaps = []
            for r in provincial:
                for k, v in r.get("province_rows", {}).items():
                    t, i = k.split("|")
                    nv = nat["national_rows"].get(f"{r['province']}|{t}|{i}")
                    if nv is not None and nv != v:
                        gaps.append(f"{r['book']} {t} {i}: {v} vs national {nv}")
            print(f"  province total rows against the national book: {len(gaps)} counts differ"
                  + ("".join(f"\n    {g}" for g in gaps[:20])))
        notes = [(r["book"], k, n) for r in res for k, t in r.get("tables", {}).items()
                 for n in ("names_repaired", "misprints") if n in t]
        for book, key, n in notes:
            print(f"  note: {book} {key}: {n}")
        for r in res:
            if "book_error" in r:
                print(f"  NOT READ {r['book']}: {r['book_error'][:300]}")
            for key, msg in r["failures"]:
                print(f"  FAILED  {r['book']} {key}: {msg[:300]}")
    return {"books": results}


# --------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    import pprint
    import sys

    if len(sys.argv) > 2 and sys.argv[1] == "--corpus":
        corpus(sys.argv[2])
        sys.exit(0)


    pd.set_option("display.width", 160)
    PUB = (Path(__file__).resolve().parents[3] / "docs" / "energy-readiness" / "research" / "sources" / "bps"
           / "publications")
    BOOKS = [   # (file, wave); every Podes book on disk is read
        ("statistik-potensi-desa-indonesia-2021.pdf", 2021),
        ("statistik-potensi-desa-indonesia-2024.pdf", 2024),
        ("statistik-potensi-desa-indonesia-2025.pdf", 2025),
        ("statistik-potensi-desa-aceh-2021.pdf", 2021),
        ("statistik-potensi-desa-ntt-2024.pdf", 2024),
        ("statistik-potensi-desa-papua-tengah-2024.pdf", 2024),
        ("statistik-potensi-desa-jatim-2024.pdf", 2024),
        ("statistik-potensi-desa-jateng-2025.pdf", 2025),
    ]
    UNREADABLE = [("statistik-potensi-kelurahan-dki-2024.pdf", 2024),   # tables printed as images
                  ("statistik-potensi-desa-kab-barru-2021.pdf", 2021)]  # a regency book: rows are kecamatan
    known = {f for f, _w in BOOKS + UNREADABLE}
    for extra in sorted(PUB.glob("statistik-potensi-*.pdf")):
        m = re.search(r"(20\d\d)\.pdf$", extra.name)
        if extra.name not in known and m and not re.search(r"-(kab|kota)-", extra.name):
            BOOKS.append((extra.name, int(m.group(1))))

    results = {}
    for fname, wave in BOOKS:
        counts, u, checks = read_book(PUB / fname, wave)
        results[fname] = (counts, u, checks)
        c0 = checks["units"]
        where = "national" if c0["kind"] == "national" else PROVINCES[c0["province"]]
        print(f"\n=== {fname} ({wave}, {where}): {len(counts)} counts, {len(u)} unit rows")
        for key, c in checks.items():
            if key == "cross":
                print(f"  cross-table: {c}")
                continue
            print(f"  {c['table']:>4} {key:<15} PDF pp. {c['pdf_pages']} (printed {c['printed_pages']}), "
                  f"{c['rows']} rows + {c['total_row']!r}: {c['title'][:90]}")

    def value(fname, item, code=None, level=None):
        counts = results[fname][0]
        s = counts[counts["item"] == item]
        if code is not None:
            s = s[s["code"] == code]
        if level is not None:
            s = s[s["level"] == level]
        return int(s["count"].sum())

    def national(fname, key, item):
        return results[fname][2][key]["national_total"][item]

    N21, N24, N25 = (f"statistik-potensi-desa-indonesia-{y}.pdf" for y in (2021, 2024, 2025))
    # Figures the brief quotes, as printed totals and as sums of the rows read.
    assert national(N21, "credit", "kkpe_yes") == value(N21, "kkpe_yes") == 1862
    assert national(N24, "credit", "kkpe_yes") == value(N24, "kkpe_yes") == 1643
    assert national(N25, "credit", "kkpe_yes") == value(N25, "kkpe_yes") == 1475
    assert national(N21, "crime", "corruption_yes") == value(N21, "corruption_yes") == 369
    assert national(N24, "crime", "corruption_yes") == value(N24, "corruption_yes") == 222
    assert value(N24, "corruption_yes", code="11") == 4 and value(N24, "corruption_yes", code="96") == 51
    PT = "statistik-potensi-desa-papua-tengah-2024.pdf"
    assert value(PT, "corruption_yes", level="province") == value(PT, "corruption_yes", level="regency") == 51
    assert (value(N24, "course_language"), value(N24, "course_computer"), value(N24, "course_electronics")) == \
        (4139, 4235, 1193)
    assert national(N24, "finance", "siskeudes_updated") == value(N24, "siskeudes_updated") == 66324
    assert national(N25, "renewables", "renewables_yes") == value(N25, "renewables_yes") == 9007
    NTT = "statistik-potensi-desa-ntt-2024.pdf"
    st = {i: value(NTT, i, code="5302") for i in ("families_pln", "families_non_pln", "families_not_using_electricity")}
    assert st == {"families_pln": 131, "families_non_pln": 181, "families_not_using_electricity": 68}, st
    # Research-note figures: Kebumen 2025 renewables; national units 2024; Papua Tengah 2025 electricity (API var 950).
    JT = "statistik-potensi-desa-jateng-2025.pdf"
    assert (value(JT, "renewables_yes", code="3305"), value(JT, "renewables_no", code="3305")) == (185, 275)
    assert results[N24][2]["units"]["national_total"] == {"desa": 75753, "kelurahan": 8486, "upt_spt": 37,
                                                          "total": 84276}
    assert (value(N25, "families_pln", code="96"), value(N25, "families_non_pln", code="96"),
            value(N25, "families_not_using_electricity", code="96")) == (258, 854, 788)
    # A provincial book's province total equals that province's row in the national book of the same wave.
    for fname, wave in BOOKS:
        counts, u, checks = results[fname]
        if checks["units"]["kind"] != "provincial":
            continue
        nat = results[{2021: N21, 2024: N24, 2025: N25}[wave]][0]
        p = checks["units"]["province"]
        a = counts[counts["level"] == "province"].set_index(["table", "item"])["count"]
        b = nat[nat["code"] == p].set_index(["table", "item"])["count"]
        diff = (a - b.reindex(a.index)).abs()
        print(f"\n{fname}: province total row against the national book's {PROVINCES[p]} row: "
              f"{int((diff == 0).sum())} of {len(diff)} counts equal")
        assert diff.max() == 0, diff[diff > 0]
        ua = u[u["level"] == "province"].iloc[0]
        ub = results[{2021: N21, 2024: N24, 2025: N25}[wave]][1].set_index("code").loc[p]
        assert all(ua[k] == ub[k] for k in ("desa", "kelurahan", "upt_spt", "total")), (ua, ub)
    for fname, wave in UNREADABLE:
        if (PUB / fname).exists():
            try:
                read_book(PUB / fname, wave)
                raise AssertionError(f"{fname} was expected to be unreadable")
            except CheckFailed as e:
                print(f"\n{fname}: not readable, as expected: {str(e)[:220]}")
    # Names wrapped over lines (none of the books above has one; North Sulawesi's will), a regency named like its
    # province (Gorontalo), and thousands grouped by spaces (national 2021).
    lines = ["", "(1)  (2)  (3)", "Bolaang Mongondow     10  2", "Kepulauan Siau Tagulandang   30  4", "Biaro",
             "Bolaang Mongondow     40  5", "Selatan", "Kepulauan", "Talaud    50  6", "Bolaang Mongondow",
             "Timur   55  1", "    56  2", "Bolaang Mongondow Utara", "Sulawesi Utara   191  18"]
    page = _Page(index=0, head="", number=None, continued=False, markers={1: 2, 2: 25, 3: 29}, first_data_line=2,
                 lines=lines)
    got = [(r.code, r.label) for r in _page_rows(page, _Resolver(_Book("", 2024, "provincial", "71", None)), "test")]
    assert got == [("7101", "Bolaang Mongondow"), ("7108", "Kepulauan Siau Tagulandang Biaro"),
                   ("7110", "Bolaang Mongondow Selatan"), ("7104", "Kepulauan Talaud"),
                   ("7111", "Bolaang Mongondow Timur"), ("7107", "Bolaang Mongondow Utara"),
                   ("71", "Sulawesi Utara")], got
    page = _Page(index=0, head="", number=None, continued=False, markers={1: 2, 2: 20}, first_data_line=2,
                 lines=["", "(1)  (2)", "Gorontalo    2", "Kota Gorontalo   3", "Gorontalo   5"])
    got = [(r.code, r.level) for r in _page_rows(page, _Resolver(_Book("", 2024, "provincial", "75", None)), "test")]
    assert got == [("7502", "regency"), ("7571", "regency"), ("75", "province")], got
    assert [g[2] for g in _groupings(_words("6 511            0     3      6 514"), 4)[0]] == [6511, 0, 3, 6514]

    # Tokens and names from layouts seen in the corpus.
    assert [w for _a, _b, w in _words("Kota Pekalongan   \u2500   \u2500   1   16   -\u2500   1")][2:] == \
        ["\u2500", "\u2500", "1", "16", "-\u2500", "1"]                      # '-─' is one zero (Jawa Tengah 2024)
    assert "1.511" in [w for _a, _b, w in _words("P ROV I NSI      1 .5 1 1      107")]   # Bengkulu 2021
    assert [w for _a, _b, w in _split_line("Indramayu    249   5   1\u2013")[1]] == ["249", "5", "1", "\u2013"]
    assert [w for _a, _b, w in _split_line("Indramayu    249   5   1\u2013", split=False)[1]] == ["249", "5", "1"]
    assert regency_code("Kota Kota Ternate", regencies_of("82", 2024)) == "8271"
    assert regency_code("Kabupaten Selatan", regencies_of("13", 2024)) == "1302"   # Sumatera Barat 2024's misprint
    assert _unshift("%DQ\\DNQ\\D") == "Banyaknya"

    pprint.pprint(results[N24][2]["credit"]["columns"], width=150)
    print("\nAll checks and spot checks passed.")
