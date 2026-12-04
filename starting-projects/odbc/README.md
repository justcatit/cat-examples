# Starting project: ODBC

A complete small project that tests ODBC: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own ODBC. Set the variables of the table below first.

**Run by us against a real system:** no, only opened: `catcli show -p odbc.cat.yaml --tests` exits 0 with no variable set.

## What you need

- **Installed beyond CAT:** The ODBC driver of the system you connect to, 64-bit, and an ODBC entry for it, 64-bit too. Nothing for CAT itself.
- **Prerequisites:** Windows only today, as the provider page says.
- **How you sign in:** a DSN, an ODBC entry that holds everything but the credentials. Other ways, on the [Odbc@1](https://docs.justcat.it/reference/data-sources/providers/odbc-1/) page: a DSN-less string that names the driver (`Driver=...;Host=...`), which the provider page shows with a Databricks example.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_ODBC_DSN` | The name of a 64-bit ODBC entry configured on the machine. |
| `CAT_EXAMPLE_ODBC_USER` | A user of the system behind the driver; leave the variable out and delete `Uid` from the string when the entry holds the credentials. |
| `CAT_EXAMPLE_ODBC_PASSWORD` | Its password. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_ODBC_DSN=...
$Env:CAT_EXAMPLE_ODBC_DSN = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/odbc
catcli show -p odbc.cat.yaml --tests
catcli run -p odbc.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The connection answers]
[Structure].[The database has at least one table]

2 tests
```

What `run` prints depends on your system, so no totals are shown here: we did not run this project against ODBC. When it connects, each test ends as Passed, Failed or Error; [Results](https://docs.justcat.it/reference/tests/results/) says what each means.

## What is in the project

[`odbc.cat.yaml`](odbc.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: Odbc@1` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: Odbc` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `SELECT 'cat' AS answer` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The database has at least one table** checks that the database has at least one table, with `Expectation: set is not empty`. It reads the platform's own catalog, so it needs none of your tables.
- The queries must be in the dialect of the system behind the driver. The two here are the most common forms; a system without `information_schema` or without a `SELECT` that has no `FROM` needs them rewritten.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are SQL in the dialect of the system behind the driver.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [Odbc@1](https://docs.justcat.it/reference/data-sources/providers/odbc-1/) in the documentation: the connection string, the settings and the limitations.
- [Test Databricks through ODBC](https://docs.justcat.it/how-to-guides/data-platforms/test-databricks-odbc/): the same platform, step by step.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
