FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    nginx dnsmasq dnsutils iproute2 curl jq python3 python3-flask gunicorn procps ca-certificates \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /var/cache/nginx/cdn /var/lib/origin /opt/lab && chmod 777 /var/cache/nginx/cdn /var/lib/origin
COPY origin_app.py /opt/lab/origin_app.py
COPY edge_base.conf /opt/lab/edge_base.conf
COPY edge_lock.conf /opt/lab/edge_lock.conf
CMD ["sleep", "infinity"]
