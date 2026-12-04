# P202 lab: one PostgreSQL server and your laptop.
#   db      the official PostgreSQL 19 image (pinned, as P217), default settings; lab/pg-init.sh makes the shop database
#   laptop  stock Ubuntu 24.04: psql 19 from the PostgreSQL project's own apt repository, Python 3.12 with Ubuntu's
#           psycopg2, and your app in ~/app; user dev
FROM postgres:19@sha256:4ea94de574c17f0372722806c949757050fbb1cd7648410fe45d6bba275cc00e AS db
COPY pg-init.sh /docker-entrypoint-initdb.d/init.sh

FROM ubuntu:24.04 AS laptop
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      postgresql-common ca-certificates python3 python3-psycopg2 procps less >/dev/null \
 && /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y >/dev/null 2>&1 \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends postgresql-client-19 >/dev/null \
 && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash dev
COPY --chown=dev:dev home/ /home/dev/
# .env is written here (the repo never stores .env files): the address your app was given, ending in /postgres
RUN chmod 600 /home/dev/.pgpass \
 && echo "DATABASE_URL=postgresql://app@db:5432/postgres" > /home/dev/app/.env && chown dev:dev /home/dev/app/.env
CMD ["sleep", "infinity"]
