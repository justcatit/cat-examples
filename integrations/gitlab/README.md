# GitLab: CAT in a CI/CD pipeline

Four complete GitLab CI/CD files that install CAT CLI in an Ubuntu container and run a CAT project: after a load, smoke tests first, with results on the Tests tab, and on a schedule.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** the four files parse as YAML, and the script of the publish job ran in an `ubuntu:24.04` container (Docker on a Linux machine) with the license key only in `CAT_LICENSE_KEY` and `GITLAB_CI=true` set: the package install, the download with the hash check, `catcli run`, which ended with `exit 10` and the totals below, and the JUnit file it wrote. The other files use the same install lines and the same `catcli run` options, which were run outside the container. GitLab itself was not run, and the keywords are taken from the [GitLab CI/CD reference](https://docs.gitlab.com/ci/yaml/) and the CAT guide.

**Runs after a clone:** no. It needs a pipeline of your own, the variables below and an Enterprise license key; the files themselves need no editing.

## Set up

1. Put the files in a GitLab project: import `https://github.com/justcatit/cat-examples.git`, or copy `integrations/gitlab`, `data/shop` and `sample-projects/insurance` into a project of yours, with the same paths.
2. In **Settings > CI/CD > Variables** add `CAT_VERSION`, for example `3.3.0` (pinned, so that upgrading CAT is one change here), and `CAT_LICENSE_KEY`, your Enterprise license key, masked. GitLab masks a value only when it is one line without spaces, at least 8 characters long and, while **Expand variable reference** is on, made of letters, digits and `_ : @ - + . ~ = /` only.
3. The runner has to be a Docker runner; the shared runners of GitLab.com are. Every file is a complete pipeline: copy the one you want to `.gitlab-ci.yml` at the root of the project, or include it from there:

```yaml
include:
  - local: integrations/gitlab/run-after-load.gitlab-ci.yml
```

The key reaches CAT as the environment variable `CAT_LICENSE_KEY`, which every CAT tool reads by itself; GitLab hands every CI/CD variable to the job as an environment variable. How the key and the plans work is on [Integrations](https://docs.justcat.it/reference/integrations/) and [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).

## The files

| File | What it does |
|---|---|
| [`run-after-load.gitlab-ci.yml`](run-after-load.gitlab-ci.yml) | The plain run: the insurance sample project, red or green from CAT CLI's exit code. To start it when a load has ended, start it from the load's pipeline with a trigger or the pipeline API. |
| [`smoke-then-the-rest.gitlab-ci.yml`](smoke-then-the-rest.gitlab-ci.yml) | The tests tagged `smoke` first, the rest only when they passed. |
| [`publish-results.gitlab-ci.yml`](publish-results.gitlab-ci.yml) | The project writes a JUnit report and GitLab shows it on the Tests tab of the pipeline. |
| [`nightly.gitlab-ci.yml`](nightly.gitlab-ci.yml) | The plain run when a pipeline schedule starts it. GitLab keeps the schedule in its settings, not in the file. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project that `smoke-then-the-rest.gitlab-ci.yml` and `publish-results.gitlab-ci.yml` run. `run-after-load.gitlab-ci.yml` and `nightly.gitlab-ci.yml` run the insurance sample project. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it, and `-n` skips the outputs the project file asks for. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes). GitLab fails a job whose script exits with a non-zero code, and does not start the next stage; that is the whole mechanism of "red or green" and of "the rest only when smoke passed".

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


`catcli run` prints one line per test and, at the end, the totals line. Shortened here to the totals of the publish job:

```
😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

## What to look at in the pipeline files

- **A plain image.** `ubuntu:24.04` does not have `curl` or ICU, the Unicode library CAT CLI needs, so `before_script` installs them with `apt-get` first. A job log that stops at "Couldn't find a valid ICU package" means the image is missing it.
- **The install is pinned and checked.** It downloads the Linux archive of `CAT_VERSION` from docs.justcat.it, checks its SHA256 hash against the file next to it and unpacks it into the user's home folder. No PowerShell is needed. The other ways to install are on [Installation](https://docs.justcat.it/reference/cat-cli/installation/).
- **Two stages for "smoke first".** A stage starts only when every job of the stage before it succeeded.
- **`artifacts: when: always`** keeps the report also when the job went red on a failed test, and `reports: junit:` hands it to GitLab.
- **`rules` with `$CI_PIPELINE_SOURCE`** decides what starts a job. In `run-after-load`, `smoke-then-the-rest` and `publish-results` the jobs run when the load's pipeline starts the pipeline with a `trigger` job (`pipeline`), when it is started with a trigger token (`trigger`) or the pipeline API (`api`), or by hand in **Build > Pipelines > New pipeline** (`web`), and not on a push. In `nightly.gitlab-ci.yml` the job runs only when a schedule starts it (`schedule`). Create the schedule in **Build > Pipeline schedules**, with the interval `0 2 * * *` for every night at 2:00.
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
- `Output: - Format: junit, File: TestResults/cat-junit.xml` asks for a JUnit report, written next to the project file after the last test. Not available on the Starter plan; see [JUnit](https://docs.justcat.it/reference/outputs/junit/).


## Read more

- [CAT in GitLab](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-gitlab/): the guide with screenshots, which runs the PowerShell module in the PowerShell container image.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [JUnit](https://docs.justcat.it/reference/outputs/junit/): the report format.
- [Azure DevOps](../azure-devops/), [GitHub Actions](../github-actions/), [Jenkins](../jenkins/): the same four pipelines elsewhere.
