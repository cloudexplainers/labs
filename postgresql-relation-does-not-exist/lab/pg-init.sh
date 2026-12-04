#!/bin/bash
# P202: your app's database (runs once, as the postgres superuser, when the server first starts).
#   app       your app's login; owns the shop database and everything in it
#   reporter  a second login for reports, with its own search_path and no rights on the billing schema yet
# Tables: public.orders (lowercase), billing.invoices (in a second schema). "Customers" and refunds are made later by
# the demo driver, so the video can show where each comes from.
set -e
psql -v ON_ERROR_STOP=1 -q <<SQL
CREATE ROLE app LOGIN PASSWORD '$APP_PASSWORD';
CREATE ROLE reporter LOGIN PASSWORD '$REPORTER_PASSWORD';
CREATE DATABASE shop OWNER app;
SQL
psql -v ON_ERROR_STOP=1 -q -U app -d shop <<'SQL'
CREATE TABLE orders (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  item TEXT NOT NULL,
  total NUMERIC(8,2) NOT NULL
);
INSERT INTO orders (item, total) VALUES
  ('coffee beans', 18.50), ('mug', 12.00), ('grinder', 89.00), ('filters', 6.25);
CREATE SCHEMA billing;
CREATE TABLE billing.invoices (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id INT NOT NULL,
  amount NUMERIC(8,2) NOT NULL
);
INSERT INTO billing.invoices (order_id, amount) VALUES (1, 18.50), (2, 12.00), (3, 89.00);
SQL
psql -v ON_ERROR_STOP=1 -q <<'SQL'
ALTER ROLE reporter SET search_path = billing, public;
SQL
