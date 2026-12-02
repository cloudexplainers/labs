"""Runs on the GPU machine: every command of the video, in order, in this folder. Writes /content/raw_output.json."""
import json, os, subprocess, sys, time

OUT = "/content/raw_output.json"
steps = json.load(open(OUT)) if os.path.exists(OUT) and "--resume" in sys.argv else {}
Q = '"What is the restocking fee on an opened item?"'
Q2 = '"Do you ship to Canada?"'
Q3 = '"What do you charge for a return label?"'
RUN = [
    ("gpu", "nvidia-smi --query-gpu=name,memory.total --format=csv"),
    ("ls_docs", "ls docs"),
    ("cat_returns", "cat docs/returns.md"),
    ("ask_base", f"python3 ask.py {Q}"),
    ("quiz_base", "python3 quiz.py base"),
    ("index", "python3 index.py"),
    ("ask_rag", f"python3 ask.py --rag {Q}"),
    ("quiz_rag", "python3 quiz.py rag"),
    ("ask_rag_label", f"python3 ask.py --rag {Q3}"),
    ("make_train", "python3 make_train.py"),
    ("head_train", "head -n 3 train.jsonl"),
    ("finetune", "python3 finetune.py"),
    ("du_adapter", "du -sh adapter"),
    ("ask_tuned", f"python3 ask.py --tuned {Q}"),
    ("quiz_tuned", "python3 quiz.py tuned"),
    ("ask_tuned_new", f"python3 ask.py --tuned {Q2}"),
    ("ask_rag_new", f"python3 ask.py --rag {Q2}"),
    ("change", "sed -i 's/fee of 12%/fee of 8%/' docs/returns.md"),
    ("grep_change", "grep restocking docs/returns.md"),
    ("index2", "python3 index.py"),
    ("ask_rag2", f"python3 ask.py --rag {Q}"),
    ("ask_tuned2", f"python3 ask.py --tuned {Q}"),
    ("ask_both", f"python3 ask.py --tuned --rag {Q}"),
    ("quiz_rag2", "python3 quiz.py rag"),
    ("quiz_tuned2", "python3 quiz.py tuned"),
    ("quiz_both", "python3 quiz.py both"),
    ("versions", "python3 -c 'import torch, transformers, peft; print(torch.__version__, transformers.__version__, peft.__version__)'"),
    ("os", "grep PRETTY_NAME /etc/os-release"),
]
only = [a for a in sys.argv[1:] if not a.startswith("--")]
for key, cmd in RUN:
    if key in steps and "--resume" in sys.argv and key not in only:
        continue
    if only and key not in only:
        continue
    t = time.time()
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, executable="/bin/bash")
    steps[key] = {"cmd": cmd, "out": r.stdout.rstrip("\n"), "err": r.stderr[-2000:], "code": r.returncode,
                  "took_s": round(time.time() - t, 1)}
    json.dump(steps, open(OUT, "w"), indent=1)
    print(f"--- {key} ({steps[key]['took_s']} s, exit {r.returncode})\n$ {cmd}\n{r.stdout}\n{r.stderr[-600:]}", flush=True)
    if r.returncode:
        sys.exit(f"STOPPED at {key}")
print("LAB DONE", flush=True)
