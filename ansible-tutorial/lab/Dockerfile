# P205's lab image: a stock Ubuntu 24.04 with systemd as PID 1, for every machine of the tutorial's small network.
#   target "server": what a fresh cloud server looks like (python3, an SSH server, a user "dev" who can sudo without a
#                    password, a password for the first SSH login, nothing else installed) for web1, web2, web3 and lb1
#   target "laptop": your own computer, the control node: the same Ubuntu with pipx and an SSH client, and no Ansible
#                    yet (it is installed on camera)
# The lab password is a made-up value for these throwaway containers; it is typed into ssh-copy-id once and never shown.
FROM ubuntu:24.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl python3 \
      openssh-client iproute2 procps less nano ca-certificates \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G adm,sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]

FROM base AS server
ARG LABPW=lab-only-pw-205
# Each server gets its own SSH host keys when its container starts (demo.sh), as cloud-init makes them on a real cloud
# server's first boot: the package made one set at build time, which every container would otherwise share.
RUN apt-get install -y --no-install-recommends openssh-server \
 && echo "dev:${LABPW}" | chpasswd \
 && rm -f /etc/ssh/ssh_host_* \
 && systemctl enable ssh

FROM base AS laptop
RUN apt-get install -y --no-install-recommends pipx git
