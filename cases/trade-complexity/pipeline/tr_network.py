"""The trade network: three measurements (spec Amendment 9, 1 December 2026). No pass marks; stated as measurements.

    python3 -I pipeline/tr_network.py build92|build12|measure|viz|all

TR-N1  Indonesia's place in the network: PageRank, weighted by value, damping 0.85, on the links reversed (export
       centrality) and as they run (import centrality); Indonesia's rank and score each year 1995-2024; how many
       economies it sold at least US$10 million to.
TR-N2  trading groups: Louvain (resolution 1.0, seed 42, the best of 10 runs by modularity) on the undirected network
       of 2000-2002 and of 2022-2024; run again at 0.8 and 1.2 for stability.
TR-N3  the nickel chain as a flow, BACI HS12, the mean of 2022-2024: stage 1, Indonesia's exports of TR-4a's products
       by destination; stage 2, the three largest destinations' own exports of stainless steel (7218-7223) and
       lithium-ion cells (850760) by destination. Electric cars (870380) are left out: neither release holds them.

How the amendment is read, settled here before any value was computed:
- "BACI's economies, without its 'not elsewhere specified' codes": BACI's country table names two codes "nes". 697
  ("Europe EFTA, nes") is left out. 490 ("Other Asia, nes") is Taiwan in this study (spec "Records": Hong Kong, Macao
  and Taiwan are separate partners, the old case's convention D-P3; tr_common.BACI_TWN), so it stays a point. The
  records report Indonesia's TR-N1 ranks and TR-N2 group with 490 left out too, beside the measurement, never in its
  place.
- A year's network holds the economies that appear in that year's records; self-flows (i = j), if any, are dropped.
- PageRank: the same weights and damping both ways; uniform teleport; an economy with no outgoing link spreads its
  score evenly (networkx's defaults); solved to tol 1e-12. Rank 1 is the highest score; ties share the better rank.
- Partners: importers j with v(IDN -> j) >= US$10 million (BACI's v is in thousand US$, so >= 10,000).
- TR-N2: the window's weight of a pair is (sum over the window's years of trade both ways) / 3, a year without trade
  counting as zero; points are the economies that appear in any of the window's years. "Seed 42, the best of 10
  runs": one random stream, random.Random(42), drives the ten runs in turn; the run with the highest modularity at its
  own resolution is kept (the first on a tie). Total trade of an economy = its exports plus imports with every other
  point, the window's mean (its weighted degree). The three largest economies are compared as a set.
- TR-N3: "the mean of 2022-2024" = the sum over the three years / 3. Stage 1 uses TR-4a's product list, nickel ore
  (2604) plus the nickel chain, read in HS12 after checking with the UNSD correlation tables the run already uses
  (tr_editions) that none of these codes changes scope between HS 2012, 2017 and 2022; a change stops the run.
  Destinations are the network's points (697 left out).

Inputs: the BACI V202601 archives the run used (bytes and sha256 in data/revamp/derived/baci_hs92|baci_hs12/
manifest.json), read from the backup bucket one zip member at a time with ranged reads (gsutil cat -r), so the laptop
never holds a whole archive: each wanted year's CSV is extracted, aggregated with DuckDB and deleted. Every byte is
hashed in order, so the archive's sha256 is checked against the run's. The aggregates are tied to the run's own BACI
tables (country totals, row counts, HS4 and HS6 sums) before any measurement is computed.
Outputs: data/revamp/derived/network/ (pairs_hs92.parquet, nickel_hs12.parquet, pagerank.csv, groups.csv,
tr_n3_stage1.csv, tr_n3_stage2.csv, viz.json, manifest.json) and data/checks/TR-N1.json, TR-N2.json, TR-N3.json.
"""
from __future__ import annotations

import hashlib
import io
import os
import random
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

# ── the amendment, quoted word for word (spec Amendment 9; the test checks every sentence against the spec) ──────
AMENDMENT = ("Amendment 9, 1 December 2026: the trade network, three measurements. These are measurements, not checks: "
             "they have no pass marks and are stated as measurements (decision 5), never in a check's words. They use "
             "BACI HS92 (release V202601, 1995–2024) for structure only, which decision 2 allows because TR-1b agreed. "
             "No BPS level is replaced, and no other check, mark or wording changes.")
NETWORK_RULE = ("The network. One per year, 1995–2024. The points are BACI's economies, without its \"not elsewhere "
                "specified\" codes. A directed link runs from exporter i to importer j, weighted by the value of all "
                "goods i sold to j that year (current US$). A pair with no recorded trade has no link.")
N1_RULE = ("TR-N1, Indonesia's place in the network. For each year: Export centrality: PageRank on the links reversed, "
           "so that an economy ranks high when large and well-connected economies buy from it. Weighted by value, "
           "damping 0.85. Import centrality: PageRank on the links as they run, so that an economy ranks high when it "
           "buys from large and well-connected sellers. Partners: how many economies Indonesia sold at least US$10 "
           "million to in a year. Indonesia's rank among all economies and its score are reported each year. The "
           "summary sets the mean rank in 1995–1997 against 2022–2024.")
N2_RULE = ("TR-N2, trading groups. For each of two windows, 2000–2002 and 2022–2024: The network: links are made "
           "undirected, weighted by the total trade both ways, averaged over the window's years. The groups: found by "
           "the Louvain method (resolution 1.0, seed 42, the best of 10 runs by modularity). Reported: the group "
           "Indonesia belongs to, its three largest economies by total trade, Indonesia's five largest partners "
           "inside it, and the network's modularity. Stability: the method is run again at resolutions 0.8 and 1.2. "
           "The group is called stable when its three largest economies are the same at all three resolutions.")
N3_RULE = ("TR-N3, the nickel chain as a flow. Two stages, each the mean of 2022–2024: Stage 1: Indonesia's exports of "
           "the nickel chain by destination, using TR-4a's products mapped to HS92 through the concordance tables the "
           "run already uses. Stage 2: for the three largest destinations, their own exports of the next goods made "
           "from nickel, by destination. Those goods are stainless steel (HS 7218–7223), lithium-ion cells (850760) "
           "and electric cars (870380, where HS92 holds them; otherwise left out and said so). Stage 2 shows where "
           "those economies' downstream goods go. It cannot follow Indonesia's nickel itself, and the page and the "
           "video say so. Codes, settled the same day before any value was computed: HS92 has no separate code for "
           "lithium-ion cells or electric cars. Stage 2 therefore reads BACI's HS12 release (V202601), which holds "
           "lithium-ion cells (850760), for 2022–2024. Electric cars (870380) exist only from HS 2017, which neither "
           "release holds, so they are left out, and the page says so. Stage 1 reads HS12 too, so both stages use one "
           "product list.")
DOES_NOT_SAY = ("What these do not say. A rank or a group describes the shape of trade. It does not say why the shape "
                "changed, and it does not judge a policy.")

# ── settings, from the amendment ─────────────────────────────────────────────────────────────────────────────
IDN = tc.BACI_IDN
NES = {697: "Europe EFTA, nes"}               # BACI's "nes" codes left out; 490 "Other Asia, nes" is Taiwan (D-P3)
YEARS92 = tuple(range(1995, 2025))
N1 = dict(damping=0.85, tol=1e-12, max_iter=10_000, partners_kusd=10_000.0, before=(1995, 1997), after=(2022, 2024))
N2 = dict(windows=((2000, 2002), (2022, 2024)), resolution=1.0, seed=42, runs=10, stability=(0.8, 1.2), top=3,
          partners=5)
STAINLESS = tuple(f"72{h}" for h in range(18, 24))                 # 7218-7223
N3 = dict(years=(2022, 2023, 2024), stage1=tc.NICKEL_ORE + tc.NICKEL_CHAIN, top=3,
          goods={"stainless steel": STAINLESS, "lithium-ion cells": tc.CELLS},
          left_out={"electric cars": "870380: exists only from HS 2017, which neither BACI release holds (HS92, HS12)"})
STAGE1_PARTS = {"nickel ore (2604)": ("2604",), "ferronickel (720260)": ("720260",),
                "nickel matte and intermediates (7501)": ("7501",), "unwrought nickel (7502)": ("7502",),
                "other nickel products (7503-7508)": ("7503", "7504", "7505", "7506", "7507", "7508"),
                "nickel sulphate (283324)": ("283324",), "stainless steel (7218-7223)": STAINLESS}
VIZ = dict(top=60, window=(2022, 2024), cut_kusd=10_000_000.0, iterations=1000, seed=tc.SEED)

OUT = tc.DERIVED / "network"
WORK = tc.RAW / "baci_network"                # new and empty for each build; removed after it
FREE_FLOOR = 4 * 1024 ** 3                    # keep at least 4 GB of disk free
ARCHIVES = {
    "HS92": dict(url=f"gs://{tc.BUCKET_OLD}/raw/{tc.BACI_HS92_ZIP}", bytes=tc.BACI_HS92_BYTES, years=YEARS92,
                 run_manifest=tc.DERIVED / "baci_hs92" / "manifest.json"),
    "HS12": dict(url=f"gs://{tc.BUCKET}/research-vm/cases/trade-complexity/data/revamp/raw/baci/{tc.BACI_HS12_ZIP}",
                 bytes=tc.BACI_HS12_BYTES, years=N3["years"], run_manifest=tc.DERIVED / "baci_hs12" / "manifest.json"),
}
CSV_TYPES = "{'t':'SMALLINT','i':'INTEGER','j':'INTEGER','k':'VARCHAR','v':'DOUBLE','q':'DOUBLE'}"   # as tr_baci.py


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Reading the archive: ranged reads, one member at a time
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _gcs_key() -> str:
    """The backup bucket's service-account key file, from the repo's .env; its path is used, never its contents."""
    k = os.environ.get("GCS_SA_KEY_FILE", "")
    env = tc.REPO / ".env"
    if not k and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("GCS_SA_KEY_FILE="):
                k = line.split("=", 1)[1].strip().strip("'\"")
    if not k or not Path(k).expanduser().is_file():
        raise SystemExit("GCS_SA_KEY_FILE is not set in the repo's .env, or its file is missing")
    return str(Path(k).expanduser())


def gcs_range(url: str, start: int, end: int, dest: Path, tries: int = 6) -> None:
    """Bytes start..end-1 of a bucket object into dest, with gsutil cat -r (the key goes by path only)."""
    key = _gcs_key()
    env = {**os.environ, "CLOUDSDK_CORE_PASS_CREDENTIALS_TO_GSUTIL": "false"}
    cmd = ["gsutil", "-q", "-o", f"Credentials:gs_service_key_file={key}", "cat", "-r", f"{start}-{end - 1}", url]
    last = ""
    for attempt in range(tries):
        with open(dest, "wb") as f:
            r = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, env=env, text=True)
        if r.returncode == 0 and dest.stat().st_size == end - start:
            return
        last = (r.stderr or "").replace(key, "<key>").strip().splitlines()[-1:] or [""]
        last = last[0][:200]
        tc.log(f"  ranged read {start}-{end - 1} failed (attempt {attempt + 1}): {last}")
        time.sleep(15 * (attempt + 1))
    raise SystemExit(f"could not read bytes {start}-{end - 1} of {url}: {last}")


class Ranged(io.RawIOBase):
    """A seekable, read-only view of a file of known size, made of the byte ranges fetched so far (local files)."""

    def __init__(self, size: int):
        super().__init__()
        self.size, self.pos, self.parts = size, 0, []

    def add(self, start: int, path: Path) -> "Ranged":
        self.parts.append((start, start + Path(path).stat().st_size, Path(path)))
        return self

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=io.SEEK_SET):
        self.pos = {io.SEEK_SET: 0, io.SEEK_CUR: self.pos, io.SEEK_END: self.size}[whence] + off
        return self.pos

    def readinto(self, b) -> int:
        if self.pos >= self.size:
            return 0
        for s, e, p in self.parts:
            if s <= self.pos < e:
                with open(p, "rb") as f:
                    f.seek(self.pos - s)
                    data = f.read(min(len(b), e - self.pos))
                b[:len(data)] = data
                self.pos += len(data)
                return len(data)
        raise OSError(f"byte {self.pos} of the archive was not fetched")


def _hash_into(path: Path, hashes, skip: int = 0) -> None:
    with open(path, "rb") as f:
        f.seek(skip)
        for chunk in iter(lambda: f.read(1 << 22), b""):
            for h in hashes:
                h.update(chunk)


def _free_ok(where: Path, need: int) -> None:
    free = shutil.disk_usage(where).free
    if free - need < FREE_FLOOR:
        raise SystemExit(f"stopped: reading the next member needs {need / 1e9:.2f} GB and would leave less than 4 GB "
                         f"free ({free / 1e9:.2f} GB free now)")


def stream_archive(url: str, size: int, want, handle, work: Path, fetch=gcs_range) -> dict:
    """Read a zip archive member by member, in the order its bytes lie, without ever holding it whole.

    want(info) -> bool picks the members to extract; handle(info, csv_path) consumes each one (the CSV is deleted
    after). Every byte of the archive is hashed in order, so the archive's sha256 and md5 are returned."""
    work.mkdir(parents=True, exist_ok=True)
    tail_start = max(0, size - (1 << 20))
    tail = work / "tail.bin"
    fetch(url, tail_start, size, tail)
    try:
        with zipfile.ZipFile(Ranged(size).add(tail_start, tail)) as z:
            infos, start_dir = sorted(z.infolist(), key=lambda i: i.header_offset), z.start_dir
    except OSError:                              # the central directory is larger than the last MiB
        tail_start = max(0, size - (64 << 20))
        fetch(url, tail_start, size, tail)
        with zipfile.ZipFile(Ranged(size).add(tail_start, tail)) as z:
            infos, start_dir = sorted(z.infolist(), key=lambda i: i.header_offset), z.start_dir
    if start_dir < tail_start:
        tail_start = start_dir
        fetch(url, tail_start, size, tail)
    spans = []
    if infos and infos[0].header_offset > 0:
        spans.append((0, infos[0].header_offset, None))
    for n, info in enumerate(infos):
        spans.append((info.header_offset, infos[n + 1].header_offset if n + 1 < len(infos) else start_dir, info))
    sha, md5 = hashlib.sha256(), hashlib.md5()
    extracted = []
    for start, end, info in spans:
        take = info is not None and want(info)
        _free_ok(work, (end - start) + (info.file_size if take else 0) + (256 << 20))
        span = work / "span.bin"
        fetch(url, start, end, span)
        _hash_into(span, (sha, md5))
        if take:
            csv = work / "member.csv"
            try:
                with zipfile.ZipFile(Ranged(size).add(tail_start, tail).add(start, span)) as z, \
                        z.open(info.filename) as src, open(csv, "wb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 24)          # zipfile checks the member's CRC-32 at its end
                handle(info, csv)
                extracted.append(info.filename)
            finally:
                csv.unlink(missing_ok=True)
        span.unlink(missing_ok=True)
    _hash_into(tail, (sha, md5), skip=start_dir - tail_start)
    tail.unlink(missing_ok=True)
    return {"url": url, "bytes": size, "sha256": sha.hexdigest(), "md5": md5.hexdigest(),
            "members": [i.filename for i in infos], "extracted": extracted}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Building the aggregates
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _con(work: Path):
    import duckdb
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=4")
    (work / "duck_tmp").mkdir(parents=True, exist_ok=True)
    con.execute(f"SET temp_directory='{work / 'duck_tmp'}'")
    con.execute("SET preserve_insertion_order=false")
    return con


def _csv_sql(csv: Path) -> str:
    return (f"(SELECT t, i, j, lpad(trim(k), 6, '0') AS k, v, q FROM read_csv('{csv}', header=true, "
            f"types={CSV_TYPES}, nullstr=['NA', '']))")       # a missing quantity is an empty field (Amendment 4)


def _prefix_sql(prefixes) -> str:
    return "(" + " OR ".join(f"k LIKE '{p}%'" for p in sorted(set(prefixes))) + ")"


def _year_of(name: str) -> int:
    return int(name.split("_Y")[1].split("_")[0])


def products12() -> tuple:
    """Every HS12 code TR-N3 reads: stage 1's list and stage 2's goods."""
    return tuple(sorted(set(N3["stage1"]) | {c for v in N3["goods"].values() for c in v}))


def year_pairs(con, csv: Path, year: int, out: Path) -> int:
    """HS92: one year's flows summed to exporter-importer pairs (t, i, j, v in thousand US$, n flows)."""
    con.execute(f"CREATE OR REPLACE TEMP TABLE agg AS SELECT t, i, j, sum(v) AS v, count(*) AS n FROM {_csv_sql(csv)} "
                f"GROUP BY 1, 2, 3")
    n, t0, t1 = con.execute("SELECT sum(n), min(t), max(t) FROM agg").fetchone()
    if (t0, t1) != (year, year):
        raise SystemExit(f"the member for {year} holds years {t0}-{t1}")
    con.execute(f"COPY (SELECT * FROM agg ORDER BY 1, 2, 3) TO '{out}' (FORMAT parquet, COMPRESSION zstd)")
    con.execute("DROP TABLE agg")
    return int(n)


def year_products(con, csv: Path, year: int, out: Path) -> int:
    """HS12: one year's flows of TR-N3's products, by pair and HS6 (t, i, j, k, v, q)."""
    con.execute(f"CREATE OR REPLACE TEMP TABLE f AS SELECT * FROM {_csv_sql(csv)}")
    n, t0, t1 = con.execute("SELECT count(*), min(t), max(t) FROM f").fetchone()
    if (t0, t1) != (year, year):
        raise SystemExit(f"the member for {year} holds years {t0}-{t1}")
    con.execute(f"COPY (SELECT * FROM f WHERE {_prefix_sql(products12())} ORDER BY 1, 2, 3, 4) TO '{out}' "
                f"(FORMAT parquet, COMPRESSION zstd)")
    con.execute("DROP TABLE f")
    return int(n)


def _run_sha(edition: str):
    m = ARCHIVES[edition]["run_manifest"]
    return tc.read_json(m).get("source", {}).get("sha256") if m.exists() else None


def _update_manifest(**fields) -> dict:
    old = tc.read_json(OUT / "manifest.json") if (OUT / "manifest.json").exists() else {}
    keep = {k: v for k, v in old.items() if k not in ("files", "written")}
    for k, v in fields.items():
        if isinstance(v, dict) and isinstance(keep.get(k), dict):
            keep[k] = {**keep[k], **v}
        else:
            keep[k] = v
    return tc.manifest(OUT, **keep)


def build(edition: str, fetch=gcs_range, url: str | None = None, size: int | None = None) -> dict:
    a = ARCHIVES[edition]
    url, size, years = url or a["url"], size or a["bytes"], a["years"]
    name = "pairs_hs92" if edition == "HS92" else "nickel_hs12"
    parts = OUT / "parts" / edition.lower()
    parts.mkdir(parents=True, exist_ok=True)
    work = WORK / edition.lower()
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    con = _con(work)
    step = year_pairs if edition == "HS92" else year_products

    def want(info):
        return (info.filename.startswith(f"BACI_{edition}_Y") and _year_of(info.filename) in years
                and not (parts / f"{_year_of(info.filename)}.done").exists())

    def handle(info, csv):
        y = _year_of(info.filename)
        n = step(con, csv, y, parts / f"{y}.parquet")
        (parts / f"{y}.done").write_text(str(n))
        tc.log(f"  {edition} {y}: {n:,} flows read")

    ident = stream_archive(url, size, want, handle, work, fetch=fetch)
    missing = [y for y in years if not (parts / f"{y}.done").exists()]
    if missing:
        raise SystemExit(f"{edition}: no member for {missing}")
    expect = _run_sha(edition)
    ident["sha256_of_the_run"] = expect
    ident["same_as_the_run"] = (ident["sha256"] == expect) if expect else None
    if expect and ident["sha256"] != expect:
        raise SystemExit(f"{edition}: the archive read is not the run's (sha256 differs)")
    files = [str(parts / f"{y}.parquet") for y in years]
    con.execute(f"COPY (SELECT * FROM read_parquet({files}) ORDER BY ALL) TO '{OUT / f'{name}.parquet'}' "
                f"(FORMAT parquet, COMPRESSION zstd)")
    con.close()
    flows = {str(y): int((parts / f"{y}.done").read_text()) for y in years}
    shutil.rmtree(work)
    shutil.rmtree(parts)
    if not any((OUT / "parts").iterdir()):
        (OUT / "parts").rmdir()
    ident.pop("members")
    _update_manifest(dataset="The trade network's aggregates (spec Amendment 9; see tr_network.py)",
                     licence=tc.BACI_LICENCE, archives={edition: ident}, flows_read={edition: flows})
    return ident


def ties_to_run() -> dict:
    """The aggregates against the run's own BACI tables: row counts, country totals, HS4 and HS6 sums."""
    import pandas as pd
    out = {}
    man = tc.read_json(OUT / "manifest.json")
    p = pd.read_parquet(OUT / "pairs_hs92.parquet")
    tr = pd.read_parquet(tc.DERIVED / "baci_hs92" / "trade.parquet")
    x = p.groupby(["t", "i"]).v.sum().rename("x_pairs")
    m = p.groupby(["t", "j"]).v.sum().rename("m_pairs")
    tr = tr.set_index(["t", "country"])
    jx = tr.join(x.rename_axis(["t", "country"]), how="outer").join(m.rename_axis(["t", "country"]), how="outer")
    jx = jx.fillna(0.0)
    rel = lambda a, b: float(((a - b).abs() / b.abs().clip(lower=1.0)).max())   # noqa: E731
    run_flows = tc.read_json(ARCHIVES["HS92"]["run_manifest"])["flows"]
    out["HS92"] = {"years": [int(p.t.min()), int(p.t.max())], "pairs": len(p),
                   "flow_counts_equal_the_run": man["flows_read"]["HS92"] == {k: run_flows[k] for k in
                                                                              man["flows_read"]["HS92"]},
                   "largest_relative_difference_exports": rel(jx.x_pairs, jx.x),
                   "largest_relative_difference_imports": rel(jx.m_pairs, jx.m)}
    n = pd.read_parquet(OUT / "nickel_hs12.parquet")
    run12 = tc.read_json(ARCHIVES["HS12"]["run_manifest"])["flows"]
    w4 = pd.read_parquet(tc.DERIVED / "baci_hs12" / "world_hs4.parquet")
    heads = sorted({c[:4] for c in products12() if len(c) == 4} |
                   {h for h in w4.hs4.unique() if h.startswith("75")})
    w4 = w4[w4.t.isin(N3["years"]) & w4.hs4.isin(heads)].set_index(["t", "i", "hs4"]).v
    n4 = n.assign(hs4=n.k.str[:4])
    n4 = n4[n4.hs4.isin(heads)].groupby(["t", "i", "hs4"]).v.sum()
    j4 = pd.concat([w4.rename("run"), n4.rename("ours")], axis=1).fillna(0.0)
    e6 = pd.read_parquet(tc.DERIVED / "baci_hs12" / "exp6.parquet")
    six = [c for c in products12() if len(c) == 6]
    e6 = e6[(e6.i == IDN) & e6.t.isin(N3["years"]) & e6.k.isin(six)].set_index(["t", "k"]).v
    n6 = n[(n.i == IDN) & n.k.isin(six)].groupby(["t", "k"]).v.sum()
    j6 = pd.concat([e6.rename("run"), n6.rename("ours")], axis=1).fillna(0.0)
    out["HS12"] = {"years": list(N3["years"]), "rows": len(n),
                   "flow_counts_equal_the_run": man["flows_read"]["HS12"] == {k: run12[k] for k in
                                                                              man["flows_read"]["HS12"]},
                   "hs4_headings_compared": heads, "largest_relative_difference_hs4": rel(j4.ours, j4.run),
                   "indonesia_hs6_compared": six, "largest_relative_difference_idn_hs6": rel(j6.ours, j6.run)}
    ok = (out["HS92"]["flow_counts_equal_the_run"] and out["HS12"]["flow_counts_equal_the_run"]
          and max(out["HS92"]["largest_relative_difference_exports"], out["HS92"]["largest_relative_difference_imports"],
                  out["HS12"]["largest_relative_difference_hs4"], out["HS12"]["largest_relative_difference_idn_hs6"])
          < 1e-9)
    out["all_tie"] = bool(ok)
    _update_manifest(ties_to_run=out)
    if not ok:
        raise SystemExit("the aggregates do not tie to the run's BACI tables; nothing is measured")
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# The measurements (pure functions; tests/test_tr_network.py runs them on made-up networks)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def points(df, drop=()):
    """The flows between the network's points: BACI's economies without its nes codes (and any `drop`), no i = j."""
    out = sorted(set(NES) | set(drop))
    return df[~df.i.isin(out) & ~df.j.isin(out) & (df.i != df.j)]


def year_digraph(d):
    import networkx as nx
    G = nx.DiGraph()
    G.add_nodes_from(sorted(set(d.i.tolist()) | set(d.j.tolist())))
    G.add_weighted_edges_from(sorted(zip(d.i.tolist(), d.j.tolist(), d.v.astype(float).tolist())))
    return G


def pagerank(G, reverse: bool) -> dict:
    """Export centrality: reverse=True (links run from buyer to seller). Import centrality: reverse=False."""
    import networkx as nx
    H = G.reverse(copy=True) if reverse else G
    return nx.pagerank(H, alpha=N1["damping"], weight="weight", tol=N1["tol"], max_iter=N1["max_iter"])


def ranks(scores: dict) -> dict:
    """1 = the highest score; tied scores share the better rank."""
    vals = sorted(scores.values(), reverse=True)
    import bisect
    neg = [-v for v in vals]
    return {n: 1 + bisect.bisect_left(neg, -s) for n, s in scores.items()}


def pagerank_table(pairs, drop=()):
    import pandas as pd
    rows = []
    for t, g in points(pairs, drop).groupby("t", sort=True):
        G = year_digraph(g)
        ex, im = pagerank(G, reverse=True), pagerank(G, reverse=False)
        rx, rm = ranks(ex), ranks(im)
        n = G.number_of_nodes()
        rows += [(int(t), int(c), ex[c], rx[c], im[c], rm[c], n) for c in G.nodes]
    return pd.DataFrame(rows, columns=["t", "code", "export_score", "export_rank", "import_score", "import_rank",
                                       "n_economies"])


def partner_counts(pairs, exporter: int = IDN, floor_kusd: float = N1["partners_kusd"]) -> dict:
    d = points(pairs)
    d = d[(d.i == exporter) & (d.v >= floor_kusd)]
    counts = d.groupby("t").j.nunique().to_dict()
    return {int(t): int(counts.get(t, 0)) for t in sorted(pairs.t.unique())}


def compute_n1(pr, partners: dict, node: int = IDN) -> dict:
    me = pr[pr.code == node].set_index("t")
    by_year = {int(t): {"export_rank": int(r.export_rank), "export_score": float(r.export_score),
                        "import_rank": int(r.import_rank), "import_score": float(r.import_score),
                        "economies": int(r.n_economies), "partners_10m": partners.get(int(t))}
               for t, r in me.iterrows()}

    def window(w):
        ys = [y for y in range(w[0], w[1] + 1)]
        miss = [y for y in ys if y not in by_year]
        if miss:
            raise ValueError(f"no network for {miss}")
        mean = lambda k: sum(by_year[y][k] for y in ys) / len(ys)          # noqa: E731
        return {"years": ys, "mean_export_rank": mean("export_rank"), "mean_import_rank": mean("import_rank"),
                "mean_export_score": mean("export_score"), "mean_import_score": mean("import_score"),
                "mean_partners_10m": mean("partners_10m"), "mean_economies": mean("economies")}

    return {"by_year": by_year, "summary": {"1995-1997": window(N1["before"]), "2022-2024": window(N1["after"])}}


# ── TR-N2 ────────────────────────────────────────────────────────────────────────────────────────────────────
def window_graph(pairs, window, drop=()):
    import networkx as nx
    import numpy as np
    ys = tuple(range(window[0], window[1] + 1))
    d = points(pairs[pairs.t.isin(ys)], drop)
    a, b = np.minimum(d.i.values, d.j.values), np.maximum(d.i.values, d.j.values)
    w = d.assign(a=a, b=b).groupby(["a", "b"]).v.sum() / len(ys)
    G = nx.Graph()
    G.add_nodes_from(sorted(set(d.i.tolist()) | set(d.j.tolist())))
    G.add_weighted_edges_from(sorted((int(x), int(y), float(v)) for (x, y), v in w.items()))
    return G


def total_trade(G) -> dict:
    return dict(G.degree(weight="weight"))


def canonical(groups, strength: dict) -> list[list[int]]:
    """Groups as sorted lists, the largest by total trade first."""
    gs = [sorted(g) for g in groups]
    return sorted(gs, key=lambda g: (-sum(strength[n] for n in g), g[0]))


def louvain_best(G, resolution: float, seed: int = N2["seed"], runs: int = N2["runs"]) -> dict:
    """Louvain, `runs` times on one random stream seeded with `seed`; keeps the run with the highest modularity."""
    import networkx as nx
    rng = random.Random(seed)
    s = total_trade(G)
    qs, parts, best = [], [], None
    for r in range(runs):
        comms = nx.community.louvain_communities(G, weight="weight", resolution=resolution, seed=rng)
        q = nx.community.modularity(G, comms, weight="weight", resolution=resolution)
        qs.append(q)
        parts.append(frozenset(frozenset(c) for c in comms))
        if best is None or q > best[1]:
            best = (comms, q, r)
    groups = canonical(best[0], s)
    return {"resolution": resolution, "groups": groups, "modularity": best[1],
            "modularity_at_resolution_1": nx.community.modularity(G, groups, weight="weight", resolution=1.0),
            "best_run": best[2] + 1, "runs_modularity": qs, "distinct_partitions": len(set(parts))}


def group_report(G, groups, node: int = IDN, top: int = N2["top"], partners: int = N2["partners"]) -> dict:
    s = total_trade(G)
    gid = next(n for n, g in enumerate(groups) if node in g)
    g = groups[gid]
    largest = sorted(g, key=lambda n: (-s[n], n))[:top]
    near = sorted(((n, G[node][n]["weight"]) for n in g if n != node and G.has_edge(node, n)),
                  key=lambda x: (-x[1], x[0]))[:partners]
    return {"group": gid, "size": len(g), "members": g, "largest": largest, "partners": near,
            "group_total_trade": sum(s[n] for n in g), "node_total_trade": s[node]}


def stable(largest_by_resolution: dict) -> bool:
    return len({frozenset(v) for v in largest_by_resolution.values()}) == 1


# ── TR-N3 ────────────────────────────────────────────────────────────────────────────────────────────────────
def hs12_list(prefixes, links: dict) -> dict:
    """TR-4a's products in HS12: the same codes when no UNSD correlation link between HS 2012, 2017 and 2022 joins a
    subheading inside them to one outside (tr_editions.crossings); otherwise the run stops for an amendment."""
    import tr_editions as te
    found = {}
    for name in ("hs2017_hs2012", "hs2022_hs2017"):
        if links.get(name) is None:
            raise tc.StopForAmendment(f"TR-N3: the correlation table {name} is missing")
        cross = te.crossings(prefixes, links[name])
        if cross:
            found[name] = [(r["new"], r["old"], r["relationship"]) for r in cross]
    if found:
        raise tc.StopForAmendment(f"TR-N3: TR-4a's products change scope between HS editions: {found}")
    return {"hs12": tuple(prefixes), "tables": ["hs2017_hs2012", "hs2022_hs2017"], "crossings": 0}


def _has(k, prefixes):
    return k.str.startswith(tuple(prefixes))


def stage1(flows, products, exporter: int = IDN, years=N3["years"]):
    """Indonesia's exports of `products` by destination, the mean of the years (a missing year counts as zero)."""
    d = points(flows[flows.t.isin(years) & (flows.i == exporter) & _has(flows.k, products)])
    by = (d.groupby("j").v.sum() / len(years)).sort_values(ascending=False, kind="mergesort")
    out = by.rename("v_mean").reset_index()
    out["share"] = out.v_mean / out.v_mean.sum()
    return out.sort_values(["v_mean", "j"], ascending=[False, True]).reset_index(drop=True)


def stage2(flows, exporters, goods: dict, years=N3["years"]):
    import pandas as pd
    rows = []
    for good, codes in goods.items():
        d = points(flows[flows.t.isin(years) & flows.i.isin(exporters) & _has(flows.k, codes)])
        by = d.groupby(["i", "j"]).v.sum() / len(years)
        rows += [(int(i), good, int(j), float(v)) for (i, j), v in by.items()]
    out = pd.DataFrame(rows, columns=["i", "good", "j", "v_mean"])
    return out.sort_values(["v_mean", "i", "good", "j"], ascending=[False, True, True, True]).reset_index(drop=True)


def compute_n3(flows, products) -> dict:
    s1 = stage1(flows, products)
    top = [int(j) for j in s1.j.head(N3["top"])]
    s2 = stage2(flows, top, N3["goods"])
    return {"stage1": s1, "top": top, "stage2": s2}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Records
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def economies() -> dict:
    import csv
    out = {}
    for r in csv.DictReader(open(tc.DERIVED / "baci_hs92" / "country_codes.csv", encoding="utf-8")):
        name = r["country_name"]
        try:
            name = name.encode("latin-1").decode("utf-8")            # the file double-encodes a few names
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
        out[int(r["country_code"])] = {"iso3": r["country_iso3"], "name": name}
    out[tc.BACI_TWN] = {"iso3": "TWN", "name": "Taiwan", "baci_name": "Other Asia, nes", "baci_iso3": "S19"}
    return out


def _who(code: int, eco: dict) -> dict:
    e = eco.get(int(code), {"iso3": "?", "name": f"BACI {code}"})
    return {"code": int(code), "iso3": e["iso3"], "name": e["name"]}


def _inputs() -> list:
    return (tc.inputs_identity("network") +
            [{"file": "data/revamp/derived/baci_hs92/country_codes.csv",
              **tc.source_ref(tc.DERIVED / "baci_hs92" / "country_codes.csv")}])


def _taiwan_note() -> str:
    return ("BACI's country table names two codes 'nes': 490 'Other Asia, nes' and 697 'Europe EFTA, nes'. 697 is left "
            "out. 490 is Taiwan in this study (spec 'Records': Hong Kong, Macao and Taiwan are separate partners, the "
            "old case's convention D-P3), so it stays a point. The same values with 490 left out too are under "
            "'reported', beside the measurement, never in its place.")


def run_n1(pairs, eco) -> dict:
    pr = pagerank_table(pairs)
    pr.assign(iso3=pr.code.map(lambda c: _who(c, eco)["iso3"]), name=pr.code.map(lambda c: _who(c, eco)["name"])) \
      .to_csv(OUT / "pagerank.csv", index=False)
    par = partner_counts(pairs)
    r = compute_n1(pr, par)
    alt = compute_n1(pagerank_table(pairs, drop=(tc.BACI_TWN,)), par)
    d = points(pairs)
    by_value = {}
    for t, g in d.groupby("t", sort=True):
        x, m = g.groupby("i").v.sum(), g.groupby("j").v.sum()
        by_value[int(t)] = {"export_rank": int(1 + (x > x.get(IDN, 0.0)).sum()),
                            "import_rank": int(1 + (m > m.get(IDN, 0.0)).sum())}
    top = {}
    for t in (N1["before"][0], N1["after"][1]):
        g = pr[pr.t == t]
        top[str(t)] = {k: [_who(c, eco)["name"] for c in g.sort_values(f"{k}_rank").code.head(10)]
                       for k in ("export", "import")}
    rec = tc.record(
        "TR-N1", "Indonesia's place in the trade network (a measurement, not judged)", N1_RULE, "Measured",
        inputs=_inputs(), amendment=AMENDMENT, network=NETWORK_RULE,
        value={"indonesia_by_year": r["by_year"], "summary_mean_rank": r["summary"]},
        reported={"ten_highest_ranked": top,
                  "rank_by_value_for_scale": {"note": "Indonesia's rank by the value of its exports and of its "
                                                      "imports among the same economies, not a centrality",
                                              "by_year": by_value},
                  "with_490_left_out_too": {"summary_mean_rank": alt["summary"],
                                            "by_year_ranks": {y: {"export_rank": v["export_rank"],
                                                                  "import_rank": v["import_rank"]}
                                                              for y, v in alt["by_year"].items()}}},
        notes=[_taiwan_note(),
               "A year's network holds the economies in that year's BACI records (BACI's codes for former groupings "
               "such as Belgium-Luxembourg to 1998 or Serbia and Montenegro to 2005 count as points in their years), "
               "so the number of economies changes a little from year to year ('economies' each year).",
               "PageRank: weighted by value, damping 0.85, both ways; uniform teleport; an economy with no outgoing "
               "link spreads its score evenly; solved to tolerance 1e-12 (networkx). Scores sum to 1 over the "
               "economies of a year. Rank 1 is the highest score.",
               "Partners: importers that bought at least US$10 million from Indonesia in the year (BACI's values, "
               "FOB, current US$). The floor is in current dollars, so it is easier to reach in later years, as "
               "prices and trade grow; the count is not adjusted for that.",
               "A PageRank score is a share of the whole network's weight (all scores in a year sum to 1), so it "
               "moves with the number of economies and with everyone else's trade; the rank is the steadier reading. "
               "Centrality and size go together; Indonesia's rank by value is under 'reported' for scale.",
               "BACI's values are CEPII's reconciled records, which put Indonesia's exports about a sixth above BPS's "
               "(G-B5; TR-1b). They are used here for the shape of the network only (Amendment 9), never as levels."],
        does_not_say=DOES_NOT_SAY, units={"score": "PageRank score (sums to 1 over the year's economies)"},
        outputs=["data/revamp/derived/network/pagerank.csv"])
    return rec


def run_n2(pairs, eco) -> dict:
    import pandas as pd
    windows, rows, alt = {}, [], {}
    for w in N2["windows"]:
        key = f"{w[0]}-{w[1]}"
        G = window_graph(pairs, w)
        s = total_trade(G)
        res = {}
        for gamma in (N2["resolution"],) + N2["stability"]:
            lb = louvain_best(G, gamma)
            rep = group_report(G, lb["groups"])
            res[gamma] = (lb, rep)
            for gid, g in enumerate(lb["groups"]):
                rows += [(key, gamma, n, _who(n, eco)["iso3"], _who(n, eco)["name"], gid, s[n]) for n in g]
        lb, rep = res[N2["resolution"]]
        idn_total = rep["node_total_trade"]
        overall = sorted(((n, G[IDN][n]["weight"]) for n in G[IDN]), key=lambda x: (-x[1], x[0]))[:N2["partners"]]
        gid_of = {n: gid for gid, g in enumerate(lb["groups"]) for n in g}
        alt.setdefault("_overall", {})[key] = [{**_who(n, eco), "trade_both_ways_usd": v * 1000,
                                                "share_of_indonesia_trade": v / idn_total,
                                                "in_indonesia_group": gid_of[n] == rep["group"]}
                                               for n, v in overall]
        largest = {str(g): [_who(n, eco)["name"] for n in res[g][1]["largest"]] for g in res}
        windows[key] = {
            "years": list(range(w[0], w[1] + 1)), "economies": G.number_of_nodes(), "links": G.number_of_edges(),
            "modularity": lb["modularity"], "groups": len(lb["groups"]), "best_run": lb["best_run"],
            "runs_modularity": lb["runs_modularity"], "distinct_partitions_in_10_runs": lb["distinct_partitions"],
            "indonesia_group": {
                "group": rep["group"], "size": rep["size"],
                "members": [_who(n, eco)["name"] for n in sorted(rep["members"], key=lambda n: (-s[n], n))],
                "share_of_all_trade_in_the_network": rep["group_total_trade"] / sum(s.values()),
                "three_largest": [{**_who(n, eco), "total_trade_usd": s[n] * 1000} for n in rep["largest"]],
                "five_largest_partners_inside": [{**_who(n, eco), "trade_both_ways_usd": v * 1000,
                                                  "share_of_indonesia_trade": v / idn_total}
                                                 for n, v in rep["partners"]]},
            "all_groups": [{"group": gid, "size": len(g), "three_largest": [_who(n, eco)["name"] for n in
                                                                          sorted(g, key=lambda n: (-s[n], n))[:3]],
                            "share_of_all_trade_in_the_network": sum(s[n] for n in g) / sum(s.values())}
                           for gid, g in enumerate(lb["groups"])],
            "stability": {"three_largest_by_resolution": largest,
                          "stable": stable({g: res[g][1]["largest"] for g in res}),
                          "by_resolution": {str(g): {"modularity": res[g][0]["modularity"],
                                                     "modularity_at_resolution_1":
                                                         res[g][0]["modularity_at_resolution_1"],
                                                     "groups": len(res[g][0]["groups"]),
                                                     "indonesia_group_size": res[g][1]["size"],
                                                     "best_run": res[g][0]["best_run"],
                                                     "distinct_partitions_in_10_runs":
                                                         res[g][0]["distinct_partitions"]} for g in res}}}
        Ga = window_graph(pairs, w, drop=(tc.BACI_TWN,))
        ra = {g: group_report(Ga, louvain_best(Ga, g)["groups"]) for g in (N2["resolution"],) + N2["stability"]}
        alt[key] = {"three_largest": [_who(n, eco)["name"] for n in ra[N2["resolution"]]["largest"]],
                    "five_largest_partners_inside": [_who(n, eco)["name"] for n, _ in ra[N2["resolution"]]["partners"]],
                    "group_size": ra[N2["resolution"]]["size"],
                    "stable": stable({g: ra[g]["largest"] for g in ra}),
                    "three_largest_by_resolution": {str(g): [_who(n, eco)["name"] for n in ra[g]["largest"]]
                                                    for g in ra},
                    "economies": Ga.number_of_nodes()}
    overall = alt.pop("_overall")
    pd.DataFrame(rows, columns=["window", "resolution", "code", "iso3", "name", "group", "total_trade_kusd"]) \
        .to_csv(OUT / "groups.csv", index=False)
    import networkx as nx
    return tc.record(
        "TR-N2", "Trading groups (a measurement, not judged)", N2_RULE, "Measured", inputs=_inputs(),
        amendment=AMENDMENT, network=NETWORK_RULE, value=windows,
        reported={"with_490_left_out_too": alt,
                  "indonesia_five_largest_partners_overall": {
                      "note": "Indonesia's five largest partners in the whole network, beside the five inside its "
                              "group, so the two are not confused", "by_window": overall}},
        notes=[_taiwan_note(),
               "The window's network: for each pair, the trade both ways summed over the window's three years and "
               "divided by three (a year without trade counts as zero); the points are the economies that appear in "
               "any of the window's years.",
               "Louvain: networkx louvain_communities (threshold 1e-7, all levels), weighted. 'Seed 42, the best of "
               "10 runs': one random stream, random.Random(42), drives the ten runs in turn; the run with the highest "
               "modularity at its own resolution is kept (the first on a tie). Modularity is weighted (networkx). "
               "Groups are numbered by their total trade, largest first.",
               "Total trade: an economy's exports plus imports with every other point, the window's yearly mean (its "
               "weighted degree), in current US$. The three largest economies are compared as a set.",
               "Group numbers belong to one window and one resolution: the same number in two windows is not the "
               "same group. 'Stable' says only that the group's three largest economies stay the same at resolutions "
               "0.8, 1.0 and 1.2; its other members may change.",
               "The ten runs need not agree: 'distinct_partitions_in_10_runs' and 'runs_modularity' show how much "
               "they differed. Smaller economies can move between groups from run to run; the record keeps the best "
               "run only.",
               f"networkx {nx.__version__}: Louvain's outcome can depend on the library version and on the order the "
               "network is built in (economies and links are added in code order)."],
        does_not_say=DOES_NOT_SAY + " A group is a set of economies that trade more with each other than their "
                                    "size alone would suggest; it is not a bloc, an agreement or a policy.",
        outputs=["data/revamp/derived/network/groups.csv"])


def run_n3(flows, eco) -> dict:
    import tr_editions as te
    mapping = hs12_list(N3["stage1"], te.load_links())
    r = compute_n3(flows, mapping["hs12"])
    s1, s2, top = r["stage1"], r["stage2"], r["top"]
    total1 = float(s1.v_mean.sum())
    parts = {}
    for name, codes in STAGE1_PARTS.items():
        d = points(flows[flows.t.isin(N3["years"]) & (flows.i == IDN) & _has(flows.k, codes)])
        parts[name] = float(d.v.sum()) / len(N3["years"]) * 1000
    mix = {}
    for j in top:
        d = points(flows[flows.t.isin(N3["years"]) & (flows.i == IDN) & (flows.j == j) &
                         _has(flows.k, mapping["hs12"])])
        mix[_who(j, eco)["name"]] = {name: float(d[_has(d.k, codes)].v.sum()) / len(N3["years"]) * 1000
                                     for name, codes in STAGE1_PARTS.items()}
    yrs, nes = N3["years"], sorted(NES)
    nes1 = flows[flows.t.isin(yrs) & (flows.i == IDN) & flows.j.isin(nes) & _has(flows.k, mapping["hs12"])]
    goods = tuple(c for v in N3["goods"].values() for c in v)
    nes2 = flows[flows.t.isin(yrs) & flows.i.isin(top) & flows.j.isin(nes) & _has(flows.k, goods)]
    s1.assign(**{"iso3": s1.j.map(lambda c: _who(c, eco)["iso3"]), "name": s1.j.map(lambda c: _who(c, eco)["name"]),
                 "usd_mean": s1.v_mean * 1000}).to_csv(OUT / "tr_n3_stage1.csv", index=False)
    s2.assign(**{"exporter": s2.i.map(lambda c: _who(c, eco)["name"]),
                 "destination": s2.j.map(lambda c: _who(c, eco)["name"]),
                 "usd_mean": s2.v_mean * 1000}).to_csv(OUT / "tr_n3_stage2.csv", index=False)
    stage2 = {}
    for i in top:
        stage2[_who(i, eco)["name"]] = {}
        for good in N3["goods"]:
            d = s2[(s2.i == i) & (s2.good == good)]
            tot = float(d.v_mean.sum())
            stage2[_who(i, eco)["name"]][good] = {
                "total_usd": tot * 1000,
                "destinations": len(d),
                "largest": [{**_who(j, eco), "usd": v * 1000, "share": (v / tot) if tot else None}
                            for j, v in zip(d.j.head(10), d.v_mean.head(10))]}
    largest = [{"exporter": _who(i, eco)["name"], "good": g, "destination": _who(j, eco)["name"], "usd": v * 1000}
               for i, g, j, v in s2.head(20)[["i", "good", "j", "v_mean"]].itertuples(index=False)]
    comb = s2.groupby("j").v_mean.sum().sort_values(ascending=False, kind="mergesort")
    return tc.record(
        "TR-N3", "The nickel chain as a flow (a measurement, not judged)", N3_RULE, "Measured", inputs=_inputs() +
        tc.inputs_identity("hs_editions"), amendment=AMENDMENT, network=NETWORK_RULE,
        value={"stage1": {"product_list_hs12": list(mapping["hs12"]), "total_usd": total1 * 1000,
                          "destinations": len(s1),
                          "by_destination": [{**_who(j, eco), "usd": v * 1000, "share": sh}
                                             for j, v, sh in zip(s1.j, s1.v_mean, s1.share)][:25],
                          "three_largest_destinations": [_who(j, eco)["name"] for j in top]},
               "stage2": {"exporters": [_who(j, eco)["name"] for j in top],
                          "goods": {g: list(c) for g, c in N3["goods"].items()},
                          "by_exporter_and_good": stage2, "largest_flows": largest}},
        reported={"stage1_by_product_usd": parts, "stage1_mix_of_the_three_largest_destinations_usd": mix,
                  "stage2_all_three_exporters_by_destination_usd":
                      [{**_who(j, eco), "usd": v * 1000} for j, v in comb.head(15).items()],
                  "left_out_nes_destinations_usd": {"stage1": float(nes1.v.sum()) / len(yrs) * 1000,
                                                    "stage2": float(nes2.v.sum()) / len(yrs) * 1000}},
        left_out=N3["left_out"], mapping=mapping,
        notes=[_taiwan_note(),
               "Stage 1 uses TR-4a's product list, nickel ore (2604) plus the nickel chain (720260, all of HS 75, "
               "283324, 7218-7223), read in BACI HS12. The UNSD correlation tables the run already uses show no "
               "change of scope for these codes between HS 2012, 2017 and 2022, so the HS12 codes are the same. The "
               "ore's own part is under 'reported'.",
               "Each stage is the mean of 2022, 2023 and 2024 (the three years' sum divided by three; a pair without "
               "trade in a year counts as zero there). BACI's values: CEPII's reconciled records, FOB, current US$.",
               "Stage 2 counts everything those economies export of these goods, made from any nickel or none; it "
               "cannot follow Indonesia's nickel itself.",
               "Electric cars (870380) are left out: the code exists only from HS 2017, which neither BACI release "
               "used here holds.",
               "850760 holds every lithium-ion cell and battery, with nickel in it or not (lithium iron phosphate "
               "cells carry none); the code does not say which.",
               "Stainless steel (7218-7223) is in both stages: in stage 1 as Indonesia's own exports, in stage 2 as "
               "the three destinations' exports.",
               "The dollar values are BACI's (CEPII's reconciled records), used for structure only (Amendment 9, "
               "decision 2): the page shows them as shares, and every dollar level on the page comes from BPS."],
        does_not_say=DOES_NOT_SAY + " Stage 2 shows where those economies' downstream goods go. It cannot follow "
                                    "Indonesia's nickel itself.",
        outputs=["data/revamp/derived/network/tr_n3_stage1.csv", "data/revamp/derived/network/tr_n3_stage2.csv"])


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# The picture for the page and the video
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def view_links(G, nodes, cut: float) -> list[tuple[int, int, float]]:
    """Links among `nodes` at or above `cut`, plus each economy's largest link among them, so none floats free."""
    H = G.subgraph(nodes)
    keep = {(a, b) for a, b, w in H.edges(data="weight") if w >= cut}
    for n in H.nodes:
        nb = sorted(H[n].items(), key=lambda x: (-x[1]["weight"], x[0]))
        if nb:
            keep.add(tuple(sorted((n, nb[0][0]))))
    return sorted((a, b, H[a][b]["weight"]) for a, b in {tuple(sorted(e)) for e in keep})


def layout3d(nodes, links, seed: int = VIZ["seed"], iterations: int = VIZ["iterations"]) -> dict:
    import networkx as nx
    wmax = max(w for _, _, w in links)
    H = nx.Graph()
    H.add_nodes_from(sorted(nodes))
    H.add_weighted_edges_from(sorted((a, b, (w / wmax) ** 0.5) for a, b, w in links))
    pos = nx.spring_layout(H, dim=3, weight="weight", seed=seed, iterations=iterations, threshold=1e-7,
                           method="force")
    return {int(n): [round(float(c), 4) for c in p] for n, p in pos.items()}


def run_viz(pairs, eco) -> dict:
    import networkx as nx
    import pandas as pd
    pr = pd.read_csv(OUT / "pagerank.csv")
    groups = pd.read_csv(OUT / "groups.csv")
    G = window_graph(pairs, VIZ["window"])
    s = total_trade(G)
    view = [n for n, _ in sorted(s.items(), key=lambda x: (-x[1], x[0]))[:VIZ["top"]]]
    if IDN not in view:
        view.append(IDN)
    links = view_links(G, view, VIZ["cut_kusd"])
    pos = layout3d(view, links)
    years = list(YEARS92)
    g10 = groups[groups.resolution == N2["resolution"]]
    econ = []
    for n in view:
        p = pr[pr.code == n].set_index("t")
        col = lambda c, cast: [cast(p.at[y, c]) if y in p.index else None for y in years]   # noqa: E731
        econ.append({**_who(n, eco), "total_trade_usd_2022_2024": s[n] * 1000,
                     "total_trade_rank_2022_2024": 1 + sum(1 for v in s.values() if v > s[n]),
                     "pos": pos[n],
                     "group": {f"{a}-{b}": (int(g10[(g10.window == f"{a}-{b}") & (g10.code == n)].group.iloc[0])
                                            if ((g10.window == f"{a}-{b}") & (g10.code == n)).any() else None)
                               for a, b in N2["windows"]},
                     "pagerank": {"export_score": col("export_score", float), "export_rank": col("export_rank", int),
                                  "import_score": col("import_score", float), "import_rank": col("import_rank", int)}})
    gaps = {e["name"]: [y for y, r in zip(years, e["pagerank"]["export_rank"]) if r is None] for e in econ}
    gaps = {k: v for k, v in gaps.items() if v}
    gsum = {}
    for a, b in N2["windows"]:
        key = f"{a}-{b}"
        gw = g10[g10.window == key]
        tot = gw.total_trade_kusd.sum()
        gsum[key] = [{"group": int(gid), "size": len(g),
                      "three_largest": [str(x) for x in g.sort_values(["total_trade_kusd", "code"],
                                                                       ascending=[False, True])["name"].head(3)],
                      "share_of_all_trade": float(g.total_trade_kusd.sum() / tot),
                      "in_view": sorted(int(c) for c in g.code if c in view)}
                     for gid, g in gw.groupby("group")]
    out = {
        "what": "The world trade network for the trade study's page and video (spec Amendment 9): the 60 economies "
                "with the most trade in 2022-2024 plus Indonesia, their PageRank every year (TR-N1), their groups in "
                "each window (TR-N2), the largest links among them, and one fixed 3-D layout.",
        "data": "BACI HS92, release V202601 (CEPII), 1995-2024; Etalab Open Licence 2.0. Values are CEPII's reconciled "
                "records, FOB, current US$, used for the shape of trade only (Amendment 9).",
        "years": years,
        "economies": econ,
        "empty_years": {"by_economy": gaps,
                        "note": "PageRank is null in years when BACI records the economy only inside a former "
                                "grouping (BACI's codes such as 58, Belgium-Luxembourg to 1998, and 711, the Southern "
                                "African Customs Union to 1999), which is not among the economies shown."},
        "groups": {"resolution": N2["resolution"], "by_window": gsum,
                   "note": "Group numbers are per window, largest total trade first; the same number in two windows "
                           "is not the same group."},
        "links": {"window": "2022-2024", "cut_usd": VIZ["cut_kusd"] * 1000,
                  "rule": f"Links among the economies shown whose trade both ways, the yearly mean of 2022-2024, is at "
                          f"least US${VIZ['cut_kusd'] / 1e6:.0f} billion; each economy also keeps its largest link "
                          f"among them, so none floats free.",
                  "pairs": [[a, b, round(w * 1000)] for a, b, w in links]},
        "layout": {"method": "Fruchterman-Reingold force-directed layout in three dimensions (networkx spring_layout, "
                             "method 'force'), computed once on the links above, with each link's spring weight the "
                             "square root of its trade over the largest link's trade",
                   "seed": VIZ["seed"], "iterations": VIZ["iterations"], "threshold": 1e-7,
                   "networkx": nx.__version__,
                   "scale": "positions centred on 0 and scaled so the largest coordinate is 1",
                   "seed_note": "360, the study's layout seed (the 3-D product space uses it)"},
        "built_utc": tc.utc_now(),
        "code_md5": {k: v for k, v in tc.code_hashes().items() if k.endswith("tr_network.py")},
    }
    tc.write_json(OUT / "viz.json", out)
    tc.log(f"  viz.json: {len(econ)} economies, {len(links)} links")
    return out


def measure() -> None:
    import pandas as pd
    eco = economies()
    pairs = pd.read_parquet(OUT / "pairs_hs92.parquet")
    flows = pd.read_parquet(OUT / "nickel_hs12.parquet")
    run_n1(pairs, eco)
    run_n2(pairs, eco)
    run_n3(flows, eco)
    _update_manifest()


def viz() -> None:
    import pandas as pd
    run_viz(pd.read_parquet(OUT / "pairs_hs92.parquet"), economies())
    _update_manifest()


if __name__ == "__main__":
    steps = sys.argv[1:] or ["all"]
    if steps == ["all"]:
        steps = ["build92", "build12", "ties", "measure", "viz"]
    for s in steps:
        tc.log(f"network {s}")
        {"build92": lambda: build("HS92"), "build12": lambda: build("HS12"), "ties": ties_to_run,
         "measure": measure, "viz": viz}[s]()
