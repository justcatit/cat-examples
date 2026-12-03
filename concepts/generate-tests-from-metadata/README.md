# Concept: generate tests from metadata

One test written once, run for every table. A query lists the things to test; a test that
names that query in its `Metadata` property becomes a template, and CAT makes one test from
it per row of the query.

**Runs after a clone:** yes.

```
cd concepts/generate-tests-from-metadata
catcli run -p generate-tests-from-metadata.cat.yaml
```

```
😺 passed: 14     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

The project file has three test definitions. The run has fourteen tests.

## How it works

A query definition lists the tables:

```yaml
Queries:
- Name: Tables of the shop
  Data source: Shop
  Query: |
    SELECT table_name AS TABLE_NAME
    FROM information_schema.tables
    WHERE table_schema = 'Shop'
```

A test refers to it and uses its column as a placeholder:

```yaml
Tests:
- Suite: Smoke
  Name: "%TABLE_NAME% has rows"
  Data source: Shop
  Query: SELECT * FROM "Shop"."%TABLE_NAME%" LIMIT 1
  Expectation: set is not empty
  Metadata: Tables of the shop
```

When CAT opens the project, which every `run` and `show` does first, it runs the query and
makes one test per row: `customers has rows`,
`orders has rows`, and so on. `%TABLE_NAME%` is replaced in every property of the test: the
name, the description, the query, the test case.

| Definition in the file | Tests in the run |
|---|---|
| `%TABLE_NAME% has rows`, per table | 5 |
| `%TABLE_NAME%.%COLUMN_NAME% is filled`, per id column | 8 |
| `The shop has five tables`, an ordinary test | 1 |

## Try it

Copy any CSV file into [`data/shop`](../../data/shop/) under a new name and run again. The
new file gets its smoke test, and one more test for each of its columns whose name ends with
`_id`. The ordinary test "The shop has five tables" fails, to tell you that the set of
tables changed. Delete the copy afterwards: the other examples read the same folder.

To see the tests a project expands to without running them:

```
catcli show -p generate-tests-from-metadata.cat.yaml --tests
```

## What to look at in the project file

- **The column names of the metadata query are the placeholders**, and their case matters:
  `%TABLE_NAME%` is not `%table_name%`. The query here aliases its columns in upper case so
  that they stand out in the templates.
- **`Test case`** is a grouping level between `Suite` and `Name`. The second template puts
  the table name there, so its tests are named `[Completeness].[orders].[orders.customer_id is filled]`.
- **Quote a name that starts with a placeholder**, as in `Name: "%TABLE_NAME% has rows"`.
  YAML does not accept a plain value that begins with `%`.
- **The same `%NAME%` form is used for environment variables.** A placeholder is replaced
  only when a column or a variable of that name exists, so the `%` of a SQL `LIKE` pattern
  is left alone.
- **The metadata query can read anything**: the engine's catalog as here, a list of tables
  kept in a workbook, a table of customers or contracts. Whatever a query can list can
  become one test each.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/), which loads CSV files into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Generate tests from metadata](https://docs.justcat.it/how-to-guides/organize-and-run-tests/generate-tests-from-metadata/)
  in the documentation.
- [Templates](https://docs.justcat.it/reference/tests/templates/): the rules of the
  expansion.
