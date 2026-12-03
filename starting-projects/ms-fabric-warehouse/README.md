# Starting project: MS Fabric Warehouse

A complete small project that tests MS Fabric Warehouse: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own MS Fabric Warehouse. Set the variables of the table below first.

**Run by us against a real system:** no, only opened: `catcli show -p ms-fabric-warehouse.cat.yaml --tests` exits 0 with no variable set. The same provider ran a project of this shape against [MS SQL Server](../sql-server/).

## What you need

- **Installed beyond CAT:** Nothing. The driver ships with CAT.
- **Where it runs:** Windows, Linux and macOS alike.
- **How you sign in:** a Microsoft Entra ID service principal; SQL logins do not exist in Fabric. Other ways, on the [SqlServer@2](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) page: your own account, interactively (`Authentication=Active Directory Interactive` and no user or password).

**How it differs from [MS SQL Server](../sql-server/):** Fabric accepts only Microsoft Entra ID, and the catalog test uses the `INFORMATION_SCHEMA` views.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_FABRIC_WAREHOUSE_SERVER` | The SQL connection string of the warehouse: in Fabric, open the item, then Settings, then *SQL connection string*. It is a server name. |
| `CAT_EXAMPLE_FABRIC_WAREHOUSE_DATABASE` | The name of the warehouse. Without it you land in `master`. |
| `CAT_EXAMPLE_FABRIC_WAREHOUSE_CLIENT_ID` | The application id of a service principal that has access to the item. |
| `CAT_EXAMPLE_FABRIC_WAREHOUSE_CLIENT_SECRET` | The service principal's secret. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_FABRIC_WAREHOUSE_SERVER=...
$Env:CAT_EXAMPLE_FABRIC_WAREHOUSE_SERVER = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/ms-fabric-warehouse
catcli show -p ms-fabric-warehouse.cat.yaml --tests
catcli run -p ms-fabric-warehouse.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The connection answers]
[Structure].[The database has at least one table]

2 tests
```

What `run` prints depends on your system, so no totals are shown here: we did not run this project against MS Fabric Warehouse. When it connects, each test ends as Passed, Failed or Error; [Results](https://docs.justcat.it/reference/tests/results/) says what each means.

## What is in the project

[`ms-fabric-warehouse.cat.yaml`](ms-fabric-warehouse.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: SqlServer@2` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: MsFabricWarehouse` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `SELECT 'cat' AS answer` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The database has at least one table** checks that the database has at least one table, with `Expectation: set is not empty`. It reads the platform's own catalog, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are SQL in the dialect of MS Fabric Warehouse.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [SqlServer@2](https://docs.justcat.it/reference/data-sources/providers/sqlserver-2/) in the documentation: the connection string, the settings and the limitations.
- [Test MS Fabric](https://docs.justcat.it/how-to-guides/data-platforms/test-microsoft-fabric/): the same platform, step by step.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
