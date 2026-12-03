# Starting project: YAML files

A complete small project that tests a YAML file: it reads a list out of the file and expects what the list should hold. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** yes.

**Run by us against a real system:** yes, the project is run as written; a YAML file is a file, not a system.

```
cd starting-projects/yaml
catcli run -p yaml.cat.yaml -l Error
```

```
😺 passed: 2     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/). `Provider` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## What you need

Nothing beyond CAT.

## What is in the project

[`yaml.cat.yaml`](yaml.cat.yaml) has one data source and two tests; [`categories.yaml`](categories.yaml) is the file they read, six invented product categories of the shop.

- **The data source** uses the provider `Yaml@1`. Its connection string is the path to the YAML file, relative to the project file.
- **The query is a path, not SQL.** `/Categories` is the list called `Categories` at the root of the file; the slashes lead from the root to the list, so a list deeper in the file is `/Structure/Departments`. Every item of the list is a row and its keys are the columns. The node at the end of the path has to be a list ([Yaml@1](https://docs.justcat.it/reference/data-sources/providers/yaml-1/)).
- **The categories file has categories** expects at least one row (`Expectation: set is not empty`, [set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)). It also shows that the file opens and holds the list.
- **The categories file holds six categories** expects an exact number of rows (`Expectation: set row count`, with `Expected row count: 6`, [set row count](https://docs.justcat.it/reference/tests/expectations/set-row-count/)). When the number is different, the test fails and says so: with `Expected row count: 7` it prints "The expected row count 7 did not match the actual row count 6."

`Yaml@1` hands every value over as text. When you want to compare against a few expected values, [entered data](https://docs.justcat.it/reference/tests/entered-data/) is the way to write them; `Yaml@1` also serves hardcoded data, lists of tests and lists of data sources, which the provider page shows.

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)).

## Make it yours

1. Change `Connection string` to your own YAML file, and the query to the path of the list you test.
2. Replace the tests with the first things you want to know about your file.

## Read more

- [Yaml@1](https://docs.justcat.it/reference/data-sources/providers/yaml-1/) in the documentation: the query paths, hardcoded data and the lists of definitions.
- [Testing patterns](../../testing-patterns/): what to test next; [find problems](../../testing-patterns/find-problems/) is the usual first shape.
- [Starting projects](../): the other technologies.
