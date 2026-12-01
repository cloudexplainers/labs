#!/bin/bash
mkdir -p /srv/site && cd /srv/site
cat > index.html <<'HTML'
<!doctype html>
<html><head><meta charset="utf-8"><title>Piano lessons with Ben</title>
<style>
body{font-family:Georgia,serif;background:#fbf7ef;color:#2b2118;margin:0;padding:64px 80px}
h1{font-size:56px;margin:0 0 12px} p{font-size:26px;margin:8px 0}
.slots{margin-top:28px;display:flex;gap:18px}
.slot{background:#fff;border:2px solid #2b2118;border-radius:12px;padding:16px 22px;font-size:24px}
small{display:block;margin-top:36px;font-family:monospace;font-size:20px;color:#6b5a48}
</style></head><body>
<h1>Piano lessons with Ben</h1>
<p>Beginners welcome. Book a 30-minute lesson.</p>
<div class="slots"><div class="slot">Tue 4:00 pm</div><div class="slot">Tue 5:00 pm</div><div class="slot">Thu 4:30 pm</div></div>
<small>served from SERVER_ID</small>
</body></html>
HTML
sed -i "s/SERVER_ID/$(cloud-init query ds.meta_data.instance_id)/" index.html
cat > /etc/systemd/system/site.service <<'UNIT'
[Unit]
Description=Piano lessons page
After=network-online.target

[Service]
WorkingDirectory=/srv/site
ExecStart=/usr/bin/python3 -m http.server 80

[Install]
WantedBy=multi-user.target
UNIT
systemctl enable --now site.service
