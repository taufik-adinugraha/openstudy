"""Synthetic tests of the readers: the WebAPI decoder, the held-out guard, the BRS parser (each table layout seen in
the 2011-2026 releases, with BPS's print slips), the SSGI row reader and the key's absence from kept URLs. Every
number here is made up; no network call is made.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import revamp_brs as rb  # noqa: E402
import revamp_bps as bps  # noqa: E402
import revamp_common as rc  # noqa: E402


# ── held-out guard ───────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("var,th", [(621, 126), (619, "125;126"), (624, "126"), (622, None), (623, [125, 126]),
                                    (621, "120:126")])
def test_guard_refuses_held_out(var, th):
    with pytest.raises(PermissionError):
        rc.held_out_guard(var, th)


@pytest.mark.parametrize("var,th", [(621, 125), (621, 124), (184, 126), (185, 126), (1, 126)])
def test_guard_allows_the_rest(var, th):
    rc.held_out_guard(var, th)


@pytest.mark.parametrize("title", ["Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2026",
                                   "Penghitungan dan Analisis Kemiskinan Makro di Indonesia Tahun 2026"])
def test_guard_refuses_held_out_books(title):
    with pytest.raises(PermissionError):
        rc.held_out_guard(text=title)


def test_guard_allows_older_books_and_the_brs():
    rc.held_out_guard(text="Penghitungan dan Analisis Kemiskinan Makro di Indonesia Tahun 2025")
    rc.held_out_guard(text="Persentase Penduduk Miskin Maret 2026 turun menjadi 8,07 persen.")


def test_get_refuses_before_sending(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise AssertionError("a request was sent")
    monkeypatch.setattr(bps, "_open", boom)
    monkeypatch.setattr(bps, "_key", lambda: "SECRET")
    with pytest.raises(PermissionError):
        bps.get("list/model/data/lang/ind/domain/0000/var/621/th/126", tmp_path / "x.json")
    with pytest.raises(PermissionError):
        bps.data(619, 2026)


def test_kept_urls_never_carry_the_key(monkeypatch, tmp_path):
    body = json.dumps({"status": "OK", "data": [{}]}).encode()
    seen = []
    monkeypatch.setattr(bps, "_open", lambda url, timeout=180: seen.append(url) or body)
    monkeypatch.setattr(bps, "_key", lambda: "SECRETKEY123")
    monkeypatch.setattr(rc, "BPS_PAUSE_S", 0.0)
    bps.get("list/model/subject/lang/ind/domain/0000", tmp_path / "s.json")
    assert "SECRETKEY123" in seen[0]
    man = (tmp_path / "manifest.json").read_text()
    assert "SECRETKEY123" not in man and "<BPS_API_KEY>" in man
    with pytest.raises(RuntimeError):
        rc.add_to_manifest(tmp_path, "s.json", "https://x/key/abc/", "now")


# ── WebAPI decoder ───────────────────────────────────────────────────────────────────────────────────────────────
def test_decode_keys():
    j = {"var": [{"val": 207, "label": "x"}], "vervar": [{"val": 1, "label": "size"}, {"val": 12, "label": "a"}],
         "turvar": [{"val": 446, "label": "Rumah Tangga Miskin"}, {"val": 447, "label": "Rumah Tangga Tidak Miskin"}],
         "tahun": [{"val": 125, "label": "2025"}], "turtahun": [{"val": 61, "label": "Semester 1 (Maret)"}],
         "datacontent": {"120744612561": 4.72, "1220744712561": 30.0}}
    d = {(c["vervar"], c["turvar"]): c["value"] for c in bps.decode(j)}
    assert d == {("1", "446"): 4.72, ("12", "447"): 30.0}


def test_release_rounds():
    assert bps.round_of_release({"title": "Persentase Penduduk Miskin Maret 2026 turun menjadi 8,07 persen."}) == \
        (2026, 3)
    assert bps.round_of_release({"title": "Profil Kemiskinan Di Indonesia September 2016"}) == (2016, 9)
    assert bps.round_of_release({"title": "Gini ratio Maret 2025 tercatat sebesar 0,375"}) is None
    assert bps.round_of_release({"title": "Indeks Pembangunan Manusia (IPM) Indonesia tahun 2025"}) is None


# ── numbers as BPS prints them ───────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("line,want", [
    ("10 652,65 17 371,09", ["10652,65", "17371,09"]),
    ("410 414         420 324", ["410414", "420324"]),
    ("1. 684,90       1 797,32", ["1684,90", "1797,32"]),
    ("2 265,75       2,725,91", ["2265,75", "2725,91"]),
    ("10 144.37      16 310,44", ["10144,37", "16310,44"]),
    ("7.73    13.96", ["7,73", "13,96"]),
    ("669.235    4,62    3.091.866", ["669235", "4,62", "3091866"]),
    ("–     –     3,57", ["–", "–", "3,57"]),
])
def test_split_numbers_and_canon(line, want):
    assert [rb.canon(t) for t in rb.split_numbers(line)] == want


def test_slip_flags():
    assert rb.dot_typo("7.73") and not rb.dot_typo("1.128,06") and not rb.dot_typo("669.235")
    assert rb.comma_typo("2,725,91") and not rb.comma_typo("1,268")


@pytest.mark.parametrize("name,code", [("Aceh", "11"), ("Kep. Bangka Belitung", "19"), ("Kep, Bangka Belitung", "19"),
                                       ("Kepulauan Riau", "21"), ("DI Yogyakarta", "34"), ("Papua Barat Daya", "92"),
                                       ("Papua", "94"), ("Sumut", "12"), ("NTT", "53"), ("Indonesia", "99"),
                                       ("Atlantis", None)])
def test_province_code(name, code):
    assert rb.province_code(name) == code


# ── BRS layouts ──────────────────────────────────────────────────────────────────────────────────────────────────
OLD_NATIONAL = """
                       Perkotaan
                       Maret 2010                  11,10                  9,87
                       Maret 2011                  11,05                  9,23
                       Perdesaan
                       Maret 2011                  18,97                  15,72
                       Kota+Desa
                       Maret 2011                  30,02                  12,49
Maret 2011 adalah sebesar Rp2.875.235,00/bulan, naik sebesar 2,56 persen dibanding
            Perkotaan
            Maret 2011                   177 342                  75 674              253 016
            Perdesaan
            Maret 2011                   165 211                  48 184              213.395
            Kota+Desa
            Maret 2011                   171 834                  61 906              233.740
          Indeks Kedalaman Kemiskinan (P1)
          Maret 2011                              1,52            2,63      2,08
          Indeks Keparahan Kemiskinan (P2)
          Maret 2011                              0,39            0,70      0,55
"""


def test_national_old_layout():
    rows = {(r["var"], r["area"]): r["printed"] for r in rb.national(OLD_NATIONAL, (2011, 3))}
    assert rows[("count_million", "urban")] == "11,05" and rows[("p0", "total")] == "12,49"
    assert rows[("line", "rural")] == "213395" and rows[("line_food", "total")] == "171834"
    assert rows[("P1", "total")] == "2,08" and rows[("P2", "urban")] == "0,39"
    assert len(rows) == 6 + 9 + 6                                   # the prose sentence adds no row
    assert rows[("count_million", "total")] == "30,02"


def test_national_footnote_marks_and_household_line():
    t = """
                        Perkotaan
                        Maret 2014**)                   10,51                  8,34
     Total
     Maret 2026                                  669.235                         4,62                           3.091.866
"""
    rows = {(r["var"], r["area"]): r["printed"] for r in rb.national(t, (2014, 3))}
    assert rows == {("count_million", "urban"): "10,51", ("p0", "urban"): "8,34"}
    rows = {(r["var"], r["area"]): r["printed"] for r in rb.national(t, (2026, 3))}
    assert rows == {("hh_line_per_person", "total"): "669235", ("hh_size", "total"): "4,62",
                    ("hh_line", "total"): "3091866"}


COMBINED = """
                                    Jumlah Penduduk Miskin (000)                    Persentase Penduduk Miskin (%)
Kode             Provinsi       Perkotaan       Perdesaan      Perkotaan+Perdesaan    Perkotaan    Perdesaan  Total
                                    Sep’14        Mar’15          Sep’14        Mar’15          Sep’14       Mar’15      Sep’14     Mar’15    Sep’14      Mar’15      Sep’14      Mar’15
 11    Aceh                          158,04             157,57      679,38            694,01       837,42      851,58     11,36      11,13     19,19       19,44       16,98      17,08
 31    DKI Jakarta                   412,79             398,92             –               –       412,79      398,92      4,09        3,93           –           –     4,09       3,93
 12    Sumut                         667,47             699,30      693,13            764,37     1 360,60     1 463,67     9,81      10,16      9,89       10,89        9,85      10,53
"""


def test_province_combined_layout():
    rows, lay = rb.province_rows(COMBINED, (2015, 3))
    d = {(r["prov"], r["var"], r["area"]): r["printed"] for r in rows}
    assert d[("11", "count_thousand", "total")] == "851,58" and d[("11", "p0", "rural")] == "19,44"
    assert d[("31", "count_thousand", "rural")] == "–" and d[("12", "count_thousand", "total")] == "1463,67"
    assert lay[0]["header_rounds"][-1] == "2015-03"
    rows_prev, _ = rb.province_rows(COMBINED, (2014, 9))
    assert {(r["prov"], r["var"], r["area"]): r["printed"] for r in rows_prev}[("11", "p0", "total")] == "16,98"


SEPARATE = """
     Tabel 7        Jumlah Penduduk Miskin Menurut Provinsi, September 2025 dan Maret 2026
                                                                           Jumlah Penduduk Miskin (ribu)
                                            Sep’25            Mar’26           Sep’25         Mar’26          Sep’25             Mar’26
        1. Aceh                              168,77            173,56           534,56             540,22      703,33             713,78
           Kepulauan Bangka
        9.                                   31,09             30,40         37,60              39,55       68,69               69,95
           Belitung
       11. DKI Jakarta                       439,12            432,62                  –                 –     439,12             432,62
     Tabel 9        Garis Kemiskinan per Kapita Menurut Provinsi dan Daerah, September 2025 dan
                                             Sep’25           Mar’26           Sep’25          Mar’26          Sep’25             Mar’26
        1. Aceh                              756.201          783.774           693.085         719.868        715.103            742.464
"""


def test_province_separate_tables_and_wrapped_name():
    rows, _ = rb.province_rows(SEPARATE, (2026, 3))
    d = {(r["prov"], r["var"], r["area"]): r["printed"] for r in rows}
    assert d[("11", "count_thousand", "total")] == "713,78"
    assert d[("19", "count_thousand", "urban")] == "30,40"
    assert d[("31", "count_thousand", "rural")] == "–"
    assert d[("11", "line", "total")] == "742464"


def test_jakarta_blank_rural_cells():
    t = COMBINED.splitlines()[:5] + [
        " 31   DKI Jakarta        373,12         372,26                                     373,12           372,26"
        "      3,57      3,55                                     3,57            3,55"]
    rows, _ = rb.province_rows("\n".join(t), (2015, 3))
    d = {(r["prov"], r["var"], r["area"]): r["printed"] for r in rows}
    assert d[("31", "count_thousand", "total")] == "372,26" and d[("31", "p0", "rural")] == "–"


def test_shares_two_lists():
    t = """
    Tabel 4        Daftar Komoditas yang Memberi Sumbangan Besar terhadap Garis Kemiskinan
     Makanan:                                     73,91         Makanan:                                76,06
     Beras                                        20,52         Beras                                   24,60
    Sumber: Diolah
"""
    s = rb.shares(t, (2026, 3))
    assert {(r["area"], r["item"]): r["printed"] for r in s}[("rural", "Beras")] == "24,60"


# ── SSGI rows ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_ssgi_rows_both_dashes_and_reset():
    import revamp_ssgi as ss
    lines = ["Tabel 4.1 Prevalensi Balita Provinsi Aceh Bermasalah Gizi Berdasarkan Status Gizi",
             "Simeulue            1,0    0,5 - 1,5   2,0   1,0 - 3,0",
             "Balangan              1,0      0,5 – 1,5    2,0   1,0 – 3,0",
             "Tabel 5.1 Proporsi Imunisasi",
             "Other               1,0    0,5 - 1,5"]
    got = [(p, m.group("name").strip(), m.group("est")) for p, i, line, m in ss._rows(lines)]
    assert got == [("Aceh", "Simeulue", "1,0"), ("Aceh", "Balangan", "1,0")]


def test_ssgi_name_rules():
    import revamp_ssgi as ss
    assert ss.strip_kind("Kota Banda Aceh") == ("kota", "BANDA ACEH")
    assert ss.strip_kind("KAB SIMEULUE") == ("kab", "SIMEULUE")
    assert ss.loose("LABUHAN BATU") == ss.loose("LABUHANBATU")


# ── the locks on held-out data ───────────────────────────────────────────────────────────────────────────────────
def test_heldout_steps_refuse_without_the_switch(monkeypatch, tmp_path):
    import revamp_heldout as rh
    monkeypatch.delenv("POVERTY_READ_HELD_OUT", raising=False)
    with pytest.raises(SystemExit):
        rh.unlock()
    monkeypatch.setenv("POVERTY_READ_HELD_OUT", "yes")
    monkeypatch.setattr(rc, "CHECKS", tmp_path)              # no frozen noise floor here
    with pytest.raises(SystemExit):
        rh.unlock()
    (tmp_path / "M3-3-noise-floor.json").write_text("{}")
    rh.unlock()


def test_tables_refuse_a_held_out_file(monkeypatch, tmp_path):
    import revamp_tables as rt
    d = tmp_path / "bps_api" / "var621"
    d.mkdir(parents=True)
    (d / "th126.json").write_text("{}")
    monkeypatch.setattr(rc, "RAW", tmp_path)
    with pytest.raises(PermissionError):
        list(rt._read(621))


def test_previous_round_column_from_the_next_brs():
    """Amendment 1, item 1: a figure its own round's BRS does not print is read from the next BRS's previous-round
    column (here the March column of a September release's line table)."""
    t = """
                                                                  Garis Kemiskinan (Rp/Kapita/Bulan)
    Kode                  Propinsi                Perkotaan                   Perdesaan                Perkotaan+Perdesaan
                                        Mar’15          Sep’15       Mar’15          Sep’15        Mar’15           Sep’15
     11     Aceh                        410 414         420 324     382 117          394 419      390 150          401 773
"""
    rows, _ = rb.province_rows(t, (2015, 3))
    d = {(r["prov"], r["var"], r["area"]): r["printed"] for r in rows}
    assert d == {("11", "line", "urban"): "410414", ("11", "line", "rural"): "382117", ("11", "line", "total"): "390150"}
