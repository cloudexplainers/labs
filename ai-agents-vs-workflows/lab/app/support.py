#!/usr/bin/env python3
"""support: answer support tickets three ways, and measure what each one costs.

  support <workflow|agent|hybrid> [--max-steps N] <ticket number>   one ticket, step by step
  support bench <workflow|agent|hybrid> <routine|messy> [--runs N]  a set of tickets, one line each
"""
import json
import os
import re
import sys
import textwrap

import agent
import hybrid
import workflow
from llm import MODEL, Meter

HERE = os.path.dirname(os.path.realpath(__file__))
TICKETS = json.load(open(os.path.join(HERE, "tickets.json")))
BY_ID = {t["id"]: t for group in TICKETS.values() for t in group}


def answer(mode, ticket, max_steps=None):
    meter, trace = Meter(), []
    if mode == "workflow":
        reply = workflow.run(ticket["text"], meter, trace)
    elif mode == "hybrid":
        reply = hybrid.run(ticket["text"], meter, trace)
    else:
        reply = agent.run(ticket["text"], meter, trace, max_steps=max_steps)
    return reply, meter, trace


def plain(text):
    # Models write curly quotes, narrow spaces and non-breaking hyphens: check the words, not the typography.
    text = (text.replace("\u2019", "'").replace("\u2018", "'").replace("\u202f", " ").replace("\u00a0", " ")
            .replace("\u2011", "-").replace("\u2010", "-").replace("\u2013", "-").replace("\u2014", " - "))
    return re.sub(r"\s+", " ", text).strip()


def passed(ticket, reply):
    if not reply:
        return False
    reply = plain(reply)
    ok = all(re.search(p, reply, re.I) for p in ticket.get("must", []))
    return ok and not any(re.search(p, reply, re.I) for p in ticket.get("must_not", []))


def brief(value):
    if isinstance(value, dict):
        if "error" in value:
            return "error: " + value["error"]
        if "results" in value:
            return "; ".join(f"{r['name']} ${r['price']} ({r['in_stock']} in stock)" for r in value["results"]) or "none"
        return ", ".join(f"{k}: {v}" for k, v in value.items() if k not in ("order_id", "sku", "customer_id", "topic"))
    return str(value)


def wrap(label, text, width=76):
    pad = " " * len(label)
    return textwrap.fill(text, width, initial_indent=label, subsequent_indent=pad)


def step_names(trace):
    names = []
    for t in trace:
        if t[0] == "tools":
            names.extend(name for name, _, _ in t[1])
        elif t[1] == "find order number":
            names.append("find_number")
        elif t[1] in ("write reply", "reply"):
            names.append("reply")
        elif t[1] == "route":
            names.append("route")
        elif t[1] == "get_order":
            names.append("get_order")
        elif t[1].startswith("agent step"):
            names.append("agent:")
        elif t[1].startswith("max_steps"):
            names.append("hand-off")
        elif t[1].startswith("lab cap"):
            names.append("STOPPED")
    return names


def one(mode, ticket_id, max_steps=None):
    ticket = BY_ID[ticket_id]
    print(wrap("ticket: ", ticket["text"]))
    reply, meter, trace = answer(mode, ticket, max_steps)
    n = 0
    for t in trace:
        if t[0] == "tools":
            n += 1
            for k, (name, args, result) in enumerate(t[1]):
                head = f"model call {n}: " if k == 0 else " " * len(f"model call {n}: ")
                print(wrap(f"{head}{name} ", json.dumps(args)))
                print(wrap(" " * len(head) + "= ", brief(result)))
        elif t[0] == "model":
            n += 1
            detail = f" -> {t[2]}" if t[2] else ""
            print(f"model call {n}: {t[1]}{detail}")
        else:
            detail = f" -> {brief(t[2])}" if t[2] else ""
            print(wrap(f"code: ", f"{t[1]}{detail}"))
    print(wrap("reply: ", plain(reply) if reply else "(none)"))
    print(f"{meter.calls} model call{'' if meter.calls == 1 else 's'}, {meter.tokens:,} tokens, {meter.seconds:.1f} s")
    save(f"{mode}-{ticket_id}" + (f"-max{max_steps}" if max_steps else ""),
         [row(ticket, reply, meter, trace)])


def row(ticket, reply, meter, trace):
    return {"ticket": ticket["id"], "calls": meter.calls, "tokens_in": meter.tokens_in, "tokens_out": meter.tokens_out,
            "tokens": meter.tokens, "seconds": round(meter.seconds, 1), "ok": passed(ticket, reply),
            "path": step_names(trace), "reply": plain(reply) if reply else reply, "model": MODEL}


def bench(mode, group, runs=1):
    tickets = TICKETS[group]
    print(f"{mode}: {len(tickets)} {group} tickets, {runs} runs each ({MODEL}, CPU only)")
    print(f"{'ticket':<8}{'calls':>5}{'tokens':>8}{'time':>8}{'right':>7}  paths")
    rows = []
    for ticket in tickets:
        mine = []
        for _ in range(runs):
            reply, meter, trace = answer(mode, ticket)
            mine.append(row(ticket, reply, meter, trace))
        rows += mine
        print(line(f"#{ticket['id']}", mine), flush=True)
    print(line("average", rows, total=True))
    counts = {}
    for r in rows:
        key = " > ".join(r["path"])
        counts[key] = counts.get(key, 0) + 1
    for key, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(wrap(f"  {n:>2} x ", key))
    save(f"bench-{mode}-{group}", rows)


def line(label, rows, total=False):
    n = len(rows)
    calls, tokens, secs = (sum(r[k] for r in rows) / n for k in ("calls", "tokens", "seconds"))
    right = sum(r["ok"] for r in rows)
    paths = len({" > ".join(r["path"]) for r in rows})
    return f"{label:<8}{calls:>5.1f}{tokens:>8,.0f}{secs:>7.1f}s{f'{right}/{n}':>7}  {paths}"


def save(name, rows):
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(rows, open(os.path.join(HERE, "results", name + ".json"), "w"), indent=1)


def main(args):
    if args[0] == "bench":
        return bench(args[1], args[2], int(args[4]) if "--runs" in args else 1)
    max_steps = None
    if "--max-steps" in args:
        i = args.index("--max-steps")
        max_steps = int(args[i + 1])
        args = args[:i] + args[i + 2:]
    one(args[0], args[1].lstrip("#"), max_steps)


main(sys.argv[1:])
