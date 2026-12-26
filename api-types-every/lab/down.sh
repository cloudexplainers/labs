for n in shop stream kitchen tap; do [ -f /tmp/api-lab/$n.pid ] && kill "$(cat /tmp/api-lab/$n.pid)" 2>/dev/null; done; true
