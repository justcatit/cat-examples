# Starting project: MariaDB

A complete small project that tests MariaDB: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own MariaDB. Set the variables of the table below first.

**Run by us against a real system:** yes, against MariaDB 11 in a container, in a database with one table that has a primary key. Then with a second table that has none, to see the second test fail.

## What you need

- **Installed beyond CAT:** Nothing. The driver ships with CAT.
- **Where it runs:** Windows. On Linux the provider has no extra dependencies and is expected to work, but the documentation says it has not been tested there.
- **How you sign in:** a user name and a password. The [MySql@1](https://docs.justcat.it/reference/data-sources/providers/mysql-1/) page lists no other way in.

**How it differs from [MySQL](../mysql/):** MariaDB speaks the MySQL protocol, so the provider and the tests are the same; only the `Technology` label differs.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_MARIADB_SERVER` | The server's name or address. |
| `CAT_EXAMPLE_MARIADB_DATABASE` | The database to connect to. |
| `CAT_EXAMPLE_MARIADB_USER` | A user of the server. |
| `CAT_EXAMPLE_MARIADB_PASSWORD` | Its password. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_MARIADB_SERVER=...
$Env:CAT_EXAMPLE_MARIADB_SERVER = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/mariadb
catcli show -p mariadb.cat.yaml --tests
catcli run -p mariadb.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The connection answers]
[Structure].[No table is without a primary key]

2 tests
```

`run` prints one line of totals:

```
😺 passed: 2     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

## What is in the project

[`mariadb.cat.yaml`](mariadb.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: MySql@1` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: MariaDB` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `SELECT 'cat' AS answer` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **No table is without a primary key** checks that no table of the database is without a primary key, with `Expectation: set is empty` ([set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/)): the query returns the rows that break the rule, and the test passes when there are none. It reads the platform's own catalog, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are SQL in the dialect of MariaDB.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [MySql@1](https://docs.justcat.it/reference/data-sources/providers/mysql-1/) in the documentation: the connection string, the settings and the limitations.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
