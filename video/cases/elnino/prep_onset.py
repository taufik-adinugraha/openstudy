#!/usr/bin/env python3
"""Pictures for the El Niño video's rains chapter, read from the el-nino-rice case's own records (its parquet files), once,
into assets-src/onset.json (visuals.py reads that, so the build needs no pandas):

- an example of BMKG's rule on one big rice regency of Java and one season: its ten-day rain from 1 August, the first
  stretch of 50 mm or more that was not followed by two more (a false start), and the real start, as the case dates it;
- the date the rains began in each of Java's rice regencies in one season (the order they light up on the relief).

    env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV uv run --no-project --python-preference only-managed \
        --with pandas --with pyarrow python3 video/cases/elnino/prep_onset.py
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CASE = HERE.parents[2] / "cases" / "el-nino-rice"
THR, FOLLOW = 50.0, 2                                     # the case's ONSET_RULE (pipeline/config.py), checked below
cfg = (CASE / "pipeline" / "config.py").read_text()
assert 'ONSET_RULE = {"dasarian_mm": 50.0, "following_dasarian": 2}' in cfg, "the case's onset rule changed"

d = pd.read_parquet(CASE / "data" / "regency_dasarian.parquet")
o = pd.read_parquet(CASE / "data" / "onset.parquet")
mp = json.loads((CASE / "web" / "src" / "data" / "map.json").read_text())
names = {r["c"]: r["n"] for r in mp["regencies"]}
outlook = {r["c"] for r in mp["regencies"] if r["st"] == "outlook"}
pm = {r["c"]: r.get("pm") or 0 for r in mp["regencies"]}


def season_rows(code, y):
    g = d[d.bps_code == code].sort_values(["year", "month", "das"]).reset_index(drop=True)
    a = g.index[(g.year == y) & (g.month == 8) & (g.das == 1)][0]
    b = g.index[(g.year == y + 1) & (g.month == 3) & (g.das == 3)][0]
    return g.iloc[a:b + FOLLOW + 1].reset_index(drop=True)


def example(code, y):
    g = season_rows(code, y)
    v = g.mm.to_numpy()
    hit = next((k for k in range(len(v) - FOLLOW) if (v[k:k + FOLLOW + 1] >= THR).all()), None)
    false = [k for k in range(hit or 0) if v[k] >= THR]
    return g, hit, false


# the example: among the big rice regencies of Java (the most paddy), a season whose rains had a false start, then began
best = None
for code in sorted(outlook, key=lambda c: -pm[c])[:12]:
    for y in range(2010, 2026):
        g, hit, false = example(code, y)
        if hit is None or not false or hit > 13 or hit < 6:
            continue
        rec = o[(o.bps_code == code) & (o.season == y)]
        if rec.empty or rec.iloc[0].status != "onset":
            continue
        score = (pm[code], -abs(hit - 10), y)
        if best is None or score > best[0]:
            best = (score, code, y, g, hit, false)
_, code, y, g, hit, false = best
rec = o[(o.bps_code == code) & (o.season == y)].iloc[0]
MON = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
import calendar
last = lambda yy, mm: calendar.monthrange(int(yy), int(mm))[1]
upto = min(len(g), hit + FOLLOW + 3)
ex = {"code": code, "name": names[code], "season": int(y), "onset_date": str(rec.onset_date), "onset_index": int(hit),
      "false_starts": [int(k) for k in false],
      "stretches": [{"label": f"{[1, 11, 21][int(r.das) - 1]}–{[10, 20, last(r.year, r.month)][int(r.das) - 1]} {MON[int(r.month)]}", "mm": round(float(r.mm), 1)}
                    for r in g.iloc[:upto].itertuples()]}
day = {1: 1, 2: 11, 3: 21}
first = g.iloc[hit]
assert str(rec.onset_date) == f"{int(first.year)}-{int(first.month):02d}-{day[int(first.das)]:02d}", "the example's start is not the case's"

# the order Java's rice regencies' rains began in one season (the latest complete season with every regency dated)
seasons = sorted(o.season.unique())
for s in reversed(seasons):
    rows = o[(o.season == s) & (o.bps_code.isin(outlook))]
    if (rows.status == "onset").sum() == len(outlook):
        break
order = rows.sort_values("onset_date")
lit = {"season": int(s), "order": [{"code": r.bps_code, "date": str(r.onset_date)} for r in order.itertuples()]}

out = HERE / "assets-src" / "onset.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({"rule": {"mm": THR, "following": FOLLOW}, "example": ex, "season_order": lit}, ensure_ascii=False, indent=1) + "\n")
print(f"  example: {ex['name']} ({code}), season {y}/{y + 1 - 2000:02d}: start {ex['onset_date']} (stretch {hit}), false starts {false}")
print(f"  season order: {s}/{s + 1 - 2000:02d}, {len(lit['order'])} regencies, {lit['order'][0]['date']} to {lit['order'][-1]['date']}")
