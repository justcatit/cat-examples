-- Databricks SQL. The tables of the new platform that the migration fills, wave by wave:
-- cat_examples.migrated. The migration itself (a Lakeflow job, a copy activity, a notebook) is
-- the data team's own; this script only says what it has to fill. Not run by the authors of this
-- sample: it is written from the Databricks SQL documentation.
CREATE CATALOG IF NOT EXISTS cat_examples;
CREATE SCHEMA IF NOT EXISTS cat_examples.migrated;

-- Wave 1
CREATE TABLE IF NOT EXISTS cat_examples.migrated.dim_country (country_code STRING, country_name STRING);
CREATE TABLE IF NOT EXISTS cat_examples.migrated.dim_date (
  date_key INT, full_date DATE, year INT, month INT, day_of_week INT);
CREATE TABLE IF NOT EXISTS cat_examples.migrated.dim_product (
  product_key INT, product_id INT, product_name STRING, category STRING, unit_price DECIMAL(10,2));

-- Wave 2
CREATE TABLE IF NOT EXISTS cat_examples.migrated.dim_customer (
  customer_key INT, customer_id INT, customer_name STRING, email STRING, country_code STRING, created_on DATE);

-- Wave 3
CREATE TABLE IF NOT EXISTS cat_examples.migrated.fact_orders (
  order_id INT, customer_key INT, order_date DATE, order_status STRING, order_total DECIMAL(10,2));
CREATE TABLE IF NOT EXISTS cat_examples.migrated.fact_order_lines (
  order_id INT, line_number INT, product_key INT, quantity INT, unit_price DECIMAL(10,2));
CREATE TABLE IF NOT EXISTS cat_examples.migrated.fact_payments (
  payment_id INT, order_id INT, paid_on DATE, amount DECIMAL(10,2), method STRING);

-- Wave 4, agg_daily_revenue, is not created here: wave 4 creates it. Until then its tests fail
-- or end in Error, as the README of the sample says.
