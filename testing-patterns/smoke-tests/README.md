# Testing pattern: smoke tests

Before any clever test, the plain one: is there data where data should be? You select one
row from where the data should be, and you expect that something comes back (shortened
here; the project file has the whole test):

```yaml
- Suite: Smoke
  Name: The newest day of the shop reached the warehouse
  Data source: Warehouse
  Query: |
    SELECT 1
    FROM "Warehouse"."fact_orders"
    WHERE order_date = (SELECT max(order_date) FROM "Shop"."orders")
    LIMIT 1
  Expectation: set is not empty
```

`set is not empty` passes on the first row and reads no further, so a smoke test costs
almost nothing. When it fails, nothing else is worth running: a comparison against an empty
table fails too, for the wrong reason.

**Runs after a clone:** yes. Two of the nine tests fail. One finds a flaw planted in the
[shop data](../../data/); the other fails because the data is old, which is what it is for
(see below).

```
cd testing-patterns/smoke-tests
catcli run -p smoke-tests.cat.yaml -l Error
```

```
😺 passed: 7     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

## What the tests find

| Test | Result | What it found |
|---|---|---|
| customers has rows, and the same for the other four files | Passed | |
| The newest order is at most two days old | Failed | The newest order is from 26 June 2026 |
| The newest day of the shop reached the warehouse | Passed | |
| The shop has between 150 and 250 orders | Passed | |
| Orders come in five statuses | Failed | There are six: order 1089 has the status `shiped` |

"The newest order is at most two days old" compares the data with today's date. The shop's
data ends on 26 June 2026, so the test fails on every day after 28 June 2026, and it will
keep failing. In your own project the same test tells you in the morning that last night's
export did not run.

"Orders come in five statuses" says that the number is wrong, not which status is new. To see
the rows, write the rule as a query that returns them, as in
[find problems](../find-problems/).

With `-l Error`, a failed test prints its details as it finishes. Shortened here to the part
that matters:

```
[Smoke].[The newest day].[The newest order is at most two days old] - details:
No row was expected, but at least 1 row exists.

┌─────────────┐
│newest_order │
╞═════════════╡
│06/26/2026   │
└─────────────┘

CAT did NOT scan the entire set. There may be additional rows.
```

The last line is there because a message shows one row unless the test asks for more
(`Maximum errors logged`), and CAT stops reading when the message is full. The date is
printed the American way, month first: 26 June 2026.

```
[Smoke].[Counts].[Orders come in five statuses] - details:
The expected row count 5 did not match the actual row count 6.
```

## What to look at in the project file

[`smoke-tests.cat.yaml`](smoke-tests.cat.yaml) has three grains of smoke test: every file,
the newest day, and a few counts.

- **One test written once, run for every file.** The query `Files of the shop` lists the
  CSV files from the engine's catalog, `information_schema.tables`. The test that names it
  in `Metadata` is a template: CAT makes one test from it per row of that query, and puts
  the file's name where the test says `%TABLE_NAME%`. A file added to `data/shop` gets its
  test on the next run, and an empty file fails it. More in
  [Templates](https://docs.justcat.it/reference/tests/templates/) and in the example
  [generate tests from metadata](../../concepts/generate-tests-from-metadata/).
- **Select one row, not a count.** `SELECT count(*)` always returns one row, so
  `set is not empty` on a count always passes. A count is tested with `set is empty` and a
  `HAVING` that returns the count only when it is wrong, as in "The shop has between 150
  and 250 orders".
- **`set row count`** expects an exact number of rows, given in `Expected row count`. It
  suits a number that is known: five statuses, twelve months, six countries.
- **The newest day** is the grain that catches a load that did not run. "The newest day of
  the shop reached the warehouse" reads two data sources in one query. That works because
  both are CSV files, which CAT loads into one in-memory DuckDB database, so the queries
  are DuckDB SQL and may read any file-based data source of the project; two real systems
  are compared with two queries, as in
  [compare data across systems](../compare-data-across-systems/).
- **`Suite`, `Test case` and `Name`** make the full name of a test,
  `[Smoke].[Counts].[Orders come in five statuses]`, which is what the run prints.
  `Test case` is an optional level between the two.
- **`Description`** says what is wrong when the test fails. It is printed with the failure.
- **`Tags: smoke`** on every test. In a bigger project, `-i smoke` (include tags) runs the
  smoke tests alone, before the slow ones:
  `catcli run -p smoke-tests.cat.yaml -i smoke`.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/), which loads CSV files into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Smoke tests with set is not empty](https://docs.justcat.it/how-to-guides/test-patterns/smoke-tests-with-set-is-not-empty/)
  in the documentation.
- [Set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)
  and [Set row count](https://docs.justcat.it/reference/tests/expectations/set-row-count/):
  the two expectations.
- [Find problems](../find-problems/): the tests to run once there is data.
