# Concept: lists, definitions kept outside the project file

A project does not have to hold its tests. Tests, data sources and queries can be read from
another YAML file, from a worksheet, from a CSV file or from a table of a database, and a
project can mix them. The mechanism is called a **list**: CAT opens a provider, reads rows,
and each row is one definition, with the columns as its properties.

This is for the people who maintain tests and do not write YAML: a business colleague keeps
the rules in a workbook, a data engineer keeps them in a table next to the data, a script
writes a CSV file. It is also for a project that outgrew one file.

**Runs after a clone:** yes. Every project of this folder passes all its tests.

```
cd concepts/lists
catcli run -p tests-in-a-workbook.cat.yaml
```

```
😺 passed: 4     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

Run the projects from this folder: the one that reads a DuckDB file needs it, see below.

## One project per source

| Project | What is outside the file | Where | Tests run |
|---|---|---|---|
| [`tests-in-a-workbook.cat.yaml`](tests-in-a-workbook.cat.yaml) | the tests | sheet `Tests` of [`tests.xlsx`](tests.xlsx) | 4 |
| [`tests-in-a-csv-file.cat.yaml`](tests-in-a-csv-file.cat.yaml) | the data sources and the tests | [`data_sources.csv`](data_sources.csv) and [`tests.csv`](tests.csv) | 4 |
| [`tests-in-a-database-table.cat.yaml`](tests-in-a-database-table.cat.yaml) | the tests | table `cat_test` of [`tests.duckdb`](tests.duckdb) | 4 |
| [`definitions-in-yaml-files.cat.yaml`](definitions-in-yaml-files.cat.yaml) | the data sources, the queries and the tests | [`connections.yaml`](connections.yaml), [`queries.yaml`](queries.yaml), [`tests.yaml`](tests.yaml) | 6 |

The first three keep the same four tests, so you can compare them. In the fourth the tests
are a template and a plain test, and the template makes five tests from one definition, see
[generate tests from metadata](../generate-tests-from-metadata/).

Every `Provider` in these files is what CAT uses to read something, and `@2` or `@1` is its version, see
[providers](https://docs.justcat.it/reference/data-sources/providers/overview/) and
[what a provider is](https://docs.justcat.it/reference/data-sources/providers/introduction/).
`Technology`, on the data sources, is only the label CAT Studio shows for them, see
[technologies](https://docs.justcat.it/reference/data-sources/technologies/).

## How a list is written

The project file gets one of three keys, `Get list of data sources from`, `Get list of queries
from` or `Get list of tests from`, and under it one entry per list:

```yaml
Get list of tests from:
- Name: Tests of the business
  Provider: Excel@2
  Connection string: tests.xlsx
  Query: SELECT * FROM Tests
```

`Provider` says how to read it, `Connection string` where it is, and `Query` what to read:
a `SELECT` for a workbook, a CSV file or a database, the node of the file for YAML. `Name`
is a label that appears in logs and errors. Every row the query returns is one definition. Its
columns are the properties, written as in YAML, with spaces, underscores or neither and in any
case (`Data source`, `data_source`, `DataSource`). A list that returns nothing is a
warning, not an error. All of it is on [lists](https://docs.justcat.it/reference/project-file/lists/);
the names are on [naming conventions](https://docs.justcat.it/reference/project-file/naming-conventions/).

### A workbook and a CSV file

`Excel@2` and `Csv@2` load the file into a throwaway in-memory database and read the list from
it with DuckDB SQL. A worksheet, or a CSV file, is a table named after it, without a schema:
`SELECT * FROM Tests` for the sheet `Tests`, `SELECT * FROM tests` for `tests.csv`. The first
row has the property names. See [Excel@2](https://docs.justcat.it/reference/data-sources/providers/excel-2/#in-a-list)
and [Csv@2](https://docs.justcat.it/reference/data-sources/providers/csv-2/#in-a-list).

The types are guessed as on a data source. A text column that only looks like a number, a code
with leading zeros, would be read as a number: set `All varchars: true` on the list.

### A table of a database

The table here is in a DuckDB file, so that the example needs no server. For SQL Server, PostgreSQL or any other
database CAT has a provider for, the entry has that provider and its connection string, and the
query may be a table, a view, or a stored procedure that builds the list. Table scripts for each platform
are on [store definitions in a database](https://docs.justcat.it/how-to-guides/organize-and-run-tests/store-definitions-in-a-database/).

`DuckDB@1` resolves a relative `DataSource` against the folder CAT is started in, not
against the project file. Run from another folder, the project does not open:

```
Failed to load tests from this list: # 1: Tests in the database (DuckDB@1).
DuckDBOpen failed: IO Error: Cannot open database ".../tests.duckdb" in read-only mode: database does not exist
```

`access_mode=READ_ONLY`, in the connection string, makes CAT open the file for reading only; a mistyped path then fails as above, where without it
CAT would create an empty file. See [DuckDB@1](https://docs.justcat.it/reference/data-sources/providers/duckdb-1/).

### Other YAML files

`Yaml@1` reads a node of a YAML file, named in `Query`; the file has the same keys the project
file would have. A path is relative to the project file.

## What changes in the tools

CAT Studio reads the lists as well and shows all tests together. Tests from a YAML file are
saved back to that file when you save; tests from a workbook, a CSV file or a database are
read-only in Studio, you change them where they are kept. Studio does not add a `Get list of
… from` entry itself: you write it once, in any editor. More on
[organize a growing test base](https://docs.justcat.it/how-to-guides/organize-and-run-tests/organize-test-definitions/).

A test row that lacks a mandatory property, a name or an expectation, fails when the list is
read, exactly as the same YAML would.

[`make-lists.py`](make-lists.py) wrote the workbook, the two CSV files and the DuckDB file. You do
not need it; it is here to show what is in them.

## Read more

- [Lists](https://docs.justcat.it/reference/project-file/lists/)
- [Organize a growing test base](https://docs.justcat.it/how-to-guides/organize-and-run-tests/organize-test-definitions/)
- [Organize tests](../organize-tests/): several YAML files of tests, tags and running a part.
- [Environment variables](../environment-variables/): values kept out of the file; they work in a list's connection string too.
