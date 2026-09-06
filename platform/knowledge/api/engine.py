"""Embedding + retrieval + grounded answering with verified quotes.

Embeddings run locally (multilingual E5 by default — strong Bahasa Indonesia
support; swap via EMBED_MODEL, e.g. BAAI/bge-m3 for production). Claude only
sees the retrieved excerpts and the question. Every citation must carry a
verbatim quote; the server verifies the quote exists in the cited chunk and
marks it VERIFIED — an unverifiable citation is shown as such, never silently
trusted. If the corpus doesn't contain the answer, the assistant says so.
"""

from __future__ import annotations

import json
import contextvars
import os
import pathlib
import sys
import re
import time

import budget

import numpy as np

EMBED_MODEL = os.environ.get("EMBED_MODEL", "BAAI/bge-m3")
# bge-m3, not multilingual-e5: every e5 size inverts on this corpus (answerable
# questions scoring below unanswerable ones), while bge-m3 separates both
# languages and is smaller in memory than e5-small. e5 stays selectable for
# comparison, which is the only thing it is still good for here.
ANSWER_MODEL = os.environ.get("ANSWER_MODEL", "claude-sonnet-5")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

_model = None


# ── which embedder ──────────────────────────────────────────────────────────────
#
# Two, chosen by EMBED_PROVIDER, because they are good at different things and the
# choice belongs to whoever is being shown the demo.
#
# Measured on this corpus, as the gap between the worst answerable question's score and
# the best unanswerable one's — positive means a usable threshold exists at all:
#
#                            Indonesian    English question
#   multilingual-e5-small      +0.012        -0.022    inverts across languages
#   multilingual-e5-base       -0.029        -0.024    inverts in both
#   gemini-embedding-2         +0.100        +0.091    separates both
#
# The e5 family compresses everything into 0.74-0.89, so a hair of separation is all
# there is; the hosted model spreads the same questions across 0.37-0.64. That range,
# not the parameter count, is the difference — e5-base is larger than e5-small and
# worse. So: hosted by default.
#
# Local stays supported and is the right answer whenever the documents cannot leave
# the machine, which for government and enterprise work is a real requirement rather
# than a preference. It costs retrieval quality, and the meter says so.

# gemini-embedding-2 does NOT batch: a request with fifty inputs returns one
# embedding, which silently truncated the index to 28 vectors before the length
# check existed. 001 batches correctly at the same 3072 dimensions.
HOSTED_EMBED_MODEL = os.environ.get("EMBED_MODEL_HOSTED", "gemini-embedding-001")
EMBED_PROVIDER = os.environ.get("EMBED_PROVIDER", "gemini").lower()
EMBED_BATCH = int(os.environ.get("EMBED_BATCH", "50"))

# The floor is a property of the embedder, not of the corpus: the same question scores
# 0.88 under one model and 0.61 under another. A single number carried across a model
# change would either refuse everything or accept everything.
# The floor is now a pre-filter, not the decision. Its only job is to avoid paying for
# a question with nothing plausible behind it; whether the passages actually answer the
# question is decided by reading them, which is the model's job and not a cosine's.
#
# So these are set BELOW the worst answerable question rather than between the groups —
# a pre-filter that refuses a real question has cost something a model call would have
# recovered. Measured on the live index with gemini-embedding-001:
#
#                answerable      unanswerable
#   Indonesian   0.692 - 0.816   0.599 - 0.669
#   English      0.647 - 0.723   0.551 - 0.602
#
# English sits about 0.07 lower throughout, which is why one number cannot serve both:
# the worst answerable English question (0.647) scores below the best unanswerable
# Indonesian one (0.669). Per language, the ordering holds.
DEFAULT_FLOORS = {"gemini": 0.60, "local": 0.44}
LANGUAGE_FLOOR_OFFSET = {"id": 0.05, "en": 0.0}


def floor_for(question: str) -> float:
    """The pre-filter for this question's language."""
    base = float(os.environ.get("PROVENANCE_RETRIEVAL_FLOOR")
                 or os.environ.get("PUSTAKA_RETRIEVAL_FLOOR")
                 or DEFAULT_FLOORS.get(EMBED_PROVIDER, 0.60))
    return base + LANGUAGE_FLOOR_OFFSET.get(language_of(question), 0.0)


LOCAL_DIMS = {"BAAI/bge-m3": 1024, "intfloat/multilingual-e5-small": 384,
              "intfloat/multilingual-e5-base": 768, "intfloat/multilingual-e5-large": 1024}


def embed_dim() -> int:
    if EMBED_PROVIDER == "gemini":
        return 3072
    return LOCAL_DIMS.get(EMBED_MODEL, 1024)


def model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:      # noqa: F841
            raise RuntimeError(
                f"EMBED_PROVIDER={EMBED_PROVIDER!r} asks for a local embedder, and "
                f"sentence-transformers is not installed. It is an optional extra because "
                f"it pulls torch, transformers and scikit-learn — about 2.5 GB — which a "
                f"host using the default gemini provider never touches. Install it with "
                f"`uv sync --extra local-embed`, or leave EMBED_PROVIDER at 'gemini'."
            ) from None
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


# ── is the embedder actually able to answer? ─────────────────────────────────────────
#
# A RATE LIMIT AND AN EMPTY BALANCE LOOK IDENTICAL TO A RETRY LOOP, and only one of them is
# worth waiting for. On 2026-09-06 the key ran out of credit and every embedding call spent
# six attempts and about seven minutes backing off before failing — a seed run sat there
# silently doing that, and the reader's page said nothing at all. Retrying a refill that is
# not coming is the one thing backoff must not do.
#
# So exhaustion is remembered. The first call to discover it records the reason; every call
# after that fails immediately with the same sentence, until COOL_OFF has passed and one
# probe is allowed through. A top-up therefore recovers on its own, within five minutes,
# with no restart — which matters because the person who tops up is not always the person
# watching the service.
EMBED_COOL_OFF = int(os.environ.get("EMBED_COOL_OFF", "300"))
_EMBED_DOWN: dict = {"since": 0.0, "reason": "", "detail": ""}


def _embed_down(reason: str, detail: str = "") -> None:
    _EMBED_DOWN.update(since=time.time(), reason=reason, detail=detail[:300])
    print(f"[engine] embedder unavailable: {reason} — {detail[:160]}", flush=True)


def _embed_ok_again() -> None:
    if _EMBED_DOWN["since"]:
        print("[engine] embedder recovered", flush=True)
    _EMBED_DOWN.update(since=0.0, reason="", detail="")


def embedder_state() -> dict:
    """What the UI needs to decide whether asking is possible at all."""
    since = _EMBED_DOWN["since"]
    if not since:
        return {"ok": True, "provider": EMBED_PROVIDER, "model": HOSTED_EMBED_MODEL}
    waited = time.time() - since
    return {
        "ok": False,
        "provider": EMBED_PROVIDER,
        "model": HOSTED_EMBED_MODEL,
        "reason": _EMBED_DOWN["reason"],
        "detail": _EMBED_DOWN["detail"],
        "since_s": int(waited),
        # After the cool-off the next real call is allowed through as a probe, so the UI can
        # say "trying again shortly" rather than "broken".
        "retry_in_s": max(0, EMBED_COOL_OFF - int(waited)),
    }


def _embed_blocked() -> str:
    """The reason to refuse right now, or "" when a call may proceed."""
    since = _EMBED_DOWN["since"]
    if not since:
        return ""
    if time.time() - since >= EMBED_COOL_OFF:
        return ""                      # let one through; success clears the state
    return _EMBED_DOWN["detail"] or _EMBED_DOWN["reason"]


# THE ANSWERER GETS THE SAME MEMORY AS THE EMBEDDER, for the same reason: a question needs
# two working things, and either can be down for a while in a way that waiting will not fix.
# The CLI's session allowance runs out and resets at a stated hour; a key is not logged in;
# a provider refuses. None of those improve inside one request, and rediscovering each of
# them per question costs the reader the whole timeout before they are told anything.
ANSWER_COOL_OFF = int(os.environ.get("ANSWER_COOL_OFF", "180"))
_ANSWER_DOWN: dict = {"since": 0.0, "reason": "", "detail": ""}


def _answer_down(reason: str, detail: str = "") -> None:
    _ANSWER_DOWN.update(since=time.time(), reason=reason, detail=detail[:300])
    print(f"[engine] answerer unavailable: {reason} — {detail[:160]}", flush=True)


def _answer_ok_again() -> None:
    if _ANSWER_DOWN["since"]:
        print("[engine] answerer recovered", flush=True)
    _ANSWER_DOWN.update(since=0.0, reason="", detail="")


def answerer_state() -> dict:
    want = os.environ.get("ANSWER_PROVIDER", "").lower() or "auto"
    since = _ANSWER_DOWN["since"]
    if not since:
        return {"ok": True, "provider": want, "model": ANSWER_MODEL}
    waited = time.time() - since
    return {"ok": False, "provider": want, "model": ANSWER_MODEL,
            "reason": _ANSWER_DOWN["reason"], "detail": _ANSWER_DOWN["detail"],
            "since_s": int(waited),
            "retry_in_s": max(0, ANSWER_COOL_OFF - int(waited))}


def _answer_blocked() -> str:
    since = _ANSWER_DOWN["since"]
    if not since:
        return ""
    if time.time() - since >= ANSWER_COOL_OFF:
        return ""
    return _ANSWER_DOWN["detail"] or _ANSWER_DOWN["reason"]


class AnswererUnavailable(RuntimeError):
    """Raised when no model can answer — not logged in, out of session, no key."""


class EmbedderUnavailable(RuntimeError):
    """Raised when embedding cannot happen at all — no credit, no key, no permission."""


class EmbedRequestInvalid(Exception):
    """This particular request was malformed. The embedder itself is fine.

    Kept separate from EmbedderUnavailable on purpose: one is a wall that should stop
    the service and be reported to readers, the other is a bad input that should fail
    one request and leave everyone else's working.
    """


_MALFORMED = re.compile(r"INVALID_ARGUMENT|empty Part|400 Bad Request", re.I)


def _malformed(exc: Exception) -> bool:
    """Did the provider reject the REQUEST rather than the key?"""
    return bool(_MALFORMED.search(str(exc)))



# WHOSE EMBEDDING THIS IS. Indexing the owner's own corpus is deliberately outside the
# session ceiling so retrieval survives a spent answer budget — but the same code path
# serves a stranger's upload, and there the cost has to be counted against something.
# A contextvar rather than a parameter because the purpose has to survive four calls
# down into the batching loop, and every one of those signatures belongs to embedding
# rather than to billing.
_EMBED_PURPOSE: contextvars.ContextVar[str] = contextvars.ContextVar(
    "embed_purpose", default="embed")


def set_embed_purpose(purpose: str) -> None:
    _EMBED_PURPOSE.set(purpose or "embed")


def _gemini_embed(texts: list[str], task: str) -> np.ndarray:
    """Hosted embeddings, batched, with backoff.

    Not passed through budget.check(): retrieval has to keep working after the answer
    budget is spent — showing which passage holds the answer is the part that still has
    value — and blocking the embedder would take retrieval down with it. The calls are
    still recorded, so they remain visible in the meter.
    """
    from google import genai
    from google.genai import types

    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        _embed_down("no key", "EMBED_PROVIDER=gemini but no GEMINI_API_KEY is set")
        raise EmbedderUnavailable("EMBED_PROVIDER=gemini but no GEMINI_API_KEY is set")
    blocked = _embed_blocked()
    if blocked:
        # Fail in milliseconds rather than in minutes. The reason is the one recorded when
        # the wall was first hit, so the reader is told the same thing every time.
        raise EmbedderUnavailable(blocked)
    # Nothing to embed is a caller error, caught here rather than at the provider: the
    # round trip costs a request, returns 400, and used to be indistinguishable from a
    # billing refusal.
    if any(not (t or "").strip() for t in texts):
        raise EmbedRequestInvalid("an empty string cannot be embedded")
    client = genai.Client(api_key=key)
    out: list[list[float]] = []
    for i in range(0, len(texts), EMBED_BATCH):
        part = texts[i:i + EMBED_BATCH]
        for attempt in range(6):
            try:
                r = client.models.embed_content(
                    model=HOSTED_EMBED_MODEL, contents=part,
                    config=types.EmbedContentConfig(task_type=task))
                got = [e.values for e in (r.embeddings or [])]
                # Not every embedding model returns one vector per input. This one
                # returned a single vector for a batch of fifty, and because the caller
                # zipped the result against its inputs, the extra rows were silently
                # dropped: 1,383 chunks became 28 stored vectors and the index looked
                # merely small rather than broken. Insist on the count, and fall back to
                # one request per text when the model will not batch.
                if len(got) != len(part):
                    got = []
                    for one in part:
                        r1 = client.models.embed_content(
                            model=HOSTED_EMBED_MODEL, contents=one,
                            config=types.EmbedContentConfig(task_type=task))
                        e1 = [e.values for e in (r1.embeddings or [])]
                        if len(e1) != 1:
                            raise RuntimeError(
                                f"{HOSTED_EMBED_MODEL} returned {len(e1)} embeddings for "
                                f"one input; cannot index reliably")
                        got.extend(e1)
                out.extend(got)
                budget.record(HOSTED_EMBED_MODEL,
                              budget.estimate_tokens(" ".join(part)), 0,
                              _EMBED_PURPOSE.get())
                _embed_ok_again()
                break
            except EmbedderUnavailable:
                raise
            except Exception as exc:  # noqa: BLE001
                if _malformed(exc):
                    # OUR BUG, NOT THE PROVIDER'S WALL. One request carrying an empty
                    # string reached the API, came back 400 INVALID_ARGUMENT, and was
                    # filed under "provider refused" — which shut the whole demo for
                    # five minutes and told every visitor the embedder had no credit.
                    # It had credit. A request the provider rejects as malformed says
                    # nothing about whether the next well-formed one will work.
                    raise EmbedRequestInvalid(str(exc)[:300]) from exc
                wait = _rate_limited(exc)
                if wait is None:
                    # Not a rate limit: a bad key, a revoked permission, a billing wall.
                    # None of those improve by waiting, and pretending otherwise is what
                    # made an empty balance look like a slow minute.
                    _embed_down("provider refused", str(exc))
                    raise EmbedderUnavailable(str(exc)[:300]) from exc
                time.sleep(min(wait, 20) * (attempt + 1))
        else:
            # SIX BACKOFFS AND STILL REFUSED is not a busy minute. Whatever the provider
            # called it, this key cannot embed right now, and the next caller should be told
            # in milliseconds rather than discovering it over another seven.
            _embed_down("quota exhausted",
                        "The embedding quota for this key is exhausted — six attempts with "
                        "backoff were all refused. If this is a paid key, check the balance; "
                        "if it is free-tier, the per-minute allowance is the limit.")
            raise EmbedderUnavailable(_EMBED_DOWN["detail"])
    if len(out) != len(texts):
        raise RuntimeError(f"embedded {len(out)} of {len(texts)} texts — refusing to "
                           f"return a partial result that a caller would zip and truncate")
    a = np.asarray(out, dtype=np.float32)
    return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)


def embed_passages(texts: list[str]) -> np.ndarray:
    if not texts:
        return np.zeros((0, embed_dim()), dtype=np.float32)
    if EMBED_PROVIDER == "gemini":
        return _gemini_embed(texts, "RETRIEVAL_DOCUMENT")
    vecs = model().encode([f"passage: {t}" for t in texts],
                          normalize_embeddings=True, batch_size=16)
    return np.asarray(vecs, dtype=np.float32)


def embed_query(text: str) -> np.ndarray:
    if EMBED_PROVIDER == "gemini":
        return _gemini_embed([text], "RETRIEVAL_QUERY")[0]
    return np.asarray(model().encode([f"query: {text}"], normalize_embeddings=True)[0],
                      dtype=np.float32)


SYSTEM = """You are the knowledge assistant of an Indonesian organization. You answer
questions STRICTLY from the numbered document excerpts provided — never from
outside knowledge. Rules:
- Answer in the language the question was asked in, whatever that language is. The
  documents are frequently in a different language from the question, and the
  interface being in English does not make English the answer language. A quoted
  citation stays in its original wording; the prose around it follows the question.
- Cite excerpts inline as [1], [2] wherever a claim comes from one.
- If excerpts conflict, say so explicitly and cite both, noting dates/status.
- If a document is marked DICABUT/superseded, prefer the newer one and say so.
- Judge first whether these excerpts can answer the question at all, and report that
  judgement in "relevant". A similarity score can only tell that a passage is nearby;
  whether it actually addresses the question is a reading task, and it is yours.
  Set "relevant": false when the excerpts are about an adjacent matter, a different
  policy, a different entity, or a different period than the question asks about —
  even when they are plainly on the same broad subject. The library not covering a
  topic is a normal outcome and saying so is the correct answer, not a failure.
  When "relevant" is false, put in "answer" what the excerpts DO cover and how it
  differs from what was asked, and leave "citations" empty.
- If the excerpts do not contain the answer, say exactly that — do not guess. An
  adjacent topic is not an answer: if the excerpts discuss something near the
  question but not the question, say which and stop.
- Every figure you state must appear in an excerpt. Do not compute, convert or round
  a number into existence; if a total is not stated, say it is not stated.
Return ONLY JSON: {"relevant": true|false,
"answer": "<markdown, with [n] citations when relevant>",
"citations": [{"n": 1, "chunk_id": <id>, "quote": "<VERBATIM quote copied
character-for-character from that excerpt, max 40 words>"}]}"""


class ProviderBusy(Exception):
    """The provider refused for rate reasons. Carries how long to wait, when it says.

    The free tier allows 15 requests per minute for this model. Reaching it was
    surfacing as an unhandled 500, which tells the reader nothing and looks like a
    fault in the demo rather than a quota that resets in under a minute.
    """

    def __init__(self, message: str, retry_after: float = 0.0):
        super().__init__(message)
        self.retry_after = retry_after


def _rate_limited(exc: Exception) -> float | None:
    """Seconds to wait if this exception is a rate limit, else None."""
    text = str(exc)
    if "429" not in text and "RESOURCE_EXHAUSTED" not in text and "rate_limit" not in text:
        return None
    m = re.search(r"retry in ([0-9.]+)s", text, re.I) or \
        re.search(r"'retryDelay': '([0-9.]+)s'", text) or \
        re.search(r"retryDelay\"?:\s*\"?([0-9.]+)s", text)
    return float(m.group(1)) if m else 30.0



def _neighbour_text(chunk_id: int) -> str:
    """The cited chunk with the passage either side of it, in document order.

    WHERE WE CUT THE DOCUMENT IS OUR ARTEFACT, NOT THE DOCUMENT'S. A model given
    consecutive excerpts reads them as continuous prose, because they are, and quotes a
    sentence that begins in one and ends in the next. "Ketentuan lebih lanjut mengenai
    tata cara pengenaan sanksi administratif ... diatur dalam Peraturan Pemerintah"
    starts before the chunk it was cited against and finishes inside it. Calling that
    unverified blames the model for a boundary we chose.

    Only the immediate neighbours, and only within the same document: two chunks apart
    is a different passage, and the next document is not evidence for this one.
    """
    try:
        import store
        con = store.connect()
        try:
            row = con.execute("SELECT doc_id FROM chunks WHERE id = ?",
                              (chunk_id,)).fetchone()
            if not row:
                return ""
            rows = con.execute(
                "SELECT text FROM chunks WHERE doc_id = ? AND id BETWEEN ? AND ? "
                "ORDER BY id", (row["doc_id"], chunk_id - 1, chunk_id + 1)).fetchall()
        finally:
            con.close()
    except Exception:                                    # noqa: BLE001
        return ""
    return "\n".join(r["text"] or "" for r in rows)


def _quote_verifies(quote: str, text: str) -> bool:
    """Does this quotation actually appear in the chunk it cites?

    WHITESPACE IS NOT EVIDENCE, and in a PDF it is not even reliable. pymupdf extracts this
    corpus with words glued together — "dendaadministratif", "dan/ataud.", "DataPribadi" —
    in 44 of 1,383 chunks, and 1,359 of those chunks come from PDFs. A model quoting such a
    passage correctly writes it the way a human reads it, with the spaces, and the check
    then says the quotation is unverified. That happened twice in one campaign, on the
    maximum-fine article of UU 27/2022, to answers whose facts were exactly right.

    An unverified flag on a true quotation is the worst outcome this mechanism can produce:
    it teaches a reader to distrust the marks that are working. So the comparison falls back
    to ignoring whitespace entirely. It cannot admit a paraphrase — the characters still
    have to be the same characters, in the same order — it only stops punishing a quotation
    for spaces the extractor lost.
    """
    if not quote or not text:
        return False
    if _contains(quote, text):
        return True
    # AN ELIDED QUOTATION IS STILL A QUOTATION. Quoting a statute means quoting the
    # operative words and dropping the cross-reference in the middle, which is what the
    # model did on Pasal 67: "mengunglapkan Data Pribadi yang bukan miliknya ... dipidana
    # dengan pidana penjara paling lama 4 (empat) tahun" elides "sebagaimana dimaksud
    # dalam Pasal 65 ayat (2)" and marks the elision. Both ends are verbatim. A substring
    # test can only call that unverified, and it did — three times in one campaign, on
    # answers whose facts were right.
    #
    # This does not admit a paraphrase and does not let the model stitch unrelated
    # sentences together: every fragment must appear verbatim AND in the order the quote
    # puts them, so the elision can shorten the passage and never reorder or invent it.
    parts = [f for f in ELISION.split(quote) if len(f.strip(" .,;:—-")) >= 12]
    if len(parts) < 2:
        return False
    at = 0
    for f in parts:
        found = _find_from(f, text, at)
        if found < 0:
            return False
        at = found + 1
    return True


ELISION = re.compile(r"\s*(?:\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…|\(\s*dst\.?\s*\))\s*")


def _contains(needle: str, hay: str) -> bool:
    """Verbatim, ignoring only whitespace — which a PDF extractor loses, not the model."""
    if _normalize(needle) in _normalize(hay):
        return True
    squash = re.compile(r"\s+")
    return squash.sub("", needle).lower() in squash.sub("", hay).lower()


def _find_from(needle: str, hay: str, start: int) -> int:
    """Where `needle` next appears at or after `start`, whitespace ignored, or -1."""
    squash = re.compile(r"\s+")
    n = squash.sub("", needle).lower()
    h = squash.sub("", hay).lower()
    if not n:
        return -1
    return h.find(n, start)


def _normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def _llm(prompt: str, purpose: str = "answer", system: str | None = None) -> tuple[str, str]:
    """Call the configured provider. Returns (raw_text, provider) — ("", "") if
    no key is available. ANSWER_PROVIDER=claude|gemini forces one; otherwise
    Claude is preferred, Gemini is the fallback.

    Every call is priced before it is made and recorded after, from the provider's
    own usage numbers rather than an estimate. BudgetExceeded propagates: a call that
    cannot be afforded is not made, and the caller says so.

    `system` must be passed by any caller that is not answering from documents. The
    document prompt demands {answer, citations} and forbids anything outside the
    excerpts; sending it alongside a request for SQL produced a document-shaped reply
    with no query in it, and the question fell silently back to the prose path.
    """
    sys_prompt = SYSTEM if system is None else system
    try:
        return _llm_call(prompt, purpose, sys_prompt)
    except budget.BudgetExceeded:
        raise
    except Exception as exc:                      # noqa: BLE001 - provider-agnostic
        wait = _rate_limited(exc)
        if wait is None:
            raise
        raise ProviderBusy(
            f"The model provider is rate-limiting this key: the free tier allows a "
            f"small number of requests per minute. Try again in about "
            f"{wait:.0f} second(s). Retrieval still works in the meantime.", wait) from exc


# ── the author's own subscription, via the Claude CLI ────────────────────────────────
#
# WHY A THIRD PROVIDER. Answering here has been Claude-API-or-Gemini, and the API key has no
# credit, so in practice every answer came from Gemini while Gemini's real job on this
# service is embeddings. The author wants to judge the assistant on Sonnet without buying
# credit to do it, which is exactly what the site assistant already does: `claude -p` on the
# holder's own subscription.
#
# THE MODULE IS REUSED, NOT REWRITTEN. platform/assistant/api/claude_cli.py already handles
# the timeout, the single-slot semaphore, the empty working directory, stripping
# ANTHROPIC_API_KEY out of the child so a key in .env cannot silently turn a subscription
# answer into a billed one, and reading the CLI's error envelope for the sentence a human
# should see. A second copy of that would be a second thing to get wrong.
#
# AND IT NEVER ANSWERS A STRANGER. A Claude subscription is licensed for interactive use by
# its holder, not as a backend for a website's visitors. nginx already restricts /api/ to
# 127.0.0.1, but nginx is one config file away from not doing that, so the rule is enforced
# here too: the CLI provider refuses unless the request arrived from this machine.
_LOCAL_REQUEST: "contextvars.ContextVar[bool]" = contextvars.ContextVar(
    "knowledge_local_request", default=False)


def set_local_request(is_local: bool) -> None:
    """Called once per request by main.py's middleware."""
    _LOCAL_REQUEST.set(bool(is_local))


def _claude_cli():
    """The site assistant's CLI module, imported by path. None if it is not reachable."""
    global _CLI
    if _CLI is not None:
        return _CLI or None
    here = pathlib.Path(__file__).resolve().parent
    cand = here.parent.parent / "assistant" / "api"
    try:
        if str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
        import claude_cli as _mod
        _CLI = _mod
    except Exception:                                  # noqa: BLE001
        _CLI = False
    return _CLI or None


_CLI = None


def cli_available() -> bool:
    mod = _claude_cli()
    return bool(mod and mod.available())


def _llm_call(prompt: str, purpose: str, sys_prompt: str) -> tuple[str, str]:
    want = os.environ.get("ANSWER_PROVIDER", "").lower().replace("_", "-")
    have_claude = bool(os.environ.get("ANTHROPIC_API_KEY"))
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if want in ("cli", "claude-cli"):
        want = "cli"
    elif want not in ("claude", "gemini"):
        want = "claude" if have_claude else ("gemini" if gemini_key else "")

    if want == "cli":
        mod = _claude_cli()
        if not _LOCAL_REQUEST.get():
            # Not an error the reader should meet: fall through to a provider that is
            # licensed to answer them.
            want = "claude" if have_claude else ("gemini" if gemini_key else "")
        elif mod is None or not mod.available():
            want = "claude" if have_claude else ("gemini" if gemini_key else "")
        else:
            model = os.environ.get("CLAUDE_MODEL", "sonnet")
            # NOT budget.check()ed, deliberately. The budget guards CREDIT, and this call
            # spends none — it is the author's subscription. Recording it keeps the meter
            # honest about what the same answer would have cost; blocking on it would stop
            # the author testing because of money nobody spent.
            blocked = _answer_blocked()
            if blocked:
                raise AnswererUnavailable(blocked)
            got = mod.run(prompt, model=model, system=sys_prompt)
            if got.get("error") or not got.get("text"):
                detail = str(got.get("error") or "the CLI returned no text")[:300]
                # rate_limited is the CLI's own word for "this session's allowance is gone,
                # and here is when it comes back" — which is worth repeating verbatim,
                # because it names an hour and a reader can act on it.
                _answer_down("session limit" if got.get("rate_limited") else "cli refused",
                             detail)
                raise AnswererUnavailable(detail)
            _answer_ok_again()
            # CACHED INPUT IS STILL INPUT. The CLI reports input_tokens and
            # cache_read_input_tokens separately, and recording only the first made 58
            # answers look like 128 input tokens in total — two per call, which is not a
            # prompt, it is what is left after the cache is accounted elsewhere. The
            # equivalent figure is meant to answer "what would this have cost through the
            # API", and a cache read does cost something there, so it is counted.
            #
            # At the plain input rate rather than the cheaper cached one, which overstates
            # slightly. That is the safe direction for a number a ceiling is read from: an
            # understated meter is the one that lets a bill arrive unannounced.
            tokens_in = int(got.get("in") or 0) + int(got.get("cache_read") or 0)
            budget.record(ANSWER_MODEL, tokens_in, int(got.get("out") or 0),
                          purpose + " · cli", estimated=not got.get("in"),
                          billed=False)      # the subscription, not the credit
            return got["text"], f"claude cli ({got.get('model') or model})"

    if want == "claude" and have_claude:
        import anthropic
        budget.check(ANSWER_MODEL, sys_prompt + prompt, 1200, purpose)
        msg = anthropic.Anthropic().messages.create(
            model=ANSWER_MODEL, max_tokens=1200, temperature=0.1, system=sys_prompt,
            messages=[{"role": "user", "content": prompt}])
        u = getattr(msg, "usage", None)
        budget.record(ANSWER_MODEL,
                      getattr(u, "input_tokens", 0) or budget.estimate_tokens(sys_prompt + prompt),
                      getattr(u, "output_tokens", 0) or 0, purpose, estimated=u is None)
        return msg.content[0].text, f"claude ({ANSWER_MODEL})"

    if want == "gemini" and gemini_key:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=gemini_key)
        budget.check(GEMINI_MODEL, sys_prompt + prompt, 1200, purpose)
        resp = client.models.generate_content(
            model=GEMINI_MODEL, contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=sys_prompt, temperature=0.1, max_output_tokens=1200))
        um = getattr(resp, "usage_metadata", None)
        budget.record(GEMINI_MODEL,
                      getattr(um, "prompt_token_count", 0) or budget.estimate_tokens(sys_prompt + prompt),
                      getattr(um, "candidates_token_count", 0) or 0, purpose, estimated=um is None)
        return resp.text or "", f"gemini ({GEMINI_MODEL})"

    return "", ""




def library_status() -> str:
    """One line per document: what it is, and whether it is still in force.

    WHY THE MODEL NEEDS THIS AND RETRIEVAL CANNOT SUPPLY IT. Which document supersedes
    which is recorded in the library, not written inside any passage — "DICABUT oleh SK
    03/2026" is a property OF the document, and no chunk of its text says it. So
    "apakah ada aturan yang saling bertentangan di perpustakaan ini?" retrieved five
    perfectly relevant passages, none of which discussed conflicts, and the model
    correctly reported that the excerpts did not answer the question. The excerpts were
    the wrong evidence, and the right evidence was one table away.

    Small enough to send every time — nine documents, about 150 tokens — and it makes
    every answer better at saying which rule is the current one, not only the answers to
    questions about supersession.
    """
    try:
        import store                       # local: store has no need of this module
        con = store.connect()
        rows = con.execute(
            "SELECT title, kind, note FROM docs ORDER BY kind, title").fetchall()
        con.close()
    except Exception:                                  # noqa: BLE001
        return ""
    if not rows:
        return ""
    lines = []
    for r in rows:
        note = (r["note"] or "").strip()
        st = doc_status(note)
        mark = {"revoked": "NO LONGER IN FORCE",
                "amended": "PARTLY SUPERSEDED"}.get(st, "in force")
        lines.append(f"- {r['title']} — {mark}" + (f" · {note}" if note else ""))
    return ("LIBRARY (context only — these lines are catalogue records, not passages: "
            "do not quote them and do not cite them):\n" + "\n".join(lines))


def _parse_contract(raw: str) -> dict | None:
    """The model's JSON object, or None if it cannot be read even generously.

    Three shapes seen from a model that is otherwise doing the right thing: the object
    wrapped in a markdown fence, prose either side of it, and — the common one — an
    unescaped quotation mark inside an Indonesian answer string, where the model quotes
    a document inside the value it is writing.
    """
    txt = (raw or "").strip()
    if not txt:
        return None
    fence = re.search(r"```(?:json)?\s*(.+?)```", txt, re.S)
    if fence:
        txt = fence.group(1).strip()
    try:
        start, end = txt.index("{"), txt.rindex("}") + 1
    except ValueError:
        return None
    body = txt[start:end]
    try:
        got = json.loads(body)
        return got if isinstance(got, dict) else None
    except (ValueError, json.JSONDecodeError):
        pass
    # LAST RESORT, AND ONLY FOR THE FIELDS THAT MATTER. Pulling the answer text out with
    # a regex is not parsing and is not pretended to be: it recovers the prose and the
    # verdict, and deliberately recovers NO citations — an answer whose citations could
    # not be read must not be shown as though its quotes had been checked.
    m = re.search(r'"answer"\s*:\s*"(.*?)"\s*[,}]\s*(?:"|$)', body, re.S)
    if not m:
        return None
    text = m.group(1).replace('\\n', "\n").replace('\\"', '"').strip()
    if len(text) < 40:
        return None
    rel = re.search(r'"relevant"\s*:\s*(true|false)', body, re.I)
    return {"answer": text, "citations": [],
            "relevant": (rel.group(1).lower() == "true") if rel else None,
            "repaired": True}


def answer(question: str, hits: list[dict]) -> dict:
    """hits: [{chunk_id, doc_title, page, pasal, heading, text, score}]"""
    def _tag(h: dict) -> str:
        st = h.get("status") or doc_status(h.get("doc_note", ""))
        if st == "revoked":
            return "  [!! REVOKED — do not answer from this as if current]"
        if st == "amended":
            return "  [!! PARTLY AMENDED — check against the amending document]"
        return ""

    excerpts = "\n\n".join(
        f"[{i+1}] (chunk_id={h['chunk_id']}) {h['doc_title']}"
        f"{' · ' + h['pasal'] if h['pasal'] else ''}"
        f"{' · p.' + str(h['page']) if h['page'] else ''}"
        f"{' · ' + h['heading'] if h['heading'] else ''}"
        f"{_tag(h)}"
        f"{('  [' + h['doc_note'] + ']') if h.get('doc_note') else ''}\n{h['text']}"
        for i, h in enumerate(hits))
    # Naming the language outright, rather than trusting "answer in the language of
    # the question". A small model reads Indonesian excerpts and answers in Indonesian
    # however the rule is phrased; being told "Write your answer in English." is the
    # instruction it actually follows.
    # In the system prompt, not appended to the content. Asked at the end of a long
    # excerpt block, a small model follows the language of what it just read; stated as
    # a rule it obeys it. The excerpts are usually in the other language, so this is
    # the difference between an English question getting an English answer or not.
    want = {"id": "Indonesian", "en": "English"}[language_of(question)]
    lang_rule = (f"\n\nANSWER LANGUAGE: {want}. The question was asked in {want}, so the "
                 f"answer must be written in {want}, however the excerpts are written. "
                 f"Quoted citations stay verbatim in their original language.")
    _lib = library_status()
    _prompt = (f"EXCERPTS:\n\n{excerpts}\n\n"
               + (f"{_lib}\n\n" if _lib else "")
               + f"QUESTION: {question}")
    raw, provider = _llm(_prompt, system=SYSTEM + lang_rule)
    if not raw:
        return {"mode": "retrieval-only",
                "answer": "**Demo mode** — no `ANTHROPIC_API_KEY` or `GEMINI_API_KEY` is "
                          "set, so I can show you exactly *where* the answer lives (right "
                          "panel) but not compose it. Add either key and restart.",
                "citations": [{"n": i + 1, "chunk_id": h["chunk_id"], "quote": "", "verified": False}
                              for i, h in enumerate(hits[:4])]}
    payload = _parse_contract(raw)
    if payload is None:
        # ONE RETRY, BECAUSE THIS IS A FORMATTING SLIP AND NOT A JUDGEMENT. Three of
        # fifty answers in the last campaign came back unreadable and were thrown away
        # whole — including "Is remote work allowed?", which this library answers
        # plainly in SK Direksi 03/2026. The usual cause is an unescaped quotation mark
        # inside an Indonesian answer string, which the same model gets right on a
        # second pass when told what went wrong.
        raw2, provider2 = _llm(
            _prompt,
            system=SYSTEM + lang_rule + (
                "\n\nYour previous reply could not be parsed as JSON. Return ONE JSON "
                "object and nothing else — no prose before or after it, no markdown "
                "fence. Escape every quotation mark, backslash and newline that appears "
                "inside a string value."))
        if raw2:
            payload = _parse_contract(raw2)
            if payload is not None:
                provider = provider2 or provider
    if payload is None:
        # Output that does not parse has no verdict and no citations, so nothing about
        # it has been checked. Returning the raw text as an answer was failing in the
        # wrong direction for a system whose whole claim is that it declines rather
        # than guesses — and this model has been observed skipping contract fields.
        return {"mode": "declined · unverifiable response", "engine": provider,
                "answer": "The model's reply could not be read as a grounded answer, so "
                          "it is not being shown. Nothing about it was verified against "
                          "the documents. Asking again usually resolves it.",
                "relevant": False, "citations": [], "unparsed": raw[:400]}

    if payload.get("repaired"):
        # RECOVERED PROSE, UNREADABLE CITATIONS. The answer survived; the list of quotes
        # did not, so nothing here has been checked against a chunk and the mode says so
        # rather than letting it stand beside answers that were. Better than telling a
        # reader the library does not cover what it plainly covers, and honest about
        # which of the two kinds of answer this is.
        return {"mode": "answered · citations could not be read", "engine": provider,
                "answer": payload.get("answer", ""), "relevant": True,
                "unverified": True, "citations": []}

    by_id = {h["chunk_id"]: h for h in hits}
    citations = []
    for c in payload.get("citations", []):
        chunk = by_id.get(c.get("chunk_id"))
        quote = c.get("quote", "")
        verified = _quote_verifies(quote, chunk["text"] if chunk else "")
        if not verified and chunk and quote:
            # One more chance, against the passage either side: a sentence our chunker
            # cut in half is still a sentence the document contains.
            verified = _quote_verifies(quote, _neighbour_text(c.get("chunk_id")))
        citations.append({"n": c.get("n"), "chunk_id": c.get("chunk_id"),
                          "quote": quote, "verified": verified})
    # The verdict is one signal and a verified quote is another; requiring at least
    # one of them means a model that ignores the "relevant" field is judged on whether
    # it could actually point at the text. Defaulting a missing field to true meant an
    # answer with no verdict and no verifiable citation was presented as grounded.
    verdict = payload.get("relevant")
    if verdict is None:
        verdict = any(c["verified"] for c in citations)
        contract = "verdict absent, judged on citations"
    else:
        verdict = bool(verdict)
        contract = "ok"
    return {"mode": "grounded", "engine": provider, "answer": payload.get("answer", ""),
            "relevant": verdict, "contract": contract,
            "citations": citations}

# WHY `engine` IS SEPARATE FROM `mode`. mode is reader-facing: it says what kind of
# answer this is — grounded, tabular, declined — and a reader can act on that. The
# provider string ("claude cli (claude-sonnet-5)") is operator detail; it stayed useful
# in the JSON and the logs and stopped being stamped under every answer on screen.

# ── tabular questions: write SQL, run it, and let the query be the citation ──────

SQL_RULES = """You write one DuckDB SQL query to answer a question about the tables below.

Rules:
- Output ONLY a JSON object: {"sql": "...", "reading": "one sentence on what the query returns"}
- One SELECT (a leading WITH is fine). Never write, create, drop or attach anything.
- Quote every identifier with double quotes, exactly as spelled in the schema.
- Prefer an aggregate over dumping rows when the question asks for a total, an
  average, a count, a maximum or a ranking.
- If the question cannot be answered from these columns, return
  {"sql": null, "reading": "why not"} — do not guess a column into existence.

If a RULES section is present, it is quoted from the organisation's own documents and
outranks any threshold in the question:
- Apply a limit exactly as written, including every condition attached to it. A ceiling
  that differs by grade, city class or category is several conditions, not an average:
  express it with CASE or with one clause per tier, never one flat number for everyone.
- Add the fields that let a reader check the verdict — the tier the row falls in and the
  limit that applied to it — rather than only the rows that failed.
- Name the rule you used in "rule_used", quoting the clause. If the rules do not in fact
  settle the question, say so there and answer from the columns alone.
"""


def write_sql(question: str, schema: str, rules: str = "") -> dict:
    """Ask the model for one read-only query. Returns {sql, reading, rule_used, provider}.

    `rules` carries passages retrieved from the documents. A threshold an organisation
    cares about usually lives in a policy, not in a column: the per diem ceiling is
    650.000 for a general manager and 450.000 for everyone else, and a query that knows
    only the table applies one of those numbers to both — flagging compliant claims and
    clearing real breaches. Handing the clause to the query writer is what makes the
    answer about the policy rather than about a number someone typed in the question.
    """
    block = f"RULES (quoted from the documents):\n\n{rules}\n\n" if rules else ""
    raw, provider = _llm(f"{block}SCHEMA:\n\n{schema}\n\nQUESTION: {question}", "sql",
                         system=SQL_RULES)
    if not raw:
        return {"sql": None, "reading": "", "rule_used": "", "provider": ""}
    try:
        payload = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except (ValueError, json.JSONDecodeError):
        return {"sql": None, "reading": raw.strip()[:300], "rule_used": "",
                "provider": provider}
    return {"sql": payload.get("sql"), "reading": payload.get("reading", ""),
            "rule_used": payload.get("rule_used", ""), "provider": provider}


# ── cross-language retrieval ────────────────────────────────────────────────────
#
# The floor exists to refuse weak context, and it was calibrated on Indonesian
# questions against an Indonesian corpus, where answerable questions bottom out at
# 0.813 and unanswerable ones top out at 0.800. Ask the same questions in English and
# the two groups invert: answerable 0.778, unanswerable 0.800. No threshold separates
# them, so lowering the floor for English would not be a looser rule — it would be no
# rule at all.
#
# What is missing is not a number but a shared language. So the question is also asked
# in the corpus's language, purely for retrieval; the answer is still written in the
# language the user used. Cheap: one short completion, cached, and skipped entirely
# when the languages already match.

STOPWORDS = {
    "id": {"yang", "dan", "untuk", "dengan", "tidak", "pada", "adalah", "dari", "ini",
           "itu", "atau", "jika", "berapa", "apa", "siapa", "bagaimana", "boleh",
           "harus", "dalam", "akan", "sudah", "bisa", "dapat", "ke", "di"},
    "en": {"the", "and", "for", "with", "not", "is", "are", "from", "this", "that",
           "or", "if", "how", "what", "who", "many", "much", "must", "can", "may",
           "in", "to", "of", "a", "an", "does", "do"},
}


def language_of(text: str) -> str:
    """id or en, by stopword count. Deliberately crude: the only decision it drives is
    whether to spend a translation call, and both branches stay correct either way."""
    words = set(re.findall(r"[a-z]+", (text or "").lower()))
    score = {k: len(words & sw) for k, sw in STOPWORDS.items()}
    if score["id"] == score["en"]:
        return "id" if re.search(r"\b(per diem|pasal|cuti|klaim|jabatan)\b", (text or "").lower()) else "en"
    return max(score, key=score.get)


TABLE_WORDS = re.compile(
    r"\b(how many|how much|total|sum|average|avg|mean|median|count|per |by |"
    r"largest|smallest|highest|lowest|top |bottom |rank|most|least|trend|"
    r"between|greater|less than|more than|berapa|jumlah|rata-rata|total|"
    r"tertinggi|terendah|terbanyak)\b", re.I)


def looks_tabular(question: str, vocabulary: list[str] | None = None) -> bool:
    """Cheap router for when no model key is available to do it properly.

    Aggregate words alone are not enough evidence. "Berapa hari cuti?" is a policy
    question in a handbook and contains "berapa"; sending it to SQL means the document
    is never searched. So a table is only preferred when the question also names
    something that exists in one — a table or a column.

    With a model key the router should be the model, since a reader cannot be expected
    to know which of the two their question needs.
    """
    q = (question or "").lower()
    if not TABLE_WORDS.search(q):
        return False
    if vocabulary is None:
        return True
    # Match on words, not on whole entries. A table titled "Klaim Perjalanan 2026
    # (travel claims)" contributes the words travel and claims, so an English question
    # about claims finds it; comparing the entire title against the question never
    # matched anything, and every English question about a loaded table was routed to
    # the documents instead.
    words = set()
    for entry in vocabulary or []:
        for w in re.findall(r"[a-z_]{3,}", str(entry).lower()):
            words.add(w)
    STOP = {"dan", "yang", "the", "and", "for", "per", "dari", "data", "tahun"}
    return any(re.search(rf"\b{re.escape(w)}\b", q) for w in words - STOP)


# ── guardrails ──────────────────────────────────────────────────────────────────

# Calibrated on this corpus, not guessed. Six answerable questions scored 0.831 to
# 0.882 on their best chunk; seven unrelated ones scored 0.754 to 0.833. A floor at
# 0.81 refuses six of the seven and rejects none of the six.
#
# The seventh — a recipe question — reaches 0.833 because the travel policy discusses
# meal allowances, and no similarity threshold can separate "adjacent topic" from
# "answerable". That case belongs to abstention, not to the floor, and saying so is
# more useful than moving the number until the table looks clean.
# Kept as the language-neutral base so anything still reading it sees a sane value;
# floor_for() is what the endpoints use, because the floor depends on the language.
RETRIEVAL_FLOOR = float(os.environ.get("PROVENANCE_RETRIEVAL_FLOOR")
                        or os.environ.get("PUSTAKA_RETRIEVAL_FLOOR")
                        or DEFAULT_FLOORS.get(EMBED_PROVIDER, 0.60))

NUMBER = re.compile(r"\d[\d.,]*")


def _numeric_forms(text: str) -> set[str]:
    """Every way a number in this text might be written, reduced to a comparable key.

    'Rp 1.200.000', '1,200,000' and '1200000' are the same figure; a guardrail that
    misses that would flag correct numbers and be turned off within a day.
    """
    out: set[str] = set()
    for m in NUMBER.finditer(text or ""):
        raw = m.group(0).strip(".,")
        if not raw:
            continue
        digits = re.sub(r"[.,]", "", raw)
        if digits:
            out.add(digits.lstrip("0") or "0")
        # and the decimal reading, under either convention
        for dec in (raw.replace(".", "").replace(",", "."), raw.replace(",", "")):
            try:
                v = float(dec)
            except ValueError:
                continue
            out.add(f"{v:g}")
    return out


def unsupported_numbers(answer: str, hits: list[dict]) -> list[str]:
    """Figures in the answer that appear in none of the passages behind it.

    Flagged rather than blocked: a model may legitimately derive one figure from
    another, and refusing that would be wrong. But an unsourced number is the most
    expensive kind of mistake here, so it is never left unmarked.
    """
    source = set()
    for h in hits:
        source |= _numeric_forms(h.get("text", ""))
    bad = []
    for m in NUMBER.finditer(answer or ""):
        raw = m.group(0).strip(".,")
        if not raw or len(re.sub(r"[.,]", "", raw)) <= 1:
            continue                       # single digits are list markers far more often
        if not (_numeric_forms(raw) & source):
            bad.append(raw)
    return list(dict.fromkeys(bad))


REVOKED = re.compile(r"\b(dicabut|dibatalkan|tidak\s+berlaku|revoked|superseded)\b", re.I)
AMENDED = re.compile(r"\b(direvisi|diubah|sebagian\s+direvisi|amended|revised)\b", re.I)


def doc_status(note: str) -> str:
    """current | amended | revoked, read from the note the library already carries."""
    if REVOKED.search(note or ""):
        return "revoked"
    if AMENDED.search(note or ""):
        return "amended"
    return "current"


# Measured on this corpus, and the reason a status penalty exists at all: a superseded
# document outranks the one that replaced it, on both of the corpus's revision pairs.
#
#   "ketentuan kerja dari rumah"  revoked SK 12/2024  0.861  >  current SK 03/2026  0.848
#   "cuti dibawa ke tahun depan"  amended Memo 041/25 0.892  >  revising Memo 009/26 0.880
#
# It is structural rather than bad luck: the superseded document is the full policy and
# matches the question closely, while its replacement is written as an amendment and
# reads narrower. Similarity therefore favours the obsolete text, every time.
#
# Recency of upload would be the wrong correction — it is the date a file arrived, not
# the date a rule took effect, so re-uploading an old policy would promote it. Status is
# the real signal and it is already known, so it is what gets used. The penalties are
# the smallest that reorder both pairs above.
STATUS_PENALTY = {"revoked": 0.05, "amended": 0.02, "current": 0.0}


def rank_hits(hits: list[dict]) -> list[dict]:
    """Order by similarity, demoted by how far out of date a document is.

    The similarity score is left untouched for display — a reader should see that the
    revoked document did match well, and that it was set aside deliberately.
    """
    for h in hits:
        h["rank_score"] = round(
            h["score"] - STATUS_PENALTY.get(h.get("status", "current"), 0.0), 4)
    return sorted(hits, key=lambda h: -h["rank_score"])
