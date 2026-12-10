# Every SQL Command You Actually Need

Video: https://youtu.be/kVsXuNWB8EI  
Written version: https://cloudexplainers.com/every-sql-command-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/schema.sql`](lab/schema.sql)

## Commands, in the order the video runs them

### Build & fill: CREATE TABLE, INSERT

```sh
billing=# INSERT INTO customers (name, plan) VALUES
  ('team-core', 'pro'),  ('team-ops', 'pro'),
  ('team-web',  'free'), ('team-data', 'pro'),
  ('team-ml',   'free');
billing=# INSERT INTO invoices (customer_id, amount_usd, paid_at)
VALUES (1, 120.00, '2026-12-01'), (1, 120.00, NULL),
       (2, 250.00, '2026-12-03'), (2,  80.00, '2026-12-05'),
       (3,  40.00, NULL),         (4, 310.00, '2026-12-04');
billing=# INSERT INTO invoices (customer_id, amount_usd) VALUES (99, 50.00);
```

### Read & filter: SELECT, WHERE, ORDER BY, LIMIT

```sh
billing=# SELECT id, name, plan FROM customers ORDER BY id;
billing=# SELECT id, customer_id, amount_usd FROM invoices WHERE amount_usd >= 120;
billing=# SELECT id, customer_id, amount_usd FROM invoices ORDER BY amount_usd DESC LIMIT 3;
billing=# SELECT id, amount_usd FROM invoices WHERE paid_at = NULL;
```

### Connect & group: JOIN, GROUP BY, HAVING

```sh
billing=# SELECT c.name, i.amount_usd
FROM customers c
INNER JOIN invoices i ON i.customer_id = c.id
ORDER BY i.id;
billing=# SELECT c.name, i.amount_usd
FROM customers c
LEFT JOIN invoices i ON i.customer_id = c.id
ORDER BY c.id, i.id;
billing=# SELECT c.name, COUNT(i.id) AS bills,
       COALESCE(SUM(i.amount_usd), 0) AS total
FROM customers c
LEFT JOIN invoices i ON i.customer_id = c.id
GROUP BY c.name ORDER BY total DESC;
billing=# SELECT c.name, SUM(i.amount_usd) FROM customers c
JOIN invoices i ON i.customer_id = c.id
WHERE SUM(i.amount_usd) >= 250 GROUP BY c.name;
billing=# SELECT c.name, SUM(i.amount_usd) AS total
FROM customers c
JOIN invoices i ON i.customer_id = c.id
GROUP BY c.name
HAVING SUM(i.amount_usd) >= 250 ORDER BY total DESC;
```

### Change safely: UPDATE, DELETE, BEGIN, ROLLBACK, COMMIT

```sh
billing=# BEGIN;
billing=*# UPDATE invoices SET paid_at = '2026-12-10';
billing=*# SELECT COUNT(*) AS unpaid FROM invoices WHERE paid_at IS NULL;
billing=*# ROLLBACK;
billing=# SELECT COUNT(*) AS unpaid FROM invoices WHERE paid_at IS NULL;
billing=# BEGIN;
billing=*# DELETE FROM invoices WHERE id = 2;
billing=*# COMMIT;
billing=# SELECT id, customer_id, amount_usd, paid_at FROM invoices ORDER BY id;
```

### Make it fast: EXPLAIN, CREATE INDEX

```sh
billing=# EXPLAIN (ANALYZE, COSTS OFF)
SELECT id, amount_usd FROM invoices
WHERE customer_id = 4 AND paid_at = '2026-12-04';
billing=# CREATE INDEX idx_inv_cust_paid ON invoices (customer_id, paid_at);
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
