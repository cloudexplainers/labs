# The laptop in the video: a stock Python image, the draw-off folder and nothing installed yet. No key is baked in.
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl jq socat procps && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash dev
USER dev
WORKDIR /home/dev/draw-off
