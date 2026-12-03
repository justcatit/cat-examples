-- A database of its own for the shop, so that nothing else on the server is touched.
-- Run the three scripts of this folder in order, against any SQL Server: 00, 01, 02.
IF DB_ID('cat_examples_shop') IS NULL
    CREATE DATABASE cat_examples_shop;
GO
