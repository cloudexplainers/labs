# Your laptop for P214: a stock Ubuntu 24.04 on the same lab network as your server (192.168.50.20), with curl and
# Python. It reaches the server only through the lab network, like any other machine in the office. whoami.py
# (started off camera) answers every request with the address it came from, to show what the server's NAT rewrites.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends curl python3 iproute2 ca-certificates \
 && userdel -r ubuntu && useradd -m -s /bin/bash dev && touch /home/dev/.hushlogin
COPY whoami.py /usr/local/bin/whoami.py
CMD ["sleep", "infinity"]
