# The data the examples share

A small web shop that sells coffee and tea, and the files around it: the warehouse it is
loaded into, the design of that warehouse, a delivery from a partner, the records the
shop keeps about personal data, and a Power BI project that reports on the warehouse. Everything in them is invented. E-mail addresses use
`example.com`.

| Folder | What it holds | Used by |
|---|---|---|
| [`shop/`](shop/) | The shop itself, five CSV files | most examples |
| [`warehouse/`](warehouse/) | The shop as loaded into a warehouse, three CSV files | [smoke tests](../testing-patterns/smoke-tests/), [compare data across systems](../testing-patterns/compare-data-across-systems/), [incremental loads](../testing-patterns/incremental-loads/), [schemas and metadata](../testing-patterns/schemas-and-metadata/), [compliance rules](../testing-patterns/compliance-rules/), [expectations](../concepts/expectations/), [several technologies](../starting-projects/several-technologies/), the sample projects [files, SQL Server, Power BI](../sample-projects/files-sql-server-power-bi/), [databases, Databricks, Power BI](../sample-projects/databases-databricks-power-bi/) and [migration](../sample-projects/migration/) |
| [`reference/`](reference/) | The design of the warehouse, a workbook | [schemas and metadata](../testing-patterns/schemas-and-metadata/), the starting projects [Excel](../starting-projects/excel/) and [several technologies](../starting-projects/several-technologies/), the sample project [files, SQL Server, Power BI](../sample-projects/files-sql-server-power-bi/) |
| [`delivery/`](delivery/) | A partner's delivery of one day, a CSV file and a workbook | [files before the load](../testing-patterns/files-before-the-load/), the sample project [files, SQL Server, Power BI](../sample-projects/files-sql-server-power-bi/) |
| [`compliance/`](compliance/) | Erasure requests, an export for an analytics agency, retention periods | [compliance rules](../testing-patterns/compliance-rules/) |
| [`power-bi/`](power-bi/) | A Power BI project on the warehouse: a semantic model and a report with one page | the sample projects [files, SQL Server, Power BI](../sample-projects/files-sql-server-power-bi/) and [databases, Databricks, Power BI](../sample-projects/databases-databricks-power-bi/), the starting project [Power BI Desktop](../starting-projects/power-bi-desktop/) |

## `shop/`

| File | Rows | What it holds |
|---|---|---|
| `customers.csv` | 50 | `customer_id`, `name`, `email`, `country`, `created_on` |
| `products.csv` | 20 | `product_id`, `name`, `category`, `unit_price` |
| `orders.csv` | 200 | `order_id`, `customer_id`, `order_date`, `status`, `total` |
| `order_lines.csv` | 498 | `order_id`, `line_number`, `product_id`, `quantity`, `unit_price` |
| `payments.csv` | 166 | `payment_id`, `order_id`, `paid_on`, `amount`, `method` |

An order has one to four lines. Its `status` is one of `new`, `paid`, `shipped`, `delivered`
and `cancelled`. Orders that are paid, shipped or delivered have a payment. The orders are
dated from 6 January to 26 June 2026.

## `warehouse/`

The shop as a warehouse holds it. The warehouse went live on 5 January 2026 with every
customer of that day; since then it loads each night, at two o'clock, the orders of the day
before.

| File | Rows | What it holds |
|---|---|---|
| `dim_customer.csv` | 50 | `customer_key`, `customer_id`, `customer_name`, `email`, `country`, `created_on`, `loaded_at` |
| `fact_orders.csv` | 200 | `order_id`, `customer_key`, `order_date`, `order_status`, `order_total`, `loaded_at` |
| `fact_order_lines.csv` | 492 | `order_id`, `line_number`, `product_id`, `quantity`, `unit_price` |

`customer_key` is the warehouse's own number for a customer; `customer_id` is the shop's.
Order 1018, whose customer does not exist in the shop, has the key `-1`, as warehouses do
for an unknown customer. The flaws of the shop are carried over as they are: the warehouse
copies the shop, it does not correct it.

## `reference/`

`design.xlsx`, what the design says the warehouse holds. Sheet `Tables`: `Table name`,
`Description`, one row per table. Sheet `Columns`: `Table name`, `Column name`, `Data type`,
one row per column. The data types are families (`integer`, `decimal`, `text`, `date`,
`timestamp`), not the spelling of any one database.

## `delivery/`

The orders a marketplace sold for the shop on 1 July 2026, and the control workbook the
marketplace sends with them.

| File | What it holds |
|---|---|
| `orders_2026-07-01.csv` | 25 rows: `order_ref`, `order_date`, `product_id`, `quantity`, `amount` |
| `control.xlsx` | Sheet `Control`, one row: `File`, `Rows`, `Total amount`, as the marketplace declares them |

## `compliance/`

| File | Rows | What it holds |
|---|---|---|
| `erasure_requests.csv` | 5 | `request_id`, `customer_id`, `requested_on`, `completed_on`: customers who asked to be erased |
| `analytics_export.csv` | 50 | `customer_id`, `email`, `country`, `orders`: the customers as sent to an analytics agency, the e-mail address masked to its first letter and domain (`a***@example.com`) |
| `retention.csv` | 3 | `data_source`, `table_name`, `date_column`, `keep_years`: how long the shop keeps a table |

Four of the five requests were carried out properly: their customers, 51 to 54, are in no
file any more. The fifth is customer 23, see the flaws below.

## `power-bi/`

`Shop.pbip`, a Power BI project with a semantic model of the warehouse and a report with one
page. Its tables read the files of `warehouse/` from this repository over the web. The
tables, the measures and what they return are in its [README](power-bi/).

## The flaws

Some things are wrong in the data, on purpose. The examples find them.

| What is wrong | Where | Found by |
|---|---|---|
| An order of a customer who does not exist | `shop/orders.csv`, order 1018, customer 999 | find problems |
| Two customers with the same e-mail address | `shop/customers.csv`, customers 12 and 31 | find problems |
| A customer with no e-mail address | `shop/customers.csv`, customer 42 | find problems |
| A negative quantity | `shop/order_lines.csv`, order 1024 | find problems |
| A status that is not on the list (`shiped`) | `shop/orders.csv`, order 1089 | find problems, smoke tests |
| A total that is not the sum of its lines | `shop/orders.csv`, order 1141 (the negative quantity above does the same to order 1024) | find problems |
| Two orders never loaded | `warehouse/fact_orders.csv` and `fact_order_lines.csv`, orders 1050 (26 March) and 1179 (26 June) | compare data across systems, incremental loads |
| An order loaded twice | `warehouse/fact_orders.csv`, order 1064, at 2:00 and again at 4:30 on 18 June | compare data across systems, incremental loads |
| An order the shop deleted after it was loaded | `warehouse/fact_orders.csv` and `fact_order_lines.csv`, order 1201 | compare data across systems, incremental loads |
| A status change the load missed | `warehouse/fact_orders.csv`, order 1180: `shipped`, in the shop `delivered` | compare data across systems, incremental loads |
| A total 30 cents off | `warehouse/fact_orders.csv`, order 1077: 112.20, in the shop 111.90 | compare data across systems |
| A total off by less than a cent | `warehouse/fact_orders.csv`, order 1133: 17.404, in the shop 17.40 | nothing, on purpose: the comparisons allow a cent |
| A change of country that never arrived | `warehouse/dim_customer.csv`, customer 7: `DE`, in the shop `PL` | compare data across systems |
| A table without its `loaded_at` column | `warehouse/fact_order_lines.csv` | schemas and metadata |
| Quantities written as decimal numbers | `warehouse/fact_order_lines.csv`, `2.0` where the design says integer | schemas and metadata |
| A column in the design that the warehouse does not have | `reference/design.xlsx`, `dim_customer.segment` | schemas and metadata |
| A date in another format | `delivery/orders_2026-07-01.csv`, order MP-70017: `01.07.2026` | files before the load |
| A declared sum that differs from the file | `delivery/control.xlsx`: 1142.7, the file adds up to 1130.2 | files before the load |
| An erased customer still present | customer 23, in `shop/customers.csv`, `warehouse/dim_customer.csv` and `compliance/analytics_export.csv`, although request 4 is marked as done | compliance rules |
| An e-mail address not masked | `compliance/analytics_export.csv`, customer 9 | compliance rules |
| An erasure request kept longer than three years | `compliance/erasure_requests.csv`, request 1, completed on 20 October 2022 | compliance rules |

## Where the files come from

[`generate.py`](generate.py) wrote them, with fixed seeds and fixed dates, so running it
again writes the same files. You do not need to run it; it is here so that every row can be
traced. It needs Python and, for the two workbooks, `openpyxl` (`pip install openpyxl`).
