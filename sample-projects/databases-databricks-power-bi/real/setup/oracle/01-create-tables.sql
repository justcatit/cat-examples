-- The product system: products, in Oracle.
-- Run it as the user that owns the schema, in SQL*Plus, SQLcl or SQL Developer.
-- Running the script again drops the table and creates it empty.
BEGIN
  EXECUTE IMMEDIATE 'DROP TABLE products';
EXCEPTION
  WHEN OTHERS THEN
    IF SQLCODE != -942 THEN RAISE; END IF;   -- ORA-00942: the table did not exist
END;
/

CREATE TABLE products (
    product_id integer       NOT NULL PRIMARY KEY,
    name       varchar2(100) NOT NULL,
    category   varchar2(50)  NOT NULL,
    unit_price number(10,2)  NOT NULL
);
