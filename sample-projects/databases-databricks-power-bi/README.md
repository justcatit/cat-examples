# Sample project: three source systems, a Databricks lakehouse and a Power BI model

The web shop of [`data/`](../../data/) run the way a data team runs it: orders and payments in
PostgreSQL, customers in MariaDB, products in Oracle, a Databricks lakehouse that loads them
(bronze, silver, gold), and a Power BI model that reports on gold. The CAT project tests every
layer: are the sources ready, did the loads lose anything, do the rules hold, do the sums
survive the way to the report. It comes twice, as a pair: the project on its real stack, and a
twin that runs after a clone.

| | Runs after a clone | What it is |
|---|---|---|
| [`runnable/`](runnable/) | yes, 39 tests | The same tests in the same order, on files |
| [`real/`](real/) | after you set the environment variables below | The project on PostgreSQL, MariaDB, Oracle, Databricks and a Power BI model, with the scripts that build the landscape and the pipeline that runs it |

```
cd sample-projects/databases-databricks-power-bi/runnable
catcli run -p databases-databricks-power-bi.cat.yaml -l Error
```

```
😺 passed: 22     😿 failed: 17     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did not
pass prints its details: the rows that broke the rule; see
[run](https://docs.justcat.it/reference/cat-cli/run/). Seventeen tests fail on purpose, because
the data has things wrong in it that the tests exist to find; the table
[what the tests find](#what-the-tests-find) says which.

## The landscape

```mermaid
flowchart LR
  orders[("Orders system<br/>PostgreSQL")] --> bronze
  customers[("Customer system<br/>MariaDB")] --> bronze
  products[("Product system<br/>Oracle")] --> bronze
  subgraph Databricks
    bronze["bronze<br/>as loaded"] --> silver["silver<br/>cleaned"] --> gold["gold<br/>star schema"]
  end
  gold --> model["Power BI model"]
```

| Layer | What it holds | Tested for |
|---|---|---|
| Orders system | `orders`, `order_lines`, `payments` | ready |
| Customer system | `customers` | ready |
| Product system | `products` | ready |
| Bronze | the five tables as the loads copied them, with the column `_ingested_at` | the tables of the design, nothing lost or loaded twice |
| Silver | the same, cleaned: one row per key, text trimmed, e-mail and status in lower case | what the cleaning promises; the business rules |
| Gold | `dim_customer`, `dim_product`, `fact_orders`, `fact_order_lines` | the tables of the design, silver against gold |
| Power BI model | the measures `Revenue` and others, queried in DAX | against gold, and against the orders system |

## What the project tests

| Suite | Tests | What it asks |
|---|---|---|
| Sources are ready | 5 | Does every source system have rows? Cheap, and the first to run. |
| Structure | 11 | Does bronze have the tables of the design, gold the tables of the design, every bronze table the column `_ingested_at`, every gold table `loaded_at`? |
| Loads | 7 | Did the loads into bronze lose or double anything? Counts, then the last 14 days, then ids, then full rows. |
| Silver | 2 | Does silver hold every order once, and only what bronze has? |
| Rules | 7 | Does every customer have an e-mail address, is it unique, does every order have a customer, are quantities positive, is every status on the list, is the total the sum of the lines, does a paid order have a payment? |
| Reconciliation | 4 | Do the sums and rows survive from the orders system to silver, from silver to gold? |
| Power BI model | 3 | Does the model return revenue, the same as gold, the same as the orders system? |

Every test has tags: an owner (`owner-data-team`, `owner-finance`), a priority
(`priority-high`, `priority-medium`) and when it runs (`after-every-load`, `nightly`,
`weekly`). A tag is a label you filter by: `catcli run -i nightly` runs the tests that have the
tag, `-e nightly` all the others ([run](https://docs.justcat.it/reference/cat-cli/run/)).

## What the tests find

The data has the flaws listed in [`data/README.md`](../../data/README.md), and the twin adds two
things that went wrong in the loads, written by [`make_layers.py`](runnable/data/make_layers.py):
order 1185 was loaded twice into bronze, and payments 5008 and 5100 never arrived. The layers
are as the night of 28 to 29 June left them: at 1:30 bronze is rebuilt from a full export of
the source systems and silver cleaned from it; at 2:00 gold, the warehouse of `data/warehouse`
that has loaded nightly since 5 January, takes the orders of the day before. Totals are from a
run of the twin.

| Test (suite, then name) | Result | What it found |
|---|---|---|
| Loads: Bronze has as many rows as the orders system | Failed | Orders: 201 in bronze, 200 in the orders system. Payments: 164 and 166. The order lines agree. |
| Loads: Orders per day of the last 14 days match the orders system | Failed | 22 June: 3 orders in bronze, 2 in the orders system |
| Loads: Payments per day of the last 14 days match the orders system | Failed | 17 June: 1 payment in bronze, 2 in the orders system |
| Loads: Every payment of the orders system is in bronze | Failed | Payments 5008 and 5100 |
| Loads: Orders in bronze equal the orders system | Failed | Order 1185, found only in bronze: it is there twice |
| Rules: Every customer has an e-mail address | Failed | Customer 42 |
| Rules: An e-mail address belongs to one customer | Failed | Customers 12 and 31 |
| Rules: Every order belongs to a customer | Failed | Order 1018, of customer 999 |
| Rules: Quantities are positive | Failed | Order 1024, line 2 |
| Rules: Order statuses are on the list | Failed | Order 1089, `shiped` |
| Rules: The total of an order is the sum of its lines | Failed | Orders 1024 and 1141 |
| Rules: A paid, shipped or delivered order has a payment | Failed | Orders 1009 and 1118: their payments are the two that never reached bronze |
| Reconciliation: Every order of silver is in gold | Failed | Orders 1050 and 1179 |
| Reconciliation: Customers in gold equal silver | Failed | Customer 7: `DE` in gold, `PL` in silver |
| Reconciliation: Revenue per month in gold equals silver | Failed | January, March and June |
| Power BI model: Revenue per month in the model equals the orders system | Failed | The same three months: the flaws of gold reach the report |
| Structure: fact_order_lines in gold has the column loaded_at | Failed | The table has no `loaded_at` |

The other 22 pass. Two of them are the point of a layer that works: **Silver holds every order
once** passes because the cleaning dropped the second copy of order 1185 that bronze has, and
**Revenue per month in silver equals the orders system** passes for the same reason. One
failure causes another further down: the two payments lost in bronze are why two orders look
unpaid in the rules on silver.

**The model tests pass by construction in the twin.** There is no Power BI model in a clone, so
the twin runs a SQL query on gold where the real project runs DAX. *The model returns revenue*
and *Revenue per month in the model equals gold* run the same SQL on both sides and cannot fail
here; the third model test fails because gold itself differs from the orders system. Only the
real project tests a model.

## What to look at in the project file

[`runnable/databases-databricks-power-bi.cat.yaml`](runnable/databases-databricks-power-bi.cat.yaml)
and [`real/databases-databricks-power-bi.cat.yaml`](real/databases-databricks-power-bi.cat.yaml)
have the same tests with the same names in the same order: compare them with
`catcli show -p <file> --tests`, which lists the tests a project expands to without running
them.

- **`Provider` and `Technology`** are in every data source. The provider is how CAT connects:
  [`Postgres@1`](https://docs.justcat.it/reference/data-sources/providers/postgres-1/),
  [`MySql@1`](https://docs.justcat.it/reference/data-sources/providers/mysql-1/) (MariaDB too),
  [`Oracle@1`](https://docs.justcat.it/reference/data-sources/providers/oracle-1/),
  [`Databricks@1`](https://docs.justcat.it/reference/data-sources/providers/databricks-1/) and
  [`Dax@2`](https://docs.justcat.it/reference/data-sources/providers/dax-2/) in the real
  project, [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/) in the
  twin, which loads CSV files into an in-memory DuckDB database. The number after `@` is the
  provider's version ([why](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).
- **One query on each system, one comparison.** A test with a `First data source` and a
  `Second data source` runs one query on each and compares what comes back,
  [`sets match`](https://docs.justcat.it/reference/tests/expectations/sets-match/): a
  PostgreSQL table against a Databricks table, a DAX query against a SQL query. The columns are
  compared by position. `Key` names the column that identifies a row, so that a row that
  differs shows as a pair with the values that differ marked `!`; `Sort data: true` lets CAT
  sort both sets instead of the query ([Order and key](https://docs.justcat.it/reference/tests/order-and-key/)).
  `Tolerance: 0.01` lets two numbers that differ by up to a cent count as equal
  ([Tolerance](https://docs.justcat.it/reference/tests/tolerance/)). `Maximum errors logged`
  is how many differences CAT collects before it stops. The ladder of counts, days, ids and
  rows is explained in [compare data across systems](../../testing-patterns/compare-data-across-systems/);
  the windows of the last days in [incremental loads](../../testing-patterns/incremental-loads/).
- **The rules ask for nothing.** A query that returns the rows that break a rule, and the
  expectation [`set is empty`](https://docs.justcat.it/reference/tests/expectations/set-is-empty/);
  [`set is not empty`](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)
  is the smoke test. [`first contains second`](https://docs.justcat.it/reference/tests/expectations/contains/)
  says every row of the second set must be in the first: the first may hold more. See
  [find problems](../../testing-patterns/find-problems/) and [smoke tests](../../testing-patterns/smoke-tests/).
- **Two templates write nine tests.** The tests of the Structure suite whose `Metadata` names a
  query are written once and become one test per row of that query, here one per table of
  [`tables.csv`](tables.csv), the design of the lakehouse: `Metadata: Bronze tables`,
  `%TABLE_NAME%` in the name and the query ([Templates](https://docs.justcat.it/reference/tests/templates/),
  [generate tests from metadata](../../concepts/generate-tests-from-metadata/)). The list is a
  file and not the catalog of the lakehouse so that a table that is missing still gets its test
  and fails it, and so that the real project opens without a connection to anything.
- **`Description` says what is wrong when the test fails**, so the failure can be forwarded
  to the person who owns the system.
- **The model tests keep the real DAX.** In the twin each carries a comment with the DAX of
  the real project above the SQL that stands in for it. The model is the one of
  [`data/power-bi/`](../../data/power-bi/) of this repository.
- **Outputs.** The real project writes one row per test into the table
  `public.cat_test_result` of a PostgreSQL database and a JUnit file `TestResults/cat-junit.xml`;
  a relative path is resolved against the folder of the project file, so the file lands in
  `real/TestResults/` ([PostgreSQL output](https://docs.justcat.it/reference/outputs/postgres/),
  [JUnit](https://docs.justcat.it/reference/outputs/junit/),
  [settings](https://docs.justcat.it/reference/outputs/settings/)). The twin has them commented
  out with `# Commented out so that the example runs on the Starter plan.`, because the Starter
  plan refuses a project with an output. For the same reason the real project needs the Team
  or the Enterprise plan; with the `Output` section commented out it opens on any plan. The
  pipeline below needs Enterprise in any case.

## The real project

[`real/`](real/):

| Path | What it is |
|---|---|
| `databases-databricks-power-bi.cat.yaml` | The project |
| `setup/postgres/`, `setup/mariadb/`, `setup/oracle/` | `01-create-tables.sql`, then `02-load.sql`: the source systems, loaded with the shop. `make_load_scripts.py` writes the load scripts from `data/shop` |
| `setup/databricks/` | `01-bronze.sql`, `02-silver.sql`, `03-gold.sql`: the lakehouse |
| `pipeline/cat-tests.yml` | A GitHub Actions workflow that runs the project |

**Environment variables.** Every value that is yours is an environment variable; a connection
string is written as `%NAME%` in the project and CAT reads the variable when it opens the
project ([Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/)).
A run stopped here when the Oracle data source could not be reached, even when the tests
selected did not use it, so to run the real project let every variable point at something that
answers.

| Variable | What it holds |
|---|---|
| `ORDERS_SYSTEM_CONNECTION` | An Npgsql connection string, for example `Host=localhost;Database=shop;Username=cat_tester;Password=...` |
| `CUSTOMER_SYSTEM_CONNECTION` | A MySqlConnector connection string, for example `Server=localhost;Database=shop;User ID=cat_tester;Password=...` |
| `PRODUCT_SYSTEM_CONNECTION` | An Oracle connection string, for example `Data Source=localhost:1521/FREEPDB1;User Id=shop;Password=...` |
| `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH`, `DATABRICKS_TOKEN` | The server hostname and HTTP path of a SQL warehouse, and a personal access token ([Test Databricks](https://docs.justcat.it/how-to-guides/data-platforms/test-databricks/)) |
| `POWERBI_WORKSPACE_URL`, `POWERBI_USER`, `POWERBI_SECRET` | The workspace connection URL, the service principal that may read the model, written `app:<application id>@<tenant id>`, and its secret ([Test a semantic model in a workspace](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/test-a-semantic-model-in-a-workspace/)) |
| `RESULTS_CONNECTION` | An Npgsql connection string of the database that keeps the results; CAT creates `public.cat_test_result` there when the user may |

To build the landscape: run the two scripts of each source system in its database, then the
three scripts of `setup/databricks/` in a SQL warehouse (they expect the five tables as CSV
files in the volume `/Volumes/cat_examples/landing/exports/<table>/`; how they get there is
your platform's business), then publish the model of [`data/power-bi/`](../../data/power-bi/) to a workspace under
the name `Shop`. Then:

```
cd sample-projects/databases-databricks-power-bi/real
catcli run -p databases-databricks-power-bi.cat.yaml -l Error
```

The twin's bronze and gold have things wrong that the scripts of `setup/databricks/` do not
produce: a second copy of an order, two payments missing, a gold table without `loaded_at`. On
a lakehouse built by the scripts expect the tests of the loads and the structure to pass and
those that find the shop's own flaws (the Rules suite) to fail. Not tried: there is no
Databricks here.

### The pipeline

[`real/pipeline/cat-tests.yml`](real/pipeline/cat-tests.yml) is a GitHub Actions workflow;
copy it to `.github/workflows/`. When a load ends the tests tagged `after-every-load` run (23
of the 39: the suites Sources are ready and Structure, the counts and the last 14 days of
Loads, *Silver holds every order once* and *The model returns revenue*); every night at 5:00
UTC, after the night's load, the tests tagged `nightly`; every Monday at 5:30 UTC those tagged
`weekly`. The event `load-finished` is sent by your load pipeline, not by this workflow: its
last step calls `POST https://api.github.com/repos/<owner>/<repo>/dispatches` with
`{"event_type": "load-finished"}` and a token that may start workflows in this repository (a
classic personal access token needs the `repo` scope), kept as a secret on the load side
([Create a repository dispatch event](https://docs.github.com/en/rest/repos/repos#create-a-repository-dispatch-event)).
The workflow installs the CAT CLI of the version in the repository variable `CAT_VERSION` and
stops at once with a message when the variable is empty, gives CAT the license key from the
secret `CAT_LICENSE_KEY`, and publishes the JUnit file as a check.

| Set in the repository | Kind | What it holds |
|---|---|---|
| `CAT_VERSION` | variable | The CAT CLI version to install, for example `3.3.0` |
| `CAT_LICENSE_KEY` | secret | The Enterprise license key |
| the variables of the table above | secrets | The connections |

A run inside
GitHub Actions is an autonomous run and needs the Enterprise plan, unlocked by that key; see
[CAT in GitHub Actions](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-github-actions/)
and [Integrations](https://docs.justcat.it/reference/integrations/). The same jobs on other
platforms are in [`integrations/`](../../integrations/).

## What was run, and what was not

| Part | How |
|---|---|
| The twin | Run with CAT CLI 3.3.0 from a fresh clone: the 39 tests above |
| `setup/postgres/` and `setup/mariadb/` | Run on PostgreSQL 17 and MariaDB 11.8, in Docker: the tables are created and loaded with 200 orders, 498 order lines, 166 payments and 50 customers |
| The PostgreSQL and MariaDB queries of the real project | All twelve run on those two databases with `catcli exec -p databases-databricks-power-bi.cat.yaml -d "<data source>" -c "<query>"`, each query copied from the real file unchanged: the queries of the data sources Orders system and Customer system, in the suites Sources are ready, Loads, Reconciliation and Power BI model. Each returned its rows: 200 orders, 498 lines and 166 payments in the counts, 50 customers, six months. They were run this way and not with `catcli run`, because a run stops when a data source of the project cannot be reached, and Oracle, Databricks and Power BI cannot be reached here. |
| `setup/oracle/`, the Oracle query | Not run: there is no Oracle here. The query is written with `FETCH FIRST 1 ROWS ONLY`, Oracle has no `LIMIT`. |
| `setup/databricks/`, the Databricks queries | Not run: there is no Databricks here; written from the Databricks SQL documentation. The two templates of the Structure suite count the matching rows of `information_schema.columns` in a subquery, so that no query is a `SELECT` without `FROM`. |
| The DAX statements | The statement that returns revenue per month was run against a published copy of the model of `data/power-bi/`, outside CAT; `EVALUATE ROW("Revenue", [Revenue])` was not run. None was run through CAT with a service principal. |
| `pipeline/cat-tests.yml` | Not run |

## How the two sides of a comparison meet

- **Numbers of different types compare as numbers.** `count(*)` is a `bigint` in PostgreSQL,
  MariaDB and Databricks and a `NUMBER` in Oracle; values that can be read as numbers are
  compared as numbers ([Sets match](https://docs.justcat.it/reference/tests/expectations/sets-match/#how-the-comparison-runs)),
  and an `int` key against a `bigint` key is fine ([Order and key](https://docs.justcat.it/reference/tests/order-and-key/#rules-for-key-columns)).
- **A key column's name ignores case, its values do not.** `Key: table_name` finds the column
  however a database spells its name. Values of a text key are matched with their case: a run
  with `DIM_COUNTRY` on one side and `dim_Country` on the other failed. The keys here are
  safe: Unity Catalog stores all object names in lower case
  ([Names](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-names)), and
  `tables.csv` writes them so.

## Read more

- [Test Databricks](https://docs.justcat.it/how-to-guides/data-platforms/test-databricks/): the
  tests that pay off on a lakehouse.
- [Test Power BI](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/test-power-bi/)
  and [DAX for SQL people](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/sql-to-dax/).
- [Compare data across systems](https://docs.justcat.it/how-to-guides/test-patterns/compare-data-across-systems/)
  and [Differences between systems](https://docs.justcat.it/how-to-guides/test-patterns/differences-between-systems/).
- [The insurance sample](../insurance/): the same kind of project on Excel exports.
- [`migration`](../migration/): moving a warehouse to Databricks, wave by wave.
