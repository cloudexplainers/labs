#!/usr/bin/env bash
# Starts the two throwaway machines of the sudo lab: "debian" (classic sudo) and "ubuntu" (26.04, sudo-rs).
# Each has two people on it: you (in the sudo group) and dave (not in it). Made-up passwords.
set -euo pipefail
cd "$(dirname "$0")"
for m in debian:13 ubuntu:26.04; do n=${m%%:*}
  docker image inspect "ce-$n" >/dev/null 2>&1 || docker build -q --build-arg BASE="$m" -t "ce-$n" .
  docker rm -f "$n" >/dev/null 2>&1 || true
  docker run -d --name "$n" --hostname laptop --privileged --cgroupns=private --tmpfs /run --tmpfs /tmp:exec --entrypoint sh "ce-$n" \
    -c 'umount -R /sys/fs/cgroup; mkdir -p /sys/fs/cgroup; mount -t cgroup2 none /sys/fs/cgroup; exec /sbin/init' >/dev/null
done
sleep 5
for n in debian ubuntu; do docker exec -i "$n" bash <<'S'
userdel -r ubuntu 2>/dev/null
useradd -m -s /bin/bash -G sudo -u 1000 you; useradd -m -s /bin/bash -u 1001 dave; chmod 755 /home/you
echo 'you:tulips-42' | chpasswd; echo 'dave:cactus-7' | chpasswd
rm -f /etc/profile.d/80-systemd-osc-context.sh /etc/nginx/sites-enabled/default /etc/motd
for u in you dave; do echo "PS1='\u@laptop:\w\$ '; bind 'set enable-bracketed-paste off'; unset HISTFILE; alias ls='ls'; alias grep='grep'" >> /home/$u/.bashrc; done
systemctl restart nginx || true
S
done
