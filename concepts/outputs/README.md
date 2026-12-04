# Concept: outputs

Where the results of a run go. Without outputs a run leaves the console and the log. With
them, every test is written down with its result, its message and its timing, and with the
whole definition that produced it, so the output can be read without the project file: as
files for people and tools, and as a table that keeps the history of every run.

**Needs the Team or Enterprise plan.** On the Starter plan CAT refuses to open a project
that has an output, so the other examples of this repository have no output, or have it commented out. The
example was run here with an Enterprise key, not as a Team user. What each plan includes:
[compare plans](https://docs.justcat.it/compare-plans/).

**Runs after a clone:** no, only on a plan with outputs. Then yes, no edit is needed. Run it
from this folder, twice, the second time with another window of dates:

```
cd concepts/outputs
catcli run -p outputs.cat.yaml
ORDERS_FROM=2026-02-01 ORDERS_TO=2026-02-28 catcli run -p outputs.cat.yaml
```

In PowerShell set the variables first, with `$Env:ORDERS_FROM = '2026-02-01'` and `$Env:ORDERS_TO = '2026-02-28'`,
and remove them after with `Remove-Item Env:ORDERS_FROM, Env:ORDERS_TO`. The variables move the window of the
last test, see [environment variables](../environment-variables/); the point is that the two
runs differ, so that the history has something to show. The first run:

```
😺 passed: 3     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

and the second:

```
😺 passed: 2     😿 failed: 3     🙀 error: 0     🐱 inconclusive: 0
```

Two of the five tests fail in both runs on purpose, because the shop data has flaws
planted in it (customer 42 has no e-mail address, order 1089 has the status `shiped`); the
third fails in the second run only, because February has more cancelled orders than the test
allows.

## What the run writes

The `Output` key of the project file is a list, one item per output:

```yaml
Output:
- Format: json
  File: TestResults/latest.json
- Database: History
  Table: main.cat_test_result
```

An item with `Format` is a file; `Database` and `Table` is a table. A project may have any number
of them, of both kinds. All of the settings are on
[output settings](https://docs.justcat.it/reference/outputs/settings/).

| Output | Written | What it is for |
|---|---|---|
| [`json`](https://docs.justcat.it/reference/outputs/json/) | once, after the last test | scripts and further automation in any language |
| [`yaml`](https://docs.justcat.it/reference/outputs/yaml/) | once, after the last test | the same data as JSON, easier to read by eye |
| [`xlsx`](https://docs.justcat.it/reference/outputs/xlsx/) | once, after the last test | sharing the results with people |
| [`junit`](https://docs.justcat.it/reference/outputs/junit/) | once, after the last test | the test report of Azure DevOps, GitLab, GitHub Actions or Jenkins |
| [`trx`](https://docs.justcat.it/reference/outputs/trx/) | once, after the last test | the test report of Azure DevOps and Visual Studio |
| [a table of a DuckDB file](https://docs.justcat.it/reference/outputs/duckdb/) | one row per test, as each test finishes | history and reports on top of the results |

`catcli run -n` skips every output for one run. The five files are in `TestResults/`, next to
the project file. `File` is relative to the project file and a folder that does not exist is
created. `{timestamp}` in a name is replaced with the time of the run, so that every run
makes a file of its own; without it every run overwrites the file, which is what a "latest
results" file wants. The folder is listed in this example's [`.gitignore`](.gitignore), with the
DuckDB file: results are not committed.

Other databases, SQL Server, PostgreSQL and Oracle, take the same two lines, `Database` and
`Table`, with their own provider on the data source; a stored procedure can be called instead of
inserting. See [database outputs](https://docs.justcat.it/reference/outputs/database-outputs/).

## The history in a table

```yaml
Data sources:
- Name: History
  Provider: DuckDB@1
  Technology: DuckDB
  Connection string: DataSource=history.duckdb

Output:
- Database: History
  Table: main.cat_test_result
```

`Provider` is what CAT uses to read and write the data, and `@1` is its version, see
[providers](https://docs.justcat.it/reference/data-sources/providers/overview/) and
[what a provider is](https://docs.justcat.it/reference/data-sources/providers/introduction/).
`Technology` is only the label CAT Studio shows for the data source, see
[technologies](https://docs.justcat.it/reference/data-sources/technologies/). The output
names the data source it writes through; it is `DuckDB@1`, and it must not carry
`access_mode=READ_ONLY`, because it has to write. CAT creates the file and the table
when they do not exist, `main.cat_test_result`, with a column for each property of a result:
its full name, `test_result`, `started_on`, `raw_message`, the queries, the expectation and
more. The columns are on [outputs properties](https://docs.justcat.it/reference/outputs/properties/).
Every row of one run has the same `execution_guid`, and `project` is the name of the project file
without its extension, so several projects can write to one table.

**Run from this folder.** A relative `DataSource` of `DuckDB@1` is resolved against the folder CAT is
started in, not against the project file. DuckDB locks the file: one process at a time
writes it, and while one does, no other process can read it.
See [DuckDB output](https://docs.justcat.it/reference/outputs/duckdb/).

After the two runs the file holds ten rows. Questions about the past are a `SELECT`. Any DuckDB client reads the file when
no CAT run is writing it, for example the command line, `duckdb history.duckdb`, or Python (`pip install duckdb`).
The runs:

```sql
SELECT min(started_on)::TIMESTAMP(0) AS started_on,
       count(*) AS tests,
       count(*) FILTER (WHERE test_result = 'Passed') AS passed,
       count(*) FILTER (WHERE test_result = 'Failed') AS failed
FROM main.cat_test_result
GROUP BY execution_guid
ORDER BY started_on;
```

```
┌─────────────────────┬───────┬────────┬────────┐
│     started_on      │ tests │ passed │ failed │
├─────────────────────┼───────┼────────┼────────┤
│ 2026-12-03 15:43:34 │     5 │      3 │      2 │
│ 2026-12-03 15:43:42 │     5 │      2 │      3 │
└─────────────────────┴───────┴────────┴────────┘
```

Yours show the time of your runs. What each test did, run after run:

```sql
SELECT full_name, string_agg(test_result, ' > ' ORDER BY started_on) AS results
FROM main.cat_test_result
GROUP BY full_name
ORDER BY full_name;
```

```
┌────────────────────────────────────────────────────────────────────────────────┬─────────────────┐
│                                   full_name                                    │     results     │
├────────────────────────────────────────────────────────────────────────────────┼─────────────────┤
│ [Business rules].[No payment is higher than its order]                         │ Passed > Passed │
│ [Business rules].[Orders in the window are not cancelled more than 15 percent] │ Passed > Failed │
│ [Completeness].[Every customer has an e-mail address]                          │ Failed > Failed │
│ [Smoke].[The shop has orders]                                                  │ Passed > Passed │
│ [Validity].[Every order status is a known one]                                 │ Failed > Failed │
└────────────────────────────────────────────────────────────────────────────────┴─────────────────┘
```

(Both results are real, shortened: DuckDB prints the type of every column under its name, and those
lines are left out.) More queries, a dashboard and an alert are on
[track test results over time](https://docs.justcat.it/how-to-guides/organize-and-run-tests/track-test-results-over-time/).

## The history, tested by CAT

The history can be tested like any other data. [`history.cat.yaml`](history.cat.yaml) has a
`DuckDB@1` data source on the file, opened with `access_mode=READ_ONLY` so that a test cannot
change it, and two tests that expect no row to break a rule about the past. It has no output,
so it opens on any plan; it needs the history file that the two runs above wrote, and runs
from this folder:

```
catcli run -p history.cat.yaml -l Error
```

```
😺 passed: 0     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

Both fail. "The last run is not worse than the one before" shows the two runs:

```
┌────────────────────┬────────────────┬────────────────────┬────────────────────┐
│last_run            │last_not_passed │previous_run        │previous_not_passed │
╞════════════════════╪════════════════╪════════════════════╪════════════════════╡
│12/03/2026 15:43:42 │3               │12/03/2026 15:43:34 │2                   │
└────────────────────┴────────────────┴────────────────────┴────────────────────┘
```

(The time is printed the American way, month first: 3 December 2026.)

"No test fails in two runs in a row" shows the two that do, and says that it scanned the
whole set, as `Log number of errors: true` is set on it:

```
No row was expected, but exactly 2 rows exist.

┌──────────────────────────────────────────────────────┬────────────────┐
│full_name                                             │runs_not_passed │
╞══════════════════════════════════════════════════════╪════════════════╡
│[Completeness].[Every customer has an e-mail address] │2               │
│[Validity].[Every order status is a known one]        │2               │
└──────────────────────────────────────────────────────┴────────────────┘

CAT scanned the entire set. There are no additional rows.
```

(In both, the line `Maximum errors logged setting ...` and the queries that CAT prints under the
table are left out.) To start the history over, delete `history.duckdb`.

## Read more

- [Outputs: introduction](https://docs.justcat.it/reference/outputs/introduction/) and [overview](https://docs.justcat.it/reference/outputs/overview/)
- [Output settings](https://docs.justcat.it/reference/outputs/settings/)
- [Track test results over time](https://docs.justcat.it/how-to-guides/organize-and-run-tests/track-test-results-over-time/)
- [Environment variables](../environment-variables/): the window of dates of the last test.
