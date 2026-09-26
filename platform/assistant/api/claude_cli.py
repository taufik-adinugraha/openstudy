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
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent.parent

# CLAUDE_CLI_MODEL, if set, chooses the CLI's model on its own. CLAUDE_MODEL is shared with the API
# route (claude_api.py), and the two routes are different money: the CLI runs on the author's
# subscription, the API bills credit. Moving the author to Opus must not silently move paid
# reader answers to Opus rates too. Set 2026-09-26 to claude-opus-5-5 (needs CLI >= 2.1.28x;
# 2.1.261 answered "unrecognized_model").
# Aliases the CLI accepts, cheapest first. Held here so ops/assistant and the endpoint
# cannot disagree about what is offerable.
MODELS = ("haiku", "sonnet", "opus")

# Opus took 30 s on a 17,000-token article prompt during the model comparison, and a
# longer article with a harder question can take more. The ceiling is high because the
# alternative to waiting is a wrong answer, and the only person waiting is the author.
TIMEOUT = int(os.environ.get("CLAUDE_TIMEOUT", "150") or 150)

CWD = ROOT / "ops" / "state" / "claude-cwd"

# ONE AT A TIME, BY DEFAULT.
#
# Nothing bounded concurrency before this: the endpoint is async and hands brain.answer to
# Starlette's threadpool, which is forty threads wide, so forty simultaneous questions
# would have started forty `claude` processes. Three ways that goes wrong, in order of how
# quickly it bites:
#
#   1. Memory. Each process measured ~235 MB resident, and they are children inside the
#      service cgroup, whose MemoryMax is 1200M. Five at once exceeds it, and the kernel
#      kills whatever it likes inside that cgroup — including uvicorn, which takes the
#      whole assistant down for everyone, not just the questions that caused it.
#   2. The account. Many simultaneous subscription requests are exactly the shape that
#      trips rate limiting, and the limit lands on the person, not the process.
#   3. Cost, if the model is one of the expensive ones and something retries in a loop.
#
# A semaphore rather than a queue: a caller that cannot get a slot within WAIT gives up
# and the answer falls back to the free router path, which is instant. Waiting behind
# somebody else's 15-second Opus call is a worse answer than a fast, honest, cheaper one.
#
# Module-level, so it is shared by every request in this process. It does NOT span
# processes: run uvicorn with more than one worker and each gets its own semaphore, which
# is why the unit deliberately has no --workers flag.
# WAIT + TIMEOUT MUST STAY UNDER NGINX'S proxy_read_timeout, WHICH IS 180s.
#
# A queued question spends up to WAIT waiting and then up to TIMEOUT running, and if the
# total exceeds what nginx will hold, the reader gets a 504 instead of an answer — after
# waiting the whole time for it. 20 + 150 = 170 leaves ten seconds of margin. Raising
# either one means raising nginx too, in ops/serve-static's site config.
#
# The consequence of a WAIT this modest is that a question queued behind two slow ones
# gives up and is answered by the free router instead. That is a silent downgrade in
# quality, not an error, and it is the accepted trade: for one author typing into a widget
# a deep queue barely happens, and holding an HTTP connection for minutes to avoid it
# would be worse.
MAX_CONCURRENT = max(1, int(os.environ.get("CLAUDE_MAX_CONCURRENT", "1") or 1))
WAIT = float(os.environ.get("CLAUDE_QUEUE_WAIT", "20") or 20)
_slots = threading.BoundedSemaphore(MAX_CONCURRENT)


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


# TOOLS THIS TASK NEVER USES, AND SHOULD NOT HAVE.
#
# Two reasons, and the second is the better one. Cost: their definitions are about 9,500
# tokens of every prompt, measured by denying them and watching the cacheable prefix fall
# from 17,001 to 7,503. Safety: the spawned process runs as the same user as the service,
# and a reader's question is untrusted text arriving from the internet. Nothing in these
# prompts invites tool use and -p mode grants no permissions by default, but a text-
# answering job has no business holding a shell either way. Denied is simpler to reason
# about than permitted-but-unused.
NO_TOOLS = ("Bash Read Write Edit MultiEdit NotebookEdit Glob Grep WebFetch WebSearch "
            "Task TodoWrite KillShell BashOutput SlashCommand")

# low | medium | high | xhigh | max. Unset means the CLI's own default.
EFFORT = (os.environ.get("CLAUDE_EFFORT") or "").strip().lower()


def run(prompt: str, model: str | None = None, timeout: int | None = None,
        system: str | None = None, effort: str | None = None) -> dict:
    """One non-interactive call. Never raises: every failure comes back as {"error": ...}
    so the endpoint can fall back to the free path instead of returning a 500."""
    exe = binary()
    if not exe:
        return {"error": "claude CLI not found on this machine"}
    model = (model or os.environ.get("CLAUDE_CLI_MODEL") or os.environ.get("CLAUDE_MODEL") or "sonnet").strip()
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

    # Wait for a slot, or decline. Declining is not a failure the reader sees: the caller
    # treats an error dict as "fall back to the free path", which answers immediately.
    if not _slots.acquire(timeout=WAIT):
        return {"error": f"{MAX_CONCURRENT} question(s) already running; waited {WAIT:.0f}s",
                "busy": True, "model": model}

    t0 = time.monotonic()
    try:
        # THE FIXED RULES GO IN --system-prompt AND THE QUESTION IN -p, which is not
        # tidiness — it is what makes the cache work. The CLI's default system prompt
        # carries per-machine sections that change between calls, so 8,519 tokens were
        # rewritten every time; a system prompt that is byte-identical across calls is
        # read from cache instead, and the same trivial call fell from Rp 635 to Rp 72.
        # The article sections stay in the user turn because they change per question and
        # could never cache anyway.
        argv = [exe, "-p", prompt, "--model", model, "--output-format", "json",
                "--disallowed-tools", NO_TOOLS]
        if system:
            argv += ["--system-prompt", system]
        if effort or EFFORT:
            argv += ["--effort", effort or EFFORT]
        p = subprocess.run(
            argv, capture_output=True, text=True, timeout=timeout or TIMEOUT,
            cwd=str(CWD), env=env, stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        return {"error": f"claude timed out after {timeout or TIMEOUT}s", "model": model}
    except OSError as e:
        return {"error": f"could not run claude: {e}", "model": model}
    finally:
        # RELEASED IN finally, NOT AFTER THE CALL. A timeout or an OSError returns from
        # inside the except branches above, so a release placed after them would be
        # skipped and the semaphore would leak a slot per failure — with MAX_CONCURRENT=1
        # that means one timeout disables the Claude path until the service restarts,
        # silently, with every later question quietly answered by the free router.
        _slots.release()
    ms = round((time.monotonic() - t0) * 1000)

    if p.returncode != 0:
        # A NON-ZERO EXIT STILL CARRIES A READABLE REASON, and this used to throw it away.
        # The CLI exits non-zero on an API error while still printing its result envelope on
        # stdout, where `result` holds the sentence a human should read and
        # `api_error_status` holds the code. Trimming stdout to 400 characters of raw JSON
        # buried the useful part: on 2026-09-05 the session limit was reached mid-eval and
        # every answer for the next hour came back as a router answer, with the reason
        # visible nowhere — the log said tier=none and nothing said why.
        reason = (p.stderr or "").strip()
        status = None
        try:
            env = json.loads(p.stdout or "{}")
            if isinstance(env, list):
                env = next((d for d in reversed(env) if isinstance(d, dict)), {})
            said = str(env.get("result") or "").strip()
            status = env.get("api_error_status")
            if said:
                reason = f"claude: {said}" + (f" (HTTP {status})" if status else "")
        except (json.JSONDecodeError, TypeError):
            pass
        out = {"error": (reason or p.stdout or "claude exited non-zero").strip()[:400],
               "model": model, "ms": ms}
        if status:
            out["status"] = status
        # 429 is not a broken install: it is this month's or this session's allowance, and
        # it fixes itself. Marked so a caller can say "back later" rather than "unavailable".
        if status == 429 or "limit" in (reason or "").lower():
            out["rate_limited"] = True
        return out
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


def stream(prompt: str, model: str | None = None, timeout: int | None = None,
           system: str | None = None, effort: str | None = None):
    """Yield ("delta", text) as the model writes, then one ("done", info) at the end.

    Never raises: a failure yields ("error", message) and stops, so the caller can fall
    back to the free path rather than leaving a half-written answer on the screen.

    THE PROCESS IS KILLED ON EVERY EXIT PATH, including the one that matters most: a
    reader closing the tab. The endpoint's generator is abandoned mid-iteration when that
    happens, so GeneratorExit arrives here — and without the finally below, a `claude`
    would keep running, keep spending, and keep its ~235 MB inside a 1200M cgroup with
    nobody waiting for the answer. That is exactly how a bare --headless once ran for 23
    hours on this project's laptop.
    """
    exe = binary()
    if not exe:
        yield ("error", "claude CLI not found on this machine")
        return
    model = (model or os.environ.get("CLAUDE_CLI_MODEL") or os.environ.get("CLAUDE_MODEL") or "sonnet").strip()
    CWD.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    env["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
    env.setdefault("HOME", str(pathlib.Path.home()))
    for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
              "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX"):
        env.pop(k, None)

    if not _slots.acquire(timeout=WAIT):
        yield ("error", f"{MAX_CONCURRENT} question(s) already running")
        return

    argv = [exe, "-p", prompt, "--model", model,
            "--output-format", "stream-json", "--include-partial-messages", "--verbose",
            "--disallowed-tools", NO_TOOLS]
    if system:
        argv += ["--system-prompt", system]
    if effort or EFFORT:
        argv += ["--effort", effort or EFFORT]

    t0 = time.monotonic()
    proc = None
    try:
        proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                stdin=subprocess.DEVNULL, text=True, bufsize=1,
                                cwd=str(CWD), env=env)
        info = {"model": model}
        for line in proc.stdout:
            if time.monotonic() - t0 > (timeout or TIMEOUT):
                yield ("error", "claude timed out")
                return
            line = line.strip()
            if not line or not line.startswith("{"):
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = msg.get("type")
            if kind == "stream_event":
                ev = msg.get("event") or {}
                if ev.get("type") == "content_block_delta":
                    text = (ev.get("delta") or {}).get("text")
                    if text:
                        yield ("delta", text)
            elif kind == "result" or "total_cost_usd" in msg:
                # the final record, which carries the price and the token counts
                usage = msg.get("usage") or {}
                info.update({"cost_usd": msg.get("total_cost_usd"),
                             "in": usage.get("input_tokens"),
                             "out": usage.get("output_tokens"),
                             "cached": usage.get("cache_read_input_tokens"),
                             "ms": round((time.monotonic() - t0) * 1000)})
        info.setdefault("ms", round((time.monotonic() - t0) * 1000))
        yield ("done", info)
    except OSError as e:
        yield ("error", f"could not run claude: {e}")
    finally:
        # Order matters: release the slot even if killing the child throws.
        try:
            if proc and proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5)
        except Exception:
            pass
        _slots.release()
