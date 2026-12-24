#!/usr/bin/env python3
"""Collects the lab's results into demo_output.json, the one file every number and quote in the video comes from.

  python3 lab/make_demo_output.py
Reads runs.json (the live questions), window.json, before_reset.json and autopsy.json (our own token counts, no chat text),
tui.json (recorded screens, when present) and the vendor's sentences below, each with its page. Costs are Claude's list price."""
import json
from pathlib import Path

LAB = Path(__file__).resolve().parent
load = lambda n: json.loads((LAB / n).read_text())  # noqa: E731
runs, win, before, auto = load("runs.json"), load("window.json"), load("before_reset.json"), load("autopsy.json")
out = {}


def add(key, cmd, text):
    out[key] = {"cmd": cmd, "out": text.strip()}


prev = runs["long_fill"]   # every later long-chat question ran on its own copy of the loaded chat
for k, r in runs.items():
    usd = r["own_usd"] or r["session_total_usd"]
    if k == "long_compact":        # /compact reports only the session's running total
        usd = r["session_total_usd"] - prev["session_total_usd"]
    if k == "review_crowd":        # one session of its own; its subagents show only in the total
        usd = r["session_total_usd"]
    r["usd"] = usd
    add(k, r["cmd"], f"{r['result'][:400]}\n[{r['seconds']} s · new to the cache {r['cache_write']:,} tokens · read from the cache {r['cache_read']:,} · written by Claude {r['output']:,} · ${usd:.4f} at list price]")
rows = win["rows"]
total = sum(x[1] for x in rows)
big = sorted(rows[:2], key=lambda x: -x[1])
add("evening", "our own logs, December 1, 2026: every request between the 7:50 pm reset and the next limit message",
    f"{len(rows)} requests from 7:54 pm to 10:38 pm, {len({x[7] for x in rows})} chats\n"
    f"request 1: {big[0][3]:,} tokens read again, {100 * big[0][1] / total:.1f}% of the cost\n"
    f"request 2: {big[1][3]:,} tokens read again, {100 * big[1][1] / total:.1f}% of the cost\n"
    f"both together: {100 * (big[0][1] + big[1][1]) / total:.1f}% of the cost; the other {len(rows) - 2}: {100 - 100 * (big[0][1] + big[1][1]) / total:.1f}%\n"
    "Cost is counted at Claude's list price; Anthropic does not publish how a limit is counted.")
add("before_reset", "the same two chats before the reset", json.dumps(before, indent=1))
add("month", "our own logs, the last 30 days on this project", f"{auto['all']['requests']:,} requests\ntokens that were old chat read again from the cache: {auto['all']['token_share_pct']['read']}%")
DOCS = {
    "doc_messages": ("code.claude.com/docs/en/errors", "You've hit your session limit · resets 3:45pm\nYou've hit your weekly limit · resets Mon 12:00am\nYou've hit your Opus limit · resets 3:45pm\nYou've hit your Sonnet limit · resets 3:45pm\n"
                     "The session and weekly limits are shared across all models, so switching models doesn't restore access. The Opus and Sonnet limits each apply only to requests to that model family, so switching to a model outside the family with /model keeps you working."),
    "doc_wait": ("code.claude.com/docs/en/interactive-mode", "Usage limit reached · limit resets 3:45pm\nContinuing automatically at 3:45pm · esc to cancel\nAutomatic continue is on by default in interactive sessions signed in with a claude.ai subscription. Requires Claude Code v2.1.234 or later. Keep the session open. "
                 "Claude Code doesn't start the wait on its own for a reset more than 24 hours away."),
    "doc_credits": ("code.claude.com/docs/en/errors", "Run /usage-credits to buy additional usage on Pro, Max, and Ultra, or to request it from your admin on Team and Enterprise."),
    "doc_cache": ("code.claude.com/docs/en/prompt-caching", "Unless you choose a TTL yourself, Claude Code requests the one-hour TTL only on a Claude subscription within your plan's included usage. Main conversation: One hour.\nEach model has its own cache. Switching with /model means the next request reads the entire conversation history with no cache hits, even though the content is identical."),
    "doc_clear": ("code.claude.com/docs/en/costs", "Clear between tasks: Use /clear to start fresh when switching to unrelated work. The old conversation stays available in /resume."),
    "doc_idle": ("code.claude.com/docs/en/settings-reference", "Idle compaction is on by default when the conversation's context has reached 200,000 tokens, about an hour has passed since the last request, and your computer stays awake until then. Your next message then sends a summary instead of the whole conversation."),
    "doc_rules": ("code.claude.com/docs/en/memory", "Target under 200 lines per CLAUDE.md file."),
    "doc_price": ("platform.claude.com pricing, per million tokens", "Claude Opus 5.6: input $4, one-hour cache write $8, cache read $0.20, output $20\nClaude Sonnet 5.6: input $2, one-hour cache write $4, cache read $0.10, output $10"),
}
for k, (src, text) in DOCS.items():
    add(k, "from " + src + ", read December 24, 2026", text)
if (LAB.parent / "tui.json").exists():
    for s in json.loads((LAB.parent / "tui.json").read_text())["screens"]:
        add("screen_" + s["name"], f"Claude Code's own screen, recorded: {s['name']}", s["text"])
(LAB.parent / "demo_output.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(len(out), "entries")
