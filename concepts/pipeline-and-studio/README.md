# Concept: one project for CAT Studio and for a pipeline

A person opens a project in CAT Studio to write a test and see the rows that fail it. A
pipeline runs the same project every night, or after every load, and goes red when a test does not
pass. It should be one file, not two that drift apart. It is: what differs is outside the
file.

**Runs after a clone:** yes, here on your machine, on the Starter plan. Run in a pipeline it
needs the Enterprise plan, see below.

```
cd concepts/pipeline-and-studio
catcli run -p shop-checks.cat.yaml -l Error
```

```
😺 passed: 2     😿 failed: 1     🙀 error: 0     🐱 inconclusive: 0
```

One of the three tests fails, on purpose: customer 42 of the shop has no e-mail address.
`-p` names the project file; `-l Error` makes a test that did not pass print its rows.
`catcli` exits with code 10 now, because not every test passed (a test that ends with an
error, or a selection that matches no test, gives 10 as well). That code is what a pipeline
reads.

The data source of [`shop-checks.cat.yaml`](shop-checks.cat.yaml) has `Provider: Csv@2`, which is what
CAT uses to read CSV files (`@2` is its version, see
[providers](https://docs.justcat.it/reference/data-sources/providers/overview/) and
[what a provider is](https://docs.justcat.it/reference/data-sources/providers/introduction/)),
and `Technology: Csv`, which is only the label CAT Studio shows for the data source (see
[technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## What is the same, and what is not

| | CAT Studio | A pipeline |
|---|---|---|
| The project file | `shop-checks.cat.yaml` | the same file, from the checkout |
| The plan | any, interactive | Enterprise only |
| The sign-in | your account | the license key, in the environment variable `CAT_LICENSE_KEY` |
| The values outside the file | the variables of the session Studio was started from | the variables of the step, filled from the platform's variables and secrets |
| What starts it | you, with the Run button | the platform, on a schedule or after a push |
| The verdict | the grid with the results | the exit code of `catcli run`: `0` when every test passed, `10` when not |
| Where you see why | the test, with the rows that failed it | the log of the step, with `-l Error`, or a report file |

## In CAT Studio

Open the file: **Open project** on the page that Studio shows when no project is open, and
pick `shop-checks.cat.yaml`. The tests are listed; **Run All** (F9) runs them. The tab of a
test holds the result of its last run, with the message when the test did not pass. On the
Starter plan every test
that passes or fails costs one of the 500 checks of the day. Studio is a Windows application;
the project is the same file you run with `catcli` on Linux. See
[CAT Studio](https://docs.justcat.it/reference/cat-studio/introduction/),
[the project](https://docs.justcat.it/reference/cat-studio/project/) and
[tests](https://docs.justcat.it/reference/cat-studio/tests/).

The window of dates of the first test comes from the variables `ORDERS_FROM` and `ORDERS_TO`,
the whole of 2026 when they do not exist; the technique is explained in
[environment variables](../environment-variables/). In Studio they are the variables of
the session it was started from, and a variable defined after Studio started is not seen until
you start it again. Studio can show a query with its variables replaced, see
[variables in CAT Studio](https://docs.justcat.it/reference/cat-studio/variables/).

## In a pipeline

A run inside a CI/CD pipeline, a scheduler or a container is an autonomous run, also
when a person starts the pipeline by hand, and it needs the **Enterprise plan**: the Starter and
Team plans allow interactive runs only. The plan is unlocked by a license key, which the pipeline
passes to CAT from a secret as the variable `CAT_LICENSE_KEY`; CAT reads it by itself. See
[compare plans](https://docs.justcat.it/compare-plans/) and
[integrations](https://docs.justcat.it/reference/integrations/).

The step has the shape below. The whole pipeline, with a pinned CAT installed, the secret in
its place and a report published, is in [`integrations/`](../../integrations/), one folder per
platform, and the platform guides walk through it.
This one was not run; it follows the guide for GitHub Actions, with CAT CLI installed in an earlier step.

```yaml
- name: run the shop checks
  shell: pwsh
  env:
    CAT_LICENSE_KEY: ${{ secrets.CAT_LICENSE_KEY }}
    ORDERS_FROM: '2026-02-01'
  run: catcli run -p concepts/pipeline-and-studio/shop-checks.cat.yaml -l Error
```

`catcli run` exits with `10` unless every test passed, so the step goes red on its own. A run
that does not complete, because the project cannot open or the plan check refuses it, exits
with another non-zero code. To keep the exit code `0` whatever the results, as CAT CLI did
before 3.0, there is `--exitCode run`. Both on [run](https://docs.justcat.it/reference/cat-cli/run/).

Where the platform shows a list of tests and not only a red step, the project asks for a report
file: an `Output` of the format `junit` or `trx`. It is not in this file on purpose: a project with any
output does not open on the Starter plan, so the file would be useless to a person who starts
on it. A team on the Enterprise plan can add it, and then a person on the Starter plan
cannot open the file; see [outputs](../outputs/). Every guide has the details:
[Azure DevOps](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-azure-devops-pipelines/),
[GitHub Actions](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-github-actions/),
[GitLab](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-gitlab/),
[Jenkins](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-jenkins/).

## The secrets

Nothing secret is in the file, and nothing needs to be: a connection string or a password is
`%NAME%` in the file, a variable in the session of the person and a secret of the platform in the
pipeline. [`secret-in-a-connection-string.cat.yaml`](../environment-variables/secret-in-a-connection-string.cat.yaml)
shows it. See [work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/).

## Read more

- [`integrations/`](../../integrations/): whole pipeline and scheduler files, per platform.
- [Integrations](https://docs.justcat.it/reference/integrations/): what a pipeline needs, on one page.
- [Pipelines and schedulers](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/): step by step per platform.
- [Environment variables](../environment-variables/)
- [Outputs](../outputs/)
