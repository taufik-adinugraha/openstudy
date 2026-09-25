"""Official rice statistics for the five regions: loaded, tidied, never compared with anything.

  Indonesia    BPS KSA harvested area by regency and month, West Java (the rice case's panel,
               reused), and every saved vintage of BPS's monthly provincial area and production
               with its 3-month "potensi" (data/bps_vintages/, written daily by snapshot_bps.py).
  Viet Nam     NSO PX-Web provincial tables by season (area, yield, production; 1995 to prel. 2025,
               pre-merger provinces). The PX-Web API does not expose the agriculture database, so
               each table is exported through the site's own form (hidden fields + every value
               selected + CSV), in English (the Vietnamese export loses its diacritics and rounds).
               The weekly crop-progress reports and An Giang's monthly reports: vn_reports.py.
  Philippines  PSA OpenSTAT (PX-Web API): palay area harvested and production by province,
               quarter and semester, irrigated / rain-fed, 1987-2026. POSTed as JSON (the
               json-stat2 output is broken: one value for the whole cube). No planted-area table.
  Thailand     OAE CKAN (catalog.oae.go.th): major and second rice, annual by province, and the
               MONTHLY planted area by province. The firewall answers curl/python user agents with
               418, so a named user agent is sent. Resource URLs are resolved by package_show on
               every run (their names are generic).
  Cambodia     CamStat SDMX (nsiws-stable-camstat-live.officialstatistics.org): paddy area and
               production by province and season (to 2016-2017), and the Cambodia Agriculture
               Survey tables 2019-2024 (planted and harvested area, production; no season).

Each source keeps its raw download in data/raw/official/ and writes a tidy
data/official/<source>.parquet; data/official/official.json records URLs, licence statements,
spans and failures. A source that fails is recorded as failed and the others still run.
"""

from __future__ import annotations

import glob
import hashlib
import html
import io
import json
import re
import time
import traceback

import pandas as pd
import requests

from config import DATA, RAW, REGIONS, RICE, UA

OUT = DATA / "official"
RAWO = RAW / "official"
UA_OAE = {"User-Agent": "openstudy-rice-season-watch/0.1 (research; +https://openstudy.id)"}


def save(name: str, content: bytes) -> str:
    RAWO.mkdir(parents=True, exist_ok=True)
    (RAWO / name).write_bytes(content)
    return hashlib.sha256(content).hexdigest()[:16]


# ── Indonesia ────────────────────────────────────────────────────────────────────────────
def bps() -> dict:
    kab = pd.read_parquet(RICE / "bps_kab_month.parquet")
    jb = kab[kab["province"] == "Jawa Barat"].copy()
    jb["karawang"] = jb["kab"].str.contains("Karawang", case=False)
    jb.to_parquet(OUT / "idn_bps_kab_month.parquet", index=False)
    rows, vint = [], []
    for f in sorted(glob.glob(str(DATA / "bps_vintages" / "*" / "*" / "*.json"))):
        j = json.loads(open(f).read())
        var = j["var"][0]
        saved, h = f.split("/")[-1].split(".")[0].split("_")
        vint.append({"var": var["val"], "label": var["label"], "file": f.split("bps_vintages/")[1], "saved": saved,
                     "hash": h, "last_update": j.get("last_update"), "note": var.get("note", "")})
        tv = j["turvar"][0]["val"]
        dc = j["datacontent"]
        for v in j["vervar"]:
            for t in j["tahun"]:
                for m in j["turtahun"]:
                    k = f"{v['val']}{var['val']}{tv}{t['val']}{m['val']}"
                    if k in dc:
                        rows.append({"var": var["val"], "saved": saved, "last_update": j.get("last_update"),
                                     "province_code": v["val"], "province": v["label"], "year": int(t["label"]),
                                     "month": int(m["val"]), "month_label": m["label"], "value": dc[k],
                                     "unit": var.get("unit")})
    v = pd.DataFrame(rows)
    v.to_parquet(OUT / "idn_bps_vintages.parquet", index=False)
    return {"kab_month": {"source": "cases/rice-security/data/bps_kab_month.parquet (BPS KSA, var 935)",
                          "regencies": int(jb.loc[~jb["is_province_row"], "kab"].nunique()),
                          "years": [int(jb["year"].min()), int(jb["year"].max())], "time_step": "month",
                          "karawang_rows": int(jb["karawang"].sum())},
            "vintages": {"files": vint, "rows": len(v), "time_step": "month", "level": "province",
                         "note": "month 13 = the annual total; the months BPS marks as 'angka potensi' are named in "
                                 "each vintage's note"}}


# ── Viet Nam: NSO PX-Web through the site's form ─────────────────────────────────────────
NSO_DB = "E 06. Agriculture, Forestry and Fishing"
NSO_TABLES = {"E06.13": ("whole year", "area"), "E06.14": ("whole year", "yield"), "E06.15": ("whole year", "production"),
              "E06.16": ("spring (dong xuan)", "area"), "E06.17": ("spring (dong xuan)", "yield"),
              "E06.18": ("spring (dong xuan)", "production"),
              "E06.19": ("autumn (he thu + thu dong)", "area"), "E06.20": ("autumn (he thu + thu dong)", "yield"),
              "E06.21": ("autumn (he thu + thu dong)", "production"),
              "E06.22": ("winter (mua)", "area"), "E06.23": ("winter (mua)", "yield"),
              "E06.24": ("winter (mua)", "production")}
MEKONG_EN = ("An Giang", "Bac Lieu", "Ben Tre", "Ca Mau", "Can Tho", "Dong Thap", "Hau Giang", "Kien Giang",
             "Long An", "Soc Trang", "Tien Giang", "Tra Vinh", "Vinh Long")


def nso_table(tid: str) -> tuple[bytes, str]:
    s = requests.Session()
    db = requests.utils.quote(NSO_DB)
    url = f"https://pxweb.nso.gov.vn/pxweb/en/{db}/{db}__Px_E_06/{tid}.px/"
    r = s.get(url, timeout=90)
    r.raise_for_status()
    page = r.text
    m = re.search(r'id="ctl00_ContentPlaceHolderMain_MenuTitle"[^>]*>([^<]+)', page)
    title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""
    data = []
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', page):
        n = re.search(r'name="([^"]+)"', m.group(0))
        v = re.search(r'value="([^"]*)"', m.group(0))
        if n:
            data.append((n.group(1), html.unescape(v.group(1)) if v else ""))
    for m in re.finditer(r'<select[^>]*name="([^"]+ValuesListBox)"[^>]*>(.*?)</select>', page, re.S):
        for v in re.findall(r'<option[^>]*value="([^"]*)"', m.group(2)):
            data.append((m.group(1), html.unescape(v)))
    pre = "ctl00$ContentPlaceHolderMain$VariableSelector1$VariableSelector1$"
    data.append((pre + "OutputFormats$OutputFormats$OutputFormatDropDownList", "FileTypeCsvWithHeadingAndComma"))
    data.append((pre + "ButtonViewTable", "Continue"))
    r2 = s.post(r.url, data=data, timeout=120)
    r2.raise_for_status()
    if "attachment" not in (r2.headers.get("Content-Disposition") or ""):
        raise RuntimeError(f"{tid}: the form returned a page, not a file")
    return r2.content, title


def nso() -> dict:
    parts, rec = [], {}
    for tid, (season, measure) in NSO_TABLES.items():
        try:
            b, title = nso_table(tid)
        except Exception as e:                                                  # noqa: BLE001
            rec[tid] = {"error": f"{type(e).__name__}: {e}"[:200]}
            continue
        save(f"vnm_nso_{tid}.csv", b)
        text = b.decode("utf-8-sig", "replace")
        lines = [ln for ln in text.splitlines() if ln.strip()]
        head = next(i for i, ln in enumerate(lines) if ln.startswith('"Cities'))
        d = pd.read_csv(io.StringIO("\n".join(lines[head:])))
        d = d.rename(columns={d.columns[0]: "province"})
        d = d[d["province"].notna()]
        d["province"] = d["province"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
        long = d.melt(id_vars="province", var_name="year_label", value_name="value")
        long["value"] = pd.to_numeric(long["value"].replace({"..": None, "-": None}), errors="coerce")
        long["year"] = long["year_label"].str.extract(r"(\d{4})").astype(int)
        long["preliminary"] = long["year_label"].str.contains("Prel", case=False)
        long["table"], long["season"], long["measure"], long["title"] = tid, season, measure, title
        long["mekong"] = long["province"].isin(MEKONG_EN)
        parts.append(long)
        rec[tid] = {"title": title, "season": season, "measure": measure, "rows": len(long),
                    "years": [int(long["year"].min()), int(long["year"].max())],
                    "mekong_provinces": int(long.loc[long["mekong"], "province"].nunique())}
        time.sleep(1)
    out = pd.concat(parts, ignore_index=True)
    out.to_parquet(OUT / "vnm_nso_rice.parquet", index=False)
    return {"tables": rec, "url": "https://pxweb.nso.gov.vn/pxweb/en/ (E 06. Agriculture, Forestry and Fishing)",
            "time_step": "season x year", "level": "province (63 pre-merger)", "licence": "none stated"}


# ── Philippines: PSA OpenSTAT ────────────────────────────────────────────────────────────
PSA = {"area_harvested": "https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB/2E/CS/0022E4EAHC0.px",
       "production": "https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB/2E/CS/0012E4EVCP0.px"}


def psa() -> dict:
    parts, rec = [], {}
    want_geo = ("REGION III", *REGIONS["central_luzon"]["provinces"])
    for name, url in PSA.items():
        meta = requests.get(url, timeout=90).json()
        save(f"phl_psa_{name}_meta.json", json.dumps(meta).encode())
        var = {v["code"]: v for v in meta["variables"]}
        geo = var["Geolocation"]
        geo_codes = [c for c, t in zip(geo["values"], geo["valueTexts"])
                     if any(t.strip(". ").startswith(w) or t.strip(". ") == w for w in want_geo)]
        eco = var["Ecosystem/Croptype"]
        eco_codes = [c for c, t in zip(eco["values"], eco["valueTexts"]) if "Palay" in t]
        body = {"query": [{"code": "Ecosystem/Croptype", "selection": {"filter": "item", "values": eco_codes}},
                          {"code": "Geolocation", "selection": {"filter": "item", "values": geo_codes}}],
                "response": {"format": "json"}}
        r = requests.post(url, json=body, timeout=120)
        r.raise_for_status()
        save(f"phl_psa_{name}.json", r.content)
        j = json.loads(r.content.decode("utf-8-sig"))
        cols = [c["code"] for c in j["columns"]]
        label = {code: dict(zip(v["values"], v["valueTexts"])) for code, v in var.items()}
        rows = []
        for item in j["data"]:
            k = dict(zip(cols, item["key"]))
            val = item["values"][0]
            rows.append({"measure": name, "ecosystem": label["Ecosystem/Croptype"][k["Ecosystem/Croptype"]],
                         "geo": label["Geolocation"][k["Geolocation"]].strip(". "),
                         "year": int(label["Year"][k["Year"]]), "period": label["Period"][k["Period"]],
                         "value": pd.to_numeric(val, errors="coerce"), "raw": val})
        d = pd.DataFrame(rows)
        parts.append(d)
        rec[name] = {"url": url, "updated": meta.get("updated"), "rows": len(d),
                     "years": [int(d["year"].min()), int(d["year"].max())], "geo": sorted(d["geo"].unique()),
                     "not_released": int((d["raw"] == "..").sum()),
                     "unit": "hectares" if name == "area_harvested" else "metric tons"}
    pd.concat(parts, ignore_index=True).to_parquet(OUT / "phl_psa_palay.parquet", index=False)
    return {"tables": rec, "time_step": "quarter, semester, year", "level": "province + Region III",
            "licence": "none stated (PX metadata COPYRIGHT=NO, SOURCE=Philippine Statistics Authority)",
            "planted_area": "no palay planted-area or standing-crop table in OpenSTAT"}


# ── Thailand: OAE CKAN ───────────────────────────────────────────────────────────────────
OAE = "https://catalog.oae.go.th/api/3/action/package_show?id={}"
OAE_SETS = ("wet_rice_product", "dry_rice_product", "wet_rice_plant_month", "dry_rice_plant_month",
            "wet_rice_product_month", "dry_rice_product_month")
THAI_NAMES = {"Nakhon Sawan Province": "นครสวรรค์", "Uthai Thani Province": "อุทัยธานี", "Chai Nat Province": "ชัยนาท",
              "Sing Buri Province": "สิงห์บุรี", "Ang Thong Province": "อ่างทอง", "Lopburi Province": "ลพบุรี",
              "Saraburi Province": "สระบุรี", "Phra Nakhon Si Ayutthaya Province": "พระนครศรีอยุธยา",
              "Suphan Buri Province": "สุพรรณบุรี", "Pathum Thani Province": "ปทุมธานี", "Nonthaburi Province": "นนทบุรี",
              "Nakhon Pathom Province": "นครปฐม", "Bangkok": "กรุงเทพมหานคร", "Nakhon Nayok Province": "นครนายก",
              "Samut Prakan Province": "สมุทรปราการ", "Samut Sakhon Province": "สมุทรสาคร"}


def read_any(b: bytes, fmt: str) -> pd.DataFrame:
    if fmt.lower() in ("xlsx", "xls"):
        return pd.read_excel(io.BytesIO(b))
    for enc in ("utf-8-sig", "cp874", "tis-620"):
        try:
            return pd.read_csv(io.BytesIO(b), encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("unreadable csv")


THAI_MONTHS = {"มกราคม": 1, "กุมภาพันธ์": 2, "มีนาคม": 3, "เมษายน": 4, "พฤษภาคม": 5, "มิถุนายน": 6, "กรกฎาคม": 7,
               "สิงหาคม": 8, "กันยายน": 9, "ตุลาคม": 10, "พฤศจิกายน": 11, "ธันวาคม": 12}


def oae_monthly(allp: pd.DataFrame) -> dict:
    """Monthly planted area of the Central Plain provinces, with calendar months.

    Rows of a crop year run in calendar order in OAE's files; the calendar year starts at the
    file's `year` (Buddhist era - 543) and steps up when the month number falls back.
    """
    en = {v: k for k, v in THAI_NAMES.items()}
    m = allp[allp["dataset"].isin(["wet_rice_plant_month", "dry_rice_plant_month"]) & allp["central_plain"]].copy()
    m["month_no"] = m["month"].astype(str).str.strip().map(THAI_MONTHS)
    m["province_en"] = m["prov_dsc"].astype(str).str.strip().map(en)
    m["value"] = pd.to_numeric(m["data"], errors="coerce")
    out = []
    for (ds, prov, cy, item), g in m.groupby(["dataset", "prov_dsc", "crop_year", "item"], sort=False):
        y = int(float(g["year"].iloc[0])) - 543
        prev = 0
        for r in g.itertuples():
            if r.month_no < prev:
                y += 1
            prev = r.month_no
            out.append({"season": "major (na pi)" if ds.startswith("wet") else "second (na prang)",
                        "province": r.province_en, "crop_year": cy, "item": item, "year": y, "month": r.month_no,
                        "value": r.value, "unit": r.unit,
                        "ha": r.value * 0.16 if str(r.unit).strip() == "ไร่" else None})
    d = pd.DataFrame(out)
    d.to_parquet(OUT / "tha_oae_planted_month.parquet", index=False)
    return {"rows": len(d), "provinces": int(d["province"].nunique()),
            "years": [int(d["year"].min()), int(d["year"].max())],
            "items": sorted(d["item"].unique().tolist()), "seasons": sorted(d["season"].unique().tolist())}


def oae() -> dict:
    rec, parts = {}, []
    central = set(THAI_NAMES.values())
    for ds in OAE_SETS:
        try:
            p = requests.get(OAE.format(ds), headers=UA_OAE, timeout=90).json()["result"]
        except Exception as e:                                                  # noqa: BLE001
            rec[ds] = {"error": f"{type(e).__name__}: {e}"[:200]}
            continue
        rec[ds] = {"title": p.get("title"), "licence": p.get("license_title") or p.get("license_id"),
                   "id": p.get("id"), "metadata_modified": p.get("metadata_modified"), "resources": []}
        for res in p.get("resources", []):
            fmt = (res.get("format") or res["url"].rsplit(".", 1)[-1]).lower()
            if fmt not in ("csv", "xlsx", "xls"):
                continue
            try:
                b = requests.get(res["url"], headers=UA_OAE, timeout=180).content
                d = read_any(b, fmt)
            except Exception as e:                                              # noqa: BLE001
                rec[ds]["resources"].append({"name": res.get("name"), "url": res["url"], "error": str(e)[:160]})
                continue
            h = save(f"tha_oae_{ds}_{res['id'][:8]}.{fmt}", b)
            nm = str(res.get("name") or "")
            level = ("province" if "จังหวัด" in nm else "region" if "ภาค" in nm else "national" if "ประเทศ" in nm
                     else "unlabelled")
            rec[ds]["resources"].append({"name": res.get("name"), "url": res["url"], "sha": h, "rows": len(d),
                                         "columns": list(map(str, d.columns))[:14], "level": level})
            if "prov_dsc" in d.columns:
                d = d.copy()
                d["dataset"] = ds
                d["level"] = level
                d["central_plain"] = d["prov_dsc"].astype(str).str.strip().isin(central)
                parts.append(d)
        time.sleep(1)
    if parts:
        allp = pd.concat(parts, ignore_index=True)
        for c in allp.columns:
            if allp[c].dtype == object:
                allp[c] = allp[c].astype(str)
        allp.to_parquet(OUT / "tha_oae_rice_province.parquet", index=False)
        found = sorted(set(allp.loc[allp["central_plain"], "prov_dsc"].astype(str).str.strip()))
        rec["_central_plain_found"] = {"provinces": found, "missing": sorted(central - set(found))}
        rec["_monthly_planted"] = oae_monthly(allp)
    return {"datasets": rec, "catalog": "https://catalog.oae.go.th", "time_step": "crop year; month for *_plant_month",
            "level": "province", "units": "rai (1 rai = 0.16 ha), tonnes, kg/rai; monthly files give % and rai"}


# ── Cambodia: CamStat SDMX ───────────────────────────────────────────────────────────────
CAM = "https://nsiws-stable-camstat-live.officialstatistics.org/rest/data/"
CAM_QUERIES = {
    "production": "KH_NIS,DF_PRODUCTION,1.1/RICE_PADDY_PRODUCTION+PADDY_YIELD_PER_HECTARE.........",
    "land_use": "KH_NIS,DF_LAND_USE,1.1/RICE_PADDY_HARVESTED_AREA+RICE_PADDY_BY_LAND_USE_TYPE+PADDY_CULTIVATED_AREAS_IRRIGATED.........",
    **{f"cas{y}": f"KH_NIS,DF_CAS{y}_T2,1.0/AG_HO_AREA_PLANTED+AG_HO_AREA_HARVESTED+AG_HO_QUANTITY_HARVESTED..101+102+103.."
       for y in range(2020, 2025)},
    "cias2019": "KH_NIS,DF_CIAS_T2,1.3/all",
}
TONLE_SAP_CAM = ("Banteay Meanchey", "Battambang", "Pursat", "Kampong Chhnang", "Kampong Thom", "Siem Reap")


def camstat() -> dict:
    rec, parts = {}, []
    hdr = {"Accept": "application/vnd.sdmx.data+csv;labels=both"}
    for name, q in CAM_QUERIES.items():
        try:
            r = requests.get(CAM + q, headers=hdr, timeout=120)
            r.raise_for_status()
            d = pd.read_csv(io.BytesIO(r.content))
        except Exception as e:                                                  # noqa: BLE001
            rec[name] = {"query": q, "error": f"{type(e).__name__}: {e}"[:200]}
            continue
        save(f"khm_camstat_{name}.csv", r.content)
        area_col = next((c for c in d.columns if c.startswith("REF_AREA")), None)
        d["query"] = name
        d["tonle_sap"] = d[area_col].astype(str).str.contains("|".join(TONLE_SAP_CAM), case=False) if area_col else False
        parts.append(d)
        tcol = next(c for c in d.columns if c.startswith("TIME_PERIOD"))
        tp = pd.to_numeric(d[tcol].astype(str).str[:4], errors="coerce")
        rec[name] = {"query": q, "rows": len(d), "years": [int(tp.min()), int(tp.max())] if tp.notna().any() else None,
                     "tonle_sap_provinces": sorted(d.loc[d["tonle_sap"], area_col].unique().tolist()) if area_col else []}
    if parts:
        allp = pd.concat(parts, ignore_index=True)
        for c in allp.columns:
            if allp[c].dtype == object:
                allp[c] = allp[c].astype(str)
        allp.to_parquet(OUT / "khm_camstat_paddy.parquet", index=False)
    return {"queries": rec, "endpoint": CAM, "time_step": "year (season W/D to 2016-2017 only)",
            "level": "province", "licence": "none stated"}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / "official.json"
    rec = json.loads(f.read_text()) if f.exists() else {}
    import sys
    todo = sys.argv[1:] or ["bps", "nso", "psa", "oae", "camstat"]
    for name in todo:
        t0 = time.time()
        try:
            rec[name] = {**globals()[name](), "status": "ok"}
        except Exception as e:                                                  # noqa: BLE001
            rec[name] = {"status": "failed", "error": f"{type(e).__name__}: {e}"[:300],
                         "trace": traceback.format_exc()[-800:]}
        rec[name]["fetched"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        print(f"  {name}: {rec[name]['status']} ({round(time.time() - t0)} s)", flush=True)
        f.write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
