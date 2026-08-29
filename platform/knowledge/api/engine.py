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
- If the excerpts do not contain the answer, say exactly that — do not guess.
Return ONLY JSON: {"answer": "<markdown, with [n] citations>",
"citations": [{"n": 1, "chunk_id": <id>, "quote": "<VERBATIM quote copied
character-for-character from that excerpt, max 40 words>"}]}"""


def _normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def _llm(prompt: str) -> tuple[str, str]:
    """Call the configured provider. Returns (raw_text, provider) — ("", "") if
    no key is available. ANSWER_PROVIDER=claude|gemini forces one; otherwise
    Claude is preferred, Gemini is the fallback."""
    want = os.environ.get("ANSWER_PROVIDER", "").lower()
    have_claude = bool(os.environ.get("ANTHROPIC_API_KEY"))
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if want not in ("claude", "gemini"):
        want = "claude" if have_claude else ("gemini" if gemini_key else "")

    if want == "claude" and have_claude:
        import anthropic
        msg = anthropic.Anthropic().messages.create(
            model=ANSWER_MODEL, max_tokens=1200, temperature=0.1, system=SYSTEM,
            messages=[{"role": "user", "content": prompt}])
        return msg.content[0].text, f"claude ({ANSWER_MODEL})"

    if want == "gemini" and gemini_key:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=gemini_key)
        resp = client.models.generate_content(
            model=GEMINI_MODEL, contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM, temperature=0.1, max_output_tokens=1200))
        return resp.text or "", f"gemini ({GEMINI_MODEL})"

    return "", ""


def answer(question: str, hits: list[dict]) -> dict:
    """hits: [{chunk_id, doc_title, page, pasal, heading, text, score}]"""
    excerpts = "\n\n".join(
        f"[{i+1}] (chunk_id={h['chunk_id']}) {h['doc_title']}"
        f"{' · ' + h['pasal'] if h['pasal'] else ''}"
        f"{' · p.' + str(h['page']) if h['page'] else ''}"
        f"{' · ' + h['heading'] if h['heading'] else ''}\n{h['text']}"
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
