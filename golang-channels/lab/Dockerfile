# Sue's laptop for P160 "Golang Channels (chan) in 5 Minutes": a stock Ubuntu 24.04 with Go copied in from the
# official golang image (the same files as the go.dev download, unpacked into /usr/local/go). Sue runs a small hay
# delivery business; her project is ~/hay (go mod init hay, done at build). Each version of the Go file she types in
# her editor waits in /srv/steps and is copied in off camera.
FROM golang:1.27 AS go
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates procps \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash sue \
 && touch /home/sue/.hushlogin \
 && echo 'export PATH=$PATH:/usr/local/go/bin' >> /home/sue/.bashrc
COPY --from=go /usr/local/go /usr/local/go
COPY --chown=sue:sue steps /srv/steps
USER sue
RUN mkdir -p /home/sue/hay && cd /home/sue/hay && /usr/local/go/bin/go mod init hay 2>/dev/null \
 && for s in /srv/steps/*/; do rm -f *.go; cp $s/*.go . && /usr/local/go/bin/go vet . || exit 1; done \
 && rm -f *.go
USER root
CMD ["sleep", "infinity"]
