"""Open oil-palm maps (Descals et al.), CC BY 4.0, saved as published with their checksums verified (data/raw/oilpalm/).

    python3 pipeline/fetch_oilpalm.py

- 2019 map, industrial and smallholder oil palm at 10 m: Descals et al. 2021, ESSD 13:1211, doi:10.5281/zenodo.4473715.
- Extent 2016-2021 and planting year 1990-2021: Descals et al. 2024, ESSD 16:5111, doi:10.5281/zenodo.13379129 (v1.2).
These show what the land looks like (large-plantation or small-farm pattern), not who holds it; the page says so.
Zenodo answers 403 to a browser User-Agent, so curl's own is used.
"""
import hashlib
import json
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "oilpalm"
RECORDS = {"4473715": "Descals et al. 2021, 2019 industrial and smallholder oil palm",
           "13379129": "Descals et al. 2024, oil-palm extent 2016-2021 and planting year"}
SKIP = ("Validation_points", "Grid_OilPalm")          # accuracy-assessment points, not needed for the maps


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for rec, what in RECORDS.items():
        meta = json.loads(subprocess.run(["curl", "-sS", "--max-time", "60", f"https://zenodo.org/api/records/{rec}"],
                                         capture_output=True, text=True, check=True).stdout)
        d = OUT / rec
        d.mkdir(exist_ok=True)
        for f in meta["files"]:
            if f["key"].startswith(SKIP):
                continue
            dest = d / f["key"]
            algo, want = f["checksum"].split(":", 1)
            if not (dest.exists() and hashlib.new(algo, dest.read_bytes()).hexdigest() == want):
                for _ in range(6):                     # Zenodo sometimes closes long transfers: resume where it stopped
                    r = subprocess.run(["curl", "-sS", "-L", "-C", "-", "--max-time", "1800", "-o", str(dest),
                                        f["links"]["self"]])
                    if r.returncode == 0:
                        break
            ok = hashlib.new(algo, dest.read_bytes()).hexdigest() == want
            manifest[f"{rec}/{f['key']}"] = {"what": what, "licence": (meta["metadata"].get("license") or {}).get("id"),
                                             "doi": meta.get("doi"), "bytes": dest.stat().st_size, "checksum": f["checksum"],
                                             "verified": ok}
            print(f"{rec}/{f['key']}: {dest.stat().st_size / 1e6:.1f} MB, checksum {'ok' if ok else 'MISMATCH'}")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
