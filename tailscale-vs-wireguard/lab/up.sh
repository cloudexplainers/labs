#!/usr/bin/env bash
# P262's small internet. lab/up.sh builds it, lab/up.sh down removes it. Every address here is a documentation, private or shared range.
#   world   203.0.113.1   the way out to the real internet, for the installs
#   control 203.0.113.5   the lab's sign-in server and relay (Headscale), and a "what is my IP" page
#   router  the home router, real OpenWrt: LAN 192.168.1.1, WAN 203.0.113.10 (its own public address) or 100.72.5.20 (behind the provider: lab/net.sh house shared)
#   isp     the provider's own router, 203.0.113.60 outside, 100.72.5.1 inside
#   homeserver 192.168.1.20   the photo album, at home
#   cafe    203.0.113.20 / 10.20.0.1   ordinary Wi-Fi: nothing comes in uninvited
#   hotel   203.0.113.30 / 10.30.0.1   strict Wi-Fi: only web pages (TCP 80 and 443) and names get out
#   vps 203.0.113.80   a rented server with a public address, for WireGuard with something in the middle
#   laptop, phone   in the cafe; lab/net.sh laptop hotel moves the laptop
# CLOUD=1: a container with only a proxy to the outside.
set -euo pipefail
cd "$(dirname "$0")"
P=${P:-ce-p262}; WRT=${WRT:-openwrt/rootfs:$([ "$(uname -m)" = x86_64 ] && echo x86-64 || echo armsr-armv8)-25.12.7}
down() { for m in world control router isp homeserver cafe hotel vps laptop phone; do docker rm -f -v $P-$m >/dev/null 2>&1 || true; done; for n in inet home shared cafe hotel; do docker network rm $P-$n >/dev/null 2>&1 || true; done; }
down; [ "${1:-}" = down ] && exit 0
mkdir -p build; [ -n "${CLOUD:-}" ] && cp "${SSL_CERT_FILE}" build/ca.crt || : > build/ca.crt
if [ ! -s build/lab.crt ]; then
  openssl req -x509 -newkey rsa:2048 -nodes -keyout build/lab.key -out build/lab.crt -days 365 -subj "/CN=Lab CA" 2>/dev/null
  openssl req -newkey rsa:2048 -nodes -keyout build/tls.key -out build/tls.csr -subj /CN=control.test 2>/dev/null
  printf 'subjectAltName=DNS:control.test' > build/ext; openssl x509 -req -in build/tls.csr -CA build/lab.crt -CAkey build/lab.key -CAcreateserial -out build/tls.crt -days 365 -extfile build/ext 2>/dev/null
fi
[ -n "${SKIP_BUILD:-}" ] || docker build -q ${CLOUD:+--network host --build-arg HTTPS_PROXY=$HTTPS_PROXY --build-arg CLOUD=1} -t $P . >/dev/null
# Docker's own address swapping is off: where its Linux filters bridged packets (the Mac's Docker), it rewrote the sender of every packet the home router let in, and the answers went around the router
net() { docker network create -o com.docker.network.bridge.enable_ip_masquerade=false --subnet $2 --gateway $3 -o com.docker.network.driver.mtu=1500 $P-$1 >/dev/null; }
net inet 203.0.113.0/24 203.0.113.254; net home 192.168.1.0/24 192.168.1.254; net shared 100.72.5.0/24 100.72.5.254; net cafe 10.20.0.0/24 10.20.0.254; net hotel 10.30.0.0/24 10.30.0.254
sys() { docker run -d --privileged --cgroupns=private --name $P-$1 --hostname $1 --network $P-$2 --ip $3 --tmpfs /run --tmpfs /tmp:exec --add-host control.test:203.0.113.5 --add-host ip.test:203.0.113.5 $([ -n "${CLOUD:-}" ] || echo --sysctl net.ipv6.conf.all.disable_ipv6=1) $P >/dev/null; }
sys world inet 203.0.113.1; docker network connect bridge $P-world; sys control inet 203.0.113.5; sys isp inet 203.0.113.60; sys cafe inet 203.0.113.20; sys hotel inet 203.0.113.30; sys vps inet 203.0.113.80
sys homeserver home 192.168.1.20; sys laptop cafe 10.20.0.50; sys phone cafe 10.20.0.51
docker network connect --ip 100.72.5.1 $P-shared $P-isp; docker network connect --ip 10.20.0.1 $P-cafe $P-cafe; docker network connect --ip 10.30.0.1 $P-hotel $P-hotel
docker run -d --privileged --name $P-router --hostname router --network $P-home --ip 192.168.1.1 $WRT /sbin/init >/dev/null
docker network connect --ip 203.0.113.10 $P-inet $P-router; docker network connect --ip 100.72.5.20 $P-shared $P-router
x() { docker exec -i $P-$1 bash -c "$2"; }
for m in world control isp cafe hotel vps homeserver laptop phone; do for i in $(seq 40); do docker exec $P-$m systemctl is-system-running 2>/dev/null | grep -qE 'running|degraded' && break; sleep 0.5; done; done
# the routers: addresses are swapped at the door (NAT), and nothing new comes in from outside. Docker picks a default route by network name, so each is told which side is out
nat() { x $1 "ip route replace default via 203.0.113.1 dev eth0; sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.send_redirects=0 net.ipv4.conf.eth0.send_redirects=0; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE; iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT; ${3:-} iptables -A FORWARD -s $2 -o eth0 -j ACCEPT; iptables -A FORWARD -j DROP; iptables -A INPUT -i eth0 -m conntrack --ctstate NEW -j DROP"; }
x world "ip route replace default via $(docker network inspect bridge -f '{{(index .IPAM.Config 0).Gateway}}') dev eth1; sysctl -qw net.ipv4.ip_forward=1; iptables -t nat -A POSTROUTING -s 203.0.113.0/24 -o eth1 -j MASQUERADE"
for m in control vps; do x $m "ip route replace default via 203.0.113.1"; done
nat isp 100.72.5.0/24; nat cafe 10.20.0.0/24
nat hotel 10.30.0.0/24 "iptables -A FORWARD -s 10.30.0.0/24 -p tcp -m multiport --dports 80,443 -j ACCEPT; iptables -A FORWARD -s 10.30.0.0/24 -p udp --dport 53 -j ACCEPT; iptables -A FORWARD -s 10.30.0.0/24 -j REJECT;"
x homeserver "ip route replace default via 192.168.1.1; systemctl enable -q --now photos"; for m in laptop phone; do x $m "ip route replace default via 10.20.0.1"; done
sleep 4
docker exec -i $P-router ash <<'R'
uci -q delete network.wan6; uci -q delete network.lan.ip6assign; uci -q delete network.globals.ula_prefix
uci set network.lan.device=eth0; uci -q delete network.@device[0]; uci set network.lan.proto=static; uci set network.lan.ipaddr=192.168.1.1; uci set network.lan.netmask=255.255.255.0
uci set network.wan=interface; uci set network.wan.device=eth1; uci set network.wan.proto=static; uci set network.wan.ipaddr=203.0.113.10; uci set network.wan.netmask=255.255.255.0; uci set network.wan.gateway=203.0.113.1; uci set network.wan.dns=1.1.1.1; uci commit network
uci set dhcp.lan.ignore=1; uci commit dhcp; uci set system.@system[0].hostname=router; uci commit system
/etc/init.d/network restart; sleep 2; /etc/init.d/firewall restart; /etc/init.d/uhttpd restart
R
printf "lab-login-1\nlab-login-1\n" | docker exec -i $P-router passwd root >/dev/null 2>&1
for m in homeserver laptop phone; do docker cp -q build/lab.crt $P-$m:/usr/local/share/ca-certificates/lab.crt; x $m "update-ca-certificates >/dev/null 2>&1; systemctl is-active -q tailscaled && systemctl restart tailscaled || true"; done
docker cp -q build/tls.crt $P-control:/etc/headscale/; docker cp -q build/tls.key $P-control:/etc/headscale/
x control "chmod 644 /etc/headscale/tls.key; mkdir -p /var/lib/headscale; systemctl enable -q --now whatismyip headscale; for i in \$(seq 30); do headscale users create you >/dev/null 2>&1 && break; sleep 0.5; done; headscale users list"
x laptop 'echo "laptop looks like $(curl -s -m 5 http://ip.test), sign-in server says $(curl -s -m 5 -o /dev/null -w %{http_code} https://control.test/health)"'
x homeserver 'echo "home looks like $(curl -s -m 5 http://ip.test)"'
