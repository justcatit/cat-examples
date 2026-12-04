# Sample project: moving a warehouse to Databricks, wave by wave

The web shop's old warehouse on SQL Server is moved to Databricks in four waves. The CAT
project compares every table of the old warehouse with its twin on the new platform, and it is
written once: the tests are generated from the migration plan, a list of tables with the wave
each moves in, and run again after every wave. It comes twice, as a pair: the project on its
real stack, and a twin that runs after a clone.

| | Runs after a clone | What it is |
|---|---|---|
| [`runnable/`](runnable/) | yes, 35 tests | The same tests in the same order, on files |
| [`real/`](real/) | after you set the environment variables below | The project on SQL Server and Databricks, with the scripts that build the old warehouse and the cron job that runs it |

The twin stands in the middle of the migration: waves 1 to 3 are done, wave 4 is not.

```
cd sample-projects/migration/runnable
catcli run -p migration.cat.yaml -l Error
```

```
😺 passed: 23     😿 failed: 10     🙀 error: 2     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did not
pass prints its details: the rows that differ; see
[run](https://docs.justcat.it/reference/cat-cli/run/). Ten tests fail on purpose, because the
migration has things wrong in it that the tests exist to find. Two end in Error, and they are
right to: they test a table of wave 4, which does not exist on the new platform yet. A test ends
as Passed, Failed, Error or Inconclusive; [Results](https://docs.justcat.it/reference/tests/results/)
says what each means. Leave wave 4 out with `-e wave-4` and the run is 31 tests, 23 passed, 8
failed.

## The plan

[`migration_plan.csv`](migration_plan.csv) is the one list the project is written from.

| table_name | key_columns | wave | owner |
|---|---|---|---|
| dim_country | country_code | 1 | data-team |
| dim_date | date_key | 1 | data-team |
| dim_product | product_key | 1 | data-team |
| dim_customer | customer_key | 2 | sales |
| fact_orders | order_id | 3 | finance |
| fact_order_lines | order_id, line_number | 3 | finance |
| fact_payments | payment_id | 3 | finance |
| agg_daily_revenue | order_date | 4 | finance |

Four tests are written for the table of one row and become four tests for every row: the table
exists on the new platform, it has the columns of the old one, it has as many rows, and its rows
are the rows of the old table. A table added to the plan gets its four tests without anybody
editing the project. The tests carry the tags `wave-1` to `wave-4`, `owner-...`, `priority-high`
and `after-every-wave`, copied from the row of the plan.

```mermaid
flowchart LR
  plan["migration_plan.csv<br/>table, key, wave, owner"] --> cat["CAT project"]
  old[("Old warehouse<br/>SQL Server")] --> cat
  new[("New platform<br/>Databricks")] --> cat
  cat --> results["results table<br/>and JUnit file"]
```

## Run it after every wave

A test of a wave that has not started would fail for the right reason and bury the news, so
after a wave you run the tests of the waves that are done. `-i` runs the tests that have at
least one of the tags; `plan` is the tag of the test that checks the plan itself. Numbers are
from the twin:

| After | Command | Tests | Result |
|---|---|---|---|
| Wave 1 | `catcli run -p migration.cat.yaml -i plan,wave-1` | 13 | 12 passed, 1 failed |
| Wave 2 | `catcli run -p migration.cat.yaml -i plan,wave-1,wave-2` | 17 | 14 passed, 3 failed |
| Wave 3 | `catcli run -p migration.cat.yaml -i plan,wave-1,wave-2,wave-3` | 31 | 23 passed, 8 failed |
| Wave 4 | `catcli run -p migration.cat.yaml` | 35 | in the twin, where wave 4 is not done: 23 passed, 10 failed, 2 errors |

`catcli run -p migration.cat.yaml -i wave-3` runs the tests of one wave on its own: 14 tests,
9 passed, 5 failed.

## What the tests find

The old warehouse is clean; every difference is something the migration did. The twin's new
platform has them written in by [`make_data.py`](runnable/data/make_data.py). Totals are from a
run of the twin with `-e wave-4`.

| Test | Result | What it found |
|---|---|---|
| Plan: Every table of the old warehouse is in the plan | Failed | `staging_import_2019`: a table from an import of 2019 that nobody dropped and nobody planned. It would never have been moved, and never tested. |
| Structure, Columns: fact_payments has the columns of the old warehouse | Failed | The column `amount` is `payment_amount` on the new platform |
| Counts: dim_customer has as many rows as in the old warehouse | Failed | 50 in the old warehouse, 49 on the new platform |
| Rows: dim_customer holds the rows of the old warehouse | Failed | Customer 50 was not loaded, and customer 4 is `ClÃ¡ra HorÃ¡k` for `Clára Horák`: the export wrote the name in UTF-8 and the load read it as Windows-1252, so every `á` became `Ã¡` |
| Rows: fact_orders holds the rows of the old warehouse | Failed | The totals of orders 1001, 1002 and 1003 were rounded to whole euros, because the column was created as `decimal(10,0)`: 113.40 became 113, 4.80 became 5, 55.50 became 56 |
| Rows: fact_payments holds the rows of the old warehouse | Failed | Payments 5003 to 5006 are a day later than in the old warehouse: the old warehouse corrected their dates after wave 3 had copied the table, and the correction was never copied |
| Reconciliation: Revenue per month is the same in the old and the new warehouse | Failed | April, May and June: 3010.40 became 3010.00, 3995.00 became 3995.20, 3271.80 became 3272.30, the rounding of the three totals |
| Reconciliation: Every order on the new platform has its customer | Failed | Orders 1020, 1037, 1051, 1056, 1073 and 1130 point to customer key 44, which is customer 50, who was not loaded |
| Structure, Counts and Rows of every other table of waves 1 to 3 | Passed | |

The last two are the tests that look across tables, written by hand next to the generated ones.
**One wrong table shows up in several tests**, and that is intended: the count says that a
row is missing, the rows say which, and the integrity test says what is broken because of it.
The counts agree for `fact_orders` and `fact_payments` although their rows do not; only the
rows say so.

In the full run the four tests of `agg_daily_revenue`, the table of wave 4, do not pass either.
*agg_daily_revenue exists on the new platform* and *agg_daily_revenue has the columns of the
old warehouse* fail: the table is not there, so it has no columns. The count and the rows
cannot even be read, and end in Error; in the twin the message is DuckDB's `Table with name
agg_daily_revenue does not exist`, on Databricks it is Databricks' own. The setup script of
the new platform does not create the table either: wave 4 does.

## What to look at in the project file

[`runnable/migration.cat.yaml`](runnable/migration.cat.yaml) and
[`real/migration.cat.yaml`](real/migration.cat.yaml) have the same tests with the same names
in the same order: compare them with `catcli show -p <file> --tests`, which lists the tests a
project expands to without running them.

- **The list of tests is a query.** The `Queries` section reads the plan, and a test whose
  `Metadata` names that query is a template: CAT makes one test of it for every row, and
  replaces `%TABLE_NAME%`, `%KEY_COLUMNS%`, `%WAVE%` and `%OWNER%`, the column names of the
  query, in every property, the tags and the key included
  ([Templates](https://docs.justcat.it/reference/tests/templates/),
  [generate tests from metadata](https://docs.justcat.it/how-to-guides/organize-and-run-tests/generate-tests-from-metadata/),
  and a smaller example in [the concepts](../../concepts/generate-tests-from-metadata/)).
  The plan is read from a file and not from the catalog of either platform, so that a table
  that was planned and not created still gets its test, and fails it.
- **Rows are compared by position.** `SELECT *` on both sides gives the same columns in the
  same order, so a renamed column does not hide a difference in the rows; the column test is
  there to say it. `Key` names the column that identifies a row and `Sort data: true` lets CAT
  sort both sides ([Order and key](https://docs.justcat.it/reference/tests/order-and-key/));
  `Tolerance: 0.01` lets two numbers that differ by up to a cent count as equal
  ([Tolerance](https://docs.justcat.it/reference/tests/tolerance/)); `Maximum errors logged`
  is how many differences CAT collects before it stops. A key of two columns is written
  `order_id, line_number`, which is why the plan quotes it.
- **[`sets match`](https://docs.justcat.it/reference/tests/expectations/sets-match/)** compares
  the two result sets row by row; a row that differs shows as a pair, `<` from the first
  query and `>` from the second, with the values that differ marked `!`.
  [`set is not empty`](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)
  and [`set is empty`](https://docs.justcat.it/reference/tests/expectations/set-is-empty/) are
  the other two. The ladder from counts to rows is explained in
  [compare data across systems](../../testing-patterns/compare-data-across-systems/).
- **`Provider` and `Technology`** are in every data source. The provider is how CAT connects:
  [`SqlServer@2`](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) and
  [`Databricks@1`](https://docs.justcat.it/reference/data-sources/providers/databricks-1/) in the
  real project, [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/) in
  the twin, which loads CSV files into an in-memory DuckDB database, so the twin's queries are
  DuckDB SQL. The number after `@` is the provider's version
  ([why](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows.
- **`Description` says what is wrong when the test fails**, so the failure can be forwarded to
  the person who owns the table.
- **Outputs.** The real project writes one row per test into `dbo.CatTestResult` of a SQL
  Server database and a JUnit file `TestResults/cat-junit.xml`
  ([SQL Server output](https://docs.justcat.it/reference/outputs/sqlserver/),
  [JUnit](https://docs.justcat.it/reference/outputs/junit/)). The twin has them commented out
  with `# Commented out so that the example runs on the Starter plan.`, because the Starter
  plan refuses a project with an output. For the same reason the real project needs the Team
  or the Enterprise plan; with the `Output` section commented out it opens on any plan. The
  JUnit file's relative path is resolved against the folder of the project file, so it lands
  in `real/TestResults/` ([settings](https://docs.justcat.it/reference/outputs/settings/)). The
  cron job needs Enterprise in any case.
- **The column positions are counted alike on both sides.** SQL Server's
  `INFORMATION_SCHEMA.COLUMNS` counts `ORDINAL_POSITION` from 1, Databricks' from 0
  ([COLUMNS](https://docs.databricks.com/aws/en/sql/language-manual/information-schema/columns)),
  so the real project adds 1 on the Databricks side. DuckDB counts from 1 on both sides of the
  twin.
- **Names and numbers that meet across systems.** `count(*)` is an `int` in SQL Server and a
  `bigint` in Databricks; values that can be read as numbers are compared as numbers
  ([Sets match](https://docs.justcat.it/reference/tests/expectations/sets-match/#how-the-comparison-runs)).
  `Key: table_name` finds the column whatever case the database gives its name, but the values
  of a text key are matched with their case: a run with `DIM_COUNTRY` on one side and
  `dim_Country` on the other failed. The plan writes the table names in lower case, the setup
  script of SQL Server creates them so and SQL Server returns them as created, and Unity
  Catalog stores all names in lower case
  ([Names](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-names)). A plan
  written `Dim_Country` against a table created `dim_country` would fail the plan test.

## The real project

[`real/`](real/):

| Path | What it is |
|---|---|
| `migration.cat.yaml` | The project |
| `setup/sqlserver/` | `01-create-tables.sql` creates the database `cat_examples_migration` with the nine tables of the old warehouse, `02-load.sql` loads them. `make_load_script.py` writes the load script from the files of `runnable/data/old` |
| `setup/databricks/01-create-tables.sql` | The tables of waves 1 to 3 on the new platform, which the migration fills; wave 4 creates its own |
| `pipeline/` | A cron job: `run-after-wave.sh`, `crontab.example`, `cat.env.example` |

The migration itself is the data team's own (a Lakeflow job, a copy activity, a notebook);
this sample tests it, and builds no part of it.

**Environment variables.** A connection string is written as `%NAME%` in the project and CAT
reads the variable when it opens the project
([Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/)).

| Variable | What it holds |
|---|---|
| `OLD_WAREHOUSE_CONNECTION` | A SQL Server connection string of the database with the old warehouse, for example `Server=localhost;Database=cat_examples_migration;User Id=cat_tester;Password=...;TrustServerCertificate=True` |
| `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH`, `DATABRICKS_TOKEN` | The server hostname and HTTP path of a SQL warehouse, and a personal access token ([Test Databricks](https://docs.justcat.it/how-to-guides/data-platforms/test-databricks/)) |
| `RESULTS_CONNECTION` | A SQL Server connection string of the database that keeps the results; CAT creates `dbo.CatTestResult` there when the user may |

```
cd sample-projects/migration/real
catcli run -p migration.cat.yaml -i plan,wave-1 -l Error
```

### The cron job

[`real/pipeline/run-after-wave.sh`](real/pipeline/run-after-wave.sh) takes the number of the
last finished wave as an argument, or reads it from a file, builds the list of tags
(`plan,wave-1,...`) and runs the project with `-i`. `crontab.example` runs it every night
while the migration lasts; when a wave is done, one number in the file changes and the next
night's run includes it. `cat.env.example` is the file with the license key and the connection
strings, readable by the user only. The exit code of the script is the exit code of `catcli`:
0 when every test passed, 10 when one did not
([Results and exit codes](https://docs.justcat.it/reference/integrations/#results-and-exit-codes)).
A run from cron is an autonomous run and needs the Enterprise plan, unlocked by the license
key `CAT_LICENSE_KEY`; see
[CAT in cron](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-cron/) and
[Integrations](https://docs.justcat.it/reference/integrations/). Other schedulers and pipelines
are in [`integrations/`](../../integrations/).

## What was run, and what was not

| Part | How |
|---|---|
| The twin | Run with CAT CLI 3.3.0 from a fresh clone: the 35 tests above, and every command of the table "Run it after every wave" |
| `setup/sqlserver/` | Run on SQL Server 2025: the database is created and loaded with the nine tables, about 1,250 rows in all, customer 4 with her accents (`Clára Horák`) |
| The real project | The old-warehouse side was run on that database: the test `Every table of the old warehouse is in the plan` of the real file failed on `staging_import_2019`, as in the twin. For that run `OLD_WAREHOUSE_CONNECTION` and `RESULTS_CONNECTION` were set and the Databricks variables were not; a run does not start while `RESULTS_CONNECTION` is unset, even with `-n`. The tests that read both systems were not run in their present form: there is no Databricks here. An earlier form of them ran with a second SQL Server database standing in for Databricks, and gave the results of the twin. |
| `setup/databricks/`, the Databricks queries | Not run: written from the Databricks SQL documentation; there is no Databricks here |
| `run-after-wave.sh` | Run by hand with the twin as its project: `run-after-wave.sh 2` ran 17 tests. Not run from cron. |

## Read more

- [Test Databricks](https://docs.justcat.it/how-to-guides/data-platforms/test-databricks/): the
  tests that pay off when data moves between platforms.
- [Compare data across systems](https://docs.justcat.it/how-to-guides/test-patterns/compare-data-across-systems/)
  and [Differences between systems](https://docs.justcat.it/how-to-guides/test-patterns/differences-between-systems/).
- [The insurance sample](../insurance/): the same kind of project on Excel exports.
- [`databases-databricks-power-bi`](../databases-databricks-power-bi/): the lakehouse with three
  source systems and a Power BI model.
