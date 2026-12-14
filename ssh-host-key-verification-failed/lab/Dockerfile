# Sandboxed OpenSSH lab on Ubuntu 26.04 (stock OpenSSH server + client).
#   app-01 (10.42.0.10): systemd + sshd listening on ports 22 and 2222; fresh host keys generated at start.
#   app-02 (10.42.0.11): second server for first-boot BatchMode / accept-new / key-change proofs.
#   laptop (10.42.0.20): OpenSSH client (dev@laptop) connecting over the isolated lab bridge.
FROM ubuntu:26.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends sudo iproute2 procps ca-certificates man-db \
 && userdel -r ubuntu && useradd -m -s /bin/bash -G sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin

FROM base AS server
RUN apt-get install -y --no-install-recommends systemd systemd-sysv dbus openssh-server \
 && rm -f /etc/ssh/ssh_host_* \
 && printf 'Port 22\nPort 2222\n' > /etc/ssh/sshd_config.d/99-ports.conf \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]

FROM base AS laptop
RUN apt-get install -y --no-install-recommends openssh-client
CMD ["sleep", "infinity"]
