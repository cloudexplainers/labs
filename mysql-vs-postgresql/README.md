# MySQL vs PostgreSQL: Which One Should You Use?

Video: https://youtu.be/XM_0UPwYeYc  
Written version: https://cloudexplainers.com/mysql-vs-postgresql-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/home/connections.py`](lab/home/connections.py)
- [`lab/home/speed.py`](lab/home/speed.py)
- [`lab/mysql-init.sql`](lab/mysql-init.sql)
- [`lab/pg-init.sh`](lab/pg-init.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Same SQL, two answers

```sh
mysql> INSERT INTO users (email) VALUES ('you@example.com');
mysql> INSERT INTO users (email) VALUES ('You@Example.com');
shop=> INSERT INTO users (email) VALUES ('you@example.com');
shop=> INSERT INTO users (email) VALUES ('You@Example.com');
shop=> SELECT * FROM users;
```

### Text: case and accents

```sh
mysql> SELECT 'You@Example.com' = 'you@example.com' AS same;
shop=> SELECT 'You@Example.com' = 'you@example.com' AS same;
mysql> SELECT 'café' = 'cafe' AS same;
shop=> SELECT 'café' = 'cafe' AS same;
shop=> CREATE UNIQUE INDEX users_email_lower ON users (lower(email));
shop=> DELETE FROM users WHERE email = 'You@Example.com';
shop=> CREATE UNIQUE INDEX users_email_lower ON users (lower(email));
shop=> INSERT INTO users (email) VALUES ('You@Example.com');
```

### Bad data and math

```sh
mysql> INSERT INTO orders (email, total) VALUES ('e@example.com', 'free');
shop=> INSERT INTO orders (email, total) VALUES ('e@example.com', 'free');
mysql> SELECT 7 / 2;
shop=> SELECT 7 / 2;
shop=> SELECT 7 / 2.0;
```

### A migration that fails halfway

```sh
mysql> START TRANSACTION;
mysql> ALTER TABLE orders ADD COLUMN coupon VARCHAR(20);
mysql> ALTER TABLE orders ADD CONSTRAINT total_positive CHECK (total > 0);
mysql> ROLLBACK;
mysql> SELECT column_name FROM information_schema.columns WHERE table_name = 'orders' ORDER BY ordinal_position;
shop=> BEGIN;
shop=> ALTER TABLE orders ADD COLUMN coupon VARCHAR(20);
shop=> ALTER TABLE orders ADD CONSTRAINT total_positive CHECK (total > 0);
shop=> ROLLBACK;
shop=> SELECT column_name FROM information_schema.columns WHERE table_name = 'orders' ORDER BY ordinal_position;
```

### Everyday SQL and extensions

```sh
shop=> INSERT INTO users (email) VALUES ('new@example.com') RETURNING id;
mysql> INSERT INTO users (email) VALUES ('new@example.com') RETURNING id;
mysql> INSERT INTO users (email) VALUES ('new@example.com');
mysql> SELECT LAST_INSERT_ID();
mysql> INSERT INTO products (id, name, price) VALUES (1, 'product 1', 9.99) ON DUPLICATE KEY UPDATE price = 9.99;
shop=> INSERT INTO products (id, name, price) VALUES (1, 'product 1', 9.99) ON CONFLICT (id) DO UPDATE SET price = 9.99;
shop=> INSERT INTO products (id, name, price) VALUES (1, 'product 1', 9.99) ON DUPLICATE KEY UPDATE price = 9.99;
shop=> SELECT count(*) FROM pg_available_extensions;
shop=> SELECT name FROM pg_available_extensions WHERE name IN ('citext', 'pg_trgm', 'hstore', 'postgis', 'vector') ORDER BY name;
```

### Connections: processes or threads

```sh
# dev@laptop:~$
python3 connections.py postgres 50 20
# root@postgres:~#
ps -e -o pid,cmd | grep '[p]ostgres: app' | head -4
ps -e -o pid,cmd | grep -c '[p]ostgres: app'
# dev@laptop:~$
python3 connections.py mysql 50 20
# root@mysql:~#
ps -o pid,nlwp,cmd -C mysqld
mysql> SELECT @@max_connections;
shop=> SHOW max_connections;
# dev@laptop:~$
python3 connections.py postgres 120
python3 connections.py mysql 120
```

### Speed

```sh
# dev@laptop:~$
python3 speed.py
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
