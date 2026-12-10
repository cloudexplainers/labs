-- Real schema for P221 "Every SQL Command You Actually Need"
-- PostgreSQL 17.12 (MySQL: AUTO_INCREMENT; SQLite: INTEGER PK)

CREATE TABLE customers (
  id    SERIAL PRIMARY KEY,
  name  TEXT NOT NULL,
  plan  TEXT NOT NULL DEFAULT 'free'
);

CREATE TABLE invoices (
  id          SERIAL PRIMARY KEY,
  customer_id INT NOT NULL REFERENCES customers(id),
  amount_usd  NUMERIC(8,2) NOT NULL CHECK (amount_usd > 0),
  paid_at     DATE
);
