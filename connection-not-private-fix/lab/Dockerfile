# P123's lab images, one Dockerfile with two targets (web, laptop).
#
# web:    your web server "web01": a stock Ubuntu 24.04 with systemd as PID 1, Ubuntu's own nginx, certbot with its
#         nginx plugin, and the ssl-cert package (the self-signed "snakeoil" certificate every Ubuntu server can
#         make). It serves mysite.test / www.mysite.test and staging.mysite.test. The first user is "dev" (groups adm
#         and sudo, as on a real install; sudo without a password so the pty demo needs no typed password).
# laptop: your laptop: Microsoft's Playwright image (Ubuntu 24.04 with Chromium), plus curl, openssl, faketime and
#         certutil. Chromium runs here, on the lab network, so it loads the real names on port 443 and every warning
#         page is Chromium's own.
FROM ubuntu:24.04 AS web
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl nginx openssl \
      certbot python3-certbot-nginx ssl-cert iproute2 procps less ca-certificates \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G adm,sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl mask getty@tty1.service console-getty.service \
 && rm -f /etc/nginx/sites-enabled/default
COPY site/ /var/www/mysite/
COPY staging/ /var/www/staging/
COPY nginx/mysite.conf /etc/nginx/sites-available/mysite.conf
COPY nginx/staging.conf /etc/nginx/sites-available/staging.conf
RUN ln -s /etc/nginx/sites-available/mysite.conf /etc/nginx/sites-enabled/mysite.conf \
 && ln -s /etc/nginx/sites-available/staging.conf /etc/nginx/sites-enabled/staging.conf \
 && systemctl enable nginx
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]

FROM mcr.microsoft.com/playwright/python:v1.64.1-noble AS laptop
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends curl openssl faketime libnss3-tools sudo ca-certificates \
 && pip install -q --break-system-packages playwright==1.64.1 \
 && (userdel -r pwuser 2>/dev/null || true) && (userdel -r ubuntu 2>/dev/null || true) \
 && useradd -m -s /bin/bash dev && touch /home/dev/.hushlogin
USER dev
WORKDIR /home/dev
CMD ["python3", "-m", "playwright", "run-server", "--port", "3000", "--host", "0.0.0.0"]
