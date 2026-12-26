# The door knocker for P272: Debian 13's own OpenSSL source, built with SSL 3 switched back on. Used only to say hello to a server and hang up.
FROM debian:13-slim
RUN sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources && apt-get update && apt-get install -y --no-install-recommends build-essential dpkg-dev perl python3 openssl ca-certificates
RUN cd /usr/src && apt-get source -q openssl && cd openssl-*/ && ./Configure --prefix=/opt/ssl3 --openssldir=/opt/ssl3 no-shared no-tests enable-ssl3 enable-ssl3-method enable-weak-ssl-ciphers >/dev/null \
 && make -j6 >/dev/null 2>&1 && make install_sw >/dev/null 2>&1 && cp apps/openssl.cnf /opt/ssl3/ && /opt/ssl3/bin/openssl version
COPY knock.py /knock.py
CMD ["python3", "/knock.py"]
