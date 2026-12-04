# Starting project: MS SQL Server

A complete small project that tests MS SQL Server: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own MS SQL Server. Set the variables of the table below first.

**Run by us against a real system:** yes, against SQL Server 2025 on a development machine, in a database with one table that has a primary key. Then with a second table that has none, to see the second test fail.

## What you need

- **Installed beyond CAT:** Nothing. The driver ships with CAT.
- **Where it runs:** Windows, Linux and macOS alike.
- **How you sign in:** a SQL Server login, a user name and a password. Other ways, on the [SqlServer@2](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) page: Windows authentication (`Integrated Security=SSPI`, in place of `User Id` and `Password`) and Microsoft Entra ID (`Authentication=Active Directory Interactive`, or a service principal).
- `TrustServerCertificate=true` accepts a server certificate the machine does not trust, as a local or self-signed server has. Remove it for a server with a certificate from a trusted authority.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_SQLSERVER_SERVER` | The server's name or address; add `,port` or `\instance` when needed. |
| `CAT_EXAMPLE_SQLSERVER_DATABASE` | The database to connect to. |
| `CAT_EXAMPLE_SQLSERVER_USER` | A SQL Server login. |
| `CAT_EXAMPLE_SQLSERVER_PASSWORD` | Its password. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_SQLSERVER_SERVER=...
$Env:CAT_EXAMPLE_SQLSERVER_SERVER = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/sql-server
catcli show -p sql-server.cat.yaml --tests
catcli run -p sql-server.cat.yaml -l Error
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

With a table `log_lines` that has no primary key, the second test fails and `-l Error` prints its rows. Shortened here to the part that matters:

```
[Structure].[No table is without a primary key] - details:
No row was expected, but at least 1 row exists.

┌────────────┬───────────┐
│schema_name │table_name │
╞════════════╪═══════════╡
│dbo         │log_lines  │
└────────────┴───────────┘

CAT did NOT scan the entire set. There may be additional rows.
```

A failure message shows one offending row unless the test asks for more; CAT then says it did not scan the entire set. [Failure message](https://docs.justcat.it/reference/tests/failure-message/) says how to show more.

## What is in the project

[`sql-server.cat.yaml`](sql-server.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: SqlServer@2` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: SqlServer` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `SELECT 'cat' AS answer` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **No table is without a primary key** checks that no table of the database is without a primary key, with `Expectation: set is empty` ([set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/)): the query returns the rows that break the rule, and the test passes when there are none. It reads the platform's own catalog, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are SQL in the dialect of MS SQL Server.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [SqlServer@2](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) in the documentation: the connection string, the settings and the limitations.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
