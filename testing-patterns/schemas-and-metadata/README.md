# Testing pattern: schemas and metadata

Before the data is right, the structure has to be: the tables the design says exist, the
columns with the types it says. The design is usually a workbook, and what was built is in
the engine's catalog. Both can be queried, so the structure is tested like data, with one
query on each:

```yaml
- Suite: Structure
  Name: The warehouse has the tables of the design
  First data source: Design
  First query: SELECT table_name FROM "Design"."Tables"
  Second data source: Warehouse
  Second query: |
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'Warehouse'
  Expectation: sets match
  Key: table_name
  Sort data: true
```

Here the design is [`data/reference/design.xlsx`](../../data/reference/), and what was built
is the [warehouse](../../data/warehouse/), three CSV files. CAT loads CSV files into an
in-memory DuckDB database, so `information_schema` lists them as tables and their headers as
columns. On a database it is the database's own catalog: `INFORMATION_SCHEMA.COLUMNS` on SQL
Server or PostgreSQL, `system.information_schema` in Databricks.

**Runs after a clone:** yes. Two of the six tests fail, on purpose: the warehouse and the
design disagree in three places.

```
cd testing-patterns/schemas-and-metadata
catcli run -p schemas-and-metadata.cat.yaml -l Error
```

```
😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

## What the tests find

| Test | Result | What it found |
|---|---|---|
| The warehouse has the tables of the design | Passed | |
| Every column has the name and the type of the design | Failed | Three differences, see below |
| dim_customer has the column loaded_at | Passed | |
| fact_order_lines has the column loaded_at | Failed | It has none |
| fact_orders has the column loaded_at | Passed | |
| Column names are lower case with underscores | Passed | |

The column test, with `-l Error`. Shortened to the message itself; the run also prints the
description and both queries:

```
[Structure].[The design].[Every column has the name and the type of the design] - details:
The sets do NOT match. 3 differences found.

┌────┬────┬─────────────────┬──────────────┬──────────┐
│(1) │(2) │(table_name)     │(column_name) │data_type │
╞════╪════╪═════════════════╪══════════════╪══════════╡
│ !  │    │dim_customer     │segment       │text      │
│ !  │    │fact_order_lines │loaded_at     │timestamp │
│ <  │    │fact_order_lines │quantity      │! integer │
│    │ >  │fact_order_lines │quantity      │! decimal │
╞════╪════╪═════════════════╪══════════════╪══════════╡
│(1) │(2) │(table_name)     │(column_name) │data_type │
└────┴────┴─────────────────┴──────────────┴──────────┘

CAT scanned both sets completely - there are no other differences.
```

How to read it: `!` in column `(1)` is a row found only in the first query, the design. The
design has a `segment` column on the customers that was never built, and a `loaded_at` on
the order lines that was not delivered. `<` and `>` are the same column on both sides: the
design says `quantity` is an integer, and the file holds decimal numbers (`2.0`). `!` before
a value marks what differs.

The missing `loaded_at` fails two tests: the comparison with the design, and the rule that
every warehouse table has one. The second test needs no design at all, so it also catches a
table the design forgot.

## What to look at in the project file

[`schemas-and-metadata.cat.yaml`](schemas-and-metadata.cat.yaml) has the design checks, a
rule for every table, and a naming rule.

- **The design is a data source.** `Excel@2` loads each sheet of the workbook as a table,
  `"Design"."Tables"` and `"Design"."Columns"`. **`Normalize column names: true`** turns the
  headers into names a query can use without quotes: `Table name` becomes `table_name`. See
  [Excel@2](https://docs.justcat.it/reference/data-sources/providers/excel-2/).
- **The types are mapped in the query.** The design names types by family (`integer`,
  `decimal`, `text`); the engine has its own names (`BIGINT`, `DOUBLE`, `VARCHAR`). A
  `CASE` in the second query maps one onto the other, so that a difference means another
  kind of value, not another spelling.
- **`Key: table_name, column_name`** is a key of two columns. With it, CAT pairs the rows
  of the two queries and tells a missing column from one with another type. See
  [Order and key](https://docs.justcat.it/reference/tests/order-and-key/).
- **`Sort data: true`** makes CAT sort both sets itself, by the key, before it compares
  them. Both sets must come in the same order, and the catalog and the workbook have no
  order of their own.
- **`Maximum errors logged`** sets how many differences CAT collects and shows in the
  message. The default is one.
- **A rule for every table, from one template.** The query `Warehouse tables` lists the
  tables; the test that names it in `Metadata` becomes one test per table, with the table's
  name where the test says `%TABLE_NAME%`. A table delivered next month gets its test
  without an edit. See [Templates](https://docs.justcat.it/reference/tests/templates/).
- **Rules about the catalog itself** are queries that return what breaks them, with
  `set is empty`: here a column name that is not lower case with underscores.
- **`Suite`, `Test case` and `Name`** make the full name of a test,
  `[Structure].[Technical columns].[fact_order_lines has the column loaded_at]`, which is
  what the run prints. `Test case` is an optional level between the two.
- **`Description`** says what is wrong when the test fails. It is printed with the failure.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/) and [`Excel@2`](https://docs.justcat.it/reference/data-sources/providers/excel-2/), which load CSV files and workbooks into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Test schemas and metadata](https://docs.justcat.it/how-to-guides/test-patterns/test-schemas-and-metadata/)
  in the documentation.
- [Sets match](https://docs.justcat.it/reference/tests/expectations/sets-match/): how two
  sets are compared.
- [Compare data across systems](../compare-data-across-systems/): once the structure is
  right, the data.
