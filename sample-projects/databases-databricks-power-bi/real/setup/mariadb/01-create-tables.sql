-- The customer system: customers, in MariaDB.
-- Running the script again drops the table and creates it empty.
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id integer      NOT NULL PRIMARY KEY,
    name        varchar(100) NOT NULL,
    email       varchar(200) NULL,        -- some customers have none
    country     char(2)      NOT NULL,
    created_on  date         NOT NULL
);
