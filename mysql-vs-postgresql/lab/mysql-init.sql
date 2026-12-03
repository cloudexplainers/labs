-- P217: the shop database in MySQL (runs once, as root, when the container first starts).
-- MYSQL_DATABASE=shop and MYSQL_USER=app are made by the image's entrypoint from demo.sh's environment.
USE shop;
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(100) NOT NULL UNIQUE
);
CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(100) NOT NULL,
  total DECIMAL(8,2) NOT NULL
);
INSERT INTO orders (email, total) VALUES
  ('a@example.com', 42.50), ('b@example.com', 18.00), ('c@example.com', 0.00), ('d@example.com', 99.95);
CREATE TABLE products (
  id INT PRIMARY KEY,
  name VARCHAR(40) NOT NULL,
  price DECIMAL(8,2) NOT NULL
);
SET SESSION cte_max_recursion_depth = 20000;
INSERT INTO products
  WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 10000)
  SELECT i, CONCAT('product ', i), 5 + (i % 50) FROM n;
CREATE TABLE visits (id INT AUTO_INCREMENT PRIMARY KEY, page VARCHAR(40) NOT NULL);
GRANT ALL ON shop.* TO 'app'@'%';
