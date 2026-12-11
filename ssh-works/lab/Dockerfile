# P210 "How SSH Works": the lab's machines, all stock Ubuntu 26.04 (OpenSSH 10.2p1), on a lab network of their own.
#   server  your server (192.168.60.10): systemd as PID 1 and Ubuntu's own OpenSSH server, started the way Ubuntu
#           starts it. Its host keys are removed here and made when the container starts (demo.sh runs ssh-keygen -A),
#           like a fresh install, so every run has its own.
#   legacy  a second server from the same image (192.168.60.30), set up like an older device that only offers one
#           old key exchange method (lab/legacy.conf, copied in by demo.sh).
#   laptop  your laptop (192.168.60.20): Ubuntu's OpenSSH client, tcpdump to record what crosses the network, and
#           tshark (Wireshark's command-line reader) to label each recorded packet.
# dev may run sudo without a password (lab only), so `sudo tcpdump` and `journalctl` work without a prompt.
FROM ubuntu:26.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends sudo iproute2 procps ca-certificates \
 && userdel -r ubuntu && useradd -m -s /bin/bash -G sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin

FROM base AS server
RUN apt-get install -y --no-install-recommends systemd systemd-sysv dbus openssh-server \
 && rm -f /etc/ssh/ssh_host_* \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]

FROM base AS laptop
RUN apt-get install -y --no-install-recommends openssh-client tcpdump tshark netcat-openbsd
CMD ["sleep", "infinity"]
