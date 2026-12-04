-- The orders system: orders, their lines and their payments, in PostgreSQL.
-- Running the script again drops the tables and creates them empty.
DROP TABLE IF EXISTS public.payments;
DROP TABLE IF EXISTS public.order_lines;
DROP TABLE IF EXISTS public.orders;

CREATE TABLE public.orders (
    order_id    integer       PRIMARY KEY,
    customer_id integer       NOT NULL,   -- a customer of the customer system; no foreign key, it is another system
    order_date  date          NOT NULL,
    status      text          NOT NULL,
    total       numeric(10,2) NOT NULL
);

CREATE TABLE public.order_lines (
    order_id    integer       NOT NULL,
    line_number integer       NOT NULL,
    product_id  integer       NOT NULL,   -- a product of the product system
    quantity    integer       NOT NULL,
    unit_price  numeric(10,2) NOT NULL,
    PRIMARY KEY (order_id, line_number)
);

CREATE TABLE public.payments (
    payment_id integer       PRIMARY KEY,
    order_id   integer       NOT NULL,
    paid_on    date          NOT NULL,
    amount     numeric(10,2) NOT NULL,
    method     text          NOT NULL
);
