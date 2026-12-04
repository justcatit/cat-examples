# The Power BI project of the shop

A Power BI project for the [warehouse](../warehouse/) of the web shop: a semantic model and a
report with one page, for the DAX examples of this repository to be written against. Open
[`Shop.pbip`](Shop.pbip) in Power BI Desktop, or publish the model to a workspace and test it
with CAT ([Test a semantic model in a workspace](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/test-a-semantic-model-in-a-workspace/)).
The sample project [files, SQL Server, Power BI](../../sample-projects/files-sql-server-power-bi/)
tests it against the warehouse.

| Path | What it is |
|---|---|
| `Shop.pbip` | The project file Power BI Desktop opens |
| `Shop.SemanticModel/` | The model, as text files in the TMDL format |
| `Shop.Report/` | One report page: revenue, orders, average order value, revenue by month |
| `dim_product.csv` | The product dimension, which the warehouse files do not have. Written by `make_dim_product.py` from [`shop/products.csv`](../shop/products.csv); standard library only |

## How it reads the data

The files the model reads are on `main` of the public repository only once this change is
merged. Until then a refresh from the default address fails for the files of `warehouse/` and
for `dim_product.csv`; point the two parameters below at a copy that has them.

Each table of the model reads one CSV file from the web, from the public repository: the
three files of [`warehouse/`](../warehouse/) and `dim_product.csv` of this folder. Nothing
needs a path to be set. The address is in two parameters of the model:

| Parameter | Default |
|---|---|
| `DataUrl` | `https://raw.githubusercontent.com/` |
| `DataPath` | `justcatit/cat-examples/main/data/` |

To read the files from a clone of your own, or from a web server, change the two. They are
two and not one because a published model stores its credential on the address a web source is
written with, and tests it: `raw.githubusercontent.com` answers a folder address with `404`,
so a credential cannot be stored on one. The data source of the model is the host alone, and
the folder travels as a relative path. If Power BI asks how to connect to the web source, the
answer is Anonymous.

## The model

| Table | Source file | Rows | Notes |
|---|---|---|---|
| `Orders` | `warehouse/fact_orders.csv` | 199 | One row per order id, without `loaded_at`: order 1064, which the warehouse holds twice with two load times, is kept once |
| `Order lines` | `warehouse/fact_order_lines.csv` | 492 | |
| `Customer` | `warehouse/dim_customer.csv` | 50 | No e-mail address: personal data is not needed in a report |
| `Product` | `dim_product.csv` | 20 | |
| `Date` | calculated | 365 | Every day of the year of the first order to the year of the last; `Month` is text such as `2026-04` |

Relationships, all many to one and in the direction of the filter: `Orders[Order date]` to
`Date[Date]`, `Orders[Customer key]` to `Customer[Customer key]`, `Order lines[Order id]` to
`Orders[Order id]`, `Order lines[Product id]` to `Product[Product id]`. Order 1018 has the
customer key `-1`, which no customer has; it shows in a report by country as a blank country.

The measures:

| Measure | What it is |
|---|---|
| `Revenue` | The sum of `Orders[Total]` of the orders that are not `cancelled` |
| `Orders count` | The number of orders, of every status |
| `Average order value` | `Revenue` divided by the number of orders that are not cancelled |
| `Revenue last 30 days` | `Revenue` of the 30 days that end with the newest order, not with today, so that the answer does not change with the day it is asked |
| `Items sold` | The sum of `Order lines[Quantity]` |

The DAX the sample projects use against it, and what it returns on the files of this repository:

```dax
EVALUATE ROW("orders", COUNTROWS(Orders))
-- 199

EVALUATE
SUMMARIZECOLUMNS('Date'[Month], "Revenue", [Revenue])
ORDER BY 'Date'[Month]
-- 2026-01 3011.9   2026-02 2408.3   2026-03 2659.9   2026-04 2725.804   2026-05 3139.6   2026-06 3076.6

EVALUATE ROW("revenue", [Revenue last 30 days])
-- 3419.9

EVALUATE
SUMMARIZECOLUMNS('Date'[Month], "Items", [Items sold])
ORDER BY 'Date'[Month]
-- 2026-01 172   2026-02 157   2026-03 142   2026-04 165   2026-05 185   2026-06 157

EVALUATE
SUMMARIZECOLUMNS(Product[Category], "Items", [Items sold])
ORDER BY Product[Category]
-- Accessories 187   Coffee 125   Equipment 243   Gifts 40   Tableware 195   Tea 188
```

June is 147.6 lower than the warehouse's own sum, which is order 1064 counted twice there and
once here.

## What was checked

A copy of the project was published as a semantic model and a report to a test workspace of
Power BI. The service accepted both definitions, a refresh completed, and every statement above
was run against the model and returned the values shown. Two things differ from the project as
it stands here, because the files were not yet on `main` of the repository when this was
checked: the tables of the copy held the content of the files inside the model, and a table of
the copy read `shop/customers.csv` from `main` over the web, the same way the tables of this
project do, to check that a refresh from the web source works. How the report looks when
rendered was not checked.
