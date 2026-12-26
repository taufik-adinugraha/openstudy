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
    assert calls == ["text", "picture"] and set(r["tables"]) == {"ispa", "diare_akut"}
    assert set(r["weeks"]) == set(sk.FIELDS)


def test_each_chart_gives_its_own_week():
    t = "RIAU 12 Data Kasus ISPA s.d M37 Tahun 2025. Sumber: SKDR Tanggal 19 September 2025"
    assert sk.chart_week(t) == {"year": 2025, "week": 37}
    assert sk.chart_week("s.d M53 Tahun 2025. Sumber: SKDR Tanggal 10 Januari 2026") == {"year": 2025, "week": 53}
    assert sk.chart_week("Minggu 16) di tahun 2023") is None


def test_tables_are_placed_by_their_own_week_not_the_label(monkeypatch, tmp_path):
    import json

    import hh_common as c
    import hh_score as S
    monkeypatch.setattr(c, "UNREAD", tmp_path / "unread")
    monkeypatch.setattr(S, "DER", tmp_path)
    monkeypatch.setattr(S, "HEALTH_INPUTS", tmp_path / "hi.json")
    monkeypatch.setattr(S, "state", lambda: {"step": 5})
    (tmp_path / "hi.json").write_text("{}")
    (tmp_path / "unread" / "skdr").mkdir(parents=True)
    weeks = {}
    for key, wk, val in (("2025-M37", (2025, 37), 1), ("2025-M38", (2025, 37), 2), ("2026-M01", (2025, 53), 3),
                         ("2026-M02", (2026, 1), 4), ("2026-M03", None, 5)):
        w = {"ispa": {"year": wk[0], "week": wk[1]} if wk else None}
        (tmp_path / "unread" / "skdr" / f"{key}.json").write_text(json.dumps(
            {"report": key, "tables": {"ispa": {"provinces": {"14": val}}}, "verdicts": {"ispa": "pass"}, "weeks": w}))
        weeks[key] = {"year": int(key[:4]), "report": int(key[6:]), "weeks": w, "readable": {"ispa": True}}
    (tmp_path / "skdr_weeks.json").write_text(json.dumps(weeks))
    assert S.availability("ispa") == {2025: {38, 54}, 2026: {2}}
    ytd = S.skdr_counts("ispa")
    assert ytd == {2025: {38: {"14": 2}, 54: {"14": 3}}, 2026: {2: {"14": 4}}}       # M38 fits its week; M37 does not


# ── totals drawn on the summary chart ────────────────────────────────────────────────────────────────────────
def test_a_total_needs_two_equal_readings_and_a_clear_label(monkeypatch, tmp_path):
    def page(ispa, dengue="539,040"):
        return [word("ISPA", 50, 100), word(ispa, 300, 101), word("Suspek", 20, 120), word("Dengue", 60, 120),
                word(dengue, 280, 121), word("Suspek", 20, 140), word("Tetnus", 60, 140), word("1", 200, 141)]
    reads = iter([page("9,876,543"), page("9,876,543"), page("9,376,543"), page("9,876,548", "589,040"),
                  page("9", "589,040")])
    monkeypatch.setattr(sk, "ocr_box", lambda *a, **k: next(reads))
    assert sk.picture_totals(tmp_path / "x.pdf", 1, tmp_path) == {"ispa": 9876543, "dengue": 539040}
    assert sk.match_name("SULAWESITENGAR", {"SULAWESITENGAH": "72", "SULAWESITENGGARA": "74"})[0] is None
