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
import os
import re

import budget

import numpy as np

EMBED_MODEL = os.environ.get("EMBED_MODEL", "intfloat/multilingual-e5-small")
ANSWER_MODEL = os.environ.get("ANSWER_MODEL", "claude-sonnet-5")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

_model = None


def model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def embed_passages(texts: list[str]) -> np.ndarray:
    vecs = model().encode([f"passage: {t}" for t in texts],
                          normalize_embeddings=True, batch_size=16)
    return np.asarray(vecs, dtype=np.float32)


def embed_query(text: str) -> np.ndarray:
    return np.asarray(model().encode([f"query: {text}"], normalize_embeddings=True)[0],
                      dtype=np.float32)


SYSTEM = """You are the knowledge assistant of an Indonesian organization. You answer
questions STRICTLY from the numbered document excerpts provided — never from
outside knowledge. Rules:
- Answer in the language of the question (Indonesian or English).
- Cite excerpts inline as [1], [2] wherever a claim comes from one.
- If excerpts conflict, say so explicitly and cite both, noting dates/status.
- If a document is marked DICABUT/superseded, prefer the newer one and say so.
- If the excerpts do not contain the answer, say exactly that — do not guess. An
  adjacent topic is not an answer: if the excerpts discuss something near the
  question but not the question, say which and stop.
- Every figure you state must appear in an excerpt. Do not compute, convert or round
  a number into existence; if a total is not stated, say it is not stated.
Return ONLY JSON: {"answer": "<markdown, with [n] citations>",
"citations": [{"n": 1, "chunk_id": <id>, "quote": "<VERBATIM quote copied
character-for-character from that excerpt, max 40 words>"}]}"""


def _normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def _llm(prompt: str, purpose: str = "answer") -> tuple[str, str]:
    """Call the configured provider. Returns (raw_text, provider) — ("", "") if
    no key is available. ANSWER_PROVIDER=claude|gemini forces one; otherwise
    Claude is preferred, Gemini is the fallback.

    Every call is priced before it is made and recorded after, from the provider's
    own usage numbers rather than an estimate. BudgetExceeded propagates: a call that
    cannot be afforded is not made, and the caller says so.
    """
    want = os.environ.get("ANSWER_PROVIDER", "").lower()
    have_claude = bool(os.environ.get("ANTHROPIC_API_KEY"))
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if want not in ("claude", "gemini"):
        want = "claude" if have_claude else ("gemini" if gemini_key else "")

    if want == "claude" and have_claude:
        import anthropic
        budget.check(ANSWER_MODEL, SYSTEM + prompt, 1200, purpose)
        msg = anthropic.Anthropic().messages.create(
            model=ANSWER_MODEL, max_tokens=1200, temperature=0.1, system=SYSTEM,
            messages=[{"role": "user", "content": prompt}])
        u = getattr(msg, "usage", None)
        budget.record(ANSWER_MODEL,
                      getattr(u, "input_tokens", 0) or budget.estimate_tokens(SYSTEM + prompt),
                      getattr(u, "output_tokens", 0) or 0, purpose, estimated=u is None)
        return msg.content[0].text, f"claude ({ANSWER_MODEL})"

    if want == "gemini" and gemini_key:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=gemini_key)
        budget.check(GEMINI_MODEL, SYSTEM + prompt, 1200, purpose)
        resp = client.models.generate_content(
            model=GEMINI_MODEL, contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM, temperature=0.1, max_output_tokens=1200))
        um = getattr(resp, "usage_metadata", None)
        budget.record(GEMINI_MODEL,
                      getattr(um, "prompt_token_count", 0) or budget.estimate_tokens(SYSTEM + prompt),
                      getattr(um, "candidates_token_count", 0) or 0, purpose, estimated=um is None)
        return resp.text or "", f"gemini ({GEMINI_MODEL})"

    return "", ""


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
    raw, provider = _llm(f"EXCERPTS:\n\n{excerpts}\n\nQUESTION: {question}")
    if not raw:
        return {"mode": "retrieval-only",
                "answer": "**Demo mode** — no `ANTHROPIC_API_KEY` or `GEMINI_API_KEY` is "
                          "set, so I can show you exactly *where* the answer lives (right "
                          "panel) but not compose it. Add either key and restart.",
                "citations": [{"n": i + 1, "chunk_id": h["chunk_id"], "quote": "", "verified": False}
                              for i, h in enumerate(hits[:4])]}
    try:
        payload = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except (ValueError, json.JSONDecodeError):
        return {"mode": f"grounded · {provider}", "answer": raw, "citations": []}

    by_id = {h["chunk_id"]: h for h in hits}
    citations = []
    for c in payload.get("citations", []):
        chunk = by_id.get(c.get("chunk_id"))
        quote = c.get("quote", "")
        verified = bool(chunk and quote and _normalize(quote) in _normalize(chunk["text"]))
        citations.append({"n": c.get("n"), "chunk_id": c.get("chunk_id"),
                          "quote": quote, "verified": verified})
    return {"mode": f"grounded · {provider}", "answer": payload.get("answer", ""),
            "citations": citations}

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
"""


def write_sql(question: str, schema: str) -> dict:
    """Ask the model for one read-only query. Returns {sql, reading, provider}."""
    raw, provider = _llm(f"{SQL_RULES}\nSCHEMA:\n\n{schema}\n\nQUESTION: {question}", "sql")
    if not raw:
        return {"sql": None, "reading": "", "provider": ""}
    try:
        payload = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except (ValueError, json.JSONDecodeError):
        return {"sql": None, "reading": raw.strip()[:300], "provider": provider}
    return {"sql": payload.get("sql"), "reading": payload.get("reading", ""),
            "provider": provider}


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
    return any(re.search(rf"\b{re.escape(w.lower())}\b", q)
               for w in vocabulary if len(w) > 2)


# ── guardrails ──────────────────────────────────────────────────────────────────

# Calibrated on this corpus, not guessed. Six answerable questions scored 0.831 to
# 0.882 on their best chunk; seven unrelated ones scored 0.754 to 0.833. A floor at
# 0.81 refuses six of the seven and rejects none of the six.
#
# The seventh — a recipe question — reaches 0.833 because the travel policy discusses
# meal allowances, and no similarity threshold can separate "adjacent topic" from
# "answerable". That case belongs to abstention, not to the floor, and saying so is
# more useful than moving the number until the table looks clean.
RETRIEVAL_FLOOR = float(os.environ.get("PUSTAKA_RETRIEVAL_FLOOR", "0.81"))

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
