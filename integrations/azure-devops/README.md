# Azure DevOps: CAT in a YAML pipeline

Four complete pipeline files that install CAT CLI on a Microsoft-hosted Ubuntu agent and run a CAT project: after a load, smoke tests first, with results on the Tests tab, and every night.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** the four files parse as YAML, and the commands in their steps ran on a Linux machine with the license key only in `CAT_LICENSE_KEY` and `TF_BUILD=true` set, the variable Azure DevOps sets in every job: the install block (download, hash check, unpack), `catcli run` on the insurance project, on `pipeline-tests.cat.yaml` with `-i smoke` and `-e smoke`, and with the TRX output. The pipelines were not run in Azure DevOps, and the task names and keys are taken from the [Azure DevOps YAML reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/) and the CAT guide.

**Runs after a clone:** no. It needs a pipeline of your own, the variables below and an Enterprise license key; the files themselves need no editing.

## Set up

1. Put the files in a repository of Azure Repos: import `https://github.com/justcatit/cat-examples.git`, or copy `integrations/azure-devops`, `data/shop` and `sample-projects/insurance` into a repository of yours, with the same paths. The pipelines check out the repository they belong to.
2. In **Pipelines > Library** make a variable group named `cat-examples` with two variables: `CAT_VERSION`, for example `3.3.0` (pinned, so that upgrading CAT is one change here), and `CAT_LICENSE_KEY`, your Enterprise license key, locked as a secret. The first run asks you to permit the pipeline to use the group.
3. In **Pipelines > New pipeline** choose the repository and **Existing Azure Pipelines YAML file**, and pick one of the files below.

The key reaches CAT as the environment variable `CAT_LICENSE_KEY`, which every CAT tool reads by itself; a secret variable is not passed to a step unless the step maps it, which is what each `env:` block does. How the key and the plans work is on [Integrations](https://docs.justcat.it/reference/integrations/) and [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).

## The files

| File | What it does |
|---|---|
| [`run-after-load.yml`](run-after-load.yml) | The plain run: the insurance sample project, red or green from CAT CLI's exit code. A commented block shows how to start it when the pipeline that loads the data ends. |
| [`smoke-then-the-rest.yml`](smoke-then-the-rest.yml) | The tests tagged `smoke` first, the rest only when they passed. |
| [`publish-results.yml`](publish-results.yml) | The project writes a TRX report and the pipeline publishes it, so that the run has a Tests tab with a line per test. |
| [`nightly.yml`](nightly.yml) | The plain run on a schedule, every night at 2:00 UTC. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project that `smoke-then-the-rest.yml` and `publish-results.yml` run. `run-after-load.yml` and `nightly.yml` run the insurance sample project. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it, and `-n` skips the outputs the project file asks for. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes). Azure DevOps fails a step whose script exits with a non-zero code, and skips the steps after it; that is the whole mechanism of "red or green" and of "the rest only when smoke passed".

## What a run gives

With the data of this repository, as of 3 December 2026. Totals copied from real runs of the same commands.

| Run | Totals | Exit code |
|---|---|---|
| Insurance project (`sample-projects/insurance/tests/insurance.cat.yaml`) | `😺 passed: 42     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| `pipeline-tests.cat.yaml -i smoke` | `😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| `pipeline-tests.cat.yaml -e smoke` | `😺 passed: 1     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | 10 |
| `pipeline-tests.cat.yaml`, all six | `😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | 10 |

So the two runs of the insurance project end green, the smoke-first pipeline ends green on its first step and red on its
second, and the publish pipeline ends red with four green tests and two red ones. One test of the insurance
project checks that its data is at most a week old, so from about a week after 3 December 2026 that run ends red,
and it is right to; see the [insurance sample project](../../sample-projects/insurance/).


`catcli run` prints one line per test and, at the end, the totals line. Shortened here to the totals of the publish pipeline's run step:

```
😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

## What to look at in the pipeline files

- **The install is pinned and checked.** The step downloads the Linux archive of `CAT_VERSION` from docs.justcat.it, checks its SHA256 hash against the file next to it, unpacks it into the user's home folder and puts the folder on the `PATH` of the next steps with `##vso[task.prependpath]`. No administrator rights and no PowerShell are needed. The other ways to install are on [Installation](https://docs.justcat.it/reference/cat-cli/installation/).
- **The key is mapped on the step that runs the tests**, not on the whole job.
- **`condition: always()` on the publish step** is what makes it run after a red `catcli` step; without it Azure DevOps skips every step after a failure. `testResultsFormat: VSTest` is the setting for TRX files.
- **`schedules`** in `nightly.yml` is in UTC, and `always: true` runs the pipeline also when the repository did not change. A schedule set in the pipeline's settings in the web interface wins over the one in the YAML file: when the pipeline has both, only the one in the web interface runs, so delete it there for this one to count.
- **A pipeline run is an autonomous run** also when you start it by hand, which is why the Starter and Team plans refuse it.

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
- `Output: - Format: trx, File: TestResults/cat-results.trx` asks for a TRX report, written next to the project file after the last test. Not available on the Starter plan; see [TRX](https://docs.justcat.it/reference/outputs/trx/).


## Read more

- [CAT in Azure DevOps Pipelines](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-azure-devops-pipelines/): the guide with screenshots, which runs the PowerShell module on a Windows agent.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [TRX](https://docs.justcat.it/reference/outputs/trx/) and [JUnit](https://docs.justcat.it/reference/outputs/junit/): the report formats.
- [Classic releases](../azure-devops-classic-releases/): the same in a release pipeline built in the web interface.
- [GitHub Actions](../github-actions/), [GitLab](../gitlab/), [Jenkins](../jenkins/): the same four pipelines elsewhere.
