"""Does the answer's arithmetic appear in the material it was given?

WHY THIS EXISTS. On 2026-09-05 a reader asked six questions about the rice case. Every
figure in the answers was verbatim correct — R² -11.0889, MAPE 72.68%, 996,434 ha, 35% of
the benchmark, 3.6/37.8/12.5% by cropping intensity — and two answers were still wrong, in
ways no numeric check could catch. That is the shape of the risk here: the numbers are
usually right, and when one is not, the reader is the last person able to tell.

So this is a MONITOR, not a gate, and the distinction is the whole design:

  * it never blocks an answer. A model legitimately derives figures that appear nowhere in
    its material — "about a third", "roughly half", a percentage computed from two numbers
    that are both present. Refusing those would cost real answers to catch rare fabrications.

  * it records what it could not find, per answer, in the query log. One unexplained figure
    is noise. The same figure unexplained across twenty answers is a fabrication with a
    pattern, and that is a thing you can act on.

  * it runs INLINE, before the answer is sent, because qlog deliberately keeps no answer
    text (see qlog.FIELDS). There is nothing to audit after the fact. If the check does not
    happen here it cannot happen at all.

WHAT COUNTS AS A CLAIM WORTH CHECKING, and the heuristics are deliberately conservative
because a monitor that cries wolf is turned off within a week:

  reported figures    a decimal point, a thousands separator, a percent sign, or a
                      magnitude of 100 or more. These are quoted, not computed.
  small integers      SKIPPED. "two of the ten cases", "six gates", "one month late" are
                      counted or reasoned, not looked up, and they were the bulk of the
                      false positives when this was first tried against real answers.
  years               SKIPPED as such (1900-2100): they are nearly always in the material
                      anyway, and when they are not they are a date the model got from the
                      question.
  long quotations     a run of 30+ characters inside double quotes must appear in the
                      material. A quotation is the strongest claim an assistant can make —
                      it says the site used these words — so it is checked exactly, and it
                      is the check most likely to catch an invented attribution.

WHAT IT WILL NOT CATCH, stated so nobody trusts it further than it goes. Rounding is
accepted in both directions, which is what lets an answer say 88% against a page reporting
0.8836 — and the price is that two figures within rounding distance of each other collide:
an answer citing 0.879 clears against a page saying 0.8836. This monitor catches INVENTION,
not imprecision. A figure that is nearly right is a different problem, and one a reader can
at least check.

MATCHING IS NORMALISED, NOT FUZZY. 1,010,219 and 1010219 are the same figure; 0.88 and .88
are not the same as 0.880 to a string comparison but are to this one; -11.0889 is matched
without its sign, because the model may write "R² of -11.09" where the page says "R²
-11.0889" and the sign is not the thing in doubt. Rounding IS accepted: a figure is grounded
if the material carries it at any precision from the same leading digits, so "72.7%" clears
against "72.68%". Being strict about rounding would flag every honest paraphrase.
"""

from __future__ import annotations

import math
import re

# A number as a model writes one: optional sign, digits with optional separators, optional
# decimal tail, optional trailing percent. The lookarounds keep it off identifiers and
# version strings, which are not claims about the world.
# Trailing separators are not part of a number: the earlier pattern let the class
# swallow the comma that ends a clause and reported the figure "0,395,".
# NO SPACE IN THE CLASS. It was there for "1 234 567" style separators, which this corpus
# does not use, and it merged adjacent figures instead: a table reading "11.5% 658 0.35"
# tokenised as the single number "658 0.35", so 658 was never indexed and an answer
# citing it was reported as invention.
# ONE TOKEN, BOTH CONVENTIONS. The separator characters are the same two in English and
# Indonesian with their jobs swapped, so the pattern captures the whole run of digits
# and separators and lets _readings() try each convention. Splitting the decimal tail
# out here instead read "1.226.885" — one million two hundred thousand cells, written
# the Indonesian way — as the number 1.226.
NUM = re.compile(r"(?<![\w.])(-?\d[\d.,]*\d|-?\d)\s*(%?)(?![\w])")
# A QUOTATION STARTS WITH A WORD. Pairing quote marks left to right slips the moment
# the answer contains an odd number of them, and every pair after that runs from the
# CLOSE of one quotation to the OPEN of the next, capturing the model's own linking
# prose in between. Batch 28 produced three different disguises of this on the same
# question — one opening on "**", one containing it, one opening on "- " — and each was
# reported as a quotation the page never wrote, failing a correct answer.
#
# Guarding against each tell in turn was losing. The rule underneath them is that a
# reproduced sentence begins with a letter or a digit, while the slipped span begins
# with whatever punctuation followed the quotation that just ended.
QUOTED = re.compile(
    r"[\"\u201c]([0-9A-Za-z\u00C0-\u024F][^\"\u201d]{44,239})[\"\u201d]")

# ONLY AN ATTRIBUTED QUOTATION MAKES A CLAIM ABOUT THE MATERIAL. The third real run failed
# two good answers on quotations that were never attributions: the model had put the
# reader's own framing in quotes — we know roughly where the rice is — and named a section
# by its title. Quotation marks do at least three jobs in English prose and only one of them
# says "the page used these words".
#
# So a quotation is checked when something just before it presents it as the material's
# wording. This narrows coverage on purpose: a bare quotation that IS an attribution slips
# through unchecked. A monitor that flags a correct answer twice is a monitor nobody reads,
# and the fabricated attribution is the case worth catching.
ATTRIBUTED = re.compile(
    r"(?i)\b(say|says|said|saying|state|states|stated|call|calls|called|describe|describes|"
    r"described|put|puts|reads?|word(s|ing)?|quote[sd]?|phrase[sd]?|term(s|ed)?|"
    r"according to|per the|in its own words|verbatim|"
    # THE CUES WERE ENGLISH ONLY, ON A SITE THAT ANSWERS IN TWO LANGUAGES. Half the answers
    # never had a quotation checked, which is how a live answer quoted the site as saying
    # "yang lit it, no" — the pages say "Who lit it, no" — and nothing noticed.
    r"menyebut(kan)?|menyatakan|dikatakan|disebut(kan)?|tertulis|menurut|katanya|kata|"
    r"bunyinya|menuliskan|dalam kata-katanya|istilahnya)\b[^\"\u201c]{0,60}$")

# AN ENGLISH QUOTATION INSIDE AN INDONESIAN ANSWER IS AN ATTRIBUTION, cue or no cue. The
# pages are written in English; an answer written in Indonesian that drops into English
# inside quotation marks is quoting them, and that is the one case where a bare quotation
# carries the full weight of "the site said this". It is also where a model is most likely
# to slip, because it is translating everything around the quote and can carry the habit
# one word inside it.
_ID_MARKERS = re.compile(r"(?i)\b(yang|dan|itu|tidak|dari|dengan|ini|ada|untuk|adalah|"
                         r"sebuah|bisa|akan|pada|karena|juga)\b")
_EN_MARKERS = re.compile(r"(?i)\b(the|and|that|was|were|of|to|is|it|for|this|with|which|"
                         r"from|have|has|not|but)\b")


def _quote_is_indonesian(quote: str) -> bool:
    """A quotation the model translated cannot be checked word for word, and should not be.

    The pages are in English. An answer in Indonesian that quotes them in Indonesian is
    rendering, not reproducing, and demanding a verbatim match would flag every one of them
    — which is how the first bilingual run reported "lebih baik dari indeks yang dipakai
    layanan kebakaran hari ini" as a fabrication when it is a fair translation of a real
    sentence.

    The misquote this check exists for looks different: mostly English, with the translation
    carried one word inside the quotation marks — "yang lit it, no" for "Who lit it, no".
    That has one Indonesian marker and several English ones, so it stays checked.
    """
    return len(_ID_MARKERS.findall(quote)) >= 2 and len(_EN_MARKERS.findall(quote)) < 3


def _english_quote_in_indonesian(answer: str, quote: str) -> bool:
    if len(_EN_MARKERS.findall(quote)) < 3:
        return False
    return len(_ID_MARKERS.findall(answer)) >= 4
MIN_MAGNITUDE = 100.0
# 45, NOT 30. A model paraphrases inside quotation marks — "failed the pre-registered
# check" where the page says "fails its own pre-registered check" — and at 30
# characters that fragment trips the check on wording rather than on substance. A
# fabricated attribution worth catching is a sentence, not a fragment.
QUOTE_MIN = 45


def _norm(s: str) -> str:
    """Digits only, sign and separators dropped. The key both sides are compared on."""
    return re.sub(r"[^\d.]", "", s).lstrip("0") or "0"


def _add(out: set[str], v: float) -> None:
    """Add v under every precision that still identifies it.

    ROUNDING TO ZERO PLACES DESTROYED THE CHECK. 0.62 rendered at zero decimals is "1", and
    so is 0.5118, so an answer claiming 62% cleared against a page reporting 0.5118 — the
    monitor was accepting a fabricated figure because two unrelated numbers collapsed to the
    same key. Zero-place rounding is now allowed only where it keeps two significant digits,
    which is the whole point of a key: to identify a figure, not to blur it into a
    neighbourhood.
    """
    if not (0 < abs(v) < 1e13):
        return
    places = (6, 4, 3, 2) if abs(v) < 10 else (3, 2, 1, 0)
    for p in places:
        txt = f"{v:.{p}f}"
        if p > 0:
            txt = txt.rstrip("0").rstrip(".")
        if len(re.sub(r"[^1-9]", "", txt)) >= 2 or abs(v) >= 10:
            out.add(_norm(txt))
    # SIGNIFICANT DIGITS, NOT DECIMAL PLACES, is how a person rounds a large number: 1,157,432
    # jobs becomes "1.16 million", and no amount of decimal-place rounding connects those two.
    # Three and two significant digits cover what a sentence actually says; going further
    # would start merging genuinely different figures.
    if abs(v) >= 1000:
        for sig in (3, 2):
            try:
                r = float(f"%.{sig}g" % v)
            except (ValueError, TypeError):
                continue
            out.add(_norm(f"{r:.0f}"))


def _readings(raw: str) -> set[str]:
    """Every number this token could be, on a site that publishes in two languages.

    THE SEPARATORS ARE THE SAME TWO CHARACTERS WITH THEIR JOBS SWAPPED. English writes
    1,226,885 and 0.50; Indonesian writes 1.226.885 and 0,50. A monitor that knows one
    convention reports the other as invention, and it did, twice: batch 2 flagged six
    localised decimals in one answer, and batch 14 read 1.226.885 as 1.226. Both readings
    are generated for both sides and a match on any pair counts, because the only question
    here is whether the figure exists in the material at all.

    A PERCENTAGE AND A FRACTION ARE ALSO THE SAME CLAIM: the rice page reports recall as
    0.8836 and an answer written for a reader says 88%.
    """
    body = raw.strip().lstrip("-").strip(",. ")
    out: set[str] = set()
    english = body.replace(",", "")                      # commas group, dot decides
    indonesian = body.replace(".", "").replace(",", ".")  # dots group, comma decides
    for cand in (body, english, indonesian):
        try:
            v = float(cand)
        except ValueError:
            continue
        _add(out, v)
        _add(out, v * 100)
        _add(out, v / 100)
    return {o for o in out if o} or {_norm(body) or "0"}


# QUOTATION MATCHING HAS TO SURVIVE PUNCTUATION THE MODEL OWNS. An early run flagged three
# quotations as unfound and two were the checker's fault: a model writing English puts its
# comma inside the closing quote — "a usable early-warning signal," — so the captured span
# carries a comma the page never had. Smart quotes, en dashes and non-breaking spaces do the
# same from the other side. Compared on letters and digits alone, both matched exactly.
#
# So the comparison is layered, loosest last: collapse whitespace, unify the glyphs, strip
# punctuation from the ends, then fall back to letters-and-digits. A quotation failing all
# four is absent from the material in any form, which is the thing worth reporting.
_GLYPH = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                        "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " "})
_EDGE = " \t\n,.;:!?\"'()[]-\u2014\u2013"


def _flatten(s: str) -> str:
    return " ".join((s or "").translate(_GLYPH).split())


def _letters(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _quote_found(q: str, flat: str, letters: str) -> bool:
    q = _flatten(q).strip(_EDGE)
    if not q:
        return True
    if q in flat:
        return True
    return _letters(q) in letters


# THE PAGES WRITE SOME NUMBERS IN WORDS. /about/ says "Hosting and the domain cost roughly
# two hundred dollars a year"; an answer saying "200 dolar" was reported as invention,
# because the monitor indexed digits and prose is exactly where a careful writer puts a
# round number.
_UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
          "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
          "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
          "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
          "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALES = {"hundred": 100, "thousand": 1000, "million": 1_000_000, "billion": 1_000_000_000}
_WORDSEQ = re.compile(r"(?i)\b((?:(?:" + "|".join(list(_UNITS) + list(_SCALES) + ["and", "a"])
                      + r")[\s-]+)*(?:" + "|".join(list(_UNITS) + list(_SCALES)) + r"))\b")


# AND SOME NUMBERS ARE HALF DIGITS, HALF WORDS. A model writes "1.16 million jobs", not
# "1,160,000", and the monitor flagged 1.16 as invented against a page carrying the full
# figure. Both languages' scale words, because "2,5 juta" is the same claim.
_SCALE_WORDS = {"hundred": 100, "thousand": 1000, "million": 1_000_000,
                "billion": 1_000_000_000, "trillion": 1_000_000_000_000,
                "ratus": 100, "ribu": 1000, "juta": 1_000_000,
                "miliar": 1_000_000_000, "milyar": 1_000_000_000, "triliun": 1_000_000_000_000}
_DIGIT_SCALE = re.compile(r"(?i)(\d[\d.,]*)\s*(" + "|".join(_SCALE_WORDS) + r")\b")


def _digit_scale(text: str) -> set[str]:
    out: set[str] = set()
    for m in _DIGIT_SCALE.finditer(text or ""):
        for reading in _readings(m.group(1)):
            try:
                v = float(reading)
            except ValueError:
                continue
            _add(out, v * _SCALE_WORDS[m.group(2).lower()])
    return out


def _spelled(text: str) -> set[str]:
    out: set[str] = set()
    for m in _WORDSEQ.finditer(text or ""):
        words = re.split(r"[\s-]+", m.group(1).lower())
        total, current, seen = 0, 0, False
        for w in words:
            if w in _UNITS:
                current += _UNITS[w]
                seen = True
            elif w in _SCALES:
                sc = _SCALES[w]
                current = (current or 1) * sc
                if sc >= 1000:
                    total += current
                    current = 0
                seen = True
            elif w == "a":
                current = current or 1
        if seen and (total + current):
            out.add(_norm(str(total + current)))
    return out


def _material_keys(material: str) -> set[str]:
    keys: set[str] = set()
    for m in NUM.finditer(material or ""):
        # _readings already indexes every shorter precision and both separator conventions,
        # so there is nothing left to do per token here. It used to round again in this loop,
        # against a variable that no longer exists.
        keys |= _readings(m.group(1))
    keys |= _spelled(material)
    keys |= _digit_scale(material)
    return keys


def _is_reported(raw: str, pct: str) -> bool:
    """Is this figure the kind a page states, rather than one a sentence counts?"""
    body = raw.lstrip("-")
    if pct:
        return True
    if "." in body or "," in body or " " in body:
        # A bare year with a decimal point is not a thing; a year with a comma is not either.
        return True
    try:
        v = abs(float(body))
    except ValueError:
        return False
    if 1900 <= v <= 2100 and v == int(v):
        return False          # a year: skipped, see the module docstring
    return v >= MIN_MAGNITUDE



# A FIGURE THE ANSWER IS REJECTING IS NOT A FIGURE THE ANSWER IS CLAIMING. A reader
# asked "if the rice detector found 47% of the benchmark, how much did it miss?" and got
# back a correction: 47% is the share of fields, 79% the share of crop cycles, so the
# benchmark share is 35% and the miss is 65% — "not 53%". The monitor flagged 53%, the
# one number in the paragraph the model had gone out of its way to disown, and the row
# failed for the answer's best sentence.
#
# Deliberately short-range and one-sided. Only the figure immediately after the cue is
# exempt: in "not 53% but 65%", 65% is still a claim and still checked.
_REJECTS = re.compile(
    r"\b(?:not|isn'?t|is\s+not|aren'?t|are\s+not|wasn'?t|rather\s+than|instead\s+of|"
    r"as\s+opposed\s+to|never|no\s+longer|bukan|tidak|alih-alih|ketimbang)"
    r"[\s,:;\u2014\u2013-]*[\"\u201c\u2018(]?$",
    re.IGNORECASE)


def _rejected(answer: str, start: int) -> bool:
    """Does a rejecting cue sit immediately before the figure at `start`?"""
    return bool(_REJECTS.search((answer or "")[max(0, start - 28):start]))



# WORK SHOWN IN FRONT OF THE READER IS NOT INVENTION. Asked what area a 50 km mill
# catchment radius covers, the model answered "about 7,854 km² (π × 50²)" — the
# derivation printed beside the result, every input on the page. The monitor flagged
# 7,854, because 7,854 is not on the page; that is exactly what it should not be able
# to say about a number whose working is visible.
#
# The rule is narrow on purpose: a derivation must sit within a few characters of the
# figure, must contain an operator, and EVERY number inside it must already be
# grounded. "about 5,000 (from our internal model)" has no operator and no grounded
# inputs, and is still flagged.
_DERIVATION = re.compile(r"[(\[]([^)\]]{0,60})[)\]]")
_OPERATOR = re.compile(r"[×x*÷/+\u2212-]|\bof\b|\btimes\b|\bdikali\b")
_DERIV_NUM = re.compile(r"\d[\d.,]*")


def _shown_work(answer: str, end: int, keys: set[str]) -> bool:
    """Is the figure ending at `end` followed by a derivation from grounded numbers?"""
    window = (answer or "")[end:end + 46]
    m = _DERIVATION.search(window)
    if not m or m.start() > 16:
        return False                       # the bracket must belong to this figure
    inner = m.group(1)
    if not _OPERATOR.search(inner):
        return False                       # a parenthetical aside is not a derivation
    nums = _DERIV_NUM.findall(inner)
    if not nums:
        return False
    for raw in nums:
        if not (_readings(raw) & keys):
            return False                   # an input nobody can check
    return True



# A FIGURE THE READER CAN CHECK IN THE SAME SENTENCE IS NOT AN INVENTION. Batch 24 asked
# ten arithmetic questions and every failure was this: "AUC goes from 0.875 at one day to
# 0.848 at three days" — a decay of 0.027, flagged, with both operands printed either side
# of it. Same for a miss of 65% beside a found share of 35%, and an area of 7,854 beside a
# radius of 50. The monitor asks whether a figure is traceable to the material; a
# subtraction of two published numbers, shown in the sentence doing it, is traceable.
#
# The operands must be GROUNDED and must appear in the SAME SENTENCE — the reader has to
# be able to see both without scrolling, which is the whole justification. Nothing here
# searches the material for a pair that happens to work: "9,412 mills" beside a grounded
# 50 and 1,396 stays flagged, because no operation on those two produces it.
# A FULL STOP INSIDE A NUMBER IS NOT THE END OF A SENTENCE. Splitting on any "." cut
# "AUC 0.874 at one day and 0.846 at three days ... a drop of 0.028" at the decimal point
# of 0.846, so the operands the reader can see either side of the result were not in the
# sentence any more, and a correct subtraction was reported as invention. A boundary is
# a stop FOLLOWED BY SPACE — which is what separates prose from arithmetic.
_BOUNDARY = re.compile(r"[.!?]\s|\n")


def _sentence_around(answer: str, at: int) -> str:
    text = answer or ""
    start = 0
    for b in _BOUNDARY.finditer(text, 0, at):
        start = b.end()
    m = _BOUNDARY.search(text, at)
    return text[start:m.start() if m else len(text)]


def _canonical(raw: str, rd: set[str], keys: set[str]) -> float | None:
    """The one value a number token most likely IS, among the readings the page supports.

    ONE TOKEN IS NOT FORTY OPERANDS. Every number has a dozen readings — 0.874 is also
    87.4, 874 and 87,400 on a site that publishes in two languages — and collecting all
    of them filled the operand list with variants of the first number in the sentence,
    so the second was never reached and a subtraction of two published figures could not
    be recognised. Take the reading closest to how the token actually reads.
    """
    inter = rd & keys
    if not inter:
        return None
    want = _norm(raw)
    if want in inter:
        try:
            return float(want)
        except ValueError:
            pass
    try:
        naive = float(raw.replace(",", ""))
    except ValueError:
        naive = None
    best: tuple[float, float] | None = None
    for r in inter:
        try:
            v = float(r)
        except ValueError:
            continue
        if naive is None:
            return v
        d = abs(v - naive)
        if best is None or d < best[0]:
            best = (d, v)
    return best[1] if best else None


def _derived(answer: str, m_start: int, m_end: int, reads: set[str],
             keys: set[str]) -> bool:
    """Is this figure an operation on grounded numbers in the same sentence?"""
    sent = _sentence_around(answer, m_start)
    if not sent:
        return False
    operands: list[float] = []
    for om in NUM.finditer(sent):
        v = _canonical(om.group(1), _readings(om.group(1)), keys)
        if v is not None and v not in operands:
            operands.append(v)
        if len(operands) >= 8:
            break
    cand: set[str] = set()
    for a in operands:
        for v in (100.0 - a, a * math.pi, a * a * math.pi):
            _add(cand, v)
    for i, a in enumerate(operands):
        for b in operands[i + 1:]:
            for v in (a - b, b - a, a + b, a * b,
                      (a / b if b else 0.0), (b / a if a else 0.0),
                      ((a - b) / b * 100 if b else 0.0)):
                _add(cand, v)
    return bool(cand & reads)


def check(answer: str, material: str) -> dict:
    """{"figures": [...], "quotes": [...], "checked": n} — what could not be found.

    Pure, and cheap enough to run on every answer: two regex passes over a prompt that was
    just built anyway. No model call, no network, nothing to configure.
    """
    keys = _material_keys(material)
    figures: list[str] = []
    justified: set[str] = set()
    checked = 0
    for m in NUM.finditer(answer or ""):
        raw, pct = m.group(1), m.group(2)
        # A SCALE WORD TURNS A SMALL INTEGER INTO A LARGE CLAIM. "9 million" was skipped
        # entirely, because 9 is a counting number and those are deliberately not checked —
        # so the one form in which a model states a fabricated million went unexamined.
        tail = (answer or "")[m.end():m.end() + 12]
        sm = re.match(r"\s*(" + "|".join(_SCALE_WORDS) + r")\b", tail, re.IGNORECASE)
        if not sm and not _is_reported(raw, pct):
            continue
        checked += 1
        reads = _readings(raw)
        if sm:
            scale = _SCALE_WORDS[sm.group(1).lower()]
            scaled: set[str] = set()
            for reading in list(reads):
                try:
                    _add(scaled, float(reading) * scale)
                except ValueError:
                    continue
            # The scaled product REPLACES the bare token: "1.16 million" is a claim about
            # 1,160,000 and not about 1.16, so a page mentioning 1.16 elsewhere must not
            # ground it.
            reads = scaled or reads
        if reads & keys:
            continue
        n = _norm(raw)
        # A percentage may be a share the model computed from two grounded numbers, so it
        # is reported without its sign as well before being called unfound.
        if pct and n.rstrip("0").rstrip(".") in {k.rstrip("0").rstrip(".") for k in keys}:
            continue
        if _rejected(answer, m.start()):
            justified.add(_norm(raw))
            continue          # the answer is disowning this number, not asserting it
        if _shown_work(answer, m.end(), keys):
            justified.add(_norm(raw))
            continue          # the arithmetic is printed beside the result
        if _derived(answer, m.start(), m.end(), reads, keys):
            justified.add(_norm(raw))
            continue          # an operation on grounded numbers in the same sentence
        # THE OTHER HALF OF A SHARE IS THE SAME FACT. Asked how much the rice detector
        # missed, the model answered 65% from a page reporting 35% found — correct
        # arithmetic the reader can do in their head, flagged as a fabricated figure.
        # Only for percentages, and only against 100, so nothing else widens.
        # THE COST, STATED. This lets through a figure that is the complement of the
        # WRONG base: given a page reporting 35% found and 47% of fields, an answer
        # claiming "53% missed" now passes, because 53 = 100 - 47. That answer is
        # wrong, but it is wrong by reasoning rather than by invention, and this
        # monitor has never been able to catch reasoning — it asks only whether a
        # figure is traceable to the material, and 53 is. Catching it is the eval's
        # job, and batch 24 has a row for exactly that question.
        if pct:
            comp: set[str] = set()
            for reading in reads:
                try:
                    v = float(reading)
                except ValueError:
                    continue
                if 0 < v < 100:
                    _add(comp, 100.0 - v)
            if comp & keys:
                continue
        # THE SAME NUMBER, INTRODUCED THEN REUSED. "a circle works out to pi x 50 squared
        # = 7,854 km2" derives it; the next sentence says "multiplying 7,854 km2 by the
        # overlap" and carries no operands at all. A figure earned where it was
        # introduced is not invention where it is used again.
        if raw not in figures:
            figures.append(raw + pct)

    figures = [f for f in figures if _norm(f) not in justified]

    quotes: list[str] = []
    flat = _flatten(material)
    letters = _letters(flat)
    for m in QUOTED.finditer(answer or ""):
        raw_q = m.group(1)
        # A CLOSING QUOTE MARK PAIRED WITH THE NEXT OPENING ONE. The model writes its
        # quotations bolded — **"like this"** — and one unbalanced quote mark anywhere
        # earlier shifts every pair after it, so the span captured runs from the END of
        # one quotation to the START of the next and picks up the prose in between. The
        # tell is unmistakable: the span opens on the markdown that was closing the
        # previous quotation. Batch 28 failed a correct answer on 85 characters of the
        # model's own linking sentence, reported as a quotation the page never wrote.
        if raw_q[:1] in "*_" or "**" in raw_q:
            # Markdown emphasis INSIDE the span is the same tell. The second instance
            # captured 96 characters running from the close of one quotation, through
            # the model's own linking sentence and a bolded path, to the open of the
            # next — and it did not begin with the markers, it contained them. A
            # quotation reproduced from the page is written plainly between its marks;
            # the model bolds its own prose, not the page's words. The cost is a
            # genuine quotation with a bolded word inside going unchecked, which is one
            # missed check against failing correct answers on the model's own sentences.
            continue
        q = _flatten(raw_q)
        if len(q.strip(_EDGE)) < QUOTE_MIN:
            continue
        if _quote_is_indonesian(q):
            continue          # a translated quotation, not a reproducible one
        if not (ATTRIBUTED.search((answer or "")[:m.start()])
                or _english_quote_in_indonesian(answer or "", q)):
            continue          # rhetorical quotes, scare quotes, a section's own title
        checked += 1
        if not _quote_found(q, flat, letters):
            quotes.append(q[:120])

    return {"figures": figures[:12], "quotes": quotes[:6], "checked": checked}


# WHAT "UNGROUNDED" MEANS, EXACTLY, because it is narrower than "false". It means: this
# figure is not in the material THIS answer was given. Sections are selected per question,
# so a figure that is genuinely on the page but in a section the retriever did not send
# will be flagged — and that is the correct behaviour for catching fabrication, because a
# model reciting a number it was not shown is guessing even when the guess is right. Read a
# flag as "could not have read this here", not as "wrong".


def summary(res: dict) -> str:
    """One line for a human, empty when everything checked out."""
    if not res or (not res.get("figures") and not res.get("quotes")):
        return ""
    bits = []
    if res.get("figures"):
        bits.append("figures not in the material: " + ", ".join(res["figures"]))
    if res.get("quotes"):
        bits.append(f"{len(res['quotes'])} quotation(s) not found verbatim")
    return "; ".join(bits)
