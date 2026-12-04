# P219's lab: your laptop. Stock Ubuntu 24.04 with Ubuntu's own git and no global Git settings beyond a name and an
# email, so every message is what a fresh install prints. The team's "server" is a bare repository on the same box
# (/srv/git/app.git), cloned into ~/app. A second user, mate, is the teammate whose commits land on main.
FROM ubuntu:24.04
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      git ca-certificates >/dev/null \
 && rm -rf /var/lib/apt/lists/* && userdel -r ubuntu 2>/dev/null; \
    useradd -m -s /bin/bash dev && useradd -m -s /bin/bash mate \
 && mkdir -p /srv/git && chmod 1777 /srv/git
