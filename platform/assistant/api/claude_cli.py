#!/usr/bin/env python3
"""Answer through the Claude Code CLI installed on this machine.

WHO THIS IS FOR, AND WHY THAT MATTERS. A Claude subscription is licensed for interactive
use by the person who holds it, not as an API backend that serves a website's anonymous
visitors. So this module is reachable only by a request carrying the author's own key —
see _dev() in main.py — and public traffic never touches it. That is a licensing boundary,
not a technical one, and it is enforced in main.py rather than here because that is where
the request is: this module answers whoever calls it, so the caller must be the gate.

WHAT IT COSTS, HONESTLY. The CLI reports total_cost_usd on every call. On a subscription
that figure is what the same call WOULD have cost through the API — it is not a charge
against the Rp 100K API credit and it is not a second bill. It is the number to compare
models with, and the reason this module returns it instead of estimating from lengths the
way ops/assistant cost has to.

WHY IT RUNS IN AN EMPTY DIRECTORY. The CLI reads CLAUDE.md, settings and skills from its
working directory upward. Run from the repo it would load this project's own instructions
to Claude — the deployment notes, the gate list, the house style for commit messages — and
mix them into an answer meant for a reader asking about peat. CWD is a directory kept
deliberately empty so the only instructions in play are the ones this file composes.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent.parent

# Aliases the CLI accepts, cheapest first. Held here so ops/assistant and the endpoint
# cannot disagree about what is offerable.
MODELS = ("haiku", "sonnet", "opus")

# Opus took 30 s on a 17,000-token article prompt during the model comparison, and a
# longer article with a harder question can take more. The ceiling is high because the
# alternative to waiting is a wrong answer, and the only person waiting is the author.
TIMEOUT = int(os.environ.get("CLAUDE_TIMEOUT", "150") or 150)

CWD = ROOT / "ops" / "state" / "claude-cwd"


def binary() -> str | None:
    """Where the CLI is, or None. Checked rather than assumed: systemd gives the service a
    PATH of /home/ubuntu/.local/bin:/usr/bin:/bin, and the CLI was installed under a
    user-owned npm prefix at ~/.npm-global/bin, which is not on it. shutil.which alone
    returned None inside the service while working perfectly over ssh."""
    explicit = (os.environ.get("CLAUDE_BIN") or "").strip()
    if explicit:
        return explicit if pathlib.Path(explicit).is_file() else None
    found = shutil.which("claude")
    if found:
        return found
    home = pathlib.Path(os.environ.get("HOME", "/home/ubuntu"))
    for c in (home / ".npm-global/bin/claude", home / ".local/bin/claude",
              pathlib.Path("/usr/local/bin/claude")):
        if c.is_file():
            return str(c)
    return None


def available() -> bool:
    return binary() is not None


def run(prompt: str, model: str | None = None, timeout: int | None = None) -> dict:
    """One non-interactive call. Never raises: every failure comes back as {"error": ...}
    so the endpoint can fall back to the free path instead of returning a 500."""
    exe = binary()
    if not exe:
        return {"error": "claude CLI not found on this machine"}
    model = (model or os.environ.get("CLAUDE_MODEL") or "sonnet").strip()
    CWD.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    # The CLI writes its own telemetry and update checks; neither belongs in a request path.
    env["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
    env.setdefault("HOME", str(pathlib.Path.home()))

    # WHY env= IS PASSED AT ALL: to subtract, not to add. Without it the child inherits
    # everything, and the service is started with EnvironmentFile=.env, which holds
    # fourteen data-provider keys and, among them, ANTHROPIC_API_KEY.
    #
    # The CLI prefers an API key over the logged-in subscription whenever it finds one, so
    # an inherited key would send these questions to the pay-as-you-go credit instead —
    # the one thing the subscription route exists to avoid, with the reader seeing an
    # ordinary answer either way and the only evidence arriving on a later invoice.
    #
    # MEASURED, NOT ASSUMED: as of 2026-09-04 that variable is present but EMPTY in .env,
    # so nothing was being mis-billed and this is a guard against a refill rather than a
    # fix for an observed leak. The first version of this comment claimed otherwise.
    #
    # Removed rather than overridden: an empty string is still a value, and some versions
    # treat it as an attempt to authenticate rather than as an absence — which is also why
    # the current empty value is not something to rely on.
    for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
              "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX"):
        env.pop(k, None)

    t0 = time.monotonic()
    try:
        p = subprocess.run(
            [exe, "-p", prompt, "--model", model, "--output-format", "json"],
            capture_output=True, text=True, timeout=timeout or TIMEOUT,
            cwd=str(CWD), env=env, stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        return {"error": f"claude timed out after {timeout or TIMEOUT}s", "model": model}
    except OSError as e:
        return {"error": f"could not run claude: {e}", "model": model}
    ms = round((time.monotonic() - t0) * 1000)

    if p.returncode != 0:
        # stderr, trimmed. "Not logged in" and "Credit balance too low" both land here and
        # both are worth seeing in full-ish rather than as a generic failure.
        return {"error": (p.stderr or p.stdout or "claude exited non-zero").strip()[:400],
                "model": model, "ms": ms}
    try:
        doc = json.loads(p.stdout)
    except json.JSONDecodeError:
        return {"error": "claude did not return JSON", "raw": p.stdout[:400],
                "model": model, "ms": ms}

    if isinstance(doc, list):                      # some versions wrap in a message list
        doc = next((d for d in reversed(doc) if isinstance(d, dict)
                    and d.get("type") == "result"), doc[-1] if doc else {})
    usage = doc.get("usage") or {}
    return {
        "text": str(doc.get("result") or "").strip(),
        "cost_usd": doc.get("total_cost_usd"),
        "in": usage.get("input_tokens"),
        "out": usage.get("output_tokens"),
        "cache_read": usage.get("cache_read_input_tokens"),
        "cache_write": usage.get("cache_creation_input_tokens"),
        "model": doc.get("modelUsage") and next(iter(doc["modelUsage"]), model) or model,
        "ms": ms,
        "is_error": bool(doc.get("is_error")),
    }


def main() -> int:
    """python3 claude_cli.py [model] < prompt — a smoke test that does not need the server."""
    import sys
    model = sys.argv[1] if len(sys.argv) > 1 else None
    got = run(sys.stdin.read(), model)
    if got.get("error"):
        print(f"  ERROR: {got['error']}")
        return 1
    print(got["text"])
    print(f"\n  {got['in']} in, {got['out']} out, "
          f"${got['cost_usd']:.4f} equivalent, {got['ms']} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
