# Your laptop for P212 "How API Webhooks Work": a stock Ubuntu 24.04 with Ubuntu's own Python 3.12 and Flask, git,
# the GitHub CLI (gh), curl and jq, plus Cloudflare's cloudflared from its own release (a quick tunnel gives the
# laptop a public https address with no Cloudflare account). No key or token is baked in: demo.sh passes GH_TOKEN
# at run time and the webhook secret is a made-up lab value written by the driver.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-flask git gh curl jq ca-certificates procps bsdextrautils \
 && rm -rf /var/lib/apt/lists/*
ARG TARGETARCH
RUN curl -fsSL -o /tmp/cf.deb https://github.com/cloudflare/cloudflared/releases/download/2026.11.1/cloudflared-linux-${TARGETARCH}.deb \
 && dpkg -i /tmp/cf.deb && rm /tmp/cf.deb
RUN userdel -r ubuntu && useradd -m -s /bin/bash dev && touch /home/dev/.hushlogin
USER dev
RUN git config --global user.name "You" && git config --global user.email "you@example.com" \
 && git config --global init.defaultBranch main && git config --global pull.ff only
COPY --chown=dev:dev app /home/dev/app
WORKDIR /home/dev/app
