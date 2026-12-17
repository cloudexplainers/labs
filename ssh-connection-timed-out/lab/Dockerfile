# "How to Fix SSH 'Connection Timed Out' Errors": four stock Ubuntu 26.04 machines on three lab networks.
#   laptop    your laptop (192.168.1.20): the OpenSSH client, nc, tcpdump.
#   router    your home router (192.168.1.1 / 203.0.113.7): NAT and a stateful firewall, like most home routers.
#   firewall  the firewall in front of your server (203.0.113.1 / 198.51.100.1): it plays the cloud's security group.
#   server    your server (198.51.100.10): systemd as PID 1 and Ubuntu's own OpenSSH server.
# sshd runs as a plain service (ssh.service), not socket-activated, so `systemctl stop ssh` really stops it and
# `ss -tlnp` names sshd. dev may run sudo without a password (lab only).
FROM ubuntu:26.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
# Ubuntu's container image leaves man pages out; keep them, so the docs quoted in the video come from these machines.
RUN sed -i '/usr\/share\/man/d' /etc/dpkg/dpkg.cfg.d/excludes \
 && apt-get update && apt-get install -y --no-install-recommends sudo iproute2 iputils-ping procps ca-certificates \
      tcpdump netcat-openbsd iptables conntrack openssh-client man-db \
 && userdel -r ubuntu && useradd -m -s /bin/bash -G sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && rm /usr/bin/man && dpkg-divert --quiet --remove --rename /usr/bin/man
CMD ["sleep", "infinity"]

FROM base AS server
RUN apt-get install -y --no-install-recommends systemd systemd-sysv dbus openssh-server \
 && rm -f /etc/ssh/ssh_host_* \
 && systemctl disable ssh.socket && systemctl enable ssh.service \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
