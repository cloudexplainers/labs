# P204's lab image: a stock Ubuntu 24.04 with systemd as PID 1, used for both computers of the lab:
#   laptop   the viewer's computer (8 GB-class, CPU only), where Ollama is installed on camera with Ollama's own
#            install script (which makes the ollama user and the systemd service, as on a real Linux PC)
#   desktop  a second computer on the same network, that asks the laptop's Ollama for answers
# dev is the first user (groups adm and sudo, as on a real install; sudo without a password so the pty demo needs no
# typed password). zstd is on every Ubuntu desktop install; the install script needs it to unpack Ollama.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl ca-certificates \
      zstd python3 python3-requests jq procps iproute2 iputils-ping less nano \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G adm,sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl mask getty@tty1.service console-getty.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
