# The lab's Linux machines (P269): Ubuntu 24.04 with systemd, so systemd-resolved holds port 53 the way it does on a real Ubuntu server.
FROM ubuntu:24.04
ARG HTTPS_PROXY
ENV DEBIAN_FRONTEND=noninteractive
COPY ca.crt /usr/local/share/ca-certificates/lab-egress.crt
COPY ca.crt /etc/ssl/certs/ca-certificates.crt
RUN sed -i 's#http://#https://#' /etc/apt/sources.list.d/ubuntu.sources \
 && printf 'Acquire::https::CaInfo "/etc/ssl/certs/ca-certificates.crt";\nAcquire::https::Proxy "%s";\n' "$HTTPS_PROXY" > /etc/apt/apt.conf.d/99lab \
 && apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv systemd-resolved dbus libnss-resolve iproute2 iputils-ping \
      isc-dhcp-client bind9-dnsutils curl ca-certificates sudo procps nano less vim-tiny python3 docker.io docker-compose-v2 iptables udev \
 && update-ca-certificates && rm /etc/apt/apt.conf.d/99lab \
 && useradd -m -s /bin/bash -G sudo,docker you && echo 'you ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/you \
 && systemctl mask systemd-networkd-wait-online.service systemd-udevd.service getty@.service console-getty.service \
 && systemctl disable docker.service docker.socket containerd.service; systemctl enable systemd-resolved systemd-networkd; true
CMD ["/sbin/init"]
