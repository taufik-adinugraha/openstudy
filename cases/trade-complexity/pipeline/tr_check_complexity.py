"""Question 8: TR-8a and TR-8b, on the complexity tables tr_complexity.py makes.

    python3 -I pipeline/tr_check_complexity.py TR-8a|TR-8b
"""
from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

CPX = tc.DERIVED / "complexity"


def by_year(df, col: str, country: int = tc.BACI_IDN) -> dict[int, dict[str, float]]:
    d = df[df.country == country]
    return {int(t): dict(zip(g.hs4, g[col].astype(float))) for t, g in d.groupby("t")}


def pci_of(df, year: int) -> dict[str, float]:
    d = df[df.t == year].drop_duplicates("hs4")
    return {h: float(p) for h, p in zip(d.hs4, d.pci) if p == p}


# ── TR-8a ────────────────────────────────────────────────────────────────────────────────────────────────────
def compute_tr8a(rca: dict, pci_2024: dict) -> dict:
    p = tc.TR8A
    new = R.new_products(rca, p["absent"], p["present"], p["absent_rca"], p["present_rca"])
    med = statistics.median(pci_2024.values())
    rows = [{"hs4": h, "pci_2024": pci_2024.get(h), "complex": pci_2024.get(h, float("-inf")) > med,
             "outside_ores_and_metals": R.outside_ores_metals(h, p["chapters_out"], p["headings_out"])} for h in new]
    n = sum(1 for r in rows if r["complex"] and r["outside_ores_and_metals"])
    return {"status": R.tr8a_outcome(n, p["spread"]), "n": n, "median_pci_2024": med, "new_products": rows}


def density_watch(dens: dict, mcp: dict, pci_by_year: dict) -> dict:
    """Reported: the median density of the 50 most complex products Indonesia does not export competitively, each
    year; 2013-2015 against 2022-2024; the spread of its year-to-year changes."""
    med = {}
    for t in sorted(dens):
        cand = [h for h, m in mcp.get(t, {}).items() if m == 0 and h in pci_by_year.get(t, {}) and h in dens[t]]
        top = sorted(cand, key=lambda h: (-pci_by_year[t][h], h))[:50]
        if top:
            med[t] = statistics.median(dens[t][h] for h in top)
    w = {}
    for (a, b) in tc.TR8A["density_windows"]:
        vals = [med[y] for y in range(a, b + 1) if y in med]
        w[f"{a}_{b}"] = sum(vals) / len(vals) if len(vals) == b - a + 1 else None
    ch = [med[y] - med[y - 1] for y in sorted(med) if y - 1 in med and y >= 1996]
    return {"yearly_median": med, "windows": w, "yoy_change_sd_1996_2024": statistics.stdev(ch) if len(ch) > 1 else None}


def run_tr8a() -> dict:
    import pandas as pd
    df = pd.read_parquet(CPX / "hs92.parquet")
    rca = by_year(df, "rca")
    r = compute_tr8a(rca, pci_of(df, tc.TR8A["pci_year"]))
    pci_by_year = {int(t): pci_of(df, int(t)) for t in sorted(df.t.unique())}
    dw = density_watch(by_year(df, "density"), by_year(df, "mcp"), pci_by_year)
    return tc.record(
        "TR-8a", "Did the metal build-out put complex products outside the metal chain within reach?",
        "BACI HS92 at HS4, the old case's complexity definitions. A new product: Indonesia's RCA below 0.5 in each of "
        "2007, 2008 and 2009, and above 1 in each of 2022, 2023 and 2024. Complex: PCI in 2024 above the median PCI of "
        "all products that year. Outside ores and metals: not in HS chapters 25, 26, 72-76 or 78-81, and not in "
        "headings 2818, 2825, 2833 or 7106-7112. Spread beyond the metal chain: at least 5 such products. A few beyond "
        "the metal chain: 1 to 4. None beyond the metal chain: none.", r["status"],
        inputs=[{"folder": "data/revamp/derived/complexity"}, {"folder": "data/revamp/derived/baci_hs92"}],
        value={"n": r["n"], "median_pci_2024": r["median_pci_2024"]},
        reported={"new_products": r["new_products"], "density_of_the_50_most_complex_not_exported": dw},
        conventions=["a product absent from a year's matrix (no exporter in the sample) counts as RCA below 0.5 and "
                     "never as above 1"])


# ── TR-8b ────────────────────────────────────────────────────────────────────────────────────────────────────
def hs12_to_hs92_headings() -> dict[str, set[str]]:
    m: dict[str, set[str]] = {}
    for r in csv.DictReader(open(tc.INPUTS / "concordances" / "hs12_hs92.csv")):
        m.setdefault(r["from"][:4], set()).add(r["to"][:4])
    return m


def compute_tr8b(lists: dict[str, list[str]], conv: dict[str, set[str]], top=50) -> dict:
    o_years = R.overlap(lists["HS92 2020-2022"], lists["HS92 2022-2024"], top)
    oc = R.overlap_converted(lists["HS92 2022-2024"], lists["HS12 2022-2024"], conv, top)
    return {"status": R.tr8b_outcome(o_years, oc["overlap"], tc.TR8B["stable"], tc.TR8B["unstable"]),
            "overlap_years": o_years, "overlap_classifications": oc["overlap"],
            "overlap_classifications_reverse": oc["reverse_overlap"], "shared_classifications": oc["shared"]}


def run_tr8b() -> dict:
    import pandas as pd
    frames = {"HS92": pd.read_parquet(CPX / "hs92.parquet"), "HS12": pd.read_parquet(CPX / "hs12.parquet")}
    conv = hs12_to_hs92_headings()
    lists, lists100 = {}, {}
    for name, (ed, (a, b)) in tc.TR8B["windows"].items():
        df = frames[ed]
        dens = by_year(df, "density")
        mcp_last = by_year(df, "mcp")[b]
        years = tuple(range(a, b + 1))
        lists[name] = R.shortlist(dens, {h: int(m) for h, m in mcp_last.items()}, years, tc.TR8B["top"])
        lists100[name] = R.shortlist(dens, {h: int(m) for h, m in mcp_last.items()}, years, tc.TR8B["also_top"])
    r = compute_tr8b(lists, conv, tc.TR8B["top"])
    r100 = compute_tr8b(lists100, conv, tc.TR8B["also_top"])
    return tc.record(
        "TR-8b", "Is the 'what next' shortlist stable across classifications and years?",
        "The shortlist: the 50 products with the highest density among those Indonesia does not export competitively "
        "(M = 0 in the window's last year), density averaged over the window's three years. Lists: HS92 2020-2022; "
        "HS92 2022-2024; HS12 2022-2024 (same rules on BACI HS12, converted to HS92 headings through WITS's HS 2012 -> "
        "HS 1988/92 concordance; an HS12 heading matches an HS92 heading if any of its 6-digit lines maps into it). "
        "Overlap = shared products / 50. Stable: both overlaps at least 60%. Unstable, shown only as a band of examples: "
        "either below 40%. Otherwise partly stable.", r["status"],
        inputs=tc.inputs_identity("concordances") + [{"folder": "data/revamp/derived/complexity"}],
        value={k: r[k] for k in ("overlap_years", "overlap_classifications")},
        reported={"lists": lists, "overlap_classifications_reverse_count": r["overlap_classifications_reverse"],
                  "top_100": {k: r100[k] for k in ("overlap_years", "overlap_classifications",
                                                   "overlap_classifications_reverse")}},
        conventions=["shared products between classifications: the HS92 list's headings found in the HS12 list "
                     "converted to HS92 headings (the reverse count, HS12 headings matching any HS92 list heading, is "
                     "reported)", "a product needs a density in each of the window's three years"])


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-8a": run_tr8a, "TR-8b": run_tr8b}[cid]()
