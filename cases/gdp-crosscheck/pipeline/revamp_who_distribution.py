"""M-1, M-2, M-4, M-5: who shared in growth (measures, no pass mark; spec revamp-2026-10.md).

M-1  spending growth for each tenth: World Bank PIP, national Susenas consumption, comparable spells only, real
     (2021 PPP). Decile mean = survey mean x decile share x 10; growth = annualised. Periods inside the 2015-2025
     spell match G-W1's windows (2015-2019, 2019-2025, 2015-2025); earlier spells (2005-2010, 2011-2014) for context.
M-2  BPS Gini (var 98, national, March and September) and the bottom 40%'s share of spending (BPS press releases).
M-4  poverty on the national line (BPS var 192) and on the World Bank's $3.00, $4.20 and $8.30 lines (PIP, 2021 PPP).
M-5  WID top 1% and top 10% shares of pre-tax national income (to 2018) and the ILO labour share of GDP (SDG 10.4.1).
"""

from __future__ import annotations

import csv
import html
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import requests

import revamp_who_common as C

PIP = "https://api.worldbank.org/pip/v1"
CURL = {"User-Agent": "curl/8.7.1", "Accept": "*/*"}
LINES = (3.0, 4.2, 8.3)
SPELL_PERIODS = [(2005, 2010), (2011, 2014), (2015, 2019), (2019, 2025), (2015, 2025), (2019, 2022), (2022, 2025)]
API_TABLE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{{year-1900}}/key/{{KEY}}/"
API_PR = "https://webapi.bps.go.id/v1/api/view/model/pressrelease/lang/ind/domain/0000/id/{id}/key/{{KEY}}/"
OWID = {"top1": "https://ourworldindata.org/grapher/income-share-top-1-before-tax-wid.csv?country=IDN&csvType=full",
        "top10": "https://ourworldindata.org/grapher/income-share-top-10-before-tax-wid.csv?country=IDN&csvType=full",
        "labour": "https://ourworldindata.org/grapher/labor-share-of-gdp.csv?country=IDN&csvType=full"}
ILOSTAT = "https://rplumber.ilo.org/data/indicator/?id=SDG_1041_NOC_RT_A&ref_area=IDN&format=.csv"
B40_BRS = {"2024-09": 149577, "2025-03": 149612, "2025-09": 167899, "2026-03": 167934}


def cached_get(url: str, dest: Path, headers=None) -> bytes:
    if dest.exists():
        return dest.read_bytes()
    r = requests.get(url, headers=headers or C.UA, timeout=180)
    r.raise_for_status()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(r.content)
    return r.content


def pip_rows() -> tuple[pd.DataFrame, dict]:
    info = json.loads(cached_get(f"{PIP}/pip-info", C.RAW / "pip" / "pip-info.json"))
    frames = []
    for pl in LINES:
        b = cached_get(f"{PIP}/pip?country=IDN&year=all&povline={pl}&fill_gaps=false&format=csv",
                       C.RAW / "pip" / f"pip_IDN_{pl}.csv")
        d = pd.read_csv(io.BytesIO(b))
        d = d[d.reporting_level == "national"].copy()
        d["line"] = pl
        frames.append(d)
    return pd.concat(frames), info


def m1_m4_pip():
    d, info = pip_rows()
    base = d[d.line == 3.0].set_index("reporting_year")
    versions = info.get("available_data_versions") or []
    ver = {"release": next((v for v in versions if "_2021_" in v), None),
           "basis": "default PIP release at the pull (first 2021-PPP entry of pip-info's available_data_versions)",
           "server_time": (info.get("server_time") or [None])[0]}
    dec = []
    for y, r in base.iterrows():
        for k in range(1, 11):
            dec.append({"year": int(y), "decile": k, "share": float(r[f"decile{k}"]),
                        "mean_ppp2021_per_day": float(r["mean"]) * float(r[f"decile{k}"]) * 10,
                        "spell": r["comparable_spell"], "estimation_type": r.get("estimation_type")})
    dd = pd.DataFrame(dec)
    dd.to_csv(C.WHO / "deciles.csv", index=False)
    growth = []
    for a, b in SPELL_PERIODS:
        if a not in base.index or b not in base.index:
            continue
        if base.loc[a, "comparable_spell"] != base.loc[b, "comparable_spell"]:
            continue
        for k in range(1, 11):
            ma = dd[(dd.year == a) & (dd.decile == k)].mean_ppp2021_per_day.iloc[0]
            mb = dd[(dd.year == b) & (dd.decile == k)].mean_ppp2021_per_day.iloc[0]
            growth.append({"period": f"{a}-{b}", "spell": base.loc[a, "comparable_spell"], "decile": k,
                           "annual_growth_pct": round(((mb / ma) ** (1 / (b - a)) - 1) * 100, 2)})
        growth.append({"period": f"{a}-{b}", "spell": base.loc[a, "comparable_spell"], "decile": "mean",
                       "annual_growth_pct": round(((base.loc[b, "mean"] / base.loc[a, "mean"]) ** (1 / (b - a)) - 1) * 100, 2)})
    gg = pd.DataFrame(growth)
    gg.to_csv(C.WHO / "deciles_growth.csv", index=False)
    pov = d[["reporting_year", "line", "headcount", "comparable_spell"]].rename(columns={"reporting_year": "year"})
    pov["headcount_pct"] = (pov.headcount * 100).round(2)
    pip_inputs = {"dataset": "Poverty and Inequality Platform, Indonesia national (Susenas consumption), "
                             "fill_gaps=false", "publisher": "World Bank", "vintage": ver,
                  "url": f"{PIP}/pip?country=IDN&year=all&povline=3&fill_gaps=false&format=csv",
                  "licence": "CC BY 4.0"}
    return dd, gg, pov, pip_inputs, base


def bps_series():
    g, m98 = C.bps_table(98, (2002, 2026))
    gini = [{"year": int(r["year"]), "period": r["period_label"], "area": r["cat_label"], "gini": r["value"]} for r in g
            if str(r["item_label"]).strip().upper() == "INDONESIA"]
    p, m192 = C.bps_table(192, (2002, 2026))
    pov = [{"year": int(r["year"]), "period": r["period_label"], "area": r["cat_label"], "p0_pct": r["value"]} for r in p
           if str(r["item_label"]).strip().upper() == "INDONESIA"]
    return pd.DataFrame(gini), pd.DataFrame(pov), m98, m192


def b40_quotes():
    """Every BPS press release on spending inequality ('ketimpangan'), 2014 onward: the bottom-40% share sentence.

    The survey month is read from the sentence when it names one, else from the release month (BPS releases
    September results in January-February and March results in July-August)."""
    import urllib.parse
    key = C.env("BPS_API_KEY")
    rel = {}
    for page in range(1, 15):
        url = (f"https://webapi.bps.go.id/v1/api/list/model/pressrelease/lang/ind/domain/0000/page/{page}/key/{key}/"
               f"keyword/{urllib.parse.quote('ketimpangan')}/")
        j = C._bps_get(url, C.RAW / "bps" / "0000" / "prlist" / f"ketimpangan_p{page}.json")
        d = (j or {}).get("data")
        if not d or len(d) < 2 or not d[1]:
            break
        for r in d[1]:
            rel[r["brs_id"]] = r
        if page >= int(d[0].get("pages") or 1):
            break
    months = {"maret": "03", "september": "09"}
    out = []
    for brs, r in sorted(rel.items(), key=lambda kv: kv[1].get("rl_date") or ""):
        if (r.get("rl_date") or "") < "2014":
            continue
        ab = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", r.get("abstract") or "")))
        sents = [x.group(0).strip() for x in re.finditer(r"[^.]*40 persen terbawah[^.]*\.", ab)
                 if not re.search(r"perkotaan|perdesaan|pedesaan|kota|desa", x.group(0), re.I)]
        for sent in sents:
            pairs = re.findall(r"(\d{2},\d{2})\s*(?:persen)?\s*pada\s+(Maret|September)\s+(\d{4})", sent)
            if pairs:
                pts = [(f"{y}-{months[mo.lower()]}", v) for v, mo, y in pairs]
            else:
                mv = re.search(r"sebesar ([\d,]+) persen", sent)
                if not mv:
                    continue
                mm = re.search(r"(Maret|September) (\d{4})", sent)
                if mm:
                    per = f"{mm.group(2)}-{months[mm.group(1).lower()]}"
                else:
                    y, mo = int(r["rl_date"][:4]), int(r["rl_date"][5:7])
                    per = f"{y - 1}-09" if mo <= 3 else f"{y}-03"
                pts = [(per, mv.group(1))]
            for per, v in pts:
                out.append({"period": per, "brs_id": brs, "released": r.get("rl_date"), "title": r.get("title"),
                            "share_pct": float(v.replace(",", ".")), "quote": sent, "url": API_PR.format(id=brs)})
    seen, uniq = set(), []
    for x in sorted(out, key=lambda x: (x["period"], x["released"])):
        if x["period"] not in seen:
            seen.add(x["period"])
            uniq.append(x)
    return uniq


WID_DATA = "https://wid.world/bulk_download/WID_data_ID.csv"
WID_META = "https://wid.world/bulk_download/WID_metadata_ID.csv"


def wid_ilo():
    """WID's own Indonesia file (pre-tax national income shares, equal-split adults, sptincj992), checked against
    OWID's copy. WID repeats its 2018 values unchanged in later years; the series is reported to 2018."""
    wb = cached_get(WID_DATA, C.RAW / "wid" / "WID_data_ID.csv", headers=CURL)
    cached_get(WID_META, C.RAW / "wid" / "WID_metadata_ID.csv", headers=CURL)
    d = pd.read_csv(io.BytesIO(wb), sep=";", low_memory=False)
    s = d[(d.variable == "sptincj992") & d.percentile.isin(["p99p100", "p90p100"])]
    w = s.pivot_table(index="year", columns="percentile", values="value").reset_index()
    w = w.rename(columns={"p99p100": "top1", "p90p100": "top10"})
    w["top1"], w["top10"] = (w.top1 * 100).round(2), (w.top10 * 100).round(2)
    last_new = int(max(y for y in w.year if not ((w.loc[w.year == y, "top1"].iloc[0] == w.loc[w.year == 2018, "top1"].iloc[0])
                                                 and y > 2018)))
    carried = sorted(int(y) for y in w.year if y > 2018)
    top = {}
    for k in ("top1", "top10"):
        b = cached_get(OWID[k], C.RAW / "owid" / f"{k}.csv")
        o = pd.read_csv(io.BytesIO(b))
        top[k] = o[o.Code == "IDN"].iloc[:, [2, 3]].set_axis(["year", k], axis=1)
    owid = top["top1"].merge(top["top10"], on="year", how="outer")
    chk = w.merge(owid, on="year", suffixes=("", "_owid"))
    max_diff = float(max((chk.top1 - chk.top1_owid).abs().max(), (chk.top10 - chk.top10_owid).abs().max()))
    wid = w[w.year <= 2018].sort_values("year")
    wid_meta = {"variable": "sptincj992 (share of pre-tax national income, equal-split adults)",
                "last_estimate_year": last_new, "later_years_repeat_2018": carried, "max_abs_diff_vs_owid_pp": max_diff}
    ilo_src, lab = None, None
    try:
        b = cached_get(ILOSTAT, C.RAW / "ilostat" / "SDG_1041_NOC_RT_A_IDN.csv")
        d = pd.read_csv(io.BytesIO(b))
        tcol = [c for c in d.columns if c.lower() in ("time", "time.label")][0]
        vcol = [c for c in d.columns if c.lower() in ("obs_value", "obs.value")][0]
        scol = [c for c in d.columns if c.lower() in ("obs_status", "obs_status.label")]
        lab = d[[tcol, vcol] + scol[:1]].set_axis(["year", "labour_share_pct"] + (["obs_status"] if scol else []), axis=1)
        lab = lab.sort_values("year")
        ilo_src = {"dataset": "ILOSTAT SDG indicator 10.4.1, labour share of GDP (SDG_1041_NOC_RT_A), Indonesia",
                   "publisher": "International Labour Organization", "url": ILOSTAT,
                   "licence": "ILO terms of use (attribution)"}
    except Exception as exc:                                    # primary unreachable: OWID's copy, said so
        b = cached_get(OWID["labour"], C.RAW / "owid" / "labour.csv")
        d = pd.read_csv(io.BytesIO(b))
        lab = d[d.Code == "IDN"].iloc[:, [2, 3]].set_axis(["year", "labour_share_pct"], axis=1)
        ilo_src = {"dataset": "ILO modelled estimates, SDG 10.4.1 labour share of GDP, via Our World in Data",
                   "publisher": "ILO (republished by OWID)", "url": OWID["labour"], "licence": "CC BY 4.0 (OWID)",
                   "note": f"ILOSTAT not reached ({type(exc).__name__}); figures still to be matched to ILOSTAT"}
    return wid, lab, ilo_src, wid_meta


def main() -> None:
    dd, gg, pip_pov, pip_in, base = m1_m4_pip()
    gini, pov, m98, m192 = bps_series()
    b40 = b40_quotes()
    wid, lab, ilo_src, wid_meta = wid_ilo()
    gini.to_csv(C.WHO / "gini_bps.csv", index=False)
    pd.DataFrame(b40).drop(columns=["quote", "url"]).to_csv(C.WHO / "bottom40_bps.csv", index=False)
    pov.to_csv(C.WHO / "poverty_bps.csv", index=False)
    pip_pov.to_csv(C.WHO / "poverty_pip.csv", index=False)
    wid.to_csv(C.WHO / "wid_top_shares.csv", index=False)
    lab.to_csv(C.WHO / "labour_share.csv", index=False)

    piv = gg.pivot(index="period", columns="decile", values="annual_growth_pct")
    C.write_result("measures", "M-1", {
        "id": "M-1", "status": "pass", "outcome": "measured", "value": None, "ci": None, "pass_mark": "none (measure)",
        "annual_growth_pct_by_decile": {p: {str(k): v for k, v in row.dropna().items()} for p, row in piv.iterrows()},
        "inputs": [pip_in],
        "notes": ["Comparable spells only (PIP's comparable_spell); periods that cross a spell are not computed.",
                  "Decile mean consumption = PIP mean (2021 PPP $ a day) x decile share x 10; annualised growth.",
                  "Susenas under-records the richest households: decile 10 is the richest surveyed tenth.",
                  "Different households each year (not a panel)."],
        "tables": ["data/revamp/who/deciles.csv", "data/revamp/who/deciles_growth.csv"]})
    C.write_result("measures", "M-2", {
        "id": "M-2", "status": "pass", "outcome": "measured", "value": None, "ci": None, "pass_mark": "none (measure)",
        "gini_national": gini[gini.area == "Perkotaan+Perdesaan"].sort_values(["year", "period"])
                         .tail(6).to_dict("records"), "bottom40_share": b40,
        "inputs": [{"dataset": "Gini Ratio Menurut Provinsi dan Daerah (var 98)", "publisher": "BPS",
                    "vintage": "WebAPI pull", "url": API_TABLE.format(var=98), "licence": C.BPS_LICENCE},
                   {"dataset": "BPS press releases on spending inequality (bottom 40% share)", "publisher": "BPS",
                    "url": API_PR.format(id="{brs_id}"), "licence": C.BPS_LICENCE}],
        "notes": ["BPS's Gini is on Susenas consumption per person, nominal; the bottom-40% share is BPS's 'ukuran "
                  "ketimpangan Bank Dunia'. BPS used grouped data until 2009 (Yusuf, Sumner and Rum 2014), so 2010-2011 "
                  "mixes a method change with inequality."],
        "tables": ["data/revamp/who/gini_bps.csv", "data/revamp/who/bottom40_bps.csv"]})
    pv = pip_pov.pivot(index="year", columns="line", values="headcount_pct")
    C.write_result("measures", "M-4", {
        "id": "M-4", "status": "pass", "outcome": "measured", "value": None, "ci": None, "pass_mark": "none (measure)",
        "pip_headcount_pct": {str(int(y)): {f"${l:.2f}": float(v) for l, v in r.items()} for y, r in pv.tail(11).iterrows()},
        "bps_p0_national_pct": pov[pov.area == "Jumlah"].sort_values(["year", "period"]).tail(8).to_dict("records"),
        "inputs": [pip_in, {"dataset": "Persentase Penduduk Miskin (P0) Menurut Provinsi dan Daerah (var 192)",
                            "publisher": "BPS", "url": API_TABLE.format(var=192), "licence": C.BPS_LICENCE}],
        "notes": ["Both measures use the same Susenas data; the gap is where the line is drawn.",
                  "World Bank lines in 2021 PPP: $3.00 (extreme), $4.20 (lower-middle-income), $8.30 (upper-middle-income)."],
        "tables": ["data/revamp/who/poverty_bps.csv", "data/revamp/who/poverty_pip.csv"]})
    C.write_result("measures", "M-5", {
        "id": "M-5", "status": "inconclusive" if "OWID" in ilo_src.get("publisher", "") else "pass",
        "outcome": "measured", "value": None, "ci": None, "pass_mark": "none (measure)",
        "wid_last": wid.dropna().tail(1).to_dict("records"), "labour_share_selected": lab[lab.year.isin([2014, 2019, 2022, 2025])].to_dict("records"),
        "wid": wid_meta,
        "inputs": [{"dataset": "WID Indonesia country file, sptincj992, percentiles p99p100 and p90p100",
                    "publisher": "World Inequality Database (WID.world)", "vintage": "file of 2026-10-15",
                    "url": WID_DATA, "licence": "WID: free to use with citation (WID.world)",
                    "note": f"matches OWID's copy to {wid_meta['max_abs_diff_vs_owid_pp']:.2f} points"},
                   ilo_src],
        "notes": ["WID combines surveys, tax data and national accounts; much of Indonesia's top share is imputed.",
                  "WID's file repeats the 2018 shares unchanged for every later year (carried forward, not new "
                  "estimates), so the series is shown to 2018 as the spec says.",
                  "The ILO labour share is modelled and imputes a wage for the self-employed.",
                  "ILOSTAT's current release differs slightly from the copy the research read through OWID (ILO modelled "
                  "estimates, May 2025): e.g. 2025 58.20 against 58.4, 2019 58.51 against 58.4, 2014 61.42 against 61.4. "
                  "ILOSTAT's figures are the ones recorded; 2026 is a model projection and is left out of the page."],
        "tables": ["data/revamp/who/wid_top_shares.csv", "data/revamp/who/labour_share.csv"]})
    print(piv.round(2).to_string())
    print("B40:", [(x["period"], x["share_pct"]) for x in b40]); print("ILO source:", ilo_src["publisher"])


if __name__ == "__main__":
    main()
