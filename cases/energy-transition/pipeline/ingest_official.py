"""Official statistics: BPS tables, ESDM's statistics books, Ember's yearly data, DJPK's transfers.

This step only loads. It keeps every file as served (data/raw/, hashed in the manifest) and writes tidy
tables to data/official/. Nothing is compared with anything here; coverage.py then records what each
table covers.

    uv run python pipeline/ingest_official.py [bps|esdm|ember|djpk]...
"""

from __future__ import annotations

import json
import sys

import pandas as pd
import requests

import bps
import config
import pdf_tables
import util
from provinces import code as prov_code

OUT = config.DATA / "official"

ESDM_PDFS = {
    "stat2019": "https://gatrik.esdm.go.id/gatrik/gatrik-api//storage/migrasi/download_index/files/"
                "c4053-statistik-2019-highres.pdf",
    "stat2024": "https://gatrik.esdm.go.id/gatrik/gatrik-api//storage/migrasi/download_index/files/"
                "91fa8-buku-statistik-ketenagalistrikan-2024.pdf",
    "heesi2025": "https://www.esdm.go.id/assets/media/content/"
                 "content-handbook-of-energy-and-economic-statistics-of-indonesia-2025.pdf",
}


def _province_rows(df: pd.DataFrame) -> pd.DataFrame:
    """BPS rows labelled by province get a BPS code; the national row is kept as 'ID'; others are dropped
    only if they are BPS's own aggregates (none expected), and named if anything is left unmatched."""
    df = df.copy()
    df["province_code"] = df["item_label"].map(prov_code)
    nat = df["item_label"].str.upper().str.strip().eq("INDONESIA")
    df.loc[nat, "province_code"] = "ID"
    left = sorted(df.loc[df["province_code"].isna(), "item_label"].unique())
    if left:
        print(f"  [bps] rows not matched to a province (kept, code empty): {left}")
    return df


def load_bps() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, spec in config.BPS.items():
        df, m = bps.table(spec["var"], spec["years"])
        if df.empty:
            raise SystemExit(f"BPS var {spec['var']} ({name}) returned nothing")
        df = _province_rows(df)   # in every table the rows (vervar) are provinces; var 2268's categories are industries
        df.to_parquet(OUT / f"bps_{name}.parquet", index=False)
        meta[name] = {**m, "var": spec["var"], "rows": len(df),
                      "years": sorted({int(y) for y in df["year"] if str(y).isdigit()})}
        print(f"  [bps] {name}: var {spec['var']}, {len(df):,} rows, years {meta[name]['years'][:1]}..{meta[name]['years'][-1:]}")
    (OUT / "bps_meta.json").write_text(json.dumps(meta, indent=1, default=str))


def load_esdm() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pdfs = {k: util.download(u, config.RAW / "esdm" / f"{k}.pdf", min_bytes=100_000) for k, u in ESDM_PDFS.items()}
    checks = {}
    frames, owners, national, totals = [], [], [], []
    for key, edition in (("stat2019", 2019), ("stat2024", 2024)):
        df, ck = pdf_tables.esdm_capacity(pdfs[key], edition)
        df["edition"] = edition
        frames.append(df)
        checks[f"capacity_{edition}"] = ck
        el, ck = pdf_tables.esdm_electrification(pdfs[key], edition)
        el["edition"] = edition
        el.to_parquet(OUT / f"esdm_electrification_{edition}.parquet", index=False)
        checks[f"electrification_{edition}"] = ck
        # the non-PLN owner lines (independent producers, private utilities, plants for own use), the printed national
        # rows and the printed province totals: context and sensitivities, none of them in a check or the index
        ob, ck = pdf_tables.esdm_capacity_by_owner(pdfs[key], edition)
        owners.append(ob.rename(columns={"owner_group": "owner"}).assign(owner=lambda d: d["owner"].str.lower(),
                                                                           edition=edition))
        checks[f"capacity_by_owner_{edition}"] = ck
        na, ck = pdf_tables.esdm_capacity_national(pdfs[key], edition)
        national.append(na.assign(edition=edition))
        checks[f"capacity_national_{edition}"] = ck
        pt, ck = pdf_tables.esdm_capacity_province_totals(pdfs[key], edition)
        totals.append(pt.assign(edition=edition))
        checks[f"capacity_province_totals_{edition}"] = ck
    cap = pd.concat(frames, ignore_index=True)
    cap.to_parquet(OUT / "esdm_capacity.parquet", index=False)
    # PLN's rows come from esdm_capacity, which files 2019's oil- or gas-fired steam units (PLTU M/G) as gas (decision
    # D15); the non-PLN owner lines keep them apart as steam_oil_gas. No figure adds the two: steam_oil_gas is read only
    # for the Banten sensitivity, which is non-PLN.
    pln = cap.loc[cap["owner"] == "pln", ["province_code", "owner", "plant_type", "mw", "edition"]]
    pd.concat([pln, *owners], ignore_index=True).to_parquet(OUT / "esdm_capacity_owner.parquet", index=False)
    pd.concat(national, ignore_index=True).to_parquet(OUT / "esdm_capacity_national.parquet", index=False)
    pd.concat(totals, ignore_index=True).to_parquet(OUT / "esdm_capacity_province_totals.parquet", index=False)
    gen, ck = pdf_tables.heesi_generation(pdfs["heesi2025"])
    gen.to_parquet(OUT / "heesi_generation.parquet", index=False)
    checks["heesi_generation"] = ck
    ren, ck = pdf_tables.heesi_renewable_capacity(pdfs["heesi2025"])
    ren.to_parquet(OUT / "heesi_renewable_capacity_2025.parquet", index=False)
    checks["heesi_renewables_2025"] = ck
    ev, ck = pdf_tables.heesi_ev_charging(pdfs["heesi2025"])
    ev.to_parquet(OUT / "heesi_ev_charging_2025.parquet", index=False)
    checks["heesi_ev_2025"] = ck
    (OUT / "esdm_checks.json").write_text(json.dumps(checks, indent=1, default=str))
    for k, v in checks.items():
        print(f"  [esdm] {k}: {json.dumps(v, default=str)[:160]}")


def load_ember() -> None:
    """Ember's yearly release, Indonesia's rows only (CC BY 4.0)."""
    OUT.mkdir(parents=True, exist_ok=True)
    raw = util.download(config.EMBER_YEARLY, config.RAW / "ember" / "yearly_full_release_long_format.csv",
                        min_bytes=1_000_000)
    df = pd.read_csv(raw, low_memory=False)
    idn = df[df["Area"].eq("Indonesia")].copy()
    if idn.empty:
        raise SystemExit("Ember: no rows for Indonesia")
    idn.to_parquet(OUT / "ember_indonesia.parquet", index=False)
    print(f"  [ember] Indonesia: {len(idn):,} rows, years {idn['Year'].min()}-{idn['Year'].max()}")


def load_djpk() -> None:
    """DJPK's transfers to regions (TKDD) and regional budgets (APBD). The portal timed out from the laptop on
    8-9 October 2026; this records what the research VM gets, and writes nothing it cannot read."""
    OUT.mkdir(parents=True, exist_ok=True)
    status = {}
    for name, url in config.DJPK.items():
        try:
            r = requests.get(url, headers=util.UA, timeout=60)
            status[name] = {"url": url, "http": r.status_code, "bytes": len(r.content)}
            dest = config.RAW / "djpk" / f"{name}_portal.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.content)
        except requests.RequestException as e:
            status[name] = {"url": url, "error": f"{type(e).__name__}: {e}"[:300]}
    (OUT / "djpk_status.json").write_text(json.dumps(status, indent=1))
    for k, v in status.items():
        print(f"  [djpk] {k}: {v}")


STEPS = {"bps": load_bps, "esdm": load_esdm, "ember": load_ember, "djpk": load_djpk}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
