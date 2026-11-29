"""Tidies lab/raw_output.json (exactly what the colab CLI printed) into ../demo_output.json for the screen:
drops download progress bars and the CLI's "[Image saved to: <our Mac path>]" line, the dashed rules and file/line header of a Python traceback (the CLI ran them together
on one line) and Colab's "Open Examples" button hint, keeps the error line and Colab's pip/apt note, and keeps only
the "Usage rate" line of `colab usage` (the account's balance is the owner's, not part of the lesson)."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
raw = json.loads((HERE / "raw_output.json").read_text())
out = {}
for k, v in raw.items():
    lines = [l for l in v["out"].splitlines() if not re.match(r"^\s*\d+%\|", l)
             and not l.startswith("[Image saved to:")]
    t = "\n".join(lines)
    m = re.search(r"((?:ModuleNotFoundError|NameError): [^\n-]+)", t)
    if m:
        keep = [l for l in lines if l.startswith("----> ")] + [m.group(1)]
        if "NOTE: If your import" in t:
            keep += ["NOTE: If your import is failing due to a missing package, you can",
                     "manually install dependencies using either !pip or !apt."]
        t = "\n".join(keep)
    if k.startswith("usage"):
        t = "\n".join(l for l in lines if l.startswith("Usage rate"))
    out[k] = {"cmd": v["cmd"], "out": t.strip("\n")}
(HERE.parent / "demo_output.json").write_text(json.dumps(out, indent=1) + "\n")
print(len(out), "steps")
