"""Question 7: TR-7a and TR-7b.

    python3 -I pipeline/tr_check_payoff.py TR-7a|TR-7b

TR-7a's regressors are BPS's quarterly export values, sums of months (spec "Records"). The WebAPI's monthly records
start in January 2023 and the annual books give years, not quarters, so a quarter before 2023 has no BPS value: the
regression sample is every quarter from 2010Q1 to the latest at the run with y and all six regressors (each export
series in the quarter and four quarters earlier). The spec's floor then applies: not run with fewer than 40 complete
quarters.

TR-7b reads data/revamp/inputs/sakernas/manufacturing_employment.csv (province, year, employed, source, where):
people working whose main industry is manufacturing, August rounds of Sakernas, 2014 and 2025.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402
import tr_rules as R  # noqa: E402

SERIES = {"nickel": tc.NICKEL_ORE + tc.NICKEL_CHAIN, "coal": tc.COAL, "palm": tc.PALM}


def seki_quarters(rows: list[dict]) -> tuple[dict[tuple[int, int], float], dict]:
    """SEKI V.4 row 13 by quarter, from the saved table's rows (year, quarter, paid_musd) in the table's own order.

    The saved table's year labels drift from 2020 on (spec Amendment 7: one year holds 7 quarter rows, another 1),
    while its quarter columns run in order. So each row's period is the table's own: the first row's year and quarter,
    then the next quarter for each row in turn, every row's quarter label checked against it. A quarter label out of
    order stops the reader; nothing is guessed."""
    out, y, q, moved = {}, None, None, 0
    for i, r in enumerate(rows):
        if i == 0:
            y, q = int(r["year"]), int(r["quarter"])
        else:
            y, q = (y + 1, 1) if q == 4 else (y, q + 1)
            if int(r["quarter"]) != q:
                raise ValueError(f"SEKI row {i + 1}: quarter label Q{r['quarter']} where the table's order gives "
                                 f"{y}Q{q}")
        moved += int(int(r["year"]) != y)
        out[(y, q)] = float(r["paid_musd"])
    info = {"rows": len(rows), "first": f"{min(out)[0]}Q{min(out)[1]}" if out else None,
            "last": f"{max(out)[0]}Q{max(out)[1]}" if out else None, "year_labels_not_matching_the_order": moved}
    return out, info


def quarterly_exports(monthly: dict[str, dict[tuple[int, int], float]]) -> dict[str, dict[tuple[int, int], float]]:
    """{series: {(year, month): US$}} -> {series: {(year, quarter): US$ million}} for quarters with all three months."""
    out = {}
    for name, m in monthly.items():
        q = {}
        for (y, mo) in m:
            q.setdefault((y, (mo - 1) // 3 + 1), []).append(m[(y, mo)])
        out[name] = {k: sum(v) / 1e6 for k, v in q.items() if len(v) == 3}
    return out


def tr7a_frame(y: dict[tuple[int, int], float], xq: dict[str, dict[tuple[int, int], float]], first=(2010, 1)):
    import pandas as pd
    rows = []
    for (yr, q) in sorted(y):
        if (yr, q) < first:
            continue
        lag = (yr - 1, q)
        rec = {"year": yr, "quarter": q, "qindex": yr * 4 + q, "y": y[(yr, q)]}
        ok = True
        for name, s in xq.items():
            if (yr, q) not in s or lag not in s:
                ok = False
                break
            rec[name], rec[f"{name}_l4"] = s[(yr, q)], s[lag]
        if ok:
            rows.append(rec)
    return pd.DataFrame(rows)


def compute_tr7a(df) -> dict:
    n = len(df)
    if n < tc.TR7A["min_quarters"]:
        return {"status": R.tr7a_outcome(None, None, None, n, tc.TR7A["mark"], tc.TR7A["min_quarters"]),
                "n_quarters": n}
    fit = R.tr7a_fit(df, nw_lags=tc.TR7A["nw_lags"])
    st = R.tr7a_outcome(fit["b"], fit["lo"], fit["hi"], n, tc.TR7A["mark"], tc.TR7A["min_quarters"])
    no_lags = R.tr7a_fit(df, nickel=("nickel",), others=("coal", "palm"), nw_lags=tc.TR7A["nw_lags"])
    return {"status": st, "n_quarters": n, "fit": fit, "without_lagged_terms": no_lags}


def run_tr7a() -> dict:
    import tr_bps_data as bd
    y, seki_info = seki_quarters(list(csv.DictReader(open(tc.INPUTS / "seki" / "equity_income_paid.csv"))))
    monthly = {}
    for name, pre in SERIES.items():
        s = bd.monthly("X", pre)
        monthly[name] = {(int(a), int(b)): float(v) for (a, b), v in s["value_usd"].items()}
    xq = quarterly_exports(monthly)
    df = tr7a_frame(y, xq, tc.TR7A["first_q"])
    r = compute_tr7a(df)
    # reported: a yearly version, 2010-2025 (sums of quarters; BPS years from the books before 2023)
    yearly = {}
    try:
        ys = tuple(range(2009, 2026))
        ann = {name: bd.annual("X", pre, ys) for name, pre in SERIES.items()}
        yy = {yr: sum(y[(yr, q)] for q in (1, 2, 3, 4)) for yr in range(2010, 2026) if all((yr, q) in y for q in (1, 2, 3, 4))}
        rows = []
        for yr in sorted(yy):
            rec = {"qindex": yr, "quarter": 1, "y": yy[yr]}
            if all(ann[n].get(yr) is not None and ann[n].get(yr - 1) is not None for n in SERIES):
                for n in SERIES:
                    rec[n], rec[f"{n}_l4"] = ann[n][yr] / 1e6, ann[n][yr - 1] / 1e6
                rows.append(rec)
        import pandas as pd
        ydf = pd.DataFrame(rows)
        if len(ydf) >= 10:
            import statsmodels.api as sm
            X = sm.add_constant(ydf[["nickel", "nickel_l4", "coal", "coal_l4", "palm", "palm_l4"]].assign(
                trend=range(1, len(ydf) + 1)))
            res = sm.OLS(ydf["y"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
            w = [1.0 if c in ("nickel", "nickel_l4") else 0.0 for c in X.columns]
            import numpy as np
            b = float(np.dot(w, res.params.values))
            se = float(math.sqrt(np.dot(w, res.cov_params().values @ np.array(w))))
            yearly = {"years": [int(v) for v in ydf.qindex], "b": b, "lo": b - R.Z975 * se, "hi": b + R.Z975 * se,
                      "spec": "OLS on yearly sums: the same year and the year before, linear trend, Newey-West 1 lag"}
        else:
            yearly = {"not computed": f"{len(ydf)} complete years"}
    except Exception as e:                       # reported only; the decisive result does not depend on it
        yearly = {"not computed": str(e)[:200]}
    first_q = df.sort_values("qindex").iloc[0] if len(df) else None     # the first and last quarters in order
    last_q = df.sort_values("qindex").iloc[-1] if len(df) else None
    span = (f"{int(first_q.year)}Q{int(first_q.quarter)}-{int(last_q.year)}Q{int(last_q.quarter)}"
            if len(df) else "none")
    return tc.record(
        "TR-7a", "Did profits paid abroad grow with nickel exports, allowing for coal and palm oil?",
        "Quarterly, 2010Q1 to the latest quarter at the run. y: Bank Indonesia's equity income paid on direct "
        "investment (SEKI V.4, row 13), US$ million. Regressors: BPS's quarterly export values (sums of months) of "
        "nickel ore plus the nickel chain, of coal and lignite (2701, 2702) and of palm oil (1511, 1513), each in the "
        "same quarter and four quarters earlier. OLS with a linear trend and quarter-of-year dummies; Newey-West "
        "standard errors with 4 lags. b = the sum of nickel's two coefficients. Profits paid abroad rose with nickel "
        "exports: b >= 0.10 and its 95% interval above zero. Linked, but under 10 cents a dollar: the interval above "
        "zero, b < 0.10. Fell as nickel exports rose: the interval below zero. Otherwise no clear link. Not run with "
        "fewer than 40 complete quarters.", r["status"],
        inputs=tc.inputs_identity("seki", "bps_api_codes", "bps_books"),
        value={k: v for k, v in r.items() if k != "status"}, sample=span,
        reported={"yearly_version": yearly}, seki_periods=seki_info,
        conventions=["SEKI's quarters: each row's year and quarter follow the table's own order of quarter columns, "
                     "every quarter label checked against it (spec Amendment 7; the saved year labels drift from "
                     "2020 on)",
                     "the 95% interval is b +/- 1.96 x its Newey-West (Bartlett, 4 lags) standard error",
                     "a quarter is complete when SEKI has y and BPS has all three months of each export series in it "
                     "and in the quarter four earlier", "BPS's monthly records come from the WebAPI, which starts in "
                     "January 2023; the annual books have no months"])


def run_tr7b() -> dict:
    rule = ("BPS's labour force survey (Sakernas), August rounds: people working whose main industry is manufacturing, "
            "summed over Central Sulawesi, Southeast Sulawesi and North Maluku, 2014 and 2025. The survey shows the "
            "parks' jobs: a rise of at least 100,000 and at least a doubling. A smaller rise than the parks report: a "
            "rise short of either. No rise in the survey: no rise.")
    p = tc.INPUTS / "sakernas" / "manufacturing_employment.csv"
    if not p.exists():
        return tc.record("TR-7b", "Do the parks' jobs show up in the official labour survey?", rule,
                         "Not computed: the Sakernas tables for the three provinces were not among the inputs",
                         missing=str(p.relative_to(tc.CASE)))
    rows = list(csv.DictReader(open(p)))
    e = {}
    for r in rows:
        e.setdefault(int(r["year"]), {})[r["province"]] = float(r["employed"])
    y1, y2 = tc.TR7B["years"]
    if not all(set(tc.TR7B["provinces"]) <= set(e.get(y, {})) for y in (y1, y2)):
        return tc.record("TR-7b", "Do the parks' jobs show up in the official labour survey?", rule,
                         "Not computed: a province-year is missing from the Sakernas input", have=e)
    s1 = sum(e[y1][p_] for p_ in tc.TR7B["provinces"])
    s2 = sum(e[y2][p_] for p_ in tc.TR7B["provinces"])
    r = R.tr7b_outcome(s1, s2, tc.TR7B["rise"], tc.TR7B["factor"])
    return tc.record("TR-7b", "Do the parks' jobs show up in the official labour survey?", rule, r["status"],
                     inputs=tc.inputs_identity("sakernas"),
                     value={"sum_2014": s1, "sum_2025": s2, "rise": r["rise"], "ratio": r["ratio"]},
                     reported={"each_province": e, "sources": {f"{r_['province']} {r_['year']}": r_.get("source")
                                                               for r_ in rows}})


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        {"TR-7a": run_tr7a, "TR-7b": run_tr7b}[cid]()
