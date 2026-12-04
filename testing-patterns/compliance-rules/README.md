# Testing pattern: compliance rules

A rule with a legal deadline is a data rule like any other: this person must be gone from
every file, this column must be masked, nothing may be kept longer than the law allows. You
write it as the query that returns the rows breaking it, and you expect that nothing comes
back (shortened here; the project file has the whole test):

```yaml
- Suite: Personal data
  Name: E-mail addresses in the analytics export are masked
  Data source: Compliance
  Query: |
    SELECT customer_id, email
    FROM "Compliance"."analytics_export"
    WHERE email IS NOT NULL AND email NOT LIKE '_***@%'
  Expectation: set is empty
  Maximum errors logged: 0
  Log number of errors: true
```

One thing is different from other rules. When a test fails, its message prints the rows the
query returned, and here those rows are the personal data the rule protects. The message
must not become a new copy of it. The project shows the two ways to keep it out.

**Runs after a clone:** yes. Three of the six tests fail, on purpose: the
[data](../../data/) has three compliance flaws planted in it. The three retention tests
depend on today's date, see below.

```
cd testing-patterns/compliance-rules
catcli run -p compliance-rules.cat.yaml -l Error
```

```
😺 passed: 3     😿 failed: 3     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that every test that did
not pass prints its details; see [run](https://docs.justcat.it/reference/cat-cli/run/).

## What the tests find

| Test | Result | What it found |
|---|---|---|
| No erased customer is left in any file | Failed | Customer 23 asked to be erased, the request is marked as done, and the customer is still in three files |
| Every erasure request was completed within a month | Passed | |
| E-mail addresses in the analytics export are masked | Failed | One address went out unmasked; the message does not say which |
| erasure_requests keeps nothing older than 3 years | Failed | Request 1 was completed on 20 October 2022 |
| orders keeps nothing older than 10 years | Passed | |
| payments keeps nothing older than 10 years | Passed | |

The periods here (a month to complete a request, three and ten years of retention) are
made up for the example. Your own come from your lawyers, not from this file.

The retention tests compare with today's date. Request 1 was completed on 20 October 2022,
so its test fails on every day from 21 October 2025 on. The other two pass until the oldest
order (6 January 2026) and the oldest payment (8 January 2026) are more than ten years old,
in January 2036.

## Keeping the data out of the message

**A query that returns only keys.** "No erased customer is left in any file" returns the
name of the file and the customer id, nothing else. The message says where to look and holds
no name and no address. An id still points to a person; whether it may appear in a log is
for you to decide, and the second way is there for when it may not:

```
[Personal data].[Erasure].[No erased customer is left in any file] - details:
No row was expected, but exactly 3 rows exist.
If the logs should not contain any data, set MaximumErrorsLogged to 0.

┌─────────────────────┬────────────┐
│file                 │customer_id │
╞═════════════════════╪════════════╡
│analytics_export.csv │23          │
│customers.csv        │23          │
│dim_customer.csv     │23          │
└─────────────────────┴────────────┘

CAT scanned the entire set. There are no additional rows.
```

**`Maximum errors logged: 0`.** When even the key is too much, or the query cannot do
without the personal columns, no row goes to the message at all. With
**`Log number of errors: true`** CAT still reads the whole set and says how many rows broke
the rule:

```
[Personal data].[Masking].[E-mail addresses in the analytics export are masked] - details:
No row was expected, but exactly 1 row exists.
MaximumErrorsLogged setting is set to 0. To see actual data in the error message, set it to value between 1 and 50.
CAT scanned the entire set. There are no additional rows.
```

Both samples are shortened to the message itself; the run also prints the description and
the query. The person who reads the message finds the row by running the query, with the
access they have to the data.

## What to look at in the project file

[`compliance-rules.cat.yaml`](compliance-rules.cat.yaml) reads three data sources: the
shop, the warehouse, and [`data/compliance`](../../data/compliance/) with the erasure
requests, the customers as sent to an analytics agency, and the retention periods.

- **One query across several files.** The erasure test joins the requests with three files
  of customers. CAT loads CSV files into one in-memory DuckDB database, so the query of a
  test may read any file-based data source of the project, not only the one in its
  `Data source` property.
- **`Maximum errors logged`** sets how many offending rows the message shows; the default
  is one. `0` shows none. See
  [Failure message](https://docs.justcat.it/reference/tests/failure-message/).
- **Retention from a list.** The query `Retention periods` reads `retention.csv`: a table,
  its date column and how many years it is kept. The test that names it in `Metadata` is a
  template: CAT makes one test from it per row, and puts the row's values where the test
  says `%TABLE_NAME%`, `%DATE_COLUMN%`, `%KEEP_YEARS%`, even in `Data source`. A new
  retention rule is a new row in the file, not a new test. See
  [Templates](https://docs.justcat.it/reference/tests/templates/).
- **`Description`** says what is wrong when the test fails, in words the person who owns
  the rule understands. It is printed with the failure.
- **`Tags`** say who owns a rule and how urgent it is: `owner-legal`, `priority-high`.
  `-i` (include tags) runs only the tests with that tag:
  `catcli run -p compliance-rules.cat.yaml -i priority-high`.
- **`Suite`, `Test case` and `Name`** make the full name of a test,
  `[Personal data].[Erasure].[No erased customer is left in any file]`, which is what the
  run prints. `Test case` is optional; the retention tests have none.
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Csv@2`](https://docs.justcat.it/reference/data-sources/providers/csv-2/), which loads CSV files into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Read more

- [Test compliance rules](https://docs.justcat.it/how-to-guides/test-patterns/test-compliance-rules/)
  in the documentation.
- [Set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/): the
  expectation of every test here.
- [Find problems](../find-problems/): the same shape for rules without a deadline.
