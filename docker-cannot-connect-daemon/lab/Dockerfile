# Ubuntu 24.04 Linux server with systemd as PID 1 and real Docker Engine (docker.io).
# Runs --privileged with its own cgroup namespace to test real dockerd service, socket
# permissions, daemon.json failures, DOCKER_HOST overrides, and docker contexts.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      systemd systemd-sysv dbus sudo curl procps ca-certificates python3 \
      docker.io \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G docker,sudo dev \
 && useradd -m -s /bin/bash -G sudo deploy \
 && echo "dev ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/dev \
 && echo "deploy ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/deploy \
 && chmod 0440 /etc/sudoers.d/dev /etc/sudoers.d/deploy \
 && touch /home/dev/.hushlogin /home/deploy/.hushlogin \
 && systemctl enable docker containerd \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
