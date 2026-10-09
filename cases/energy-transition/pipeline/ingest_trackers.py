"""Trackers and registers: Climate TRACE's plants, GEM's summary tables, CREA's NOx table, CELIOS's
readiness scores, and ESDM's geoportal layers (power plants, small solar, mining permits).

This step only loads and tidies. Climate TRACE output is modelled; it is used for where plants are,
how big they are and who owns them (plan, section 9), never as evidence that a plant ran.

    uv run python pipeline/ingest_trackers.py [climatetrace|gem|crea|celios|geoportal]...
"""

from __future__ import annotations

import io
import json
import sys

import pandas as pd

import config
import pdf_tables
import util
from provinces import code as prov_code

OUT = config.DATA / "trackers"
GEOPORTAL = {
    "power_plants": "https://geoportal.esdm.go.id/gis5/rest/services/Sebaran_Pembangkit_Listrik/MapServer/0",
    "solar_under_10mw": "https://geoportal.esdm.go.id/gis5/rest/services/PLTS_under_10_MW/MapServer/0",
}
PERMITS_SERVICE = "https://geoportal.esdm.go.id/gis1/rest/services/Overlay_WIUP_vs_Kawasan_Hutan/MapServer"


def _ct_rows(assets: list[dict], year: int | None) -> list[dict]:
    rows = []
    for a in assets:
        es = (a.get("EmissionsSummary") or [{}])
        co2e = next((e for e in es if e.get("Gas") == "co2e_100yr"), es[0] if es else {})
        geom = (a.get("Centroid") or {}).get("Geometry") or [None, None]
        conf = a.get("Confidence") or []
        conf_y = {}
        for c in conf:
            for y, items in c.items():
                if items:
                    conf_y[y] = {k: items[0].get(k) for k in ("activity", "capacity", "capacity_factor")}
        rows.append({
            "year_asked": year, "asset_id": a.get("Id"), "native_id": a.get("NativeId"), "name": a.get("Name"),
            "asset_type": a.get("AssetType"), "sector": a.get("Sector"),
            "capacity_mw": co2e.get("Capacity"), "activity_mwh": co2e.get("Activity"),
            "co2e_t": co2e.get("EmissionsQuantity"),
            "lon": geom[0], "lat": geom[1],
            "owner": "; ".join(sorted({o.get("CompanyName") or "" for o in (a.get("Owners") or [])} - {""})),
            "confidence": json.dumps(conf_y, sort_keys=True),
        })
    return rows


def load_climatetrace() -> None:
    """Indonesian power assets for 2022 (used for 'operating before 2023', definitions D2) and for each year
    from 2023 the API serves, plus the API's default (latest) view."""
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for year in (2022, 2023, 2024, 2025, None):
        params = {"countries": config.CLIMATE_TRACE["country"], "sectors": config.CLIMATE_TRACE["sector"],
                  "limit": 1000}
        if year:
            params["year"] = year
        j = util.get_json(config.CLIMATE_TRACE["api"], config.RAW / "climatetrace" / f"power_{year or 'latest'}.json",
                          params=params)
        assets = j.get("assets") or []
        if len(assets) >= 1000:
            raise SystemExit("Climate TRACE returned the page limit; page through before trusting the list")
        rows += _ct_rows(assets, year)
        print(f"  [climatetrace] year={year or 'latest'}: {len(assets)} assets")
    df = pd.DataFrame(rows)
    df.to_parquet(OUT / "climatetrace_power.parquet", index=False)


def load_gem() -> None:
    """GEM's public summary tables (CC BY 4.0), as their Google Sheets export them."""
    OUT.mkdir(parents=True, exist_ok=True)
    for name, sheet in config.GEM_SUMMARIES.items():
        dest = util.download(config.GEM_SHEET_CSV.format(id=sheet), config.RAW / "gem" / f"{name}.csv", min_bytes=200)
        print(f"  [gem] {name}: {dest.stat().st_size:,} bytes")
    # coal mines by province: header row is the one starting "Province/State"
    lines = (config.RAW / "gem" / "coal_mines_indonesia_by_province.csv").read_text().splitlines()
    head = next(i for i, l in enumerate(lines) if l.startswith("Province/State"))
    mines = pd.read_csv(io.StringIO("\n".join(lines[head:])))
    mines = mines.rename(columns={"Province/State": "province_name", "Operating": "operating_mtpa",
                                  "Proposed": "proposed_mtpa"})
    mines["province_code"] = mines["province_name"].map(prov_code)
    left = mines.loc[mines["province_code"].isna() & mines["province_name"].notna(), "province_name"].tolist()
    left = [x for x in left if str(x).strip() and not str(x).lower().startswith(("total", "grand"))]
    if left:
        raise SystemExit(f"GEM coal mines: provinces not matched: {left}")
    mines = mines[mines["province_code"].notna()][["province_code", "province_name", "operating_mtpa", "proposed_mtpa"]]
    for c in ("operating_mtpa", "proposed_mtpa"):
        mines[c] = pd.to_numeric(mines[c].astype(str).str.replace(",", ""), errors="coerce")
    mines.to_parquet(OUT / "gem_coal_mines_by_province.parquet", index=False)


def load_crea() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pdf = util.download(config.CREA_REPORT, config.RAW / "crea" / "mapping_the_invisible.pdf", min_bytes=100_000)
    df, ck = pdf_tables.crea_table_a1(pdf)
    df.to_parquet(OUT / "crea_nox_hotspots.parquet", index=False)
    (OUT / "crea_checks.json").write_text(json.dumps(ck, indent=1, default=str))
    print(f"  [crea] {len(df)} hotspots; {ck}")


def load_celios() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pdf = util.download(config.CELIOS_ETRI_2026, config.RAW / "celios" / "etri_2026_en.pdf", min_bytes=100_000)
    df, ck = pdf_tables.celios_etri(pdf)
    df.to_parquet(OUT / "celios_etri_2026.parquet", index=False)
    (OUT / "celios_checks.json").write_text(json.dumps(ck, indent=1, default=str))
    print(f"  [celios] {len(df)} provinces; {ck}")


def load_geoportal() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, base in GEOPORTAL.items():
        feats = util.arcgis_layer(base, config.RAW / "geoportal" / name)
        rows = [{**f.get("attributes", {}), "lon": (f.get("geometry") or {}).get("x"),
                 "lat": (f.get("geometry") or {}).get("y")} for f in feats]
        pd.DataFrame(rows).to_parquet(OUT / f"geoportal_{name}.parquet", index=False)
        print(f"  [geoportal] {name}: {len(rows):,} features")
    # mining permits: list the service's layers first, keep the listing, then page through each layer
    svc = util.get_json(PERMITS_SERVICE, config.RAW / "geoportal" / "permits" / "service.json", params={"f": "json"})
    layers = svc.get("layers") or []
    print(f"  [geoportal] permit service layers: {[(l['id'], l['name']) for l in layers]}")
    for l in layers:
        feats = util.arcgis_layer(f"{PERMITS_SERVICE}/{l['id']}", config.RAW / "geoportal" / "permits" / f"layer_{l['id']}")
        (OUT / f"geoportal_permits_layer{l['id']}.json").write_text(json.dumps(feats))
        print(f"  [geoportal] permits layer {l['id']} ({l['name']}): {len(feats):,} features")


OVERPASS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
            "https://maps.mail.ru/osm/tools/overpass/api/interpreter")
CIRATA_QUERY = ('[out:json][timeout:90];nwr["name"~"Cirata",i]["power"~"plant|generator"]'
                '(-7.0,107.0,-6.4,107.7);out center tags;')


def load_osm() -> None:
    """Cirata floating solar's location from OpenStreetMap (ODbL), as amendment A3 says; the answer is kept as
    served. If no server answers, the file is not written and G-T7 leaves Cirata out, as A3 says."""
    import requests
    dest = config.RAW / "osm" / "cirata.json"
    if dest.exists():
        return
    for url in OVERPASS:
        try:
            # Overpass refuses browser-like agents (HTTP 406); an honest one is answered
            r = requests.post(url, data={"data": CIRATA_QUERY},
                              headers={"User-Agent": "openstudy-research/1.0 (energy transition study)"}, timeout=120)
            if r.ok and r.headers.get("content-type", "").startswith("application/json"):
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(r.text)
                util.record(dest, url)
                n = len(r.json().get("elements", []))
                print(f"  [osm] Cirata: {n} features from {url}")
                return
            print(f"  [osm] {url}: HTTP {r.status_code}")
        except requests.RequestException as e:
            print(f"  [osm] {url}: {type(e).__name__}")
    print("  [osm] no Overpass server answered; Cirata stays out of G-T7's list (amendment A3)")


STEPS = {"climatetrace": load_climatetrace, "gem": load_gem, "crea": load_crea, "celios": load_celios,
         "geoportal": load_geoportal, "osm": load_osm}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
