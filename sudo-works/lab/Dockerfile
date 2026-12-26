# One throwaway Linux machine. BASE is debian:13 (classic sudo) or ubuntu:26.04 (the new sudo, sudo-rs).
ARG BASE
FROM $BASE
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -q && apt-get install -y -q sudo systemd systemd-sysv dbus procps gcc libc6-dev nano nginx-light man-db less psmisc strace >/dev/null
CMD ["/sbin/init"]
