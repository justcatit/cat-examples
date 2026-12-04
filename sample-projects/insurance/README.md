# Sample project: an insurance portfolio in Excel exports

An auto-insurance portfolio arrives as three Excel exports from three systems: policy
administration, claims and the agency system. A fourth workbook, kept by the business, holds
the code lists and the columns every export must have. The CAT project tests what a data
team would want to know before loading any of it: did everything arrive, does it have the
expected structure, do the exports fit together, do the business rules hold.

**Runs after a clone:** yes, 42 tests. The workbooks were generated on 3 December 2026. From
a week after that day one test fails, and it is right to:

| Test | Why it fails |
|---|---|
| The claims export is fresh (suite Smoke) | It expects the newest claim to be at most seven days old. The committed workbooks get older every day; the test says the data is stale, and it is. |

```
cd sample-projects/insurance
catcli run -p tests/insurance.cat.yaml -l Error
```

To get fresh workbooks, and all 42 tests passing, generate the data again (see below).

## What is in the folder

| Path | What it is |
|---|---|
| [`tests/insurance.cat.yaml`](tests/insurance.cat.yaml) | The CAT project |
| `data/PolicyAdmin_Export.xlsx` | Policy administration: policyholders, policies, vehicles, coverages |
| `data/Claims_Export.xlsx` | The claims system: claims and their payments |
| `data/Agency_Extract.xlsx` | The agency system: the agents who sell the policies |
| `data/Reference_Tables.xlsx` | The business's own workbook: allowed regions, coverage types and policy statuses, and the columns every sheet must have |
| [`scripts/`](scripts/) | The script that generates the workbooks, the script that plants flaws in them, and the catalogue of the flaws |

Everything in the workbooks is generated; no person or policy in them exists.

Each system names the shared keys its own way: `PolicyNumber`, `Policy No`, `Agent Code`.
That is what three systems look like, and it is why the joins in the tests are worth reading.
The data sources set `Normalize column names: true`, so a header with a space becomes a
column a query can name without quotes: `Policy No` is `Policy_No` in the SQL.

## What the project tests

| Suite | Tests | What it asks |
|---|---|---|
| Smoke | 10 | Did every sheet arrive with rows, in the expected numbers, and is the data fresh? |
| Structure | 1 | Does every export have exactly the columns the reference workbook lists? |
| Uniqueness | 5 | Is every key there once? |
| Completeness | 2 | Are the fields that must be filled, filled? |
| Validity | 8 | Do codes come from the code lists, are dates and amounts possible? |
| Integrity | 6 | Does every claim have its policy, every policy its holder and its agent? |
| Business rules | 10 | Do premiums add up, are claims inside the policy term, are payments within the limits? |

## What to look at in the project file

- **Four workbooks, one SQL.** Every workbook is a data source with the provider `Excel@2`,
  and every sheet a table: `"PolicyAdmin"."Policies"`, `"Claims"."Payments"`. CAT loads them
  into one in-memory database, so a single query joins a claim from one workbook to its
  policy in another.
- **Code lists are data, not SQL.** The allowed regions, statuses and coverage types are
  read from `Reference_Tables.xlsx`. When the business adds a region, they edit the workbook
  and the test that checks regions does not change.
- **The structure test compares two sets.** One query reads the expected columns from the
  reference workbook, the other reads the columns CAT loaded, and the expectation is
  `sets match`. A renamed column shows up twice: the old name missing, the new one
  unexpected.
- **One test per coverage type.** A query lists the coverage types and a test with
  `Metadata` becomes one test for each. This is why the file has 39 test definitions and the
  run has 42 tests.
- **Every `Description` says what is wrong when the test fails**, so the failure can be
  forwarded to the person who owns the export.
- **`Suite`, `Order` and `Name`** make the full name of a test, such as
  `[Integrity].[1].[Every claim belongs to an exported policy]`, which is what the run
  prints and what filters match. `Order` is a part of the name; CAT does not run tests in
  that order.
- **Some tests compare two sets** (`sets match`, `first contains second`,
  `second contains first`) with `Key`, `Sort data` and `Tolerance`. What these do is in
  [Expectations](https://docs.justcat.it/reference/tests/expectations/overview/) and
  [Test properties](https://docs.justcat.it/reference/tests/properties/).
- **`Provider` and `Technology`** are in every data source. The provider is how CAT
  connects: here [`Excel@2`](https://docs.justcat.it/reference/data-sources/providers/excel-2/), which loads workbooks into an
  in-memory DuckDB database, so the queries are DuckDB SQL. The number after `@` is the
  provider's version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions)).
  `Technology` is only the name CAT Studio shows for the data source; a run does not read
  it ([Technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## Break it and watch the tests find it

The scripts need Python 3.10 or newer and one package: `pip install -r scripts/requirements.txt`.

```
python scripts/make_it_bad.py     # plants 26 flaws in the workbooks
catcli run -p tests/insurance.cat.yaml -l Error
```

25 of the 42 tests now fail; 26 when the workbooks are older than a week, because the
freshness test fails too. The script writes `data/flaws-applied.yaml`, the answer key: which
flaw was planted in which rows, and which test catches it. [`scripts/flaws.yaml`](scripts/flaws.yaml)
describes every flaw: a misspelt coverage type, a claim dated before its policy started, a
column renamed by a typo, a policy number in lower case in one export only.

```
python scripts/generate.py        # clean workbooks again, dated today
```

`generate.py` dates everything relative to the day it runs, so after it the freshness test
passes too. The flaws can be planted once; run `generate.py` before planting again. To plant
only some, name them: `python scripts/make_it_bad.py --only S1,V4`.

Both scripts rewrite the workbooks of your clone. `git checkout -- data` brings back the
committed ones.

## Read more

- [Excel@2](https://docs.justcat.it/reference/data-sources/providers/excel-2/) in the
  documentation.
- [Test CSV and Excel files](https://docs.justcat.it/how-to-guides/data-platforms/test-csv-and-excel-files/).
- [Find problems](../../testing-patterns/find-problems/) and
  [Generate tests from metadata](../../concepts/generate-tests-from-metadata/) in this
  repository: the two ideas this project uses most.
