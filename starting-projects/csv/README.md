# Starting project: CSV files

A complete small project that tests CSV files. Copy the folder and make it yours.

**Runs after a clone:** yes.

```
cd starting-projects/csv
catcli run -p csv.cat.yaml
```

```
😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

## What is in the project

[`csv.cat.yaml`](csv.cat.yaml) has one data source and three tests.

- **The data source** uses the provider `Csv@2`. Its connection string is a path to the
  files, relative to the project file; `*.csv` takes every file of the folder. Each file
  becomes a table named after the data source and the file: `"Shop"."orders"`.
- **CAT answers** is the connectivity test, `SELECT 'cat'`. It asks for no table, so it
  passes as soon as CAT runs. When the folder in the path does not exist, the run stops
  before any test, with a message that names the path. When the folder is there and a file
  is not, the run goes on and the tests that read that file end with Error.
- **The orders file has rows** expects at least one row in the orders file
  (`set is not empty`).
- **The orders file holds 200 orders** expects an exact number of rows (`set row count`).

`Provider` says how CAT connects, by name and version. `Technology` is read only by CAT
Studio, which uses it for the icon and the connection form; the other tools ignore it.

Every test has a `Description` that says what is wrong when the test fails. It is printed
with the failure, so it is written for the person who will read it then.

The queries are SQL. CAT loads the files into an in-memory DuckDB database, so everything
DuckDB's SQL offers is available: joins across files, window functions, date arithmetic.

## Make it yours

1. Change `Connection string` to your own files: one file, several separated by commas, or
   a folder with `*.csv`. The path here points into this repository's `data` folder, so it
   has to change when you copy the project elsewhere.
2. Keep the connectivity test. Replace the other two with the first things you want to know
   about your files.

## Read more

- [Csv@2](https://docs.justcat.it/reference/data-sources/providers/csv-2/) in the
  documentation: the connection string, the settings and the limitations.
- [Find problems](../../testing-patterns/find-problems/): the tests to write next.
