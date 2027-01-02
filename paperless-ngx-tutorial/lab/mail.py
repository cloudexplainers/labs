#!/usr/bin/env python3
"""A mail server of our own (GreenMail, a test server in Docker) and one email with a bill attached. In real life this is your normal mailbox.
   mail.py start | send | fetch"""
import smtplib, subprocess, sys, time
from email.message import EmailMessage
from pathlib import Path
from api import call, docs
sh = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()
if sys.argv[1] == "start":
    sh("docker rm -f mail.example.com"); print(sh("docker run -d --name mail.example.com --network paperless_default greenmail/standalone:2.1.3"))
elif sys.argv[1] == "send":
    ip = sh("docker inspect mail.example.com -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'"); m = EmailMessage(); m["From"], m["To"], m["Subject"] = "bills@riverside.example.com", "you@example.com", "Your electricity bill for December"
    m.set_content("Hello,\n\nyour bill for December is attached.\n\nRiverside Electric\n"); m.add_attachment((Path(__file__).parent / "december-bill.pdf").read_bytes(), maintype="application", subtype="pdf", filename="december-bill.pdf")
    with smtplib.SMTP(ip, 3025) as s: s.send_message(m)
    print("sent")
elif sys.argv[1] == "fetch":
    a = call("mail_accounts/", {"name": "My mailbox", "imap_server": "mail.example.com", "imap_port": 3143, "imap_security": 1, "username": "you@example.com", "password": "lab", "character_set": "UTF-8", "is_token": False}) if not call("mail_accounts/")["results"] else call("mail_accounts/")["results"][0]
    if not call("mail_rules/")["results"]: print(call("mail_rules/", {"name": "Bills", "account": a["id"], "folder": "INBOX", "maximum_age": 30, "action": 3, "assign_title_from": 2, "assign_correspondent_from": 1, "order": 0, "attachment_type": 1, "consumption_scope": 1, "filter_attachment_filename_include": "*.pdf", "enabled": True}))
    n = len(docs(fields="id")); print(sh("docker exec paperless-webserver-1 mail_fetcher 2>&1 | tail -3")); t = time.time()
    while len(docs(fields="id")) == n and time.time() - t < 40: time.sleep(1)
    print([(d["title"], d["created"]) for d in docs()][-3:] if 0 else max(docs(), key=lambda d: d["id"])["title"])
