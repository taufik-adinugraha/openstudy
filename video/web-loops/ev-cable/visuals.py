"""ev-cable: the grid's mix for the hundred cubes, read from the electric-car page's own record, so the loop shows exactly what
the page's text says. The record: cases/energy-transition/web/src/data/summary.json, d2 step "on_grid" (the energy ministry's
Handbook of Energy and Economic Statistics of Indonesia, on-grid generation: PLN's own plants and the power it buys). The
electric-car video's figures.json (grid_coal, grid_other, grid_clean) held the same values on 19 November 2026.
Runs at vk build: def build(video_dir, assets_dir, F, cfg) -> dict, merged into V.D."""
import json
from pathlib import Path


def build(video_dir, assets_dir, F, cfg):
    root = Path(video_dir).resolve().parents[2]                      # demo-lab/ (this folder is demo-lab/video/web-loops/ev-cable)
    rec = root / "cases" / "energy-transition" / "web" / "src" / "data" / "summary.json"
    steps = json.loads(rec.read_text())["d2"]["steps"]
    st = next(s for s in steps if s["id"] == "on_grid")
    coal, clean = float(st["coal_share"]), float(st["renewable_share"])
    assert 0 < coal < 1 and 0 < clean < 1 and coal + clean < 1, f"the on-grid shares in {rec} are out of range: {coal}, {clean}"
    return {"grid": {"year": st["year"], "coal": coal, "clean": clean, "other": 1 - coal - clean,
                     "record": str(rec.relative_to(root)) + " (d2, on_grid)"}}
