-- The old warehouse of the shop, on SQL Server: the database cat_examples_migration, schema dbo.
-- Running the script again drops the database and creates it empty. Run it with sqlcmd,
-- SQL Server Management Studio or any other client, against a server you may create databases on.
USE master;
GO
IF DB_ID(N'cat_examples_migration') IS NOT NULL
BEGIN
    ALTER DATABASE cat_examples_migration SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE cat_examples_migration;
END
GO
CREATE DATABASE cat_examples_migration;
GO
USE cat_examples_migration;
GO

CREATE TABLE dbo.dim_country (
    country_code char(2)      NOT NULL PRIMARY KEY,
    country_name nvarchar(60) NOT NULL
);
CREATE TABLE dbo.dim_date (
    date_key    int  NOT NULL PRIMARY KEY,
    full_date   date NOT NULL,
    [year]      int  NOT NULL,
    [month]     int  NOT NULL,
    day_of_week int  NOT NULL
);
CREATE TABLE dbo.dim_product (
    product_key  int           NOT NULL PRIMARY KEY,
    product_id   int           NOT NULL,
    product_name nvarchar(100) NOT NULL,
    category     nvarchar(50)  NOT NULL,
    unit_price   decimal(10,2) NOT NULL
);
CREATE TABLE dbo.dim_customer (
    customer_key  int           NOT NULL PRIMARY KEY,
    customer_id   int           NOT NULL,
    customer_name nvarchar(100) NOT NULL,
    email         nvarchar(200) NULL,
    country_code  char(2)       NOT NULL,
    created_on    date          NOT NULL
);
CREATE TABLE dbo.fact_orders (
    order_id     int           NOT NULL PRIMARY KEY,
    customer_key int           NOT NULL,   -- -1 is the unknown customer
    order_date   date          NOT NULL,
    order_status nvarchar(20)  NOT NULL,
    order_total  decimal(10,2) NOT NULL
);
CREATE TABLE dbo.fact_order_lines (
    order_id    int           NOT NULL,
    line_number int           NOT NULL,
    product_key int           NOT NULL,
    quantity    int           NOT NULL,
    unit_price  decimal(10,2) NOT NULL,
    PRIMARY KEY (order_id, line_number)
);
CREATE TABLE dbo.fact_payments (
    payment_id int           NOT NULL PRIMARY KEY,
    order_id   int           NOT NULL,
    paid_on    date          NOT NULL,
    amount     decimal(10,2) NOT NULL,
    method     nvarchar(30)  NOT NULL
);
CREATE TABLE dbo.agg_daily_revenue (
    order_date date          NOT NULL PRIMARY KEY,
    orders     int           NOT NULL,
    revenue    decimal(12,2) NOT NULL
);
-- A table from an import of 2019 that nobody dropped and nobody put in the migration plan.
CREATE TABLE dbo.staging_import_2019 (
    import_id   int          NOT NULL PRIMARY KEY,
    file_name   nvarchar(100) NOT NULL,
    imported_on date         NOT NULL
);
GO
