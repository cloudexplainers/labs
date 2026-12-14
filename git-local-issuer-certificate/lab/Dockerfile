# The lab's images, one Dockerfile with four targets (certs, server, proxy, laptop).
FROM python:3.12-slim AS certs
RUN pip install -q cryptography
COPY make_certs.py /
RUN python /make_certs.py /certs

# Your company's Git servers: stock Ubuntu 24.04 nginx serving one bare repo through git-http-backend.
# The same image runs as git.corp.internal (git.conf) and as the mirror (mirror.conf, chosen at docker run).
FROM ubuntu:24.04 AS server
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends nginx fcgiwrap spawn-fcgi git sudo openssl \
 && rm /etc/nginx/sites-enabled/default && userdel -r ubuntu \
 && useradd -m -s /bin/bash admin && touch /home/admin/.hushlogin \
 && echo 'admin ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/admin
COPY --from=certs /certs/git.key /certs/git-fullchain.crt /certs/mirror.crt /certs/mirror.key \
     /certs/expired.key /certs/expired-fullchain.crt /certs/corp-issuing-ca.crt /etc/nginx/certs/
COPY server/git-backend.conf /etc/nginx/
COPY server/git.conf server/mirror.conf /etc/nginx/sites-available/
COPY server/start.sh server/make_repo.sh /usr/local/bin/
RUN sh /usr/local/bin/make_repo.sh
CMD ["sh", "/usr/local/bin/start.sh"]

# The network's TLS inspection proxy: stock mitmproxy with the company's inspection CA.
FROM mitmproxy/mitmproxy:12.3.1 AS proxy
COPY --from=certs /certs/inspection.pem /home/mitmproxy/.mitmproxy/mitmproxy-ca.pem
CMD ["mitmdump", "--listen-port", "8080", "--set", "confdir=/home/mitmproxy/.mitmproxy", "-q"]

# Your laptop: stock AlmaLinux 10 with its own Git (OpenSSL), OpenSSL and sudo. The network's proxy settings sit in
# /etc/profile.d/proxy.sh, as IT set them: HTTPS goes through the inspection proxy, except the company's own
# .corp.internal servers. The two CA files sit in ~/Downloads, as IT handed them out. dev may use sudo without a
# password (a lab shortcut).
FROM almalinux:10 AS laptop
RUN dnf install -y -q git-core git-core-doc openssl sudo less && dnf clean all \
 && useradd -m -s /bin/bash dev && mkdir /home/dev/Downloads \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev \
 && printf 'export https_proxy=http://proxy.corp.internal:8080\nexport no_proxy=.corp.internal\n' > /etc/profile.d/proxy.sh
COPY --from=certs /certs/corp-root-ca.crt /certs/corp-inspection-ca.crt /home/dev/Downloads/
RUN chown -R dev:dev /home/dev/Downloads
CMD ["sleep", "infinity"]

# Two more machines, only to show how other Git builds word the same failure: Fedora 45 (newer curl) and Ubuntu
# 24.04 (Git built on GnuTLS), each with its distribution's own Git.
FROM fedora:45 AS fedora
RUN dnf install -y -q git-core && dnf clean all
COPY --from=certs /certs/corp-root-ca.crt /root/
CMD ["sleep", "infinity"]

FROM ubuntu:24.04 AS ubuntu
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates sudo
COPY --from=certs /certs/corp-root-ca.crt /root/
CMD ["sleep", "infinity"]
