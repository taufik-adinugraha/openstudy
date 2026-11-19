# Transcribed tables for the forest revamp (P-1, F-3, C7-2, L-2, C3-1)

Six small published tables, copied by hand and by script on 28 October 2026 for the checks in
`cases/forest-watch/spec/revamp-2026-10.md`, which `pipeline/rv_tables.py` reads.

**Transcription only.**
- Every number is a published figure; nothing was added, averaged, differenced or estimated.
- Only the notation changed:
  - Indonesian `12.876.487` and `113.534,3` are written `12876487` and `113534.3`;
  - BPS's space-grouped `2 452 870` is written `2452870`;
  - "1,09 juta" (million), "121,1 ribu" (thousand) and "46,729 juta ton" are written out as `1090000`, `121100` and `46729000`, only by moving the decimal point.
- A figure that is not published is left blank or left out, and listed under "Gaps".

**Which figure when sources differ.**
- The newest edition or statement that prints the figure goes in the CSV. The other figures are listed here under "Conflicts".
- One exception: if the newer source prints the same figure rounded (for example `48.720` against `48.720,01`), the CSV keeps the more precise figure. The rows this affects are listed.

**Columns every row carries.**
- `source_url`: the page or file the figure was read from.
- `saved_copy`: an absolute path to the saved file. Two kinds of path appear:
  - `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-inputs/...`: copies made for this transcription. They are in a session scratch folder, so they need archiving to be kept (about 285 MB, mostly BPS books).
  - `~/Documents/MyWork/Demo/demo-lab/cases/forest-watch/data/research-2026-10-28/...`: the research copies, reused.
- `quote` (or `table`/`sheet`): finds the figure again.

**Verification.** Every value was read a second time from its saved copy by a separate script, `forest-inputs-scripts/verify_all.py` in the same scratch folder. It ran a fresh `pdftotext` on each PDF page, parsed the raw HTML and the table data embedded in it, read the raw sheet XML of the workbook, and re-read Trase's own CSV files. **3,102 of 3,102 rows verified.**

| File | Rows | Years | Source | Read by |
|---|---|---|---|---|
| `bps_oil_palm.csv` | 11 | 2015–2025 | BPS oil palm books, 2017–2025 editions | P-1 |
| `gapki.csv` | 20 | 2021–2025 | GAPKI annual releases | P-1 (exports) |
| `bps_rice_regency.csv` | 149 | 2018–2025 | BPS rice area-sampling survey (KSA), by regency | F-3 |
| `trase_deforestation.csv` | 2,886 | 2001–2025 | Trase tables of TheTreeMap data | C7-2, C3-1 |
| `wb_palm_price.csv` | 26 | 2000–2025 | World Bank Pink Sheet, annual | C7-2 |
| `klhk_net.csv` | 10 | 2015–2024 | Ministry net deforestation, from `docs/forest/research/loss.md` 1.1 | L-2 |

---

## bps_oil_palm.csv

Oil palm in all of Indonesia, all producers together (government estates, private estates and smallholders).

**Columns**

| Column | Meaning |
|---|---|
| `year` | the data year |
| `total_area_ha` | total planted area, ha ("Jumlah" / "Total Luas") |
| `mature_area_ha` | TM, *tanaman menghasilkan* (mature), ha |
| `immature_area_ha` | TBM, *tanaman belum menghasilkan* (immature), ha |
| `damaged_area_ha` | TTM, *tanaman tidak menghasilkan/tua/rusak* (non-productive, old or damaged), ha |
| `cpo_t` | production in tonnes, in the form of crude palm oil |
| `edition` | the BPS book and its release date |
| `table` | table number and title, the row (INDONESIA), the column order and the PDF page of the saved copy |
| `quote` | the INDONESIA row as printed, columns separated by ` \| `: TBM, TM, TTM, Jumlah, Produksi (ton), Produktivitas (kg/ha) |

BPS's definitions (*Statistik Tanaman Perkebunan Tahunan Indonesia 2025*):
- «Tanaman Belum Menghasilkan (TBM) adalah tanaman yang sampai pada saat pengamatan belum pernah memberikan hasil, karena masih muda, belum pernah berbunga atau belum cukup umur untuk berproduksi.»
- «Tanaman Menghasilkan (TM) adalah tanaman yang sedang menghasilkan dan atau sudah pernah menghasilkan walaupun saat ini sedang tidak menghasilkan karena belum musimnya.»
- «Tanaman Tidak Menghasilkan/Tua/Rusak (TTM) adalah tanaman yang sudah tua, rusak, dan tidak memberikan hasil yang memadai lagi, walaupun ada hasilnya tetapi secara ekonomi sudah tidak produktif lagi (produksi kurang dari 15 persen dari produksi normal).»
- The production note under each table: «Bentuk Produksi dalam Minyak Sawit/Production in the Form of Crude Palm Oil».

**Rule.**
- Each edition prints the crop-condition table (TBM, TM, TTM, total, production) for its previous year and its own year. So year Y comes from edition Y+1, and 2024 and 2025 come from the 2025 edition.
- The newest edition, *Statistik Tanaman Perkebunan Tahunan Indonesia 2025* (released 31 August 2026), also prints total area and production for every year 2004–2025 in its Tables 1.1 and 1.2. For every year in the CSV, 2015–2025, those match the CSV's `total_area_ha` and `cpo_t` (checked by script).

**Editions used**

| Year(s) in CSV | Edition (BPS) | Released | Table | Publication page | Saved copy |
|---|---|---|---|---|---|
| 2015 (total, CPO only) | Statistik Tanaman Perkebunan Tahunan Indonesia 2025 | 31 Aug 2026 | 1.1, 1.2 | https://www.bps.go.id/id/publication/2026/08/31/917571f773e8dde67bf24f13 | scratch `bps_palm/stpti_2025.pdf` |
| 2016 | Statistik Kelapa Sawit Indonesia 2017 | 13 Nov 2018 | 4.1 | https://www.bps.go.id/id/publication/2018/11/13/b73ff9a5dc9f8d694d74635f | scratch `bps_palm/sksi_2017.pdf` |
| 2017 | Statistik Kelapa Sawit Indonesia 2018 | 22 Nov 2019 | 4.1 | https://www.bps.go.id/id/publication/2019/11/22/1bc09b8c5de4dc77387c2a4b | scratch `bps_palm/sksi_2018.pdf` |
| 2018 | Statistik Kelapa Sawit Indonesia 2019 | 30 Nov 2020 | 4.1 | https://www.bps.go.id/id/publication/2020/11/30/36cba77a73179202def4ba14 | scratch `bps_palm/sksi_2019.pdf` |
| 2019 | Statistik Kelapa Sawit Indonesia 2020 | 30 Nov 2021 (file revised 29 Mar 2022) | 4.1 | https://www.bps.go.id/id/publication/2021/11/30/5a3d0448122bc6753c953533 | scratch `bps_palm/sksi_2020.pdf` |
| 2020 | Statistik Kelapa Sawit Indonesia 2021 | 30 Nov 2022 | 4.1 | https://www.bps.go.id/id/publication/2022/11/30/254ee6bd32104c00437a4a61 | scratch `bps_palm/sksi_2021.pdf` |
| 2021 | Statistik Kelapa Sawit Indonesia 2022 | 30 Nov 2023 | 4.1 | https://www.bps.go.id/id/publication/2023/11/30/160f211bfc4f91e1b77974e1 | scratch `bps_palm/sksi_2022.pdf` |
| 2022 | Statistik Kelapa Sawit Indonesia 2023 | 29 Nov 2024 | 3.4.1 | https://www.bps.go.id/id/publication/2024/11/29/d5dcb42ab730df1be4339c34 | research copy `programs/supply/bps_statistik_kelapa_sawit_2023.pdf` |
| 2023 | Statistik Tanaman Perkebunan Tahunan Indonesia 2024 | 29 Aug 2025 | 1.5 | https://www.bps.go.id/id/publication/2025/08/29/8d2a6ab3510f9828daf73191 | research copy `programs/supply/bps_statistik_tanaman_perkebunan_tahunan_2024.pdf` |
| 2024 | Statistik Tanaman Perkebunan Tahunan Indonesia 2025 | 31 Aug 2026 | 1.6 | (as above) | scratch `bps_palm/stpti_2025.pdf` |
| 2025 | Statistik Tanaman Perkebunan Tahunan Indonesia 2025 | 31 Aug 2026 | 1.7 | (as above) | scratch `bps_palm/stpti_2025.pdf` |

Also downloaded, for this README only: *Statistik Kelapa Sawit Indonesia 2016* (released 10 Nov 2017, https://www.bps.go.id/id/publication/2017/11/10/5c499ba5089da29bba2a148e, scratch `bps_palm/sksi_2016.pdf`). The list of BPS oil palm publications is from www.bps.go.id's own publication search, saved in `bps_palm/search/`.

**Licence and copyright**
- 2025 edition (copyright page): «Dilarang mereproduksi dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan komersial tanpa izin tertulis dari Badan Pusat Statistik.»
- 2017 edition: «Dilarang mengumumkan, mendistribusikan, mengomunikasikan, dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan komersial tanpa izin tertulis dari Badan Pusat Statistik»
- BPS website terms of use (https://www.bps.go.id/id/term-of-use, saved as scratch `bps_rice/terms/bps_term-of-use.html`):
  - «Konten yang tersedia di website ini diberikan kepada Anda secara gratis, di seluruh dunia, terus-menerus, dan non-eksklusif untuk tujuan (i) penggunaan data, baik untuk kepentingan komersial maupun nonkomersial; (ii) penyalinan, pendistribusian, dan/atau pentransmisian konten; ...»
  - Users must «memberikan kutipan atau kredit kepada BPS. Kutipan harus mencantumkan judul konten, tanggal akses, penulis (jika ada), dan tautan langsung ke konten asli di website».

**Gaps**
- **2015 mature, immature and damaged area are blank.** No saved edition prints one all-producer crop-condition row for 2015. The 2016 edition prints estates and smallholders in separate tables, and the CSV does not add them together:
  - Tabel 4.1, *Perkebunan Besar* (large estates), 2015 (PDF p. 37): «INDONESIA 1 430 791 5 225 768 68 317 6 724 876 20 542 224 3 931» (TBM, TM, TTM, total, CPO t, kg/ha).
  - Tabel 20.2, smallholders, 2015 (PDF p. 87), source «Direktorat Jenderal Perkebunan»: «INDONESIA 1 086 360 3 345 555 103 485 4 535 400 10 527 791 3 146,8».
  - The 2015 edition (released 1 Sep 2016) is older than the 2016 edition and was not downloaded.
  - The CSV's 2015 total area (11,260,276 ha) and CPO (31,070,015 t) come from the 2025 edition's Tables 1.1 and 1.2.

**Conflicts: earlier editions' figures for the same year** (TBM | TM | TTM | total | CPO t)

| Year | Earlier edition (table) | Earlier figures | CSV (newer edition) |
|---|---|---|---|
| 2017 | 2017 edition, Tabel 4.2, «2017*» (*Angka Sementara*, preliminary) | 2 320 695 \| 9 671 783 \| 305 972 \| 12 298 450 \| 34 468 293 | 2452870 \| 9617258 \| 312973 \| 12383101 \| 34940289 |
| 2018 | 2018 edition, Tabel 4.2, «2018*» | 2 070 408 \| 10 404 149 \| 287 029 \| 12 761 586 \| 36 594 813 | 2198391 \| 11699199 \| 428760 \| 14326350 \| 42883631 |
| 2019 | 2019 edition, Tabel 4.2, «2019*» | 2 165 073 \| 11 968 516 \| 461 990 \| 14 595 579 \| 48 417 897 | 2134168 \| 11856416 \| 466028 \| 14456612 \| 47120247 |
| 2020 | 2020 edition, Tabel 4.2, «2020*» (production and yield marked preliminary) | 2 160 629 \| 11 991 914 \| 434 054 \| 14 586 597 \| 44 759 147 | same areas; CPO 45741845 |

- 2021, 2022, 2023 and 2024: the earlier edition prints the same figures as the CSV.
- The 2016 edition's «2016*» table (Tabel 4.2) covers large estates only, so it is a different scope, not a conflict: «INDONESIA 953.399 5 261 761 246 987 6 462 147 20 155 420 3 831».

**Notes**
- **BPS on comparability before 2018.** 2019 edition, PDF p. 21:
  - «Pada tahun 2018, terdapat penambahan cakupan administratur perusahaan kelapa sawit dari 1.731 administratur menjadi 2.052 administratur, sehingga dilakukan perbaikan data tahun 2018.»
  - «Perubahan cakupan administratur perusahaan kelapa sawit menyebabkan series data sebelum tahun 2018 tidak dapat dibandingkan dengan data tahun 2018 dan 2019.»
  - The 2025 edition's Table 1.1 still prints the earlier years unchanged (2017: 12.383.101 ha).
  - P-1's line (b) spans 2015–2024. With 2015 blank, its rows run 2016–2024.
- **Status of 2024 and 2025.** The 2025 edition, in its paragraph on estate data collection: «Berdasarkan status angka, data luas dan produksi tahun 2024 dan 2025 merupakan angka tetap.»
- **Sources named under each table:** «Badan Pusat Statistik, Survei Perusahaan Perkebunan dan Kementerian Pertanian, Statistik Perkebunan Jilid I». Smallholder figures come from the Ministry of Agriculture.
- **Tabel 1.8 not used.** The 2025 edition has a second 2025 table, Tabel 1.8, with production in fresh fruit bunches: «INDONESIA 2.296.865 13.179.987 683.260 16.160.112 219.884.298 16.683». The CSV uses Tabel 1.7, in crude palm oil.
- **The spec's fixed BPS figures** (`BPS_2024_CPO_T` = 45,436,197 t; Y₂₀₂₄ printed as 3.529 t, i.e. 3,529 kg/ha) are printed identically in the 2024 and 2025 editions. The 2025 edition, published 31 August 2026, is the one the spec's reported variant mentions ("BPS's 2025 edition, if it is published before the run").

---

## gapki.csv

GAPKI (Gabungan Pengusaha Kelapa Sawit Indonesia), annual figures for 2021–2025.

**Columns**
- `year`.
- `item`: one of:
  - `production`: crude palm oil (CPO) as GAPKI states it; palm kernel oil (PKO) is separate and not in the CSV;
  - `domestic`: total domestic consumption;
  - `biodiesel`: domestic consumption for biodiesel;
  - `exports`: total exports.
- `tonnes`: written out in tonnes from «juta ton», «ribu ton» or «ton».
- `definition`: GAPKI's own words in «», with an English gloss in [ ].
- `source_url`, `saved_copy`.
- `quote`: the sentence holding the figure, verbatim.

**Rule.**
- Each year's figure comes from the newest GAPKI statement of it, usually the next year's release restating it.
- One exception: 2022 production. The 27 Feb 2024 release restates it as «46,73 juta ton», the same figure rounded, so the CSV keeps the 25 Jan 2023 release's «46,729 juta ton».

**Sources in the CSV**

| Rows | Source | URL | Saved copy |
|---|---|---|---|
| 2021 (all four items), 2022 production | GAPKI press release "Kinerja Industri Minyak Sawit 2022", 25 Jan 2023 | https://gapki.id/news/2023/01/25/kinerja-industri-minyak-sawit-2022/ | scratch `gapki/gapki_2023-01-25_kinerja-2022.html` |
| 2022 domestic, biodiesel, exports; 2023 production | GAPKI press release "Kinerja Industri Minyak Sawit Tahun 2023 & Prospek Tahun 2024", 27 Feb 2024 | https://gapki.id/news/2024/02/27/kinerja-industri-minyak-sawit-tahun-2023-prospek-tahun-2024/ | scratch `gapki/gapki_2024-02-27_kinerja-2023.html` |
| 2023 domestic, biodiesel, exports | GAPKI press release "Produksi Menurun, Pasar Indonesia Menyusut", 6 Mar 2025 (December 2024 data with full-year totals) | https://gapki.id/news/2025/03/06/produksi-menurun-pasar-indonesia-menyusut/ | scratch `gapki/gapki_2025-03-06_kinerja-2024.html` |
| 2024 and 2025 (all four items) | Kontan, "Gapki: Produksi, Ekspor dan Konsumsi Sepanjang 2025 Meningkat Tapi Stok Menurun", dated 15 Mar 2026, quoting GAPKI's written statement of Friday 13 Mar 2026 | https://industri.kontan.co.id/news/gapki-produksi-ekspor-dan-konsumsi-sepanjang-2025-meningkat-tapi-stok-menurun | research copy `programs/supply/kontan_gapki_2025_annual.html` |

- GAPKI's own page for the March 2026 release is also saved, with the same figures and wording in «ribu ton»: https://gapki.id/news/2026/03/13/kinerja-sawit-2025-menguat-produksi-naik-ekspor-tembus-rp590-triliun/, scratch `gapki/gapki_2026-03-13_kinerja-2025.html`.
- Also saved, for checking only:
  - GAPKI's 28 Jan 2022 release, scratch `gapki/gapki_2022-01-29_kinerja-2021.html`;
  - its English versions;
  - Kontan, Investor.id and Iconomics reports;
  - monthly releases and the release listing (scratch `gapki/monthly/`, `gapki/listing/`).

**Licence and copyright**
- gapki.id: none of the saved GAPKI pages states a copyright, licence or terms of use.
- Kontan: «2026 © Kontan.co.id All rights reserved».
- Investor.id: «Copyright © 2026 Investor.id».
- Iconomics: «© Copyright ICONOMICS. All Rights Reserved.»
- InfoSawit reports were not used. Their notice reads «Dilarang keras mengambil konten, melakukan crawling atau pengindeksan otomatis untuk AI di situs web ini tanpa izin tertulis dari InfoSAWIT.»

**Conflicts between GAPKI releases** (the CSV holds the newer figure)

| Year | Item | Earlier statement | Newer statement (CSV) |
|---|---|---|---|
| 2021 | exports | 34,2 juta ton (28 Jan 2022), with coverage stated (below) | 33,674 juta ton (25 Jan 2023), coverage not stated |
| 2022 | domestic | 20,968 juta ton (25 Jan 2023) | 21,24 juta ton (27 Feb 2024) |
| 2022 | biodiesel | 8,842 juta ton (25 Jan 2023) | 9,048 juta ton (27 Feb 2024) |
| 2022 | exports | 30,803 juta ton, «Ekspor» (25 Jan 2023) | 33,15 juta ton, «Ekspor produk CPO dan PKO» (27 Feb 2024) |
| 2023 | domestic | 23,13 juta ton (27 Feb 2024) | 23.213 ribu ton (6 Mar 2025) |

Figures that agree:
- 2021 production 46,888 and domestic 18,422 juta ton, in both the 2022 and 2023 releases.
- 2022 production 46,729 (2023 release) and 46,73 (2024 release); the CSV keeps 46729000.
- 2023 biodiesel 10,65 juta and 10.647 ribu ton.
- 2023 exports 32,21 juta and 32.215 ribu ton.
- 2024, all four items, in the 6 Mar 2025 and March 2026 releases.

**What each item covers, in GAPKI's words**
- **Exports.** Only the 28 Jan 2022 release lists what its total covers:
  - «Ekspor produk minyak sawit Indonesia 2021 yang mencakup CPO, olahan CPO, PKO, oleokimia (termasuk dengan kode HS 2905, 2915, 3401 dan 3823) dan biodiesel (kode HS 3826) mencapai 34,2 juta ton».
  - That 34,2 figure is not the one in the CSV.
- Later releases word their export totals differently, so the export rows may not share one scope:
  - 25 Jan 2023: «Ekspor».
  - 27 Feb 2024: «Ekspor produk CPO dan PKO», followed by «Sementara itu ekspor untuk biodiesel dan oleokimia mengalami kenaikan masing-masing sebesar 29 ribu ton dan 395 ribu ton.»
  - 6 Mar 2025: «ekspor», with the value sentence «Penurunan nilai ekspor terjadi untuk semua jenis produk kecuali oleokimia».
  - 13 Mar 2026: «Total ekspor», naming «minyak sawit olahan», «olahan minyak inti sawit», «oleokimia» and «CPO», with no mention of biodiesel.
  - The word «laurat» (lauric) does not appear; the palm kernel part is called PKO, «olahan PKO» or «olahan minyak inti sawit».
- **Domestic.**
  - 25 Jan 2023: «Konsumsi dalam negeri tahun 2022 secara total», with parts «industri pangan», «industri oleokimia» and biodiesel.
  - 6 Mar 2025: «secara total konsumsi», after food, oleochemical and biodiesel figures; its monthly figure is «Total konsumsi CPO dan PKO».
  - March 2026: «total konsumsi dalam negeri».
- **Biodiesel.** Wordings: «Konsumsi untuk biodiesel», «konsumsi untuk biodiesel» and «konsumsi biodiesel». In every release it is a category of domestic consumption, beside food and oleochemicals.
- **Production.** CPO only. GAPKI's PKO figures, not in the CSV:
  - 2022: 4,52 juta ton;
  - 2023: 4,77 juta ton;
  - 2024: 4.598 ribu ton, restated in March 2026 as «4,598 ribu ton» on GAPKI's page and «4,598.000 ton» in Kontan;
  - 2025: 4.893 ribu ton.

**Gaps and caveats**
- No year-item is missing (20 of 20).
- 2023 production is GAPKI's estimate: «Produksi CPO tahun 2023 diperkirakan mencapai 50,07 juta ton». No later release restates CPO alone for 2023. The 6 Mar 2025 release gives only CPO and PKO combined (54.844 ribu ton).
- The 2021 biodiesel figure (7,342 juta ton) first appears as a restatement in the 25 Jan 2023 release; the 28 Jan 2022 release gives only a growth rate.
- Kontan's 15 Mar 2026 article writes the executive director's name as "Mukri Sardjono"; GAPKI's page has Mukti Sardjono.

---

## bps_rice_regency.csv

BPS rice (paddy) harvested area and production by regency and city, from the area-sampling survey (Survei Kerangka Sampel Area, KSA) with crop-cutting (Ubinan) for yields.

**Columns**
- `province`: as BPS writes it.
  - 2022 rows for Merauke, Boven Digoel, Nabire and Jayawijaya say "Papua", because their only 2022 source is the pre-split Papua release.
  - Later years use "Papua Selatan", "Papua Tengah" or "Papua Pegunungan".
- `regency`: without "Kabupaten"/"Kab."; cities keep "Kota" (Kota Palangka Raya).
- `year`.
- `production_t`: tonnes of dry unhusked grain (gabah kering giling, GKG).
- `harvested_ha`: hectares.
- `source_url`, `saved_copy`.
- `table`: the table and, for PDFs, which column holds the year.
- `quote`:
  - for a BPS statistics-table page, the row as extracted from the table data embedded in the saved page: name | region code | harvested area (ha) | yield (ku/ha) | production (t);
  - for a PDF, the harvested-area row, then ` || `, then the production row, as `pdftotext -layout` prints them. In every PDF quote the year's figure is the second number of each row (the columns are the earlier year, this year, the change, and the change in %).

**Coverage.**
- Kalimantan Tengah: all 14 units (13 regencies and Kota Palangka Raya), 2018–2025.
- The 28 regencies of the pre-2022 Papua province, 2022–2025.
- Kota Jayapura is a city and is not in the CSV, because F-3's Merauke control names regencies. Its figures are in the saved Papua statistics tables (`simdasi/papua_2022.html` to `papua_2025.html`, row "Kota Jayapura", code 9471000) and in the Papua 2022 and 2025 releases.

**Sources** (all Badan Pusat Statistik and its provincial offices; saved under scratch `bps_rice/`)
- **BPS statistics tables (SIMDASI)**, «Luas Panen, Produktivitas, dan Produksi Padi Menurut Kabupaten/Kota di Provinsi ...», one page per year (`?year=`). 119 rows cite these.
  - Kalimantan Tengah 2018–2025: https://kalteng.bps.go.id/id/statistics-table/3/WmpaNk1YbGFjR0pOUjBKYWFIQlBSU3MwVHpOVWR6MDkjMw==/luas-panen--produktivitas--dan-produksi-padi-menurut-kabupaten-kota.html?year=YYYY
  - Papua 2022–2025: the same table on papua.bps.go.id.
  - Papua Selatan, Papua Tengah and Papua Pegunungan 2022–2025: the same table on www.bps.go.id, with the province code (9500, 9600, 9700) appended to the table id.
  - Change logs, as the pages print them:
    - 2020: «Data luas panen, produktivitas, dan produksi padi tahun 2020 berubah dari angka sementara menjadi angka final»;
    - 2021: «Update data 2021 dari angka sementara menjadi angka final/angka tetap»;
    - 2022: «Perubahan dari Angka Sementara menjadi Angka Tetap»;
    - 2023: «dari ASEM ke ATAP»;
    - 2025: «perubahan pembulatan dan decimal separator».
- **Press releases (Berita Resmi Statistik)** used for the 30 PDF rows:
  - Kalimantan Tengah 2025 (Angka Tetap), No. 11/02/Th. XX, 2 Feb 2026, `kalteng/brs_168277_kalteng_2025_atap.pdf`;
  - Papua 2022 (Angka Tetap), No. 18/03/94/Th. V, 15 Mar 2023, `papua/brs_62970_papua_2022_atap.pdf`, with all 29 units of the pre-split province;
  - Papua 2025 (Angka Tetap), No. 39/02/94/Th.XXIX, 2 Feb 2026, `papua/brs_168289_papua_2025_atap.pdf`;
  - Papua Tengah 2025 (Angka Tetap), No. 42/02/94 Th. XXIX, 2 Feb 2026, `papuatengah/brs_174843_papuatengah_2025_atap.pdf`.
- **Publications used for PDF rows:**
  - «Luas Panen dan Produksi Padi Provinsi Papua Selatan 2025» (31 Aug 2026), `papuaselatan/pub_2025_LPPP_PapuaSelatan_2025.pdf`;
  - «Luas Panen dan Produksi Padi di Provinsi Papua Pegunungan 2025» (31 Aug 2026), `papuapegunungan/pub_2025_LPPP_PapuaPegunungan_2025.pdf`.
- **Checked against, not cited:**
  - other releases and publications (Kalimantan Tengah 2018, 2019, 2021, 2022, 2023 releases; Kalimantan Tengah 2020, 2022, 2023, 2024, 2025 publications; Papua 2022 publication; Papua Selatan 2023, 2024 and 2025 releases);
  - the image-only publications (2020, 2022 and 2023 Kalimantan Tengah; 2022 Papua), which were read by eye and checked against an OCR.
- Every source's URL, release number and date: scratch `bps_rice/NOTES.md`. Every source's value for each regency-year: `forest-inputs-derived/comparison.json` in the same scratch folder.

**Licence and copyright**
- BPS terms of use: see bps_oil_palm.csv above. Same page, saved as scratch `bps_rice/terms/bps_term-of-use.html`.
- Publication copyright pages:
  - «Dilarang mereproduksi dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan komersial tanpa izin tertulis dari Badan Pusat Statistik» (Kalimantan Tengah 2025, Papua Selatan 2025, Papua Pegunungan 2025);
  - «Dilarang mengumumkan, mendistribusikan, mengomunikasikan, dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan komersial tanpa izin tertulis dari Badan Pusat Statistik» (Papua 2022).

**Method and unit, in BPS's words**
- Statistics tables, source line:
  - 2018–2020: «BPS, Survei Kerangka Sampel Area (KSA)/BPS-Statistics Indonesia, Area Sampling Frame (ASF) Survey»;
  - 2021–2022: «BPS, Survei Kerangka Sampel Area (KSA) & Survei Ubinan»;
  - 2023 and 2024 name no method;
  - 2025: as 2021–2022.
- Unit note: «Kualitas produksi gabah kering giling (GKG)/The production form is dry unhusked paddy».
- Papua releases: «Estimasi angka produktivitas padi diperoleh dari Survei Ubinan. Sejak 2018, BPS menggunakan hasil Survei KSA dalam penentuan sampel ubinan.»
- Papua 2022 publication, p. 27: «Survei KSA dilaksanakan hanya disebagian wilayah Provinsi Papua yaitu di tiga belas Kabupaten/Kota.»
  - Its Tabel 27 lists KSA segments in December 2022: Merauke 49, Jayawijaya 14, Jayapura 22, Nabire 12, Mimika 4, Boven Digoel 2, Mappi 2, Yahukimo 1, Pegunungan Bintang 2, Sarmi 7, Keerom 11, Waropen 8, Kota Jayapura 2.
  - All other units have none.
- No source says the Papua figures come from anything other than KSA and Ubinan.

**Revisions**
- **2018 was recalculated by BPS in 2020.**
  - The Kalimantan Tengah 2019 release (2 Mar 2020) explains it: «Dengan menggunakan informasi luas lahan baku sawah tersebut, perhitungan ulang dilakukan untuk luas panen dan produksi padi 2018.»
  - The first 2018 release (1 Nov 2018, January–September actual plus October–December potential) printed, for example:
    - Kapuas: 116 538 ha and 478 898 t;
    - Pulang Pisau: 25 782 ha and 83 354 t.
  - The CSV uses the recalculated figures: Kapuas 79340.64 ha and 305183.68 t; Pulang Pisau 19145.61 ha and 62279.04 t.
- No later re-benchmarking of past regency figures was found. The newest document for each year prints the same figures as the statistics table, exactly or rounded.

**Rows where the newest document prints the same figure rounded** (the CSV keeps the decimals)
- **All 2025 rows of Kalimantan Tengah.** The 2025 statistics table (updated 12 Feb 2026) and the 2025 publication (3 Sep 2026) print whole numbers; for example, Kapuas 2025 is `34.740` ha and `115.188` t. The CSV keeps 34739.83 ha and 115188.17 t from the 2 Feb 2026 release.
- **2025 rows of Papua and Papua Tengah.** The 2025 statistics tables print whole numbers; the releases print decimals.
- **Kota Palangka Raya 2024.** 0.15 ha and 0.48 t (statistics table and 2025 release); the 2024 publication prints `~0` and the 2025 publication `-`.
- **Biak Numfor 2025.** 0.37 ha and 1.62 t (Papua 2025 release); the 2025 table prints `–` ha and `2,00` t.
- **Boven Digoel 2025.** 0.11 ha and 0.49 t (Papua Selatan 2025 release and publication); the 2025 table prints `–`.

**Conflicts and misprints** (none changes a CSV value)
- Kalimantan Tengah 2025 publication, Lampiran 6 (p. 68). Its production figures appear in no other table, including the same book's monthly tables (Lampiran 4 and 5):
  - Kapuas 2024: 174.245; 2025: 134.318;
  - Pulang Pisau 2024: 117.028; 2025: 100.882.
  - Lampiran 4 and 5, the 2025 release and the statistics tables give Kapuas 149.428 and 115.188, and Pulang Pisau 100.361 and 86.514.
  - Lampiran 6 was not used.
- The same publication, Lampiran 4, prints Katingan 2024 production as «4.0081». Every other source has 40.081(,48).
- Boven Digoel and Mappi 2023: the 2023 Papua Selatan release printed `0,00` ha and `0,00` t; newer sources print `–`. Both are left out as gaps.
- Papua Selatan, Papua Tengah and Papua Pegunungan 2022 statistics tables print `–` for every regency, with the note «Data masih bergabung dengan Provinsi Papua/The data were included in Papua Province». The Papua Selatan 2023 release notes for its 2022 column: «Data tidak dapat dibandingkan karena ada pembentukan provinsi baru berdasarkan UU No. 14-16 tahun 2022 tentang Pembentukan Provinsi Papua Selatan, Papua Tengah, dan Papua Pegunungan».
- The 2022 figures for Merauke, Boven Digoel, Nabire and Jayawijaya exist only as whole numbers (Papua 2022 release and publication).

**Gaps** (regency-years left out because BPS prints `–`, `-`, `0` or `0,00`; in the statistics tables `–` means «Tidak ada atau nol»)
- Kalimantan Tengah: Kota Palangka Raya 2020.
- Papua:
  - Kepulauan Yapen 2022, 2023;
  - Biak Numfor 2022, 2023, 2024;
  - Supiori 2022, 2023, 2025;
  - Mamberamo Raya 2022–2025.
- Papua Selatan:
  - Boven Digoel 2023;
  - Mappi 2022, 2023, 2024;
  - Asmat 2022–2025.
- Papua Tengah:
  - Mimika 2022, 2023;
  - Puncak Jaya, Paniai, Puncak, Dogiyai, Intan Jaya and Deiyai, 2022–2025.
- Papua Pegunungan: every regency except Jayawijaya, 2022–2025 (Pegunungan Bintang, Yahukimo, Tolikara, Mamberamo Tengah, Yalimo, Lanny Jaya, Nduga).
- In total, 75 regency-years.
- Kapuas and Pulang Pisau have every year 2018–2025. Merauke has 2022, 2023, 2024 and 2025.

**Spellings.**
- The CSV uses one name per unit.
- BPS variants seen:
  - "Palangka Raya" without "Kota";
  - "[9501] MERAUKE";
  - "Kabupaten Mimika";
  - "Kotawaringin TImur";
  - "Ka ngan" for Katingan in one PDF's text layer.

**Not checked:**
- the 2023 figures for Papua's nine units, Nabire and Jayawijaya rest on the statistics table alone;
- the 2025 figures for Papua and Papua Tengah were not compared with their August–September 2026 publications, which were not downloaded.

---

## trase_deforestation.csv

Trase's yearly tables of TheTreeMap (Nusantara Atlas) data for Indonesia.

**Columns**

| Column | Meaning |
|---|---|
| `series` | `palm` = «Indonesia - Annual palm deforestation (industrial)», 2001–2025; `pulpwood` = «Indonesia - Deforestation for planted pulpwood», 2001–2024; `total` = «Indonesia - Deforestation», 2001–2025 |
| `unit` | `Indonesia` for Trase's country table. For rows from Trase's province tables, the island group Trase gives in its `parent_region` column, in title case: Sumatera, Jawa, Kalimantan, Sulawesi, Maluku, Nusa Tenggara (which includes Bali), Papua |
| `year` | the year |
| `ha` | hectares, exactly as in Trase's file, including all printed digits, e.g. `204610.04551299114` |
| `source_url` | the CSV file Trase links from the dataset page |
| `saved_copy` | the saved CSV file |
| `quote` | the source line, verbatim |
| `region` | added column: Trase's own region name (`INDONESIA`, or the province, e.g. `KALIMANTAN TENGAH`) |

- **Trase publishes no island totals.** Its province tables (38 provinces on current boundaries, the four Papua provinces of 2022 included) name each province's island group.
- No island total was computed here. `rv_tables.py` sums rows by `unit` (C3-1's `pivot_table(..., aggfunc="sum")`), so its "Kalimantan" figure will be the sum of KALIMANTAN BARAT, TENGAH, SELATAN, TIMUR and UTARA.
- The `Indonesia` rows come only from the country table, never from summed provinces.
- C7-2 reads `series == "palm"` with `unit == "Indonesia"`.

**Sources**

| Series | Dataset page | Data last updated (page) | Files used |
|---|---|---|---|
| palm | https://trase.earth/open-data/datasets/spatial-metrics-indonesia-palm-oil-palm-oil-deforestation-annual | «Data last updated: 9 Oct 2026»; «Years available: 2001-2025» | `https://resources.trase.earth/20261021/data/spatial-metrics/spatial-metrics-indonesia-palm-oil-palm_oil_deforestation_annual_country.csv` and `..._province.csv` |
| pulpwood | https://trase.earth/open-data/datasets/spatial-metrics-indonesia-wood-pulp-annual-woodpulp-deforestation | «Data last updated: 5 Dec 2025»; «Years available: 2001-2024» | `.../spatial-metrics-indonesia-wood-pulp-annual_woodpulp_deforestation_country.csv` and `..._province.csv` |
| total | https://trase.earth/open-data/datasets/spatial-metrics-indonesia-territorial-deforestation | «Data last updated: 9 Oct 2026»; «Years available: 2001-2025» | `.../spatial-metrics-indonesia-territorial_deforestation_country.csv` and `..._province.csv` |

- The CSV files were downloaded on 28 Oct 2026 (folder `20261021` in Trase's resource URLs; no account needed) and saved under scratch `trase/`. The kabupaten files were also downloaded but are not used.
- The dataset pages are the research copies, saved the same day:
  - `causes/drivers/trase_ds_palm_deforestation_annual.html`;
  - `trase_ds_pulp_deforestation.html`;
  - `trase_ds_territorial_deforestation.html`.

**Definitions** (from the dataset pages)
- palm: «Annual deforestation for industrial oil palm measures the forest area cleared for oil palm plantations in the target year, following the definition of rapid forest conversion to industrial oil palm in Gaveau et al. (2022).»
- pulpwood: «This metric represents total deforestation for conversion to pulpwood plantations in a single year, per concession. A subset of the annual deforestation metric, it is restricted to only those areas identified as natural forest one year before the target year and consistent with patterns of expansion of pulpwood plantations in the target year, according to the classification of Gaveau et al. (2022).»
- total: «This metric represents the total deforestation of forests occurring in a single year (Gaveau et al., 2022; The TreeMap, 2026). To calculate territorial deforestation, Gaveau et al. (2022) combine primary forest in 2000 as identified by Margono et al. (2014) and the global forest change data developed at the University of Maryland (Hansen et al., 2013).»
- Sources named on the pages: «Nusantara Atlas (Gaveau et al., 2022; The TreeMap, 2026)» for palm and total; «(Gaveau et al., 2022; The TreeMap, 2025)» for pulpwood.
- "How to cite":
  - palm and total: «Chandra, A., Benedict, J., Kamaluddin, A., Putri, S. M., Suavet, C., Gollnow, F., Biddle, H., Mueller, C., Ribeiro, V., & Heilmayr, R. (2026). Indonesia palm oil supply chain: Data and Methods (2018–2024) (Version 1.2.5) [Dataset]. Trase. https://doi.org/10.48650/0717-AJ12»;
  - pulpwood: «Benedict, J., Chandra, A., Orland, B., ... & Heilmayr, R. (2025). SEI-PCS Indonesia wood pulp supply chain and sustainability metrics (Version 3.2) [Data set]. Trase. https://doi.org/10.48650/RS65-VQ41».

**Licence** (the same wording on each of the three dataset pages)
- «By accessing the Trase platform you have acknowledged and agreed to our Terms of Use.»
- «You may use charts, graphics, maps, and other representations of data on the Trase website, under the Creative Commons CC BY 4.0 license.»
- «If you are using our data for commercial purposes, please get in touch with us at info@trase.earth»
- Terms of use (https://trase.earth/terms-of-use, «Last update: 4th May 2025.», research copy `causes/pledges/trase_terms_of_use.html`):
  - «Licensing is determined for each individual data set. Please refer to the licensing text of each data set for detailed information.»
  - «If using charts, data, information, graphs or maps from Trase, attribution is required. You must clearly attribute the work to the Trase platform and provide a link to https://www.trase.earth or the specific page(s) of our website that the content is drawn from.»
  - «You may not imply that Trase authorises or endorses your use of the data, or use the Trase logo in conjunction with such use.»

**Gaps and notes**
- pulpwood ends in 2024 in Trase's tables; palm and total end in 2025.
- Trase's country files carry `country_iso2` "WO" on the country rows, as published.
- Trase's pages offer older versions only by email: «To access older versions of our datasets, email us at info@trase.earth.»

---

## wb_palm_price.csv

World Bank Commodity Price Data ("Pink Sheet"), annual palm oil price, 2000–2025.

**Columns**

| Column | Meaning |
|---|---|
| `year` | the year (column A of the sheets) |
| `nominal_usd_t` | sheet «Annual Prices (Nominal)», column W, US$ per metric ton |
| `real_2010_usd_t` | sheet «Annual Prices (Real)», column W, real 2010 US$ per metric ton |
| `series_name` | the column header as the sheets give it: «Palm oil» (row 7); the unit row reads «($/mt)» (row 8) |
| `source_url` | the workbook's URL |
| `saved_copy` | the saved workbook |
| `sheet` | the two cells read, e.g. `'Annual Prices (Nominal)'!W74 and 'Annual Prices (Real)'!W74` |

**Source**
- The workbook is `CMO-Historical-Data-Annual.xlsx`, https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Annual.xlsx, saved as scratch `worldbank/CMO-Historical-Data-Annual.xlsx`.
- It is linked as "Annual prices, October 2026 (XLS)" from https://www.worldbank.org/en/research/commodity-markets (saved as `worldbank/wb_commodity_markets.html`).
- The sheets' headings:
  - «World Bank Commodity Price Data (The Pink Sheet)»;
  - «annual prices, 1960 to present, nominal US dollars» and «annual prices, 1960 to present, real 2010 US dollars»;
  - «Updated on September 02, 2026».
- Real prices («Definitions» sheet): «Constant prices are prices which are deflated by the Manufacturers Unit Value Index (MUV).»
- The palm oil series («Description» sheet, cell B31): «Palm oil (Malaysia), from January 2026, RBD, average export price FOB;February-December 2025, Crude, DAP; November 2024-January 2025, 5% Bulk, CIF North West Europe; January 2021 to October 2024, RBD, FOB Malaysia Ports; December 2001 to December 2020, RBD, CIF Rotterdam; previously Malaysia 5%,  c.i.f. N.W. Europe, bulk, nearest forward .»
  - Its sources (cell T31): «S&P Global (formerly Markit Group Limited and earlier IHS Markit Agribusiness UK Ltd); Bloomberg Finance L.P.; ISTA Mielke GmbH, Oil World; US Department of Agriculture; World Bank.»
  - Change note (cell B131): «October 2026: Replacement series for Palm oil from January 2026.»

**Licence**
- Commodity markets page, "Using this Data", links to three pages, saved under scratch `worldbank/`.
- Summary terms of use (https://data.worldbank.org/summary-terms-of-use): «Unless indicated otherwise in the data or indicator metadata, you are free to copy, distribute, adapt, display or include the data in other products for commercial or noncommercial purposes at no cost under a Creative Commons Attribution 4.0 International License, with the additional terms below.»
  - It also says: «You must include attribution for the data you use in the manner indicated in the metadata included with the data.»
- Data access and licensing (https://datacatalog.worldbank.org/public-licenses):
  - «The World Bank Group makes data publicly available according to open data standards and licenses datasets under the Creative Commons Attribution 4.0 International license (CC-BY 4.0).»
  - «CC-BY 4.0, with the additional terms below, is the default license for all Datasets produced by the World Bank itself and distributed as open data».
- The third link, "Terms of use for Datasets", resolved to the World Bank's general site terms page (saved as `wb_terms_of_use_for_datasets.html`).

**Notes**
- **The Cover sheet describes a comparison file.** It reads:
  - «Annual Prices (Real) exact comparison against uploaded CMO-Historical-Data-Annual - Copy.xlsx»;
  - its contents list two sheets the file does not contain: «Comparison Report», described as «Complete list of 9 remaining exact value mismatches, aligned by year and commodity.», and «COMPRICEa», described as «Pivot-source data used by the annual price and index formulas.»
  - The palm oil cells are stored numbers, not formulas.
- **Cross-check.** The October 2026 Pink Sheet PDF (https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Pink-Sheet-October-2026.pdf, dated October 2, 2026, saved as `worldbank/CMO-Pink-Sheet-October-2026.pdf`) prints palm oil annual averages for 2023, 2024 and 2025 as 886, 963 and 1,007 $/mt. These are the same as the workbook's nominal values for those years.
- The PDF has no real-price figures to compare.
- The workbook stores the palm oil prices as whole numbers.

---

## klhk_net.csv

The Ministry of Forestry's net deforestation (*deforestasi netto*), as transcribed and quoted in `docs/forest/research/loss.md` section 1.1. The ministry was KLHK before October 2024 and is Kemenhut since.

**Columns**

| Column | Meaning |
|---|---|
| `year` | the official period's last year (2019–2020 is 2020; a calendar 2024 figure is 2024) |
| `net_ha` | hectares, written out from the quote (1,09 juta = 1090000; 121,1 ribu = 121100) |
| `period` | the period as the source names it |
| `source` | who published the figure, and where it was reported |
| `source_url` | the page or file |
| `saved_copy` | the research copy, under `cases/forest-watch/data/research-2026-10-28/loss/official/`. These two columns are added beyond the five named for this file, so that every row carries its source |
| `quote` | verbatim from the saved copy |
| `cite` | the short credit the page prints for that year under its table of the four records (added 20 November 2026) |

All ten years 2015–2024 are in the note's saved copies; nothing new was searched for. The one exception is 2017, whose source (the ministry's 2018 forest report, saved as `soifo2018_klhk.pdf`) was added on 20 November 2026; L-2 was re-run that day and still gives five of nine steps.

**Rule.**
- Where the ministry restated a period, the CSV takes its newest statement.
- If the newer statement is the same figure rounded, the CSV takes the most precise one.

**Variants and conflicts**

| Year | In CSV | Other figures for the same period |
|---|---|---|
| 2015 (2014–2015) | 1,09 juta ha (Mongabay Indonesia, 29 Jan 2018) | SOIFO 2022: «Deforestation fell to 1.09 million hectares between 2014-2015» (that sentence does not say net) |
| 2017 (2016–2017) | 480,000 ha, from 0.48 million ha (the ministry's *The State of Indonesia's Forests 2018*, chapter 3: «This process shows that over that year, the extent of deforestation stood at 0.48 million hectares»; 0.31 in the forest area and 0.17 outside it). Changed on 20 November 2026 after the source audit | 496.370 ha, the CSV's figure until then, appears only in Mongabay Indonesia, 29 Jan 2018, whose own parts (308.000 + 171.000 ha) sum to 479.000; the same article: «angka deforestasi 497.000 hektar itu hasil analisa periode Juli 2016-Juni 2017» |
| 2019 (2018–2019) | 462.460 ha («deforestasi bersih»; Mongabay Indonesia, 7 Mar 2021) | 462.400 ha (KLHK, April 2020, via Suara Surabaya from Antara: «deforestasi netto pada 2018-2019 ... mencapai 462.400 hektare (ha)», gross 465.500 ha less reforestation 3.100 ha). SOIFO 2022: «470 thousand hectares in 2018-2019» (net or gross not stated) |
| 2021 (2020–2021) | 113.534,3 ha (statistics book 2022, TABEL 1.8, row TOTAL) | SOIFO 2022 Table 2.2 «Net Deforestation ... 113,534.3» agrees. Kontan (26 Jun 2023) and Koran Jakarta (24 Mar 2025): 113,5 ribu ha. SOIFO 2022's own text gives other period labels: «The net deforestation for the period 2021-2022 was 113.5 thousand hectares, showing a modest decline from 115.5 thousand hectares recorded in the previous period (2020-2021).» The same text also says «The deforestation rate in the period 2019-2020 decreased by 75 percent to 115 thousand hectares». The CSV follows the statistics book and SOIFO's Table 2.2 |
| 2022 (2021–2022) | 104,000 ha (JICA seminar slides, Forestry Attaché, May 2024: «Net deforestation in 2021-2022 was 104,000 ha») | Kontan, 26 Jun 2023: gross 119,4 ribu ha less reforestation 15,4 ribu ha. Koran Jakarta, 24 Mar 2025: «104 ribu hektare». These agree |
| 2024 | 175.437,75 ha (Kemenhut statistics book 2024, updated 19 Nov 2025, summary) | Its Tabel 1.2, row «Jumlah»: 175.437,7. Press release SP.031, 20 Mar 2025: «175,4 ribu hektar» (gross 216,2 ribu ha less reforestation 40,8 ribu ha). Deputy minister, 19 Jan 2026 (NU Online): «175.437 hektare». The same figure at different precision |

- Not used: CNBC Indonesia (6 Dec 2025) quotes the minister's «119.092 Ha» for 2020. `loss.md` reads that figure as gross.

**Which months a "year" covers.**
- Until at least 2016–2017 the official year ran July to June (quoted above).
- For 2023 and 2024 the saved sources do not say.
- The sources call 2020–2021 and 2021–2022 periods, and 2023 and 2024 years.

**Licence and copyright** (as printed in the saved copies)
- Kemenhut statistics book 2024: «Hak Cipta © 2025», «Milik Kementerian Kehutanan» and «Dilarang memperbanyak atau memperjualbelikan sebagian atau seluruh isi buku ini tanpa izin tertulis dari penerbit.»
- KLHK statistics book 2022: «Dilarang keras memfotokopi, atau memperbanyak sebagian atau seluruh isi buku ini untuk tujuan komersil tanpa izin tertulis dari Pusat Data dan Informasi KLHK».
- The news pages and the JICA slides were not checked for licence terms. The figures are the ministry's, quoted with attribution.
