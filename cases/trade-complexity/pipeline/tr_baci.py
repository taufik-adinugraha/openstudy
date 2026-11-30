"""BACI (CEPII, release 202601), on the research VM: restore, download, and one streaming pass per edition.

    python3 -I pipeline/tr_baci.py restore|hs12|build92|build12|all

- restore: from the backup bucket (the old case's data): BACI_HS92_V202601.zip, the World Bank 2023 population file
           and BACI's country codes. The bucket's zip is the full world file (2,417,732,497 bytes, the size CEPII
           serves), so it is not downloaded again (spec "Operations").
- hs12:    BACI_HS12_V202601.zip from CEPII (TR-8b and TR-1a's BEC5 variant), size checked.
- build92, build12: each year's CSV is extracted, aggregated by DuckDB (memory and threads capped for the 2-vCPU,
           3.8 GB VM) and deleted before the next; outputs in data/revamp/derived/baci_hs92|baci_hs12/:
             idn.parquet         Indonesia as exporter or importer, every partner, HS6 (t, i, j, k, v, q)   [HS92]
             exp6.parquet        HS6 exports summed over partners of IDN, MYS, VNM, THA, PHL (t, i, k, v, q)
             world_hs4.parquet   every exporter's HS4 exports summed over partners (t, i, hs4, v)
             trade.parquet       every economy's exports and imports in the year (t, country, x, m)
           v is thousand US$ (FOB both ways), q tonnes; k keeps its leading zeros (6 characters).
Run the builds under the shared heavy lock (run_trade_revamp.sh does).
"""
from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

RAWB = tc.RAW / "baci"
KEY = Path.home() / ".config/gcp/openstudy-backup.json"
RCLONE = ["rclone", "--gcs-service-account-file", str(KEY), "--gcs-bucket-policy-only"]
EXPORTERS6 = {"IDN": 360, "MYS": 458, "VNM": 704, "THA": 764, "PHL": 608}
CSV_TYPES = "{'t':'SMALLINT','i':'INTEGER','j':'INTEGER','k':'VARCHAR','v':'DOUBLE','q':'DOUBLE'}"


def _con():
    import duckdb
    con = duckdb.connect()
    con.execute("SET memory_limit='1500MB'")
    con.execute("SET threads=2")
    tmp = tc.DERIVED / "duck_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    con.execute(f"SET temp_directory='{tmp}'")
    con.execute("SET preserve_insertion_order=false")
    return con


def restore() -> None:
    RAWB.mkdir(parents=True, exist_ok=True)
    for name in (f"raw/{tc.BACI_HS92_ZIP}", "population_2023.json", "country_codes.csv"):
        subprocess.run(RCLONE + ["copyto", f":gcs:{tc.BUCKET_OLD}/{name}", str(RAWB / Path(name).name)], check=True)
    z = RAWB / tc.BACI_HS92_ZIP
    if z.stat().st_size != tc.BACI_HS92_BYTES:
        raise SystemExit(f"{z.name}: {z.stat().st_size} bytes, expected {tc.BACI_HS92_BYTES}")
    tc.manifest(RAWB, dataset="BACI HS92 V202601 (CEPII), restored from the backup bucket; World Bank population "
                              "2023 (the old case's cached SP.POP.TOTL); BACI country codes",
                source=f"gs://{tc.BUCKET_OLD}/", licence=tc.BACI_LICENCE, retrieved=tc.utc_now())
    tc.log(f"  restored {z.name} ({z.stat().st_size} bytes)")


def hs12() -> None:
    dest = RAWB / tc.BACI_HS12_ZIP
    if not (dest.exists() and dest.stat().st_size == tc.BACI_HS12_BYTES):
        part = dest.with_name(dest.name + ".part")
        for attempt in range(8):
            r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "20", "-C", "-", "-o", str(part),
                                tc.BACI_HS12_URL], capture_output=True, text=True)
            if part.exists() and part.stat().st_size == tc.BACI_HS12_BYTES:
                part.rename(dest)
                break
            tc.log(f"  retry {attempt + 1}: curl {r.returncode}, {part.stat().st_size if part.exists() else 0} bytes")
        else:
            raise SystemExit("BACI HS12 download did not complete")
    tc.manifest(RAWB, dataset="BACI HS92 V202601 restored from the backup bucket; BACI HS12 V202601 from CEPII",
                source=f"gs://{tc.BUCKET_OLD}/ and {tc.BACI_HS12_URL}", licence=tc.BACI_LICENCE,
                retrieved=tc.utc_now())
    tc.log(f"  HS12 zip: {dest.stat().st_size} bytes")


def build(edition: str) -> None:
    zpath = RAWB / (tc.BACI_HS92_ZIP if edition == "HS92" else tc.BACI_HS12_ZIP)
    out = tc.DERIVED / f"baci_{edition.lower()}"
    parts = out / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    con = _con()
    ex6 = ",".join(str(c) for c in EXPORTERS6.values())
    with zipfile.ZipFile(zpath) as z:
        members = sorted(n for n in z.namelist() if n.startswith(f"BACI_{edition}_Y"))
        for aux in ("country_codes", f"product_codes_{edition}"):
            m = next(n for n in z.namelist() if n.startswith(aux))
            (out / f"{aux.split('_')[0]}_codes.csv").write_bytes(z.read(m))
        for name in members:
            year = int(name.split("_Y")[1].split("_")[0])
            done = parts / f"{year}.done"
            if done.exists():
                continue
            z.extract(name, RAWB)
            csv = RAWB / name
            src = (f"(SELECT t, i, j, lpad(trim(k), 6, '0') AS k, v, q FROM read_csv('{csv}', header=true, "
                   f"types={CSV_TYPES}, nullstr=['NA', '']))")   # V202601 writes a missing quantity as an empty field (spec Amendment 4)
            try:
                con.execute(f"CREATE OR REPLACE TEMP TABLE f AS SELECT * FROM {src}")
                if edition == "HS92":
                    con.execute(f"COPY (SELECT * FROM f WHERE i = {tc.BACI_IDN} OR j = {tc.BACI_IDN}) TO "
                                f"'{parts / f'idn_{year}.parquet'}' (FORMAT parquet, COMPRESSION zstd)")
                con.execute(f"COPY (SELECT t, i, k, sum(v) AS v, sum(q) AS q, count(q) AS nq, count(*) AS n FROM f "
                            f"WHERE i IN ({ex6}) GROUP BY 1, 2, 3) TO '{parts / f'exp6_{year}.parquet'}' "
                            f"(FORMAT parquet, COMPRESSION zstd)")
                con.execute(f"COPY (SELECT t, i, substr(k, 1, 4) AS hs4, sum(v) AS v FROM f GROUP BY 1, 2, 3) TO "
                            f"'{parts / f'world_hs4_{year}.parquet'}' (FORMAT parquet, COMPRESSION zstd)")
                con.execute(f"COPY (SELECT t, c AS country, sum(x) AS x, sum(m) AS m FROM ("
                            f"SELECT t, i AS c, v AS x, 0.0 AS m FROM f UNION ALL SELECT t, j AS c, 0.0, v FROM f) "
                            f"GROUP BY 1, 2) TO '{parts / f'trade_{year}.parquet'}' (FORMAT parquet, COMPRESSION zstd)")
                n = con.execute("SELECT count(*) FROM f").fetchone()[0]
                con.execute("DROP TABLE f")
            finally:
                csv.unlink(missing_ok=True)
            done.write_text(str(n))
            tc.log(f"  {edition} {year}: {n:,} flows")
    for kind in ("idn", "exp6", "world_hs4", "trade"):
        files = sorted(parts.glob(f"{kind}_*.parquet"))
        if files:
            con.execute(f"COPY (SELECT * FROM read_parquet({[str(f) for f in files]})) TO "
                        f"'{out / f'{kind}.parquet'}' (FORMAT parquet, COMPRESSION zstd)")
    con.close()
    years = sorted(int(p.stem) for p in parts.glob("*.done"))
    tc.manifest(out, dataset=f"BACI {edition} V202601 slices (see tr_baci.py)", licence=tc.BACI_LICENCE,
                source=tc.source_ref(zpath), years=[years[0], years[-1]], n_years=len(years),
                flows={p.stem: int(p.read_text()) for p in sorted(parts.glob("*.done"))})
    tc.log(f"  {edition}: {len(years)} years built")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["restore", "hs12", "build92", "build12"]
    for s in steps:
        tc.log(f"baci {s}")
        {"restore": restore, "hs12": hs12, "build92": lambda: build("HS92"), "build12": lambda: build("HS12")}[s]()
