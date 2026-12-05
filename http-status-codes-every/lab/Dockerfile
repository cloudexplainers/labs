# P216's lab images, one Dockerfile with two targets (web, laptop).
#
# web:    your server "web01": a stock Ubuntu 24.04 with systemd as PID 1, Ubuntu's own nginx in front, and your notes
#         app (Flask, run by gunicorn, both from Ubuntu's archive) behind it as a systemd service, notes.service. nginx
#         serves /var/www/notes (static files) and passes everything else to the app on 127.0.0.1:8000. The first user
#         is "dev" (groups adm and sudo, as on a real install; sudo without a password so the pty demo needs none).
# laptop: your laptop: a stock Ubuntu 24.04 with curl, and a real CSV of 100,000 notes (about 2 MB) for the upload
#         step.
FROM ubuntu:24.04 AS web
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus sudo curl nginx \
      python3-flask gunicorn iproute2 procps less ca-certificates \
 && rm -f /usr/sbin/policy-rc.d \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G adm,sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin \
 && systemctl mask getty@tty1.service console-getty.service \
 && rm -f /etc/nginx/sites-enabled/default
COPY site/ /var/www/notes/
COPY app/app.py /srv/notes/app.py
COPY app/notes.service /etc/systemd/system/notes.service
COPY nginx/notes.conf /etc/nginx/sites-available/notes
RUN ln -s /etc/nginx/sites-available/notes /etc/nginx/sites-enabled/notes \
 && chown -R dev:dev /srv/notes \
 && systemctl enable nginx notes
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]

FROM ubuntu:24.04 AS laptop
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends curl python3 ca-certificates \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash dev && touch /home/dev/.hushlogin \
 && python3 -c "import random; random.seed(216); w=['buy','milk','call','the','bank','renew','passport','book','dentist','fix','bike','pay','rent','water','plants','email','team']; open('/home/dev/notes-backup.csv','w').write('id,title\n'+''.join(f'{i},'+' '.join(random.choice(w) for _ in range(3))+'\n' for i in range(1,100001)))" \
 && chown dev:dev /home/dev/notes-backup.csv
USER dev
WORKDIR /home/dev
CMD ["sleep", "infinity"]
