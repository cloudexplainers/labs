#!/usr/bin/env bash
# Moves things about. net.sh house own|shared : the home router gets its own public address, or sits behind the provider's.   net.sh laptop cafe|hotel : the laptop changes Wi-Fi.
# net.sh forward on|off : the port-forward rule on the home router (the same one the browser recording makes by hand).
set -euo pipefail
P=${P:-ce-p262}
case "$1 $2" in
  "house own") docker exec -i $P-router ash -c 'uci set network.wan.device=eth1; uci set network.wan.ipaddr=203.0.113.10; uci set network.wan.gateway=203.0.113.1; uci commit network; /etc/init.d/network restart; sleep 2; /etc/init.d/firewall restart' >/dev/null 2>&1 ;;
  "house shared") docker exec -i $P-router ash -c 'uci set network.wan.device=eth2; uci set network.wan.ipaddr=100.72.5.20; uci set network.wan.gateway=100.72.5.1; uci commit network; /etc/init.d/network restart; sleep 2; /etc/init.d/firewall restart' >/dev/null 2>&1 ;;
  "forward on") docker exec -i $P-router ash -c 'r=$(uci add firewall redirect); uci set firewall.$r.name=WireGuard; uci set firewall.$r.src=wan; uci set firewall.$r.dest=lan; uci set firewall.$r.proto=udp; uci set firewall.$r.src_dport=51820; uci set firewall.$r.dest_ip=192.168.1.20; uci set firewall.$r.dest_port=51820; uci set firewall.$r.target=DNAT; uci commit firewall; /etc/init.d/firewall restart' >/dev/null 2>&1 ;;
  "forward off") docker exec -i $P-router ash -c 'while uci -q delete firewall.@redirect[0]; do :; done; uci commit firewall; /etc/init.d/firewall restart' >/dev/null 2>&1 ;;
  "laptop cafe"|"laptop hotel") o=$([ $2 = cafe ] && echo hotel || echo cafe); n=$([ $2 = cafe ] && echo 20 || echo 30)
    docker network disconnect $P-$o $P-laptop 2>/dev/null || true; docker network connect --ip 10.$n.0.50 $P-$2 $P-laptop 2>/dev/null || true; docker exec $P-laptop ip route replace default via 10.$n.0.1 ;;
  *) echo "net.sh house own|shared, forward on|off, laptop cafe|hotel"; exit 2 ;;
esac
