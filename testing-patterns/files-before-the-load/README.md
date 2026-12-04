# Testing pattern: check files before the load

A partner sends a file every day, and it is checked before anybody loads it. Is it there,
does it have the agreed columns, are the values of the agreed shape, and do its totals match
what the partner declares? A file that fails is sent back; a file loaded first and checked
afterwards has already spread its mistakes into the warehouse and the reports.

The last check is one test across two files, a workbook and a CSV file (shortened here; the
project file has the whole test):

```yaml
- Suite: Delivery
  Name: The file matches the control workbook
  First data source: Control
  First query: |
    SELECT file, rows, total_amount
    FROM "Control"."Control"
    WHERE file = 'orders_2026-07-01.csv'
  Second data source: Delivery
  Second query: |
    SELECT 'orders_2026-07-01.csv' AS file, count(*) AS rows, round(sum(amount), 2) AS total_amount
    FROM "Delivery"."orders_2026-07-01"
  Expectation: sets match
  Key: file
  Tolerance: 0.01
```

Here the partner is a marketplace that sells the shop's products. Its delivery of 1 July
2026 is in [`data/delivery`](../../data/delivery/): the orders as a CSV file, and
`control.xlsx` with the number of rows and the sum of the amounts it declares.

**Runs after a clone:** yes. Two of the seven tests fail, on purpose: the delivery has two
flaws planted in it.

```
cd testing-patterns/files-before-the-load
catcli run -p files-before-the-load.cat.yaml -l Error
```

```
😺 passed: 5     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

## What the tests find

| Test | Result | What it found |
|---|---|---|
| The orders file of 1 July is there | Passed | |
| The orders file has rows | Passed | |
| The orders file has the agreed columns, in the agreed order | Passed | |
| Every order date is a date written as agreed | Failed | Order MP-70017 is dated `01.07.2026`, not `2026-07-01` |
| Every product is one the shop sells | Passed | |
| Quantities are whole numbers from 1 to 10 | Passed | |
| The file matches the control workbook | Failed | The workbook declares 1142.7, the file adds up to 1130.2 |

With `-l Error`, a failed test prints its details as it finishes. Shortened here to the part
that matters:

```
[Delivery].[The values].[Every order date is a date written as agreed] - details:
No row was expected, but exactly 1 row exists.

┌──────────┬───────────┐
│order_ref │order_date │
╞══════════╪═══════════╡
│MP-70017  │01.07.2026 │
└──────────┴───────────┘

CAT scanned the entire set. There are no additional rows.
```

```
[Delivery].[The control totals].[The file matches the control workbook] - details:
The sets do NOT match. 1 difference found.

┌────┬────┬──────────────────────┬─────────────┐
│(1) │(2) │(file)                │total_amount │
╞════╪════╪══════════════════════╪═════════════╡
│ <  │    │orders_2026-07-01.csv │! 1142.7     │
│    │ >  │orders_2026-07-01.csv │! 1130.2     │
╞════╪════╪══════════════════════╪═════════════╡
│(1) │(2) │(file)                │total_amount │
└────┴────┴──────────────────────┴─────────────┘

CAT scanned both sets completely - there are no other differences.
```

`<` is the row of the first query, the workbook, and `>` the row of the second, the CSV
file. `!` marks the value that differs. The number of rows is not in the table: it agrees,
and only the columns with a difference are shown.

## When the file is not there

The connection string is `orders_*.csv`, every delivery in the folder; the tests name the
file of one day. When that file is not there, the run does not stop: the two tests that ask
the catalog about the file fail, and the five that read the file end with Error. Try
it by moving the file away and running again; the third command puts it back:

```
mv ../../data/delivery/orders_2026-07-01.csv ..
catcli run -p files-before-the-load.cat.yaml
mv ../orders_2026-07-01.csv ../../data/delivery/
```

```
😺 passed: 0     😿 failed: 2     🙀 error: 5     🐱 inconclusive: 0
```

The two failed tests are "The orders file of 1 July is there" and the one on the columns:
with no file, there are no columns. The result is the same when the connection string names the file itself, with no `*`. A folder
that does not exist is different: the run stops before any test, with a message that names
the path.

## What to look at in the project file

[`files-before-the-load.cat.yaml`](files-before-the-load.cat.yaml) has three data sources:
the delivery, the control workbook, and the shop's list of products.

- **`Csv@2` and `Excel@2`** load the files into one in-memory DuckDB database. Each CSV file
  is a table named after the data source and the file, `"Delivery"."orders_2026-07-01"`;
  each sheet of a workbook is a table named after the sheet, `"Control"."Control"`. The
  name has a hyphen, so it is quoted. See
  [Csv@2](https://docs.justcat.it/reference/data-sources/providers/csv-2/) and
  [Excel@2](https://docs.justcat.it/reference/data-sources/providers/excel-2/).
- **`Normalize column names: true`** turns the headers of the workbook into names a query
  can use without quotes: `Total amount` becomes `total_amount`.
- **The agreed columns** are typed into the first query as a list (`VALUES`), and the second
  reads the columns of the file from `information_schema.columns`. The two queries of a
  test may run on the same data source.
- **One value in another format turns the whole column into text.** CAT guesses the type of
  each column from its values. Because of `01.07.2026`, the column `order_date` is read as
  text, not as a date, so the test on the dates treats it as text. With that row corrected,
  the column is read as a date.
- **`Key: file`** pairs the rows of the two queries by the file name, so the message shows
  which value differs. A key may also be the position of a column: the test on the columns
  says `Key: 1`, the first column, because that column has another name in each query. **`Tolerance: 0.01`** lets two amounts that differ by up to a cent
  count as equal. **`Maximum errors logged`** sets how many offending rows or differences
  the message shows; the default is one.
- **`Suite`, `Test case` and `Name`** make the full name of a test,
  `[Delivery].[The values].[Every order date is a date written as agreed]`, which is what
  the run prints. `Test case` is an optional level between the two.
- **`Description`** says what is wrong when the test fails. It is printed with the failure.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/) and [`Excel@2`](https://docs.justcat.it/reference/data-sources/providers/excel-2/), which load CSV files and workbooks into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Test CSV and Excel files](https://docs.justcat.it/how-to-guides/data-platforms/test-csv-and-excel-files/)
  in the documentation.
- [Schemas and metadata](../schemas-and-metadata/): the same check of columns, against a
  design workbook.
- [Find problems](../find-problems/): more rules on the values.
