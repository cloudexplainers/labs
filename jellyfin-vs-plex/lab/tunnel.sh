#!/usr/bin/env bash
# Leaving home with Jellyfin and WireGuard. A "phone" container sits on a network of its own (outside the house); a small WireGuard box
# has one foot in each. The phone asks for Jellyfin before the tunnel, then through it. Writes tunnel.json. Run beside the lab: ./tunnel.sh
set -euo pipefail
cd "$(dirname "$0")"
home=$(docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' jellyfin | tr ' ' '\n' | grep home)
clean() { docker rm -f wg-home phone >/dev/null 2>&1 || true; docker network rm outside >/dev/null 2>&1 || true; }
trap clean EXIT; clean
docker network create --subnet 10.50.0.0/24 outside >/dev/null
docker build -q -t ce-wg - >/dev/null <<'D'
FROM alpine:3.23
RUN apk add --no-cache wireguard-tools iptables curl bash
D
run() { docker run -d --name "$1" --cap-add NET_ADMIN --sysctl net.ipv4.ip_forward=1 "${@:2}" ce-wg sleep infinity >/dev/null; }
run wg-home --network outside --ip 10.50.0.2; docker network connect --ip 172.30.0.40 "$home" wg-home
run phone --network outside --ip 10.50.0.9
key() { docker exec "$1" sh -c 'umask 077; mkdir -p /etc/wireguard; wg genkey | tee /etc/wireguard/key | wg pubkey'; }
hp=$(key wg-home); pp=$(key phone)
docker exec wg-home sh -c "printf '[Interface]\nPrivateKey = %s\nAddress = 10.8.0.1/24\nListenPort = 51820\n\n[Peer]\nPublicKey = $pp\nAllowedIPs = 10.8.0.2/32\n' \$(cat /etc/wireguard/key) > /etc/wireguard/home.conf; wg-quick up home >/dev/null 2>&1; iptables -t nat -A POSTROUTING -s 10.8.0.0/24 -j MASQUERADE"
docker exec phone sh -c "printf '[Interface]\nPrivateKey = %s\nAddress = 10.8.0.2/24\n\n[Peer]\nPublicKey = $hp\nEndpoint = 10.50.0.2:51820\nAllowedIPs = 172.30.0.0/24\n' \$(cat /etc/wireguard/key) > /etc/wireguard/home.conf"
python3 - <<'P'
import json, subprocess
def phone(cmd):
    r = subprocess.run(["docker", "exec", "phone", "bash", "-c", cmd + " 2>&1"], capture_output=True, text=True)
    return {"cmd": "phone $ " + cmd, "out": r.stdout.strip(), "exit": r.returncode}
ask = "curl -sS -m 5 http://172.30.0.10:8096/health"
d = {"before": phone(ask), "up": phone("wg-quick up home"), "after": phone(ask)}
d["speed"] = phone("curl -s -o /dev/null -w '%{http_code} %{time_total}' http://172.30.0.10:8096/System/Info/Public")
d["conf"] = phone("sed 's/^PrivateKey = .*/PrivateKey = (hidden)/' /etc/wireguard/home.conf")
d["handshake"] = phone("wg show home latest-handshakes | wc -l")
json.dump(d, open("tunnel.json", "w"), indent=1)
print(json.dumps(d, indent=1))
P
