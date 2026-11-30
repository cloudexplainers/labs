# Chris's laptop for P161 "Golang Type Assertions in 5 Minutes": a stock Ubuntu 24.04 with Go copied in from the
# official golang image (the same files as the go.dev download, unpacked into /usr/local/go). Chris runs a barber
# shop; his booking program is ~/shop (go mod init shop, done at build). The bookings his website and phone app send
# (JSON files) wait in /srv/bookings, and each version of the Go file he types in his editor waits in /srv/steps; both
# are copied in off camera.
FROM golang:1.27 AS go
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates procps \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash chris \
 && touch /home/chris/.hushlogin \
 && echo 'export PATH=$PATH:/usr/local/go/bin' >> /home/chris/.bashrc
COPY --from=go /usr/local/go /usr/local/go
COPY --chown=chris:chris steps /srv/steps
COPY --chown=chris:chris bookings /srv/bookings
USER chris
RUN mkdir -p /home/chris/shop && cd /home/chris/shop && /usr/local/go/bin/go mod init shop 2>/dev/null \
 && for s in /srv/steps/*/; do rm -f *.go; cp $s/*.go . && /usr/local/go/bin/go vet . || exit 1; done \
 && rm -f *.go
USER root
CMD ["sleep", "infinity"]
