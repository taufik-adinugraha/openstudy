"""Synthetic tests of the trade network's three measurements (spec Amendment 9): PageRank's direction, Louvain with the
fixed seed and the best of 10 runs, the stability rule, the US$10 million partner count, the two-stage flow, the
ranged archive reader and the aggregates. Every number here is made up; no real input is read.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests/test_tr_network.py
"""
import hashlib
import io
import json
import random
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

nx = pytest.importorskip("networkx")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_common as tc  # noqa: E402
import tr_network as tn  # noqa: E402


def _pairs(rows):
    return pd.DataFrame(rows, columns=["t", "i", "j", "v"])


def _exact_pagerank(G, alpha=0.85):
    """PageRank solved directly: x = (1 - a)/N + a (P'x + dangling mass / N), P row-stochastic."""
    nodes = list(G.nodes)
    n = len(nodes)
    A = nx.to_numpy_array(G, nodelist=nodes, weight="weight")
    out = A.sum(axis=1)
    P = np.where(out[:, None] > 0, A / np.where(out[:, None] > 0, out[:, None], 1), 1.0 / n)
    x = np.linalg.solve(np.eye(n) - alpha * P.T, np.full(n, (1 - alpha) / n))
    return dict(zip(nodes, x / x.sum()))


# ── TR-N1: PageRank's direction ───────────────────────────────────────────────────────────────────────────────
def test_pagerank_direction_on_one_link():
    G = tn.year_digraph(_pairs([(2000, 1, 2, 5.0)]))                       # 1 sells to 2
    ex, im = tn.pagerank(G, reverse=True), tn.pagerank(G, reverse=False)
    assert ex[1] > ex[2]                                                   # the seller ranks high on export
    assert im[2] > im[1]                                                   # the buyer ranks high on import


def test_export_centrality_rewards_selling_to_well_connected_buyers():
    # X and Y each sell 10. X's buyer B is itself bought from by four economies; Y's buyer S by none.
    rows = [(2000, 10, 20, 10.0), (2000, 11, 21, 10.0)]                   # X=10 -> B=20, Y=11 -> S=21
    rows += [(2000, 20, c, 50.0) for c in (30, 31, 32, 33)]               # B sells to C1..C4
    rows += [(2000, c, 34, 1.0) for c in (30, 31, 32, 33)]                # everyone has an outlet
    G = tn.year_digraph(_pairs(rows))
    ex, im = tn.pagerank(G, reverse=True), tn.pagerank(G, reverse=False)
    assert ex[10] > ex[11]                                                 # X above Y on export centrality
    for got, exact in ((ex, _exact_pagerank(G.reverse(copy=True))), (im, _exact_pagerank(G))):
        assert sum(got.values()) == pytest.approx(1.0)
        for n in G.nodes:
            assert got[n] == pytest.approx(exact[n], abs=1e-10)
    # weighted by value: moving X's sale to a heavier share of B's purchases raises X
    rows2 = rows + [(2000, 12, 20, 90.0)]                                  # Z also sells to B, 9 times as much
    ex2 = tn.pagerank(tn.year_digraph(_pairs(rows2)), reverse=True)
    assert ex2[12] > ex2[10]


def test_ranks_highest_first_and_ties_share_the_better_rank():
    assert tn.ranks({"a": 0.5, "b": 0.3, "c": 0.3, "d": 0.1}) == {"a": 1, "b": 2, "c": 2, "d": 4}


def test_points_leave_out_nes_and_keep_taiwan():
    d = _pairs([(2000, 360, 697, 9.0), (2000, 697, 360, 9.0), (2000, 360, 490, 4.0), (2000, 360, 360, 1.0),
                (2000, 156, 360, 2.0)])
    p = tn.points(d)
    assert set(zip(p.i, p.j)) == {(360, 490), (156, 360)}                 # 697 out, Taiwan (490) in, no i = j
    assert 697 not in tn.year_digraph(p) and 490 in tn.year_digraph(p)
    assert set(zip(tn.points(d, drop=(490,)).i, tn.points(d, drop=(490,)).j)) == {(156, 360)}


def test_partner_count_uses_at_least_ten_million_dollars():
    d = _pairs([(2023, 360, 156, 50_000.0), (2023, 360, 392, 10_000.0), (2023, 360, 842, 9_999.999),
                (2023, 360, 697, 1e6), (2023, 360, 360, 1e6), (2023, 156, 392, 1e6), (2024, 156, 360, 1e6)])
    assert tn.partner_counts(d) == {2023: 2, 2024: 0}                     # v is thousand US$: 10,000 = US$10 million


def test_n1_reports_each_year_and_the_window_mean_ranks():
    rng = np.random.default_rng(5)
    rows = []
    for t in (1995, 1996, 1997, 2022, 2023, 2024):
        for i in (360, 156, 392, 842, 276, 490):
            for j in (360, 156, 392, 842, 276, 490):
                if i != j:
                    rows.append((t, i, j, float(rng.uniform(1e3, 1e6))))
    pairs = _pairs(rows)
    pr = tn.pagerank_table(pairs)
    r = tn.compute_n1(pr, tn.partner_counts(pairs))
    assert set(r["by_year"]) == {1995, 1996, 1997, 2022, 2023, 2024}
    ex = [r["by_year"][y]["export_rank"] for y in (1995, 1996, 1997)]
    assert r["summary"]["1995-1997"]["mean_export_rank"] == pytest.approx(sum(ex) / 3)
    assert all(r["by_year"][y]["economies"] == 6 for y in r["by_year"])
    with pytest.raises(ValueError):
        tn.compute_n1(pr[pr.t != 1996], {})


# ── TR-N2: the window network, Louvain with seed 42, the stability rule ──────────────────────────────────────
def test_window_weights_are_both_ways_averaged_over_the_window():
    d = _pairs([(2000, 1, 2, 30.0), (2001, 2, 1, 30.0), (2000, 1, 3, 9.0), (2001, 1, 3, 3.0), (2003, 1, 2, 99.0),
                (2002, 4, 697, 50.0)])
    G = tn.window_graph(d, (2000, 2002))
    assert G[1][2]["weight"] == pytest.approx(20.0)                       # (30 + 30) / 3; 2002 counts as zero
    assert G[1][3]["weight"] == pytest.approx(4.0)
    assert set(G.nodes) == {1, 2, 3}                                      # 4 traded only with a nes code
    assert tn.total_trade(G)[1] == pytest.approx(24.0)


def _two_blocs():
    G = nx.Graph()
    a, b = [360, 156, 392, 410, 702], [842, 124, 484, 276, 251]
    G.add_nodes_from(sorted(a + b))
    for blk, base in ((a, 10.0), (b, 6.0)):
        for x in range(len(blk)):
            for y in range(x + 1, len(blk)):
                G.add_edge(blk[x], blk[y], weight=base + x + y)
    G.add_edge(702, 842, weight=1.0)
    return G


def test_louvain_uses_one_stream_seeded_42_and_keeps_the_best_of_10(monkeypatch):
    G = _two_blocs()
    real = nx.community.louvain_communities
    seen = []

    def spy(H, **kw):
        seen.append((id(kw["seed"]), kw["seed"].getstate(), kw["resolution"]))
        return real(H, **kw)

    monkeypatch.setattr(nx.community, "louvain_communities", spy)
    r = tn.louvain_best(G, 1.0)
    assert len(seen) == 10 and len({s[0] for s in seen}) == 1            # ten runs on one stream
    assert seen[0][1] == random.Random(42).getstate()                     # seeded with 42
    assert len({s[1] for s in seen}) == 10                                # each run starts where the last ended
    assert r["modularity"] == max(r["runs_modularity"])
    assert r["best_run"] == r["runs_modularity"].index(max(r["runs_modularity"])) + 1
    assert r["groups"] == [[156, 360, 392, 410, 702], [124, 251, 276, 484, 842]]   # largest total trade first
    assert r["modularity"] == pytest.approx(nx.community.modularity(G, r["groups"], weight="weight"))
    monkeypatch.undo()
    assert tn.louvain_best(G, 1.0) == tn.louvain_best(G, 1.0)            # the same answer every time


def test_best_run_is_the_highest_modularity_first_on_ties(monkeypatch):
    G = _two_blocs()
    bad = [{360, 156, 392, 410, 702, 842}, {124, 484, 276, 251}]
    good = [{360, 156, 392, 410, 702}, {842, 124, 484, 276, 251}]
    seq = iter([bad, good, bad, good, bad, bad, bad, bad, bad, bad])
    monkeypatch.setattr(nx.community, "louvain_communities", lambda H, **kw: next(seq))
    r = tn.louvain_best(G, 1.0)
    assert r["best_run"] == 2 and r["distinct_partitions"] == 2


def test_group_report_and_the_stability_rule():
    G = _two_blocs()
    groups = tn.louvain_best(G, 1.0)["groups"]
    rep = tn.group_report(G, groups, node=360)
    s = tn.total_trade(G)
    mine = [156, 360, 392, 410, 702]
    assert rep["largest"] == sorted(mine, key=lambda n: (-s[n], n))[:3]
    assert [n for n, _ in rep["partners"]] == sorted((n for n in mine if n != 360),
                                                     key=lambda n: (-G[360][n]["weight"], n))[:5]
    assert len(rep["partners"]) == 4                                      # only four others in the group
    assert tn.stable({1.0: [1, 2, 3], 0.8: [3, 2, 1], 1.2: [2, 1, 3]})    # a set: the order does not matter
    assert not tn.stable({1.0: [1, 2, 3], 0.8: [1, 2, 3], 1.2: [1, 2, 4]})
    tops = {g: tn.group_report(G, tn.louvain_best(G, g)["groups"], node=360)["largest"] for g in (1.0, 0.8, 1.2)}
    assert tn.stable(tops)


# ── TR-N3: the two-stage flow ────────────────────────────────────────────────────────────────────────────────
def _flows():
    rows = []
    for t in (2022, 2023, 2024):
        rows += [(t, 360, 156, "720260", 100.0), (t, 360, 490, "721810", 30.0), (t, 360, 410, "283324", 15.0),
                 (t, 360, 842, "722410", 1000.0),                          # 7224: not in the list
                 (t, 360, 842, "850760", 50.0),                            # cells: stage 2's good, not stage 1's
                 (t, 360, 697, "720260", 500.0),                           # a nes destination
                 (t, 156, 842, "721810", 40.0), (t, 156, 410, "720260", 70.0), (t, 490, 156, "721911", 12.0),
                 (t, 392, 842, "850760", 9.0), (t, 410, 842, "850760", 1000.0), (t, 156, 697, "850760", 77.0)]
    rows += [(2022, 360, 392, "750110", 60.0), (2022, 360, 156, "260400", 3.0), (2023, 156, 276, "850760", 90.0),
             (2021, 360, 842, "720260", 1e6)]                              # 2021 is outside the window
    return pd.DataFrame(rows, columns=["t", "i", "j", "k", "v"])


def test_stage_one_uses_tr4a_products_and_the_mean_of_three_years():
    s1 = tn.stage1(_flows(), tn.N3["stage1"])
    got = dict(zip(s1.j, s1.v_mean))
    assert got == pytest.approx({156: 101.0, 490: 30.0, 392: 20.0, 410: 15.0})   # ore 3/3 counted with China
    assert s1.share.sum() == pytest.approx(1.0) and list(s1.j[:3]) == [156, 490, 392]


def test_stage_two_follows_the_three_largest_destinations_own_exports():
    r = tn.compute_n3(_flows(), tn.N3["stage1"])
    assert r["top"] == [156, 490, 392]
    s2 = {(i, g, j): v for i, g, j, v in r["stage2"].itertuples(index=False)}
    assert s2 == pytest.approx({(156, "stainless steel", 842): 40.0, (156, "lithium-ion cells", 276): 30.0,
                                (490, "stainless steel", 156): 12.0, (392, "lithium-ion cells", 842): 9.0})
    assert r["stage2"].iloc[0][["i", "good", "j"]].tolist() == [156, "stainless steel", 842]
    assert "electric cars" in tn.N3["left_out"] and "electric cars" not in tn.N3["goods"]
    assert set(tn.STAINLESS) == {"7218", "7219", "7220", "7221", "7222", "7223"} <= set(tc.NICKEL_CHAIN)


def test_hs12_list_is_the_same_codes_unless_an_edition_changes_them(tmp_path, monkeypatch):
    monkeypatch.setattr(tc, "CHECKS", tmp_path)
    same = [{"new": "720260", "old": "720260", "relationship": "1:1"}, {"new": "750110", "old": "750110",
                                                                        "relationship": "1:1"}]
    m = tn.hs12_list(tn.N3["stage1"], {"hs2017_hs2012": same, "hs2022_hs2017": same})
    assert m["hs12"] == tn.N3["stage1"] and m["crossings"] == 0
    moved = same + [{"new": "854921", "old": "750110", "relationship": "n:n"}]
    with pytest.raises(SystemExit):
        tn.hs12_list(tn.N3["stage1"], {"hs2017_hs2012": same, "hs2022_hs2017": moved})
    assert (tmp_path / "_STOP.json").exists()


# ── the ranged archive reader and the aggregates ─────────────────────────────────────────────────────────────
COUNTRIES = [360, 156, 392, 842, 490, 697, 410, 276]


def _fake_zip(path: Path, edition: str, years):
    rng = np.random.default_rng(7)
    codes = ["010121", "260400", "720260", "750110", "721810", "722410", "283324", "850760", "870323", "851712"]
    frames = []
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("Readme.txt", "made up")
        for y in years:
            rows = [(y, i, j, k, round(float(rng.uniform(1, 5e4)), 3),
                     "" if rng.random() < 0.1 else f"{rng.uniform(1, 9):.3f}")
                    for i in COUNTRIES for j in COUNTRIES if i != j for k in codes if rng.random() < 0.6]
            buf = io.StringIO()
            buf.write("t,i,j,k,v,q\n")
            for t, i, j, k, v, q in rows:
                buf.write(f"{t},{i},{j},{int(k)},{v},{q}\n")             # BACI drops the leading zeros
            z.writestr(f"BACI_{edition}_Y{y}_V202601.csv", buf.getvalue())
            frames.append(pd.DataFrame(rows, columns=["t", "i", "j", "k", "v", "q"]))
        z.writestr("country_codes_V202601.csv", "country_code,country_name,country_iso2,country_iso3\n")
    return pd.concat(frames, ignore_index=True)


def _local_fetch(src: Path, log: list):
    data = src.read_bytes()

    def fetch(url, start, end, dest):
        log.append((start, end))
        Path(dest).write_bytes(data[start:end])
    return fetch


def test_stream_archive_reads_members_in_ranges_and_hashes_the_whole_file(tmp_path):
    z = tmp_path / "a.zip"
    truth = _fake_zip(z, "HS92", (2000, 2001))
    got, log = {}, []

    def handle(info, csv):
        got[info.filename] = pd.read_csv(csv, dtype={"k": str})

    r = tn.stream_archive("gs://x/a.zip", z.stat().st_size, lambda i: i.filename.startswith("BACI_"), handle,
                          tmp_path / "work", fetch=_local_fetch(z, log))
    assert r["sha256"] == hashlib.sha256(z.read_bytes()).hexdigest()
    assert r["md5"] == hashlib.md5(z.read_bytes()).hexdigest()
    assert r["extracted"] == ["BACI_HS92_Y2000_V202601.csv", "BACI_HS92_Y2001_V202601.csv"]
    assert len(got["BACI_HS92_Y2001_V202601.csv"]) == (truth.t == 2001).sum()
    spans = log[1:]                                                       # after the tail: one read per member
    with zipfile.ZipFile(z) as zz:
        assert len(spans) == len(zz.infolist())
        assert spans[0][0] == 0 and spans[-1][1] == zz.start_dir         # they tile the archive in order
    assert all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
    assert max(e - s for s, e in spans) < z.stat().st_size               # never the whole archive at once
    assert not list((tmp_path / "work").glob("*.csv")) and not (tmp_path / "work" / "span.bin").exists()


def test_stream_archive_stops_on_a_damaged_member(tmp_path):
    z = tmp_path / "a.zip"
    _fake_zip(z, "HS92", (2000,))
    with zipfile.ZipFile(z) as zz:
        info = zz.getinfo("BACI_HS92_Y2000_V202601.csv")
    data = bytearray(z.read_bytes())
    at = info.header_offset + 30 + len(info.filename) + info.compress_size // 2
    data[at] ^= 0xFF
    bad = tmp_path / "bad.zip"
    bad.write_bytes(bytes(data))
    with pytest.raises(Exception):
        tn.stream_archive("gs://x/bad.zip", bad.stat().st_size, lambda i: i.filename.startswith("BACI_"),
                          lambda i, c: None, tmp_path / "work", fetch=_local_fetch(bad, []))


def test_build_and_ties_on_a_fake_world(tmp_path, monkeypatch):
    pytest.importorskip("duckdb")
    der = tmp_path / "derived"
    monkeypatch.setattr(tc, "DERIVED", der)
    monkeypatch.setattr(tn, "OUT", der / "network")
    monkeypatch.setattr(tn, "WORK", tmp_path / "raw" / "baci_network")
    z92, z12 = tmp_path / "hs92.zip", tmp_path / "hs12.zip"
    t92 = _fake_zip(z92, "HS92", (1995, 1996))
    t12 = _fake_zip(z12, "HS12", (2021, 2022, 2023, 2024))
    for ed, t, zp, years in (("hs92", t92, z92, (1995, 1996)), ("hs12", t12, z12, (2022, 2023, 2024))):
        (der / f"baci_{ed}").mkdir(parents=True)
        tc.write_json(der / f"baci_{ed}" / "manifest.json",
                      {"source": {"sha256": hashlib.sha256(zp.read_bytes()).hexdigest()},
                       "flows": {str(y): int((t.t == y).sum()) for y in sorted(t.t.unique())}})
        t.assign(hs4=t.k.str[:4]).groupby(["t", "i", "hs4"], as_index=False).v.sum() \
            .to_parquet(der / f"baci_{ed}" / "world_hs4.parquet")
        t.groupby(["t", "i", "k"], as_index=False).v.sum().to_parquet(der / f"baci_{ed}" / "exp6.parquet")
    x = t92.groupby(["t", "i"]).v.sum().rename_axis(["t", "country"]).rename("x")
    m = t92.groupby(["t", "j"]).v.sum().rename_axis(["t", "country"]).rename("m")
    pd.concat([x, m], axis=1).fillna(0.0).reset_index().to_parquet(der / "baci_hs92" / "trade.parquet")
    arch = {"HS92": {**tn.ARCHIVES["HS92"], "years": (1995, 1996), "run_manifest": der / "baci_hs92" /
                     "manifest.json"},
            "HS12": {**tn.ARCHIVES["HS12"], "run_manifest": der / "baci_hs12" / "manifest.json"}}
    monkeypatch.setattr(tn, "ARCHIVES", arch)
    r = tn.build("HS92", fetch=_local_fetch(z92, []), url="gs://x/hs92.zip", size=z92.stat().st_size)
    assert r["same_as_the_run"] is True
    p = pd.read_parquet(der / "network" / "pairs_hs92.parquet")
    truth = t92.groupby(["t", "i", "j"]).v.sum()
    assert p.set_index(["t", "i", "j"]).v.sort_index().values == pytest.approx(truth.sort_index().values)
    assert p.n.sum() == len(t92)
    tn.build("HS12", fetch=_local_fetch(z12, []), url="gs://x/hs12.zip", size=z12.stat().st_size)
    n = pd.read_parquet(der / "network" / "nickel_hs12.parquet")
    assert set(n.t) == {2022, 2023, 2024}                                 # 2021 not read
    assert set(n.k) == {"260400", "720260", "750110", "721810", "283324", "850760"}   # leading zeros kept
    want = t12[t12.t.isin((2022, 2023, 2024)) & t12.k.str.startswith(tn.products12())]
    assert n.v.sum() == pytest.approx(want.v.sum()) and len(n) == len(want)
    assert n.q.isna().sum() == want.q.eq("").sum()                       # an empty quantity is missing, not zero
    ties = tn.ties_to_run()
    assert ties["all_tie"] and ties["HS92"]["flow_counts_equal_the_run"] and ties["HS12"]["flow_counts_equal_the_run"]
    man = json.loads((der / "network" / "manifest.json").read_text())
    assert set(man["archives"]) == {"HS92", "HS12"} and "pairs_hs92.parquet" in man["files"]
    assert not (tmp_path / "raw" / "baci_network" / "hs92").exists()     # the raw copies are gone


# ── the picture ──────────────────────────────────────────────────────────────────────────────────────────────
def test_view_links_keep_the_cut_and_each_economys_largest_link():
    G = nx.Graph()
    G.add_weighted_edges_from([(1, 2, 50.0), (1, 3, 20.0), (2, 3, 5.0), (3, 4, 2.0), (4, 5, 1.0), (1, 9, 99.0)])
    links = tn.view_links(G, [1, 2, 3, 4], cut=10.0)
    assert [(a, b) for a, b, _ in links] == [(1, 2), (1, 3), (3, 4)]      # 3-4 kept as 4's largest; 9 not shown
    pos = tn.layout3d([1, 2, 3, 4], links)
    assert pos == tn.layout3d([1, 2, 3, 4], links)                        # seeded: the same picture every time
    assert all(len(p) == 3 and max(abs(c) for c in p) <= 1.0 + 1e-9 for p in pos.values())


# ── the records quote the amendment word for word ───────────────────────────────────────────────────────────
def test_quoted_rules_are_the_amendments_words():
    spec = (tc.CASE / "spec" / "revamp-2026-10.md").read_text(encoding="utf-8")
    a9 = spec[spec.index("**Amendment 9"):]
    plain = re.sub(r"\s+", " ", re.sub(r"(^|\n)\s*- ", r"\1", a9.replace("**", "")))
    for text in (tn.AMENDMENT, tn.NETWORK_RULE, tn.N1_RULE, tn.N2_RULE, tn.N3_RULE, tn.DOES_NOT_SAY):
        for sentence in re.split(r"(?<=[.:]) (?=[A-Z])", text):
            assert sentence in plain, sentence
