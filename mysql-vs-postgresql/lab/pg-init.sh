#!/bin/bash
# P217: the shop database in PostgreSQL (runs once, as the postgres superuser, when the container first starts).
set -e
psql -v ON_ERROR_STOP=1 -q <<SQL
CREATE ROLE app LOGIN PASSWORD '$APP_PASSWORD';
CREATE DATABASE shop OWNER app;
SQL
psql -v ON_ERROR_STOP=1 -q -U app -d shop <<'SQL'
CREATE TABLE users (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email VARCHAR(100) NOT NULL UNIQUE
);
CREATE TABLE orders (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email VARCHAR(100) NOT NULL,
  total NUMERIC(8,2) NOT NULL
);
INSERT INTO orders (email, total) VALUES
  ('a@example.com', 42.50), ('b@example.com', 18.00), ('c@example.com', 0.00), ('d@example.com', 99.95);
CREATE TABLE products (
  id INT PRIMARY KEY,
  name VARCHAR(40) NOT NULL,
  price NUMERIC(8,2) NOT NULL
);
INSERT INTO products SELECT i, 'product ' || i, 5 + (i % 50) FROM generate_series(1, 10000) AS i;
CREATE TABLE visits (id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, page VARCHAR(40) NOT NULL);
SQL
