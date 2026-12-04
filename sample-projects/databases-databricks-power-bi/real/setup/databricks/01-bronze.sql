-- Databricks SQL. Bronze: what the loads copied from the three source systems, as it arrived.
--
-- Assumes the loads land each system's tables as CSV files in a Unity Catalog volume,
-- /Volumes/cat_examples/landing/exports/<table>/ (a Lakeflow job, Lakehouse Federation, an
-- export job of the source system: how they get there is your platform's business). This script
-- appends what is in the volume, with the time of the load.
--
-- Run each statement in a SQL warehouse, in this order, then 02-silver.sql and 03-gold.sql.
CREATE CATALOG IF NOT EXISTS cat_examples;
CREATE SCHEMA IF NOT EXISTS cat_examples.landing;
CREATE VOLUME IF NOT EXISTS cat_examples.landing.exports;
CREATE SCHEMA IF NOT EXISTS cat_examples.bronze;

CREATE TABLE IF NOT EXISTS cat_examples.bronze.customers (
  customer_id INT, name STRING, email STRING, country STRING, created_on DATE, _ingested_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS cat_examples.bronze.products (
  product_id INT, name STRING, category STRING, unit_price DECIMAL(10,2), _ingested_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS cat_examples.bronze.orders (
  order_id INT, customer_id INT, order_date DATE, status STRING, total DECIMAL(10,2), _ingested_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS cat_examples.bronze.order_lines (
  order_id INT, line_number INT, product_id INT, quantity INT, unit_price DECIMAL(10,2), _ingested_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS cat_examples.bronze.payments (
  payment_id INT, order_id INT, paid_on DATE, amount DECIMAL(10,2), method STRING, _ingested_at TIMESTAMP);

-- One COPY INTO per table. COPY INTO remembers the files it has loaded, so a rerun does not
-- load them again; a file that is replaced under the same name is the case it cannot see.
COPY INTO cat_examples.bronze.customers
  FROM (SELECT customer_id::INT, name, email, country, created_on::DATE, current_timestamp() AS _ingested_at
        FROM '/Volumes/cat_examples/landing/exports/customers/')
  FILEFORMAT = CSV FORMAT_OPTIONS ('header' = 'true');
COPY INTO cat_examples.bronze.products
  FROM (SELECT product_id::INT, name, category, unit_price::DECIMAL(10,2), current_timestamp() AS _ingested_at
        FROM '/Volumes/cat_examples/landing/exports/products/')
  FILEFORMAT = CSV FORMAT_OPTIONS ('header' = 'true');
COPY INTO cat_examples.bronze.orders
  FROM (SELECT order_id::INT, customer_id::INT, order_date::DATE, status, total::DECIMAL(10,2), current_timestamp() AS _ingested_at
        FROM '/Volumes/cat_examples/landing/exports/orders/')
  FILEFORMAT = CSV FORMAT_OPTIONS ('header' = 'true');
COPY INTO cat_examples.bronze.order_lines
  FROM (SELECT order_id::INT, line_number::INT, product_id::INT, quantity::INT, unit_price::DECIMAL(10,2), current_timestamp() AS _ingested_at
        FROM '/Volumes/cat_examples/landing/exports/order_lines/')
  FILEFORMAT = CSV FORMAT_OPTIONS ('header' = 'true');
COPY INTO cat_examples.bronze.payments
  FROM (SELECT payment_id::INT, order_id::INT, paid_on::DATE, amount::DECIMAL(10,2), method, current_timestamp() AS _ingested_at
        FROM '/Volumes/cat_examples/landing/exports/payments/')
  FILEFORMAT = CSV FORMAT_OPTIONS ('header' = 'true');
