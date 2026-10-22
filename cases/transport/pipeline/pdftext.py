"""Text from BPS publication PDFs whose embedded Segoe UI subsets carry no proper character map.

BPS's Statistik Komuter Jabodetabek 2023 stores most table text by glyph index, 29 code points below the real
character: "Stratifikasi" comes out as "6WUDWLÀNDVL" and the digits fall on control characters. Headers and total rows
use another subset, 29 code points above: "1.861.332" comes out as "NKUSNKPPO". Both shifts are exact.

A cell is decoded downwards (+29) when it holds a control character or one of the special glyphs, and upwards (−29) when
it is made only of the letters the digits and separators turn into (I K M N O P Q R S T U V =) and looks like a number
(a separator, or four characters or more). Anything else is left as it is. A cell that still does not read as a number
where a number is expected is reported by the table parser, never guessed.
"""
import re

import pymupdf

SHIFT = 29
SPECIAL = {"²": "–", "À": "fi", "Á": "fl", "³": "—"}
HIGH = set("IKMNOPQRSTUV=")


def decode(text: str) -> str:
    if any(ord(c) < 32 for c in text) or any(c in SPECIAL for c in text):
        return "".join(SPECIAL.get(c, chr(ord(c) + SHIFT)) for c in text)
    if text and set(text) <= HIGH and ("K" in text or "I" in text or len(text) >= 4):
        return "".join(chr(ord(c) - SHIFT) for c in text)
    return text


def fix_word(w: str) -> str:
    """A word stored low with no control character in it ("%RJRU", "7DQJHUDQJ"), restored ("Bogor", "Tangerang").

    Only a word with no lowercase letter is tried, and the shifted reading is kept only if it is a word: all letters,
    at least two lowercase, capitalised or all lowercase. A numeral turns into capitals ("2023" into "OMOP") and so
    stays as it is; so do short acronyms (KRL, MRT), which need five letters or a non-letter to be tried.
    """
    if not w or any(c.islower() for c in w):
        return w
    d = "".join(chr(ord(c) + SHIFT) for c in w)
    if ((not w.isalpha()) or len(w) >= 5) and d.isalpha() and sum(c.islower() for c in d) >= 2 \
            and (d[0].isupper() or d.islower()) and d[1:].islower():
        return d
    return w


def lines(page: pymupdf.Page, rotated: bool = False) -> list[tuple[float, float, str]]:
    """Every text line on the page as (x, y, text) in reading coordinates, each span decoded on its own, then each word.

    Some editions print landscape tables turned a quarter (text running bottom to top). For such a page, rotated=True
    turns the coordinates back: a table row is then a column of the page, read left to right, and its cells run up the
    page.
    """
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            txt = "".join(decode("".join(ch["c"] for ch in s["chars"])) for s in l["spans"])
            txt = " ".join(fix_word(w) for w in txt.split(" "))
            x0, y0, x1, y1 = l["bbox"]
            if rotated:
                out.append((-y1, x0, txt.strip()))            # along the text: up the page; across: left to right
            else:
                out.append((x0, y0, txt.strip()))
    return out


def is_rotated(page: pymupdf.Page) -> bool:
    """True when most of the page's text runs bottom to top."""
    up = flat = 0
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            dx, dy = l["dir"]
            if abs(dy) > abs(dx):
                up += 1
            else:
                flat += 1
    return up > flat


def rows(page: pymupdf.Page, tol: float = 3.5) -> list[list[tuple[float, str]]]:
    """Lines grouped into rows (within tol points across the text), each row's cells in reading order."""
    out: list[list[tuple[float, float, str]]] = []
    for x, y, t in sorted(lines(page, is_rotated(page)), key=lambda r: r[1]):
        if not t or t.startswith(("https://www.bps.go.id", "http://www.bps.go.id")):
            continue
        if out and abs(out[-1][0][1] - y) <= tol:
            out[-1].append((x, y, t))
        else:
            out.append([(x, y, t)])
    return [[(x, t) for x, _, t in sorted(r)] for r in out]


NUM = re.compile(r"^(–|-|\d{1,3}(\.\d{3})*(,\d+)?|\d{1,3}( \d{3})+)$")


def number(cell: str) -> float | None:
    """A BPS number ("1.279.669", "14,4", "–" for none; a few cells print "1 092 775") as a float; None if the cell
    is not a number."""
    c = cell.strip()
    if not NUM.match(c):
        return None
    if c in ("–", "-"):
        return 0.0
    return float(c.replace(".", "").replace(" ", "").replace(",", "."))
