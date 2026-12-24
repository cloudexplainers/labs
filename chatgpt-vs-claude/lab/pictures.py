#!/usr/bin/env python3
"""The birthday picture, two tries each: ChatGPT with its built-in image tool, Claude (which has none) drawing it as SVG code."""
import concurrent.futures as cf, json, pathlib, re, subprocess, tempfile, time
import run
from tests import PICTURE, SVG_PICTURE
P = pathlib.Path(__file__).parent / "pictures"; P.mkdir(exist_ok=True)
HOME = pathlib.Path.home() / ".codex/generated_images"
def gpt(n):
    m = run.MODELS["free"]["chatgpt"]; bare = list(run.BARE); 
    for f in ("image_generation", "code_mode_host"): i = bare.index(f); del bare[i-1:i+1]   # its picture tool runs through code mode
    with tempfile.TemporaryDirectory(prefix="chat-") as d:
        ins = pathlib.Path(d) / "instructions.md"; ins.write_text(run.SYSTEM + "\n"); t0 = time.time()
        r = subprocess.run(["codex", "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "-s", "read-only", "-m", m, "-c", 'model_reasoning_effort="medium"',
             "-c", f'model_instructions_file="{ins}"', "-c", 'web_search="disabled"', *bare, "-"], input=PICTURE, capture_output=True, text=True, cwd=d, timeout=600)
    s = round(time.time() - t0, 1); ev = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]; tid = next((e["thread_id"] for e in ev if e.get("type") == "thread.started"), "?")
    made = sorted((HOME / tid).rglob("*.png")) if (HOME / tid).exists() else []
    if made: (P / f"chatgpt-{n}.png").write_bytes(made[-1].read_bytes())
    return {"who": "chatgpt", "n": n, "model": m, "seconds": s, "made": len(made), "items": [e["item"].get("type") for e in ev if e.get("type") == "item.completed"],
            "said": [e["item"].get("text", e["item"].get("message", ""))[:400] for e in ev if e.get("type") == "item.completed"], "err": r.stderr[-300:] if not made else ""}
def cl(n):
    with tempfile.TemporaryDirectory(prefix="chat-") as d: t0 = time.time(); r = run.ask_claude(run.MODELS["free"]["claude"], SVG_PICTURE, d)
    m = re.search(r"<svg.*</svg>", r["text"], re.S); (P / f"claude-{n}.svg").write_text(m.group(0) if m else r["text"])
    return {"who": "claude", "n": n, "model": r["model_reported"], "seconds": round(time.time() - t0, 1), "svg_found": bool(m), "tool_calls": r["tool_calls"]}
with cf.ThreadPoolExecutor(2) as ex: rows = [f.result() for f in [ex.submit(gpt, 1), ex.submit(gpt, 2)] + ([] if (P / "claude-2.svg").exists() else [ex.submit(cl, 1), ex.submit(cl, 2)])]
if (P / "pictures.json").exists(): rows += [r for r in json.loads((P / "pictures.json").read_text()) if r["who"] == "claude" and not any(x["who"] == "claude" for x in rows)]
(P / "pictures.json").write_text(json.dumps(rows, indent=1)); print(json.dumps(rows, indent=1))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for n in (1, 2):
        pg = b.new_page(viewport={"width": 1024, "height": 1024}); pg.set_content(f'<style>body{{margin:0}}svg{{width:1024px;height:1024px;display:block}}</style>' + (P / f"claude-{n}.svg").read_text()); pg.wait_for_timeout(400); pg.screenshot(path=str(P / f"claude-{n}.png"))
    b.close()
