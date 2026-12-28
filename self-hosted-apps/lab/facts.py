#!/usr/bin/env python3
"""lab/runs/*.json (the ThinkPad's own output) -> demo_output.json, with every number the video uses. Run it again after any new measurement."""
import json, re, statistics as st
from pathlib import Path
L = Path(__file__).resolve().parent; T = json.loads((L / "runs/thinkpad.json").read_text()); R = json.loads((L / "runs/runs-ladder.json").read_text())
runs = {r["label"]: r for r in T["runs"]}; read = {r["label"]: r for r in R["readings"]}; steps = [s for s in R["ladder"]["steps"] if s["app"]]
OWN = {"immich": ["immich", "immich-ml", "immich-db", "immich-redis"], "paperless": ["paperless", "paperless-redis"], "vaultwarden": ["vaultwarden", "caddy"]}


def used(label):
    v = [float(x) for x in re.findall(r"used ([\d.]+)", runs[label]["out"])]; return v, round(st.mean(v), 2)


def size(reading, app, only=None):
    c = reading["containers"]; return round(sum(c[n]["mib"] + (c[n]["swap_mib"] or 0) for n in (only or OWN.get(app, [app]))), 1)


APPS = [s["app"] for s in steps]; before, small = read["all twelve, before app fixes"], read["small PDF edition, all twelve up again"]
mib = {a: size(before, a) for a in APPS}; _, w0 = used("before changes: Windows alone, ce-lab stopped"); _, w1 = used("after the startup change: Windows alone, ce-lab stopped")
upd, _ = used("Windows Update raises memory use")
out = {f"laptop_{r['label'].replace(' ', '_')}"[:60]: {"cmd": r["cmd"], "out": r["out"], "at": r["at"], **({"note": r["note"]} if r.get("note") else {}), "on": "thinkpad"} for r in T["runs"] if "cmd" in r and "out" in r}
out["windows_alone"] = {"cmd": "mean of five readings a minute apart, no Docker", "out": f"before: {w0} GB used\nafter turning off two startup programs and restarting: {w1} GB used", "values": {"before": w0, "after": w1}, "note": "part of the drop may be the restart itself", "on": "thinkpad"}
raw = [l for l in runs["before changes: Windows alone, ce-lab stopped"]["out"].split("\n") if " used " in l]
out["windows_reading"] = {"cmd": "powershell, once a minute: memory in use on Windows alone", "out": "\n".join(raw), "on": "thinkpad"}
out["update_rise"] = {"cmd": "memory in use while Windows Update installed", "out": f"{upd[0]} GB to {upd[-1]} GB in 4 minutes", "values": {"from": upd[0], "to": upd[-1]}, "on": "thinkpad"}
out["ladder"] = {"cmd": "python3 measure.py ladder (docker stats after each app settled)", "out": "\n".join(f"{s['app']:14} {s['app_mib']:7.1f} MiB   swap in use after it {s['swap_used_mib']:5} MiB   answers: {s['answers']}" for s in steps), "note": "empty apps, right after starting", "on": "thinkpad"}
out["settled"] = {"cmd": "all twelve running, each app's memory plus its swap", "out": "\n".join(f"{a:14} {mib[a]:7.1f} MiB" for a in APPS) + f"\nall twelve     {sum(mib.values()):7.1f} MiB, of it {before['all_apps_swap_mib']} MiB moved to the drive (swap)", "values": mib, "total_mib": round(sum(mib.values())), "swap_mib": round(before["all_apps_swap_mib"]), "on": "thinkpad"}
out["pages"] = {"cmd": "first page of every app, all twelve running", "out": "\n".join(f"{a:14} {s:.3f} s" for a, s in before["page_s"].items()), "slowest_s": max(before["page_s"].values()), "answering": sum(v is not None for v in before["page_s"].values()), "on": "thinkpad"}
out["stumble"] = {"cmd": "while Pi-hole was starting (about 12:38 PM), a check from another computer", "out": "Immich and Jellyfin each failed to answer within 8 seconds; about a minute later every app started so far answered again", "on": "thinkpad"}
s0, s1 = size(before, "stirling"), size(small, "stirling")
out["small_pdf"] = {"cmd": "docker compose -f compose.yaml -f compose.light.yaml up -d stirling", "out": f"Stirling PDF, memory plus swap: {s0} MiB with the normal edition, {s1} MiB with the ultra-lite edition\nfree for apps: {before['available_mib']} MiB before, {small['available_mib']} MiB after", "values": {"before": s0, "after": s1}, "on": "thinkpad"}
out["vaultwarden"] = {"cmd": "the password app on its own, memory plus swap", "out": f"{size(before, 'v', ['vaultwarden'])} MiB", "values": size(before, "v", ["vaultwarden"]), "on": "thinkpad"}
gb = lambda g: round(g * 10); k = {a: max(1, round(m / 100)) for a, m in mib.items()}
out["keys"] = {"cmd": "one key = about 100 MB, rounded", "values": {"windows": gb(w0), "windows_after": gb(w1), "linux": round(R["ladder"]["steps"][0]["used_mib"] / 100), "share": 30, "total": round(sum(mib.values()) / 100), "swap": round(before["all_apps_swap_mib"] / 100), "stirling_small": round(s1 / 100), **k}}
out["keys"]["out"] = json.dumps(out["keys"]["values"])
cmd = "# compose.yaml: the first lines for Immich"
out["one_app"] = {"cmd": cmd, "out": __import__("subprocess").run("grep -A 2 '^  immich:' compose.yaml", shell=True, cwd=L, capture_output=True, text=True).stdout.rstrip()}
extra = L / "runs/steps.json"
if extra.exists():
    out.update(json.loads(extra.read_text()))
    c = out["compose_up"]; c["out"] = re.sub(r"(Started) {2,}", r"\1   ", c["out"]); c["note"] += " The gap before the times is narrowed here so the text can be shown bigger."
(L.parent / "demo_output.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n"); print(out["keys"]["out"]); print(out["settled"]["out"]); print(out["windows_alone"]["out"], out["vaultwarden"]["out"], out["pages"]["slowest_s"])
