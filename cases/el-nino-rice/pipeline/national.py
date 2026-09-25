"""Late, not only lost: BPS national monthly rice production, January-April against the rest.

Descriptive, not a check: these figures were seen before the checks were written (config.
DISCLOSED). It is the picture the case opens with, and the reason amount and timing are
measured separately everywhere after it.
"""

from __future__ import annotations

import json

import pandas as pd

from config import DATA, MAIN_HARVEST_MONTHS


def main() -> None:
    d = pd.read_parquet(DATA / "inputs" / "bps_national_month.parquet")
    d = d[d["month"].between(1, 12)].copy()
    t = d.pivot_table(index="year", columns="month", values="value", aggfunc="sum")
    full = t.dropna(how="any").index            # years with all twelve months
    rows = []
    for y in t.index:
        jan_apr = float(t.loc[y, list(MAIN_HARVEST_MONTHS)].sum())
        rest = float(t.loc[y, [m for m in range(5, 13)]].sum()) if y in full else None
        rows.append({"year": int(y), "jan_apr_t": round(jan_apr), "may_dec_t": round(rest) if rest else None,
                     "complete": bool(y in full)})
    for a, b in zip(rows, rows[1:]):
        b["jan_apr_change"] = round(b["jan_apr_t"] / a["jan_apr_t"] - 1, 4)
        if a["may_dec_t"] and b["may_dec_t"]:
            b["may_dec_change"] = round(b["may_dec_t"] / a["may_dec_t"] - 1, 4)
    out = {"unit": "tonnes of unhusked grain (BPS var 2345)", "years": rows,
           "monthly": [{"year": int(y), "month": int(m), "t": round(float(v))}
                       for (y, m), v in t.stack().dropna().items()]}
    (DATA / "national.json").write_text(json.dumps(out, indent=1))
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
