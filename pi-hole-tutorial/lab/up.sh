#!/usr/bin/env bash
# One home network for P269, away from any real one: OpenWrt router (192.168.1.1), Ubuntu server "homelab" (192.168.1.50), laptop and phone
# (addresses and DNS from the router, by DHCP). Only DNS and HTTPS leave the house, through lab/internet.py. ./up.sh down removes it.
set -euo pipefail
cd "$(dirname "$0")/.."
P=ce-p269; IMG=ce-p269
down() { docker rm -f $P-router $P-homelab $P-laptop $P-phone >/dev/null 2>&1 || true; docker volume rm $P-docker $P-containerd >/dev/null 2>&1 || true
  docker network rm $P-home $P-wan >/dev/null 2>&1 || true; pkill -f lab/internet.py || true; iptables -t nat -F P269 2>/dev/null || true; iptables -F P269F 2>/dev/null || true; }
down; [ "${1:-}" = down ] && exit 0
docker network create --subnet 192.168.1.0/24 --gateway 192.168.1.254 -o com.docker.network.bridge.name=p269home $P-home >/dev/null
docker network create --subnet 203.0.113.0/24 --gateway 203.0.113.1 -o com.docker.network.bridge.name=p269wan $P-wan >/dev/null
sysctl -qw net.bridge.bridge-nf-call-iptables=0 2>/dev/null || true
iptables -t nat -N P269 2>/dev/null || true; iptables -t nat -C PREROUTING -i p269wan -j P269 2>/dev/null || iptables -t nat -I PREROUTING -i p269wan -j P269
for pr in udp tcp; do iptables -t nat -A P269 -p $pr --dport 53 -d 8.8.8.0/24 -j REDIRECT --to-ports 5353; iptables -t nat -A P269 -p $pr --dport 53 -d 8.8.4.0/24 -j REDIRECT --to-ports 5353
  iptables -t nat -A P269 -p $pr --dport 53 -j REDIRECT --to-ports 5354; done
iptables -t nat -A P269 -p tcp --dport 443 -j REDIRECT --to-ports 5443
iptables -N P269F 2>/dev/null || true; iptables -C FORWARD -i p269wan -j P269F 2>/dev/null || iptables -I FORWARD -i p269wan -j P269F
iptables -A P269F -o p269wan -j RETURN; iptables -A P269F -j REJECT
nohup python3 lab/internet.py >/tmp/internet.log 2>&1 & cd "$PWD"
sys() { docker run -d --privileged --cgroupns=private --name $P-$1 --hostname $1 --network $P-home --ip $2 --mac-address $3 --tmpfs /run --tmpfs /tmp:exec --shm-size 512m "${@:4}" $IMG >/dev/null; }
docker run -d --privileged --name $P-router --hostname router --network $P-home --ip 192.168.1.1 --mac-address 02:42:c0:a8:01:01 openwrt/rootfs:x86-64-25.12.7 /sbin/init >/dev/null
docker network connect --ip 203.0.113.2 $P-wan $P-router
sys homelab 192.168.1.50 02:42:c0:a8:01:32 -v $P-docker:/var/lib/docker -v $P-containerd:/var/lib/containerd
sys laptop 192.168.1.201 02:42:c0:a8:01:c9; sys phone 192.168.1.202 02:42:c0:a8:01:ca
sleep 6
docker exec -i $P-router ash <<'R'
uci -q delete network.wan6; uci -q delete network.lan.ip6assign; uci -q delete network.globals.ula_prefix
uci set network.lan.device=eth0; uci -q delete network.@device[0]; uci set network.lan.proto=static; uci set network.lan.ipaddr=192.168.1.1; uci set network.lan.netmask=255.255.255.0
uci set network.wan=interface; uci set network.wan.device=eth1; uci set network.wan.proto=static; uci set network.wan.ipaddr=203.0.113.2; uci set network.wan.netmask=255.255.255.0
uci set network.wan.gateway=203.0.113.1; uci set network.wan.dns=1.1.1.1; uci commit network
uci set dhcp.lan.start=20; uci set dhcp.lan.limit=20; uci set dhcp.lan.leasetime=12h; uci -q delete dhcp.lan.ra; uci -q delete dhcp.lan.dhcpv6; uci -q delete dhcp.lan.dhcpv4_force
uci set dhcp.@dnsmasq[0].rebind_protection=0
h=$(uci add dhcp host); uci set dhcp.$h.name=homelab; uci add_list dhcp.$h.mac=02:42:c0:a8:01:32; uci set dhcp.$h.ip=192.168.1.50
uci commit dhcp; uci set system.@system[0].hostname=router; uci commit system
/etc/init.d/network restart; sleep 3; /etc/init.d/firewall restart; /etc/init.d/dnsmasq restart; /etc/init.d/uhttpd restart
R
for m in homelab laptop phone; do docker exec -i $P-$m bash <<'M'
umount /etc/resolv.conf /etc/hosts 2>/dev/null; ln -sf /run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
printf '127.0.0.1 localhost\n127.0.1.1 %s\n' $(hostname) > /etc/hosts
mkdir -p /etc/systemd/network; printf '[Match]\nName=eth0\n[Network]\nDHCP=ipv4\nLinkLocalAddressing=no\nIPv6AcceptRA=no\n[DHCPv4]\nClientIdentifier=mac\n' > /etc/systemd/network/10-eth0.network
ip addr flush dev eth0; systemctl restart systemd-networkd systemd-resolved
M
done
docker cp -q lab/trust.sh $P-homelab:/usr/local/sbin/lab-trust
docker exec $P-homelab systemctl start docker; docker exec -d $P-homelab bash /usr/local/sbin/lab-trust
printf "router-login-1\nrouter-login-1\n" | docker exec -i $P-router passwd root >/dev/null 2>&1
sleep 4; for m in homelab laptop phone; do docker exec $P-$m bash -c 'echo "$(hostname): $(ip -4 -br addr show eth0) | $(resolvectl dns eth0) | $(curl -s -o /dev/null -w "%{http_code}" -m 10 https://pi-hole.net)"'; done
