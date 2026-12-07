# P207's lab image: a stock Ubuntu 24.04 desktop-class laptop with systemd as PID 1 (Docker Desktop on the Mac:
# CPU only, no GPU). Both tools end up on this one machine, so every comparison runs on the same CPU and memory:
#   Ollama     installed on camera with Ollama's own install script (the ollama user and the systemd service)
#   LM Studio  the desktop app, installed the way a viewer would: LM Studio's own Linux package from lmstudio.ai
#              (version 0.4.30, arm64, checked against the SHA-512 the download page lists). Its window runs on a
#              virtual screen (Xvfb) and is captured over Chromium's DevTools protocol; its `lms` command comes with it.
# dev is the first user (groups adm and sudo, as on a real install; sudo without a password so the pty demo needs no
# typed password). zstd is on every Ubuntu desktop install; Ollama's install script needs it to unpack.
# The openai package is the one an app would use to call either tool (both speak the OpenAI API).
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus dbus-x11 sudo curl ca-certificates \
      zstd python3 python3-pip python3-requests jq procps iproute2 less nano file xvfb xauth socat \
      fonts-dejavu-core fonts-noto-core libasound2t64 libgomp1 libatomic1 fonts-noto-color-emoji \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G adm,sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl mask getty@tty1.service console-getty.service
RUN pip3 install --break-system-packages --no-cache-dir openai==2.* \
 && python3 -c "import openai; print(openai.__version__)"
ARG LMS=0.4.30-2
ARG LMS_SHA512=48fd85ee212642e8b6967e1fa081357a82be1f4ef11df6776935bca586a3b87c5dd750397a5905f7b7ccac54cd9cccc16b3ac845748165b2c449b494767b389c
RUN curl -fsSL -o /tmp/lmstudio.deb https://installers.lmstudio.ai/linux/arm64/$LMS/LM-Studio-$LMS-arm64.deb \
 && echo "$LMS_SHA512  /tmp/lmstudio.deb" | sha512sum -c - \
 && apt-get update && apt-get install -y --no-install-recommends /tmp/lmstudio.deb \
 && rm -f /tmp/lmstudio.deb && rm -rf /var/lib/apt/lists/*
COPY start-gui.sh /usr/local/bin/start-gui.sh
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
