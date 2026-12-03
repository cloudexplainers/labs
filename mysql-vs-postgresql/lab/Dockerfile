# P217 lab: the same small shop database in MySQL and in PostgreSQL, and a laptop with both clients.
#   mysql     the official MySQL 8.4 LTS image (pinned), plus procps so `ps` works in its window
#   postgres  the official PostgreSQL 19 image (pinned; it already has ps)
#   laptop    stock Ubuntu 24.04: Ubuntu's mysql client, psql 19 from the PostgreSQL project's own apt repository,
#             Python 3.12 with Ubuntu's PyMySQL and psycopg2; user dev
FROM mysql:8.4@sha256:dda33f32f0a2dce4cdbf3ffc3ea4db2a99d8f3fa4f22ad41986995f5b9fa46e5 AS mysql
RUN microdnf install -y procps-ng >/dev/null && microdnf clean all >/dev/null
COPY mysql-init.sql /docker-entrypoint-initdb.d/init.sql

FROM postgres:19@sha256:4ea94de574c17f0372722806c949757050fbb1cd7648410fe45d6bba275cc00e AS postgres
COPY pg-init.sh /docker-entrypoint-initdb.d/init.sh

FROM ubuntu:24.04 AS laptop
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      postgresql-common ca-certificates mysql-client python3 python3-pymysql python3-psycopg2 procps less >/dev/null \
 && /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y >/dev/null 2>&1 \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends postgresql-client-19 >/dev/null \
 && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash dev
COPY --chown=dev:dev home/ /home/dev/
RUN chmod 600 /home/dev/.my.cnf /home/dev/.pgpass && echo ". ~/.lab_env" >> /home/dev/.profile
CMD ["sleep", "infinity"]
