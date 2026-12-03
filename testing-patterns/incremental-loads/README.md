# Testing pattern: incremental loads

A load that takes only what changed goes wrong quietly. A row is skipped, an update is
missed, a delete never arrives, a rerun inserts twice, and the load's log says "succeeded"
every night. A test that looks at the data on both sides sees it (shortened here; the
project file has the whole test):

```yaml
- Suite: Incremental load
  Name: Orders per day match the shop, last 14 days
  First data source: Warehouse
  First query: |
    SELECT order_date, count(*) AS orders, round(sum(order_total), 2) AS total
    FROM "Warehouse"."fact_orders"
    WHERE order_date >= DATE '2026-06-13'
    GROUP BY order_date
    ORDER BY order_date
  Second data source: Shop
  Second query: |
    SELECT order_date, count(*) AS orders, round(sum(total), 2) AS total
    FROM "Shop"."orders"
    WHERE order_date >= DATE '2026-06-13'
    GROUP BY order_date
    ORDER BY order_date
  Expectation: sets match
  Key: order_date
  Tolerance: 0.01
```

Here the source is the [shop](../../data/shop/) and the target is the
[warehouse](../../data/warehouse/) that loads each night the orders of the day before. Both
are CSV files, so that the example runs anywhere; in your project they are two databases,
and the queries are in their languages.

**Runs after a clone:** yes. Four of the five tests fail, on purpose: the warehouse has the
flaws of an incremental load planted in it.

```
cd testing-patterns/incremental-loads
catcli run -p incremental-loads.cat.yaml -l Error
```

```
😺 passed: 1     😿 failed: 4     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

## Three levels

| Level | Test | Result | What it found |
|---|---|---|---|
| Detect | Orders per day match the shop, last 14 days | Failed | 17 June has one order too many, 25 June one the shop does not have, 26 June one too few |
| Detailed | Orders of the last 7 days equal the shop | Failed | Order 1179 is missing, 1180 still has its old status, 1201 was deleted in the shop |
| Detailed | No order is loaded twice | Failed | Order 1064 of 17 June, loaded the night after at 2:00 and again at 4:30 |
| Detailed | No order was loaded later than the night after it was placed | Passed | |
| In full | Every order the shop ever had is in the warehouse | Failed | Orders 1050 and 1179 |

What each level is for:

- **Detect**, counts and sums per day over the last two weeks. Cheap enough to run after
  every load. It finds the skipped row (1179), the rerun (1064) and the delete (1201) as days
  that differ, but not the missed update: order 1180 changed its status, and a count and a
  sum do not change when a status does.
- **Detailed**, the rows of the last seven days with a `Key`. The message names the orders,
  and shows the missed update as a pair of rows with the differing value marked:

  ```
  [Incremental load].[Detailed].[Orders of the last 7 days equal the shop] - details:
  The sets do NOT match. 3 differences found.

  ┌────┬────┬───────────┬─────────────┐
  │(1) │(2) │(order_id) │order_status │
  ╞════╪════╪═══════════╪═════════════╡
  │    │ !  │1179       │paid         │
  │ <  │    │1180       │! shipped    │
  │    │ >  │1180       │! delivered  │
  │ !  │    │1201       │new          │
  ╞════╪════╪═══════════╪═════════════╡
  │(1) │(2) │(order_id) │status       │
  └────┴────┴───────────┴─────────────┘

  CAT scanned both sets completely - there are no other differences.
  ```

  Shortened to the message itself; the run also prints the description and both queries.
  `!` in column `(2)` is a row found only in the second query, the shop: 1179 was never
  loaded. `!` in column `(1)` is a row only in the warehouse: 1201, which the shop deleted
  after the load. `<` and `>` are the same order on both sides, and `!` before a value marks
  what differs. Only the columns with a difference are shown.
- **In full**, every order id ever, with `first contains second`. It is the only test here
  that finds order 1050, skipped in March: the windows of the other tests start in June. Run
  it once a week, or before a release.

## The windows are fixed dates

The shop's data ends on 26 June 2026. The windows are written as dates (`DATE '2026-06-13'`,
`DATE '2026-06-20'`), so the example gives the same results on any day. In a project that
tests last night's load, the window moves with the calendar:
`WHERE order_date >= current_date - 14`, the same rule on both sides.

Cut both sides with the same rule, on a column that means the same on both sides. That is
why the warehouse keeps the shop's order date. If the source is written all the time, end
both windows a little in the past as well, so that rows still on their way do not fail the
test.

## What to look at in the project file

[`incremental-loads.cat.yaml`](incremental-loads.cat.yaml) has the three levels as three
test cases.

- **`Key: order_id`** names the column that identifies a row. With it, CAT pairs the rows of
  the two queries and can tell a missing row from one that differs. Both queries sort by the
  key with `ORDER BY`, because CAT walks both sets from the top. See
  [Order and key](https://docs.justcat.it/reference/tests/order-and-key/).
- **`Tolerance: 0.01`** lets two sums that differ by up to a cent count as equal. See
  [Tolerance](https://docs.justcat.it/reference/tests/tolerance/).
- **`Maximum errors logged`** sets how many differences CAT collects and shows in the
  message. The default is one; the first difference ends the comparison.
- **`first contains second`**: every row of the second query must be in the first, and the
  first may hold more. The warehouse may keep order 1201; the full test only asks that
  nothing of the shop is missing. See
  [Contains](https://docs.justcat.it/reference/tests/expectations/contains/).
- **"No order is loaded twice"** is a test on the warehouse alone, a query that returns the
  duplicates with `set is empty`. It is the test that names the rerun.
- **"No order was loaded later than the night after it was placed"** also reads the
  warehouse alone, so it sees an order that came late and not one that never came. Nothing
  came late in this data; the test is here for the day something does.
- **`Tags`** say when a test runs: `after-every-load` for the cheap ones, `weekly` for the
  full one. `-i` (include tags) runs only the tests with that tag:
  `catcli run -p incremental-loads.cat.yaml -i after-every-load`.
- **`Suite`, `Test case` and `Name`** make the full name of a test,
  `[Incremental load].[Detailed].[No order is loaded twice]`, which is what the run prints.
  `Test case` is an optional level between the two.
- **`Description`** says what is wrong when the test fails. It is printed with the failure.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/), which loads CSV files into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Test incremental loads](https://docs.justcat.it/how-to-guides/test-patterns/test-incremental-loads/)
  in the documentation.
- [Compare data across systems](../compare-data-across-systems/): the same comparisons over
  all the data, from counts to full rows.
- [Failure message](https://docs.justcat.it/reference/tests/failure-message/): how to read
  the table of differences.
