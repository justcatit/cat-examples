# Testing pattern: find the rows that break a rule

Most data tests have one shape. You write the rule as the query that returns the rows
breaking it, and you expect that nothing comes back:

```yaml
- Name: Every order belongs to a customer
  Data source: Shop
  Query: |
    SELECT o.order_id, o.customer_id, o.order_date
    FROM "Shop"."orders" AS o
    LEFT JOIN "Shop"."customers" AS c ON c.customer_id = o.customer_id
    WHERE c.customer_id IS NULL
  Expectation: set is empty
```

When the test fails, the rows the query returned are the failure message. You learn which
rows are wrong, not only that something is.

**Runs after a clone:** yes. Six of the ten tests fail, on purpose: the
[shop data](../../data/) has six flaws planted in it.

```
cd testing-patterns/find-problems
catcli run -p find-problems.cat.yaml -l Error
```

```
😺 passed: 4     😿 failed: 6     🙀 error: 0     🐱 inconclusive: 0
```

## What the tests find

| Test | Result | What it found |
|---|---|---|
| Every order belongs to a customer | Failed | Order 1018 belongs to customer 999, who does not exist |
| Every order line belongs to an order | Passed | |
| No two customers share an e-mail address | Failed | Customers 12 and 31 have the same address |
| An order id appears once | Passed | |
| Every customer has an e-mail address | Failed | Customer 42 has none |
| Quantities are positive | Failed | Order 1024 has a line with quantity -2 |
| No order is dated in the future | Passed | |
| Every order status is a known one | Failed | Order 1089 has the status `shiped` |
| An order total is the sum of its lines | Failed | Orders 1024 and 1141 |
| No payment is higher than its order | Passed | |

Six flaws and six failed tests, but not one each. The negative quantity on order 1024
breaks "Quantities are positive", and it also makes the lines of that order add up to less
than its total, so it shows in "An order total is the sum of its lines" beside order 1141.

A failure message shows one offending row unless the test asks for more (see below); the
table above says what is wrong in the data, not how many rows each message prints. CAT
stops reading when the message is full and then says "at least 1 row exists"; when all the
offending rows fit, it has read the whole set and says "exactly".

With `-l Error`, a failed test prints its rows as it finishes. Shortened here to the part
that matters:

```
[Business rules].[An order total is the sum of its lines] - details:
No row was expected, but exactly 2 rows exist.

┌─────────┬──────┬─────────────┐
│order_id │total │sum_of_lines │
╞═════════╪══════╪═════════════╡
│1024     │94.9  │30.4         │
│1141     │77.3  │67.3         │
└─────────┴──────┴─────────────┘

CAT scanned the entire set. There are no additional rows.
```

## What to look at in the project file

[`find-problems.cat.yaml`](find-problems.cat.yaml) groups the tests by the kind of rule:
orphans, duplicates, missing values, values out of range, a code that is not on the list, a
rule across two tables.

- **Select the columns you want to read in the message.** The query for the orphan order
  returns the order id, the customer id and the date, not `SELECT *`.
- **`Description` says what is wrong when the test fails**, in words somebody outside the
  data team understands. It is printed with the failure.
- **`Maximum errors logged`** sets how many offending rows the message shows; the default
  is one. **`Log number of errors: true`** makes CAT count them all. The test on order
  totals uses both.
- **`Tags`** let you run a part of the suite. `-i` (include tags) runs only the tests that
  carry the tag: `catcli run -p find-problems.cat.yaml -i validity`.
- **`Suite` and `Name`** make the full name of a test, `[Validity].[Quantities are positive]`,
  which is what the run prints. `Suite` is optional.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/), which loads CSV files into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Find problems with "set is empty"](https://docs.justcat.it/how-to-guides/test-patterns/find-problems-with-set-is-empty/)
  in the documentation.
- [Failure message](https://docs.justcat.it/reference/tests/failure-message/): what a failed
  test prints and how to shape it.
- [Generate tests from metadata](../../concepts/generate-tests-from-metadata/): write a rule
  once and run it for every table.
