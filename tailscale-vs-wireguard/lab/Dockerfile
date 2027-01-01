# One image for the lab's Linux machines (P262): Ubuntu 24.04 with systemd. WireGuard and Tailscale are NOT in it on the real run: the demo installs them on camera, from inside the lab.
# CLOUD=1 (a container with no way out but a proxy, and no WireGuard in its kernel) puts them in beforehand, with wireguard-go for the tunnel.
FROM ubuntu:24.04
ARG HTTPS_PROXY="" CLOUD="" TARGETARCH
ENV DEBIAN_FRONTEND=noninteractive
COPY build/ca.crt /tmp/ca.crt
RUN set -e; if [ -n "$CLOUD" ]; then mkdir -p /etc/ssl/certs /usr/local/share/ca-certificates; cp /tmp/ca.crt /usr/local/share/ca-certificates/lab-egress.crt; cp /tmp/ca.crt /etc/ssl/certs/ca-certificates.crt; sed -i 's#http://#https://#' /etc/apt/sources.list.d/ubuntu.sources; \
      printf 'Acquire::https::CaInfo "/etc/ssl/certs/ca-certificates.crt";\nAcquire::https::Proxy "%s";\n' "$HTTPS_PROXY" > /etc/apt/apt.conf.d/99lab; fi; \
    apt-get update; apt-get install -y --no-install-recommends systemd systemd-sysv dbus iproute2 iputils-ping curl ca-certificates sudo procps nano less python3 iptables nftables tcpdump iperf3 netcat-openbsd gnupg openssl kmod; \
    if [ -n "$CLOUD" ]; then update-ca-certificates; apt-get install -y --no-install-recommends wireguard-tools wireguard-go; \
      curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.noarmor.gpg -o /usr/share/keyrings/tailscale-archive-keyring.gpg; curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.tailscale-keyring.list -o /etc/apt/sources.list.d/tailscale.list; \
      apt-get update; apt-get install -y --no-install-recommends tailscale; rm /etc/apt/apt.conf.d/99lab; fi; \
    rm -f /usr/sbin/policy-rc.d; userdel -r ubuntu 2>/dev/null || true; useradd -m -s /bin/bash you; echo 'you ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/you; touch /home/you/.hushlogin; \
    systemctl mask getty@.service console-getty.service systemd-udevd.service systemd-networkd-wait-online.service systemd-resolved.service
# the lab's own sign-in server: Headscale, the open-source stand-in for Tailscale's
ARG HEADSCALE=0.29.8
RUN curl -fsSL -o /tmp/hs.deb "https://github.com/juanfont/headscale/releases/download/v${HEADSCALE}/headscale_${HEADSCALE}_linux_${TARGETARCH:-amd64}.deb" && dpkg -x /tmp/hs.deb /opt/headscale && ln -s /opt/headscale/usr/bin/headscale /usr/local/bin/headscale && rm /tmp/hs.deb
COPY headscale.yaml /etc/headscale/config.yaml
COPY photos /srv/photos
COPY units /etc/systemd/system
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
