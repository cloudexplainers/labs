#!/usr/bin/env python3
"""Records one run of ./hello with the kernel's own tracer (ftrace): every moment the kernel took over between the start of the program (execve) and its end, in millionths of a second.
Runs it 21 times and keeps the run with the middle duration. Root only. Writes ../replay.json and adds the counts to ../demo_output.json."""
import json, re, statistics, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent; T = Path("/tmp/tr"); OUT = HERE.parent / "demo_output.json"
NAMES = {0: "read", 1: "write", 3: "close", 5: "fstat", 9: "mmap", 10: "mprotect", 11: "munmap", 12: "brk", 17: "pread64", 21: "access", 59: "execve", 158: "arch_prctl", 218: "set_tid_address", 231: "exit_group", 257: "openat", 273: "set_robust_list", 302: "prlimit64", 334: "rseq"}


def w(f, s): (T / f).write_text(s)


def one():
    w("tracing_on", "0"); w("trace", ""); w("options/event-fork", "1"); w("trace_clock", "mono"); w("set_event", "")
    for e in ("raw_syscalls/sys_enter", "raw_syscalls/sys_exit", "exceptions/page_fault_user", "sched/sched_process_exit"): w(f"events/{e}/enable", "1")
    subprocess.run(["script", "-qc", "bash --norc -c 'echo $$ > /tmp/tr/set_event_pid; echo 1 > /tmp/tr/tracing_on; ./hello; echo 0 > /tmp/tr/tracing_on'", "/dev/null"], cwd="/home/you", stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    text = (T / "trace").read_text(); w("set_event_pid", ""); w("set_event", ""); ev, start, last = [], None, None
    for l in text.split("\n"):
        m = re.search(r"hello-\d+ .*?\s(\d+\.\d+): (\S+?): (.*)", l)
        if not m: continue
        t, k, rest = float(m[1]) * 1e6, m[2], m[3]
        if k == "sys_enter":
            nr = int(re.match(r"NR (-?\d+)", rest)[1])
            if nr == 59: start = t; ev = []
            if start: ev.append([round(t - start), "ask", NAMES.get(nr, str(nr))])
        elif k == "page_fault_user" and start: ev.append([round(t - start), "touch", ""])
        elif k == "sched_process_exit" and start: last = round(t - start); break
    return {"us": last, "events": ev}


runs = sorted((one() for _ in range(21)), key=lambda r: r["us"]); r = runs[10]
asks, touches = sum(e[1] == "ask" for e in r["events"]), sum(e[1] == "touch" for e in r["events"])
(HERE.parent / "replay.json").write_text(json.dumps(r) + "\n")
D = json.loads(OUT.read_text()); D["replay"] = {"cmd": "one ./hello, recorded with the kernel's tracer (ftrace): from execve to exit. The run with the middle duration of 21", "out": f"{r['us']} millionths of a second\nthe kernel took over {asks + touches} times\nasked by the program (system calls): {asks}\nmemory touched that wasn't there yet (page faults): {touches}",
    "note": f"shortest {runs[0]['us']}, longest {runs[-1]['us']} millionths of a second; totals in the 21 runs: {sorted(set(len(x['events']) for x in runs))}"}
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n"); print(D["replay"]); print(r["events"])
