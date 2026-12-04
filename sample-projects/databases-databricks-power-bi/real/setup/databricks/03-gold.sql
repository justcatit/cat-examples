-- Databricks SQL. Gold: the shop as a star schema, the tables the Power BI model reads.
-- Every table has loaded_at, the time of the load that wrote the row.
CREATE SCHEMA IF NOT EXISTS cat_examples.gold;

CREATE OR REPLACE TABLE cat_examples.gold.dim_customer AS
SELECT row_number() OVER (ORDER BY customer_id) AS customer_key,
       customer_id, name AS customer_name, email, country, created_on,
       current_timestamp() AS loaded_at
FROM cat_examples.silver.customers;

CREATE OR REPLACE TABLE cat_examples.gold.dim_product AS
SELECT row_number() OVER (ORDER BY product_id) AS product_key,
       product_id, name AS product_name, category, unit_price,
       current_timestamp() AS loaded_at
FROM cat_examples.silver.products;

-- An order of a customer the customer system does not know gets the key -1, as warehouses do
-- for an unknown member.
CREATE OR REPLACE TABLE cat_examples.gold.fact_orders AS
SELECT o.order_id, coalesce(c.customer_key, -1) AS customer_key, o.order_date,
       o.status AS order_status, o.total AS order_total,
       current_timestamp() AS loaded_at
FROM cat_examples.silver.orders AS o
LEFT JOIN cat_examples.gold.dim_customer AS c ON c.customer_id = o.customer_id;

CREATE OR REPLACE TABLE cat_examples.gold.fact_order_lines AS
SELECT order_id, line_number, product_id, quantity, unit_price,
       current_timestamp() AS loaded_at
FROM cat_examples.silver.order_lines;
