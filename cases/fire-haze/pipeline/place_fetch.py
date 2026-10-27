"""Downloads for the "place" track of the fire-and-haze revamp (checks PR-3, PR-5, PP-3, PP-4a, PP-4b in
spec/revamp-2026-10.md). Runs on the research VM, one job per call:

    python3 -I pipeline/place_fetch.py <job>

Jobs that more than one track needs land in data/raw/shared/<name>/ with <name>.downloading while running and
<name>.done when complete; if another track's .downloading marker is there, the job waits for its .done.

    shared_viirs     the case's raw VIIRS S-NPP 375 m points (FIRMS bulk 2012-2024 + API windows to 2026-08-30),
                     restored from the backup bucket (raw/firms_bulk, raw/firms_windows)
    shared_peatgrids PEATGRIDS peat thickness (Widyastuti et al. 2025, CC BY 4.0), restored from the bucket copy the
                     case made of Zenodo 12559239 (raw/static/global_peatThickness_v1.tif); MD5 checked against Zenodo
    shared_gaveau    Gaveau et al. 2021 Sentinel-2 burned area 2019 (Zenodo 4551243, CC BY 4.0)
    shared_fwi       the case's CEMS fire historical v1 parts (fwi_parts, per year), restored from the bucket
    dadap            Dadap et al. canal-and-road map (Stanford purl yj761xk5815, CC BY 3.0)
    codab            OCHA/HDX COD-AB Indonesia admin boundaries incl. ADM4 villages (CC BY-IGO)
    osm              Geofabrik extracts of OpenStreetMap, Sumatra and Kalimantan (ODbL)
    mcd12q1          MODIS MCD12Q1 v061 land cover, 2015, tiles over Sumatra and Kalimantan (NASA LP DAAC, open)
    gfa              Global Fire Atlas v20260408 perimeters (Zenodo 17669692, CC BY 4.0): each year 2012-2025 is fetched
                     as one byte range of the archive, unpacked, clipped to the case's box and deleted; only the clip stays

Credentials are read from the repository's .env and never printed.
"""
import hashlib
import json
import os
import struct
import subprocess
import sys
import time
import urllib.request
import zlib
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
DATA = CASE / "data"
SHARED = DATA / "raw" / "shared"
RAW = DATA / "raw" / "place"
GCS = ":gcs:raw-data-open-study/cases/fire-haze/data"
GCS_FLAGS = ["--gcs-service-account-file", str(Path.home() / ".config/gcp/openstudy-backup.json"),
             "--gcs-bucket-policy-only"]
BOX = (94.5, -9.5, 119.5, 6.5)   # the case's box (95-119E, 9S-6N) with a half-degree margin

GFA_URL = "https://zenodo.org/api/records/17669692/files/SHP_perimeters.zip/content"
GFA_SIZE = 3049703575
GFA_YEARS = range(2012, 2026)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def env(key: str) -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{key} missing from .env")


def md5(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


FLOOR_GB = 4.0   # the coordinator's rule (2026-10-22): at least 4 GB free on the VM at all times


def guard(need_gb: float) -> None:
    """Start a step only if at least FLOOR_GB would remain free after it; otherwise stop and say so."""
    import shutil
    free = shutil.disk_usage("/").free / 1e9
    if free - need_gb < FLOOR_GB:
        raise SystemExit(f"disk floor: {free:.1f} GB free, step needs {need_gb:.1f} GB, floor {FLOOR_GB} GB; stopped")


def curl(url: str, dest: Path, extra: list[str] | None = None) -> None:
    guard(0.6)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    cmd = ["curl", "-sS", "-L", "--fail", "--retry", "8", "--retry-delay", "20", "--retry-all-errors",
           "-C", "-", "-o", str(tmp), url] + (extra or [])
    subprocess.run(cmd, check=True)
    tmp.rename(dest)


def rclone(sub: str, dest: Path, include: str | None = None) -> None:
    guard(0.6)
    dest.mkdir(parents=True, exist_ok=True)
    cmd = ["rclone", "copy", f"{GCS}/{sub}", str(dest)] + GCS_FLAGS
    if include:
        cmd += ["--include", include]
    subprocess.run(cmd, check=True)


class Shared:
    """A dataset in data/raw/shared/<name>/: claim it, or wait for the track that did."""

    def __init__(self, name: str):
        self.name, self.dir = name, SHARED / name
        self.done, self.busy = SHARED / f"{name}.done", SHARED / f"{name}.downloading"

    def __enter__(self):
        SHARED.mkdir(parents=True, exist_ok=True)
        while True:
            if self.done.exists():
                log(f"{self.name}: already done")
                return None
            try:
                fd = os.open(self.busy, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"place track {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n".encode())
                os.close(fd)
                self.dir.mkdir(parents=True, exist_ok=True)
                return self
            except FileExistsError:
                log(f"{self.name}: another track is downloading it; waiting")
                time.sleep(60)

    def finish(self, info: dict) -> None:
        info["completed_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        (self.dir / "SOURCE.json").write_text(json.dumps(info, indent=1))
        self.done.write_text(json.dumps(info) + "\n")
        self.busy.unlink(missing_ok=True)

    def __exit__(self, et, ev, tb):
        if et is not None:
            self.busy.unlink(missing_ok=True)   # let another track retry
        return False


def zenodo_files(rec: str) -> dict:
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{rec}", timeout=120) as r:
        j = json.load(r)
    return {f["key"]: f for f in j["files"]}


# ── shared ──────────────────────────────────────────────────────────────────────────────
def shared_viirs():
    with Shared("viirs_snpp_raw") as s:
        if s is None:
            return
        rclone("raw/firms_bulk", s.dir / "firms_bulk")
        rclone("raw/firms_windows", s.dir / "firms_windows")
        n = {d: len(list((s.dir / d).iterdir())) for d in ("firms_bulk", "firms_windows")}
        s.finish({"what": "VIIRS S-NPP 375 m active fires, raw as downloaded by the case (pipeline/ingest_fires.py)",
                  "from": f"{GCS}/raw/firms_bulk and raw/firms_windows",
                  "content": "FIRMS per-country bulk CSVs 2012-2024 (Indonesia, Malaysia, Singapore; standard "
                             "processing) and FIRMS area-API windows 2025-01-01 to 2026-08-30 (SP then NRT)",
                  "files": n, "licence": "NASA FIRMS, open; cite FIRMS",
                  "clean_with": "ingest_fires.normalise + ingest_fires.clean with data/static_mask.parquet"})


def shared_peatgrids():
    with Shared("peatgrids") as s:
        if s is None:
            return
        rclone("raw/static", s.dir, include="global_peatThickness_v1.tif")
        f = s.dir / "global_peatThickness_v1.tif"
        z = zenodo_files("12559239")["global_peatThickness_v1.tif"]
        got, want = md5(f), z["checksum"].split(":")[1]
        if got != want:
            raise SystemExit(f"PEATGRIDS md5 {got} != Zenodo {want}")
        s.finish({"what": "PEATGRIDS peat thickness v1 (Widyastuti et al. 2025), 1 km",
                  "doi": "10.5281/zenodo.12559239", "licence": "CC BY 4.0", "md5": got,
                  "md5_matches_zenodo": True, "from": f"{GCS}/raw/static (the case's copy of the Zenodo file)",
                  "peat_rule_in_case": "thickness > 0.05 m (ingest_static.peat_to_grid)"})


def shared_gaveau():
    with Shared("gaveau2019_s2") as s:
        if s is None:
            return
        files = zenodo_files("4551243")
        out = {}
        for k in ("2019_burnedarea_indonesia.zip", "Reference_dataset.zip"):
            f = s.dir / k
            curl(files[k]["links"]["self"], f)
            got, want = md5(f), files[k]["checksum"].split(":")[1]
            if got != want:
                raise SystemExit(f"{k} md5 {got} != {want}")
            out[k] = {"bytes": f.stat().st_size, "md5": got}
        s.finish({"what": "Gaveau et al. 2021 (ESSD 13:5353), 2019 burned area of Indonesia from Sentinel-2, 20 m",
                  "doi": "10.5281/zenodo.4551243", "licence": "CC BY 4.0", "files": out})


def shared_fwi():
    with Shared("cems_fwi_parts") as s:
        if s is None:
            return
        rclone("fwi_parts", s.dir)
        n = sorted(p.name for p in s.dir.glob("*.parquet"))
        s.finish({"what": "the case's CEMS fire historical v1 parts (pipeline/ingest_era5.py or ingest_indices.py), "
                          "one parquet per year", "doi": "10.24381/cds.0e89c522", "licence": "CC BY 4.0",
                  "from": f"{GCS}/fwi_parts", "files": n})


# ── this track ──────────────────────────────────────────────────────────────────────────
def dadap():
    f = RAW / "dadap" / "geotiffs.zip"
    if not f.exists():
        curl("https://stacks.stanford.edu/file/druid:yj761xk5815/geotiffs.zip", f)
    log("dadap", f.stat().st_size, md5(f))


def codab():
    f = RAW / "codab" / "idn_admin_boundaries.gdb.zip"
    if not f.exists():
        curl("https://data.humdata.org/dataset/84a1d98a-790b-4d66-9d14-bbfa48500802/resource/"
             "c740a308-0a63-46d6-ab15-b041e62eff58/download/idn_admin_boundaries.gdb.zip", f)
    log("codab", f.stat().st_size, md5(f))


def osm():
    for r in ("sumatra", "kalimantan"):
        f = RAW / "osm" / f"{r}-latest.osm.pbf"
        if not f.exists():
            curl(f"https://download.geofabrik.de/asia/indonesia/{r}-latest.osm.pbf", f)
        log("osm", r, f.stat().st_size, md5(f))
        st = subprocess.run(["curl", "-sIL", f"https://download.geofabrik.de/asia/indonesia/{r}-latest.osm.pbf"],
                            capture_output=True, text=True).stdout
        (RAW / "osm" / f"{r}.headers.txt").write_text(st)


def mcd12q1():
    q = ("https://cmr.earthdata.nasa.gov/search/granules.json?short_name=MCD12Q1&version=061"
         "&temporal=2015-01-01T00:00:00Z,2015-01-02T00:00:00Z&bounding_box=95,-9,119,6&page_size=100")
    with urllib.request.urlopen(q, timeout=120) as r:
        ents = json.load(r)["feed"]["entry"]
    tok = env("EARTHDATA_TOKEN")
    got = []
    for e in ents:
        url = next(l["href"] for l in e["links"] if l["href"].endswith(".hdf") and l["href"].startswith("https"))
        tile = url.rsplit("/", 1)[1].split(".")[2]
        if tile not in ("h27v08", "h27v09", "h28v08", "h28v09", "h29v08", "h29v09"):
            continue
        f = RAW / "mcd12q1" / url.rsplit("/", 1)[1]
        if not f.exists():
            # curl drops the Authorization header on the cross-host redirect to the signed S3 URL
            curl(url, f, ["-H", f"Authorization: Bearer {tok}"])
        got.append({"tile": tile, "file": f.name, "bytes": f.stat().st_size, "url": url})
        log("mcd12q1", tile, f.stat().st_size)
    (RAW / "mcd12q1" / "granules.json").write_text(json.dumps(got, indent=1))


def _range(url: str, a: int, b: int, dest: Path) -> None:
    for k in range(10):
        try:
            subprocess.run(["curl", "-sS", "-L", "--fail", "-r", f"{a}-{b}", "-o", str(dest), url], check=True)
            if dest.stat().st_size == b - a + 1:
                return
        except subprocess.CalledProcessError:
            pass
        log(f"  range {a}-{b}: retry {k + 1}")
        time.sleep(30 * (k + 1))
    raise SystemExit("range download failed")


def _central_dir() -> dict:
    tmp = RAW / "gfa" / "_tail.bin"
    tail_start = GFA_SIZE - 200000
    _range(GFA_URL, tail_start, GFA_SIZE - 1, tmp)
    tail = tmp.read_bytes()
    i = tail.rfind(b"PK\x05\x06")
    _, _, _, _, n, cd_size, cd_off, _ = struct.unpack("<IHHHHIIH", tail[i:i + 22])
    if cd_off >= tail_start:
        cd = tail[cd_off - tail_start:cd_off - tail_start + cd_size]
    else:
        _range(GFA_URL, cd_off, cd_off + cd_size - 1, tmp)
        cd = tmp.read_bytes()
    tmp.unlink()
    out, p = {}, 0
    while p < len(cd) and cd[p:p + 4] == b"PK\x01\x02":
        (_, _, _, _, meth, _, _, _, csz, usz, fnl, exl, cml, _, _, _, off) = struct.unpack("<IHHHHHHIIIHHHHHII",
                                                                                            cd[p:p + 46])
        out[cd[p + 46:p + 46 + fnl].decode()] = (meth, csz, usz, off)
        p += 46 + fnl + exl + cml
    return out


def gfa():
    d = RAW / "gfa"
    d.mkdir(parents=True, exist_ok=True)
    cdir = _central_dir()
    for y in GFA_YEARS:
        out = d / f"gfa_perimeters_{y}_box.gpkg"
        if out.exists():
            continue
        names = [f"GFA_v20260408_perimeters_{y}.{e}" for e in ("dbf", "prj", "shp", "shx")]
        a = min(cdir[n][3] for n in names)
        last = max(names, key=lambda n: cdir[n][3])
        b = cdir[last][3] + 30 + len(last) + 1024 + cdir[last][1]   # local header + extra slack + data
        b = min(b, GFA_SIZE - 1)
        blob = d / f"_y{y}.bin"
        guard(0.8)   # the year's range plus its unpacked shapefile
        log(f"gfa {y}: bytes {a}-{b} ({(b - a) / 1e6:.0f} MB)")
        _range(GFA_URL, a, b, blob)
        tmpd = d / f"_y{y}"
        tmpd.mkdir(exist_ok=True)
        with open(blob, "rb") as f:
            for n in names:
                meth, csz, usz, off = cdir[n]
                f.seek(off - a)
                h = f.read(30)
                assert h[:4] == b"PK\x03\x04", n
                fnl, exl = struct.unpack("<HH", h[26:30])
                f.seek(off - a + 30 + fnl + exl)
                dec = zlib.decompressobj(-15) if meth == 8 else None
                left, wrote = csz, 0
                with open(tmpd / n, "wb") as o:
                    while left:
                        chunk = f.read(min(left, 1 << 22))
                        left -= len(chunk)
                        o.write(dec.decompress(chunk) if dec else chunk)
                    if dec:
                        o.write(dec.flush())
                assert (tmpd / n).stat().st_size == usz, (n, (tmpd / n).stat().st_size, usz)
        blob.unlink()
        w, s, e, nn = BOX
        subprocess.run(["ogr2ogr", "-f", "GPKG", str(out) + ".part", str(tmpd / names[2]), "-spat", str(w), str(s),
                        str(e), str(nn), "-nln", f"perimeters_{y}", "-nlt", "PROMOTE_TO_MULTI"], check=True)
        os.replace(str(out) + ".part", out)
        for n in names:
            (tmpd / n).unlink()
        tmpd.rmdir()
        log(f"gfa {y}: clipped -> {out.name} {out.stat().st_size / 1e6:.1f} MB")
    (d / "SOURCE.json").write_text(json.dumps({
        "what": "Global Fire Atlas v20260408 (Andela et al. 2019, ESSD 11:529), fire perimeters with ignition point "
                "attributes (fire_ID, lat, lon, size km2, start_date ...), years 2012-2025",
        "doi": "10.5281/zenodo.17669692", "licence": "CC BY 4.0", "url": GFA_URL,
        "how": f"each year's shapefile members fetched as one byte range, unpacked, clipped to the box {BOX} with "
               "ogr2ogr -spat (features whose bounding box meets it), then the unpacked files deleted",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=1))


if __name__ == "__main__":
    job = sys.argv[1]
    log("start", job)
    globals()[job]()
    log("end", job)
