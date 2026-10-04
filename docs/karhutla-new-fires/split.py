"""New versus continuing fires in the first version's held-out forecasts (lead 1, forecast path).
Categories, by what was detected in the week before the issue day:
  continuing   - fire in the same 0.25 deg square (fire_7d > 0)
  spreading_in - none in the square, but fire in one of its 8 neighbours (nbr_fire_7d > 0)
  isolated_new - none in the square or its neighbours
"""
import json, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score as auc
CATS = ["continuing", "spreading_in", "isolated_new"]
def cat(df):
    f7, n7 = df.fire_7d.fillna(0), df.nbr_fire_7d.fillna(0)
    return np.where(f7 > 0, "continuing", np.where(n7 > 0, "spreading_in", "isolated_new"))
def panel(years):
    p = pd.concat([pd.read_parquet(f"{y}.parquet", columns=["cell", "day", "fire_7d", "nbr_fire_7d"]) for y in years])
    p["day"] = pd.to_datetime(p["day"]); return p
out = {}
# ---- held-out seasons 2016-2018 (the 400,000-row sample) ----
o = pd.read_parquet("risk_oof.parquet")
for lead in (1, 3):
    s = o[(o.lead == lead) & (o.path == "forecast")].copy(); s["day"] = pd.to_datetime(s["day"])
    m = s.merge(panel([2016, 2017, 2018]), on=["cell", "day"], how="left")
    m["cat"] = cat(m)
    r = {"rows": len(m), "joined": int(m.fire_7d.notna().sum()),
         "persist_hit_agreement": float(((m.fire_7d.fillna(0) > 0).astype(int) == m.persist_hit).mean()),
         "positives": int(m.y.sum()), "base_rate": float(m.y.mean()),
         "share_of_fires": {c: float(((m.y == 1) & (m.cat == c)).sum() / m.y.sum()) for c in CATS}}
    r["auc_within"] = {c: {"n": int((m.cat == c).sum()), "fire_rate": float(m[m.cat == c].y.mean()),
                           "model": float(auc(m[m.cat == c].y, m[m.cat == c].p)),
                           "clim": float(auc(m[m.cat == c].y, m[m.cat == c].p_clim))} for c in CATS}
    q = m[m.cat != "continuing"]
    r["auc_quiet_square"] = {"model": float(auc(q.y, q.p)), "clim": float(auc(q.y, q.p_clim)), "fire_rate": float(q.y.mean())}
    k = int(0.05 * len(m))
    r["pooled_top5"] = {}
    for col in ("p", "p_clim", "p_persist"):
        top = m.nlargest(k, col)
        r["pooled_top5"][col] = {"overall": float(top.y.sum() / m.y.sum()),
                                 **{c: float(((top.y == 1) & (top.cat == c)).sum() / ((m.y == 1) & (m.cat == c)).sum()) for c in CATS}}
    r["daily_top5"] = {}
    for col in ("p", "p_clim", "p_persist"):
        rk = m.groupby("day")[col].rank(ascending=False, method="first"); nd = m.groupby("day")[col].transform("size")
        sel = m[rk <= np.ceil(0.05 * nd)]
        r["daily_top5"][col] = {"overall": float(sel.y.sum() / m.y.sum()), "precision": float(sel.y.mean()),
                                **{c: float(((sel.y == 1) & (sel.cat == c)).sum() / ((m.y == 1) & (m.cat == c)).sum()) for c in CATS}}
    kq = int(0.10 * len(q))
    r["quiet_top10"] = {"model": float(q.nlargest(kq, "p").y.sum() / q.y.sum()), "clim": float(q.nlargest(kq, "p_clim").y.sum() / q.y.sum())}
    r["calibration"] = {c: {"mean_p": float(m[m.cat == c].p.mean()), "observed": float(m[m.cat == c].y.mean())} for c in CATS}
    out[f"heldout_2016_2018_lead{lead}"] = r
# ---- crisis years never trained on (2015, 2019), lead 1 ----
a = pd.read_parquet("risk_anchors.parquet"); a = a[a.lead == 1].copy(); a["day"] = pd.to_datetime(a["day"])
m = a.merge(panel([2015, 2019]), on=["cell", "day"], how="left"); m["cat"] = cat(m)
for yr in (2015, 2019):
    s = m[m.day.dt.year == yr]
    q = s[s.cat != "continuing"]
    out[f"anchor_{yr}_lead1"] = {"rows": len(s), "positives": int(s.y.sum()),
        "share_of_fires": {c: float(((s.y == 1) & (s.cat == c)).sum() / s.y.sum()) for c in CATS},
        "auc_all": float(auc(s.y, s.p)),
        "auc_within": {c: float(auc(s[s.cat == c].y, s[s.cat == c].p)) for c in CATS},
        "auc_quiet_square": float(auc(q.y, q.p))}
json.dump(out, open("split_results.json", "w"), indent=1)
print(json.dumps(out, indent=1))
