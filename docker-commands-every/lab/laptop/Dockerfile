# Your laptop for P215 "Every Docker Command You Actually Need": a stock Ubuntu 24.04 with systemd as PID 1 and
# Ubuntu's own Docker (docker.io, buildx and the compose plugin), as P214's server. demo.sh runs it --privileged with
# its own cgroup namespace and a fresh volume for /var/lib/docker, so its Docker starts empty: no images, no
# containers, no volumes. dev is in the docker group, so every docker command runs without sudo, as on a laptop
# where you set Docker up once.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl \
      iproute2 iptables procps ca-certificates docker.io docker-buildx docker-compose-v2 \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G docker dev \
 && touch /home/dev/.hushlogin \
 && systemctl enable docker containerd \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
