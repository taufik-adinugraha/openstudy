"""Synthetic tests of the 2014 export book's three readings (tr_bps_books.GLYPH_BOOKS, spec Amendment 6), and that
the other books' reading is unchanged by them.

    cd cases/trade-complexity/pipeline && python -m pytest -q -p no:cacheprovider tests/test_tr_bps_books_glyph.py

No book is read: the header positions mirror the 2014 book's two layouts; the numbers are made up.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tr_bps_books as B  # noqa: E402

STYLE = B.GLYPH_BOOKS["X2014"]


def header(*rows):
    """[(yc, [(x0, x1, text), ...]), ...] -> the reader's rows of spans."""
    return [(yc, [(x0, yc - 4, x1, yc + 4, t) for x0, x1, t in spans]) for yc, spans in rows]


HS6 = header((110, [(327, 355, "NET EI"), (360, 369, "HT"), (392, 430, "FOB VALUE"), (453, 481, "NET EI"),
                    (486, 495, "HT"), (518, 556, "FOB VALUE")]),
             (122, [(341, 348, "(K"), (353, 355, ")"), (402, 420, "(US$)"), (467, 474, "(K"), (479, 481, ")"),
                    (528, 545, "(US$)")]))
HS2 = header((120, [(317, 345, "NET EI"), (350, 367, "HT (K"), (372, 375, ")"), (381, 438, "FOB VALUE (US$)"),
                    (445, 473, "NET EI"), (478, 496, "HT (K"), (501, 503, ")"), (510, 567, "FOB VALUE (US$)")]))
USUAL = header((110, [(330, 380, "NET WEIGHT"), (395, 440, "FOB VALUE"), (455, 505, "NET WEIGHT"),
                      (520, 566, "FOB VALUE")]),
               (122, [(345, 365, "(KG)"), (405, 425, "(US$)"), (470, 490, "(KG)"), (530, 550, "(US$)")]))


def test_both_layouts_give_four_columns_with_the_books_readings():
    cols, _ = B._columns(HS6, 300, STYLE["weight_heads"], STYLE["cont_heads"])
    assert cols == [369, 430, 495, 556]
    cols, _ = B._columns(HS2, 300, STYLE["weight_heads"], STYLE["cont_heads"])
    assert cols == [375, 438, 503, 567]


def test_without_them_the_weight_columns_are_lost():
    assert len(B._columns(HS6, 300)[0]) == 2 and len(B._columns(HS2, 300)[0]) == 2


def test_a_usual_book_reads_the_same_either_way():
    plain = B._columns(USUAL, 300)
    assert plain[0] == [380, 440, 505, 566]
    assert B._columns(USUAL, 300, (), ()) == plain


def test_titles_as_they_survive_the_fonts():
    top = "TABEL 5. EKSPOR MENURUT KODE HS 6 DI IT/ TABLE . EXPORT BY S DI ITS"
    assert B._table_of(top) == (None, None)
    assert B._table_of(top, STYLE["titles"]) == ("x_hs", "X")
    assert B._table_of("TABEL 4. EKSPOR MENURUT KODE HS 2 DI IT/", STYLE["titles"]) == ("x_hs2", "X")
    assert B._table_of("TABEL 6. EKSPOR MENURUT KOMODITI DAN NE ARA TUJUAN", STYLE["titles"]) == (None, None)
    assert B._table_of("TABLE 5. EXPORT BY 6 DIGITS HS", STYLE["titles"]) == ("x_hs", "X")


def test_comma_thousands_only_in_the_books_number_pattern():
    num = STYLE["num"]
    for t in ("1,068,493", "103,689", "64", "-"):
        assert num.match(t), t
    for t in ("108,52", ",373,", "1.068.493"):
        assert not num.match(t), t
    assert not B.NUM.match("1,068,493") and B.NUM.match("1.068.493")
    assert B._num("1,068,493") == 1068493 and B._num("1.068.493") == 1068493 and B._num("-") == 0
