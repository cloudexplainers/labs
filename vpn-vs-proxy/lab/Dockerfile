# One image for every machine in P255's lab: Debian 13 with the archive's own WireGuard, Squid, tcpdump, Wireshark and Chromium.
FROM debian:13-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN echo 'wireshark-common wireshark-common/install-setuid boolean true' | debconf-set-selections \
 && apt-get update && apt-get install -y --no-install-recommends wireguard-tools wireguard-go iproute2 iptables tcpdump tshark curl \
      squid-openssl dnsmasq openssl ca-certificates python3 procps sudo iputils-ping \
      chromium firefox-esr wireshark xvfb xdotool openbox ffmpeg libnss3-tools fonts-dejavu fonts-inter adwaita-icon-theme x11-utils \
 && useradd -m -s /bin/bash you && useradd -m -s /bin/bash cafe && useradd -m -s /bin/bash admin \
 && echo 'ALL ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/lab && echo 'Defaults !admin_flag' >> /etc/sudoers.d/lab
CMD ["sleep", "infinity"]
