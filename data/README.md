# The data the examples share

A small web shop that sells coffee and tea, as five CSV files in [`shop/`](shop/). Everything
in them is invented.

| File | Rows | What it holds |
|---|---|---|
| `customers.csv` | 50 | `customer_id`, `name`, `email`, `country`, `created_on` |
| `products.csv` | 20 | `product_id`, `name`, `category`, `unit_price` |
| `orders.csv` | 200 | `order_id`, `customer_id`, `order_date`, `status`, `total` |
| `order_lines.csv` | 498 | `order_id`, `line_number`, `product_id`, `quantity`, `unit_price` |
| `payments.csv` | 166 | `payment_id`, `order_id`, `paid_on`, `amount`, `method` |

An order has one to four lines. Its `status` is one of `new`, `paid`, `shipped`, `delivered`
and `cancelled`. Orders that are paid, shipped or delivered have a payment.

## The flaws

Six things are wrong in the data, on purpose. The examples find them.

| What is wrong | Where |
|---|---|
| An order of a customer who does not exist | `orders.csv`, order 1018, customer 999 |
| Two customers with the same e-mail address | `customers.csv`, customers 12 and 31 |
| A customer with no e-mail address | `customers.csv`, customer 42 |
| A negative quantity | `order_lines.csv`, order 1024 |
| A status that is not on the list (`shiped`) | `orders.csv`, order 1089 |
| A total that is not the sum of its lines | `orders.csv`, order 1141 (the negative quantity above does the same to order 1024) |

## Where the files come from

[`generate.py`](generate.py) wrote them, with a fixed seed and fixed dates, so running it
again writes the same files. You do not need to run it; it is here so that every row can be
traced.
