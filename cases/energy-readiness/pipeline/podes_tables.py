"""Village counts read from BPS's free village-census books (Statistik Potensi Desa, "Podes").

Plan: docs/proposal-energy-readiness.md, sections 3 and 4. Research note on the books:
docs/energy-readiness/research/open-village-data.md, section 1.

The books
- National: "Statistik Potensi Desa Indonesia 2021 / 2024 / 2025". One row per province, then INDONESIA.
- Provincial: "Statistik Potensi Desa Provinsi ... 2021 / 2024 / 2025" (DKI Jakarta: "Statistik Potensi Kelurahan").
  One row per regency or city (BPS order, or not: Papua Tengah 2024 is not), then the province total, printed as the
  province's name, "PROVINSI" (Aceh 2021) or in capitals.
- Every cell counts villages (desa, kelurahan and transmigration units, UPT/SPT) with a feature. Zeros print as '-',
  '–' or '0'. Numbers group thousands with '.' (1.208), with a space (6 511, national 2021) or not at all (1180).
- Tables run over several pages; each page repeats the name column, and the column numbers '(1) (2) ...' printed
  under the headings carry on from page to page.
- Layouts seen: the 2021 and 2024 books (capitalised title, 'TABEL' and the number on lines of their own, continued
  pages headed 'Lanjutan Tabel/Continued Table n' or 'TABEL : n (Sambungan - Continuation)'); the 2025 books
  ('Tabel <title>' / 'Table n <title>' in sentence case, footnote digits glued to names such as 'Papua Tengah1').
- DKI Jakarta 2024 prints its tables as images: there is no text to read, and no OCR is used here.

How every reader works
- `pdftotext -layout -nodiag` once per book (cached). `-nodiag` drops the diagonal "https://www.bps.go.id"
  watermark, which otherwise lands inside table rows and splits them. Column headings come from word boxes
  (`pdftotext -bbox`) of the table's pages, because the layout text shifts headings sideways off their columns.
- A table is found by its title (never by its number, which is checked against the plan's numbering and recorded),
  and followed onto its continuation pages. Its columns are the printed column numbers, which must be exactly the
  layout's; each column's printed heading is kept in checks['columns'] and must match a pattern for the item it is
  read as, and group headings ('Sistem Keuangan Desa', 'Energi Baru Terbarukan') must sit over the right columns.
- A row's figures are its trailing numbers, one per column; a row with more or fewer raises.
- Row names are matched to BPS codes: provinces to 2-digit codes, regencies to 4-digit codes, from BPS's own domain
  list (below). A provincial book must list every regency of its province exactly once; a national book every
  province. A name the list does not know raises, naming it; REGENCY_ALIASES takes other spellings.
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
  except in units. Names are as printed, with footnote marks removed.

Two facts the checks found, for whoever uses the counts
- The financial-system table (10.1; 6.2 in 2025) counts desa and UPT/SPT together: its three columns add up to
  desa + upt_spt in every row of every 2021 and 2024 book read, not to desa.
- The 2025 tables count enumerated units only: 152 units were not enumerated (Papua 25, Papua Tengah 38, Papua
  Pegunungan 89), so their 2025 totals fall short of table 1.2's by that much.

Codes. BPS's web API domain list (`domain/type/kab`, read 9 October 2026) has 514 regencies on 4-digit codes. BPS
kept the Papua regencies on their pre-2022 codes (91xx, 94xx) after the split; the four provinces created in 2022 are
92 Papua Barat Daya, 95 Papua Selatan, 96 Papua Tengah and 97 Papua Pegunungan, as the 2024 national tables of the
same API number them (var 950).
"""

from __future__ import annotations

import functools
import html
import re
import shutil
import subprocess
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


def _forms(key: str) -> set[str]:
    out = {key, REGENCY_ALIASES.get(key, key), key.replace("DAN", "")}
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
    """BPS 4-digit code of a printed regency name among `candidates`, or None. 'Kota X' is a city (code 71 and up);
    a name without it is a regency, except where only a regency fits ('Kota Baru', Kalimantan Selatan)."""
    s = _clean_label(printed)
    cities = [c for c in candidates if int(c[2:]) >= 71]
    kabs = [c for c in candidates if int(c[2:]) < 71]
    m = re.match(r"(?i)kota\s+(?:adm(?:inistrasi)?\.?\s+)?(.+)", s)
    tries = [(m.group(1), cities), (s, kabs)] if m else [(s, kabs), (s, cities)]
    for text, pool in tries:
        f = _forms(_key(text))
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


def _words(line: str) -> list[tuple[int, int, str]]:
    """(start column, end column, text) for each run of non-spaces."""
    return [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", line)]


_DASHES = {"-", "\u2013", "\u2014", "\u2212"}    # hyphen, en dash, em dash, minus
_NUM_WORD = re.compile(r"\d{1,3}(?:\.\d{3})+|\d+")


def _is_number(word: str) -> bool:
    return word in _DASHES or _NUM_WORD.fullmatch(word) is not None


def _value(word: str) -> int:
    return 0 if word in _DASHES else int(word.replace(".", ""))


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


# --------------------------------------------------------------------------------------------------
# Table layouts (national numbering; the provincial books use the same numbers)
# --------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Spec:
    key: str                               # the table's role: income, electricity, river, ...
    number: str                            # the plan's table number for this wave
    title: str                             # regex on the page's title text (capitals, spaces collapsed)
    columns: dict                          # printed column number -> (item, regex its printed heading must match)
    total: int | None = None               # column number of a printed row total, if any
    groups: tuple = ()                     # tuples of column-number tuples whose row sums must be equal
    spans: tuple = ()                      # (column numbers, regex): a group heading printed over those columns


_UNITS = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN|SUBDISTRICT"),
          4: ("upt_spt", r"UPT|TRANSMIGRA"), 5: ("total", r"JUMLAH|TOTAL")}
# West Sumatra prints its nagari (the province's village-level units, which BPS counts as desa nationally) in a
# column of their own; units() adds them to desa.
_UNITS_NAGARI = {2: ("desa", r"\bDESA\b|VILLAGE"), 3: ("kelurahan", r"KELURAHAN|SUBDISTRICT"),
                 4: ("nagari", r"NAGARI"), 5: ("upt_spt", r"UPT|TRANSMIGRA"), 6: ("total", r"JUMLAH|TOTAL")}

_INCOME_2024 = {
    2: ("income_agriculture", r"PERTANIAN|AGRICULTURE"), 3: ("income_mining", r"PERTAMBANGAN|MINING"),
    4: ("income_manufacturing", r"INDUSTRI|MANUFACTURING"), 5: ("income_electricity_gas", r"LISTRIK|ELECTRICITY"),
    6: ("income_water_waste", r"AIR|WATER|SAMPAH|WASTE"), 7: ("income_construction", r"KONSTRUKSI|CONSTRUCTION"),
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
    6: ("income_water_waste", r"AIR|WATER|SAMPAH|WASTE"), 7: ("income_construction", r"KONSTRUKSI|CONSTRUCTION"),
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

_T_UNITS = r"WILAYAH ADMINISTRASI PEMERINTAHAN TERENDAH"
_T_INCOME = r"SUMBER PENGHASILAN UTAMA"
_T_RIVER = r"DILALUI SUNGAI MENURUT JENIS PENGGUNAAN SUNGAI"
_T_COURSES = r"LEMBAGA KETERAMPILAN"
_T_CREDIT = r"FASILITAS PERKREDITAN"
_T_CRIME = r"KEJADIAN TINDAK KEJAHATAN SELAMA SETAHUN TERAKHIR MENURUT JENIS TINDAK KEJAHATAN"

SPECS: dict[int, dict[str, Spec]] = {
    2021: {
        "units": Spec("units", "1.2", _T_UNITS, _UNITS, total=5),
        "units_nagari": Spec("units", "1.2", _T_UNITS, _UNITS_NAGARI, total=6),
        "income": Spec("income", "2.1", _T_INCOME, _INCOME_2021, total=19),
        "electricity": Spec("electricity", "3.1", r"KELUARGA PENGGUNA LISTRIK DAN SUMBER PENERANGAN JALAN UTAMA",
                            _ELECTRICITY_2024, spans=_SPANS_31),
        "river": Spec("river", "3.8", _T_RIVER, _RIVER),
        "courses": Spec("courses", "4.1", _T_COURSES, _COURSES),
        "credit": Spec("credit", "9.2", _T_CREDIT, _CREDIT),
        "finance": Spec("finance", "10.1", r"SISTEM INFORMASI DESA DAN SISTEM KEUANGAN DESA", _FINANCE_2024,
                        groups=(((2, 3, 4), (5, 6, 7)),), spans=_SPANS_101),
        "crime": Spec("crime", "18.4", _T_CRIME, _CRIME),
    },
    2024: {
        "units": Spec("units", "1.2", _T_UNITS, _UNITS, total=5),
        "units_nagari": Spec("units", "1.2", _T_UNITS, _UNITS_NAGARI, total=6),
        "income": Spec("income", "2.1", _T_INCOME, _INCOME_2024, total=23),
        "electricity": Spec("electricity", "3.1", r"KELUARGA PENGGUNA LISTRIK DAN SUMBER PENERANGAN JALAN UTAMA",
                            _ELECTRICITY_2024, spans=_SPANS_31),
        "river": Spec("river", "3.8", _T_RIVER, _RIVER),
        "courses": Spec("courses", "4.2", _T_COURSES, _COURSES),
        "credit": Spec("credit", "9.5", _T_CREDIT, _CREDIT),
        "finance": Spec("finance", "10.1", r"SISTEM INFORMASI DESA DAN SISTEM KEUANGAN DESA", _FINANCE_2024,
                        groups=(((2, 3, 4), (5, 6, 7)),), spans=_SPANS_101),
        "crime": Spec("crime", "18.4", _T_CRIME, _CRIME),
    },
    2025: {
        "units": Spec("units", "1.2", _T_UNITS, _UNITS, total=5),
        "units_nagari": Spec("units", "1.2", _T_UNITS, _UNITS_NAGARI, total=6),
        "income": Spec("income", "1.5", _T_INCOME, _INCOME_2025, total=5),
        "electricity": Spec("electricity", "2.1", r"KELUARGA PENGGUNA LISTRIK DAN BUKAN PENGGUNA LISTRIK", _FAMILIES),
        "street_lighting": Spec("street_lighting", "2.2", r"SUMBER PENERANGAN JALAN UTAMA", _LIGHTING_2025, total=6),
        "renewables": Spec("renewables", "2.8", r"ADAPTASI DAN MITIGASI PERUBAHAN IKLIM", _CLIMATE_2025,
                           groups=(((2, 3), (4, 5), (6, 7), (8, 9), (10, 11)),),
                           spans=(((4, 5), r"TERBARUKAN|RENEWABLE"), ((2, 3), r"BIOPORI|BIOPORE"))),
        "credit": Spec("credit", "5.5", _T_CREDIT, _CREDIT),
        "finance": Spec("finance", "6.2", r"KEBERADAAN SISTEM KEUANGAN DESA", _FINANCE_2025),
    },
}


# --------------------------------------------------------------------------------------------------
# Pages of a table
# --------------------------------------------------------------------------------------------------

_MARKER = re.compile(r"\((\d{1,2})\)")
_CONTINUED = re.compile(r"LANJUTAN|SAMBUNGAN|CONTINU")
_TITLE_WORD = re.compile(r"\b(TABEL|TABLE|Tabel|Table|Lanjutan|Continued|Sambungan)\b")
_FURNITURE = re.compile(r"(?i)statistik potensi|potential statistics")


def _is_title_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if _TITLE_WORD.search(s) or _FURNITURE.search(s) or re.fullmatch(r":?\s*\d{1,2}\.\d{1,2}", s):
        return True
    words = [w for w in s.split() if re.search(r"[A-Za-z]", w)]
    if words and all(w == w.upper() for w in words) and re.search(r"(?<![(A-Z])[A-Z]{4,}", s):
        return True            # 2021/2024 titles and chapter names, in capitals (not 'PLN', '(KUR)', 'UPT/SPT')
    return bool(re.search(r"\b(Number|Banyaknya)\b|,\s*20\d\d\s*$|\b(by|Menurut)\s+(Province|Provinsi|Regency|"
                          r"Kabupaten)", s))                 # 2025 titles


@dataclass
class _Row:
    label: str                 # name as printed (footnote marks removed)
    line: int
    values: dict = field(default_factory=dict)    # printed column number -> count
    code: str | None = None
    level: str = ""            # 'province', 'regency', or 'national' (the INDONESIA row)
    total: bool = False        # the table's total row


@dataclass
class _Page:
    index: int
    head: str                  # flattened text above the column headings (running head and title)
    number: str | None         # the printed table number
    continued: bool
    markers: dict              # column number -> x centre in the layout text
    first_data_line: int
    lines: list
    printed_page: str | None = None


def _page_layout(text: str, index: int) -> _Page | None:
    """Column numbers and title of a table page, or None if the page has no '(1)' column number."""
    lines = text.split("\n")
    one = next((i for i, ln in enumerate(lines) if re.search(r"\(1\)", ln) and not re.search(r"[A-Za-z]{3,}.*\(1\)", ln)
                and i > 0), None)
    if one is None:
        return None
    markers: dict[int, float] = {}
    last = one
    for i in range(one, min(one + 3, len(lines))):   # '(1) (14)' then '(15) (16) ...' on the next line (2021)
        found = [(int(m.group(1)), (m.start() + m.end()) / 2) for m in _MARKER.finditer(lines[i])]
        if found:
            for n, x in found:
                markers.setdefault(n, x)
            last = i
        elif lines[i].strip():
            break
    if 1 not in markers or len(markers) < 2:
        return None
    top = one                  # the headings run up from the column numbers to the title
    while top > 0 and not _is_title_line(lines[top - 1]):
        top -= 1
    title_text = _flat("\n".join(lines[:top]))
    number = None
    for m in re.finditer(r"(?<![\d.,])(\d{1,2}\.\d{1,2})(?![\d.,])", title_text):
        number = m.group(1)
        break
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
    return _Page(index=index, head=title_text, number=number, continued=bool(_CONTINUED.search(title_text.upper())),
                 markers=markers, first_data_line=last + 1, lines=lines, printed_page=page_no)


def _headings(path: str, page: _Page) -> dict[int, str]:
    """Each printed column's heading, from word boxes: the layout text shifts headings sideways (Papua Tengah 2024,
    4.2: 'Motor' sits nearer column 5 than 6), while in the PDF each heading is centred over its column number."""
    words = _bbox_page(path, page.index + 1)
    marks = []
    for x0, y0, x1, _y1, t in words:
        m = re.fullmatch(r"\((\d{1,2})\)", t)
        if m:
            marks.append((int(m.group(1)), (x0 + x1) / 2, y0))
    ones = [y for n, _x, y in marks if n == 1 and any(abs(y2 - y) < 3 for n2, _x2, y2 in marks if n2 != 1)]
    _require(bool(ones), f"PDF page {page.index + 1}: no column numbers among the word boxes")
    y_one = ones[0]
    centres: dict[int, float] = {}
    bottom = y_one
    for n, x, y in marks:
        if y_one - 3 <= y <= y_one + 16 and n not in centres:
            centres[n] = x
            bottom = max(bottom, y)
    _require(set(centres) == set(page.markers), f"PDF page {page.index + 1}: column numbers {sorted(centres)} in the "
                                                f"word boxes, {sorted(page.markers)} in the text")
    above = sorted((w for w in words if w[1] <= bottom + 2 and not re.fullmatch(r"\(\d{1,2}\)", w[4])),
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
    s = re.sub(r"(?<![\d.,])\d{1,2}\.\d{1,2}(?![\d.,])", " ", s)
    s = re.sub(r"\s:\s|\(\s*Sambungan[^)]*\)", " ", f" {s} ")
    return " ".join(s.split())


def _title_text(head: str) -> str:
    """A page head in capitals without the 'TABEL'/'TABLE' words and the table number, for title matching."""
    s = re.sub(r"\b(TABEL|TABLE)\b\s*:?", " ", head.upper())
    s = re.sub(r"(?<![\d.,])\d{1,2}\.\d{1,2}(?![\d.,])", " ", s)
    s = re.sub(r"\b(STATISTIK POTENSI (DESA|KELURAHAN)|VILLAGE POTENTIAL STATISTICS|SUBDISTRICT POTENTIAL STATISTICS)"
               r"\b.*?\b20\d\d\b", " ", s)
    return " ".join(s.split())


@functools.lru_cache(maxsize=None)
def _layouts(path: str) -> tuple:
    return tuple(_page_layout(t, i) for i, t in enumerate(_pages_of(path)))


def _table_pages(pdf_path, spec: Spec) -> list[_Page]:
    """The pages of one table: the page whose title matches, then its continuation pages."""
    path = str(Path(pdf_path).resolve())
    _pages(pdf_path)
    lays = _layouts(path)
    starts = [p for p in lays if p is not None and not p.continued and re.search(spec.title, _title_text(p.head))]
    if not starts:
        _require(False, _missing_table_message(pdf_path, spec))
    _require(len(starts) == 1, f"{spec.key}: the title {spec.title!r} heads tables on PDF pages "
                               f"{[p.index + 1 for p in starts]}")
    first = starts[0]
    pages = [first]
    nxt = max(first.markers) + 1
    i = first.index + 1
    while i < len(lays):    # a continuation page carries on the column numbers (and usually says 'Lanjutan')
        p = lays[i]
        if p is None or min(k for k in p.markers if k > 1) != nxt:
            break
        _require(p.number in (None, first.number), f"{spec.key}: PDF page {i + 1} continues table {p.number}, "
                                                   f"not {first.number}")
        pages.append(p)
        nxt = max(p.markers) + 1
        i += 1
    return pages


def _missing_table_message(pdf_path, spec: Spec) -> str:
    pages = _pages(pdf_path)
    blank = sum(1 for t in pages if len(re.sub(r"\s|\d", "", t)) < 40)
    in_contents = any(re.search(spec.title.split(" ")[0], _flat(t).upper()) for t in pages[:20])
    msg = f"{spec.key}: no page carries the title {spec.title!r} with column numbers under it"
    if blank > len(pages) / 4:
        msg += (f"; {blank} of {len(pages)} pages carry no text: the tables are printed as images, which this reader "
                "does not read (no OCR)")
    elif in_contents:
        msg += "; the title is in the list of tables, so the table's layout differs from those this reader knows"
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


def _split_line(line: str) -> tuple[str, list[tuple[int, int, str]]]:
    """A row line's label and its trailing numeric words."""
    words = _words(line)
    k = len(words)
    while k > 0 and _is_number(words[k - 1][2]):
        k -= 1
    label = line[:words[k][0]] if k < len(words) else line
    return _clean_label(label), words[k:]


def _printed_code(label: str) -> tuple[str, str | None]:
    """A label without a BPS code or a row number printed before the name ('1101 Simeulue', '1. Aceh'), and the code."""
    m = re.match(r"(\d{4}|\d{2})\s+(?=[A-Za-z])", label)
    if m:
        return label[m.end():], m.group(1)
    return re.sub(r"^\d{1,2}\.\s+(?=[A-Za-z])", "", label), None


class _Resolver:
    """Names a row: a province or regency (with its code), or the table's total row."""

    def __init__(self, book: _Book):
        self.book = book
        if book.kind == "national":
            self.candidates = provinces_of(book.wave)
        else:
            self.candidates = regencies_of(book.province, book.wave)

    def __call__(self, label: str) -> tuple[str, str | None] | None:
        if not label:
            return None
        k = _key(label)
        if self.book.kind == "national":
            if k == "INDONESIA":
                return ("national", None)
            c = province_code(label)
            return ("province", c) if c in self.candidates else None
        if k in ("", "JUMLAH", "TOTAL"):          # 'PROVINSI' alone keys to ''
            return ("province", self.book.province)
        c = regency_code(label, self.candidates)
        if c is not None:
            return ("regency", c)
        if province_code(label) == self.book.province:
            return ("province", self.book.province)
        return None


def _page_rows(page: _Page, resolve: _Resolver, where: str) -> list[_Row]:
    """The rows of a table page down to its total row, with each printed column's count."""
    cols = sorted(k for k in page.markers if k > 1)
    n = len(cols)
    rows: list[_Row] = []
    pending: list[tuple[int, str]] = []          # text-only lines: parts of a wrapped name
    lines = page.lines
    i = page.first_data_line
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        label, nums = _split_line(line)
        label, printed = _printed_code(label)
        if not nums:
            pending.append((i, label))
            i += 1
            continue
        hit = resolve(label)
        if pending:
            # Text lines between two rows: the end of the row above's name, the start of this row's name, or both.
            texts = [p[1] for p in pending]
            prev = rows[-1] if rows else None
            used = {r.code for r in rows[:-1]}
            for j in range(len(texts) + 1):
                below, above = " ".join(texts[:j]), " ".join(texts[j:])
                ext = resolve(f"{prev.label} {below}") if j and prev is not None else None
                if j and (ext is None or ext[0] != prev.level or ext[1] in used):
                    continue
                own = resolve(f"{above} {label}".strip())
                if own is None:
                    continue
                if j:
                    prev.label, prev.code = f"{prev.label} {below}", ext[1]
                label, hit, pending = f"{above} {label}".strip(), own, []
                break
        if hit is None:                          # name wrapped below its figures, on the next line
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                nlabel, nnums = _split_line(lines[j])
                if not nnums and resolve(f"{label} {nlabel}".strip()) is not None:
                    label = f"{label} {nlabel}".strip()
                    hit = resolve(label)
                    lines = lines[:j] + [""] + lines[j + 1:]
        _require(hit is not None, f"{where}, line {i + 1}: row name {label!r} is not a known "
                                  f"{'province' if resolve.book.kind == 'national' else 'regency'} "
                                  f"(line {line.strip()!r})")
        _require(not pending, f"{where}, line {pending[0][0] + 1 if pending else 0}: text {pending!r} is in no row")
        _require(printed in (None, hit[1]), f"{where}, line {i + 1}: {label!r} is printed with code {printed}, "
                                            f"BPS's list gives {hit[1]}")
        options = _groupings(nums, n)
        _require(len(options) >= 1, f"{where}, line {i + 1}: {len(nums)} figures for {n} columns in {line.strip()!r}")
        if len(options) > 1:     # several readings of space-grouped thousands: the one closest to the column numbers
            options.sort(key=lambda g: sum(abs((a + b) / 2 - page.markers[c]) for (a, b, _v), c in zip(g, cols)))
        level, code = hit
        if level == "regency" and code in {r.code for r in rows} and province_code(label) == resolve.book.province:
            level, code = "province", resolve.book.province     # 'Gorontalo': the regency, then the province total
        is_total = level == "national" or (resolve.book.kind == "provincial" and level == "province")
        row = _Row(label=label, line=i, values={c: v for c, (_a, _b, v) in zip(cols, options[0])}, code=code,
                   level=level, total=is_total)
        rows.append(row)
        if row.total:
            break
        i += 1
    _require(rows and rows[-1].total, f"{where}: no total row found")
    return rows


@functools.lru_cache(maxsize=None)
def _book(path: str, wave: int) -> _Book:
    """Whether a book is national or provincial, and which province, from its units table (1.2)."""
    spec = SPECS[wave]["units"]
    title = None
    for t in _pages_of(path)[:6]:
        m = re.search(r"(STATISTIK POTENSI (?:DESA|KELURAHAN)[A-Z .]*?\b(?:19|20)\d\d)", _flat(t).upper())
        if m:
            title = m.group(1)
            break
    _require(any(re.search(rf"\b{wave}\b", _flat(t)) for t in _pages_of(path)[:4]),
             f"{Path(path).name}: the year {wave} is not on the book's first pages")
    page = _table_pages(path, spec)[0]
    label_head = _headings(path, page).get(1, "").upper()
    if re.search(r"PROVIN", label_head):
        return _Book(path, wave, "national", None, title)
    _require(not re.search(r"KECAMATAN|SUB-?DISTRICT", label_head),
             f"{Path(path).name}: a regency book (one row per kecamatan); this module reads the national and "
             "provincial books only")
    _require(re.search(r"KABUPATEN|REGENCY", label_head) is not None,
             f"{Path(path).name}: the units table's name column is headed {label_head!r}")
    labels = []
    for line in page.lines[page.first_data_line:]:
        label, nums = _split_line(line)
        label = _printed_code(label)[0]
        if nums and label:
            labels.append(label)
    scores = {}
    for p in provinces_of(wave):
        cands = regencies_of(p, wave)
        scores[p] = sum(1 for lb in labels if regency_code(lb, cands) is not None)
    best = max(scores, key=scores.get)     # every row of each table is checked against this province's list later
    _require(scores[best] >= len(regencies_of(best, wave)) / 2 and sorted(scores.values())[-2] < scores[best],
             f"{Path(path).name}: cannot tell the province from the regency names {labels}")
    if title:
        named = province_code(re.sub(r".*PROVINSI\s+|\s*\d{4}$", "", title)) if "PROVINSI" in title else None
        _require(named in (None, best), f"{Path(path).name}: the title names {named}, the regencies are {best}'s")
    return _Book(path, wave, "provincial", best, title)


# --------------------------------------------------------------------------------------------------
# One table
# --------------------------------------------------------------------------------------------------

def _read(pdf_path, wave: int, key: str, strict: bool = True) -> tuple[list[_Row], dict]:
    """Rows (one per province or regency, then the total row) with every printed column, and the checks."""
    _require(wave in SPECS, f"no layout for wave {wave}; known: {sorted(SPECS)}")
    _require(key in SPECS[wave], f"wave {wave} has no table {key!r}; it has {sorted(SPECS[wave])}")
    spec = SPECS[wave][key]
    path = str(Path(pdf_path).resolve())
    _pages(pdf_path)
    book = _book(path, wave)
    pages = _table_pages(path, spec)
    resolve = _Resolver(book)
    name = Path(path).name

    # Columns: the printed column numbers must be exactly the layout's, and each heading must fit its item.
    found = sorted(k for p in pages for k in p.markers if k > 1)
    _require(found == sorted(spec.columns), f"{name} {spec.key}: printed columns {found}, expected "
                                            f"{sorted(spec.columns)}")
    headers = {}
    for p in pages:
        h = _headings(path, p)
        for k in p.markers:
            if k > 1:
                headers[k] = h[k]
    for k, (item, pattern) in spec.columns.items():
        _require(re.search(pattern, headers[k].upper()) is not None,
                 f"{name} {spec.key}: column ({k}) is read as {item!r}, but its heading is {headers[k]!r}")
    for cols, pattern in spec.spans:
        over = " ".join(headers[k] for k in cols)
        _require(re.search(pattern, over.upper()) is not None,
                 f"{name} {spec.key}: columns {cols} should sit under a heading matching {pattern!r}; "
                 f"they read {over!r}")

    # Rows: the same names, in the same order, on every page of the table.
    merged: list[_Row] | None = None
    for p in pages:
        rows = _page_rows(p, resolve, f"{name} {spec.key}, PDF page {p.index + 1}")
        if merged is None:
            merged = rows
            continue
        _require([(r.level, r.code) for r in rows] == [(r.level, r.code) for r in merged],
                 f"{name} {spec.key}: PDF page {p.index + 1} lists other rows than PDF page {pages[0].index + 1}")
        for a, b in zip(merged, rows):
            a.values.update(b.values)
    body = [r for r in merged if not r.total]
    total = merged[-1]

    # Every province (national book) or every regency of the province (provincial book), once.
    expected = provinces_of(wave) if book.kind == "national" else regencies_of(book.province, wave)
    got = [r.code for r in body]
    _require(sorted(got) == sorted(expected) and len(set(got)) == len(got),
             f"{name} {spec.key}: rows {sorted(set(got) ^ set(expected))} missing or unexpected; "
             f"{len(got)} rows for {len(expected)}")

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
        "table": spec.number, "printed_number": pages[0].number,
        "title": _printed_title(pages[0].head), "pdf_pages": [p.index + 1 for p in pages],
        "printed_pages": [p.printed_page for p in pages],
        "columns": {item: {"column": k, "heading": headers[k]} for k, (item, _p) in spec.columns.items()},
        "rows": len(body), "total_row": total.label,
        "row_totals_checked": spec.total is not None, "groups_checked": [list(map(list, g)) for g in spec.groups],
        "vertical": vertical, "mismatches": mismatches,
    }
    if pages[0].number != spec.number:
        checks["renumbered"] = f"printed as {pages[0].number}; the plan's number {spec.number} is kept"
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


def read_table(pdf_path, wave: int, key: str, strict: bool = True) -> tuple[pd.DataFrame, dict]:
    """One table of a Podes book as tidy counts (wave, level, code, name, table, item, count), and its checks.

    `key` is the table's role in this case (config.PODES_TABLES): income, electricity, street_lighting (2025),
    river, courses, credit, finance, crime, renewables (2025). level is 'province' for the national book's rows
    and a provincial book's total row, 'regency' for a provincial book's other rows; the INDONESIA row is in
    checks['national_total'] only. Printed row totals ('Jumlah') are left out of the items.
    """
    _require(key != "units", "use units() for the units table")
    rows, checks = _read(pdf_path, wave, key, strict)
    spec = SPECS[wave][key]
    book = _book(str(Path(pdf_path).resolve()), wave)
    if book.kind == "national":
        checks["national_total"] = {item: rows[-1].values[k] for k, (item, _p) in spec.columns.items()}
    return _counts_frame(rows, spec, wave), checks


def units(pdf_path, wave: int, strict: bool = True) -> tuple[pd.DataFrame, dict]:
    """Table 1.2: desa, kelurahan, transmigration units (UPT/SPT) and all units, per row.

    Returns columns wave, level, code, name, desa, kelurahan, upt_spt, total (total = all units, UPT/SPT included).
    Checks: the three kinds add up to the printed total in every row; rows add up to the printed total row.
    """
    try:
        rows, checks = _read(pdf_path, wave, "units", strict)
        col = {"desa": 2, "kelurahan": 3, "upt_spt": 4, "total": 5}
        nagari = None
    except CheckFailed as e:
        if "printed columns [2, 3, 4, 5, 6]" not in str(e):
            raise
        rows, checks = _read(pdf_path, wave, "units_nagari", strict)
        col = {"desa": 2, "kelurahan": 3, "upt_spt": 5, "total": 6}
        nagari = 4
        checks["nagari_counted_as_desa"] = sum(r.values[4] for r in rows if r.level == "regency")

    def desa(r):
        return r.values[col["desa"]] + (r.values[nagari] if nagari else 0)
    out = [{"wave": wave, "level": r.level, "code": r.code, "name": r.label, "desa": desa(r),
            "kelurahan": r.values[col["kelurahan"]], "upt_spt": r.values[col["upt_spt"]], "total": r.values[col["total"]]}
           for r in rows if r.level != "national"]
    if rows[-1].level == "national":
        checks["national_total"] = {"desa": desa(rows[-1]), "kelurahan": rows[-1].values[col["kelurahan"]],
                                    "upt_spt": rows[-1].values[col["upt_spt"]], "total": rows[-1].values[col["total"]]}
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
    table is left out and its error recorded in checks[key]['error']; a sum that disagrees is kept and listed in
    checks[key]['mismatches'].

    Checks across tables:
    - the income table's printed row total equals the units table's total, row by row (2021, 2024). In 2025 the
      income total counts only enumerated units, and the difference is recorded;
    - no count exceeds its row's number of units;
    - 2025: street lighting's printed total, and each climate-activity pair, equal the income table's total.
    """
    frames, checks = [], {}
    u, checks["units"] = units(pdf_path, wave, strict)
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
        spec = SPECS[wave][key]
        book = _book(str(Path(pdf_path).resolve()), wave)
        if book.kind == "national":
            c["national_total"] = {item: rows[-1].values[k] for k, (item, _p) in spec.columns.items()}
        df = _counts_frame(rows, spec, wave)
        checks[key] = c
        frames.append(df)
        if spec.total is not None:
            row_totals[key] = {(r.level, r.code): r.values[spec.total] for r in rows if r.level != "national"}
        over = df.assign(units=[unit_total[(lv, cd)] for lv, cd in zip(df["level"], df["code"])])
        over = over[over["count"] > over["units"]]
        if len(over):
            msg = f"{key}: counts above the row's number of units: {over.head(5).to_dict('records')}"
            _require(not strict, msg)
            c["mismatches"].append(msg)
    cross = {}
    if "income" in row_totals:
        diff = {k: unit_total[k] - v for k, v in row_totals["income"].items() if unit_total[k] != v}
        cross["income_total_vs_units"] = {"rows": len(row_totals["income"]), "differences": diff}
        if wave != 2025 and diff:
            msg = f"income totals differ from the units table in rows {diff}"
            _require(not strict, msg)
            checks["income"]["mismatches"].append(msg)
        if wave == 2025:
            _require(all(v >= 0 for v in diff.values()), f"2025 income totals exceed units in {diff}")
            if "street_lighting" in row_totals:
                d = {k: v for k, v in row_totals["street_lighting"].items() if v != row_totals["income"][k]}
                cross["street_lighting_total_vs_income_total"] = d
                if d:
                    _require(not strict, f"street-lighting totals differ from income totals in {d}")
                    checks["street_lighting"]["mismatches"].append(f"totals differ from income totals in {d}")
            if "renewables" in checks and "error" not in checks["renewables"]:
                r = pd.concat(frames)
                r = r[r["table"] == SPECS[wave]["renewables"].number]
                pair = r[r["item"].isin(["renewables_yes", "renewables_no"])].groupby(["level", "code"])["count"].sum()
                d = {k: int(v) for k, v in pair.items() if v != row_totals["income"][k]}
                cross["renewables_pair_vs_income_total"] = d
                if d:
                    _require(not strict, f"renewables yes + no differ from income totals in {d}")
                    checks["renewables"]["mismatches"].append(f"yes + no differ from income totals in {d}")
    if "finance" in checks and "error" not in checks["finance"]:
        # The financial-system columns count desa and transmigration units (UPT/SPT) together: in 2021 and 2024 they
        # add up to desa + upt_spt in every row; in 2025 to that less the units not enumerated.
        f = pd.concat(frames)
        f = f[(f["table"] == SPECS[wave]["finance"].number) & f["item"].str.startswith("siskeudes")]
        base = f.groupby(["level", "code"])["count"].sum()
        du = {(r.level, r.code): r.desa + r.upt_spt for r in u.itertuples()}
        d = {k: int(du[k] - v) for k, v in base.items() if du[k] != v}
        cross["finance_vs_desa_plus_upt"] = {"rows": len(base), "differences": d}
        if d and (wave != 2025 or any(v < 0 for v in d.values())):
            msg = f"financial-system columns differ from desa + UPT/SPT in rows {d}"
            _require(not strict, msg)
            checks["finance"]["mismatches"].append(msg)
    checks["cross"] = cross
    counts = pd.concat(frames, ignore_index=True) if frames else _counts_frame([], SPECS[wave]["credit"], wave)
    return counts, u, checks


# --------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    import pprint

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

    pprint.pprint(results[N24][2]["credit"]["columns"], width=150)
    print("\nAll checks and spot checks passed.")
