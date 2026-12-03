# Starting project: MS Fabric Semantic Model

A complete small project that tests MS Fabric Semantic Model: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own MS Fabric Semantic Model. Set the variables of the table below first.

**Run by us against a real system:** no, only opened: `catcli show -p ms-fabric-semantic-model.cat.yaml --tests` exits 0 with no variable set.

## What you need

- **Installed beyond CAT:** Nothing. The driver ships with CAT.
- **Prerequisites:** A workspace is reached through its XMLA endpoint, which needs a Fabric capacity.
- **How you sign in:** a service principal. Other ways, on the [Dax@2](https://docs.justcat.it/reference/data-sources/providers/dax-2/) page: the Microsoft sign-in prompt: leave `User ID` and `Password` empty.

**How it differs from [Power BI Semantic Model](../power-bi-semantic-model/):** A Fabric workspace is reached through the same kind of XMLA endpoint, so the project is the same; only the `Technology` label differs.

Every value you must supply is an environment variable, so no host name and no secret is written in the project file:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_FABRIC_XMLA_ENDPOINT` | The Fabric workspace's XMLA endpoint, `powerbi://api.powerbi.com/v1.0/<organization>/<workspace>`. |
| `CAT_EXAMPLE_FABRIC_MODEL` | The name of the semantic model in that workspace. |
| `CAT_EXAMPLE_FABRIC_CLIENT_ID` | The service principal, written `app:<application id>@<tenant id>`, that has access to the workspace. |
| `CAT_EXAMPLE_FABRIC_CLIENT_SECRET` | Its secret. |

Set them in your shell, for example (bash on Linux and macOS, then PowerShell on Windows):

```
export CAT_EXAMPLE_FABRIC_XMLA_ENDPOINT=...
$Env:CAT_EXAMPLE_FABRIC_XMLA_ENDPOINT = '...'
```

The same for the other variables. [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep them for good, and where a secret belongs, since a line typed in a shell stays in its history; [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/) shows the ways to connect with no secret in a variable at all. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/ms-fabric-semantic-model
catcli show -p ms-fabric-semantic-model.cat.yaml --tests
catcli run -p ms-fabric-semantic-model.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The connection answers]
[Structure].[The model has at least one table]

2 tests
```

What `run` prints depends on your system, so no totals are shown here: we did not run this project against MS Fabric Semantic Model. When it connects, each test ends as Passed, Failed or Error; [Results](https://docs.justcat.it/reference/tests/results/) says what each means.

## What is in the project

[`ms-fabric-semantic-model.cat.yaml`](ms-fabric-semantic-model.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: Dax@2` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: MsFabricSemanticModel` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is what the provider passes to its driver, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `EVALUATE ROW("answer", "cat")` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The model has at least one table** checks that the model has at least one table, with `Expectation: set is not empty`. It reads the platform's own catalog, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are DAX, the query language of tabular models; this one uses `INFO.TABLES()`, a DAX function that lists the tables of the model. It needs a recent engine, and like the other `INFO` functions it needs admin rights on the model ([INFO functions](https://learn.microsoft.com/en-us/dax/info-functions-dax)): an account that may only read gets an error, not a failed test.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [Dax@2](https://docs.justcat.it/reference/data-sources/providers/dax-2/) in the documentation: the connection string, the settings and the limitations.
- [Test MS Fabric](https://docs.justcat.it/how-to-guides/data-platforms/test-microsoft-fabric/): the same platform, step by step.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
