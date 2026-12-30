FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
COPY ca.crt /etc/ccr-ca.crt
RUN sed -i 's#http://#https://#g' /etc/apt/sources.list.d/ubuntu.sources && printf 'Acquire::https::CaInfo "/etc/ccr-ca.crt";\nAcquire::https::Proxy "http://127.0.0.1:36153";\n' > /etc/apt/apt.conf.d/99p && apt-get update -q && apt-get install -y -q sudo systemd systemd-sysv dbus procps nano less curl zstd pciutils ca-certificates >/dev/null
CMD ["/sbin/init"]
