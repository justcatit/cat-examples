# Starting project: several technologies in one project

A complete small project with two kinds of data source, CSV files and an Excel workbook, and one test that reads both. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** yes.

**Run by us against a real system:** yes, the project is run as written; the files are the [`data`](../../data/) folder of this repository.

```
cd starting-projects/several-technologies
catcli run -p several-technologies.cat.yaml -l Error
```

```
😺 passed: 2     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/). `Provider` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## What you need

- **Installed beyond CAT:** nothing on Linux. On Windows the Microsoft Visual C++ Redistributable, which most machines already have.
- **Internet access:** DuckDB, the engine under `Csv@2` and `Excel@2`, loads its extensions from `extensions.duckdb.org` the first time a query needs them.

## What is in the project

[`several-technologies.cat.yaml`](several-technologies.cat.yaml) has two data sources, a third one commented out, and two tests.

- **`Warehouse`** uses the provider `Csv@2`: the three CSV files of the shop's warehouse. Each file becomes a table named after the data source and the file: `"Warehouse"."dim_customer"`. The path is relative to the project file ([Csv@2](https://docs.justcat.it/reference/data-sources/providers/csv-2/)).
- **`Design`** uses the provider `Excel@2`: the workbook that says which tables the warehouse should have. Each sheet becomes a table named after the data source and the sheet: `"Design"."Tables"`. `Normalize column names: true` turns the header `Table name` into `table_name` ([Excel@2](https://docs.justcat.it/reference/data-sources/providers/excel-2/)).
- **The commented-out `Database`** shows where a database goes: another entry under `Data sources`, with its own provider and a connection string that takes its values from environment variables. Here it is a SQL Server, with the variables of the [SQL Server](../sql-server/) starting project. A test names the data source it runs on in `Data source`, so a test can use the database without changing anything else.
- **CAT answers** is the connectivity test, `SELECT 'cat'`. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **Every table of the design has a file** is the test across both. One query names the workbook and the CSV files. CAT loads every `Csv@2` and `Excel@2` data source whose name a query uses, so one query can join them; `information_schema.tables` lists the tables CAT loaded, with the data source as the schema. The query returns the tables of the design that have no file, and `Expectation: set is empty` ([set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/)) passes when there are none. With a file missing, it fails and names the table:

```
[Structure].[Every table of the design has a file] - details:
No row was expected, but at least 1 row exists.

┌─────────────────┐
│table_name       │
╞═════════════════╡
│fact_order_lines │
└─────────────────┘

CAT did NOT scan the entire set. There may be additional rows.
```

That output is shortened, and comes from a copy of the project whose warehouse folder lacked `fact_order_lines.csv`; the project as committed passes.

For one test that compares the result sets of two data sources, see [compare data across systems](../../testing-patterns/compare-data-across-systems/).

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)).

## Make it yours

1. Replace the two data sources with your own, or uncomment `Database` and add the others next to it.
2. Keep the connectivity test. Replace the other with a test across your own sources.

## Read more

- [Compare data across systems](../../testing-patterns/compare-data-across-systems/): the same idea for a test that compares two result sets.
- [Starting projects](../): one project per technology.
