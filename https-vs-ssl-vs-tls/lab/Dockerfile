# One image for P272's lab: Debian 13 with its own OpenSSL, nginx, Wireshark, Chromium and Thunderbird, plus a second OpenSSL built from Debian's own
# source with SSL 3 switched back on (/opt/ssl3), because no current package can speak it.
FROM debian:13
ENV DEBIAN_FRONTEND=noninteractive
ARG PROXY=""
COPY proxy-ca.cr[t] /usr/local/share/ca-certificates/
RUN if [ -n "$PROXY" ]; then printf 'Acquire::https::Proxy "%s";\nAcquire::http::Proxy "DIRECT";\nAcquire::https::CaInfo "/usr/local/share/ca-certificates/proxy-ca.crt";\n' "$PROXY" > /etc/apt/apt.conf.d/99proxy; mv /usr/local/share/ca-certificates/proxy-ca.crt /etc/proxy-ca.crt; sed -i 's#/usr/local/share/ca-certificates/proxy-ca.crt#/etc/proxy-ca.crt#' /etc/apt/apt.conf.d/99proxy; sed -i 's#http://#https://#' /etc/apt/sources.list.d/debian.sources; fi; sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources
RUN echo 'wireshark-common wireshark-common/install-setuid boolean true' | debconf-set-selections \
 && apt-get update && apt-get install -y --no-install-recommends iproute2 tcpdump tshark curl nginx openssl ca-certificates python3 procps iputils-ping \
      chromium firefox-esr wireshark thunderbird dovecot-imapd xvfb xdotool openbox ffmpeg imagemagick libnss3-tools fonts-dejavu fonts-inter adwaita-icon-theme x11-utils dbus-x11 build-essential dpkg-dev perl
RUN cd /usr/src && apt-get source -q openssl && cd openssl-*/ && ./Configure --prefix=/opt/ssl3 --openssldir=/opt/ssl3 no-shared no-tests enable-ssl3 enable-ssl3-method enable-weak-ssl-ciphers >/dev/null \
 && make -j4 >/dev/null 2>&1 && make install_sw >/dev/null 2>&1 && cp apps/openssl.cnf /opt/ssl3/ && cd / && rm -rf /usr/src/openssl* && /opt/ssl3/bin/openssl version
RUN useradd -m -s /bin/bash you
CMD ["sleep", "infinity"]
