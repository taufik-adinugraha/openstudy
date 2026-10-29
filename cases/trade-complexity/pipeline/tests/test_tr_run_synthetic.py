"""End to end on a made-up data tree: every input in the format the fetchers write, then tr_run.main(). Asserts that
every check and measurement writes its record and that no check raises. Every number here is made up.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests
"""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_common as tc  # noqa: E402

RNG = np.random.default_rng(11)
LISTED8 = ["26040000", "72026000", "75011000", "75012000", "75021000", "28332400", "72181000", "85076000", "27011100",
           "27021000", "15111000", "15119020", "15131100", "12010000", "10059099", "10059010", "17011400", "02013000",
           "02023000", "10063099", "10063030", "27101971", "27101972", "25030000", "28070000", "26100000", "85451100",
           "25210000", "25221000", "27040010"]
PARTNERS = {"Tiongkok": ("CN", "CHN"), "Jepang": ("JP", "JPN"), "Amerika Serikat": ("US", "USA"),
            "Singapura": ("SG", "SGP"), "India": ("IN", "IND"), "Malaysia": ("MY", "MYS")}
BACI = {360: "IDN", 156: "CHN", 392: "JPN", 842: "USA", 458: "MYS", 702: "SGP", 699: "IND", 76: "BRA", 704: "VNM",
        764: "THA", 608: "PHL", 490: "S19"}
HS6 = ["260400", "720260", "750110", "750120", "750210", "283324", "721810", "850760", "151110", "151190", "270900",
       "270112", "640399", "620342", "847130", "870323", "010121", "100630", "850440", "940360", "300490", "854231"]
BEC = {"260400": "21", "720260": "22", "750110": "22", "750120": "22", "750210": "22", "283324": "22", "721810": "22",
       "850760": "42", "151110": "22", "151190": "122", "270900": "31", "270112": "31", "640399": "62", "620342": "62",
       "847130": "41", "870323": "51", "010121": "111", "100630": "122", "850440": "42", "940360": "61",
       "300490": "63", "854231": "42"}
SITC = {"260400": "28721", "720260": "67153", "750110": "28422", "750120": "28422", "750210": "68311",
        "283324": "52329", "721810": "67241", "850760": "77812", "151110": "42221", "151190": "42229",
        "270900": "33300", "270112": "32121", "640399": "85148", "620342": "84140", "847130": "75220",
        "870323": "78120", "010121": "00150", "100630": "04230", "850440": "77118", "940360": "82159",
        "300490": "54293", "854231": "77641"}


def _manifest(folder: Path, **kw):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "manifest.json").write_text(json.dumps({"dataset": "synthetic", **kw}))


def _csv(path: Path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


@pytest.fixture()
def tree(tmp_path, monkeypatch):
    I, D, C, Rw = tmp_path / "inputs", tmp_path / "derived", tmp_path / "checks", tmp_path / "raw"
    for name, val in (("INPUTS", I), ("DERIVED", D), ("CHECKS", C), ("RAW", Rw), ("RESEARCH", tmp_path / "research"),
                      ("CASE", tmp_path)):
        monkeypatch.setattr(tc, name, val)
    import tr_check_basket
    import tr_check_complexity
    monkeypatch.setattr(tr_check_basket, "BACI92", D / "baci_hs92")
    monkeypatch.setattr(tr_check_complexity, "CPX", D / "complexity")

    # BPS WebAPI: listed lines by month, chapters by partner
    rows = []
    for flow in ("X", "M"):
        for y in (2023, 2024, 2025, 2026):
            for m in range(1, 13 if y < 2026 else 9):
                for c in LISTED8:
                    rows.append([flow, y, m, c, "line", "PORT", "Tiongkok", round(RNG.uniform(1e5, 1e7), 2),
                                 int(RNG.uniform(1e4, 1e6))])
    (I / "bps_api_codes").mkdir(parents=True)
    with gzip.open(I / "bps_api_codes" / "records.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["flow", "year", "month", "code", "description", "port", "partner", "value_usd", "netweight_kg"])
        w.writerows(rows)
    _manifest(I / "bps_api_codes", retrieved="2026-10-29T00:00:00Z")
    rows = []
    for flow in ("X", "M"):
        for y in (2023, 2024, 2025):
            for ch in [f"{c:02d}" for c in range(1, 98) if c != 77]:
                for p in list(PARTNERS) + [""]:
                    rows.append([flow, y, 0, ch, "chapter", "PORT", p, round(RNG.uniform(1e5, 1e8), 2), 1000])
    (I / "bps_api_chapters").mkdir(parents=True)
    with gzip.open(I / "bps_api_chapters" / "records.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["flow", "year", "month", "code", "description", "port", "partner", "value_usd", "netweight_kg"])
        w.writerows(rows)
    _manifest(I / "bps_api_chapters")

    # BPS annual books: code rows that add up to their chapters, chapters to the total, countries to the total
    hdr = ["book", "flow", "book_year", "volume", "page", "code", "label", "year", "netweight_kg", "value_usd",
           "from_countries"]
    tabs = {k: [] for k in ("x_hs", "x_hs2", "x_country", "m_hs", "m_hs2", "m_country")}
    for flow, kc, kh, kn, width in (("X", "x_hs", "x_hs2", "x_country", 6), ("M", "m_hs", "m_hs2", "m_country", 8)):
        for y in range(2011, 2023):
            for by in (y, y + 1):
                bk = f"{flow}{by}_v1_abc"
                chap = {}
                for c in LISTED8:
                    v = float(int(RNG.uniform(1e5, 1e7)))
                    tabs[kc].append([bk, flow, by, 1, 1, c[:width], "line", y, 500, v, 0])
                    chap[c[:2]] = chap.get(c[:2], 0.0) + v
                for ch in [f"{c:02d}" for c in range(1, 98) if c != 77]:
                    chap.setdefault(ch, float(int(RNG.uniform(1e5, 1e7))))
                for ch, v in chap.items():
                    tabs[kh].append([bk, flow, by, 1, 1, ch, "chapter", y, 500, v, 0])
                tot = sum(chap.values())
                tabs[kh].append([bk, flow, by, 1, 1, "TOTAL", "JUMLAH/TOTAL", y, 500, tot, 0])
                shares = RNG.dirichlet(np.ones(len(PARTNERS)))
                for (lab, (i2, _)), s in zip(PARTNERS.items(), shares):
                    tabs[kn].append([bk, flow, by, 1, 1, i2, lab, y, 500, float(int(tot * s)), 0])
                tabs[kn].append([bk, flow, by, 1, 1, "TOTAL", "JUMLAH/TOTAL", y, 500,
                                 sum(float(int(tot * s)) for s in shares), 0])
    for k, rws in tabs.items():
        _csv(I / "bps_books" / f"{k}.csv", hdr, rws)
    _manifest(I / "bps_books")
    prow = [[lab.upper(), lab, i2, i3, "list"] for lab, (i2, i3) in PARTNERS.items()]
    prow += [[f"ISO2:{i2}", i2, i2, i3, "book"] for _, (i2, i3) in PARTNERS.items()]
    _csv(I / "bps_partners" / "partner_iso3.csv", ["key", "label", "iso2", "iso3", "via"], prow)
    _manifest(I / "bps_partners")

    # BPS statistics tables, December releases
    ex = [[lab, y, (None if (lab == "Tiongkok" and y < 2002) else round(RNG.uniform(5, 30), 1))]
          for lab in ("Tiongkok", "Jepang", "Amerika Serikat", "ASEAN") for y in range(2000, 2026)]
    ex += [["Jumlah", y, 100.0] for y in range(2000, 2026)]
    _csv(I / "bps_tables" / "exports_by_destination.csv", ["partner", "year", "value_musd"], ex)
    im = [["Tiongkok", y, round(RNG.uniform(20, 40), 1)] for y in range(2017, 2026)] + \
         [["Jumlah", y, 100.0] for y in range(2017, 2026)]
    _csv(I / "bps_tables" / "imports_by_origin.csv", ["partner", "year", "value_musd"], im)
    for name in ("migas_value", "migas_weight"):
        _csv(I / "bps_tables" / f"{name}.csv", ["year", "crude_x", "crude_m", "products_x", "products_m", "gas_x", "gas_m"],
             [[y] + [round(RNG.uniform(1e3, 3e4), 1) for _ in range(5)] + [0.0] for y in range(1996, 2026)])
    _csv(I / "bps_tables" / "rice_imports_1043.csv", ["year", "tonnes"], [[y, 1e5 * (y - 2020)] for y in range(2021, 2026)])
    _manifest(I / "bps_tables")
    brs = []
    for y in (2015, 2020, 2024):
        for ch in ("15", "27", "72", "85", "87", "71", "75", "38", "84", "64"):
            brs.append([y, ch, round(RNG.uniform(5e3, 3e4), 1), 5.0, 2e5])
    _csv(I / "bps_brs" / "top10_nonmigas.csv", ["release_year", "hs2", "value_jan_dec_musd", "share_printed_pct",
                                                "nonmigas_total_musd"], brs)
    _manifest(I / "bps_brs")

    # concordances and edition tables
    _csv(I / "concordances" / "hs92_bec4.csv", ["hs6", "bec"], BEC.items())
    _csv(I / "concordances" / "hs92_sitc3.csv", ["from", "to"], SITC.items())
    _csv(I / "concordances" / "hs12_hs92.csv", ["from", "to"], [(h, h) for h in HS6])
    _csv(I / "concordances" / "hs12_bec5.csv", ["hs12", "bec5", "bec5_second"], [(h, "111", "") for h in HS6])
    _csv(I / "concordances" / "bec5_codes.csv", ["classification", "code", "description", "parent code", "level",
                                                 "isbasiclevel"],
         [["BE5", "111", "Food |Goods|Intermediate Consumption|Processed|Non-durable", "11", "3", "1"]])
    _manifest(I / "concordances")
    for name in ("hs2012_hs2007", "hs2017_hs2012", "hs2022_hs2017"):
        _csv(I / "hs_editions" / f"{name}.csv", ["new", "old", "relationship", "ex_new"],
             [(h, h, "1:1", 0) for h in HS6 + ["854511", "850760"]])
    _manifest(I / "hs_editions")

    # prices, WDI, SEKI, HEESI, Kementan, LAKIN, USGS, claims, TR-2c lines, Sakernas, USDA
    _csv(I / "muv" / "muv.csv", ["year", "muv_2010_100"], [(y, 80 + 2 * (y - 2000)) for y in range(2000, 2027)])
    _manifest(I / "muv")
    _csv(I / "pinksheet" / "nickel_nominal.csv", ["year", "usd_per_tonne"], [(y, 15000 + 100 * (y - 2010))
                                                                            for y in range(2000, 2026)])
    _manifest(I / "pinksheet")
    _csv(I / "wdi" / "manf_share.csv", ["iso3", "year", "pct"], [(c, y, 40.0) for c in ("IDN", "VNM", "THA", "MYS", "PHL")
                                                                 for y in range(2000, 2026)])
    _manifest(I / "wdi")
    _csv(I / "seki" / "equity_income_paid.csv", ["year", "quarter", "paid_musd", "provisional_marks"],
         [(y, q, round(RNG.uniform(3e3, 7e3), 2), 0) for y in range(2010, 2027) for q in (1, 2, 3, 4)
          if (y, q) <= (2026, 2)])
    _manifest(I / "seki")
    _csv(I / "heesi" / "gasoil_imports.csv", ["year", "thousand_kl", "edition"],
         [(y, 8000 - 200 * (y - 2008), "HEESI") for y in range(2008, 2026)])
    _csv(I / "heesi" / "crude_price_average.csv", ["year", "usd_per_barrel", "edition"],
         [(y, 60 + y % 7, "HEESI") for y in range(2008, 2026)])
    _manifest(I / "heesi")
    _csv(I / "kementan" / "idr_2020_2022.csv", ["commodity", "year", "idr_pct"],
         [(c, y, 10.0) for c in tc.FOOD for y in (2020, 2021, 2022)])
    _manifest(I / "kementan")
    _csv(I / "lakin" / "nickel_ore_processed.csv", ["year", "value", "unit_on_row", "source"],
         [(y, 150.0 + y - 2022, "", "lakin") for y in (2022, 2023, 2024, 2025)])
    _manifest(I / "lakin")
    _manifest(I / "usgs")
    _csv(I / "claims" / "esdm_savings_claims.csv", ["year", "amount", "unit", "who_when", "volume_stated", "saved_copy"],
         [(2018, 1.0, "US$ bn", "x", "y", "z")])
    _manifest(I / "claims", bi_working_paper={"ref": "synthetic"})
    lines = {"lines": {"diesel": [{"code": "27101971", "included": True}, {"code": "27101972", "included": True}],
                       "rice": [{"code": "10063099", "included": True}, {"code": "10063030", "included": False}],
                       "corn": [{"code": "10059010", "included": True}]}}
    (I / "tr2c_lines").mkdir(parents=True)
    (I / "tr2c_lines" / "lines.json").write_text(json.dumps(lines))
    _manifest(I / "tr2c_lines")
    _csv(I / "sakernas" / "manufacturing_employment.csv", ["province", "year", "employed", "source"],
         [(p, y, 50000 + 1000 * (y - 2014)) for p in tc.TR7B["provinces"] for y in (2014, 2025)])
    _manifest(I / "sakernas")
    _csv(I / "usda" / "biodiesel_consumption.csv", ["year", "million_litres", "forecast"],
         [(y, 3000 + 1000 * (y - 2016), 0) for y in range(2016, 2026)])
    _manifest(I / "usda")

    # BACI slices and the complexity tables
    (D / "baci_hs92").mkdir(parents=True)
    _csv(D / "baci_hs92" / "country_codes.csv", ["country_code", "country_name", "country_iso2", "country_iso3"],
         [(c, f"C{c}", "XX", iso) for c, iso in BACI.items()])
    idn = []
    for t in range(1995, 2025):
        for j in BACI:
            if j == 360:
                continue
            for k in HS6:
                # BACI's exports (US$ thousand) made larger than the made-up BPS records, as TR-1c's question assumes
                idn.append((t, 360, j, k, float(RNG.uniform(1e5, 1e6)), float(RNG.uniform(1, 1e3))))
            idn.append((t, j, 360, "847130", float(RNG.uniform(1e3, 1e5)), 1.0))
    idn = pd.DataFrame(idn, columns=["t", "i", "j", "k", "v", "q"])
    idn.to_parquet(D / "baci_hs92" / "idn.parquet")
    e6 = []
    for t in range(1995, 2025):
        for i in (360, 458, 704, 764, 608):
            for k in HS6:
                e6.append((t, i, k, float(RNG.uniform(1e3, 1e5)), float(RNG.uniform(1, 1e3)), 3, 3))
    pd.DataFrame(e6, columns=["t", "i", "k", "v", "q", "nq", "n"]).to_parquet(D / "baci_hs92" / "exp6.parquet")
    (D / "baci_hs12").mkdir(parents=True)
    pd.DataFrame([r for r in e6 if r[0] >= 2012], columns=["t", "i", "k", "v", "q", "nq", "n"]).to_parquet(
        D / "baci_hs12" / "exp6.parquet")
    (D / "complexity").mkdir(parents=True)
    hs4 = sorted({h[:4] for h in HS6} | {f"{c:02d}01" for c in range(1, 98) if c != 77})
    for ed, years in (("hs92", range(1995, 2025)), ("hs12", range(2020, 2025))):
        rows = []
        for t in years:
            pci = {h: float(RNG.normal()) for h in hs4}
            for c in BACI:
                for h in hs4:
                    rca = float(RNG.exponential(1.0))
                    rows.append((t, c, h, float(RNG.uniform(1, 1e4)), rca, int(rca >= 1), 0.0, pci[h],
                                 float(RNG.uniform(0, 1))))
        pd.DataFrame(rows, columns=["t", "country", "hs4", "v", "rca", "mcp", "eci", "pci", "density"]).to_parquet(
            D / "complexity" / f"{ed}.parquet")

    import tr_bps_data as bd
    for fn in (bd.api_codes, bd.api_chapters, bd.book, bd.verification, bd.partner_table):
        fn.cache_clear()
    yield tmp_path
    for fn in (bd.api_codes, bd.api_chapters, bd.book, bd.verification, bd.partner_table):
        fn.cache_clear()


def test_the_whole_run_writes_every_record(tree):
    pytest.importorskip("statsmodels")
    import tr_run
    rc = tr_run.main()
    run = json.loads((tc.CHECKS / "_run.json").read_text())
    assert run["errors"] == {}, run["errors"]
    assert rc == 0
    ids = ["TR-1a", "TR-1b", "TR-1c", "TR-2a", "TR-2b", "TR-2c", "TR-3a", "TR-3b", "TR-4a", "TR-4b", "TR-4c", "TR-5a",
           "TR-5b", "TR-6a", "TR-7a", "TR-7b", "TR-8a", "TR-8b", "TR-M1", "TR-M2", "TR-M3", "TR-M4"]
    for cid in ids:
        rec = json.loads((tc.CHECKS / f"{cid}.json").read_text())
        assert rec["status"] and rec["code_md5"] and rec["computed_utc"], cid
    st = run["statuses"]
    assert st["TR-3b"].startswith("Pending") and st["TR-5b"].startswith("Not run")
    assert st["TR-7a"].startswith("Not run")                       # only 2023 onward has months: 10 quarters
    assert st["TR-6a"].startswith("Not run")                       # no production table among the inputs
    assert "Not scored at the run" in st["TR-2c"]                  # July and August 2026 only
    assert (tc.CHECKS / "_bps_book_choices.json").exists()


def test_tr1c_without_an_excess_is_not_scored(tree):
    import tr_check_basket as b
    p = tc.DERIVED / "baci_hs92" / "idn.parquet"
    d = pd.read_parquet(p)
    d["v"] = d["v"] * 1e-6
    d.to_parquet(p)
    rec = b.run_tr1c()
    assert rec["status"].startswith("Not scored") and "G <= 0" in rec["why"]


def test_the_run_stops_on_an_edition_change(tree, monkeypatch):
    import tr_editions
    import tr_run
    monkeypatch.setattr(tr_editions, "ACCEPTED", {})                # the stop as it stood at the freeze
    _csv(tc.INPUTS / "hs_editions" / "hs2022_hs2017.csv", ["new", "old", "relationship", "ex_new"],
         [("854921", "850760", "n:n", 0)])
    with pytest.raises(SystemExit) as e:
        tr_run.main()
    assert e.value.code == 3 and (tc.CHECKS / "_STOP.json").exists()
    assert not (tc.CHECKS / "TR-1b.json").exists()                 # nothing was read
