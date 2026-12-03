-- Databricks SQL. Silver: bronze, cleaned. One row per key (the latest load wins), text trimmed,
-- e-mail addresses and statuses in lower case. It does not correct what is wrong in the source
-- systems themselves: an order of an unknown customer stays, so that a test can find it.
CREATE SCHEMA IF NOT EXISTS cat_examples.silver;

CREATE OR REPLACE TABLE cat_examples.silver.customers AS
SELECT customer_id, trim(name) AS name, lower(trim(email)) AS email, trim(country) AS country, created_on
FROM cat_examples.bronze.customers
QUALIFY row_number() OVER (PARTITION BY customer_id ORDER BY _ingested_at DESC) = 1;

CREATE OR REPLACE TABLE cat_examples.silver.products AS
SELECT product_id, trim(name) AS name, trim(category) AS category, unit_price
FROM cat_examples.bronze.products
QUALIFY row_number() OVER (PARTITION BY product_id ORDER BY _ingested_at DESC) = 1;

CREATE OR REPLACE TABLE cat_examples.silver.orders AS
SELECT order_id, customer_id, order_date, lower(trim(status)) AS status, total
FROM cat_examples.bronze.orders
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY _ingested_at DESC) = 1;

CREATE OR REPLACE TABLE cat_examples.silver.order_lines AS
SELECT order_id, line_number, product_id, quantity, unit_price
FROM cat_examples.bronze.order_lines
QUALIFY row_number() OVER (PARTITION BY order_id, line_number ORDER BY _ingested_at DESC) = 1;

CREATE OR REPLACE TABLE cat_examples.silver.payments AS
SELECT payment_id, order_id, paid_on, amount, trim(method) AS method
FROM cat_examples.bronze.payments
QUALIFY row_number() OVER (PARTITION BY payment_id ORDER BY _ingested_at DESC) = 1;
