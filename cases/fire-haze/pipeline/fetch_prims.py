"""PRIMS, the peat-restoration database of the former peat agency (BRG/BRGM, now BPGMN): the layers whose data custodian
is that agency, saved as they were served, with the policy they were served under (data/raw/prims/, never in git).

    python3 pipeline/fetch_prims.py

Terms (prims.brgm.go.id/kebijakan-data, read 2026-10-18 and 2026-10-22; a copy is saved beside the data):
- use outside PRIMS is allowed with a link that names the data custodian ("wali data");
- modifying the data is strictly forbidden; commercial use is forbidden;
- PRIMS hands out no files: requests for BRGM data go to its Deputy III.
Layers whose custodian is another body (the ministry's peat units, moratorium map and concessions) are not taken from
here: their own rules apply, and the ministry gives vector files only to agencies and universities.

The owner's rule, 2026-10-22: the fire-haze study is not published before BPGMN has replied about this use.
"""
import csv
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "prims"
WFS = "https://prims.brgm.go.id/geoserver/wfs"
UA = "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"

# layer -> what it is (titles from the layer descriptions; custodian: Badan Restorasi Gambut, now BPGMN)
LAYERS = {
    "infrastruktur_pembasahan_3r": "rewetting works built and recorded in the field with the SISFO app: canal blocks, deep wells",
    "implementasi_restorasi_3r": "restoration carried out: rewetting, replanting, livelihoods",
    "rencana_sekat_kanal": "planned canal blocks",
    "rencana_sumur_bor": "planned deep wells",
    "rencana_kanal_timbun": "planned canal infill",
    "dpg_publik": "peat-care villages (Desa Mandiri Peduli Gambut), with their year of entry",
    "target_restorasi": "restoration target areas",
    "pir4_prio": "indicative restoration map, priority areas",
    "jaringan_kanal": "canals on peat, mapped to 2017 (BRG 2017 and Universitas Gadjah Mada 2016)",
}


# GeoServer's JSON writer stops partway through this layer ("JSON does not allow non-finite numbers"): it is taken as
# CSV, which carries every record (30,084 on 2026-10-22), geometry as WKT
AS_CSV = {"infrastruktur_pembasahan_3r"}


def curl(url: str, dest: Path) -> str:
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "900", "-A", UA, "-o", str(dest), "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    return r.stdout.strip() or r.stderr.strip()[:80]


def hits(layer: str) -> int | None:
    tmp = OUT / f".{layer}.hits.xml"
    code = curl(f"{WFS}?service=WFS&version=2.0.0&request=GetFeature&typeNames=prims:{layer}&resultType=hits", tmp)
    txt = tmp.read_text(errors="replace") if tmp.exists() else ""
    tmp.unlink(missing_ok=True)
    m = __import__("re").search(r'numberMatched="(\d+)"', txt)
    return int(m.group(1)) if code == "200" and m else None


def count(dest: Path) -> int | None:
    try:
        if dest.suffix == ".csv":
            with open(dest, newline="", encoding="utf-8") as f:
                return sum(1 for _ in csv.DictReader(f))
        return len(json.loads(dest.read_text())["features"])
    except (ValueError, KeyError, csv.Error, UnicodeDecodeError):
        return None


def main() -> None:
    """All layers, or only those named on the command line (merged into the existing manifest)."""
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    old = json.loads((OUT / "manifest.json").read_text()) if only and (OUT / "manifest.json").exists() else None
    manifest = {"source": "PRIMS, Pranata Informasi Restorasi Ekosistem Gambut dan Rehabilitasi Mangrove",
                "service": WFS, "custodian": "Badan Restorasi Gambut (dan Mangrove), now BPGMN",
                "terms": "https://prims.brgm.go.id/kebijakan-data (copy: kebijakan-data.txt)",
                "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "layers": {}}
    if old:
        manifest["layers"] = old["layers"]
    for layer, what in LAYERS.items():
        if only and layer not in only:
            continue
        n = hits(layer)
        fmt = "csv" if layer in AS_CSV else "application/json"
        dest = OUT / f"{layer}.{'csv' if layer in AS_CSV else 'geojson'}"
        url = (f"{WFS}?service=WFS&version=2.0.0&request=GetFeature&typeNames=prims:{layer}"
               f"&outputFormat={fmt}&srsName=EPSG:4326")
        code = curl(url, dest)
        got = count(dest) if code == "200" and dest.exists() else None
        ok = got is not None and n is not None and got == n
        sha = hashlib.sha256(dest.read_bytes()).hexdigest() if dest.exists() else None
        manifest["layers"][layer] = {"what": what, "url": url, "http": code, "features_served": got,
                                     "features_matched": n, "complete": ok, "bytes": dest.stat().st_size if dest.exists() else 0,
                                     "sha256": sha}
        print(f"{layer:30s} {got} of {n} features {'ok' if ok else 'INCOMPLETE'}  "
              f"{(dest.stat().st_size / 1e6 if dest.exists() else 0):.1f} MB")
        time.sleep(2)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
