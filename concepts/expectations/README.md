# Concept: the five expectations

Every test in CAT ends with an expectation, a statement about what the query returns. There
are five (the last one can be written in either direction), and each answers one question. A rule that none of them states is written as a
query that returns the rows breaking it, and tested with the first one.

**Runs after a clone:** yes. Nine of the eighteen tests fail, on purpose: each expectation
has a test that passes and one that fails, so that you see both messages.

```
cd concepts/expectations
catcli run -p expectations.cat.yaml -l Error
```

```
😺 passed: 9     😿 failed: 9     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` is the logging level: with it every test that did
not pass prints its message and its rows as it finishes; without it only the totals are
printed. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

## Which expectation answers which question

| You want to prove | Expectation | Queries | Passes when |
|---|---|---|---|
| no row breaks this rule | `set is empty` | 1 | the query returns no row |
| there is data here | `set is not empty` | 1 | the query returns at least one row |
| there are exactly N of them | `set row count` | 1, and the number | the query returns exactly that many rows |
| these two sets are the same | `sets match` | 2 | both queries return the same rows |
| everything here is also there | `contains` | 2 | the first query returns every row of the second, and may return more |

The same table, with the examples as you would fill them in CAT Studio, is on
[Which expectation when](https://docs.justcat.it/how-to-guides/test-patterns/which-expectation-when/);
every expectation has a page of its own, linked from the
[overview](https://docs.justcat.it/reference/tests/expectations/overview/).

## The project file in one look

A data source says where the data is. A test names the data source, a query and an expectation.

```yaml
Data sources:
- Name: Shop
  Provider: Csv@2
  Technology: Csv
  Connection string: ../../data/shop/*.csv
```

`Provider` is what CAT uses to read the data, here the files of a folder as tables, and `@2`
is its version; see [providers](https://docs.justcat.it/reference/data-sources/providers/overview/)
and [what a provider is](https://docs.justcat.it/reference/data-sources/providers/introduction/).
`Technology` is only the label that CAT Studio shows for the data source; CAT CLI ignores it,
see [technologies](https://docs.justcat.it/reference/data-sources/technologies/). The path is
relative to the project file. In the queries a CSV file is a table named after the file, in a
schema named after the data source: `"Shop"."orders"` is `orders.csv`.

Every test has a `Name` and a `Description`; the description says what is wrong when the test
fails, and is printed with the failure. `Suite` groups tests, and the run prints it before
the name, as in `[Set is empty].[No order is without a date]`. All properties of a test are on
[test properties](https://docs.justcat.it/reference/tests/properties/).

## What the tests do

| Test | Result | What the message says |
|---|---|---|
| Set is empty: No order is without a date | Passed | |
| Set is empty: Every customer has an e-mail address | Failed | The row of customer 42 |
| Set is not empty: The shop has orders | Passed | |
| Set is not empty: The shop has orders from July 2026 | Failed | `At least one row was expected but the query didn't return any results.` |
| Set row count: The shop sells in six product categories | Passed | |
| Set row count: The shop has customers in five countries | Failed | `The expected row count 5 did not match the actual row count 6.` |
| Sets match: The countries of the customers are the six we ship to | Passed | |
| Sets match: The order statuses are the five we know | Failed | The status `shiped`, found in the first set only |
| Contains: Every order with lines is in the orders file | Passed | |
| Contains: Every order of the shop is in the warehouse | Failed | Orders 1050 and 1179, found in the second set only |
| Rules written in SQL: see below | 4 of 8 fail | |

The flaws behind the failures are listed in [`data/README.md`](../../data/README.md).

### Set is empty

The query returns the rows that break the rule. When one does, it is in the message:

```
No row was expected, but at least 1 row exists.

┌────────────┬──────────┐
│customer_id │name      │
╞════════════╪══════════╡
│42          │Iva Costa │
└────────────┴──────────┘

CAT did NOT scan the entire set. There may be additional rows.
```

By default CAT stops at the first row, and says so. `Maximum errors logged` sets how many rows
it collects, up to 50, and `Log number of errors: true` makes it count them all; see
[set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/) and
[failure message](https://docs.justcat.it/reference/tests/failure-message/).

### Set is not empty

The smoke test. One row proves there is data, so the query asks for one (`LIMIT 1`); CAT does not need more.

### Set row count

The query returns the members that are counted, and `Expected row count` says how many.
CAT reads every row to count them, so return `SELECT DISTINCT category`, not the whole table.

### Sets match

Two queries, one on each side, and CAT compares what comes back. The second set here is typed
into the test: `EnteredData` is a data source that every project has, and the query is a
header line and the rows, see [entered data](https://docs.justcat.it/reference/tests/entered-data/).

Two properties help the comparison. `Sort data: true` makes CAT sort both sets itself;
without it both queries need an `ORDER BY`. `Key` names the column that identifies a row, so
CAT can tell a row that is missing from a row that differs. See
[order and key](https://docs.justcat.it/reference/tests/order-and-key/). The message:

```
The sets do NOT match. 1 difference found.

┌────┬────┬─────────┐
│(1) │(2) │(status) │
╞════╪════╪═════════╡
│ !  │    │shiped   │
╞════╪════╪═════════╡
│(1) │(2) │(status) │
└────┴────┴─────────┘

The scan was not complete. There may be also other errors. Raise MaximumErrorsLogged setting if necessary.
```

The last line is there because the test collects one difference, the default, and stops;
`Maximum errors logged` raises that, as the next test does. A `!` in column `(1)` marks a row found in the first set only, a `!` in column `(2)` a row
found in the second only. A key column has its name in brackets. More in
[sets match](https://docs.justcat.it/reference/tests/expectations/sets-match/).

### Contains

The same two queries and the same `Key` and `Sort data`, but the first set may hold more
than the second. The test "Every order of the shop is in the warehouse" has the warehouse
first: it holds order 1201, which the shop deleted, and that is not a failure. It does not
hold orders 1050 and 1179, and that is.

```
The sets do NOT match. 2 differences found.

┌────┬────┬───────────┐
│(1) │(2) │(order_id) │
╞════╪════╪═══════════╡
│    │ !  │1050       │
│    │ !  │1179       │
╞════╪════╪═══════════╡
│(1) │(2) │(order_id) │
└────┴────┴───────────┘

CAT scanned both sets completely - there are no other differences.
```

Both rows have the `!` in column `(2)`: they are in the shop, the second set, and not in the
warehouse. To write the test with the superset second, use `second contains first`. More in
[contains](https://docs.justcat.it/reference/tests/expectations/contains/).

## A rule with no expectation of its own

"The number of orders is between 190 and 210." "This month's revenue is within 10 percent of
last month's." "No order number is missing." "At most 20 orders are cancelled." None of these
is an expectation, and none needs to be. Keep the query that computes the number, add the
condition that means *wrong*, and expect `set is empty`. The test passes when the rule holds,
and when it fails the row that came back carries the actual value:

```yaml
- Suite: Rules written in SQL
  Name: At most 20 orders are cancelled
  Data source: Shop
  Query: |
    SELECT count(*) AS cancelled
    FROM "Shop"."orders"
    WHERE status = 'cancelled'
    HAVING count(*) > 20
  Expectation: set is empty
```

```
No row was expected, but at least 1 row exists.

┌──────────┐
│cancelled │
╞══════════╡
│25        │
└──────────┘
```

The last suite of the project has each rule twice, once holding and once broken:

| Rule | Passes | Fails, and what the row says |
|---|---|---|
| A count between two numbers | 190 to 210 orders | 5 to 15 products: `products` is 20 |
| A sum within a percent of another | the warehouse revenue within 1 percent of the shop | June within 10 percent of May: 3995 in May, 3271.8 in June |
| No gap in a sequence | the line numbers of an order | the order numbers in the warehouse: 1050 and 1179 are missing |
| At most N | at most 30 cancelled orders | at most 20: `cancelled` is 25 |

`Test case` is a second level of grouping under `Suite`; the full name of a test is
`[Rules written in SQL].[At most N].[At most 20 orders are cancelled]`.

The reasoning, with more examples and a DAX one, is on
[My expectation does not exist](https://docs.justcat.it/how-to-guides/test-patterns/my-expectation-does-not-exist/).
Describing the rule in a sentence to an AI assistant, or to CAT Pilot in CAT Studio, gets you
this shape of query.

## Read more

- [Which expectation when](https://docs.justcat.it/how-to-guides/test-patterns/which-expectation-when/)
- [Expectations overview](https://docs.justcat.it/reference/tests/expectations/overview/)
- [Find problems](../../testing-patterns/find-problems/): `set is empty` on a whole project.
- [Compare data across systems](../../testing-patterns/compare-data-across-systems/): `sets match` in depth.
- [Organize tests](../organize-tests/): groups, tags and running a part of a project.
