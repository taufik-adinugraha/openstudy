"""Run after `vk build`, before stills, audit or render: corrections to this video's generated copy of the kit's 3D models
(film/studio3d.js). The kit's house lays its roof on its side, and its sun casts a black oval on the floor. The right place for
both is the kit itself (its next release); `vk render` renders film/ as it stands, so the copy keeps these until a rebuild."""
from pathlib import Path

f = Path(__file__).resolve().parent / "film" / "studio3d.js"
s = f.read_text()
FIXES = [
    ("roof.rotateX(Math.PI / 6 * 0);", "roof.rotateX(-Math.PI / 2);"),
    ("-0.72 + i * 0.72, 1.88, 0.42, 0.55, 0, 0", "-0.72 + i * 0.72, 1.79, 0.53, 0.74, 0, 0"),
    ("emissive: 0xffb02e, emissiveIntensity: 2.4 }), 0, 0, 0);\n      const rays", "emissive: 0xffb02e, emissiveIntensity: 2.4 }), 0, 0, 0).castShadow = false;\n      const rays"),
]
for old, new in FIXES:
    if s.count(new) == 1:
        continue
    assert s.count(old) == 1, "the kit's model changed: " + old
    s = s.replace(old, new)
f.write_text(s)
print("  post_build: kit models corrected in film/studio3d.js")
