#!/usr/bin/env bash
# lab/in.sh laptop <command>: runs a command of this machine on the lab laptop's (or phone's) network, with that device's own DNS.
pid=$(docker inspect -f '{{.State.Pid}}' "ce-p269-$1"); shift
printf 'nameserver 127.0.0.53\noptions edns0 trust-ad\nsearch lan\n' > /tmp/lab-resolv.conf; printf '127.0.0.1 localhost\n' > /tmp/lab-hosts
exec env -u HTTPS_PROXY -u https_proxy -u HTTP_PROXY -u http_proxy nsenter -t "$pid" -n unshare -m bash -c 'mount --bind /tmp/lab-resolv.conf "$(readlink -f /etc/resolv.conf)"; mount --bind /tmp/lab-hosts /etc/hosts; exec "$@"' _ "$@"
