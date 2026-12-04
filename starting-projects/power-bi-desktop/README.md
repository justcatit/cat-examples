# Starting project: Power BI Desktop

A complete small project that tests Power BI Desktop: a connectivity test and one realistic test, written for the platform's own catalog. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** no, it connects to your own Power BI Desktop. Set the variables of the table below first.

**Run by us against a real system:** no, only opened: `catcli show -p power-bi-desktop.cat.yaml --tests` exits 0 with no variable set.

## What you need

- **Installed beyond CAT:** Power BI Desktop, installed on the machine where CAT runs, with the file open. No driver.
- **Prerequisites:** Windows only: Microsoft does not support Power BI Desktop on Linux. The file must be open while the tests run.
- **How you sign in:** none: CAT finds the model Power BI Desktop runs on this machine.

The one value you must supply is an environment variable:

| Variable | What to put there |
|---|---|
| `CAT_EXAMPLE_POWERBI_DESKTOP_FILE` | The name of the file open in Power BI Desktop, without `.pbix` or `.pbip`: the name its window title shows. |

Set it in PowerShell:

```
$Env:CAT_EXAMPLE_POWERBI_DESKTOP_FILE = '...'
```

[Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/) shows how to keep it for good. A variable that is not set is not replaced: the text `%NAME%` stays in the connection string and the connection fails.

```
cd starting-projects/power-bi-desktop
catcli show -p power-bi-desktop.cat.yaml --tests
catcli run -p power-bi-desktop.cat.yaml -l Error
```

`-p` names the project file. `show --tests` lists the tests without running them and needs no variable, so it tells you the project opens. `run` runs them. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [show](https://docs.justcat.it/reference/cat-cli/show/) and [run](https://docs.justcat.it/reference/cat-cli/run/).

`show --tests` prints:

```
[Connectivity].[The connection answers]
[Structure].[The model has at least one table]

2 tests
```

What `run` prints depends on your system, so no totals are shown here: we did not run this project against Power BI Desktop. When it connects, each test ends as Passed, Failed or Error; [Results](https://docs.justcat.it/reference/tests/results/) says what each means.

Power BI Desktop runs on Windows only; on Linux and macOS the project opens (`show`) and cannot run. It works with whatever model you have open in Power BI Desktop; a ready model to try it on is the shop's Power BI project of this repository, [`data/power-bi/`](../../data/power-bi/): open `Shop.pbip` in Power BI Desktop.

## What is in the project

[`power-bi-desktop.cat.yaml`](power-bi-desktop.cat.yaml) has one data source and two tests.

- **The data source** says how CAT connects. `Provider: PowerBI@2` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: PowerBIDesktop` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)). `Connection string` is the name of the open file, with every value taken from the variables above through `%NAME%` ([environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)).
- **The connection answers** is the connectivity test: `EVALUATE ROW("answer", "cat")` asks for no table of yours, so it passes as soon as the connection works. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The model has at least one table** checks that the model has at least one table, with `Expectation: set is not empty`. It reads the platform's own catalog, so it needs none of your tables.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)). The queries are DAX, the query language of tabular models; this one uses `INFO.TABLES()`, a DAX function that lists the tables of the model. It needs a recent engine, and like the other `INFO` functions it needs admin rights on the model ([INFO functions](https://learn.microsoft.com/en-us/dax/info-functions-dax)): an account that may only read gets an error, not a failed test.

## Make it yours

1. Set the variables to your own system, or write the connection string you need in their place.
2. Keep the connectivity test.
3. Replace the second test with a test on one of your own tables. [Testing patterns](../../testing-patterns/) shows what to test; [find problems](../../testing-patterns/find-problems/) is the usual first shape.

## Read more

- [PowerBI@2](https://docs.justcat.it/reference/data-sources/providers/powerbi-2/) in the documentation: the connection string, the settings and the limitations.
- [Test a Power BI Desktop file](https://docs.justcat.it/how-to-guides/data-platforms/power-bi/test-a-power-bi-desktop-file/): the same platform, step by step.
- [Starting projects](../): the other technologies.
- [Several technologies in one project](../several-technologies/).
