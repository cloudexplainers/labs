# P229's lab: your laptop. Stock Ubuntu 24.04 with Ubuntu's own git and python3 (the shop app uses only the standard
# library), no global Git settings beyond a name and an email, so every message is what a fresh install prints.
FROM ubuntu:24.04
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      git python3 ca-certificates >/dev/null \
 && rm -rf /var/lib/apt/lists/* && userdel -r ubuntu 2>/dev/null; \
    useradd -m -s /bin/bash dev
COPY history.py check.sh /srv/lab/
