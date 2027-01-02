#!/usr/bin/env python3
"""Two papers that arrive later: the repair slip, as a crumpled photo taken with a phone (repair.jpg), and an electricity bill as a PDF, for the email (december-bill.pdf)."""
import io, re
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; src = (H / "papers.py").read_text(); ns = {}
exec("MON = " + re.search(r"MON = (.*)", src)[1] + "\n" + src[src.index("D = lambda"):src.index("SANS =")] + "\nSANS = \"'DejaVu Sans',sans-serif\"", ns)
slip = ns["receipt"]("CORNER APPLIANCES", "Repair visit", "December 30, 2026", [("New door seal", 0), ("Work, 1 hour", 0)], "Washing machine WM-700. Paid by your warranty.")
bill = ns["letter"]("Riverside Electric", "#1d6f8f", "December 31, 2026", "Your electricity bill", ["Thank you for being our customer. This is your bill for December."], ns["SANS"], [("Electricity used", "268 kWh"), ("Price per kWh", "$0.27"), ("Amount due", "$72.36"), ("Pay before", "January 14, 2027")])
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(device_scale_factor=2); pg.set_content(f"<body style='margin:0;display:inline-block'>{slip}</body>"); im = Image.open(io.BytesIO(pg.locator("body > div").screenshot())).convert("RGB")
    pg.set_content(f"<body style='margin:0'>{bill}</body>"); pg.pdf(path=str(H / "december-bill.pdf"), width="1000px", height="1290px", print_background=True); b.close()
w, h = im.size; a = np.asarray(im).astype(float); y, x = np.mgrid[0:h, 0:w]; rng = np.random.default_rng(4); shade = np.ones((h, w))
for _ in range(16):         # creases: a line with a light side and a dark side
    t, c = rng.uniform(0, np.pi), rng.uniform(.15, .85); d = (x / w - .5) * np.cos(t) + (y / h - .5) * np.sin(t) - (c - .5); shade += .085 * np.sign(d) * np.exp(-np.abs(d) * 14)
im = Image.fromarray((a * shade[..., None]).clip(0, 255).astype("uint8")).convert("RGBA")
W, Hh = 1800, 2400; tab = np.zeros((Hh, W, 3)); yy, xx = np.mgrid[0:Hh, 0:W]; g = np.sin(yy / 31 + 2.2 * np.sin(xx / 420)) * 7 + np.sin(yy / 7.3 + xx / 300) * 3; tab[:] = (133, 92, 58); tab += g[..., None]; tab[(yy % 600) < 5] *= .6
bg = Image.fromarray(tab.clip(0, 255).astype("uint8")); s = im.resize((1240, int(h * 1240 / w)))
def persp(src, dst):
    M = []
    for (X, Y), (u, v) in zip(dst, src): M += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]
    return np.linalg.solve(np.array(M, float), np.array(src, float).reshape(8))
sw, sh = s.size; x0, y0 = 250, 560; q = [(x0 + 90, y0), (x0 + 1230, y0 + 60), (x0 + 1290, y0 + sh + 90), (x0 - 20, y0 + sh + 10)]
lay = s.transform((W, Hh), Image.PERSPECTIVE, persp([(0, 0), (sw, 0), (sw, sh), (0, sh)], q), Image.BICUBIC)
sha = Image.new("L", (W, Hh), 0); sha.paste(lay.getchannel("A"), (16, 26)); bg = Image.composite(Image.new("RGB", (W, Hh), (30, 18, 10)), bg, sha.filter(ImageFilter.GaussianBlur(22)).point(lambda v: v * .6)); bg.paste(lay, (0, 0), lay)
o = np.asarray(bg.filter(ImageFilter.GaussianBlur(1.1))).astype(float); o *= (1.06 - .34 * (xx / W * .6 + yy / Hh * .4))[..., None]; o += rng.normal(0, 4, (Hh, W, 1)); Image.fromarray(o.clip(0, 255).astype("uint8")).save(H / "repair.jpg", quality=84)
