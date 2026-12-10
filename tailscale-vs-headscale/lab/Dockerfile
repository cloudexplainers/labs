FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo less procps \
      ca-certificates curl python3 iproute2 iputils-ping openssh-server openssh-client netcat-openbsd gnupg \
 && rm -rf /var/lib/apt/lists/* /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/lab \
 && chmod 440 /etc/sudoers.d/lab && touch /home/dev/.hushlogin \
 && systemctl mask getty@tty1.service console-getty.service systemd-resolved.service

ARG ROLE=homeserver
ARG TARGETARCH
ARG HEADSCALE=0.29.8

RUN if [ "$ROLE" = headscale ]; then \
      curl -fsSL -o /tmp/hs.deb "https://github.com/juanfont/headscale/releases/download/v${HEADSCALE}/headscale_${HEADSCALE}_linux_${TARGETARCH}.deb" \
      && apt-get install -y /tmp/hs.deb && rm /tmp/hs.deb; \
    fi

# Pre-install official Tailscale repo & package on client machines so demo runs fast and deterministically
RUN if [ "$ROLE" = homeserver ] || [ "$ROLE" = laptop ] || [ "$ROLE" = office-laptop ]; then \
      curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.noarmor.gpg -o /usr/share/keyrings/tailscale-archive-keyring.gpg \
      && curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.tailscale-keyring.list -o /etc/apt/sources.list.d/tailscale.list \
      && apt-get update && apt-get install -y --no-install-recommends tailscale \
      && rm -rf /var/lib/apt/lists/*; \
    fi

COPY app /srv/app
COPY nas /srv/nas
COPY headscale/config.yaml /srv/headscale-config.yaml
COPY headscale/policy.hujson /srv/policy.hujson

RUN case "$ROLE" in \
      homeserver) cp /srv/app/homelab-app.service /etc/systemd/system/ && systemctl enable homelab-app.service ssh.service ;; \
      nas) cp /srv/nas/nas-ui.service /etc/systemd/system/ && systemctl enable nas-ui.service ;; \
      headscale) cp /srv/headscale-config.yaml /etc/headscale/config.yaml && cp /srv/policy.hujson /etc/headscale/policy.hujson && systemctl enable headscale.service ;; \
    esac

STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
