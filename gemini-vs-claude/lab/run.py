#!/usr/bin/env python3
"""Sends every test to the model behind each free plan: Gemini Helium through Google's API, Claude Sonnet 5.6 through Claude Code signed in to a normal plan.

  python3 run.py [--only keys,fold] [--who gemini|claude] [--jobs 4] [--smoke] [--max-gemini 330]

Same one-line instructions, no tools, no web, each at its default thinking (Claude: medium), a fresh chat each run.
Every answer goes to results/<test>.jsonl; a finished run is skipped, so it can be stopped and started again.
A budget stops it: --max-gemini counts every Gemini request ever made here, failures included.
"""
import argparse, base64, concurrent.futures as cf, json, os, pathlib, subprocess, sys, tempfile, threading, time
os.environ["CE_AGY"] = "0"
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(HERE), str(ROOT)]
import tests as T
OUT = HERE / "results"; OUT.mkdir(exist_ok=True); SYSTEM = "You are a helpful assistant."
GEMINI, CLAUDE, PAINT, LOCK = "gemini-helium", "claude-sonnet-5-6", "gemini-nano-banana-3", threading.Lock()
COUNT = OUT / "gemini_requests.txt"; MAX = 330
def spend():
    with LOCK:
        n = int(COUNT.read_text()) if COUNT.exists() else 0
        if n >= MAX: raise RuntimeError(f"stopped: {n} Gemini requests, the budget")
        COUNT.write_text(str(n + 1))
_c = threading.local()
def client():
    import gemini_client as g
    if not hasattr(_c, "c"): _c.c = g._client(g.gemini_api_key())
    return g, _c.c
def generate(c, contents, cfg, model):
    """One request, up to 4 tries. Every try is counted, so the budget is a real cap (gemini_client._generate retries unseen)."""
    from google.genai import types
    for i in range(4):
        spend()
        try: return c.models.generate_content(model=model, contents=contents, config=types.GenerateContentConfig(**cfg))
        except Exception:
            if i == 3: raise
            time.sleep(15 * (i + 1))
MIME = {".png": "image/png", ".jpg": "image/jpeg"}

def ask_gemini(turns, model=GEMINI, save=None):
    from google.genai import types
    g, c = client(); hist, texts, usage, ups = [], [], [], []
    try:
        for t in turns:
            ps = []
            for p in t:
                if "text" in p: ps.append(types.Part.from_text(text=p["text"]))
                elif "image" in p: ps.append(types.Part.from_bytes(data=pathlib.Path(p["image"]).read_bytes(), mime_type=MIME[pathlib.Path(p["image"]).suffix]))
                else: u = g._upload(c, pathlib.Path(p["file"])); ups.append(u); ps.append(types.Part.from_uri(file_uri=u.uri, mime_type=u.mime_type))
            hist.append(types.Content(role="user", parts=ps))
            r = generate(c, hist, {} if save else {"system_instruction": SYSTEM}, model); cand = r.candidates[0].content; hist.append(cand)
            for p in cand.parts or []:
                if save and getattr(p, "inline_data", None) and p.inline_data.data: save.write_bytes(p.inline_data.data)
            texts.append("".join(p.text for p in cand.parts or [] if getattr(p, "text", None) and not getattr(p, "thought", False)).strip()); usage.append(json.loads(r.usage_metadata.model_dump_json(exclude_none=True)))
        return {"texts": texts, "usage": usage, "model_reported": getattr(r, "model_version", None)}
    finally:
        for u in ups:
            try: c.files.delete(name=u.name)
            except Exception: pass

def ask_agentic(turns, model=GEMINI):
    """Google's Interactions API, called directly: the installed google-genai (2.19) doesn't know "processing": "agentic"."""
    import urllib.error, urllib.request
    g, c = client(); (v, q), = turns; u = g._upload(c, pathlib.Path(v["file"]))
    try:
        body = {"model": model, "system_instruction": SYSTEM, "store": False, "input": [{"type": "video", "uri": u.uri, "mime_type": u.mime_type, "processing": "agentic"}, {"type": "text", "text": q["text"]}]}
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(body).encode(), {"x-goog-api-key": g.gemini_api_key(), "Content-Type": "application/json"})
        for i in range(4):
            spend()
            try: d = json.load(urllib.request.urlopen(req, timeout=600)); break
            except urllib.error.HTTPError as e:
                why = f"HTTP {e.code}: {e.read().decode()[:500]}"
                if i == 3 or e.code < 429: raise RuntimeError(why)
                time.sleep(15 * (i + 1))
        steps = d.get("steps") or []; out = [p.get("text", "") for s in steps if s.get("type") == "model_output" for p in s.get("content", [])]
        if not out: raise RuntimeError("no answer: " + json.dumps(d)[:500])
        return {"texts": ["".join(out).strip()], "usage": [d.get("usage")], "model_reported": d.get("model"), "steps": [s.get("type") for s in steps], "thoughts": [p.get("text") for s in steps if s.get("type") == "thought" for p in s.get("summary") or []]}
    finally:
        try: c.files.delete(name=u.name)
        except Exception: pass

def ask_claude(turns, cwd):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GEMINI", "GOOGLE"))}; sid, texts, usage, models = None, [], [], set()
    for t in turns:
        content = [{"type": "text", "text": p["text"]} if "text" in p else {"type": "image", "source": {"type": "base64", "media_type": MIME[pathlib.Path(p["image"]).suffix], "data": base64.b64encode(pathlib.Path(p["image"]).read_bytes()).decode()}} for p in t]
        cmd = ["claude", "-p", "--model", CLAUDE, "--effort", "medium", "--system-prompt", SYSTEM, "--tools", "", "--setting-sources", "", "--safe-mode", "--strict-mcp-config", "--disable-slash-commands",
               "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"] + (["--resume", sid] if sid else [] if len(turns) > 1 else ["--no-session-persistence"])
        r = subprocess.run(cmd, input=json.dumps({"type": "user", "message": {"role": "user", "content": content}}) + "\n", capture_output=True, text=True, cwd=cwd, env=env, timeout=900)
        ev = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]; d = next((e for e in reversed(ev) if e.get("type") == "result"), None)
        if r.returncode or not d or d.get("is_error"): raise RuntimeError((r.stderr[-300:] + str(d))[-600:])
        sid = d.get("session_id"); texts.append(d["result"]); usage.append(d.get("usage")); models |= {e["message"]["model"] for e in ev if e.get("type") == "assistant"}
    return {"texts": texts, "usage": usage, "model_reported": sorted(models)}

def one(job):
    test, who, key, n = job; turns, as_ = T.parts(test, key, who); paint = test == "picture" and who == "gemini"
    row = {"test": test, "who": who, "key": key, "run": n, "as": as_, "model": PAINT if paint else GEMINI if who == "gemini" else CLAUDE, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with tempfile.TemporaryDirectory(prefix="chat-") as cwd:
        t0 = time.time()
        try: row |= ask_agentic(turns) if test == "agentic" else ask_gemini(turns, row["model"], OUT / f"picture_gemini_{n}.png" if paint else None) if who == "gemini" else ask_claude(turns, cwd); row["seconds"] = round(time.time() - t0, 2); row["grade"] = T.grade(test, key, row["texts"])
        except Exception as e: row["error"] = f"{type(e).__name__}: {e}"[-600:]
    with LOCK:
        with open(OUT / f"{test}.jsonl", "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(test, who, key, n, row.get("seconds"), (row.get("grade") or {}).get("pass"), (row.get("error") or "")[:200], flush=True); return row

def done():
    D = set()
    for f in OUT.glob("*.jsonl"):
        for l in f.read_text().splitlines():
            r = json.loads(l)
            if "error" not in r: D.add((r["test"], r["who"], r["key"], r["run"]))
    return D

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--only"); a.add_argument("--who"); a.add_argument("--jobs", type=int, default=4); a.add_argument("--smoke", action="store_true"); a.add_argument("--max-gemini", type=int, default=330); a = a.parse_args(); MAX = a.max_gemini
    D = done(); jobs = [(t, w, k, i) for t, ks in T.TESTS.items() if not a.only or t in a.only.split(",") for k, n in (list(ks.items())[:1] if a.smoke else ks.items()) for i in range(1 if a.smoke else n) for w in T.ONLY.get(t, ("gemini", "claude")) if a.who in (None, w)]
    jobs = [j for j in jobs if j not in D]; print(len(jobs), "runs to do")
    with cf.ThreadPoolExecutor(a.jobs) as ex: R = list(ex.map(one, jobs))
    print("DONE, errors:", sum("error" in r for r in R), "Gemini requests so far:", COUNT.read_text() if COUNT.exists() else 0)
