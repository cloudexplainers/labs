# Stock Ubuntu 24.04 with systemd, Ubuntu's nginx, Python 3 + gunicorn, curl and openssl for P179
# "Nginx: Full Tutorial for Beginners". All demos run as ordinary user `dev` (sudo NOPASSWD) inside an interactive pty.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      systemd systemd-sysv dbus sudo curl nginx gunicorn python3 \
      openssl procps iproute2 ca-certificates \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G adm,sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && systemctl mask getty@tty1.service console-getty.service
COPY app.py /opt/shop/app.py
COPY www/ /var/www/shop/
RUN python3 -c 'import json; open("/var/www/shop/catalog.json","w").write(json.dumps({"items":[{"id":i,"sku":f"SKU-{i:04d}","name":f"Cloud Widget Model {i}","category":"infrastructure","price":round(19.99+(i%15)*3.5,2),"in_stock":True,"description":"Standard production widget with full telemetry and multi-region support."} for i in range(250)]},indent=2)+"\n")' \
 && chown -R dev:dev /opt/shop /var/www/shop
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
