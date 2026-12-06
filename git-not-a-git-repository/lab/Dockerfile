# P198's lab: your laptop. Stock Ubuntu 24.04 with Ubuntu's own git, unzip, and Ubuntu's docker command (docker.io,
# docker-buildx, as P140) talking to the Mac's Docker engine through its socket, mounted by demo.sh; dev is in the
# socket's group (root) for that only. No global Git settings beyond a name, an email and main as the first branch's
# name, so every message is what a fresh install prints. Your repository's "server" is a bare repository on the same
# box (/srv/git/shop.git), as P176 and P219.
FROM ubuntu:24.04
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      git ca-certificates unzip zip procps docker.io docker-buildx >/dev/null \
 && rm -rf /var/lib/apt/lists/* && userdel -r ubuntu 2>/dev/null; \
    useradd -m -s /bin/bash dev && usermod -aG root dev && touch /home/dev/.hushlogin \
 && mkdir -p /srv/git /srv/shop && chmod 1777 /srv/git
COPY --chown=dev:dev shop/ /srv/shop/
COPY --chown=dev:dev steps/ /srv/steps/
CMD ["sleep", "infinity"]
