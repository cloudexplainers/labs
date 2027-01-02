#!/usr/bin/env python3
"""Runs every experiment in the video and writes ../demo_output.json. Linux, needs gcc, rustc, node/npm, docker.
  python3 run.py [name ...]     (no names: everything)"""
import json, os, re, resource, shutil, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
H = Path(__file__).resolve().parent
OUT = H.parent / "demo_output.json"
D = json.loads(OUT.read_text()) if OUT.exists() else {}
W = Path(os.environ.get("LAB_WORK", "/tmp/rust-lab")); W.mkdir(exist_ok=True)


def sh(cmd, cwd=H, **kw):
    p = subprocess.run(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kw)
    return p.stdout.rstrip(), p.returncode


def keep(k, cmd, out, **kw):
    D[k] = {"cmd": cmd, "out": out, **kw}; print(f"--- {k}\n$ {cmd}\n{out[:900]}\n")


def timed(cmd, cwd=W):
    t = time.perf_counter(); p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True)
    return round(time.perf_counter() - t, 3), p.stdout.strip()


def versions():
    keep("versions", "gcc --version; rustc --version; python3 --version; nproc", "\n".join(sh(c)[0].split("\n")[0] for c in ("gcc --version", "rustc --version", "python3 --version", "nproc")))


def app():
    out, rc = sh(f"gcc -Wall -Wextra -O2 notes.c -o {W}/notes")
    assert rc == 0 and out == "", out
    keep("c_build", "gcc -Wall -Wextra -O2 notes.c -o notes", "(no output: it built, with every usual warning turned on and none raised)")
    logf = open(W / "notes.log", "w"); s = subprocess.Popen(["stdbuf", "-oL", f"{W}/notes", "8195"], stdout=logf, text=True, cwd=H); time.sleep(0.5)          # into a file, as film.sh does
    def post(p, b="x"):          # head and body in one packet, as the browser sends them
        c = socket.create_connection(("127.0.0.1", 8195)); c.sendall(f"POST {p} HTTP/1.1\r\nHost: x\r\nContent-Length: {len(b)}\r\n\r\n{b}".encode()); c.recv(4096); c.close()
    def pin(): return json.loads(urllib.request.urlopen("http://127.0.0.1:8195/state/1").read())["pin"]
    urllib.request.urlopen("http://127.0.0.1:8195/").read()          # the page is opened first, as in the film
    seen = []
    post("/save/1", "Buy milk"); post("/pin/1"); seen.append(pin()); post("/delete/1"); seen.append(pin()); post("/save/2", "Door code: 4815"); seen.append(pin())
    s.terminate(); s.wait(); log = (W / "notes.log").read_text().rstrip()
    assert seen == ["Buy milk", "Buy milk", "Door code: 4815"], seen
    rooms = set(re.findall(r"0x[0-9a-f]+", log)); assert len(rooms) == 1
    keep("c_app", "./notes 8080     (the app's own log: you save, pin and delete a note, then someone else saves theirs)", log, room=rooms.pop(), pin_shows=seen)


def rust():
    out, rc = sh(f"rustc -O notes_bug.rs -o {W}/nb"); assert rc != 0 and "E0502" in out
    keep("rust_refuses", "rustc -O notes_bug.rs     (the same app in Rust, with the same mistake)", out)
    out, rc = sh(f"rustc -O notes_fixed.rs -o {W}/notes_rs"); assert rc == 0, out
    keep("rust_fixed", "rustc -O notes_fixed.rs     (the pin remembers the note's number and looks it up)", "(no output: it built)")
    for k, what in (("game_back", "key comes back, then check-out"), ("game_two", "two people read the same room"), ("game_paint", "someone rewrites the room while someone else is still reading it")):
        out, rc = sh(f"rustc game/{k}.rs -o {W}/{k}"); o2 = sh(f"{W}/{k}")[0] if rc == 0 else ""
        keep(k, f"rustc game/{k}.rs     ({what})", out if rc else f"(no output: it built)\n$ ./{k}\n{o2}", builds=rc == 0)


def race():
    N = 4000000
    sh(f"gcc -O2 -DLIMIT={N} primes.c -o {W}/primes_c"); sh(f"rustc -O primes.rs -o {W}/primes_rust")
    r = {}
    for k, c in (("c", ["./primes_c"]), ("rust", ["./primes_rust"])):
        runs = [timed(c) for _ in range(5)]; r[k] = sorted(x[0] for x in runs)[2]; ans = {x[1] for x in runs}; assert ans == {"283146"}
    py = [timed(["python3", str(H / "primes.py")]) for _ in range(1)]; r["python"] = py[0][0]; assert py[0][1] == "283146"
    keep("race", "count the prime numbers below 4,000,000, the same plain loop in each language (C and Rust: middle of 5 runs)", "\n".join(f"{k}: {v:.2f} seconds, answer 283146" for k, v in r.items()), secs=r)


def bun():
    p = W / "proj"; p.mkdir(exist_ok=True)
    import random
    for i in range(60):
        (p / f"m{i}.js").write_text("\n".join(f"export function f{i}_{k}(a,b){{const label='module {i} function {k}';let total=0;for(let n=0;n<a;n++){{total+=b*{k+1}+n%{k+2};}}return {{label,total}};}}" for k in range(60)) + "\n")
    (p / "index.js").write_text("".join(f"import * as m{i} from './m{i}.js';\n" for i in range(60)) + "console.log(" + ",".join(f"m{i}.f{i}_1(3,4)" for i in range(60)) + ");\n")
    shutil.copy(H / "build.js", W)
    ps = {}
    for v in ("1.3.14", "1.4.0"):
        d = W / f"bun-{v}"; d.mkdir(exist_ok=True)
        if not (d / "node_modules/.bin/bun").exists(): sh("npm init -y && npm i bun@" + v, cwd=d)
        ps[v] = subprocess.Popen([str(d / "node_modules/.bin/bun"), "build.js"], cwd=W, stdout=subprocess.PIPE, text=True)
    for v, q in ps.items():
        out = q.communicate()[0].rstrip()
        keep("bun_zig" if v == "1.3.14" else "bun_rust", f"bun build.js     (Bun {v}, {'written in Zig, before' if v == '1.3.14' else 'after'} the Rust rewrite: the same project built 1,000 times in one process)", out, mb=[int(x) for x in re.findall(r": (\d+) MB", out)])


def date():
    img = "ubuntu:questing-20251007"
    c = "touch -d 2024-03-01 report.txt; ls -l --time-style=long-iso report.txt; date -r report.txt; date; date --version | head -1"
    keep("date_bug", "date -r report.txt     (Ubuntu 25.10 as first released, October 2025; the file is from March 1, 2024)", sh(f"docker run --rm {img} bash -c '{c}'")[0])
    keep("date_fixed", "date -r report.txt     (the same Ubuntu 25.10, updated)", sh(f"docker run --rm ubuntu:25.10 bash -c '{c}'")[0])


def installs():
    s = (H / "installs.sh").read_text()
    out, _ = sh("bash installs.sh", env={**os.environ, "W": str(W)})
    keep("installs", "install pandas, matplotlib, django and jupyter into a fresh environment, nothing saved from before", out)


def sources():
    for k, url, q in json.loads((H / "sources.json").read_text()):
        D[k] = {"cmd": url, "out": q}


ALL = [versions, app, rust, date, bun, installs, race, sources]
for f in [f for f in ALL if not sys.argv[1:] or f.__name__ in sys.argv[1:]]:
    f()
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
