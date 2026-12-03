# Jenkins: CAT in a pipeline job

Four complete Jenkinsfiles that install CAT CLI on a Linux node and run a CAT project: after a load, smoke tests first, with results on the build's test page, and every night.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** the shell commands inside the Jenkinsfiles ran on a Linux machine with the license key only in `CAT_LICENSE_KEY` and `JENKINS_URL` set: the install block (download, hash check, unpack), `catcli run` on the insurance project, on `pipeline-tests.cat.yaml` with `-i smoke` and `-e smoke`, and with the JUnit output. The Jenkinsfiles were not run and not parsed by Jenkins: there is no Jenkins on our machine, and the syntax is written from the [Jenkins Pipeline reference](https://www.jenkins.io/doc/book/pipeline/syntax/) and the CAT guide.

**Runs after a clone:** no. It needs a pipeline of your own, the variables below and an Enterprise license key; the files themselves need no editing.

## Set up

1. Put the files in a repository Jenkins can read: import `https://github.com/justcatit/cat-examples.git`, or copy `integrations/jenkins`, `data/shop` and `sample-projects/insurance` into a repository of yours, with the same paths.
2. In **Manage Jenkins > Credentials** add a credential of the kind **Secret text** with the ID `cat-license-key` and your Enterprise license key as the secret.
3. Make a **Pipeline** job, choose **Pipeline script from SCM**, point it at the repository and set **Script Path** to one of the files below, for example `integrations/jenkins/Jenkinsfile.run-after-load`.
4. The node has to be Linux, with `curl` and ICU, the Unicode library CAT CLI needs (`apt-get install curl libicu-dev` on Ubuntu). The version is pinned in the `environment` block of each file; change it there to upgrade.

The key reaches CAT as the environment variable `CAT_LICENSE_KEY`, which every CAT tool reads by itself; `credentials()` puts the secret there and keeps it out of the log. How the key and the plans work is on [Integrations](https://docs.justcat.it/reference/integrations/) and [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).

## The files

| File | What it does |
|---|---|
| [`Jenkinsfile.run-after-load`](Jenkinsfile.run-after-load) | The plain run: the insurance sample project, red or green from CAT CLI's exit code. A comment says how to start it when the load job ends: an `upstream` trigger in this file, or a `build` step that names this job at the end of the load job. |
| [`Jenkinsfile.smoke-then-the-rest`](Jenkinsfile.smoke-then-the-rest) | The tests tagged `smoke` first, the rest only when they passed. |
| [`Jenkinsfile.publish-results`](Jenkinsfile.publish-results) | The project writes a JUnit report and the JUnit plugin shows it on the build's test page. |
| [`Jenkinsfile.nightly`](Jenkinsfile.nightly) | The plain run on a schedule, every night between 2:00 and 2:59, the controller's time. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project that `Jenkinsfile.smoke-then-the-rest` and `Jenkinsfile.publish-results` run. `Jenkinsfile.run-after-load` and `Jenkinsfile.nightly` run the insurance sample project. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it, and `-n` skips the outputs the project file asks for. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes). Jenkins fails a `sh` step whose script exits with a non-zero code, and skips the stages after it; that is the whole mechanism of "red or green" and of "the rest only when smoke passed".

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


`catcli run` prints one line per test and, at the end, the totals line. Shortened here to the totals of the publish pipeline's run stage:

```
😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0
```

## What to look at in the Jenkinsfiles

- **The install is pinned and checked.** The first stage downloads the Linux archive of `CAT_VERSION` from docs.justcat.it into a temporary folder, checks its SHA256 hash against the file next to it and unpacks it into the user's home folder. Every `sh` step is a new shell, so the stages that run `catcli` put that folder on the `PATH` again. No PowerShell is needed. The other ways to install are on [Installation](https://docs.justcat.it/reference/cat-cli/installation/).
- **`post { always { junit ... } }`** runs after the stage whether or not it went red. The JUnit plugin then marks the build unstable on failed tests; the stage itself has already failed the build because `catcli` exited with `10`, so the build ends red.
- **`cron('H 2 * * *')`** in `Jenkinsfile.nightly` is Jenkins' own schedule syntax: `H` picks a minute for this job so that jobs do not all start at once. The hours are in the time zone of the Jenkins controller; a first line `TZ=` with a time zone ID, for example `TZ=Europe/London`, in the same string sets another. Jenkins registers the trigger when the job has run once.
- **A Jenkins run is an autonomous run** also when you start it by hand, which is why the Starter and Team plans refuse it.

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

- [CAT in Jenkins](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-jenkins/): the guide with screenshots, which runs the PowerShell module on a Windows agent.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [JUnit](https://docs.justcat.it/reference/outputs/junit/): the report format.
- [Azure DevOps](../azure-devops/), [GitHub Actions](../github-actions/), [GitLab](../gitlab/): the same four pipelines elsewhere.
