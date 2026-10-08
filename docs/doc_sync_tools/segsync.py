"""Payloads that bring a proposal doc's text in line with its source while keeping the figure widgets in place.

    python3 segsync.py flood|fire        (run from a scratch folder holding the outline reads; writes ./<doc>/NN_*.json)

Used on 2026-10-08 for both ASTIF proposal docs (flood 7386872e, fire feef25b9). Save each page of a full
`read(..., payload={"projection":"outline"})` of the tab as <doc>_outline_1.xml, _2.xml (the "xml" string as returned).
Send the payloads in order with `update(ref=body node, engine="prose", payload=<file>)`; a "_listcont" file appends
items to the list the previous write made, so put that list's id (from the ack) in place of __LIST_ID__.
Then export the tab as markdown and run docdiff.py: 0 differences, every figure in place, references 1..N.

The doc's top-level blocks come from saved outline reads (<doc>_outline_*.xml). The title, byline and lead are kept;
the figure embeds are kept; every text block between two embeds is deleted and the new text for that stretch is
inserted just before the next embed (or at the end of the tab), in pieces under the write limit.
"""
import json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.getcwd()
DOCS = __import__("os").path.expanduser("~/Documents/MyWork/Demo/demo-lab/docs")
which = sys.argv[1]
LIMIT = 27000          # bytes of JSON per write, under the 32 KB cap


def blocks_of(paths):
    """Top-level blocks in order, ids resolved to full form (a short id takes the prefix of the last full id above it)."""
    out, prefix = [], None
    for p in paths:
        root = ET.fromstring(open(p, encoding="utf-8").read())
        top = set(id(c) for c in root)
        for el in root.iter():
            i = el.get("id") or el.get("from")
            if not i:
                continue
            if not i.startswith("."):
                prefix = i.split(".")[0]
            full = i if not i.startswith(".") else prefix + i
            if id(el) in top and el.tag != "gap":
                out.append({"tag": el.tag, "id": full, "h": el.get("h"), "caption": el.get("caption")})
    return out


def segments_flood():
    secs = json.load(open(os.path.join(DOCS, "flood-proposal", "sections_flood.json"), encoding="utf-8"))
    text = "\n\n".join(md.strip() for _, md in secs)
    parts = re.split(r"\n\n@@FIG(\d)@@\n\n", text)
    texts, figs = parts[0::2], parts[1::2]
    return texts, figs


def segments_fire():
    secs = json.load(open(os.path.join(DOCS, "karhutla-proposal", "sections_v4.json"), encoding="utf-8"))
    texts, figs, buf, placed = [], [], [], set()
    for name, md in secs:
        if name == "lead":
            continue
        for block in md.strip().split("\n\n"):
            buf.append(block)
            if re.match(r"^(#|\||- |\d+\. )", block):
                continue
            for k in re.findall(r"Figure (\d)", block):
                if k not in placed:
                    placed.add(k)
                    texts.append("\n\n".join(buf)); buf = []
                    figs.append(k)
    texts.append("\n\n".join(buf))
    return texts, figs


def pieces(md):
    """Split at block boundaries so each insert stays under LIMIT bytes. An ordered list too big for one write is
    split by items: its first part goes in as markdown, the rest are appended to that list (kind "listcont")."""
    out, cur = [], []
    size = lambda bl: len(json.dumps("\n\n".join(bl), ensure_ascii=False).encode("utf-8"))
    for block in md.split("\n\n"):
        if size([block]) > LIMIT - 400 and re.match(r"^\d+\. ", block):
            lines, part = block.split("\n"), []
            chunks = []
            for line in lines:
                if part and size(["\n".join(part + [line])]) > LIMIT - 1200:
                    chunks.append("\n".join(part)); part = []
                part.append(line)
            chunks.append("\n".join(part))
            if cur and size(cur + [chunks[0]]) > LIMIT - 400:
                out.append(("md", "\n\n".join(cur))); cur = []
            cur.append(chunks[0])
            out.append(("md", "\n\n".join(cur))); cur = []
            out.extend(("listcont", c) for c in chunks[1:])
            continue
        if cur and size(cur + [block]) > LIMIT - 400:
            out.append(("md", "\n\n".join(cur))); cur = []
        cur.append(block)
    if cur:
        out.append(("md", "\n\n".join(cur)))
    return out


cfg = {"flood": dict(outline=["flood_outline_1.xml", "flood_outline_2.xml"], seg=segments_flood),
       "fire": dict(outline=["fire_outline_1.xml", "fire_outline_2.xml"], seg=segments_fire)}[which]
paths = [os.path.join(HERE, p) for p in cfg["outline"] if os.path.exists(os.path.join(HERE, p))]
rev = int(re.search(r"rev='(\d+)'", open(paths[0], encoding="utf-8").read())[1])
blocks = blocks_of(paths)
keep, body = blocks[:3], blocks[3:]
embeds = [b for b in body if b["tag"] == "embed"]
texts, figs = cfg["seg"]()
doc_figs = [re.match(r"Figure (\d)", e["caption"])[1] for e in embeds]
assert doc_figs == figs, (doc_figs, figs)
assert len(texts) == len(embeds) + 1

# the doc's text blocks between embeds
groups, cur = [], []
for b in body:
    if b["tag"] == "embed":
        groups.append(cur); cur = []
    else:
        cur.append(b)
groups.append(cur)
assert len(groups) == len(texts)

out_dir = os.path.join(HERE, which)
os.makedirs(out_dir, exist_ok=True)
for f in os.listdir(out_dir):
    os.remove(os.path.join(out_dir, f))
n = 0
for k, (old, new) in enumerate(zip(groups, texts)):
    target = ({"kind": "blocks", "ids": [embeds[k]["id"]]}, "before") if k < len(embeds) else ({"kind": "root"}, "end")
    for j, (kind, piece) in enumerate(pieces(new)):
        ops = []
        if j == 0:
            ops.append({"op": "delete", "target": {"kind": "blocks", "ids": [b["id"] for b in old]}, "ifRev": rev})
        if kind == "md":
            ops.append({"op": "insert", "target": target[0], "side": target[1],
                        "source": {"as": "markdown", "from": {"kind": "inline", "content": piece}}})
        else:   # items appended to the list the previous write made; its id comes from that write's ack
            ops.append({"op": "insert", "target": {"kind": "blocks", "ids": ["__LIST_ID__"]}, "side": "end",
                        "source": {"as": "markdown", "from": {"kind": "inline", "content": piece}}})
        n += 1
        fn = os.path.join(out_dir, f"{n:02d}_seg{k}_{j}{'_listcont' if kind != 'md' else ''}.json")
        json.dump({"ops": ops}, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
        print(os.path.basename(fn), os.path.getsize(fn), "bytes;",
              f"deletes {len(old)} blocks," if j == 0 else "", "inserts", len(piece), "chars",
              "before", embeds[k]["caption"][:9] if k < len(embeds) else "end")
print(f"rev {rev}; kept {[b['id'] for b in keep]}; embeds {[e['id'] for e in embeds]}")
