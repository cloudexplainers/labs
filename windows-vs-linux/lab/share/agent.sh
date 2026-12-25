#!/bin/bash
# Stage hand for the films only (never on a PC being measured): runs what os-lab puts in /lab/share/cmd-mint, posts what it printed.
last=$(curl -s http://10.77.0.1:8000/cmd-mint | head -1)
while sleep 0.5; do
  c=$(curl -s http://10.77.0.1:8000/cmd-mint); id=$(head -1 <<<"$c")
  [ -n "$id" ] && [ "$id" != "$last" ] || continue
  last=$id; tail -n +2 <<<"$c" | timeout 90 bash 2>&1 | curl -s --data-binary @- "http://10.77.0.1:8000/out-$id" >/dev/null
done
