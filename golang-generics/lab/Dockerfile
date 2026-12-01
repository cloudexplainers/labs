# Your laptop for P162 "Golang Generics ([T any]) in 5 Minutes": a stock Ubuntu 24.04 with Go copied in from the
# official golang image (the same files as the go.dev download, unpacked into /usr/local/go). Your online checkout's
# Go code is ~/cart (go mod init cart, done at build). Each version of main.go you type in your editor waits in
# /srv/steps and is copied in off camera.
FROM golang:1.27 AS go
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates procps \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash dev \
 && touch /home/dev/.hushlogin \
 && echo 'export PATH=$PATH:/usr/local/go/bin' >> /home/dev/.bashrc
COPY --from=go /usr/local/go /usr/local/go
COPY --chown=dev:dev steps /srv/steps
USER dev
RUN mkdir -p /home/dev/cart && cd /home/dev/cart && /usr/local/go/bin/go mod init cart 2>/dev/null
USER root
CMD ["sleep", "infinity"]
