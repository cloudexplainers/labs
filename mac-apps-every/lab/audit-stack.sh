#!/usr/bin/env bash
# Non-invasive Apple Silicon & disk-footprint audit for the 7 desktop apps in Brewfile.
# Reads cached Homebrew installers inside a temporary sandbox — never modifies /Applications.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ENV_HINTS=1

python3 - "$SCRIPT_DIR/Brewfile" <<'PY'
import json, plistlib, shutil, subprocess, sys, tempfile
from pathlib import Path

brewfile = Path(sys.argv[1])
casks = []
for ln in brewfile.read_text().splitlines():
    ln = ln.strip()
    if ln.startswith('cask "'):
        casks.append(ln.split('"')[1])

raw = subprocess.check_output(["brew", "info", "--cask", "--json=v2", *casks], text=True)
meta = {c["token"]: c for c in json.loads(raw[raw.find("{"):])["casks"]}

tmp = Path(tempfile.mkdtemp(prefix="audit-stack-"))
total_dl = 0.0
total_app = 0.0
arm_ok = 0

print("CASK             VERSION    DISK      ARCH")
try:
    for tok in casks:
        ver = meta[tok]["version"]
        cache_p = Path(subprocess.check_output(["brew", "--cache", "--cask", tok], text=True).splitlines()[-1].strip())
        if not cache_p.exists():
            subprocess.run(["brew", "fetch", "--cask", tok], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dl_mb = round(cache_p.stat().st_size / (1024 * 1024), 1)
        total_dl += dl_mb

        ext = tmp / tok
        ext.mkdir(parents=True, exist_ok=True)
        bundle = None
        mnt = None
        low = cache_p.name.lower()
        if low.endswith(".zip"):
            subprocess.run(["ditto", "-xk", str(cache_p), str(ext)], check=True)
            found = list(ext.rglob("*.app"))
            bundle = found[0] if found else None
        elif low.endswith(".dmg"):
            mnt = tmp / f"mnt-{tok}"
            mnt.mkdir(parents=True, exist_ok=True)
            p = subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", str(mnt), str(cache_p)], input="Y\n", text=True, capture_output=True)
            if p.returncode == 0:
                found = [x for x in mnt.iterdir() if x.suffix == ".app"] or list(mnt.rglob("*.app"))
                bundle = found[0] if found else None

        app_mb = 0.0
        archs = "unknown"
        if bundle and bundle.exists():
            kb = int(subprocess.check_output(["du", "-sk", str(bundle)], text=True).split()[0])
            app_mb = round(kb / 1024.0, 1)
            total_app += app_mb
            with open(bundle / "Contents" / "Info.plist", "rb") as fp:
                exe = plistlib.load(fp).get("CFBundleExecutable", "")
            if exe and (bundle / "Contents" / "MacOS" / exe).exists():
                archs = subprocess.check_output(["lipo", "-archs", str(bundle / "Contents" / "MacOS" / exe)], text=True).strip()
            if "arm64" in archs:
                arm_ok += 1

        if mnt:
            subprocess.run(["hdiutil", "detach", str(mnt), "-force"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"{tok:<16} {ver:<10} {app_mb:>5.1f} MB  {archs}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"TOTAL ({len(casks)} apps): {total_app:.1f} MB disk ({total_dl:.1f} MB dl) | {arm_ok}/{len(casks)} arm64")
PY
