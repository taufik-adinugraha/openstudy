"""A land/water mask at 2048 x 1024, so only water catches the sun's glint.

Writes public/learn/earth-land.png for the /learn/ globes. Needs Pillow, so run it on
the server, not the laptop:

    scp openstudy/tools/landmask.py openstudy:/tmp/ && ssh openstudy \
      'uv run --no-project --with pillow python /tmp/landmask.py'
    scp openstudy:work/learn/earth-land.png openstudy/public/learn/

Rasterised from Natural Earth 1:50m land polygons, equirectangular like the textures.
White is land.

The date line. Natural Earth already splits land at 180 degrees, so almost no ring
crosses it -- but a ring can still be WIDER than 180 degrees without crossing it:
Afro-Eurasia runs from Senegal at 17 W to Chukotka at 180. The first version took
"wider than 180" to mean "crosses", moved every western longitude 360 degrees east,
and the fill of that self-crossing shape inverted land and sea in bands across the
northern tropics. A ring crosses only where two CONSECUTIVE points jump by more than
180 degrees; only those are unwrapped. Antarctica is the one ring that still jumps,
along its edge at the pole, and it is drawn as it comes because it closes along the
bottom of the map.
"""
import json, os, urllib.request
from PIL import Image, ImageDraw, ImageFilter
W, H = 2048, 1024
url = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson"
g = json.loads(urllib.request.urlopen(url, timeout=120).read().decode())
im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
X = lambda lon: (lon + 180.0) / 360.0 * W
Y = lambda lat: (90.0 - lat) / 180.0 * H
n = unwrapped = polar = 0
for f in g["features"]:
    geo = f["geometry"]
    polys = [geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]
    for poly in polys:
        ring = poly[0]
        crosses = any(abs(b[0] - a[0]) > 180 for a, b in zip(ring, ring[1:]))
        draws = [ring]
        if crosses:
            un, off = [ring[0]], 0.0
            for a, b in zip(ring, ring[1:]):
                if b[0] - a[0] > 180: off -= 360
                elif a[0] - b[0] > 180: off += 360
                un.append([b[0] + off, b[1]])
            lons = [p[0] for p in un]
            if max(lons) - min(lons) >= 359: polar += 1          # wraps the pole: draw as is
            else:
                unwrapped += 1
                draws = [[[p[0] + sh, p[1]] for p in un] for sh in (-360.0, 0.0, 360.0)]
        for r in draws:
            d.polygon([(X(p[0]), Y(p[1])) for p in r], fill=255); n += 1
im = im.filter(ImageFilter.GaussianBlur(1.2))            # soft coasts, no stair-steps in the glint
out = os.path.expanduser("~/work/learn/earth-land.png")
im.save(out, optimize=True)
px = im.load()
def at(lat, lon): return px[int(X(lon)) % W, int(Y(lat))]
checks = {"Sahara 23N 10E": (23, 10, 255), "India 20N 78E": (20, 78, 255), "Pacific 15N 170W": (15, -170, 0),
          "Atlantic 25N 40W": (25, -40, 0), "Mongolia 45N 105E": (45, 105, 255), "N Pacific 45N 170W": (45, -170, 0),
          "Java 7.5S 110E": (-7.5, 110, 255), "Java Sea 5S 110E": (-5, 110, 0), "Antarctica 80S 0E": (-80, 0, 255),
          "Southern Ocean 60S 0E": (-60, 0, 0), "Chukotka 66N 175W": (66, -175, 255), "Brazil 10S 50W": (-10, -50, 255)}
bad = [k for k, (la, lo, want) in checks.items() if abs(at(la, lo) - want) > 60]
print("polygons drawn %d, unwrapped %d, polar %d, land %.1f%%, file %.0f KB" % (
    n, unwrapped, polar, 100 * sum(1 for v in im.tobytes() if v > 127) / (W * H), os.path.getsize(out) / 1024))
print("spot checks:", "all %d right" % len(checks) if not bad else "WRONG: " + ", ".join(bad))
