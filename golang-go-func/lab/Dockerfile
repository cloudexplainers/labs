# Your laptop for P163 "Golang go func(): Starting Goroutines in 5 Minutes": a stock Ubuntu 24.04 with Go copied in
# from the official golang image (the same files as the go.dev download, unpacked into /usr/local/go), plus gcc, which
# Go's race detector (go run -race) needs on Linux. Your online checkout's Go code is ~/checkout (go mod init
# checkout, done at build). Each version of main.go you type in your editor waits in /srv/steps and is copied in off
# camera.
FROM golang:1.27 AS go
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates procps gcc libc6-dev \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash dev \
 && touch /home/dev/.hushlogin \
 && echo 'export PATH=$PATH:/usr/local/go/bin' >> /home/dev/.bashrc
COPY --from=go /usr/local/go /usr/local/go
COPY --chown=dev:dev steps /srv/steps
USER dev
RUN mkdir -p /home/dev/checkout && cd /home/dev/checkout && /usr/local/go/bin/go mod init checkout 2>/dev/null
USER root
CMD ["sleep", "infinity"]
