# Airflow: CAT in a DAG

Two DAGs that run a CAT project from Apache Airflow: one with CAT CLI in a `BashOperator`, one with the CAT Python module, each running the smoke tests first and the rest only when they passed.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** both DAGs ran with `airflow dags test` in a Python 3.12 virtual environment on Ubuntu, with Apache Airflow 3.4.0, CAT CLI 3.3.0 and the Python module `justcatit` 3.3.0, and the license key only in `CAT_LICENSE_KEY`. The totals below come from those runs. The DAGs were not run by an Airflow scheduler and worker, and not on Airflow 2.

**Runs after a clone:** no. It needs Airflow and the license key of an Enterprise plan in the environment of the Airflow worker.

## Set up

There is no guide for Airflow on the documentation site; the files are built from the [CAT CLI reference](https://docs.justcat.it/reference/cat-cli/introduction/), [Integrations](https://docs.justcat.it/reference/integrations/) and the [Python module reference](https://docs.justcat.it/reference/python-module/introduction/).

1. Install CAT CLI where the Airflow worker runs: [Installation](https://docs.justcat.it/reference/cat-cli/installation/). For the second DAG also `pip install justcatit` into the Python environment of Airflow.
2. Put the license key in the environment of the worker as `CAT_LICENSE_KEY`, from whatever holds secrets for your Airflow. Both tools read it by themselves. How the key works is on [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).
3. Put this repository on the worker and point Airflow's DAGs folder at `integrations/airflow/dags`. When you copy the DAG files elsewhere, set `CAT_EXAMPLES` to the folder of this repository; set `CATCLI` to the full path of `catcli` when it is not on the `PATH`.
4. To try a DAG without the scheduler: `airflow dags test cat_shop_tests 2026-12-03`.

The DAGs import `DAG` and `task` from `airflow.sdk`, which is Airflow 3, and `BashOperator` from `airflow.providers.standard.operators.bash`, the package `apache-airflow-providers-standard`. On Airflow 2 the imports differ: `DAG` and `task` come from `airflow` and `airflow.decorators`, and `BashOperator` from `airflow.operators.bash`.

## The files

| File | What it does |
|---|---|
| [`dags/cat_shop_tests.py`](dags/cat_shop_tests.py) | DAG `cat_shop_tests`: two `BashOperator` tasks running CAT CLI, the smoke tests and then the rest. Scheduled every night at 2:00. |
| [`dags/cat_shop_tests_python_module.py`](dags/cat_shop_tests_python_module.py) | DAG `cat_shop_tests_python_module`: the same two steps through the Python module, run when triggered. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project both DAGs run. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes). A `BashOperator` task fails when its command exits with a non-zero code, and Airflow does not start the tasks after a failed one; that is how a failed test becomes a failed task and how the rest waits for the smoke tests.

The Python module does not raise on a failed test: `invoke_project` returns a summary, so the second DAG reads `FailedCount` and `ErrorCount` and raises an exception itself. See [the Python module introduction](https://docs.justcat.it/reference/python-module/introduction/#exceptions).

With the data of this repository, as of 3 December 2026. Both DAGs gave the same result in `airflow dags test`.

| Task | Totals | Result of the task |
|---|---|---|
| smoke tests | `😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | success (CAT CLI exit code 0) |
| the rest of the tests | `😺 passed: 1     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | failed (CAT CLI exit code 10) |

The DAG run ends as failed, because two of the six tests fail on purpose, as explained below. The second DAG's task log ends with `RuntimeError: 2 tests failed, 0 ended with an error`. A run without `CAT_LICENSE_KEY` in the environment stops in the first task: `catcli` exits with `2`, and the tests do not run.

## What to look at in the DAG files

- **Every run is a fresh process.** A task starts `catcli` as a command, so nothing of CAT stays loaded between tasks; the Python DAG imports `justcatit` inside the function for the same reason.
- **`schedule` and `catchup=False`.** The first DAG runs every night and does not run the nights it missed; `schedule=None` in the second means it runs only when someone triggers it.
- **`-i smoke` and `-e smoke`** select by tag; the Python module's `include_tags` and `exclude_tags` do the same.
- **The Python DAG also fails when no test ran** (`TotalCount == 0`), as `catcli` does: a tag that matches nothing is not a pass.

## The project file

[`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) holds six tests on the [shop data](../../data/), in two
groups. The three tests tagged `smoke` ask whether the data is there at all, and pass. The three tagged
`rules` ask whether the data is right; two of them fail on purpose, because the shop data has flaws
planted in it: order 1018 belongs to customer 999, who does not exist, and order 1024 has a line with the
quantity -2. A run that ends red on those two tests is the run working.

- `Tags` is a property of a test, a plain word or several; the options `-i` and `-e` select by it. See
  [test properties](https://docs.justcat.it/reference/tests/properties/).
- `Expectation: set is empty` passes when the test's query returns no row. The query is written as "the rows that
  are wrong", so the test fails and shows those rows. See
  [set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/).
- `Expectation: set is not empty` is the opposite: it passes when the query returns at least one row, which
  is how the smoke tests ask "is anything there". See
  [set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/).
- `Provider: Csv@2` names the driver CAT uses to read the CSV files, and `@2` is its version ([providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: Csv` is only the label CAT Studio shows for the data source ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)); CAT CLI does not read it.
- This project has no `Output`: the result of a run is its exit code, and what CAT prints.


## Read more

- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [invoke_project](https://docs.justcat.it/reference/python-module/invoke-project/): the call the second DAG makes.
- [Run CAT on Linux](https://docs.justcat.it/how-to-guides/licensing-and-admin/cat-on-linux/): what a Linux machine needs.
