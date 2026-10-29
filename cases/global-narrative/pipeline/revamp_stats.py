"""Shared arithmetic for scoring (spec "Tone comparisons (questions 4 to 6)", "Window, periods and draws").

- kitagawa(): the split of a tone gap between groups A and B into a language part, a topic part ("its bad days")
  and a wording part ("a bad light"), applied once across languages and once within each. The three add up to
  T_A - T_B exactly (C4-1 checks it on every comparison and year).
- block_bootstrap(): 2,000 draws from numpy.random.default_rng(20261029) over blocks (outlet x calendar month), each
  side resampled separately, with 95% percentile intervals; the numpy version goes with each result.

Cells are given as sufficient statistics: for each side, a dict (language, class) -> (articles, sum of tone), tone
counting only articles with a word count above 0. A cell empty on one side takes the other side's mean tone, so its
gap lands in the topic part and the identity stays exact; the result names such cells.
"""
from __future__ import annotations

from collections import defaultdict

import revamp_common as rc


def _means(cells: dict) -> tuple[dict, dict, dict, dict, float, float]:
    """(n by language, tone sum by language, n by (language, class), tone sum by (language, class), N, sum)."""
    nl, sl, nlk, slk = defaultdict(float), defaultdict(float), {}, {}
    for (lang, k), (n, s) in cells.items():
        if n <= 0:
            continue
        nl[lang] += n
        sl[lang] += s
        nlk[(lang, k)] = n
        slk[(lang, k)] = s
    return nl, sl, nlk, slk, sum(nl.values()), sum(sl.values())


def kitagawa(a: dict, b: dict) -> dict:
    """Spec 'The split': v the share of a group's articles in language L, w the share of class k within L, T and t
    mean tones, a bar the average of the two sides.
      language part = sum_L (v_A,L - v_B,L)(T_A,L + T_B,L)/2
      topic part    = sum_L vbar_L sum_k (w_A,L,k - w_B,L,k)(t_A,L,k + t_B,L,k)/2
      wording part  = sum_L vbar_L sum_k (t_A,L,k - t_B,L,k)(w_A,L,k + w_B,L,k)/2"""
    nlA, slA, nkA, skA, NA, SA = _means(a)
    nlB, slB, nkB, skB, NB, SB = _means(b)
    if NA <= 0 or NB <= 0:
        raise ValueError("a side without articles")
    TA, TB = SA / NA, SB / NB
    lang_part = topic = wording = 0.0
    filled = []
    by_lang = {}
    for L in sorted(set(nlA) | set(nlB)):
        vA, vB = nlA.get(L, 0.0) / NA, nlB.get(L, 0.0) / NB
        TAL = slA[L] / nlA[L] if nlA.get(L) else None
        TBL = slB[L] / nlB[L] if nlB.get(L) else None
        one_side = TAL is None or TBL is None        # a language on one side only: all of it is language part
        if one_side:
            filled.append((L, None))
            TAL = TBL if TAL is None else TAL
            TBL = TAL if TBL is None else TBL
        lp = (vA - vB) * (TAL + TBL) / 2
        vbar = (vA + vB) / 2
        tp = wp = 0.0
        ks = [] if one_side else \
            sorted({k for (l2, k) in nkA if l2 == L} | {k for (l2, k) in nkB if l2 == L}, key=str)
        for k in ks:
            nA_, nB_ = nkA.get((L, k), 0.0), nkB.get((L, k), 0.0)
            wA = nA_ / nlA[L] if nlA.get(L) else 0.0
            wB = nB_ / nlB[L] if nlB.get(L) else 0.0
            tA = skA[(L, k)] / nA_ if nA_ else None
            tB = skB[(L, k)] / nB_ if nB_ else None
            if tA is None or tB is None:
                filled.append((L, k))
                tA = tB if tA is None else tA
                tB = tA if tB is None else tB
            tp += (wA - wB) * (tA + tB) / 2
            wp += (tA - tB) * (wA + wB) / 2
        lang_part += lp
        topic += vbar * tp
        wording += vbar * wp
        by_lang[L] = {"v_a": vA, "v_b": vB, "t_a": TAL, "t_b": TBL, "language": lp, "topic": vbar * tp,
                      "wording": vbar * wp}
    gap = TA - TB
    return {"t_a": TA, "t_b": TB, "gap": gap, "language": lang_part, "topic": topic, "wording": wording,
            "residual": gap - (lang_part + topic + wording), "n_a": NA, "n_b": NB, "by_language": by_lang,
            "cells_filled_from_the_other_side": filled}


def block_bootstrap(blocks_a: list[dict], blocks_b: list[dict], stat, n: int = rc.N_BOOT,
                    seed: int = rc.SEED) -> dict:
    """Resample each side's blocks with replacement (separately), add up their cells, and apply `stat(cells_a,
    cells_b) -> float`. Each block is a dict (language, class) -> (articles, tone sum)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    keys = sorted({k for b in blocks_a + blocks_b for k in b}, key=str)
    idx = {k: i for i, k in enumerate(keys)}

    def mats(blocks):
        cnt = np.zeros((len(blocks), len(keys)))
        tot = np.zeros((len(blocks), len(keys)))
        for r, b in enumerate(blocks):
            for k, (c, s) in b.items():
                cnt[r, idx[k]] += c
                tot[r, idx[k]] += s
        return cnt, tot

    ca, ta = mats(blocks_a)
    cb, tb = mats(blocks_b)

    def cells(c, t):
        return {k: (c[i], t[i]) for k, i in idx.items() if c[i] > 0}

    point = stat(cells(ca.sum(0), ta.sum(0)), cells(cb.sum(0), tb.sum(0)))
    draws = np.empty(n)
    for i in range(n):
        wa = np.bincount(rng.integers(0, len(blocks_a), len(blocks_a)), minlength=len(blocks_a))
        wb = np.bincount(rng.integers(0, len(blocks_b), len(blocks_b)), minlength=len(blocks_b))
        try:
            draws[i] = stat(cells(wa @ ca, wa @ ta), cells(wb @ cb, wb @ tb))
        except (ValueError, ZeroDivisionError):
            draws[i] = np.nan
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    return {"point": float(point), "interval": [float(lo), float(hi)], "draws": n, "seed": seed,
            "numpy": np.__version__}
