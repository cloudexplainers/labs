#!/usr/bin/env python3
"""P264: a model just too big for a 16 GB card whose `ollama ps` line is honest, and the full-card speed at a known card temperature.
Run beside gpu_lab.py after it and cast_lab.py are done: python3 toobig_lab.py -> the same raw.json, keys toobig.* and warm.*"""
import json, re, shutil, subprocess, sys, threading, time
import gpu_lab as L

TRY = sys.argv[1:] or ["mistral-small3.2:24b", "qwen3:30b", "llama3.1:8b-instruct-fp16"]     # stop at the first honest split
Q = "nvidia-smi --query-gpu=temperature.gpu,clocks.sm,power.draw,utilization.gpu --format=csv,noheader"


def temp(key):
    L.sh(f"{key}.temp", "nvidia-smi --query-gpu=temperature.gpu,clocks.sm --format=csv")


def timed(key, model, runs=2, **opts):
    """measure(), with the card's temperature and clock read every second while it runs."""
    rows, on = [], [True]

    def watch():
        while on[0]:
            rows.append([round(time.time() - t0, 1), subprocess.run(Q, shell=True, capture_output=True, text=True).stdout.strip()]); time.sleep(1)
    t0 = time.time(); th = threading.Thread(target=watch); th.start()
    try:
        d = L.measure(key, model, runs=runs, **opts)
    finally:
        on[0] = False; th.join()
    L.keep(f"{key}.temps", Q + "   # every second during the measurement", "\n".join(f"{t} s  {r}" for t, r in rows), data=rows)
    temp(key)
    return d


def honest(model, d):
    disk = next(m["size"] for m in L.api("/api/tags")["models"] if m["name"] == model)
    p = d["ps"][0]; used = int(re.search(r"(\d+) MiB", d["vram_loaded"])[1]) * 2**20
    split = p["size_vram"] < p["size"] * 0.99
    # a loaded model is never smaller than its file; mistral-small3.2 passed a looser 0.9 at first (4%/96% with 37 of 41 layers on the card)
    ok = split and p["size"] >= disk and abs(p["size_vram"] - used) < 0.15 * used
    L.keep(f"toobig.{model}.check", "is the ollama ps line honest?", json.dumps({"disk": disk, "ps_size": p["size"], "ps_on_card": p["size_vram"], "nvidia_smi_used": used, "split": split, "honest": ok}))
    return ok


def main():
    L.serve("toobig")
    for m in TRY:
        if shutil.disk_usage("/content").free < 40e9:
            L.sh("toobig.rm", "ollama rm gemma4:26b")
        L.sh(f"toobig.pull.{m}", f"ollama pull {m} 2>&1 | tail -1 | cut -c1-200; ollama list")
        d = timed(f"toobig.{m}", m)
        if not d:
            continue
        L.cam(f"toobig.{m}.ps", "ollama ps"); L.cam(f"toobig.{m}.list", "ollama list")
        L.sh(f"toobig.{m}.log", f"grep -iE 'offload' {L.LOGD}/toobig.log | tail -6 | cut -c1-260")
        if honest(m, d):
            L.keep("toobig.pick", "the first with an honest split", m); break
    else:
        L.keep("toobig.pick", "the first with an honest split", "none")
    if sys.argv[1:]:
        return                                     # named models: only those, no temperature runs
    # the full card, straight after (warm), then again once the card has cooled: is temperature what moves 33.9 to 27.5?
    timed("warm.33", L.FITS, runs=3, num_gpu=33)
    subprocess.run(["ollama", "stop", L.FITS], capture_output=True)
    for _ in range(40):
        if int(subprocess.run("nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader", shell=True, capture_output=True, text=True).stdout) <= 55:
            break
        time.sleep(10)
    temp("cool.before")
    timed("cool.33", L.FITS, runs=3, num_gpu=33)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        L.keep("error.toobig", "toobig", traceback.format_exc())
    L.stop(); print("TOOBIG DONE", flush=True)
