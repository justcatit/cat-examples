# Concept: organize tests

The same nine tests, kept in one file and then split over several, and the ways to run a part
of them: by tag, by name, by what is wrong or right with them.

**Runs after a clone:** yes. All nine tests pass, in both projects: this example is about how
tests are kept and selected, not about what they find.

```
cd concepts/organize-tests
catcli run -p one-file.cat.yaml
catcli run -p several-files.cat.yaml
```

Both print the same totals:

```
😺 passed: 9     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

`-p` names the project file. A project reads the files of a folder as tables through the data
source `Shop`; its `Provider: Csv@2` is what CAT uses to read CSV files (`@2` is its version, see
[providers](https://docs.justcat.it/reference/data-sources/providers/overview/) and
[what a provider is](https://docs.justcat.it/reference/data-sources/providers/introduction/)),
and `Technology: Csv` is only the label CAT Studio shows (see
[technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## One file

[`one-file.cat.yaml`](one-file.cat.yaml) holds the data source and all nine tests. It is the
way to start, and enough while the whole project fits on a few screens.

## Several files

[`several-files.cat.yaml`](several-files.cat.yaml) holds the data source and a list of the
files to read the tests from:

```yaml
Get list of tests from:
- Name: Orders
  Provider: Yaml@1
  Connection string: tests/orders.yaml
  Query: /Tests
```

[`tests/orders.yaml`](tests/orders.yaml), [`tests/customers.yaml`](tests/customers.yaml)
and [`tests/payments.yaml`](tests/payments.yaml) each have a `Tests:` list, the same keys the
project file would have. `Yaml@1` is the provider that reads YAML files, `Connection string`
is the path of the file, relative to the project file, and `Query` is the node to read. A new
area of tests is a new file and one more entry in the list. Split a project when the file
is long, when more people change it and meet in the same lines, or when areas have owners.
A test is the same wherever it is kept; the mechanism is called
[lists](https://docs.justcat.it/reference/project-file/lists/), and the page
[organize a growing test base](https://docs.justcat.it/how-to-guides/organize-and-run-tests/organize-test-definitions/)
says when to reach for it, and what to do when the people who know the rules do not write
YAML. The [lists example](../lists/) shows tests kept in a workbook and in a CSV file.

`catcli show` says what CAT sees in a project. The last block of its summary lists where the
definitions came from, and is the difference between the two projects. For
`one-file.cat.yaml` (shortened: the first lines of the output, the name and the folder of the
project, are left out; the project file itself is read as YAML, hence `Yaml@1`):

```
LIST           HOLDS          PROVIDER   ITEMS
Project file   data sources   Yaml@1         1
Project file   tests          Yaml@1         9
```

and for `several-files.cat.yaml`:

```
LIST           HOLDS          PROVIDER   ITEMS
Project file   data sources   Yaml@1         1
Orders         tests          Yaml@1         3
Customers      tests          Yaml@1         3
Payments       tests          Yaml@1         3
```

The tests themselves are the same. `catcli show -p <file> --tests` (`--tests` is `-t`) lists their
full names, one per line, and is identical for both projects:

```
[Orders].[1].[The shop has orders]
[Orders].[2].[No order total is negative]
[Orders].[3].[No order is dated before 2026]
[Customers].[1].[Every customer has a name]
[Customers].[2].[Every customer has a country]
[Customers].[3].[Every country is one the shop ships to]
[Payments].[1].[Every payment is positive]
[Payments].[2].[Every payment method is a known one]
[Payments].[3].[A payment id appears once]

9 tests
```

All options of `show` are on [show](https://docs.justcat.it/reference/cat-cli/show/).

## Suite, Order, Test case and Name

`Suite`, `Order`, `Test case` and `Name` are the parts of the **full name** of a test, the line
above. Each part that has a value is put into square brackets and the parts are joined with
dots. All of them are optional but `Name`. `Suite` and `Test case` group tests, one level each.
`Order` is a whole number that is part of the name, and nothing more: CAT does not run the tests
in that order, it is for the people who read the report. This project uses `Suite` and `Order`;
the [expectations example](../expectations/) uses `Test case` too. See
[test properties](https://docs.justcat.it/reference/tests/properties/#full-name).

## Tags

`Tags` is a list of plain words, separated by commas or semicolons. They carry whatever you
want to cut the tests by; here, who owns the rule (`owner-sales`, `owner-finance`), how much it
matters (`priority-high`, `priority-low`) and when it runs (`after-load`, `nightly`).

## Run a part of the tests

`-i` (include tags) runs only the tests that carry at least one of the tags. `-e` (exclude
tags) runs only the tests that carry none of them. `-f` (filter) runs only the tests whose
full name matches a pattern, where `*` is any text and `?` one character, not case-sensitive;
the square brackets of the full name are ignored, so `Payments.*` matches `[Payments].[1].[...]`.
They combine: a test runs only if it satisfies every option given. Quote a pattern with `*` so
that your shell does not expand it. All three are on [run](https://docs.justcat.it/reference/cat-cli/run/).

| Command | Runs | Tests |
|---|---|---|
| `catcli run -p several-files.cat.yaml -i owner-finance` | the rules of finance | 3 |
| `catcli run -p several-files.cat.yaml -i after-load` | what runs after every load | 3 |
| `catcli run -p several-files.cat.yaml -i nightly -e priority-low` | what runs at night, without the less important | 2 |
| `catcli run -p several-files.cat.yaml -f "Payments.*"` | one suite | 3 |
| `catcli run -p several-files.cat.yaml -f "*method*"` | by a word of the name | 1 |

`catcli show -p several-files.cat.yaml --tests` takes the same `-i`, `-e` and `-f`, and lists
what a run with them would run, without running it. Do that before a run you are unsure of.
A selection that matches no test is not a pass: `run` ends with exit code 10.

## Read more

- [Organize a growing test base](https://docs.justcat.it/how-to-guides/organize-and-run-tests/organize-test-definitions/)
- [Test properties](https://docs.justcat.it/reference/tests/properties/)
- [run](https://docs.justcat.it/reference/cat-cli/run/) and [show](https://docs.justcat.it/reference/cat-cli/show/)
- [Lists](../lists/): tests kept outside the project file, in a workbook or a CSV file.
