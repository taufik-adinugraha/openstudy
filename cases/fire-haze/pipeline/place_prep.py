"""Small preparation steps for the place track (outputs in data/place_work/):

    python3 -I pipeline/place_prep.py osm       OpenStreetMap roads from the Geofabrik extracts -> osm_roads.gpkg
    python3 -I pipeline/place_prep.py mcd12q1   MODIS land cover 2015 (IGBP, LC_Type1) -> mcd12q1_2015_lc1.vrt

Road classes kept (fixed before any check was computed): highway = motorway, trunk, primary, secondary, tertiary
(and their _link roads), unclassified, residential, living_street, service, track, road. Footpaths, cycleways,
bridleways, steps, pedestrian ways, and proposed or abandoned roads are left out: they are not roads a vehicle uses.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402

ROAD_CLASSES = ("motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary",
                "secondary_link", "tertiary", "tertiary_link", "unclassified", "residential", "living_street",
                "service", "track", "road")


def osm() -> None:
    out = pc.WORK / "osm_roads.gpkg"
    tmp = pc.WORK / "tmp_osm"
    tmp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CPL_TMPDIR=str(tmp), OSM_MAX_TMPFILE_SIZE="300")
    sql = "SELECT highway FROM lines WHERE highway IN (" + ",".join(f"'{c}'" for c in ROAD_CLASSES) + ")"
    for p in (out, pc.WORK / "osm_roads_info.txt"):
        if p.exists():
            p.unlink()
    for i, r in enumerate(("sumatra", "kalimantan")):
        pbf = pc.RAW / "osm" / f"{r}-latest.osm.pbf"
        # -sql, not -select: ogr2ogr refuses -select together with -append
        cmd = ["ogr2ogr", "-f", "GPKG", str(out), str(pbf), "-sql", sql, "-nln", "roads", "-nlt", "LINESTRING",
               "-lco", "SPATIAL_INDEX=YES", "-gt", "65536"]
        if i:
            cmd.insert(1, "-append")
        pc.log(" ".join(cmd[:6]), "...")
        subprocess.run(cmd, check=True, env=env)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    info = subprocess.run(["ogrinfo", "-so", "-al", str(out)], capture_output=True, text=True).stdout
    (pc.WORK / "osm_roads_info.txt").write_text(info)   # the signal place_chain.sh waits for
    pc.log(info[:600])


def mcd12q1() -> None:
    d = pc.WORK / "mcd12q1"
    d.mkdir(parents=True, exist_ok=True)
    tifs = []
    for h in sorted((pc.RAW / "mcd12q1").glob("MCD12Q1.A2015001.*.hdf")):
        t = d / (h.stem + "_LC_Type1.tif")
        sub = f'HDF4_EOS:EOS_GRID:"{h}":MCD12Q1:LC_Type1'
        subprocess.run(["gdal_translate", "-q", "-of", "GTiff", "-co", "COMPRESS=DEFLATE", sub, str(t)], check=True)
        tifs.append(str(t))
    vrt = pc.WORK / "mcd12q1_2015_lc1.vrt"
    subprocess.run(["gdalbuildvrt", "-q", str(vrt)] + tifs, check=True)
    (pc.WORK / "mcd12q1_info.json").write_text(json.dumps({"tiles": [Path(t).name for t in tifs]}, indent=1))
    pc.log("mcd12q1:", len(tifs), "tiles ->", vrt)


def gaveau() -> None:
    """The 2019 Sentinel-2 burned-area polygons (Gaveau et al. 2021) as a GeoPackage with a spatial index, clipped to
    the case box and flattened to 2D, so tiles can read them by bounding box. A regenerable intermediate: delete it
    after place_tiles.py has run."""
    z = pc.SHARED / "s2_burned_area" / "zenodo_4551243" / "2019_burnedarea_indonesia.zip"
    out = pc.WORK / "gaveau2019.gpkg"
    w, s, e, n = pc.AOI
    subprocess.run(["ogr2ogr", "-f", "GPKG", str(out), f"/vsizip/{z}/2019_burnarea_indonesia.shp",
                    "-spat", str(w), str(s), str(e), str(n), "-nlt", "PROMOTE_TO_MULTI", "-dim", "XY",
                    "-nln", "burned", "-lco", "SPATIAL_INDEX=YES", "-gt", "65536"], check=True)
    pc.log(subprocess.run(["ogrinfo", "-so", str(out), "burned"], capture_output=True, text=True).stdout[:400])


if __name__ == "__main__":
    globals()[sys.argv[1]]()
