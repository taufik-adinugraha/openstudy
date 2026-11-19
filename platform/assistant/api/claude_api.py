#!/usr/bin/env python3
"""The Anthropic Messages API, behind the same contract as claude_cli.

WHY A SECOND ROUTE RATHER THAN A REPLACEMENT. The CLI route answers on the author's
subscription; this one spends credit against a key. They are different money, and which
one is in use must be a written-down decision rather than a consequence of which
environment variable happens to be set. claude_cli.run() goes to some lengths to STRIP
ANTHROPIC_API_KEY out of the child process for exactly this reason — with the key visible,
the CLI silently bills credit instead of using the subscription. That stripping stays.
Nothing here changes it. The two routes are chosen by CLAUDE_ROUTE, and never by accident.

The contract is claude_cli.run()'s, key for key, so brain.claude_answer needs no branch
beyond picking a module:

    {"text", "cost_usd", "in", "out", "cache_read", "cache_write", "model", "ms",
     "is_error"}   — or {"error": "..."} and nothing else.

PROMPT CACHING IS THE POINT OF THE SPLIT PROMPT, and it has to be asked for explicitly
here. brain.claude_prompt() already separates "fixed" (the rules and the evidence
preamble, identical for every question) from "varying" (the reader's question and the
retrieved sections). The CLI cached the fixed half by passing it as --system-prompt; this
route marks the system block with cache_control so the same prefix is cached server-side.
Without that marker every question re-bills the whole preamble — about 670 tokens of
EVIDENCE alone, which is the saving that move was made for in the first place.

No SDK. urllib, like the Gemini path, so the service keeps its "no dependency the distro
does not already have" property.
"""

from __future__ import annotations

import json
import os
import pathlib
import time
import urllib.error
import urllib.request

ENDPOINT = "https://api.anthropic.com/v1/messages"
API_VERSION = "2023-06-01"
TIMEOUT = int(os.environ.get("CLAUDE_TIMEOUT") or 120)
# 4096, NOT 2048. Sonnet 5.5 thinks before it answers (adaptive thinking is on when the request
# does not set it), and the thinking counts against this ceiling: in the review of 20 November
# 2026 one answer used 1,712 output tokens for about 330 words. A cut-off answer reaches the
# reader as a finished one on the streaming path, so the ceiling should be well clear of real
# use. Only generated tokens are billed, so the higher ceiling costs nothing by itself.
MAX_TOKENS = int(os.environ.get("CLAUDE_MAX_TOKENS") or 4096)

# CLAUDE_MODEL currently reads "sonnet" because that is what the CLI takes. The API wants
# a real model id and 404s on the alias, so the aliases already in use are mapped rather
# than left to fail at the first real question. Each names the current model of its line,
# which is what the same alias means to the CLI.
ALIASES = {
    "sonnet": "claude-sonnet-5-5",
    "opus": "claude-opus-5-5",
    "haiku": "claude-haiku-5-5",
    "fable": "claude-fable-5-1",
}

# USD per million tokens, {model_prefix: (input, output)}. Checked 2026-11-01.
#
# THESE ARE ESTIMATES AND THE CEILING DEPENDS ON THEM. The API returns token counts, not
# money, so the Rp 500,000/month ceiling in spend.py is only as honest as this table.
# Check it against anthropic.com/pricing before trusting a bill, and override per-machine
# with CLAUDE_PRICE_IN / CLAUDE_PRICE_OUT if it has drifted.
#
# THE FIRST MATCHING PREFIX WINS, so a model's own row comes before its line's: listed the
# other way round, "claude-opus" would price claude-opus-5-5 at the old Opus rate. A bare
# line row carries the dearest rate that line has had, for any id not named above it.
#
# An unknown model bills at the DEAREST known rate, not the cheapest: a ceiling that
# under-counts is worse than no ceiling, because it reports headroom that is not there.
PRICES = {
    "claude-fable": (10.0, 50.0),
    "claude-opus-5-5": (4.0, 20.0),
    "claude-opus": (15.0, 75.0),
    "claude-sonnet-5": (2.0, 10.0),       # claude-sonnet-5 and claude-sonnet-5-5
    "claude-sonnet": (3.0, 15.0),
    "claude-haiku-5-5": (0.5, 2.5),       # its rate past 100K input tokens; a fifth below
    "claude-haiku": (1.0, 5.0),
}
DEAREST = max(PRICES.values(), key=lambda p: p[1])

# Cache writes cost more than ordinary input and cache reads cost far less. Both are
# multiples of the input rate rather than separate numbers.
CACHE_WRITE_MULT = 1.25
CACHE_READ_MULT = 0.10


# ── a key is not a balance ───────────────────────────────────────────────────────────
#
# available() asks whether a key is configured, and on 2026-09-05 that was true while every
# call returned 400 "Your credit balance is too low to access the Anthropic API". The answer
# path degrades correctly — the call fails, claude_answer returns {}, and the reader gets a
# good free answer — but two things stayed wrong: every reader question made a doomed API
# call first, and the meter promised five long answers that could never be delivered.
#
# A billing or authentication failure will not fix itself in the next second, so it disables
# the route for a while rather than being retried per question. A 429 or a timeout is NOT
# treated this way: those are transient and retrying is correct. Adding credit recovers on
# its own once the window passes; nothing needs restarting.
DEAD_FOR = int(os.environ.get("CLAUDE_DEAD_FOR", "900"))     # seconds
_dead_until = 0.0
_dead_why = ""

# The wordings that mean "stop asking": no funds, bad key, wrong scope, no permission.
_FATAL = ("credit balance", "too low", "invalid x-api-key", "authentication",
          "not scoped to a workspace", "permission")


def _note_failure(status: int, detail: str) -> None:
    global _dead_until, _dead_why
    if status in (400, 401, 403) and any(w in detail.lower() for w in _FATAL):
        _dead_until = time.time() + DEAD_FOR
        _dead_why = detail[:200]


def dead_reason() -> str:
    """Why the route is disabled, or empty if it is not."""
    return _dead_why if time.time() < _dead_until else ""


def key() -> str:
    """The API key, resolved the same way brain._env does — environment, then .env.

    os.environ alone was not enough and the difference was confusing rather than harmful:
    systemd loads .env through EnvironmentFile, so the SERVICE saw the key while anything
    run from a shell — ops/assistant, a diagnostic, this module's own smoke test — did
    not, and reported "no key" on a machine where the key was plainly in .env. Two answers
    to "is the API configured?" is one too many.
    """
    v = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if v:
        return v
    f = pathlib.Path(__file__).resolve().parents[3] / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def available() -> bool:
    """A key is present AND the last hard failure has aged out. Never a network check."""
    return bool(key()) and not dead_reason()


def model_id(model: str | None = None) -> str:
    # CLAUDE_API_MODEL FIRST (20 November 2026): the owner moved visitors' answers to Opus 5.5,
    # while CLAUDE_MODEL is also read by the Pustaka API (platform/knowledge/api/engine.py), whose
    # spend was not part of that decision. The assistant's API route now has a setting of its own.
    m = (model or os.environ.get("CLAUDE_API_MODEL") or os.environ.get("CLAUDE_MODEL") or "sonnet").strip()
    return ALIASES.get(m.lower(), m)


# SERVER-SIDE FALLBACK FOR A SAFETY REFUSAL (20 November 2026). Opus 5.5's classifiers can decline a
# request outright; with `fallbacks: "default"` the API re-runs the same request on a model it picks by
# the refusal's category, inside the same call, so a reader gets an answer rather than a decline. A
# decline that survives the fallback still comes back as stop_reason "refusal" and is handled below.
# Only the lines that take the "default" form get it (Haiku 5.5 has no server-side fallback). Set
# CLAUDE_FALLBACKS=off to stop sending it.
FALLBACK_BETA = "server-side-fallback-2026-07-01"


def wants_fallback(mid: str) -> bool:
    if (os.environ.get("CLAUDE_FALLBACKS") or "on").strip().lower() in ("off", "0", "no", "false"):
        return False
    return mid.startswith(("claude-opus-5", "claude-sonnet-5-5", "claude-fable-5"))


def price_of(model: str) -> tuple[float, float]:
    over_in = os.environ.get("CLAUDE_PRICE_IN")
    over_out = os.environ.get("CLAUDE_PRICE_OUT")
    if over_in and over_out:
        try:
            return float(over_in), float(over_out)
        except ValueError:
            pass
    for prefix, price in PRICES.items():
        if model.startswith(prefix):
            return price
    return DEAREST


def cost_of(model: str, usage: dict) -> float:
    """USD for one call, from the token counts the API reports."""
    p_in, p_out = price_of(model)
    plain = (usage.get("input_tokens") or 0)
    c_read = (usage.get("cache_read_input_tokens") or 0)
    c_write = (usage.get("cache_creation_input_tokens") or 0)
    out = (usage.get("output_tokens") or 0)
    return (plain * p_in
            + c_write * p_in * CACHE_WRITE_MULT
            + c_read * p_in * CACHE_READ_MULT
            + out * p_out) / 1_000_000


def run(prompt: str, model: str | None = None, timeout: int | None = None,
        system: str | None = None) -> dict:
    """One question, one call. Returns the claude_cli contract, or {"error": ...}."""
    api_key = key()
    if not api_key:
        return {"error": "ANTHROPIC_API_KEY is not set on this machine"}
    mid = model_id(model)

    body: dict = {
        "model": mid,
        "max_tokens": MAX_TOKENS,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        # A LIST OF BLOCKS, NOT A STRING, because cache_control can only be attached to a
        # block. Marking the last (here only) block caches everything up to that point, so
        # the rules and the evidence preamble are billed once and read back cheaply on
        # every later question.
        body["system"] = [{"type": "text", "text": system,
                           "cache_control": {"type": "ephemeral"}}]

    # AN ORG-LEVEL KEY NEEDS A WORKSPACE NAMED. A key created at the organisation level
    # rather than inside a workspace is rejected with 400: "This API key is not scoped to a
    # workspace, so this request must include the anthropic-workspace-id header." Either
    # supply the workspace here, or use a key created inside one — both work, and the
    # header costs nothing when it is not needed because it is only sent when set.
    #
    # Worth recording how this presented: the first guess was an empty credit balance. The
    # request never reached billing, and only the response BODY said so. This is the case
    # the error handling below was written for.
    headers = {"content-type": "application/json",
               "x-api-key": api_key,
               "anthropic-version": API_VERSION}
    ws = (os.environ.get("ANTHROPIC_WORKSPACE_ID")
          or os.environ.get("CLAUDE_WORKSPACE_ID") or "").strip()
    if not ws:
        f = pathlib.Path(__file__).resolve().parents[3] / ".env"
        if f.exists():
            for line in f.read_text().splitlines():
                if line.startswith(("ANTHROPIC_WORKSPACE_ID=", "CLAUDE_WORKSPACE_ID=")):
                    ws = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if ws:
        headers["anthropic-workspace-id"] = ws
    if wants_fallback(mid):
        headers["anthropic-beta"] = FALLBACK_BETA
        body["fallbacks"] = "default"

    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(body).encode(),
        headers=headers,
        method="POST",
    )

    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout or TIMEOUT) as r:
            doc = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        # The body carries the real reason — bad key, unknown model, rate limit — and a
        # bare status code sends whoever reads the log to the wrong place.
        detail = ""
        try:
            detail = json.loads(e.read().decode()).get("error", {}).get("message", "")
        except Exception:
            pass
        _note_failure(e.code, detail or str(e.reason))
        return {"error": f"claude api {e.code}: {detail or e.reason}"[:400], "model": mid,
                "ms": int((time.monotonic() - t0) * 1000)}
    except (urllib.error.URLError, TimeoutError) as e:
        return {"error": f"could not reach the claude api: {e}"[:400], "model": mid,
                "ms": int((time.monotonic() - t0) * 1000)}
    except json.JSONDecodeError:
        return {"error": "claude api did not return JSON", "model": mid,
                "ms": int((time.monotonic() - t0) * 1000)}

    ms = int((time.monotonic() - t0) * 1000)
    text = "".join(b.get("text", "") for b in doc.get("content", [])
                   if b.get("type") == "text").strip()
    usage = doc.get("usage") or {}
    # Priced at the model that answered: after a fallback that is not the model asked for.
    mid = doc.get("model") or mid
    # A SAFETY REFUSAL IS AN ANSWER TO ONE QUESTION, NOT AN OUTAGE. Sonnet 5.5's classifiers can
    # decline a request with HTTP 200 and stop_reason "refusal", and the content is then empty
    # or cut short. Reported as empty text, it reached brain.claude_stream as "nothing came
    # back", which marks the route down and closes the assistant for every reader for three
    # minutes: one odd question was enough to switch the site's assistant off. It is reported
    # as a refusal instead, the partial text is dropped, and the tokens it used are still
    # priced, because they are still billed.
    if doc.get("stop_reason") == "refusal":
        return {"refusal": True, "text": "",
                "category": (doc.get("stop_details") or {}).get("category"),
                "cost_usd": cost_of(mid, usage), "in": usage.get("input_tokens"),
                "out": usage.get("output_tokens"),
                "cache_read": usage.get("cache_read_input_tokens"),
                "cache_write": usage.get("cache_creation_input_tokens"),
                "model": doc.get("model") or mid, "ms": ms, "is_error": False}
    return {
        "text": text,
        "cost_usd": cost_of(mid, usage),
        "in": usage.get("input_tokens"),
        "out": usage.get("output_tokens"),
        "cache_read": usage.get("cache_read_input_tokens"),
        "cache_write": usage.get("cache_creation_input_tokens"),
        "model": doc.get("model") or mid,
        "ms": ms,
        # stop_reason "max_tokens" means the answer was cut off mid-sentence. It is not an
        # API error and would otherwise be shown to a reader as a complete answer.
        "is_error": doc.get("stop_reason") == "max_tokens",
    }


def stream(prompt: str, model: str | None = None, timeout: int | None = None,
           system: str | None = None):
    """The streaming contract, satisfied WITHOUT streaming — deliberately, for now.

    brain.claude_stream consumes ("delta", text) then ("done", info), and its holdback
    logic for the tail marker is written against that shape. This yields one delta with
    the whole answer and then the same done payload, so the API route works everywhere the
    CLI route does and the reader gets a correct answer that arrives all at once instead of
    progressively.

    A real SSE implementation is a separate piece of work: the endpoint supports it, but
    the tail-marker holdback, the character cap and the link vetting all have to be re-read
    against partial JSON, and shipping a half-checked streaming path would put unvetted
    URLs in front of a reader. Correct-but-not-incremental first.
    """
    got = run(prompt, model=model, timeout=timeout, system=system)
    if got.get("error"):
        yield ("error", got["error"])
        return
    if got.get("refusal"):
        yield ("done", got)          # no text: the caller turns this into a one-question decline
        return
    if got.get("text"):
        yield ("delta", got["text"])
    yield ("done", got)


def main() -> int:
    """python3 claude_api.py [model] < prompt — a smoke test that does not need the server."""
    import sys
    got = run(sys.stdin.read(), sys.argv[1] if len(sys.argv) > 1 else None)
    if got.get("error"):
        print(f"  ERROR: {got['error']}")
        return 1
    print(got["text"])
    print(f"\n  {got['model']}  in={got['in']} out={got['out']} "
          f"cache_read={got['cache_read']} cache_write={got['cache_write']}  "
          f"${got['cost_usd']:.5f}  {got['ms']}ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
