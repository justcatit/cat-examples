# GitHub Actions: CAT in a workflow

Four complete workflows that install CAT CLI on a GitHub-hosted Ubuntu runner and run a CAT project: after a load, smoke tests first, with results as a check, and every night.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** the four files parse as YAML, and the commands in their steps ran on a Linux machine with the license key only in `CAT_LICENSE_KEY` and `GITHUB_ACTIONS=true` set: the install block (download, hash check, unpack), `catcli run` on the insurance project, on `pipeline-tests.cat.yaml` with `-i smoke` and `-e smoke`, and with the JUnit output. The workflows were not run on GitHub, and the keys and action names are taken from the [GitHub Actions documentation](https://docs.github.com/en/actions) and the CAT guide.

**Runs after a clone:** no. It needs a pipeline of your own, the variables below and an Enterprise license key; the files themselves need no editing.

## Set up

The workflows sit in this folder so that nothing runs in this repository. To use one:

1. Fork or import this repository, or copy `integrations/github-actions`, `data/shop` and `sample-projects/insurance` into a repository of yours, with the same paths.
2. Copy the workflows you want into `.github/workflows/` of that repository, for example `cp integrations/github-actions/run-after-load.yml .github/workflows/`. Leave `pipeline-tests.cat.yaml` where it is. Copy `nightly.yml` only if you want a run every night: it will start by itself. To undo: delete the copied files.
3. In **Settings > Secrets and variables > Actions** add the secret `CAT_LICENSE_KEY`, your Enterprise license key, and the variable `CAT_VERSION`, for example `3.3.0` (pinned, so that upgrading CAT is one change here).

The key reaches CAT as the environment variable `CAT_LICENSE_KEY`, which every CAT tool reads by itself. How the key and the plans work is on [Integrations](https://docs.justcat.it/reference/integrations/) and [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).

## The files

| File | What it does |
|---|---|
| [`run-after-load.yml`](run-after-load.yml) | The plain run: the insurance sample project, red or green from CAT CLI's exit code. By hand, or when the workflow named `Load warehouse` has ended successfully. |
| [`smoke-then-the-rest.yml`](smoke-then-the-rest.yml) | The tests tagged `smoke` first, the rest only when they passed. |
| [`publish-results.yml`](publish-results.yml) | The project writes a JUnit report and a third-party action shows it as a check on the run, with a line per test. |
| [`nightly.yml`](nightly.yml) | The plain run on a schedule, every night at 2:00 UTC, or at 2:00 in a time zone you set. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project that `smoke-then-the-rest.yml` and `publish-results.yml` run. `run-after-load.yml` and `nightly.yml` run the insurance sample project. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it, and `-n` skips the outputs the project file asks for. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes). GitHub Actions fails a step whose script exits with a non-zero code, and skips the steps after it; that is the whole mechanism of "red or green" and of "the rest only when smoke passed".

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


`catcli run` prints one line per test and, at the end, the totals line. Shortened here to the totals of the publish workflow's run step:

```
😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

## What to look at in the workflow files

- **The install is pinned and checked.** The step downloads the Linux archive of `CAT_VERSION` from docs.justcat.it, checks its SHA256 hash against the file next to it, unpacks it into the user's home folder and appends the folder to `$GITHUB_PATH`, which puts it on the `PATH` of the next steps. No `sudo` and no PowerShell are needed. The other ways to install are on [Installation](https://docs.justcat.it/reference/cat-cli/installation/).
- **The key is mapped on the step that runs the tests**, not on the whole job.
- **`if: always()` on the publish step** is what makes it run after a red `catcli` step; without it GitHub skips every step after a failure. The `permissions` block gives the workflow what [that action's README](https://github.com/EnricoMi/publish-unit-test-result-action#permissions) asks for: `checks: write` to create the check, and `contents: read` and `issues: read`, which it needs in a private repository. `comment_mode: "off"` tells it not to comment on a pull request, which a workflow started by hand does not have, so `pull-requests: write` is not needed. The other workflows ask for read access only.
- **`workflow_run`** in `run-after-load.yml` starts the workflow when another one ends. The `if:` on the job keeps it from running after a load that failed.
- **`schedule`** in `nightly.yml` is in UTC; a `timezone` key next to `cron`, with an IANA time zone such as `Europe/London`, makes it the time of that zone instead, and the file shows it commented out. GitHub runs scheduled workflows only from the default branch. In a public repository it turns them off by itself after 60 days without activity in the repository, and in a fork of a public repository they are off until you enable them in the fork's **Actions** tab; [Disabling and enabling a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) says how to turn one back on.
- **A workflow run is an autonomous run** also when you start it by hand, which is why the Starter and Team plans refuse it.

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

- [CAT in GitHub Actions](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-github-actions/): the guide with screenshots, which runs the PowerShell module on a Windows runner.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [JUnit](https://docs.justcat.it/reference/outputs/junit/): the report format.
- [Azure DevOps](../azure-devops/), [GitLab](../gitlab/), [Jenkins](../jenkins/): the same four pipelines elsewhere.
