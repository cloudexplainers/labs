# "How to Fix SSH 'Permissions Are Too Open' Errors": two stock Ubuntu 26.04 machines.
#   laptop  your laptop: the OpenSSH client and two accounts, you and guest (any second account on a computer).
#   shop    the server: systemd as PID 1, Ubuntu's own OpenSSH server, the account ubuntu, key login only.
FROM ubuntu:26.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends sudo procps iproute2 curl python3 ca-certificates openssh-client

FROM base AS laptop
RUN userdel -r ubuntu && useradd -m -s /bin/bash you && useradd -m -s /bin/bash guest \
 && touch /home/you/.hushlogin /home/guest/.hushlogin && chmod 755 /home/you && install -d -o you -g you -m 755 /home/you/Downloads
CMD ["sleep", "infinity"]

FROM base AS shop
RUN apt-get install -y --no-install-recommends systemd systemd-sysv dbus openssh-server \
 && systemctl disable ssh.socket && systemctl enable ssh.service \
 && systemctl mask getty@tty1.service console-getty.service \
 && printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\n' > /etc/ssh/sshd_config.d/10-keys-only.conf \
 && echo 'ubuntu ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ubuntu && chmod 440 /etc/sudoers.d/ubuntu \
 && touch /home/ubuntu/.hushlogin && install -d -o ubuntu -g ubuntu -m 700 /home/ubuntu/.ssh
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
