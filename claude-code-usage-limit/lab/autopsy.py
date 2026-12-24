#!/usr/bin/env python3
"""What used up a real Claude Code 5-hour window? Reads the token counts Claude Code
already keeps on this machine and prints totals only.

Never prints message text, prompts, file names, project names or account details:
only counts, model names, sizes and times. Costs are list-price weights, used as a
yardstick: Anthropic does not publish the exact formula behind the plan limits.

  python3 autopsy.py [--match my-project] [--days 30] > autopsy.json
"""
import argparse, collections, datetime as dt, glob, hashlib, json, os, re, statistics
from zoneinfo import ZoneInfo

# $ per million tokens: input, 5m write, 1h write, cache read, output
# (platform.claude.com/docs/en/about-claude/pricing, read 2026-12-24)
PRICE = [
    (r"fable-5-2", (8, 10, 16, .20, 40)), (r"fable-5-1", (10, 12.5, 20, .25, 50)),
    (r"fable-5", (10, 12.5, 20, 1, 50)),
    (r"opus-5-[56]", (4, 5, 8, .20, 20)), (r"opus", (5, 6.25, 10, .50, 25)),
    (r"sonnet-5-[56]", (2, 2.5, 4, .10, 10)), (r"sonnet-5", (2, 2.5, 4, .20, 10)),
    (r"sonnet", (3, 3.75, 6, .30, 15)),
    (r"haiku-5-5", (.10, .125, .20, .01, .50)), (r"haiku", (1, 1.25, 2, .10, 5)),
]
# "You've hit your 5-hour limit · resets 7:50pm (Area/City)"; also weekly, session, Fable, monthly spend
LIMIT = re.compile(r"(hit your ([\w-]+ ){0,3}limit|usage limit reached|limit reached)", re.I)
RESET = re.compile(r"resets (\d{1,2})(?::(\d\d))?(am|pm) \(([\w/]+)\)")


def kind(text):
    m = re.search(r"hit your ((?:[\w-]+ ){0,3})limit", text, re.I)
    k = (m.group(1).strip().lower() if m else "") or "unknown"
    return "5-hour" if k == "session" else k


def window_start(w):
    """A 5-hour window opened 5 hours before its reset time, not 5 hours before the wall."""
    m = RESET.search(w["text"])
    if kind(w["text"]) != "5-hour" or not m:
        return w["at"] - dt.timedelta(hours=5), "5h before the hit"
    here = w["at"].astimezone(ZoneInfo(m.group(4)))
    reset = here.replace(hour=int(m.group(1)) % 12 + 12 * (m.group(3) == "pm"), minute=int(m.group(2) or 0), second=0, microsecond=0)
    if reset <= here:
        reset += dt.timedelta(days=1)
    return (reset - dt.timedelta(hours=5)).astimezone(dt.timezone.utc), "reset time minus 5h"


def price(model):
    for pat, p in PRICE:
        if re.search(pat, model or ""):
            return p
    return None


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def load(match, days):
    root = os.path.expanduser("~/.claude/projects")
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    reqs, walls, unknown = {}, [], collections.Counter()
    for path in glob.glob(root + "/**/*.jsonl", recursive=True):
        if match not in path or os.path.getmtime(path) < since.timestamp():
            continue
        stream = hashlib.sha1(path.encode()).hexdigest()[:8]
        sub_file = "/subagents/" in path or os.path.basename(path).startswith("agent-")
        for line in open(path, errors="replace"):
            if '"usage"' not in line and "imit" not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") != "assistant" or not d.get("timestamp"):
                continue
            m = d.get("message") or {}
            when = ts(d["timestamp"])
            if when < since:
                continue
            if m.get("model") == "<synthetic>" or d.get("isApiErrorMessage"):
                text = " ".join(c.get("text", "") for c in m.get("content", []) if isinstance(c, dict))
                if (d.get("error") == "rate_limit" or LIMIT.search(text)) and len(text) < 300:
                    walls.append({"at": when, "text": text.strip()})
                continue
            u = m.get("usage")
            if not u or not m.get("id"):
                continue
            p = price(m.get("model"))
            if not p:
                unknown[m.get("model")] += 1
                continue
            cc = u.get("cache_creation") or {}
            w1 = cc.get("ephemeral_1h_input_tokens", 0)
            w5 = cc.get("ephemeral_5m_input_tokens", 0)
            if not (w1 or w5):
                w5 = u.get("cache_creation_input_tokens", 0) or 0
            r = {"at": when, "stream": stream, "session": d.get("sessionId", stream), "model": m["model"],
                 "sub": bool(d.get("isSidechain") or sub_file), "in": u.get("input_tokens", 0) or 0,
                 "w": w1 + w5, "read": u.get("cache_read_input_tokens", 0) or 0, "out": u.get("output_tokens", 0) or 0}
            r["c_in"] = r["in"] * p[0] / 1e6
            r["c_w"] = (w5 * p[1] + w1 * p[2]) / 1e6
            r["c_read"] = r["read"] * p[3] / 1e6
            r["c_out"] = r["out"] * p[4] / 1e6
            r["cost"] = r["c_in"] + r["c_w"] + r["c_read"] + r["c_out"]
            r["ctx"] = r["in"] + r["w"] + r["read"]
            old = reqs.get(m["id"])           # one reply is logged once per content block
            if old is None or r["out"] >= old["out"]:
                if old:
                    r["at"] = min(old["at"], r["at"])
                reqs[m["id"]] = r
    rows = sorted(reqs.values(), key=lambda r: r["at"])
    last = {}
    for r in rows:                            # a rebuild: this conversation's cache was mostly gone
        k = (r["stream"], r["sub"])
        p = last.get(k)
        r["rebuild"] = bool(p and p["ctx"] > 20000 and r["read"] < 0.5 * p["ctx"] and r["w"] + r["in"] > 0.5 * p["ctx"])
        r["gap_min"] = (r["at"] - p["at"]).total_seconds() / 60 if p else None
        r["switched"] = bool(p and p["model"] != r["model"])
        last[k] = r
    return rows, walls, unknown


def summary(rows):
    c = sum(r["cost"] for r in rows) or 1e-9
    tok = sum(r["ctx"] + r["out"] for r in rows) or 1
    pc = lambda x: round(100 * x / c, 1)
    models = collections.Counter()
    sess = collections.Counter()
    for r in rows:
        models[r["model"]] += r["cost"]
        sess[r["session"]] += r["cost"]
    rb = [r for r in rows if r["rebuild"]]
    ctx = sorted(r["ctx"] for r in rows) or [0]
    return {
        "requests": len(rows), "sessions": len(sess), "tokens_total": tok, "list_price_usd": round(c, 2),
        "tokens": {k: sum(r[k] for r in rows) for k in ("in", "w", "read", "out")},
        "token_share_pct": {k: round(100 * sum(r[k] for r in rows) / tok, 2) for k in ("in", "w", "read", "out")},
        "cost_share_pct": {k: pc(sum(r["c_" + k] for r in rows)) for k in ("in", "w", "read", "out")},
        "subagent_cost_pct": pc(sum(r["cost"] for r in rows if r["sub"])),
        "subagent_requests": sum(r["sub"] for r in rows),
        "rebuilds": {"count": len(rb), "cost_pct": pc(sum(r["c_w"] + r["c_in"] for r in rb)),
                     "tokens": sum(r["w"] + r["in"] for r in rb),
                     "after_gap_over_60min": sum((r["gap_min"] or 0) > 60 for r in rb),
                     "after_gap_5_to_60min": sum(5 < (r["gap_min"] or 0) <= 60 for r in rb),
                     "after_model_switch": sum(r["switched"] for r in rb)},
        "cost_pct_by_context_size": {n: pc(sum(r["cost"] for r in rows if lo <= r["ctx"] < hi)) for n, lo, hi in
                                     (("under_50k", 0, 5e4), ("50k_100k", 5e4, 1e5), ("100k_200k", 1e5, 2e5),
                                      ("200k_500k", 2e5, 5e5), ("over_500k", 5e5, 1e12))},
        "context_median": int(statistics.median(ctx)), "context_p90": ctx[int(.9 * (len(ctx) - 1))], "context_max": ctx[-1],
        "models_cost_pct": {m: pc(v) for m, v in models.most_common()},
        "top_session_cost_pct": [pc(v) for _, v in sess.most_common(5)],
    }


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--match", default="")
    a.add_argument("--days", type=int, default=30)
    a.add_argument("--window", type=int, help="print every request of the N-th limit hit's window instead (0 = oldest)")
    a = a.parse_args()
    rows, walls, unknown = load(a.match, a.days)
    out = {"days": a.days, "read_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "all": summary(rows), "unpriced_models": dict(unknown), "walls": []}
    seen = []
    for w in sorted(walls, key=lambda w: w["at"]):   # parallel sessions hit the same wall together
        if seen and (w["at"] - seen[-1]).total_seconds() < 3600:
            continue
        seen.append(w["at"])
        start, how = window_start(w)
        win = [r for r in rows if start <= r["at"] <= w["at"]]
        entry = {"at": w["at"].isoformat(timespec="minutes"), "kind": kind(w["text"]), "text": w["text"],
                 "window_start": start.isoformat(timespec="minutes"), "window_from": how, "window": summary(win)}
        # cumulative weight every 15 minutes, for the gauge
        entry["curve"] = [round(sum(r["cost"] for r in win if r["at"] <= start + dt.timedelta(minutes=15 * k)), 2) for k in range(21)]
        big = sorted(win, key=lambda r: -r["cost"])[:8]
        entry["biggest_requests"] = [{"ctx": r["ctx"], "read": r["read"], "written": r["w"], "out": r["out"], "usd": round(r["cost"], 3),
                                      "rebuild": r["rebuild"], "gap_min": round(r["gap_min"], 1) if r["gap_min"] else None,
                                      "sub": r["sub"], "model": r["model"]} for r in big]
        out["walls"].append(entry)
    if a.window is None:
        print(json.dumps(out, indent=1))
    else:
        w = {"at": seen[a.window], "text": out["walls"][a.window]["text"]}
        start, _ = window_start(w)
        mins = lambda t: round((t - start).total_seconds() / 60, 1)
        chats = {}                            # conversations numbered in order of appearance, never by name
        lines = [json.dumps([mins(r["at"]), round(r["cost"], 4), r["ctx"], r["w"], r["read"], r["out"], r["rebuild"],
                             chats.setdefault(r["session"], len(chats))]) for r in rows if start <= r["at"] <= w["at"]]
        print('{"window_start": %s, "limit_minute": %s, "reset_minute": 300,\n "columns": ["minute", "usd", "ctx", "written", "read", "out", "rebuild", "chat"],\n "rows": [\n  %s\n ]}'
              % (json.dumps(start.isoformat(timespec="minutes")), mins(w["at"]), ",\n  ".join(lines)))
