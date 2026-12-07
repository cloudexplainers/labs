#!/bin/bash
# Opens the LM Studio desktop app on the lab laptop's screen, the way you'd click its icon. The screen is a virtual one
# (Xvfb, 1920x1080); the app's own DevTools port is forwarded to 0.0.0.0:9223 so the demo can capture its window.
# --disable-gpu: the container has no GPU; Chromium's GPU process otherwise crashes on window captures.
export DISPLAY=:1
pgrep -x Xvfb >/dev/null || (Xvfb :1 -screen 0 1920x1080x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &)
sleep 1
nohup dbus-run-session -- /opt/LM-Studio/lm-studio --no-sandbox --disable-gpu --remote-debugging-port=9222 >/tmp/gui.log 2>&1 &
