# Lab machines for "How to Fix ECONNREFUSED 127.0.0.1:27017". Both start from the official mongo:8 image (Ubuntu with
# mongod and mongosh), plus `ss` and `pgrep` so a viewer's own checks run the same here.
#   db:  MongoDB in its own container (the image's own mongod)
#   app: the app's machine: Node.js from Ubuntu's archive and a tiny shop app on the official MongoDB driver;
#        mongod is installed here too, but not started
FROM mongo:8 AS db
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      iproute2 procps netcat-openbsd >/dev/null && rm -rf /var/lib/apt/lists/*

FROM db AS app
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      nodejs npm sudo >/dev/null \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -s /bin/bash dev && echo "dev ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/dev \
    && mkdir -p /var/log/mongodb /data/db && chown -R dev /var/log/mongodb /data/db
COPY --chown=dev app/ /home/dev/shop/
RUN cd /home/dev/shop && su dev -c "npm install --no-audit --no-fund --loglevel=error mongodb@6" >/dev/null
CMD ["sleep", "infinity"]
