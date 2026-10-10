"""The third revision of 2026-10-10: reader lines the atlas reviews found inconsistent.

Each change below names the reader line it rewrites, the new wording, and the source and quote it
rests on. The quote is stored on the inventory entry (verification.revision_2026_10_10c), and the
line's `from` list gains that field, so check_reader.py traces every date and number in the new
wording to it. It sets values rather than appending, so a second run changes nothing. Run from
this folder:

    python3 revise_2026_10_10c.py [--log] && python3 check_reader.py
    python3 ../build.py --inventory inventory.json        (from openstudy/tools/satellites/)

--log writes revision_2026-10-10c.md, the list of what changed and why.
"""
import json
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
INV, RD, LOG = HERE / "inventory.json", HERE / "reader.json", HERE / "revision_2026-10-10c.md"
KEY = "revision_2026_10_10c"
FROM_KEY = f"verification.{KEY}"
READ = "2026-10-10"

JMA_OCT = ("https://www.data.jma.go.jp/mscweb/en/oper/report/2025/Oct_2025.pdf",
           "Himawari-8 took over observation operation (except for DCP data relay operation) from Himawari-9 "
           "as from 23:20 UTC on 11 October 2025 due to observation failure.")
JMA_NOV = ("https://www.data.jma.go.jp/mscweb/en/oper/report/2025/Nov_2025.pdf",
           "Himawari-9 took over observation operation (except for DCP data relay operation) from Himawari-8 "
           "as from 05:00 UTC on 26 November 2025.")
CC_BY = ("https://creativecommons.org/licenses/by/4.0/",
         "You are free to: Share - copy and redistribute the material in any medium or format for any purpose, "
         "even commercially. Adapt - remix, transform, and build upon the material for any purpose, even "
         "commercially. ... Attribution - You must give appropriate credit")

CHANGES = [
    # One date for Himawari-8's stand-in: the date JMA's own operations report gives, in UTC like every
    # launch date on the page (an earlier JMA notice announced the switch for 13:00 UTC on 12 October).
    dict(id="himawari-8", field="status_line",
         new="A standby spare, sending no data. It last stood in for Himawari-9 from 11 October 2025 until "
             "Himawari-9 took over again on 26 November 2025.",
         source=f"{JMA_OCT[0]} ; {JMA_NOV[0]}", quote=f"{JMA_OCT[1]} {JMA_NOV[1]}",
         why="one stand-in date on the page: the operations report's 11 October (UTC), which the instrument note already gives"),
    dict(id="himawari-9", field="status_line",
         new="Japan's main weather satellite. After imaging faults, Himawari-8 stood in between 11 October and "
             "26 November 2025; the faults have been fixed.",
         source=f"{JMA_OCT[0]} ; {JMA_NOV[0]}", quote=f"{JMA_OCT[1]} {JMA_NOV[1]}",
         why="the same stand-in date as Himawari-8's line"),
    # Elektro-L No.3: what it is doing now (drifting west, sending no data), then what Roscosmos said.
    dict(id="elektro-l-no-3", field="status_line",
         new="Sending no data, and drifting west from 76° E, where Elektro-L No.5 joined it in August 2026. "
             "Roscosmos said then that it could be moved to 14.5° W, where Elektro-L No.2 still works.",
         source="https://celestrak.org/NORAD/elements/gp.php?CATNR=44903&FORMAT=json ; "
                "https://rg.ru/2026/08/06/roskosmos-sputnik-elektro-l-5-vveli-v-ekspluataciiu.html",
         quote="CelesTrak element set of 2026-10-09T05:39:40 UTC: mean motion 0.99421171 revolutions a day, "
               "giving a westward drift of about 3.07 deg a day. Roscosmos via RG (6 August 2026): No.3 and No.5 "
               "both work at 76 E; No.3 may later be moved to 14.5 W, where No.2 still works.",
         why="the line said only that it may move; it is already drifting west"),
    # Elektro-L No.4: Roscosmos's count of four includes No.3, which the atlas lists as sending no data,
    # and No.5, which the inventory leaves out; a count the page cannot show is dropped.
    dict(id="elektro-l-no-4", field="status_line",
         new="Working normally.",
         source="https://rg.ru/2026/08/06/roskosmos-sputnik-elektro-l-5-vveli-v-ekspluataciiu.html",
         quote="Roscosmos via RG (6 August 2026): the four Elektro-L satellites No. 2, 3, 4 and 5 are working "
               "normally.",
         why="the count of four disagreed with what the atlas lists"),
    # GPM: the line quoted JAXA's heights beside the page's own, computed from the element set.
    dict(id="gpm-core-observatory", field="status_line",
         new="It raised its orbit in November 2023, because high solar activity was shortening its life.",
         source="https://gpm.nasa.gov/missions/GPM",
         quote="JAXA: raised 'from 407km to 442km'; NASA: 'from 400km to 435km', 7-8 November 2023, because of "
               "high solar activity.",
         why="two agencies' heights disagree by their own convention; the profile shows the computed height"),
] + [
    dict(id=k, field="access_line",
         new="Under a CC BY 4.0 licence: free for any use, as long as the source is credited.",
         source=CC_BY[0], quote=CC_BY[1], why="says what the licence allows in plain words")
    for k in ("amazonia-1", "cbers-4", "cbers-4a")
]


def main() -> int:
    inv = json.loads(INV.read_text(), object_pairs_hook=OrderedDict)
    rd = json.loads(RD.read_text(), object_pairs_hook=OrderedDict)
    byid = {e["id"]: e for e in inv["satellites"]}
    R = rd["entries"]
    log = []
    for c in CHANGES:
        e, r = byid[c["id"]], R[c["id"]]
        old = r.get(c["field"])
        r[c["field"]] = c["new"]
        frm = r.setdefault("from", OrderedDict())
        frm[c["field"]] = sorted(set((frm.get(c["field"]) or []) + [FROM_KEY]))
        recs = e.setdefault("verification", OrderedDict()).setdefault(KEY, [])
        rec = OrderedDict(date=READ, field=c["field"], source=c["source"], quote=c["quote"], finding=c["why"])
        recs[:] = [x for x in recs if x.get("field") != c["field"]] + [rec]
        log.append((c["id"], c["field"], old, c["new"], c["source"], c["why"]))
    for path, doc in ((INV, inv), (RD, rd)):
        text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
        if path.read_text() != text:
            path.write_text(text)
            print(f"  wrote {path.name}")
        else:
            print(f"  {path.name} unchanged")
    if "--log" in sys.argv[1:]:
        lines = ["# Revision 2026-10-10c: reader lines from the atlas reviews", "",
                 "Each line below was rewritten from its source; the quote is on the inventory entry "
                 f"(`verification.{KEY}`).", "", "| entry | line | was | now | why | source |", "|---|---|---|---|---|---|"]
        for i, f, o, n, s, w in log:
            lines.append(f"| {i} | {f} | {o} | {n} | {w} | {s} |")
        LOG.write_text("\n".join(lines) + "\n")
        print(f"  wrote {LOG.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
