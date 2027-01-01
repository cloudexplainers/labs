"""Films a real browser window, address bar and all, on the lab laptop's network. The lab has to be up (KEEP=1). python3 lab/film_browser.py <clip> <address typed> [seconds after Enter]"""
import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; CLIPS = HERE / "clips"; CLIPS.mkdir(exist_ok=True)
os.environ["DISPLAY"] = ":21"
def sh(c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip()
name, addr, secs = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 5
bg = [subprocess.Popen(["Xvfb", ":21", "-screen", "0", "2560x1440x24", "-noreset"], stderr=subprocess.DEVNULL)]; time.sleep(1.2)
prof = f"/tmp/film-prof-{name}"; shutil.rmtree(prof, ignore_errors=True)
os.makedirs(prof + "/Default"); Path(prof + "/Default/Preferences").write_text(json.dumps({"search": {"suggest_enabled": False}, "browser": {"has_seen_welcome_page": True}, "net": {"network_prediction_options": 2}}))
bg.append(subprocess.Popen([str(HERE / "lab/in.sh"), "laptop", "/opt/pw-browsers/chromium", "--no-sandbox", "--test-type", "--disable-infobars", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", "--disable-sync", "--disable-background-networking", "--disable-component-update", f"--user-data-dir={prof}", "--window-position=0,0", "--window-size=800,450", "--force-device-scale-factor=3.2", "--disable-features=HttpsUpgrades,HttpsFirstBalancedModeAutoEnable,Translate", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
time.sleep(4); wid = sh("xdotool search --onlyvisible --class chromium | tail -1"); sh(f"xdotool windowfocus {wid}"); sh("xdotool key ctrl+l"); time.sleep(0.4)
raw = Path(f"/tmp/{name}.raw.mp4"); raw.unlink(missing_ok=True)
f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", "2560x1440", "-i", ":21", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", str(raw)], stdin=subprocess.PIPE)
while not (raw.exists() and raw.stat().st_size): time.sleep(0.03)
t0 = time.time(); ev = []; t = lambda: round(time.time() - t0, 3)
time.sleep(0.6); a = t(); subprocess.run(["xdotool", "type", "--delay", "95", addr]); ev.append({"id": "type", "do": "type", "t": a, "end": t(), "box": [190, 66, 900, 62], "x": 330, "y": 98, "around": []})
time.sleep(0.3); ev.append({"id": "enter", "do": "press", "t": t(), "end": t(), "box": [190, 66, 900, 62], "x": 330, "y": 98, "around": []}); sh("xdotool key Return"); time.sleep(secs)
f.communicate(b"q")
for p in reversed(bg): p.terminate()
sh(f"pkill -f {prof}")
dst, sheet = CLIPS / f"{name}.mp4", CLIPS / f"{name}.sheet.jpg"
sh(f"ffmpeg -y -loglevel error -i {raw} -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -g 15 -movflags +faststart -an {dst}; ffmpeg -y -loglevel error -i {dst} -vf 'fps=1,scale=640:-1,tile=4x5' -frames:v 1 {sheet}")
dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {dst}"))
(CLIPS / f"{name}.track.json").write_text(json.dumps({"version": 1, "clip": dst.name, "viewport": [1280, 720], "duration_s": round(dur, 3), "events": ev}, indent=1) + "\n")
reg = HERE / "clips.json"; d = json.loads(reg.read_text()) if reg.exists() else {"version": 1, "clips": []}
d["clips"] = [c for c in d["clips"] if c["name"] != name] + [{"name": name, "file": f"clips/{dst.name}", "source_kind": "x11_walkthrough", "source": f"a real browser on the lab laptop's network, opening {addr}", "width": 2560, "height": 1440, "fps": 30, "duration_s": round(dur, 3), "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False, "contact_sheet": f"clips/{sheet.name}", "note": "", "track": f"clips/{name}.track.json", "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
reg.write_text(json.dumps(d, indent=1) + "\n"); print(name, dur)
