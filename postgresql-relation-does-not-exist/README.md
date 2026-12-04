# How to Fix PostgreSQL 'Relation Does Not Exist' Errors

Video: https://youtu.be/sD9RfjPM3nw  
Written version: https://cloudexplainers.com/how-to-fix-postgresql-relation-does-not-exist-errors/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/home/app/app.py`](lab/home/app/app.py)
- [`lab/pg-init.sh`](lab/pg-init.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The error, before and after

```sh
# dev@laptop:~/app$
python3 app.py
```

### The wrong database

```sh
# dev@laptop:~/app$
cat .env
# dev@laptop:~$
psql postgresql://app@db:5432/postgres
postgres=> SELECT * FROM orders;
postgres=> SELECT current_database();
postgres=> SELECT schemaname, tablename FROM pg_tables WHERE tablename ILIKE 'orders';
postgres=> SELECT datname FROM pg_database WHERE NOT datistemplate;
postgres=> \c shop
shop=> SELECT * FROM orders;
# dev@laptop:~/app$
cat .env
python3 app.py
```

### Capital letters

```sh
shop=> \dt
shop=> SELECT * FROM Customers;
shop=> SELECT schemaname, tablename FROM pg_tables WHERE tablename ILIKE 'customers';
shop=> SELECT * FROM "Customers";
shop=> ALTER TABLE "Customers" RENAME TO customers;
shop=> SELECT * FROM Customers;
```

### Another schema

```sh
shop=> SELECT * FROM invoices;
shop=> SHOW search_path;
shop=> \dn
shop=> SELECT schemaname, tablename FROM pg_tables WHERE tablename ILIKE 'invoices';
shop=> SELECT * FROM billing.invoices;
shop=> ALTER ROLE app SET search_path = public, billing;
shop=> SHOW search_path;
shop=> \c shop
shop=> SHOW search_path;
shop=> SELECT * FROM invoices;
```

### A schema you can't use

```sh
shop=> SHOW search_path;
shop=> SELECT * FROM invoices;
shop=> SELECT * FROM billing.invoices;
shop=> SELECT has_schema_privilege('billing', 'USAGE');
shop=> GRANT USAGE ON SCHEMA billing TO reporter;
shop=> SELECT * FROM invoices;
shop=> GRANT SELECT ON ALL TABLES IN SCHEMA billing TO reporter;
shop=> SELECT * FROM invoices;
```

### Not committed yet

```sh
shop=> BEGIN;
shop=*> CREATE TABLE refunds (order_id INT, amount NUMERIC(8,2));
shop=*> INSERT INTO refunds VALUES (2, 12.00);
shop=*> SELECT * FROM refunds;
shop=> SELECT * FROM refunds;
shop=> SELECT schemaname, tablename FROM pg_tables WHERE tablename ILIKE 'refunds';
shop=*> COMMIT;
shop=> SELECT * FROM refunds;
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
