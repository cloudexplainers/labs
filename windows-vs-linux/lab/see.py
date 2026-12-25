#!/usr/bin/env python3
"""Reads a virtual PC's screen (runs on os-lab): what it says, where, and waits for words to appear.
  see.py PC              the screen's lines of text with their boxes, and /lab/see-PC.png
  see.py PC do STEP...   steps: click:WORDS  dbl:WORDS  right:WORDS  at:X,Y  key:meta_l+r  type:TEXT  wait:WORDS[@SECONDS]  sleep:S"""
import csv, io, os, re, subprocess, sys, time
from pc import Qmp


def lines(q, png=None):
    """[(text, [x, y, w, h])], one per line of words read on the screen (read at twice its size, both polarities)."""
    png = png or f"/lab/see-{q.name}.png"
    ocr = f"/tmp/ocr-{os.getpid()}.png"
    q.shot(png)
    out = []
    for flip in ([], ["-negate"]):
        subprocess.run(["convert", png, "-colorspace", "Gray", *flip, "-resize", "200%", ocr], check=True)
        t = subprocess.run(["tesseract", ocr, "-", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
        rows = {}
        for r in csv.DictReader(io.StringIO(t), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["level"] == "5" and float(r["conf"]) > 35 and r["text"].strip():
                rows.setdefault((r["block_num"], r["par_num"], r["line_num"]), []).append((r["text"], *(int(r[k]) // 2 for k in ("left", "top", "width", "height"))))
        for ws in rows.values():
            x, y = min(w[1] for w in ws), min(w[2] for w in ws)
            box = [x, y, max(w[1] + w[3] for w in ws) - x, max(w[2] + w[4] for w in ws) - y]
            text = " ".join(w[0] for w in ws)
            if not any(text == o[0] and abs(o[1][1] - y) < 8 for o in out):
                out.append((text, box))
    return sorted(out, key=lambda o: (o[1][1] // 12, o[1][0]))


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def find(q, words):
    """The box of the line that is WORDS, else of the shortest line holding them; None when the screen does not say it."""
    hit = [l for l in lines(q) if norm(words) in norm(l[0])]
    return min(hit, key=lambda l: (norm(l[0]) != norm(words), len(l[0])))[1] if hit else None


def wait(q, words, secs=60):
    end = time.time() + secs
    while True:
        for w in words.split("|"):
            b = find(q, w)
            if b:
                return b
        if time.time() > end:
            raise SystemExit(f"never saw {words!r}; the screen says:\n" + "\n".join(t for t, _ in lines(q)))
        time.sleep(0.5)


def do(q, step, film=None):
    k, _, v = step.partition(":")
    if k in ("click", "dbl", "right"):
        b = wait(q, v, 20)
        n, btn = (2 if k == "dbl" else 1), ("right" if k == "right" else "left")
        film.click(norm(v).replace(" ", "-"), b, b=btn, n=n) if film else q.click(b[0] + b[2] / 2, b[1] + b[3] / 2, b=btn, n=n)
    elif k == "at":
        x, y = map(float, v.split(","))
        film.click(f"at-{int(x)}-{int(y)}", [x - 10, y - 10, 20, 20]) if film else q.click(x, y)
    elif k == "key":
        q.keys(*v.split("+"))
    elif k == "type":
        q.text(v)
    elif k == "sleep":
        time.sleep(float(v))
    elif k == "wait":
        w, _, s = v.partition("@")
        wait(q, w, float(s or 60))
    else:
        raise SystemExit(f"unknown step {step}")


if __name__ == "__main__":
    q = Qmp(sys.argv[1])
    for s in sys.argv[3:]:
        do(q, s)
        time.sleep(0.4)
    for t, b in lines(q):
        print(b, t)
