# Starting project: ClickHouse

A complete small project that tests ClickHouse: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own ClickHouse. Set the variables of the table below first.

**Run by us against a real system:** yes, against a ClickHouse server in a container (the `latest` image of 3 December 2026), with one table in the `default` database. Then with the table dropped, to see the second test fail.

## What you need

- **Installed beyond CAT:** Nothing. The driver ships with CAT.
- **Where it runs:** Windows. On Linux the provider has no extra dependencies and is expected to work, but the documentation says it has not been tested there.
- **How you sign in:** a user name and a password. The [ClickHouse@1](https://docs.justcat.it/reference/data-sources/providers/clickhouse-1/) page lists no other way in.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_CLICKHOUSE_HOST` | The server's name or address. |
| `CAT_EXAMPLE_CLICKHOUSE_PROTOCOL` | `http` or `https`; the client talks to the server's HTTP interface. |
| `CAT_EXAMPLE_CLICKHOUSE_PORT` | `8123` for `http` and `8443` for `https`, unless your server says otherwise. |
| `CAT_EXAMPLE_CLICKHOUSE_DATABASE` | The database to connect to; `default` is the one a new server has. |
| `CAT_EXAMPLE_CLICKHOUSE_USER` | A user of the server. |
| `CAT_EXAMPLE_CLICKHOUSE_PASSWORD` | Its password. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_CLICKHOUSE_HOST=...
$Env:CAT_EXAMPLE_CLICKHOUSE_HOST = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/clickhouse
catcli show -p clickhouse.cat.yaml --tests
catcli run -p clickhouse.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The connection answers]
[Structure].[The database has at least one table]

2 tests
```

`run` prints one line of totals:

```
😺 passed: 2     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

With a database without a table, the second test fails and `-l Error` prints its rows. Shortened here to the part that matters:

```
[Structure].[The database has at least one table] - details:
At least one row was expected but the query didn't return any results.
```

## What is in the project

[`clickhouse.cat.yaml`](clickhouse.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: ClickHouse@1` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: ClickHouse` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `SELECT 'cat' AS answer` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The database has at least one table** checks that the database has at least one table, with `Expectation: set is not empty`. It reads the platform's own catalog, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are SQL in the dialect of ClickHouse.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [ClickHouse@1](https://docs.justcat.it/reference/data-sources/providers/clickhouse-1/) in the documentation: the connection string, the settings and the limitations.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
