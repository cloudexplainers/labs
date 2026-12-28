#!/usr/bin/env python3
"""Films the apps being used, for the video's walkthrough scenes: python3 film.py <take> [<take> ...]   (takes are in takes.py)

Same recorder as scripts/record_clip.py --walkthrough (Chrome's own screencast at 2x, and a track of every action), with two additions: a take may sign in
off camera first, and the server is called "thinkpad" here, a name the browser is told to find at LAB_HOST. Any name but localhost behaves like a real server does.
Env: LAB_HOST (default 127.0.0.1), CHROME (a Chromium to use), OUT (default ../clips)"""
import base64, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; VIDEO = HERE.parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT / "scripts"))
import record_clip as rc  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
CLIPS = Path(os.environ.get("OUT", VIDEO / "clips")); CLIPS.mkdir(parents=True, exist_ok=True); STATES = Path(tempfile.gettempdir()) / "p273-logins"; STATES.mkdir(exist_ok=True)
HOST = os.environ.get("LAB_HOST", "127.0.0.1"); NAME = "thinkpad"; W, H, SCALE = 1280, 720, 2.0


def browser(p):
    kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
    return p.chromium.launch(args=["--hide-scrollbars", "--no-proxy-server", f"--host-resolver-rules=MAP {NAME} {HOST}"], **kw)


def context(b, state=None, scale=SCALE, size=(W, H), **kw):
    f = STATES / f"{state}.json"
    return b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale, ignore_https_errors=True, storage_state=str(f) if state and f.exists() else None, locale="en-US", timezone_id="America/New_York", accept_downloads=True, **kw)


def act_on(page, a, size):
    """One action, as record_clip does it; returns (time, box, around)."""
    kind = a["action"]; loc = page.locator(a["selector"]).nth(a.get("nth", 0)) if a.get("selector") else None; box = None
    if a.get("at"):
        x, y, w, h = (*map(float, a["at"]), 2.0, 2.0)[:4]; box = {"x": x, "y": y, "width": w, "height": h}
    if loc is not None and kind != "files":
        loc.wait_for(state="visible", timeout=a.get("timeout", 20) * 1000)
        if a.get("into", True):
            loc.scroll_into_view_if_needed(timeout=10_000)
        box = loc.bounding_box()
    around = page.evaluate(rc.AROUND_JS, [box["x"], box["y"], box["width"], box["height"]]) if box else None
    if box and kind in ("click", "type", "move"):
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=10); page.wait_for_timeout(int(rc.HOVER_S * 1000))
    t = time.time()
    if kind == "click":
        page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    elif kind == "type":
        if box:
            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.keyboard.type(a["text"], delay=a.get("delay", rc.KEY_DELAY_S) * 1000)
    elif kind == "press":
        page.keyboard.press(a["key"])
    elif kind == "goto":
        page.goto(a["url"], wait_until="commit")
    elif kind == "files":
        page.locator(a["selector"]).nth(a.get("nth", 0)).set_input_files(a["files"])
    elif kind == "scroll":
        left = float(a.get("dy", 420)); page.mouse.move(*a.get("over", [size[0] / 2, size[1] / 2]))
        while abs(left) > 0.5:
            d = max(-a.get("step", 30), min(a.get("step", 30), left)); page.mouse.wheel(0, d); left -= d; page.wait_for_timeout(16)
    elif kind == "run":
        subprocess.run(a["cmd"], shell=True, check=True)
    elif kind == "wait" and a.get("for"):
        hit = page.locator(a["for"]).nth(a.get("nth", 0)); hit.wait_for(state=a.get("state", "visible"), timeout=int(a.get("timeout", 60) * 1000)); t = time.time(); box = hit.bounding_box() if a.get("state", "visible") == "visible" else None
    elif kind == "wait":
        page.wait_for_timeout(int(a.get("seconds", 1) * 1000))
    elif kind not in ("mark", "move"):
        raise ValueError(kind)
    return t, box, around


def film(name, url, actions, state=None, before=None, wait=0.6, tail=1.5, note="", save_state=None, size=(W, H), scale=SCALE, keep=True):
    frames, events, d = [], [], Path(tempfile.mkdtemp(prefix="film-"))
    with sync_playwright() as p:
        b = browser(p); c = context(b, state, scale, size); page = c.new_page()
        if before:
            before(page)
        if url:
            page.goto(url, wait_until="load", timeout=60_000)
        page.wait_for_timeout(1200); cdp = c.new_cdp_session(page)

        def on_frame(ev):
            n = f"f{len(frames):06d}.jpg"; (d / n).write_bytes(base64.b64decode(ev["data"])); frames.append((float(ev["metadata"]["timestamp"]), n)); cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})

        def guard(where):
            for _ in range(20):          # a page that is just changing has nothing to read yet
                try:
                    text = page.evaluate("() => document.body ? document.body.innerText : ''"); break
                except Exception:
                    page.wait_for_timeout(250)
            else:
                raise RuntimeError(f"{where}: the page never settled")
            bad = rc.check_pii_text(text, context=where)
            if bad:
                raise PermissionError("; ".join(sorted({f["message"] for f in bad})))
        cdp.on("Page.screencastFrame", on_frame)
        if keep:
            cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 95, "maxWidth": round(size[0] * scale), "maxHeight": round(size[1] * scale), "everyNthFrame": 1})
        page.wait_for_timeout(400); start = time.time(); page.wait_for_timeout(int(wait * 1000))
        for i, a in enumerate(actions):
            try:
                t, box, around = act_on(page, a, size); end = time.time()
            except Exception:
                page.screenshot(path=str(CLIPS / f"{name}.fail.png")); print(f"{name}: action {i + 1} ({a.get('id', a['action'])}) failed, see {name}.fail.png"); b.close(); raise
            if a["action"] != "wait" or a.get("for"):
                events.append(rc.track_event(a, i, t=t - start, end=end - start, box=box, viewport=size, around=around))
            page.wait_for_timeout(int(a.get("after", 0.7 if a["action"] != "wait" else 0) * 1000)); guard(f"{name} after action {i + 1}")
        page.wait_for_timeout(int(tail * 1000)); stop = time.time()
        if keep:
            cdp.send("Page.stopScreencast"); page.wait_for_timeout(200)
        if save_state:
            c.storage_state(path=str(STATES / f"{save_state}.json"))
        b.close()
    if not keep:
        shutil.rmtree(d); return
    (d / "f.ffconcat").write_text("\n".join(rc.concat_lines(frames, start, stop)) + "\n"); w, h = round(size[0] * scale) // 2 * 2, round(size[1] * scale) // 2 * 2; out = CLIPS / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(d / "f.ffconcat"), "-t", f"{stop - start:.3f}", "-vf", f"scale={w}:{h},fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-an", "-movflags", "+faststart", str(out)], check=True)
    secs = stop - start; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf", f"fps=1,scale=480:-2,tile=5x{max(1, int(secs) // 5 + 1)}", "-frames:v", "1", "-q:v", "4", str(CLIPS / f"{name}.sheet.jpg")], check=True)
    (CLIPS / f"{name}.track.json").write_text(json.dumps({"version": rc.TRACK_VERSION, "clip": f"{name}.mp4", "viewport": list(size), "duration_s": round(secs, 3), "events": events}))
    entry = {"name": name, "file": f"clips/{name}.mp4", "source_kind": "playwright_walkthrough", "source": (url or "").replace(HOST, NAME), "width": w, "height": h, "fps": 30, "duration_s": round(secs, 3), "sha256": rc.sha256_file(out), "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False,
             "contact_sheet": f"clips/{name}.sheet.jpg", "note": note, "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "track": f"clips/{name}.track.json"}
    rc.update_clips_manifest(CLIPS.parent / "clips.json", entry); print(f"{name}: {secs:.1f}s  " + "  ".join(f"{e['id']}@{e['t']:.1f}" for e in events)); shutil.rmtree(d)


if __name__ == "__main__":
    import takes
    for n in sys.argv[1:]:
        getattr(takes, n)()
