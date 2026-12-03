# Starting project: Excel workbooks

A complete small project that tests an Excel workbook, here the design of the shop's warehouse. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** yes.

**Run by us against a real system:** yes, the project is run as written; a workbook is a file, not a system.

```
cd starting-projects/excel
catcli run -p excel.cat.yaml -l Error
```

```
😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/). `Provider` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## What you need

- **Installed beyond CAT:** nothing on Linux. On Windows the Microsoft Visual C++ Redistributable, which most machines already have.
- **Internet access:** DuckDB, the engine under `Excel@2`, loads its extensions from `extensions.duckdb.org` the first time a query needs them ([Excel@2 prerequisites](https://docs.justcat.it/reference/data-sources/providers/excel-2/#prerequisites)).
- **The file:** `.xlsx` only; the older `.xls` is not supported.

## What is in the project

[`excel.cat.yaml`](excel.cat.yaml) has one data source and three tests.

- **The data source** uses the provider `Excel@2`. Its connection string is the path to one `.xlsx` file, relative to the project file; here it points into this repository's [`data`](../../data/) folder. Each sheet becomes a table named after the data source and the sheet: `"Design"."Tables"`. CAT first loads the workbook into an in-memory DuckDB database and the queries run against that copy, so they are DuckDB's SQL.
- **`Normalize column names: true`** turns the headers into names a query can use without quotes: the header `Table name` becomes `table_name`. Without it the query would have to write `"Table name"`. Normalizing removes diacritics, replaces spaces with underscores and collapses repeated underscores ([Excel@2 settings](https://docs.justcat.it/reference/data-sources/providers/excel-2/#settings)). Another setting, `Sheets`, loads only the sheets you name.
- **CAT answers** is the connectivity test, `SELECT 'cat'`. It asks for no sheet, so it passes as soon as CAT runs. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The Tables sheet has rows** expects at least one row in the sheet.
- **The Tables sheet lists three tables** expects an exact number of rows (`Expectation: set row count`, with `Expected row count: 3`, [set row count](https://docs.justcat.it/reference/tests/expectations/set-row-count/)). When the number is different, the test fails and says so: with `Expected row count: 4` it prints "The expected row count 4 did not match the actual row count 3."

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)).

## Make it yours

1. Change `Connection string` to your own workbook, and `Sheets` if you want only some of them.
2. Keep the connectivity test. Replace the other two with the first things you want to know about your workbook.

## Read more

- [Excel@2](https://docs.justcat.it/reference/data-sources/providers/excel-2/) in the documentation: the settings, the loading and the limitations.
- [Test CSV and Excel files](https://docs.justcat.it/how-to-guides/data-platforms/test-csv-and-excel-files/): the same, step by step.
- [Testing patterns](../../testing-patterns/): what to test next; [find problems](../../testing-patterns/find-problems/) is the usual first shape.
- [Starting projects](../): the other technologies. [CSV](../csv/) is the same project for CSV files.
