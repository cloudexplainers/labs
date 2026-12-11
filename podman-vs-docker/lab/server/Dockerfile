# Ubuntu 24.04 Linux server with systemd as PID 1, real Docker Engine (docker.io + compose-v2)
# and real rootless Podman (podman + uidmap + slirp4netns + fuse-overlayfs) side by side.
# Runs --privileged with its own cgroup namespace and real volumes for container storage.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      systemd systemd-sysv dbus dbus-user-session sudo curl iproute2 iptables \
      procps psmisc ca-certificates python3 \
      docker.io docker-buildx docker-compose-v2 \
      podman catatonit uidmap slirp4netns fuse-overlayfs \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G docker,sudo dev \
 && echo "dev ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/dev \
 && chmod 0440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl enable docker containerd \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
