"""The register's validation and the releases table's join rule, on made-up rows."""
import pytest

import hh_common as c
import hh_register as reg
import hh_releases as rel


def _row(**kw):
    base = {h: "" for h in reg.HEADER}
    base.update(order_id="X-1", province="Riau", bps_prov_code="14", area_level="regency", regency="Kota Pekanbaru",
                bps_code="1471", issuer_level="regency_dinas", start_date="2026-09-01", end_date="2026-09-03",
                end_open="no", levels="PAUD;SD;SMP", mode="PJJ", source_slug="s1",
                source_url="https://example.org/a")
    base.update(kw)
    return base


@pytest.fixture
def sources(tmp_path, monkeypatch):
    part = tmp_path / "part"
    (part / "sources" / "s1").mkdir(parents=True)
    (part / "sources" / "s1" / "meta.txt").write_text("url: https://example.org/a\nsha256: abc\n")
    (part / "sources" / "s1" / "text.txt").write_text("PJJ mulai 1 September 2026 hingga 3 September 2026.")
    (part / "sources" / "s2").mkdir()
    (part / "sources" / "s2" / "meta.txt").write_text("url: https://example.org/b\nsha256: def\n")
    (part / "sources" / "s2" / "text.txt").write_text("Sekolah kembali tatap muka mulai Senin.")
    monkeypatch.setattr(c, "REGISTER", tmp_path)
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "regencies.csv").write_text("bps_code,name,bps_prov_code,province\n1471,Kota Pekanbaru,14,"
                                                      "Riau\n")
    return "part"


def test_validate_accepts_a_good_row(sources):
    v = reg.validate([_row(quote_start="PJJ mulai 1 September 2026",
                           notes='[s2] "kembali tatap muka mulai Senin"')], sources)
    assert v["problems"] == [] and v["quotes_checked"] == 1 and v["cross_source_quotes_checked"] == 1


@pytest.mark.parametrize("kw,problem", [
    (dict(province="Jambi"), "province/code"), (dict(bps_code="6271"), "bps_code"), (dict(mode="closed"), "mode"),
    (dict(levels="SD;College"), "levels"), (dict(start_date="2026-09-05"), "start after end"),
    (dict(end_date="2025-09-05", start_date="2025-09-01"), "outside 2026"),
    (dict(source_url="https://www.antaranews.com/x"), "forbidden"), (dict(source_slug="nope"), "no saved copy"),
    (dict(quote_start="kalimat yang tidak ada"), "not in"), (dict(notes='[s2] "tidak ada di sana"'), "cross-source")])
def test_validate_flags_problems(sources, kw, problem):
    v = reg.validate([_row(**kw)], sources)
    assert any(problem in p[1] for p in v["problems"]), v["problems"]


def test_validate_flags_duplicates(sources):
    v = reg.validate([_row(), _row()], sources)
    assert any("duplicate" in p[1] for p in v["problems"])


def test_hand_set_date_conflicts_are_explained():
    assert all(v for v in reg.DATE_CONFLICTS.values())
    assert not set(reg.DATE_CONFLICTS) & set(k for k, v in reg.NOT_DATE_CONFLICTS.items() if v)


def test_releases_join_only_same_start_and_regency_count():
    rows = [{"id": "a", "window_start": "2026-08-18", "regencies": "63"},
            {"id": "b", "window_start": "2026-08-18", "regencies": "63"},
            {"id": "c", "window_start": "2026-08-18", "regencies": "68"},
            {"id": "d", "window_start": "", "regencies": "63"}]
    j = rel.joinable(rows)
    assert j["a"] == ["b"] and j["c"] == [] and j["d"] == []


def test_releases_table_is_the_research_transcription():
    rows = [dict(zip(rel.COLS, r)) for r in rel.ROWS]
    assert len(rows) == 18 and rows[13]["cumulative_ispa"] == "333470" and rows[13]["regencies"] == "68"
    assert rows[13]["window_start"] == "2026-08-18" and rows[13]["age_0_5"] == "75172"
    assert rel.HEADLINE.startswith("333,470 ISPA cases recorded in 68 regencies")
