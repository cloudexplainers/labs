# Your server for P214 "How Docker Networks Work": a stock Ubuntu 24.04 with systemd as PID 1 and Ubuntu's own Docker
# (docker.io), as P218's laptop. demo.sh runs it --privileged with its own cgroup namespace and a fresh volume for
# /var/lib/docker, so its Docker starts empty, on a lab network of its own (192.168.50.0/24) where it is
# 192.168.50.10, like a server on your office network. dev may run sudo without a password (lab only), so
# `sudo iptables` can show the rules Docker writes.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl \
      iproute2 iptables procps ca-certificates docker.io docker-buildx \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G sudo,docker dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl enable docker containerd \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
