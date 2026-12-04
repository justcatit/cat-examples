# Testing pattern: compare data across systems

Two systems should hold the same data: a source and the warehouse loaded from it, an old
system and its replacement. One test, two queries, one on each system, and CAT compares what
comes back, row by row and column by column (shortened here; the project file has the whole
test):

```yaml
- Suite: Reconciliation
  Name: Customers in the warehouse equal the shop
  First data source: Warehouse
  First query: |
    SELECT customer_id, customer_name, email, country, created_on
    FROM "Warehouse"."dim_customer"
  Second data source: Shop
  Second query: |
    SELECT customer_id, name, email, country, created_on
    FROM "Shop"."customers"
  Expectation: sets match
  Key: customer_id
  Sort data: true
```

The two data sources can be of any kind: a database against a CSV file, Databricks against
a Power BI model. Here both are CSV files, so that the example runs anywhere: the
[shop](../../data/shop/) and the [warehouse](../../data/warehouse/) it was loaded into.

**Runs after a clone:** yes. All five tests fail, on purpose: the warehouse copy has flaws
planted in it, and each rung of the ladder below finds some of them.

```
cd testing-patterns/compare-data-across-systems
catcli run -p compare-data-across-systems.cat.yaml -l Error
```

```
😺 passed: 0     😿 failed: 5     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

## The ladder

Each rung costs more and proves more. Most projects keep a test on every rung: the cheap
ones run after every load, the expensive ones at night.

| Rung | Test | Result | What it found |
|---|---|---|---|
| 1, counts per table | Every table has as many rows as in the shop | Failed | The order lines: 492 in the warehouse, 498 in the shop |
| 2, counts and sums per day | Orders and their totals per day match the shop | Failed | Five order dates: 28 January, 26 March, 17, 25 and 26 June |
| 3, the ids | Every order of the shop is in the warehouse | Failed | Orders 1050 and 1179 are missing |
| 4, the full rows | Customers in the warehouse equal the shop | Failed | Customer 7: `DE` in the warehouse, `PL` in the shop |
| 4, the full rows | Orders in the warehouse equal the shop | Failed | Six orders, see below |

The planted flaws, all listed in [`data/README.md`](../../data/README.md): two orders were
never loaded (1050 and 1179), one was loaded twice (1064), one is still in the warehouse
after the shop deleted it (1201), one has a status the load did not update (1180), one total
is 30 cents off (1077), one is off by less than a cent (1133), and one customer's new
country never arrived (customer 7).

**In rung 1 the orders agree, and that is the lesson.** The warehouse has 200 orders, as
the shop does: two missing, one twice, one deleted in the shop. The counts agree by chance;
only the order lines differ. A count is the cheapest test and the first to run, never the
last.

**Rung 2 names the days**, by order date. A missing order shows as a day with one order
fewer; the order loaded twice (an order of 17 June) and the one the shop deleted (25 June)
as days with one more; the 30 cents as a day whose sum differs. The order whose status was
not updated does not show at all: a count and a sum do not change when a status does.

**Rung 4 names the rows.** With a key, a row that differs comes as a pair, `<` from the
first query and `>` from the second, and `!` marks the values that differ. A row on one
side only has `!` in column `(1)` or `(2)`: the side where it was found. A column name in
brackets is a key column. The top line has the column names of the first query, the bottom
line those of the second.

```
[Reconciliation].[Full rows].[Orders in the warehouse equal the shop] - details:
The sets do NOT match. 6 differences found.

┌────┬────┬───────────┬─────────────┬────────────┐
│(1) │(2) │(order_id) │order_status │order_total │
╞════╪════╪═══════════╪═════════════╪════════════╡
│    │ !  │1050       │delivered    │54.7        │
│ !  │    │1064       │paid         │147.6       │
│ <  │    │1077       │delivered    │! 112.2     │
│    │ >  │1077       │delivered    │! 111.9     │
│    │ !  │1179       │paid         │68          │
│ <  │    │1180       │! shipped    │19.9        │
│    │ >  │1180       │! delivered  │19.9        │
│ !  │    │1201       │new          │7.4         │
╞════╪════╪═══════════╪═════════════╪════════════╡
│(1) │(2) │(order_id) │status       │total       │
└────┴────┴───────────┴─────────────┴────────────┘

CAT scanned both sets completely - there are no other differences.

IMPORTANT WARNING!!! When key is provided, CAT expects the data to be UNIQUE. Consult the documentation.
Found duplicity in the key in the first set.
Key: 1064
```

Shortened to the message itself; the run also prints the description and both queries.
Only the columns with a difference are shown. Order 1064 is in the warehouse twice; the
second copy has no partner in the shop, so it shows as a row found in the first set only,
and CAT warns that the key is not unique. Order 1133 is not in the list: its totals,
17.404 and 17.40, are within the `Tolerance` of one cent. Without the `Tolerance` line it
would be the seventh difference.

## What to look at in the project file

[`compare-data-across-systems.cat.yaml`](compare-data-across-systems.cat.yaml) has the five
tests in the order of the ladder.

- **The columns are compared by position, not by name.** Both queries return the same
  number of columns in the same order. `customer_name` in the warehouse is compared with
  `name` in the shop because both are the second column.
- **Both sets must come in the same order.** CAT walks both from the top, row by row. The
  queries sort with `ORDER BY`, or the test says **`Sort data: true`** and CAT sorts both
  sets itself, by the key. `ORDER BY` is the faster way for big tables.
- **`Key`** names the columns that identify a row: `order_id`, or several, as in
  `Key: table_name, column_name`. When the two queries call the column differently, use the
  name from either one, or the column's position (`Key: 1`). Without a key, CAT can say
  only that a row is missing on one side; with it, it pairs the rows and shows what
  differs. The key must be unique; the warning above is what CAT says when it is not.
- **`Tolerance: 0.01`** lets two numbers that differ by up to a cent count as equal. It
  applies to every pair of values that both read as numbers.
- **`Maximum errors logged`** sets how many differences CAT collects before it stops, and
  shows in the message. The default is one, which is the fastest: CAT stops at the first
  difference.
- **`first contains second`**, in rung 3: every row of the second query must be in the
  first, and the first may hold more. Order 1201, which only the warehouse has, does not
  fail this test. This is the one expectation where it matters which system is first; the
  tests here always put the warehouse first and the shop second.
- **Values compare leniently.** Text is compared without regard to case unless the test
  says `Ignore case: false`; two values that both read as numbers are compared as numbers;
  two NULLs are equal. The sums per day are rounded in both queries, so that the rounding
  of each engine does not show as a difference.
- **`Suite`, `Test case` and `Name`** make the full name of a test,
  `[Reconciliation].[Full rows].[Orders in the warehouse equal the shop]`, which is what the
  run prints. `Test case` is an optional level between the two.
- **`Description`** says what is wrong when the test fails. It is printed with the failure.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/), which loads CSV files into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Compare data across systems](https://docs.justcat.it/how-to-guides/test-patterns/compare-data-across-systems/)
  and [Differences between systems](https://docs.justcat.it/how-to-guides/test-patterns/differences-between-systems/)
  in the documentation.
- [Sets match](https://docs.justcat.it/reference/tests/expectations/sets-match/),
  [Contains](https://docs.justcat.it/reference/tests/expectations/contains/),
  [Order and key](https://docs.justcat.it/reference/tests/order-and-key/),
  [Tolerance](https://docs.justcat.it/reference/tests/tolerance/) and
  [Failure message](https://docs.justcat.it/reference/tests/failure-message/): the rules.
- [Incremental loads](../incremental-loads/): the same tests on the last days only.
