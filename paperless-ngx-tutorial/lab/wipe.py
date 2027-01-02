#!/usr/bin/env python3
"""Back everything up, delete the whole thing, and get it back.   wipe.py backup | delete | restore"""
import subprocess, sys, time
from shell import Shell, save
from api import docs, names
s = Shell(); s.run("mkdir -p ~/usb; cd ~/paperless-ngx"); w = sys.argv[1]
def up():
    for _ in range(40):
        if subprocess.run("curl -s -o /dev/null localhost:8000/accounts/login/", shell=True).returncode == 0: return
        time.sleep(1)
if w == "backup":
    save("before", "lab: what is in it before", f"{len(docs())} documents, {len(names('tags'))} tags, {len(names('correspondents'))} senders")
    c = "docker compose exec webserver document_exporter ../export"; o = s.run(c); save("export", c, o, secs=round(s.secs, 1))
    save("export_ls", "ls export | head -6", s.run("ls export | head -6")); save("export_size", "du -sh export", s.run("du -sh export")); save("export_n", "ls export | wc -l", s.run("ls export | wc -l"))
    save("usb", "cp -r export ~/usb/", s.run("cp -r export ~/usb/")); save("usb_ls", "ls ~/usb", s.run("ls ~/usb"))
elif w == "delete":
    c = "docker compose down -v"; o = s.run(c); save("down", c, o, secs=round(s.secs, 1)); save("gone", "docker volume ls -q | grep -c paperless", s.run("docker volume ls -q | grep -c paperless"))
    c = "docker compose up -d"; o = s.run(c); save("up", c, o, secs=round(s.secs, 1)); up()
elif w == "restore":
    c = "docker compose exec webserver document_importer ../export"; o = s.run(c); save("import", c, o, secs=round(s.secs, 1))
    save("after", "lab: what is in it after", f"{len(docs())} documents, {len(names('tags'))} tags, {len(names('correspondents'))} senders")
