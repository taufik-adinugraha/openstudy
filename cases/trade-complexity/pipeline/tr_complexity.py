"""Product complexity on BACI, by the old case's definitions (spec "Product complexity"), on the research VM.

    python3 -I pipeline/tr_complexity.py hs92|hs12|layout|all

- sample (the old case's ingest.py): economies with at least 1 million people (World Bank, 2023; Taiwan, BACI 490,
  added) and at least US$1 billion of trade (exports plus imports) in the year; the HS4 export matrix of those
  economies as exporters.
- py-ecomplexity 0.5.3 with its defaults, as the old case called it: Balassa RCA, M = 1 where RCA >= 1, ECI and PCI by
  the eigenvector method, density as it computes it.
- sign: per year, ECI and PCI flip when the machinery chapters' (84, 85, 87, 90) mean PCI is below the raw chapters'
  (01-27) mean PCI.
- layout (TR-P4): 2024, HS92; the maximum spanning tree of the proximity graph plus every edge with proximity >= 0.55;
  networkx spring layout in 3-D, seed 360, k 0.06, 150 iterations (the old case's complexity.py); Indonesia's
  RCA >= 1 products lit.

Outputs: data/revamp/derived/complexity/{hs92,hs12}.parquet (t, country, hs4, v, rca, mcp, eci, pci, density),
sample_{hs92,hs12}.json, product_space_2024.json, pci_hs92_2024.csv (TR-P3's look-up join).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

OUT = tc.DERIVED / "complexity"
COLS = {"time": "t", "loc": "country", "prod": "hs4", "val": "v"}
HS12_YEARS = (2020, 2021, 2022, 2023, 2024)


def country_iso3(edition: str) -> dict[int, str]:
    path = tc.DERIVED / f"baci_{edition.lower()}" / "country_codes.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    code_c = next(c for c in rows[0] if "code" in c.lower() and "iso" not in c.lower())
    iso3_c = next(c for c in rows[0] if "iso3" in c.lower().replace("_", "") or c.lower().endswith("iso3"))
    m = {}
    for r in rows:
        try:
            m[int(r[code_c])] = r[iso3_c].strip()
        except (ValueError, TypeError):
            continue
    m[tc.BACI_TWN] = "TWN"
    return m


def sample(trade, iso3: dict[int, str]) -> dict[int, set[int]]:
    """{year: BACI codes in the sample}: population >= 1M (WB 2023) or Taiwan, and exports + imports >= US$1bn."""
    pop = json.loads((tc.RAW / "baci" / "population_2023.json").read_text())[1]
    popmap = {r["countryiso3code"]: r["value"] for r in pop if r.get("value")}
    ok = {c for c, i3 in iso3.items() if popmap.get(i3, 0) >= tc.MIN_POPULATION}
    ok.add(tc.BACI_TWN)
    out = {}
    for t, g in trade.groupby("t"):
        tot = g.set_index("country")[["x", "m"]].sum(axis=1)
        out[int(t)] = {int(c) for c, s in tot.items() if s >= tc.MIN_TRADE_KUSD and int(c) in ok}
    return out


def compute(edition: str, years=None) -> None:
    import pandas as pd
    from ecomplexity import ecomplexity
    base = tc.DERIVED / f"baci_{edition.lower()}"
    w = pd.read_parquet(base / "world_hs4.parquet")
    trade = pd.read_parquet(base / "trade.parquet")
    if years:
        w, trade = w[w.t.isin(years)], trade[trade.t.isin(years)]
    iso3 = country_iso3(edition)
    smp = sample(trade, iso3)
    w = w.rename(columns={"i": "country"})
    keep = [(int(t), int(c)) for t, cs in smp.items() for c in cs]
    w = w.merge(pd.DataFrame(keep, columns=["t", "country"]), on=["t", "country"])
    w = w[w.v > 0]
    del trade
    # one year at a time: ecomplexity computes each year on its own, so the result is the same as one call over all
    # years, and the 1.9 GB VM does not run out of memory (spec Amendment 5)
    cdf = pd.concat([ecomplexity(w.loc[w.t == t, ["t", "country", "hs4", "v"]], COLS) for t in sorted(w.t.unique())],
                    ignore_index=True)
    flips = []
    for t, g in cdf.groupby("t"):
        pci = g.drop_duplicates("hs4").set_index("hs4")["pci"].to_dict()
        if R.pci_sign_flip_needed(pci, tc.MACHINERY, tc.RAW_CHAPTERS):
            cdf.loc[cdf.t == t, ["pci", "eci"]] *= -1
            flips.append(int(t))
    OUT.mkdir(parents=True, exist_ok=True)
    cols = [c for c in ("t", "country", "hs4", "v", "rca", "mcp", "eci", "pci", "density") if c in cdf.columns]
    cdf[cols].to_parquet(OUT / f"{edition.lower()}.parquet", index=False)
    tc.write_json(OUT / f"sample_{edition.lower()}.json",
                  {"rule": "population >= 1 million (World Bank 2023; Taiwan added) and exports + imports >= US$1 bn",
                   "per_year": {t: sorted(cs) for t, cs in smp.items()}, "sign_flipped_years": flips,
                   "package": "ecomplexity 0.5.3 defaults (presence_test rca, threshold 1, discrete proximity)"})
    tc.log(f"  {edition}: {cdf.t.nunique()} years, sample sizes {min(len(v) for v in smp.values())}-"
           f"{max(len(v) for v in smp.values())}, sign flipped in {len(flips)} years")


def layout(year: int = 2024) -> None:
    import networkx as nx
    import pandas as pd
    from ecomplexity import proximity
    c = pd.read_parquet(OUT / "hs92.parquet")
    d = c[c.t == year]
    prox = proximity(d[["t", "country", "hs4", "v"]], COLS)
    pair = [k for k in prox.columns if k not in ("t", "time", "proximity")]
    g = nx.Graph()
    for a, b, wt in zip(prox[pair[0]].astype(str), prox[pair[1]].astype(str), prox["proximity"]):
        if a < b and wt > 0:
            g.add_edge(a, b, weight=float(wt))
    keep = nx.Graph(nx.maximum_spanning_tree(g))
    for u, v, e in g.edges(data=True):
        if e["weight"] >= tc.PHI:
            keep.add_edge(u, v, weight=e["weight"])
    pos = nx.spring_layout(keep, dim=3, seed=tc.SEED, k=0.06, iterations=150, weight="weight")
    idn = d[d.country == tc.BACI_IDN].set_index("hs4")
    pci = d.drop_duplicates("hs4").set_index("hs4")["pci"]
    trade = d.groupby("hs4")["v"].sum()
    nodes = [{"id": p, "x": round(float(xyz[0]), 4), "y": round(float(xyz[1]), 4), "z": round(float(xyz[2]), 4),
              "hs2": p[:2], "trade_kusd": float(trade.get(p, 0.0)), "pci": round(float(pci.get(p, 0.0)), 3),
              "idn_lit": bool(p in idn.index and idn.loc[p, "rca"] >= 1)} for p, xyz in pos.items()]
    tc.write_json(OUT / "product_space_2024.json", {"year": year, "rule": "maximum spanning tree plus proximity >= "
                                                    "0.55; spring layout 3-D, seed 360, k 0.06, 150 iterations",
                                                    "nodes": nodes, "edges": [[u, v] for u, v in keep.edges()]})
    pd.DataFrame({"hs4": pci.index, "pci_2024": pci.values}).to_csv(OUT / "pci_hs92_2024.csv", index=False)
    tc.log(f"  layout: {keep.number_of_nodes()} nodes, {keep.number_of_edges()} edges")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["hs92", "hs12", "layout"]
    for s in steps:
        tc.log(f"complexity {s}")
        {"hs92": lambda: compute("HS92"), "hs12": lambda: compute("HS12", HS12_YEARS), "layout": layout}[s]()
    tc.manifest(OUT, dataset="Complexity tables on BACI HS92 (1995-2024) and HS12 (2020-2024) by the old case's "
                             "definitions", licence=tc.BACI_LICENCE, made=tc.utc_now())
