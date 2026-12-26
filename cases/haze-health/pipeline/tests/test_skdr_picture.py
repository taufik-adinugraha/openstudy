"""The reader of charts printed as pictures (Amendment 5), on charts drawn here: no report is read."""
import numpy as np
import pytest

import hh_skdr as sk
import hh_skdr_picture as q

BAR, OTHER = (0, 128, 128), (204, 221, 40)
SHAPES = dict(q.templates())
PITCH = 20.6


def write(im, text, x, y):
    """A number in the charts' own digit shapes, its top left at x, y."""
    for ch in text:
        if ch == ",":
            im[y + q.GLYPH_H - 3:y + q.GLYPH_H + 1, x:x + 2] = 0
            x += 4
            continue
        m = SHAPES[ch]
        im[y:y + m.shape[0], x:x + m.shape[1]] = (255 * (1 - m))[..., None]
        x += m.shape[1] + 1


def chart(values, height=830, width=1880, axis=167):
    im = np.full((height, width, 3), 255.0)
    im[10:-10, axis - 1] = 200
    centres = [38 + PITCH * i for i in range(len(values))]
    top = max(values)
    for i, (v, yc) in enumerate(zip(values, centres)):
        y0 = int(round(yc)) - 9
        length = int(round(360 * v / top))
        if v > 0:
            im[y0:y0 + 18, axis:axis + max(length, 1)] = OTHER if i < 5 else BAR
        write(im, f"{v:,}", axis + length + 12, int(round(yc)) - 5)
    return im


VALUES = [98_765, 88_383, 38_838, 30_303, 12_345] + [9_876 - 250 * i for i in range(30)] + [7, 1, 0]


def test_every_value_of_a_drawn_chart_is_read():
    im = chart(VALUES)
    x, rows, pitch = q.grid(im)
    assert len(rows) == 38 and pitch == pytest.approx(PITCH, abs=0.05)
    assert [q.decode(q.row_ink(im, x, yc, pitch), q.templates())[0] for yc in rows] == VALUES


def test_the_grid_holds_when_the_last_provinces_have_no_bar():
    """The pitch is not a whole number: rows are counted bar by bar, so the far rows are not shifted."""
    x, rows, pitch = q.grid(chart(VALUES[:33] + [0] * 5))
    assert rows[-1] == pytest.approx(38 + PITCH * 37, abs=1.5)
    assert q.grid(np.full((830, 1880, 3), 255.0)) is None


def test_an_unknown_glyph_is_refused_not_guessed():
    im = chart(VALUES)
    x, rows, pitch = q.grid(im)
    y, a = int(round(rows[20])) - 5, x + int(round(360 * VALUES[20] / VALUES[0])) + 12
    im[y:y + 13, a:a + 9] = 0                                             # a blot over the first digit
    assert q.decode(q.row_ink(im, x, rows[20], pitch), q.templates())[0] is None


def test_names_are_matched_one_to_one_or_not_at_all():
    by = {}
    for n, code in sk.LABELS.items():
        by.setdefault(code, n)
    codes = sorted(by)
    texts = [by[k] for k in codes]
    texts[3] = texts[3][:-1] + "I" if len(texts[3]) > 6 else texts[3]
    assert q.assign(texts, sk.LABELS)[0] == codes
    twice = list(texts)
    twice[0] = twice[1]
    assert q.assign(twice, sk.LABELS)[0] is None
    assert q.assign(texts[:-1], sk.LABELS)[0] is None


def test_a_chart_is_read_whole_or_not_at_all(monkeypatch, tmp_path):
    by = {}
    for n, code in sk.LABELS.items():
        by.setdefault(code, n)
    monkeypatch.setattr(q, "names", lambda *a, **k: list(by.values()))
    got, why = q.read_chart(chart(VALUES), sk.LABELS, tmp_path)
    assert list(got) == list(by) and list(got.values()) == VALUES and why == ""
    wrong = VALUES[:10] + [VALUES[11], VALUES[10]] + VALUES[12:]          # not in the bars' order
    assert q.read_chart(chart(wrong), sk.LABELS, tmp_path)[0] == {}
