-- The landscape: a staging area that holds the shop's exports as they arrived, and the warehouse
-- loaded from it. Running the script again drops the tables and creates them empty.
USE cat_examples_shop;
GO

IF SCHEMA_ID('staging') IS NULL EXEC('CREATE SCHEMA staging');
GO
IF SCHEMA_ID('dwh') IS NULL EXEC('CREATE SCHEMA dwh');
GO

DROP TABLE IF EXISTS staging.customers, staging.products, staging.orders, staging.order_lines, staging.payments;
DROP TABLE IF EXISTS dwh.dim_customer, dwh.dim_product, dwh.fact_orders, dwh.fact_order_lines;
GO

-- Staging: one table per export file, the columns of the file, nothing added.
CREATE TABLE staging.customers (
    customer_id INT           NOT NULL,
    name        NVARCHAR(100) NOT NULL,
    email       NVARCHAR(200) NULL,
    country     NVARCHAR(2)   NOT NULL,
    created_on  DATE          NOT NULL
);
CREATE TABLE staging.products (
    product_id INT           NOT NULL,
    name       NVARCHAR(100) NOT NULL,
    category   NVARCHAR(50)  NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL
);
CREATE TABLE staging.orders (
    order_id    INT           NOT NULL,
    customer_id INT           NOT NULL,
    order_date  DATE          NOT NULL,
    status      NVARCHAR(20)  NOT NULL,
    total       DECIMAL(10,2) NOT NULL
);
CREATE TABLE staging.order_lines (
    order_id    INT           NOT NULL,
    line_number INT           NOT NULL,
    product_id  INT           NOT NULL,
    quantity    INT           NOT NULL,
    unit_price  DECIMAL(10,2) NOT NULL
);
CREATE TABLE staging.payments (
    payment_id INT           NOT NULL,
    order_id   INT           NOT NULL,
    paid_on    DATE          NOT NULL,
    amount     DECIMAL(10,2) NOT NULL,
    method     NVARCHAR(30)  NOT NULL
);

-- The warehouse as the nightly load left it. There are no primary keys on purpose: the load
-- that put an order in twice was not stopped by one, and the tests are there to notice.
-- Two columns differ from the design workbook, as they do in the shared warehouse files:
-- fact_order_lines.quantity is a decimal number, and fact_order_lines has no loaded_at.
CREATE TABLE dwh.dim_customer (
    customer_key  INT           NOT NULL,
    customer_id   INT           NOT NULL,
    customer_name NVARCHAR(100) NOT NULL,
    email         NVARCHAR(200) NULL,
    country       NVARCHAR(2)   NOT NULL,
    created_on    DATE          NOT NULL,
    loaded_at     DATETIME2(0)  NOT NULL
);
CREATE TABLE dwh.dim_product (
    product_key  INT           NOT NULL,
    product_id   INT           NOT NULL,
    product_name NVARCHAR(100) NOT NULL,
    category     NVARCHAR(50)  NOT NULL,
    unit_price   DECIMAL(10,2) NOT NULL,
    loaded_at    DATETIME2(0)  NOT NULL
);
CREATE TABLE dwh.fact_orders (
    order_id     INT           NOT NULL,
    customer_key INT           NOT NULL,
    order_date   DATE          NOT NULL,
    order_status NVARCHAR(20)  NOT NULL,
    order_total  DECIMAL(12,3) NOT NULL,
    loaded_at    DATETIME2(0)  NOT NULL
);
CREATE TABLE dwh.fact_order_lines (
    order_id    INT           NOT NULL,
    line_number INT           NOT NULL,
    product_id  INT           NOT NULL,
    quantity    DECIMAL(9,1)  NOT NULL,
    unit_price  DECIMAL(10,2) NOT NULL
);
GO
