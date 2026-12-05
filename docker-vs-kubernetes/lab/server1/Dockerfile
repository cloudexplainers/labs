# server1 for P218: a server with Docker and nothing else (the official docker:dind image, Docker 29, plus bash and
# curl). It runs inside your laptop's Docker, --privileged, so `docker stop server1` on the laptop switches the whole
# server off, the way `docker stop lab-worker2` switches off one of kind's Kubernetes machines.
FROM docker:29-dind
RUN apk add --no-cache bash curl \
 && (getent group docker || addgroup -S docker) \
 && adduser -D -s /bin/bash dev && addgroup dev docker \
 && touch /home/dev/.hushlogin
