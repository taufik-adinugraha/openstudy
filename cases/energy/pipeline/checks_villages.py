#!/usr/bin/env python3
"""EN-8a and EN-8b, as frozen in spec/energy-2026-11.md. Table-sized: runs on the laptop.

EN-8a: can villages' own hours be trusted? Share of desa under 6 hours (Kemendesa item 167, 2025) by regency,
       against the share of villages with families not using electricity (Podes 2025, table 2.1).
       Usable if the rank correlation is at least 0.5, over regencies with at least 5 desa answering.
EN-8b: do villages with a listed government plant (ESDM One Map, off-grid APBN plants, 2011-2016) report more hours?
       Share above 12 hours in plant villages against other desa in the same regencies, averaged over regencies by
       plant villages. More if at least 10 points higher, with at least 200 matched villages.

Inputs are saved copies; the only network use is BPS's code bridge for kecamatan and desa names, cached."""
import json, re, subprocess, sys, tarfile, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "cases/energy"
RES = CASE / "data/research-2026-11/villages"
OUT = CASE / "data/checks"
BRIDGE = "https://sig.bps.go.id/rest-bridging/getwilayah"
PERIOD = "2025_2.2025"   # Kemendagri 2025 codes, as Indeks Desa 2025 uses them
UNDER6, ABOVE12 = "Tersedia <6 Jam Layanan Listrik di Desa", "Tersedia >12 Jam Layanan Listrik di Desa"
NOT_ANSWERED = "Tidak Teridentifikasi"


def commit() -> str:
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def hours() -> pd.DataFrame:
    """One row per desa, the later record where a desa appears twice (as in the readiness case's A6)."""
    rows = []
    with tarfile.open(RES / "kemendesa_id2025/q167_q133_pages.tar.gz") as t:
        for m in t.getmembers():
            if m.name.startswith("q167/") and m.name.endswith(".json") and not Path(m.name).name.startswith("._"):
                rows += [{k: r[k] for k in ("idrumusan", "kodedesa", "hasil")} for r in json.load(t.extractfile(m))["data"]]
    df = pd.DataFrame(rows).sort_values("idrumusan").drop_duplicates("kodedesa", keep="last")
    df["kode_desa"] = df.kodedesa.astype(str)
    bridge = pd.read_parquet(ROOT / "cases/energy-readiness/data/village/indeks_desa_2025.parquet")[["kode_desa", "regency_code"]].drop_duplicates("kode_desa")
    bridge["kode_desa"] = bridge.kode_desa.astype(str)
    return df.merge(bridge, on="kode_desa", how="left")


def en8a(h: pd.DataFrame) -> dict:
    p = pd.read_parquet(ROOT / "cases/energy-readiness/data/official/podes_2025.parquet")
    p = p[(p.level == "regency") & (p.table == "2.1") & (p.item == "families_not_using_electricity")][["code", "count"]]
    units = pd.read_parquet(ROOT / "cases/energy-readiness/data/official/podes_units_2025.parquet")
    units = units[units.level == "regency"][["code", "total"]]
    podes = p.merge(units, on="code")
    podes["share_podes"] = podes["count"] / podes["total"]
    a = h[h.hasil != NOT_ANSWERED].dropna(subset=["regency_code"]).groupby("regency_code").agg(n=("hasil", "size"), under6=("hasil", lambda s: (s == UNDER6).mean())).reset_index()
    a = a[a.n >= 5]
    m = a.merge(podes, left_on="regency_code", right_on="code")
    rho = m.under6.rank().corr(m.share_podes.rank())
    return {"id": "EN-8a", "rank_correlation": round(float(rho), 3), "regencies": len(m), "mark": 0.5, "outcome": "usable" if rho >= 0.5 else "not usable",
            "desa_answering": int(a.n.sum()), "desa_rows_without_regency": int(h.regency_code.isna().sum()), "commit": commit()}


def bridge(level: str, parent: str) -> list[dict]:
    cache = OUT / "bps_bridge" / f"{level}_{parent}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    url = BRIDGE + "?" + urllib.parse.urlencode({"level": level, "parent": parent, "periode_merge": PERIOD})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "openstudy.id research (curl-compatible)"}), timeout=40) as r:
                data = json.loads(r.read().decode())
            break
        except Exception:
            time.sleep(3 * (attempt + 1))
    else:
        return []
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(data))
    time.sleep(0.35)
    return data


def key(s: str, drop=("KABUPATEN", "KAB", "KOTA", "KECAMATAN", "KEC", "DISTRIK", "DESA", "KELURAHAN", "KEL", "KAMPUNG", "GAMPONG", "NAGARI")) -> str:
    words = [w for w in re.split(r"[\s.]+", re.sub(r"\(.*?\)", " ", str(s or "")).upper()) if w]
    while words and words[0] in drop:
        words = words[1:]
    return re.sub(r"[^A-Z0-9]", "", "".join(words))


def en8b(h: pd.DataFrame) -> dict:
    fs = json.loads((RES / "esdm_onemap/Pembangkit_Offgrid_APBN.features.json").read_text())
    plants = pd.DataFrame([f["attributes"] for f in (fs["features"] if isinstance(fs, dict) else fs)])
    reg = pd.read_parquet(ROOT / "cases/energy-readiness/data/official/regions.parquet")
    reg = reg[(reg.wave == 2024) & (reg.level == "regency")].copy()
    reg["k"] = reg.name.map(key)
    prov = pd.read_parquet(ROOT / "cases/energy-readiness/data/official/regions.parquet")
    prov = prov[(prov.wave == 2024) & (prov.level == "province")].set_index("code").name.map(key).to_dict()
    log = {"plants": len(plants), "regency_not_placed": 0, "kecamatan_not_placed": 0, "desa_not_placed": 0, "placed": 0}
    placed = []
    for r in plants.itertuples():
        kab, pv = key(r.kabupaten), key(r.provinsi)
        c = reg[reg.k == kab]
        if len(c) > 1:
            c = c[c.province_code.map(prov) == pv]
        if len(c) != 1:
            log["regency_not_placed"] += 1
            continue
        code = c.code.iloc[0]
        kec = [k for k in bridge("kecamatan", code) if key(r.kecamatan) in {key(k.get("nama_bps")), key(k.get("nama_dagri"))}]
        if len(kec) != 1:
            log["kecamatan_not_placed"] += 1
            continue
        des = [d for d in bridge("desa", kec[0]["kode_bps"]) if key(r.desa) in {key(d.get("nama_bps")), key(d.get("nama_dagri"))}]
        if len(des) != 1:
            log["desa_not_placed"] += 1
            continue
        log["placed"] += 1
        placed.append({"kode_desa": re.sub(r"\D", "", str(des[0].get("kode_dagri"))), "regency_bridge": code, "type": r.jenis_pemb, "year": r.tahun})
    pl = pd.DataFrame(placed).drop_duplicates("kode_desa")
    a = h[h.hasil != NOT_ANSWERED].dropna(subset=["regency_code"]).copy()
    a["above12"] = a.hasil == ABOVE12
    a["under6"] = a.hasil == UNDER6
    a["plant"] = a.kode_desa.isin(pl.kode_desa)
    in_hours = int(a.plant.sum())
    per = a.groupby(["regency_code", "plant"]).agg(n=("above12", "size"), above12=("above12", "mean"), under6=("under6", "mean")).unstack("plant")
    per = per.dropna(subset=[("n", True), ("n", False)])
    per = per[per[("n", False)] >= 5]
    w = per[("n", True)]
    d12 = float(((per[("above12", True)] - per[("above12", False)]) * w).sum() / w.sum() * 100)
    d6 = float(((per[("under6", True)] - per[("under6", False)]) * w).sum() / w.sum() * 100)
    used = int(w.sum())
    if used < 200:
        outcome = "too few matched"
    else:
        outcome = "more" if d12 >= 10 else "no visible difference"
    by_type = {}
    t = a.merge(pl[["kode_desa", "type"]], on="kode_desa", how="left")
    for ty, g in t[t.plant].groupby("type"):
        by_type[str(ty)] = {"villages": len(g), "share_above12": round(float(g.above12.mean()) * 100, 1)}
    return {"id": "EN-8b", "difference_points_above12": round(d12, 1), "difference_points_under6": round(d6, 1), "villages_compared": used, "regencies": len(per),
            "mark_points": 10, "mark_villages": 200, "outcome": outcome, "plant_villages_share_above12": round(float(a[a.plant].above12.mean()) * 100, 1),
            "same_regencies_others_share_above12": round(float(a[(~a.plant) & a.regency_code.isin(per.index)].above12.mean()) * 100, 1), "by_type_info_only": by_type,
            "placing": dict(log, unique_villages=len(pl), found_in_hours=in_hours), "commit": commit()}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    h = hours()
    a = en8a(h)
    (OUT / "EN-8a.json").write_text(json.dumps(a, indent=1))
    print(json.dumps(a))
    if a["outcome"] != "usable":
        print("EN-8a not usable: EN-8b is not reported, per the spec")
        sys.exit(0)
    b = en8b(h)
    (OUT / "EN-8b.json").write_text(json.dumps(b, indent=1))
    print(json.dumps(b))
