"""The question log: what visitors asked, with nothing about who asked it.

Kept out of main.py for the same reason brain.py is — main.py cannot be imported without
FastAPI, which is only installed on the server, so anything that lives there cannot be
exercised by `ops/assistant test` on a laptop. A privacy guarantee that can only be tested
in production is not a guarantee, so the writer lives here and the test asserts on the
keys it emits.

WHY THE LOG EXISTS. The assistant passed a fifty-question suite cleanly. Two questions
from a real reader then found two genuine faults inside a minute: it had invented a reason
for declining to answer, and its fallback blamed the reader for a failure at this end.
Neither was in any suite anyone would have thought to write. Real questions find what
invented ones do not, and unlogged they are gone when the request ends.

WHAT IS DELIBERATELY ABSENT: the IP address, the conversation history, the user agent, the
referer, and any identifier of any kind — nothing that could join one question to another
or to a person. On a site read by ministry staff a question is revealing on its own ("is
our province's figure wrong?" says who is worried about what), so the question is kept and
the asker is not. Useful for fixing the assistant; useless for identifying anybody.

The widget says so on its face, and /rights/#visitors says it at length. A site that
publishes its own failed checks and asks strangers to correct it cannot quietly record the
words of the people reading it.
"""

from __future__ import annotations

import fcntl
import json
import pathlib
import time

ROOT = pathlib.Path(__file__).resolve().parents[3]
PATH = ROOT / "ops" / "state" / "assistant-queries.jsonl"

# THE PROMISE ON /rights/#visitors IS THESE NUMBERS. prune() runs every ten minutes from
# `ops/traffic build` (demo-traffic.timer), because pruning only when the file grew past
# PRUNE_BYTES let questions stay for months: at the site's pace it never grew that far.
MAX_LINES = 5000
MAX_DAYS = 30
PRUNE_BYTES = 1_500_000     # also prune at once when a burst grows the file past this

# The whitelist IS the privacy guarantee. Nothing reaches the file that is not named here,
# so adding a field is a deliberate edit to this tuple rather than something that can be
# slipped in by passing a bigger dict. `ops/assistant test` asserts on it.
# "model" and "cost_usd" are about the SERVER, not the person asking, which is why they
# are allowed to join this list: the whitelist exists to keep out anything that could
# identify or follow a reader, and which model priced a question at what does neither.
# They are here because the alternative was pricing conversations from modelled token
# counts in ops/assistant cost, when the CLI reports the real figure on every call.
# "chars" is the length of the answer, added because a reader twice saw the widget's
# "No answer came back." and the log could not distinguish that from a good reply:
# kind, source and links were all populated, and the empty answer left no trace.
# "page" is on this list deliberately: it is which of forty-one public pages was open,
# which is what decides the document a question is about, and it is the field that makes
# the log replayable against the retriever. It is not who asked — see the note above.
# "tier" IS THE FIELD THE SPEND DECISION NEEDS, and it was the one missing. answer()
# stamps out["tier"] with none | claude | gemini, but the whitelist below dropped it at the
# last moment, so all 380 logged questions read tier: None. "model" is not a substitute: it
# is None for every free answer, so the log could distinguish which MODEL answered but not
# whether anything was paid for at all — the exact question to ask before opening the paid
# path to readers.
FIELDS = ("ts", "at", "q", "page", "kind", "tier", "links", "also_refer", "source", "lang",
          "ms", "limited", "mode", "model", "cost_usd", "chars", "ungrounded", "view_chars")


def record(q: str, out: dict, ms: int, limited: bool, lang: str,
           page: str | None = None) -> dict:
    """Build the one line that gets written. Pure, so the test can assert on it.

    THE PATH IS THE HALF OF THE QUESTION THAT WAS MISSING. 321 logged questions carried no
    record of the page they were asked on, and the page is what decides which document
    should answer: the same eight words mean the CV on /cv/ and the forest article on
    /forest/. Without it the log cannot be replayed against the retriever, which is the one
    use that would make it worth keeping. A path is not personal — it is which of forty-one
    public pages was open, and it is already in the request.
    """
    return {
        "ts": round(time.time()),
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "q": (q or "")[:500],
        "page": (page or "")[:120] or None,
        "kind": out.get("kind"),
        "links": len(out.get("links") or []),
        "also_refer": bool(out.get("also_refer")),
        "source": out.get("source"),   # "glossary" when answered without calling the model
        "lang": lang,
        "ms": ms,
        "limited": limited,
        "tier": out.get("tier"),
        # "ladder" or "plain" — without this the two modes are
        # indistinguishable in the log and the comparison is anecdote.
        "mode": out.get("mode") or "ladder",
        # WHAT THE ANSWER SAID THAT ITS MATERIAL DID NOT. Kept because the answer text is
        # deliberately not kept: without this the log can say an answer happened and never
        # say whether it was grounded, which is the one quality question worth asking of a
        # model answer after the fact.
        # COUNT, NOT TEXT. The quotations are handed to the caller for diagnosis and
        # dropped here: the log's whole discipline is that it keeps no answer prose, and a
        # 240-character quotation is answer prose.
        "ungrounded": ({k: v for k, v in (out.get("ungrounded") or {}).items()
                        if k != "quote_texts"} or None) if out.get("ungrounded") else None,
        "model": out.get("model"),
        "cost_usd": out.get("cost_usd"),
        "chars": len(str(out.get("answer") or "")),
        # HOW MUCH OF THE SCREEN CAME WITH THE QUESTION, never what it said: 0 tells a
        # complaint that the assistant could not see the page apart from one where it could.
        "view_chars": out.get("view_chars"),
    }


def prune(path: pathlib.Path | None = None) -> int:
    """Drop anything older than MAX_DAYS or beyond MAX_LINES. Returns lines kept.

    Under the same lock as write(): the timer prunes while the service appends, and a
    question that arrived between the read and the rewrite would otherwise be lost.
    """
    p = path or PATH
    try:
        fh = p.open("r+", encoding="utf-8")
    except OSError:
        return 0
    with fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        lines = fh.read().splitlines()
        cutoff = time.time() - MAX_DAYS * 86400
        keep = []
        for ln in lines[-MAX_LINES:]:
            try:
                if json.loads(ln).get("ts", 0) >= cutoff:
                    keep.append(ln)
            except json.JSONDecodeError:
                continue      # a torn write is dropped rather than carried forward
        if len(keep) != len(lines):
            fh.seek(0)
            fh.truncate()
            fh.write("\n".join(keep) + ("\n" if keep else ""))
    return len(keep)


def write(q: str, out: dict, ms: int, limited: bool, lang: str,
          path: pathlib.Path | None = None, page: str | None = None) -> None:
    """Append one line. Never raises: a broken log must not break an answer."""
    p = path or PATH
    try:
        rec = record(q, out, ms, limited, lang, page)
        rec = {k: rec[k] for k in FIELDS}     # the whitelist, enforced at the last moment
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)      # released when the file closes
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if p.stat().st_size > PRUNE_BYTES:
            prune(p)
    except Exception:
        pass


def read(path: pathlib.Path | None = None) -> list[dict]:
    p = path or PATH
    out = []
    try:
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    except OSError:
        pass
    return out
