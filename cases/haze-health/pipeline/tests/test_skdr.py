"""The SKDR reader on made-up word boxes: label-value pairing by row, split labels, the trend chart ignored, national
totals, data weeks, the listing and G-5's one re-read. No report is read."""
from datetime import date

import pytest

import hh_skdr as sk


def word(text, x0, y0, w=30, h=10):
    return {"text": text, "x0": x0, "x1": x0 + w, "y0": y0, "y1": y0 + h}


def chart(rows, width=1000, trend=True):
    """Labels at x 20.., values after the label, a trend chart's numbers at x 700 on the same rows."""
    out = []
    for i, (label, value) in enumerate(rows):
        y = 100 + 20 * i
        x = 20
        for part in label.split(" "):
            out.append(word(part, x, y))
            x += 35
        out.append(word(value, x + 40, y + 1))
        if trend:
            out.append(word("999,999", 700, y))
    return out, width


def test_province_values_pair_by_row_and_join_split_labels():
    words, width = chart([("JAWA BA RA T", "12,345"), ("KEPULA UAN RIAU", "1,234"), ("PA PUA PEGUNUNGA N", "456"),
                          ("JAKARTA", "7.890"), ("Kasus ISPA", "Tahun")])
    v = sk.province_values(words, width)
    assert v == {"32": 12345, "21": 1234, "97": 456, "31": 7890}


def test_label_without_a_value_on_its_row_is_missing_not_misassigned():
    words, width = chart([("ACEH", "100")])
    words.append(word("BALI", 20, 300))                            # no number on Bali's row
    words.append(word("555", 200, 340))                            # a stray number two rows below
    assert sk.province_values(words, width) == {"11": 100}


def test_national_totals_from_the_summary_bars():
    words = [word("ISPA", 50, 100), word("123,456", 300, 101), word("Kasus", 600, 100), word("ISPA", 640, 100),
             word("Diare", 40, 120), word("Akut", 75, 120), word("45,678", 280, 121),
             word("Gigitan", 10, 140), word("Hewan", 50, 140), word("Penular", 90, 140), word("Rabies", 130, 140),
             word("4,321", 250, 141)]
    assert sk.national_total(words, "ISPA") == 123456
    assert sk.national_total(words, "Diare Akut") == 45678
    assert sk.national_total(words, "Gigitan Hewan Penular Rabies") == 4321
    assert sk.national_total(words, "Pnemonia") is None


@pytest.mark.parametrize("text,want", [
    ("Data s.d M45 (2 s.d. 8 November 2025) per tanggal", (45, date(2025, 11, 2), date(2025, 11, 8))),
    ("Data s.d M1 (28 Desember s.d. 3 Januari 2026)", (1, date(2025, 12, 28), date(2026, 1, 3))),
    ("Data s.d M9 (1 s.d 7 Maret 2026)", (9, date(2026, 3, 1), date(2026, 3, 7)))])
def test_data_week(text, want):
    d = sk.data_week(text)
    assert (d["week"], d["start"], d["end"]) == want
    assert sk.data_week("no date here") is None


def test_listing_keeps_weekly_reports_only():
    html = ('<a href="/assets/publikasi/laporan-mingguan-situasi-terkini-penyakit-infem-dan-potensial-klb-wabah-m17'
            '-2025.pdf">a</a><a href="https://surveilans.kemkes.go.id/assets/publikasi/laporan-mingguan-situasi-penyakit'
            '-infem-dan-potensial-klb-wabah-m46-2025.pdf">b</a><a href="/x/laporan-harian-18-desember.pdf">c</a>'
            '<a href="/x/laporan-mingguan-situasi-terkini-penyakit-infem-dan-potensial-klb-wabah-m49-2025.pptx">d</a>')
    reps = sk.list_reports(html)
    assert [(y, n) for y, n, _ in reps] == [(2025, 17), (2025, 46), (2025, 49)]
    assert reps[0][2].startswith("https://surveilans.kemkes.go.id/assets/")


def test_to_int_separators():
    assert sk.to_int("12,345") == 12345 and sk.to_int("12.345") == 12345 and sk.to_int("7") == 7
    assert sk.to_int("M-12") is None and sk.to_int("12,34") is None


def test_g5_report_reads_once_more_then_drops(monkeypatch, tmp_path):
    good = {"provinces": {"11": 600, "12": 400}, "national": 1000}
    bad = {"provinces": {"11": 600}, "national": 1000}
    calls = []

    def fake(pdf, tmp, route="text"):
        calls.append(route)
        if route == "text":
            return {"data_week": None, "tables": {"ispa": good, "diare_akut": bad, "ghpr": bad}}
        return {"data_week": None, "tables": {"ispa": bad, "diare_akut": good, "ghpr": bad}}

    monkeypatch.setattr(sk, "read_report", fake)
    r = sk.g5_report(tmp_path / "x.pdf", tmp_path)
    assert r["verdicts"] == {"ispa": "pass", "diare_akut": "pass (read again)", "ghpr": "fail (dropped)"}
    assert calls == ["text", "ocr"] and set(r["tables"]) == {"ispa", "diare_akut"}
