#!/usr/bin/env bash
# lab/in.sh laptop <command>: runs a command of this machine on the lab laptop's (or phone's) network, with that device's own names.
pid=$(docker inspect -f '{{.State.Pid}}' "ce-p262-$1"); docker exec "ce-p262-$1" cat /etc/resolv.conf > /tmp/lab-resolv.conf; docker exec "ce-p262-$1" cat /etc/hosts > /tmp/lab-hosts; shift
exec env -u HTTPS_PROXY -u https_proxy -u HTTP_PROXY -u http_proxy nsenter -t "$pid" -n unshare -m bash -c 'mount --bind /tmp/lab-resolv.conf "$(readlink -f /etc/resolv.conf)"; mount --bind /tmp/lab-hosts /etc/hosts; exec "$@"' _ "$@"
