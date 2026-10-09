"""The owner's call on the inclusion rule (2026-10-10): TRITON leaves the published lists.

The rule (README, "Which satellites are listed") counts a satellite when anyone can get at least part of its data
free. TACC's terms for TRITON require registration and say "TASA reserves the right to approve or reject user"
requests, so its data are not free to anyone: it moves to the exclusions with that reason, and the counts are
recomputed as revise_2026_10_10.py does. A second run changes nothing.

    python3 openstudy/tools/satellites/source/revise_2026_10_10_owner.py
"""

from __future__ import annotations

import json
from collections import Counter, OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
INV, RD = HERE / "inventory.json", HERE / "reader.json"
SOURCE = "https://tacc.cwa.gov.tw/v2/en/triton_download.html"
REASON = ("Its data are not free to anyone: TACC's terms require registration and say \"TASA reserves the right to "
          "approve or reject user\" requests (" + SOURCE + ", read 2026-10-10). Out under the inclusion rule.")


def main() -> None:
    inv = json.loads(INV.read_text(), object_pairs_hook=OrderedDict)
    S = inv["satellites"]
    hit = [e for e in S if e["id"] == "triton"]
    if not hit:
        print("  TRITON already excluded; nothing to do")
        return
    e = hit[0]
    inv["satellites"] = [x for x in S if x["id"] != "triton"]
    inv["excluded"].append(OrderedDict(name=e["name"], norad=e["norad"], reason=REASON))
    S = inv["satellites"]
    inv["counts"] = OrderedDict((k, sum(x["list"] == k for x in S)) for k in ("operating", "retired", "upcoming"))
    inv["by_family"] = OrderedDict((k, dict(Counter(x["family"] for x in S if x["list"] == k)))
                                   for k in ("operating", "retired", "upcoming"))
    inv["by_access"] = OrderedDict((k, dict(Counter(x["access"] for x in S if x["list"] == k)))
                                   for k in ("operating", "retired", "upcoming"))
    INV.write_text(json.dumps(inv, indent=1, ensure_ascii=False) + "\n")
    rd = json.loads(RD.read_text(), object_pairs_hook=OrderedDict)
    ents = rd["entries"]
    if isinstance(ents, dict):
        ents.pop("triton", None)
    else:
        rd["entries"] = [x for x in ents if x.get("id") != "triton"]
    RD.write_text(json.dumps(rd, indent=1, ensure_ascii=False) + "\n")
    print(f"  TRITON moved to the exclusions; counts {dict(inv['counts'])}")


if __name__ == "__main__":
    main()
