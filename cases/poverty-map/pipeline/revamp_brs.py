"""Read BPS's "Profil Kemiskinan" BRS PDFs (March 2011 - March 2026) into printed values, for Q4-5, M2-1, M2-2 and M6-3.

    python3 -I pipeline/revamp_brs.py          # every BRS in raw/brs -> inputs/brs_values/values.csv + layouts.json

Every value is kept as BPS printed it (a string, so the printed decimals survive). The layout of each table (which
column is which round and area) is read from the table's own printed headings (area words and round labels such as
"Sep'14 Mar'15"), never from the values, and written to layouts.json beside the values so it can be checked by eye.

Rows read:
- national, by area (urban, rural, total): number poor (million) and P0; the food, non-food and total lines; P1, P2;
  the poor-household line (per-person line, household size, household line)
- province, by area: number poor (thousand), P0, the per-person line (as each BRS prints them, with its round labels)
- commodity shares of the line (Table 4 in recent BRS): every printed row, urban and rural, the BRS's own round
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

RAWBRS = rc.RAW / "brs"
TEXT = rc.INPUTS / "brs_text"
OUT = rc.INPUTS / "brs_values"
MONTHS = {"maret": 3, "mar": 3, "september": 9, "sep": 9, "sept": 9}

PROVINCES = {
    "11": ["aceh", "nanggroe aceh darussalam"], "12": ["sumatera utara"], "13": ["sumatera barat"], "14": ["riau"],
    "15": ["jambi"], "16": ["sumatera selatan"], "17": ["bengkulu"], "18": ["lampung"],
    "19": ["kepulauan bangka belitung", "kep bangka belitung", "bangka belitung"],
    "21": ["kepulauan riau", "kep riau"], "31": ["dki jakarta", "jakarta"], "32": ["jawa barat"],
    "33": ["jawa tengah"], "34": ["di yogyakarta", "d i yogyakarta", "daerah istimewa yogyakarta", "yogyakarta"],
    "35": ["jawa timur"], "36": ["banten"], "51": ["bali"], "52": ["nusa tenggara barat"],
    "53": ["nusa tenggara timur"], "61": ["kalimantan barat"], "62": ["kalimantan tengah"],
    "63": ["kalimantan selatan"], "64": ["kalimantan timur"], "65": ["kalimantan utara"],
    "71": ["sulawesi utara"], "72": ["sulawesi tengah"], "73": ["sulawesi selatan"], "74": ["sulawesi tenggara"],
    "75": ["gorontalo"], "76": ["sulawesi barat"], "81": ["maluku"], "82": ["maluku utara"],
    "91": ["papua barat"], "92": ["papua barat daya"], "94": ["papua"], "95": ["papua selatan"],
    "96": ["papua tengah"], "97": ["papua pegunungan"], "99": ["indonesia"],
}
ABBREV = {"12": ["sumut"], "13": ["sumbar"], "16": ["sumsel"], "19": ["kep babel", "babel"], "21": ["kepri"],
          "34": ["diy"], "52": ["ntb"], "53": ["ntt"], "61": ["kalbar"], "62": ["kalteng"], "63": ["kalsel"],
          "64": ["kaltim"], "65": ["kaltara"], "71": ["sulut"], "72": ["sulteng"], "73": ["sulsel"],
          "74": ["sultra"], "76": ["sulbar"], "82": ["malut"], "91": ["pabar"]}
for _c, _ns in ABBREV.items():
    PROVINCES[_c] = PROVINCES[_c] + _ns
_NAME_TO_CODE = sorted(((n, c) for c, ns in PROVINCES.items() for n in ns), key=lambda t: -len(t[0]))
NUM = (r"\d{1,3}(?:,\d{3})+,\d{2}(?!\d)|(?:\d{1,3}(?:(?:\s|\.\s?)\d{3})+|\d+)(?:,\d+|\.\d{1,2}(?!\d))?|–"
       r"|-(?=\s|$)")


def norm_name(s: str) -> str:
    s = s.lower().replace(".", " ").replace("propinsi", "").replace("provinsi", "")
    return " ".join(re.sub(r"[^a-z ]", " ", s).split())


def province_code(name: str) -> str | None:
    n = norm_name(name)
    for k, c in _NAME_TO_CODE:
        if n == k:
            return c
    return None


def text_of(pdf: Path) -> str:
    TEXT.mkdir(parents=True, exist_ok=True)
    out = TEXT / (pdf.stem + ".txt")
    if not out.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(out)], check=True, capture_output=True)
    return out.read_text(errors="replace")


def split_numbers(s: str) -> list[str]:
    """Printed numbers on a line, left to right. Columns are split on runs of 2+ spaces first, so a single space
    inside a chunk is a thousands separator ('1 463,67'); BPS's stray '1. 684,90' is read as '1.684,90'."""
    out = []
    for chunk in re.split(r"\s{2,}", s.strip()):
        chunk = chunk.strip()
        if not chunk:
            continue
        for m in re.finditer(NUM, chunk):
            tok = m.group(0)
            out.append(re.sub(r"\.\s(?=\d{3})", ".", tok))
    return out


def canon(tok: str) -> str:
    """Printed number to a canonical printed string: thousands separators dropped, decimal comma kept. A decimal
    printed with a point by mistake ('7.73', '10 144.37') is read as a decimal comma; dot_typo() flags it."""
    if tok in ("–", "-"):
        return "–"
    t = tok.replace(" ", "")
    if comma_typo(tok):
        head, tail = t.rsplit(",", 1)
        return head.replace(",", "") + "," + tail
    if dot_typo(tok):
        head, tail = t.rsplit(".", 1)
        return head.replace(".", "") + "," + tail
    return t.replace(".", "")


def comma_typo(tok: str) -> bool:
    return tok.count(",") >= 2


def dot_typo(tok: str) -> bool:
    return bool(re.search(r"\.\d{1,2}$", tok.replace(" ", ""))) and "," not in tok


ROUND_LABEL = re.compile(r"(?i)\b(maret|september)\s+(\d{4})\b")
SHORT_LABEL = re.compile(r"(?i)\b(mar|sep|sept)\s*[’'`]\s*(\d{2})\b")


def labels_on(line: str) -> list[tuple[int, int]]:
    out = [(int(y), MONTHS[m.lower()]) for m, y in ROUND_LABEL.findall(line)]
    out += [(2000 + int(y), MONTHS[m.lower()]) for m, y in SHORT_LABEL.findall(line)]
    return out


def own_round(text: str, fallback: tuple[int, int]) -> tuple[int, int]:
    m = re.search(r"(?i)profil\s+kemiskinan\s+di\s+indonesia\s+(maret|september)\s+(\d{4})", text)
    if m:
        return int(m.group(2)), MONTHS[m.group(1).lower()]
    return fallback


# ── national tables ──────────────────────────────────────────────────────────────────────────────────────────────
AREA_WORDS = [("urban", r"^(perkotaan|kota)$"), ("rural", r"^(perdesaan|desa)$"),
              ("total", r"^(kota\s*\+\s*desa|perkotaan\s*\+\s*perdesaan|total|jumlah|indonesia)$")]


def area_header(line: str) -> str | None:
    s = " ".join(line.strip().split()).lower()
    for a, pat in AREA_WORDS:
        if re.match(pat, s):
            return a
    return None


def is_int_tok(t: str) -> bool:
    return "," not in canon(t) and t not in ("–", "-")


def is_dec_tok(t: str) -> bool:
    return "," in canon(t)


def national(text: str, rnd: tuple[int, int]) -> list[dict]:
    """Rows labelled with a round ('Maret 2026 ...', footnote marks allowed), assigned by the area or index heading
    above them and by the shape of their numbers: 2 decimals = (number poor, P0); 3 integers of 5+ digits = (food,
    non-food, total line); 3 decimals under a P1/P2 heading = (urban, rural, total); integer, decimal, integer =
    the poor-household line (per-person line, household size, household line)."""
    out = []
    area, index = None, None
    for i, line in enumerate(text.split("\n")):
        a = area_header(line)
        if a:
            area = a
            continue
        low = line.lower()
        if "indeks kedalaman" in low and "(p1)" in low and not ROUND_LABEL.search(line):
            index, area = "P1", None
            continue
        if "indeks keparahan" in low and "(p2)" in low and not ROUND_LABEL.search(line):
            index, area = "P2", None
            continue
        m = re.match(r"^\s*(maret|september)\s+(\d{4})(?:\s*\*+\)?)?\s+(.*)$", line, re.I)
        if not m:
            if re.match(r"^\s*(tabel|\d+\.\s|sumber)", low) and "indeks" not in low:
                index = None
            continue
        r = (int(m.group(2)), MONTHS[m.group(1).lower()])
        if not re.fullmatch(r"[\d\s.,–\-]+", m.group(3).strip() or "x"):
            continue                                             # prose that starts with a round, not a row
        nums = split_numbers(m.group(3))
        if r != rnd:
            continue
        kind = None
        if len(nums) == 2 and all(is_dec_tok(t) for t in nums) and area:
            kind = [("count_million", area), ("p0", area)]
        elif len(nums) == 3 and all(is_int_tok(t) and len(canon(t)) >= 5 for t in nums) and area:
            kind = [("line_food", area), ("line_nonfood", area), ("line", area)]
        elif len(nums) == 3 and all(is_dec_tok(t) for t in nums) and index:
            kind = [(index, "urban"), (index, "rural"), (index, "total")]
        elif len(nums) == 3 and is_int_tok(nums[0]) and is_dec_tok(nums[1]) and is_int_tok(nums[2]):
            kind = [("hh_line_per_person", "total"), ("hh_size", "total"), ("hh_line", "total")]
        if not kind:
            continue
        for (k, ar), tok in zip(kind, nums):
            out.append({"level": "national", "prov": "99", "var": k, "area": ar, "round": f"{r[0]}-{r[1]:02d}",
                        "printed": canon(tok), "printed_raw": tok, "dot_typo": dot_typo(tok),
                        "comma_typo": comma_typo(tok), "line_no": i + 1})
    return out


# ── province tables ──────────────────────────────────────────────────────────────────────────────────────────────
def province_kind(line: str) -> str | None:
    low = line.lower()
    if "garis kemiskinan" in low and ("rumah tangga" in low or "per rt" in low):
        return "hh_line"
    if "garis kemiskinan" in low:
        return "line"
    if "jumlah" in low and "persentase" in low:
        return "count+p0"
    if "jumlah penduduk miskin" in low:
        return "count"
    if "persentase penduduk miskin" in low:
        return "p0"
    return None


def province_rows(text: str, rnd: tuple[int, int]) -> tuple[list[dict], list[dict]]:
    out, layouts = [], []
    kind, order = None, None
    lines = text.split("\n")
    for i, line in enumerate(lines):
        k = province_kind(line)
        stripped = re.sub(SHORT_LABEL, "", re.sub(ROUND_LABEL, "", line))
        if k and not re.search(r"\d,\d", stripped) and not re.search(r"\d{3}[ .]\d{3}", stripped):
            kind = k                                             # a heading, not a data row
        labs = labels_on(line)
        if len(labs) >= 2 and not split_numbers(re.sub(SHORT_LABEL, "", re.sub(ROUND_LABEL, "", line))):
            order = labs
        m = re.match(r"^\s*(?:(?P<code>\d{2})\s+|\(?\d{1,2}\)?\.\s*)?(?P<name>[A-Za-z][A-Za-z ,.]+?)\s{2,}"
                     r"(?P<rest>.*)$", line)
        w = re.match(r"^\s*\d{1,2}\.\s{2,}(?P<rest>[\d–].*)$", line)
        if not m and w and 0 < i < len(lines) - 1:              # a name wrapped above and below its numbers
            above, below = lines[i - 1].strip(), lines[i + 1].strip()
            if re.fullmatch(r"[A-Za-z .,]+", above or "-") and re.fullmatch(r"[A-Za-z .,]+", below or "-"):
                m = re.match(r"^(?P<code>)(?P<name>.+)\|(?P<rest>.*)$", f"{above} {below}|{w.group('rest')}")
        if not m:
            continue
        by_name = province_code(m.group("name"))
        code = m.group("code") if m.group("code") in PROVINCES else by_name
        if not code:
            continue
        if m.group("code") and by_name and by_name != m.group("code"):
            continue                                             # a printed code that contradicts the name
        nums = split_numbers(m.group("rest"))
        if code == "31" and nums.count("–") in (1, 2) and len(nums) in (5, 10):
            nums = [x for t in nums for x in ((t, t) if t == "–" else (t,))]   # one dash for a rural pair
        if code == "31" and kind == "count+p0" and len(nums) == 8:   # Jakarta has no rural area: blank cells
            nums = nums[:2] + ["–", "–"] + nums[2:6] + ["–", "–"] + nums[6:]
        elif code == "31" and kind in ("count", "p0", "line") and len(nums) == 4:
            nums = nums[:2] + ["–", "–"] + nums[2:]
        if not order or not kind:
            continue
        per = len(order)                                         # round labels across the header
        rounds = order
        if kind == "count+p0" and len(nums) == 12 and per == 12:
            seq = [("count_thousand", a) for a in ("urban", "rural", "total") for _ in range(2)] + \
                  [("p0", a) for a in ("urban", "rural", "total") for _ in range(2)]
        elif kind in ("count", "p0", "line") and len(nums) == 6 and per == 6:
            v = {"count": "count_thousand", "p0": "p0", "line": "line"}[kind]
            seq = [(v, a) for a in ("urban", "rural", "total") for _ in range(2)]
        else:
            continue
        for (var, area), tok, r in zip(seq, nums, rounds):
            if r != rnd:
                continue
            out.append({"level": "province", "prov": code, "var": var, "area": area,
                        "round": f"{r[0]}-{r[1]:02d}", "printed": canon(tok), "printed_raw": tok,
                        "dot_typo": dot_typo(tok), "comma_typo": comma_typo(tok), "line_no": i + 1})
        layouts.append({"line_no": i + 1, "province": m.group("name").strip(), "kind": kind,
                        "header_rounds": [f"{a}-{b:02d}" for a, b in rounds], "n_numbers": len(nums)})
    return out, layouts


# ── commodity shares (Table 4 in recent BRS) ─────────────────────────────────────────────────────────────────────
def shares(text: str, rnd: tuple[int, int]) -> list[dict]:
    """Rows of the commodity-share table: a commodity name then its share, urban list on the left and rural on the
    right ('Beras  20,52  Beras  24,60'), or one name with two shares in older BRS ('Beras  25,44  32,81')."""
    out = []
    lines = text.split("\n")
    start = None
    for i, line in enumerate(lines):
        if re.search(r"(?i)(sumbangan|peranan).{0,60}(garis kemiskinan|gk)", line) and "tabel" in line.lower():
            start = i
            break
        if re.match(r"^\s*Komoditi\s+Kota\s+Desa\s*$", line.strip()) or re.match(r"(?i)^\s*jenis komoditi", line):
            start = i
            break
    if start is None:
        for i, line in enumerate(lines):
            if re.match(r"^\s*Beras\s+\d", line):
                start = max(0, i - 6)
                break
    if start is None:
        return out
    for j in range(start, min(len(lines), start + 60)):
        line = lines[j]
        if re.match(r"(?i)^\s*sumber", line) and j > start + 3:
            break
        two = re.match(r"^\s*([A-Za-z][^\d]*?)\s{2,}(\d+,\d+)\s{2,}([A-Za-z][^\d]*?)\s{2,}(\d+,\d+)\s*$", line)
        one = re.match(r"^\s*([A-Za-z][^\d]*?)\s{2,}(\d+,\d+)\s{2,}(\d+,\d+)\s*$", line)
        if two:
            out.append({"area": "urban", "item": " ".join(two.group(1).split()), "printed": two.group(2),
                        "line_no": j + 1})
            out.append({"area": "rural", "item": " ".join(two.group(3).split()), "printed": two.group(4),
                        "line_no": j + 1})
        elif one:
            out.append({"area": "urban", "item": " ".join(one.group(1).split()), "printed": one.group(2),
                        "line_no": j + 1})
            out.append({"area": "rural", "item": " ".join(one.group(1).split()), "printed": one.group(3),
                        "line_no": j + 1})
    for r in out:
        r["round"] = f"{rnd[0]}-{rnd[1]:02d}"
    return out


def province_hh(text: str, rnd: tuple[int, int]) -> list[dict]:
    """Table 10 of recent BRS: per-person line, poor-household size, household line, by province (two rounds)."""
    out = []
    lines = text.split("\n")
    on = False
    for i, line in enumerate(lines):
        if re.search(r"(?i)tabel\s+10\b.*rumah\s+tangga", line):
            on = True
            continue
        if on and re.match(r"(?i)^\s*sumber", line):
            break
        if not on:
            continue
        m = re.match(r"^\s*(?:\d+\.\s+)?([A-Za-z][A-Za-z .]+?)\s{2,}(.*)$", line)
        if not m or not province_code(m.group(1)):
            continue
        nums = split_numbers(m.group(2))
        if len(nums) == 6:
            for k, tok in zip(("line", "hh_size", "hh_line"), nums[3:]):
                out.append({"level": "province", "prov": province_code(m.group(1)), "var": k, "area": "total",
                            "round": f"{rnd[0]}-{rnd[1]:02d}", "printed": canon(tok), "line_no": i + 1,
                            "table": "household line"})
    return out


MANUAL = [
    # March 2020, Table 6: the P2 total for March 2020 is printed one line above its row ("0,38" on text line 313,
    # "Maret 2020  0,25  0,55" on line 314); the text says P2 rose "dari 0,36 menjadi 0,38".
    {"brs_id": "828", "level": "national", "prov": "99", "var": "P2", "area": "urban", "round": "2020-03",
     "printed": "0,25", "line_no": 314, "table": "hand read: layout break"},
    {"brs_id": "828", "level": "national", "prov": "99", "var": "P2", "area": "rural", "round": "2020-03",
     "printed": "0,55", "line_no": 314, "table": "hand read: layout break"},
    {"brs_id": "828", "level": "national", "prov": "99", "var": "P2", "area": "total", "round": "2020-03",
     "printed": "0,38", "line_no": 313, "table": "hand read: layout break"},
]


RESEARCH_BRS = rc.RESEARCH / "measurement" / "sources" / "brs"
EARLIER = RAWBRS / "earlier"


def parsed_values(text: str, rnd: tuple[int, int]) -> dict:
    """Every value this module reads for a BRS's own round, keyed for comparison between two copies."""
    vals = {}
    for r in national(text, rnd):
        vals[f"national/{r['var']}/{r['area']}"] = r["printed"]
    rows, _ = province_rows(text, rnd)
    for r in rows:
        vals[f"province {r['prov']}/{r['var']}/{r['area']}"] = r["printed"]
    for r in province_hh(text, rnd):
        vals[f"province {r['prov']}/household table {r['var']}"] = r["printed"]
    for r in shares(text, rnd):
        vals[f"share/{r['area']}/{r['item']}"] = r["printed"]
    return vals


def earlier_copies() -> dict:
    """Amendment 1, item 6: where the research's 29 October 2026 copy of a BRS differs from the copy BPS serves now,
    both are kept with their SHA-256 (the earlier one under raw/brs/earlier/), and the printed values that differ
    are listed. The page shows the re-issued figures and notes the change."""
    meta = {str(x["brs_id"]): x for x in json.loads((RAWBRS / "rounds.json").read_text())["releases"]}
    out = {}
    for old in sorted(RESEARCH_BRS.glob("brs_*.pdf")):
        bid = old.stem.split("_")[1]
        new = RAWBRS / old.name
        if not new.exists() or bid not in meta:
            continue
        if rc.sha256_file(old) == rc.sha256_file(new):
            out[bid] = {"round": meta[bid]["round"], "identical": True, "sha256": rc.sha256_file(new)}
            continue
        EARLIER.mkdir(parents=True, exist_ok=True)
        keep = EARLIER / f"brs_{bid}_copy-2026-10-29.pdf"
        if not keep.exists():
            keep.write_bytes(old.read_bytes())
            import datetime as _dt
            t = _dt.datetime.fromtimestamp(old.stat().st_mtime, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            rc.add_to_manifest(EARLIER, keep.name, f"BPS WebAPI press-release record {bid} (opaque download link "
                               "not kept)", t, what="the research's copy, saved 29 October 2026 (file time); BPS "
                               "now serves a re-issued copy under the same record and update date",
                               research_copy=rc.rel(old))
        y, mo = map(int, meta[bid]["round"].split("-"))
        a = parsed_values(subprocess.run(["pdftotext", "-layout", str(keep), "-"], capture_output=True,
                                         text=True).stdout, (y, mo))
        b = parsed_values(text_of(new), (y, mo))
        diff = {k: {"earlier": a.get(k), "reissued": b.get(k)} for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}
        out[bid] = {"round": meta[bid]["round"], "identical": False, "earlier_sha256": rc.sha256_file(keep),
                    "reissued_sha256": rc.sha256_file(new), "values_compared": len(set(a) | set(b)),
                    "values_that_differ": diff}
    rc.write_json(OUT / "reissued.json", {"made_utc": rc.utc_now(), "rule": rc.AMENDMENT_1 + ", item 6", "brs": out})
    rc.log(f"  BRS copies compared: {sum(1 for v in out.values() if not v['identical'])} re-issued")
    return out


def main() -> None:
    meta = json.loads((RAWBRS / "rounds.json").read_text())["releases"]
    rows, layouts, shares_rows, summary = [], {}, [], {}
    seen_sha = {}
    for x in sorted(meta, key=lambda r: (r["round"], int(r["brs_id"]))):
        pdf = RAWBRS / f"brs_{x['brs_id']}.pdf"
        if not pdf.exists():
            continue
        sha = rc.sha256_file(pdf)
        if sha in seen_sha:                                   # the same PDF under two release records
            summary[x["brs_id"]] = {"round": x["round"], "duplicate_of": seen_sha[sha]}
            continue
        seen_sha[sha] = x["brs_id"]
        y, mo = map(int, x["round"].split("-"))
        t = text_of(pdf)
        rnd = own_round(t, (y, mo))
        nat = national(t, rnd)
        prov, lay = province_rows(t, rnd)
        hh = province_hh(t, rnd)
        sh = shares(t, rnd)
        for r in nat + prov + hh:
            r["brs_id"] = x["brs_id"]
        for r in sh:
            r["brs_id"] = x["brs_id"]
        rows += nat + prov + hh
        shares_rows += sh
        layouts[str(x["brs_id"])] = {"round": x["round"], "own_round_read": f"{rnd[0]}-{rnd[1]:02d}",
                                     "province_rows": lay[:3] + ([{"...": len(lay) - 3}] if len(lay) > 3 else [])}
        summary[x["brs_id"]] = {"round": x["round"], "national_values": len(nat), "province_values": len(prov),
                                "province_hh_values": len(hh), "share_rows": len(sh), "sha256": sha}
    OUT.mkdir(parents=True, exist_ok=True)
    rows += MANUAL
    cols = ["brs_id", "level", "prov", "var", "area", "round", "printed", "printed_raw", "dot_typo", "comma_typo",
            "line_no", "table"]
    with open(OUT / "values.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "shares.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["brs_id", "round", "area", "item", "printed", "line_no"])
        w.writeheader()
        w.writerows(shares_rows)
    rc.write_json(OUT / "layouts.json", layouts)
    rc.write_json(OUT / "summary.json", {"made_utc": rc.utc_now(), "brs": summary,
                                         "sources": [rc.source_ref(RAWBRS / f"brs_{b}.pdf") for b in summary
                                                     if "duplicate_of" not in summary[b]]})
    rc.log(f"  BRS read: {len(rows)} values, {len(shares_rows)} share rows from {len(seen_sha)} PDFs")
    earlier_copies()


if __name__ == "__main__":
    main()
