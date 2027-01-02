#!/usr/bin/env python3
"""The line for the weekly timer (cron) run once by hand, and an update."""
import subprocess
from shell import Shell, save
s = Shell(); s.run("cd ~")
line = "cd ~/paperless-ngx && docker compose exec -T webserver document_exporter ../export"
o = s.run(line + "; echo exit code $?; cd ~"); save("weekly", "0 3 * * 0 " + line, o, note="cron: 3 AM every Sunday. The command was run once by hand here.")
s.run("cd ~/paperless-ngx"); save("pull", "docker compose pull", s.run("docker compose pull")); save("update", "docker compose up -d", s.run("docker compose up -d"))
