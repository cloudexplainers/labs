#!/usr/bin/env python3
"""P264 lab, the parts Colab can't run: Ollama as a Linux service (systemd in a container called svc) and Ollama in Docker, on a machine
WITHOUT a graphics card. They show what Ollama says when it finds no card, where its settings hide, and how to take one away.
Run: python3 service_lab.py   (needs Docker; see README.md for the svc container). Writes runs/service.json."""
import json, os, pty, re, select, subprocess, time
from pathlib import Path
OUT = Path(__file__).resolve().parent / "runs"; OUT.mkdir(exist_ok=True)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]"); P = "you@pc:~$ "; RAW = {}


class Term:
    def __init__(s, argv):
        s.pid, s.fd = pty.fork()
        if s.pid == 0: os.execvp(argv[0], argv)
        time.sleep(1); os.write(s.fd, f"PS1='{P}'; bind 'set enable-bracketed-paste off'; export SYSTEMD_PAGER=cat; stty -echo cols 250; clear\n".encode()); s.read()
        os.write(s.fd, b"\n"); s.read()

    def read(s, timeout=12):
        b, end = b"", time.time() + timeout
        while time.time() < end:
            if select.select([s.fd], [], [], 0.4)[0]:
                try: b += os.read(s.fd, 65536)
                except OSError: break
                if ANSI.sub("", b.decode(errors="replace")).replace("\r", "").endswith(P): break
        return b.decode(errors="replace")

    def run(s, key, cmd, wait=0):
        os.write(s.fd, (cmd + "\n").encode()); o = ANSI.sub("", s.read()).replace("\r", ""); o = o[:-len(P)] if o.endswith(P) else o
        RAW[key] = {"cmd": P + cmd, "out": o.strip("\n"), "camera": True}; print(f"## {key}: {cmd}\n{o.strip()}\n", flush=True); time.sleep(wait)


sh = lambda c: subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout
OV = "/etc/systemd/system/ollama.service.d"
sh(f"docker exec svc bash -c 'rm -rf {OV}; systemctl daemon-reload; systemctl restart ollama'"); time.sleep(4)
sh(f"docker exec svc bash -c 'mkdir -p {OV}; printf \"[Service]\\nEnvironment=CUDA_VISIBLE_DEVICES=-1\\n\" > {OV}/override.conf; systemctl daemon-reload; systemctl restart ollama'"); time.sleep(4)
t = Term(["docker", "exec", "-it", "-u", "you", "-w", "/home/you", "-e", "TERM=xterm", "svc", "bash", "--norc"])
t.run("svc.log", 'journalctl -u ollama | grep "inference compute" | tail -1')
t.run("svc.cat", "systemctl cat ollama | tail -3")
t.run("svc.show", "systemctl show ollama -p Environment")
t.run("svc.grep", "systemctl cat ollama | grep -E 'CUDA|OLLAMA_LLM'")
t.run("svc.revert", "sudo systemctl revert ollama")
t.run("svc.restart", "sudo systemctl restart ollama", wait=4)
t.run("svc.after", "systemctl cat ollama | grep -E 'CUDA|OLLAMA_LLM'")
t.run("svc.active", "systemctl is-active ollama")
t.run("svc.nosmi", "nvidia-smi")
sh("docker rm -f ollama")
d = Term(["bash", "--norc"])
d.run("docker.run", "docker run -d -v ollama:/root/.ollama --network host --name ollama ollama/ollama", wait=6)
d.run("docker.log", 'docker logs ollama 2>&1 | grep "inference compute"')
d.run("docker.smi", "docker exec ollama nvidia-smi")
d.run("docker.rm", "docker rm -f ollama")
d.run("docker.notoolkit", "docker run --rm --gpus all ubuntu:24.04 nvidia-smi")
(OUT / "service.json").write_text(json.dumps(RAW, indent=1) + "\n")
