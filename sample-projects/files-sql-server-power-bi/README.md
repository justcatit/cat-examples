# Sample project: a web shop, from its files to its Power BI report

The shop's exports arrive as files, are loaded into SQL Server and reported on in Power BI;
this project tests every step, and comes twice: as it runs on that stack, and as a twin on
files that runs right after a clone.

```mermaid
flowchart LR
    L["Landing folder<br/>CSV files and workbooks"] --> S["Staging<br/>SQL Server"]
    S --> W["Warehouse<br/>SQL Server"]
    W --> M["Power BI model<br/>Shop"]
    P["Partner delivery<br/>CSV file and control workbook"] -.-> L
    D["Design<br/>workbook"] -.- W
```

**Runs after a clone:** the twin in `runnable/`, yes. The project in `real/` needs the stack
it tests; see [the real project](#the-real-project).

```
cd sample-projects/files-sql-server-power-bi/runnable
catcli run -p shop.cat.yaml -l Error
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

```
😺 passed: 17     😿 failed: 22     🙀 error: 0     🐱 inconclusive: 0
```

22 of the 39 tests fail, on purpose: the files carry the flaws planted in
[the shared data](../../data/README.md), and a few more that come with this landscape. A
project that finds nothing proves nothing.

## The two halves

| Folder | What it is |
|---|---|
| [`runnable/`](runnable/) | The twin: the same 39 tests with the same names in the same order, on CSV files and workbooks of [`data/`](../../data/). Staging is the shop's own files, the warehouse is the shared warehouse files plus the product dimension of [`data/power-bi/`](../../data/power-bi/), and the Power BI tests run a stand-in query on the same files. |
| [`real/`](real/) | The project on the stack: SQL Server for staging and the warehouse, a Power BI model for the reports. It has outputs (a results table and a JUnit file), a [pipeline](real/pipeline/azure-pipelines.yml) that runs it, and [setup scripts](real/setup/) that build the SQL Server database. |

Read the two project files side by side. `catcli show -p <file> --tests` lists the tests of a
project without running them, and the lists of the two files are the same. Where the stack
needs different SQL than DuckDB, which runs the twin, the difference is in the query and
nowhere else: `TOP 1` against `LIMIT 1`, `FORMAT(order_date, 'yyyy-MM')` against
`strftime(order_date, '%Y-%m')`, `DATEADD` against adding days to a date.

## What the tests find

39 tests in six suites. Every test has tags: `owner-data-team` or `owner-finance` for who
answers when it fails, `priority-high`, `priority-medium` or `priority-low`, and when it
runs, `after-every-load`, `nightly` or `weekly`. A tag is what `-i` and `-e` select by:
`catcli run -p shop.cat.yaml -i after-every-load` runs the cheap tests that follow a load,
`-e weekly` everything but the weekly ones
([Tests, properties](https://docs.justcat.it/reference/tests/properties/)).

| Suite | Tests | Passed | Failed | What it asks |
|---|---|---|---|---|
| Sources are ready | 7 | 7 | 0 | Did the exports arrive, is anything loaded, does the model answer? |
| Partner delivery | 3 | 1 | 2 | Is the marketplace's file there, written as agreed, and does it add up to its control workbook? |
| Structure | 5 | 2 | 3 | Does the warehouse have the tables and columns of the design, and does staging have the columns of the files? |
| The loads lost nothing | 10 | 3 | 7 | Counts, ids and full rows from the landing folder to staging to the warehouse, and the last days of the incremental load |
| The warehouse keeps its rules | 9 | 2 | 7 | Keys, duplicates, missing values, ranges, and the rules of the business |
| The semantic model | 5 | 2 | 3 | Does the Power BI model return what the warehouse holds? |

In the twin, Staging is the landing files themselves, so the two tests of Landing to staging and
the test Staging has the columns of the landing files compare a file with itself and cannot fail.
Only the real project tests that step.

The 22 failures, and what each found:

| Test | What it found |
|---|---|
| Partner delivery, every order date is a date written as agreed | Order MP-70017 has `01.07.2026` |
| Partner delivery, the file matches the control workbook | The workbook declares 1142.7, the file adds up to 1130.2 |
| Structure, the warehouse has the tables of the design | `dim_product`: built for the model, never added to the design workbook |
| Structure, every column has the name and the type of the design | Nine differences: `dim_customer.segment` and `fact_order_lines.loaded_at` are in the design only, `fact_order_lines.quantity` is decimal and not integer, the six columns of `dim_product` are not in the design |
| Structure, every table of the warehouse has the column `loaded_at` | `fact_order_lines` has none |
| Loads, every table of the warehouse has as many rows as in staging | Order lines: 492 in the warehouse, 498 in staging. The orders agree by chance: two are missing, one is twice, one is only in the warehouse |
| Loads, orders and their totals per day match staging | Five days: 28 January, 26 March, 17, 25 and 26 June |
| Loads, every order of staging is in the warehouse | Orders 1050 and 1179 |
| Loads, customers in the warehouse equal staging | Customer 7: `DE` in the warehouse, `PL` in staging |
| Loads, orders in the warehouse equal staging | Orders 1050, 1064, 1077, 1179, 1180 and 1201 |
| Loads, orders per day match staging, last 14 days | 17, 25 and 26 June |
| Loads, no order is loaded twice | Order 1064, at 2:00 and again at 4:30 on 18 June |
| Rules, every order belongs to a customer of the warehouse | Order 1018, customer key -1 |
| Rules, no two customers share an e-mail address | Customers 12 and 31 |
| Rules, every customer has an e-mail address | Customer 42 |
| Rules, quantities are positive | Order 1024, line 2, quantity -2 |
| Rules, every order status is a known one | Order 1089, `shiped` |
| Rules, an order total is the sum of its lines | Orders 1024, 1077 and 1141 |
| Rules, every payment equals the total of its order | Payment 5119: 67.3, the total of order 1141 is 77.3 |
| Model, the model holds as many orders as the warehouse | 199 in the model, 200 in the warehouse |
| Model, revenue per month in the model equals the warehouse | June: 3076.6 in the model, 3224.2 in the warehouse |
| Model, revenue of the last 30 days in the model equals the warehouse | 3419.9 in the model, 3567.5 in the warehouse |

The three model failures have one cause. The warehouse holds order 1064 twice; the model keeps
one row per order, because a Power BI relationship needs a unique key on its one side. So the
model's revenue is 147.6 lower than the warehouse's, the amount of that order. The tests do
not say which of the two is right; they say the two disagree, and where.

## What to look at in the project file

- **Tests that compare two systems.** A test with a `First data source` and a `Second data
  source` runs a query on each and compares what comes back, with the expectation
  `sets match`, or `first contains second`. `Key` names the column that identifies a row,
  `Sort data: true` lets CAT sort both sets itself, `Tolerance: 0.01` lets two numbers that
  differ by up to a cent count as equal, and `Maximum errors logged` sets how many
  differences the failure message shows. A key may name a column or give its position: three
  of the model tests use `Key: 1`, the first column, because the DAX and the SQL name it
  differently (`'Date'[Month]` against `month`). Columns are compared by position, not by
  name: the first with the first, the second with the second. They are explained in
  [compare data across systems](../../testing-patterns/compare-data-across-systems/) and in
  [Order and key](https://docs.justcat.it/reference/tests/order-and-key/),
  [Tolerance](https://docs.justcat.it/reference/tests/tolerance/) and
  [Sets match](https://docs.justcat.it/reference/tests/expectations/sets-match/).
- **Tests that look for the rows that break a rule.** One query, `set is empty`; what the
  query returns is the failure message. See
  [find problems](../../testing-patterns/find-problems/) and
  [Set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/).
  `set is not empty` is the smoke test: something is there.
- **`Suite`, `Test case` and `Name`** make the full name of a test, such as
  `[The loads lost nothing].[Full rows].[Orders in the warehouse equal staging]`, which is
  what the run prints and what `-f` selects by. `Test case` is an optional level between the
  two. `Description` says what is wrong when the test fails, and often what follows from it.
- **The incremental tests** cut both sides by the same dates. They are written with fixed
  dates, so that the result is the same on any day; the comment in the file says what a
  project that tests last night's load writes instead. See
  [incremental loads](../../testing-patterns/incremental-loads/).
- **The tests of the structure** read the catalog: `INFORMATION_SCHEMA.TABLES` and
  `INFORMATION_SCHEMA.COLUMNS`, which SQL Server and DuckDB both have; the real project writes
  them in upper case, because a SQL Server database with a case-sensitive collation rejects
  lower case. The design says types by family (`integer`, `decimal`, `text`, `date`,
  `timestamp`), so a `CASE` maps the engine's own names onto them; the lists of the two files
  differ because the two engines name the same types differently. See [schemas and metadata](../../testing-patterns/schemas-and-metadata/).
- **`Provider` and `Technology`** are in every data source. The provider is how CAT connects:
  [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/) and
  [`Excel@2`](https://docs.justcat.it/reference/data-sources/providers/excel-2/) load files
  into an in-memory DuckDB database, so their queries are DuckDB SQL;
  [`SqlServer@2`](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/)
  talks to SQL Server; [`Dax@2`](https://docs.justcat.it/reference/data-sources/providers/dax-2/)
  asks a Power BI model in DAX. The number after `@` is the provider's version
  ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).
  `Normalize column names: true` turns a header such as `Total amount` into `total_amount`, a
  name a query can use without quotes.

## The Power BI tests, and their stand-in

The five tests of the suite The semantic model run a DAX query on the model and a SQL query on
the warehouse; the test that asks whether the model answers runs one DAX query. A model needs
Power BI, so the twin cannot run DAX. Each of these tests keeps the real DAX in a comment above a
query that returns what the DAX returns, run on the warehouse files:

```yaml
# Stand-in so that the project runs with no Power BI model. In the real project this
# query is DAX, on the data source Sales model:
#   EVALUATE
#   SUMMARIZECOLUMNS('Date'[Month], "Revenue", [Revenue])
#   ORDER BY 'Date'[Month]
```

The model is [`data/power-bi/`](../../data/power-bi/), a Power BI project you can open in Power
BI Desktop. Its measures, and the DAX of these tests, are explained there.

## The real project

[`real/shop.cat.yaml`](real/shop.cat.yaml) opens with no environment variable set (`catcli
show -p shop.cat.yaml --tests`), on a plan that has outputs: see below. To run it, build the landscape and set what the data sources read
from the environment. A value in a project file written as `%NAME%` is replaced with the
environment variable `NAME` when the project opens
([Environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).

| Variable | What it holds |
|---|---|
| `SHOP_FILES` | The folder with `shop/`, `delivery/` and `reference/`: the [`data/`](../../data/) folder of this repository will do |
| `SHOP_SQL_CONNECTION` | The connection string of the SQL Server database, for example `Server=localhost;Database=cat_examples_shop;User Id=...;Password=...;TrustServerCertificate=true;` |
| `PBI_WORKSPACE_URL` | The XMLA address of the Power BI workspace that holds the model: `powerbi://api.powerbi.com/v1.0/myorg/<workspace>` |
| `PBI_SP_USER`, `PBI_SP_SECRET` | The service principal that may read the model, `app:<application id>@<tenant id>` and its secret |

1. Build the database with the [setup scripts](real/setup/). They fill staging and the
   warehouse both from the files; nothing in this sample loads staging into the warehouse,
   because that load is your own, and the sample only tests it.
2. Publish [`data/power-bi/`](../../data/power-bi/) as a semantic model named `Shop` to a
   workspace on a capacity that has the XMLA endpoint, and give the service principal access
   to it: [Test a semantic model in a workspace](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/test-a-semantic-model-in-a-workspace/).
3. Set the variables, then run:

```
cd sample-projects/files-sql-server-power-bi/real
catcli run -p shop.cat.yaml -l Error
```

The project writes its results into the table `dbo.CatTestResult` of the same database,
which CAT creates when the account may, and into `TestResults/cat-junit.xml`; see
[SQL Server output](https://docs.justcat.it/reference/outputs/sqlserver/) and
[JUnit](https://docs.justcat.it/reference/outputs/junit/). The free Starter plan writes no
outputs, and it refuses to open a project that has an `Output` section, so the real project
needs the Team or the Enterprise plan; the twin has its `Output` commented out for that reason
([Compare plans](https://docs.justcat.it/compare-plans/)).

[`real/pipeline/azure-pipelines.yml`](real/pipeline/azure-pipelines.yml) runs the project
with CAT CLI in an Azure DevOps pipeline, installed at a pinned version with its hash checked.
When the pipeline that loads the warehouse completes (named under `resources`, change it to
yours) or when you start it by hand, it runs `catcli run -i after-every-load`; the schedule
`nightly`, Monday to Saturday at 3:00 UTC, runs `catcli run -e weekly`; the schedule `weekly`,
Sunday at 3:00 UTC, runs every test. If schedules are also set for the pipeline in the web
interface, those run and the two of the file do not. The step goes red when a test does not
pass, and the next step publishes the JUnit file to the Tests tab all the same. On the data
of this sample every run goes red, because tests fail on the planted flaws. A run inside a
pipeline needs the Enterprise plan and its license key
([CAT in Azure DevOps Pipelines](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-azure-devops-pipelines/)).
Pipelines for other platforms are in [`integrations/`](../../integrations/).

### What was run, and what was not

- **Run by us against SQL Server**, with CAT CLI 3.3.0: the whole real project, on a local
  SQL Server 2025 built with the setup scripts. 14 tests passed, 19 failed and 6 errored. The
  6 are the Power BI tests, which need the service principal and a capacity; the other 33
  gave, test by test, the result the twin gives.
- **Run by us against Power BI, not by CAT:** every DAX statement of the real project was
  run against a copy of the model published to a test workspace, and returned the values that
  the failures above are made of (199 orders, 3076.6 for June, 3419.9 for the last 30 days,
  and the items sold per month and per category, which equal the warehouse). The tests
  themselves, with `Dax@2` and a service principal, were not run.
- **Not run by us:** the Azure DevOps pipeline.

## Read more

- [Test a Power BI semantic model in a workspace](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/test-a-semantic-model-in-a-workspace/)
  and [DAX for SQL people](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/sql-to-dax/).
- [Compare data across systems](../../testing-patterns/compare-data-across-systems/),
  [incremental loads](../../testing-patterns/incremental-loads/),
  [schemas and metadata](../../testing-patterns/schemas-and-metadata/) and
  [files before the load](../../testing-patterns/files-before-the-load/) in this
  repository: the four ideas this project puts together.
- [The insurance portfolio](../insurance/): a sample project on Excel exports.
