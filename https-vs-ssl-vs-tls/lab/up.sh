#!/usr/bin/env bash
# P272's lab: a laptop and a web server on one small network. 203.0.113.0/24 is a documentation range (RFC 5737). Keys are made here and thrown away.
#   leafy.test       203.0.113.80   nginx: HTTP on 80, HTTPS on 443 (TLS 1.0 to 1.3 to begin with)
#   old.leafy.test   203.0.113.81   the same certificate and key, on a server that speaks nothing but SSL 3.0 (OpenSSL's own test server)
#   mail.leafy.test  203.0.113.82   Dovecot, IMAP inside TLS on port 993
set -euo pipefail
cd "$(dirname "$0")"; P=ce-p272
for m in laptop site; do docker rm -f $P-$m >/dev/null 2>&1 || true; done; docker network rm $P >/dev/null 2>&1 || true
docker network create --subnet 203.0.113.0/24 $P >/dev/null
run() { docker run -d --privileged --name $P-$1 --hostname $1 --network $P --ip $2 --shm-size 1g --add-host leafy.test:203.0.113.80 --add-host old.leafy.test:203.0.113.81 --add-host mail.leafy.test:203.0.113.82 $P >/dev/null; }
run laptop 203.0.113.20; run site 203.0.113.80
docker exec $P-site sh -c "ip addr add 203.0.113.81/24 dev eth0; ip addr add 203.0.113.82/24 dev eth0"
docker cp -q site $P-site:/srv/; docker cp -q nginx.conf $P-site:/etc/nginx/nginx.conf; docker cp -q leafy.conf $P-site:/etc/nginx/leafy.conf
docker exec -i $P-site bash -e <<'S'
cd /etc/ssl
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 60 -subj "/CN=Our Lab CA" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout leafy.key -out leafy.csr -subj "/CN=leafy.test" 2>/dev/null
printf 'subjectAltName=DNS:leafy.test,DNS:*.leafy.test\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n' > ext
openssl x509 -req -in leafy.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 47 -extfile ext -out leafy.crt 2>/dev/null
chmod 644 leafy.key
sed -i 's/^\(MinProtocol\|CipherString\).*//' openssl.cnf
sed -i 's/^    ssl_protocols/    ssl_ciphers DEFAULT:@SECLEVEL=0;\n    ssl_protocols/' /etc/nginx/leafy.conf
nginx
mkdir -p /srv/old && cp /srv/site/index.html /srv/old/
cd /srv/old && nohup /opt/ssl3/bin/openssl s_server -ssl3 -cert /etc/ssl/leafy.crt -key /etc/ssl/leafy.key -accept 203.0.113.81:443 -cipher ALL:@SECLEVEL=0 -WWW >/tmp/old.log 2>&1 &
S
docker cp -q $P-site:/etc/ssl/ca.crt /tmp/p272-ca.crt; docker cp -q /tmp/p272-ca.crt $P-laptop:/usr/local/share/ca-certificates/lab.crt; docker exec $P-laptop update-ca-certificates >/dev/null 2>&1
docker cp -q dovecot.sh $P-site:/tmp/dovecot.sh; docker exec -d $P-site bash /tmp/dovecot.sh
docker cp -q hello.py $P-laptop:/usr/local/bin/hello; docker exec $P-laptop chmod 755 /usr/local/bin/hello
