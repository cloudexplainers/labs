#!/usr/bin/env python3
"""The official install script, answered the way the video does: Enter for every default, plus a password."""
import re
from shell import Shell, save
s = Shell(); s.run("cd ~/paperless-ngx && docker compose down -v; cd ~; rm -rf paperless-ngx; clear")
CMD = 'bash -c "$(curl --location --silent --show-error https://raw.githubusercontent.com/paperless-ngx/paperless-ngx/main/install-paperless-ngx.sh)"'
Q = ["URL", "Port", "Current time zone", "Database backend", "Enable Apache Tika", "OCR language", "User ID", "Group ID", "Target folder", "Consume folder", "Media folder", "Data folder", "Database folder", "Paperless username", "Paperless password: ", "password \\(again\\): ", "Email", "Press any key"]
A = {"Current time zone": "America/New_York", "Paperless password: ": "lab-only-pass-1", "password \\(again\\): ": "lab-only-pass-1"}
out = s.run(CMD, [(q + (r"[^\r\n]*: $" if "password" not in q and "Press" not in q else ""), A.get(q, "")) for q in Q])
save("install", CMD, out, secs=round(s.secs, 1))
s.run("cd paperless-ngx"); save("ls", "ls -a", s.run("ls -a")); save("ps", "docker compose ps", s.run("docker compose ps --format 'table {{.Service}}\\t{{.Status}}'")); save("compose", "cat docker-compose.yml", s.run("grep -v '^#' docker-compose.yml")); save("env", "cat docker-compose.env", re.sub(r"SECRET_KEY='.*'", "SECRET_KEY='(64 random characters)'", s.run("cat docker-compose.env")))
save("version", "docker compose exec webserver", s.run("docker compose exec webserver cat /usr/src/paperless/src/paperless/version.py"))
# The lab's own machine only (never on screen): this sandbox has no IPv6, and four workers read the pile faster.
s.run("printf '\\nPAPERLESS_BIND_ADDR=0.0.0.0\\nPAPERLESS_TASK_WORKERS=4\\nPAPERLESS_THREADS_PER_WORKER=1\\n' >> docker-compose.env && docker compose up -d")
