# Your server for P226 "Prometheus and Grafana: Full Tutorial for Beginners": a stock Ubuntu 24.04 with systemd as
# PID 1, Ubuntu's own Docker and Docker Compose (docker.io, docker-compose-v2), and the user dev. demo.sh runs it
# --privileged with its own cgroup namespace and fresh volumes for /var/lib/docker and /var/lib/containerd, so its
# Docker starts empty: your app, Prometheus, Grafana and the rest run as containers inside it, from one compose.yaml.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl \
      iproute2 iptables procps ca-certificates docker.io docker-buildx docker-compose-v2 jq \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G sudo,docker dev && echo 'dev:lab-only-p226-server' | chpasswd \
 && touch /home/dev/.hushlogin \
 && systemctl enable docker containerd \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
