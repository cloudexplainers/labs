#!/usr/bin/env python3
"""Crops the Antigravity captures the video shows out of the screenshots taken during the runs (lab/captures/,
kept out of git: a few of the full-window ones show the signed-in person's first name on the empty home screen).

Each capture was taken from the real Antigravity window while or right after the run named in ag_runs.json or
ag_probes.json. The crops below hold only the conversation, a menu or the built-in browser: no account name, no
other project. Nothing is retouched; a crop is the only edit.  Run: python3 lab/shots.py"""
from pathlib import Path

from PIL import Image

LAB = Path(__file__).resolve().parent
SRC = LAB / "captures"
DST = LAB.parent / "scenes" / "assets"
CROPS = {
    # name: (source, box or None for the whole capture)
    "ag_fix_neon.jpg": ("ag-neonmed2-steps.jpg", (0, 0, 1101, 765)),          # neon-fix-2: the request and its 10 steps
    "ag_fix_opus.jpg": ("ag-opus2-steps-answer.jpg", (0, 0, 1101, 850)),      # opus-fix-2: 4 steps and the answer
    "ag_models.jpg": ("ag-model-menu-effort.jpg", (22, 20, 1078, 400)),       # the model menu and its thinking levels
    "ag_fix_hydrogen.jpg": ("ag-hydrogen1-steps.jpg", (0, 0, 1101, 850)),     # hydrogen-fix-1: the free plan's model
    "ag_review.jpg": ("ag-review-pane-window.jpg", None),                     # review-fix-1: the Review pane and its diff
    "ag_perms.jpg": ("ag-permissions-menu.jpg", (600, 14, 1406, 356)),        # Local Permissions: three presets
    "ag_approve.jpg": ("ag-feature-approve-card.jpg", (0, 0, 1222, 960)),     # feature-1: the one approval it asked for
    "ag_browser.jpg": ("ag-feature-browser-window.jpg", None),                # feature-1: its browser at work
    "ag_browser2.jpg": ("ag-feature-browser-window2.jpg", None),              # feature-1: the step before, same check
    "ag_browser_pane.jpg": ("ag-feature-browser-pane.jpg", (0, 0, 1232, 968)),
    "ag_verified.jpg": ("ag-feature-done-verification.jpg", (0, 176, 924, 1156)),
    "ag_probe_claude.jpg": ("ag-probe-claude.jpg", (0, 0, 1357, 350)),        # CLAUDE.md only: "unknown"
    "ag_probe_agents.jpg": ("ag-probe-agents.jpg", (0, 0, 1357, 350)),        # AGENTS.md only: the rule
    "ag_composer.jpg": ("ag-composer-auto.jpg", None),                        # the message box: project, model, preset
}
# Claude Code's own screenshot from its feature-2 run (the dark.png its check script wrote and it then read),
# copied from /tmp/darkcheck: the page in dark mode after the click,
# cropped to the page's card (the rest of the 1280x720 screenshot is empty dark background).
PNG_CROPS = {"cc_dark.png": ("cc-feature2-dark.png", (380, 44, 900, 480))}
DST.mkdir(parents=True, exist_ok=True)
for name, (src, box) in PNG_CROPS.items():
    im = Image.open(SRC / src).convert("RGB").crop(box)
    im.save(DST / name)
    print(f"{name:24s} {im.size[0]}x{im.size[1]}")
for name, (src, box) in CROPS.items():
    im = Image.open(SRC / src).convert("RGB")
    if box:
        im = im.crop(box)
    im.save(DST / name, quality=93)
    print(f"{name:24s} {im.size[0]}x{im.size[1]}")
