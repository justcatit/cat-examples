# Starting project: Dataverse

A complete small project that tests Dataverse: a connectivity test and one realistic test, written on tables every environment has. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own Dataverse. Set the variables of the table below first.

**Run by us against a real system:** no, only opened: `catcli show -p dataverse.cat.yaml --tests` exits 0 with no variable set. The same provider ran a project of this shape against [MS SQL Server](../sql-server/).

## What you need

- **Installed beyond CAT:** Nothing. The driver ships with CAT.
- **Prerequisites:** The environment's TDS endpoint is enabled (it is by default; an administrator may have turned it off), and outbound TCP port 1433 (or 5558) is open from the machine that runs CAT.
- **How you sign in:** a Microsoft Entra ID service principal; SQL and Windows authentication are rejected. Other ways, on the [SqlServer@2](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) page: your own account, interactively (`Authentication=Active Directory Interactive` and no user or password).

**How it differs from [MS SQL Server](../sql-server/):** Dataverse is reached through its read-only TDS endpoint, which speaks a subset of T-SQL, so both tests ask for standard tables (`systemuser`, `account`) and not for the system views.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_DATAVERSE_SERVER` | The environment's URL without `https://`, ending in `.dynamics.com`; the server is the only thing to name, there is no database. If only port 5558 is open, add `,5558`. |
| `CAT_EXAMPLE_DATAVERSE_CLIENT_ID` | The application id of a service principal that has access to the environment. |
| `CAT_EXAMPLE_DATAVERSE_CLIENT_SECRET` | The service principal's secret. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_DATAVERSE_SERVER=...
$Env:CAT_EXAMPLE_DATAVERSE_SERVER = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/dataverse
catcli show -p dataverse.cat.yaml --tests
catcli run -p dataverse.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The environment answers]
[Structure].[Every active account has an owner]

2 tests
```

What `run` prints depends on your system, so no totals are shown here: we did not run this project against Dataverse. When it connects, each test ends as Passed, Failed or Error; [Results](https://docs.justcat.it/reference/tests/results/) says what each means.

## What is in the project

[`dataverse.cat.yaml`](dataverse.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: SqlServer@2` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: Dataverse` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The environment answers** is the connectivity test: `SELECT TOP 1 systemuserid FROM systemuser` reads one row of `systemuser`, a standard table every environment has, so it passes as soon as the endpoint answers. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **Every active account has an owner** checks that every active account has an owner, with `Expectation: set is empty` ([set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/)): the query returns the rows that break the rule, and the test passes when there are none. It reads standard tables every environment has, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are SQL in the dialect of the TDS endpoint, a subset of T-SQL.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [SqlServer@2](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) in the documentation: the connection string, the settings and the limitations.
- [Test Dataverse](https://docs.justcat.it/how-to-guides/data-platforms/test-dataverse/): the same platform, step by step.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
