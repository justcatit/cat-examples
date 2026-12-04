# Windows Task Scheduler: CAT on a schedule on Windows

A script that registers a scheduled task running a CAT project every night, and a second script for the smoke-tests-first variant.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** the PowerShell scripts were parsed with PowerShell's own parser, and `run-smoke-then-the-rest.ps1` ran under PowerShell 7 on a Linux machine with the Linux build of CAT CLI, with the totals below. `register-task.ps1` was not run: the scheduled-task commands exist on Windows only. The `catcli` command line in the task is the one that ran, with Windows paths.

**Runs after a clone:** no. It needs a Windows machine, an account for the task and the license key of an Enterprise plan on that account.

## Set up

1. Install CAT CLI on the Windows machine: [Installation](https://docs.justcat.it/reference/cat-cli/installation/). The installer puts `catcli.exe` in `C:\Program Files\CAT CLI`.
2. Put this repository on the machine, for example in `C:\cat-examples`.
3. Decide which Windows account runs the task; a service account is the usual choice. Three things are stored per user: the license key, the user-level environment variables and a module installed for the current user. Run `catcli instance --setLicenseKey "<your key>"` **as that account**. How the key works is on [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).
4. Run the project by hand from that account once: `catcli run -p "C:\cat-examples\sample-projects\insurance\tests\insurance.cat.yaml"`. If it works there, it works in the task.
5. In an elevated PowerShell register the task: `.\register-task.ps1 -Credential (Get-Credential)`. Or build it in **Task Scheduler > Create Task** by hand, with the settings in the table below.

Windows PowerShell may refuse to run `register-task.ps1` because of its execution policy: the default is `Restricted` on Windows clients, which runs no script, and `RemoteSigned` on Windows Server, which refuses an unsigned script downloaded from the internet. If the repository came as a downloaded zip, unblock the scripts with `Get-ChildItem C:\cat-examples\integrations\windows-task-scheduler\*.ps1 | Unblock-File`; if the policy still refuses, allow scripts for this PowerShell window only with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, which ends when the window closes. A policy set by Group Policy wins over both. The task itself starts `run-smoke-then-the-rest.ps1` with `-ExecutionPolicy Bypass`, which applies to that one PowerShell process. See [about_Execution_Policies](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies?view=powershell-5.1).

To remove the task again: `Unregister-ScheduledTask -TaskName 'CAT tests' -Confirm:$false`.

## The files

| File | What it does |
|---|---|
| [`register-task.ps1`](register-task.ps1) | Registers the task. By default the action is `catcli run` on the insurance sample project; with `-SmokeThenTheRest` it is the second script. |
| [`run-smoke-then-the-rest.ps1`](run-smoke-then-the-rest.ps1) | The tests tagged `smoke` first, the rest only when they passed. One action of a task starts one program, so a script holds the two steps. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project the second script runs. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes).

The task has no screen. Task Scheduler's **Last Run Result** is the exit code of the program the action started: with `catcli` itself it is CAT's, `0` when every test passed and `10` when one did not. `--exitCode run` makes CAT exit with `0` whenever the run completed, for a task that should alert only when the run itself broke. See [Integrations](https://docs.justcat.it/reference/integrations/#results-and-exit-codes).

The settings of the task, by hand:

| Tab | Setting |
|---|---|
| General | Run as the prepared account. **Run whether user is logged on or not.** |
| Triggers | Daily, 2:15. |
| Actions | Start a program. Program: `C:\Program Files\CAT CLI\catcli.exe`. Arguments: `run -p "C:\cat-examples\sample-projects\insurance\tests\insurance.cat.yaml" -l Error`. Start in: the folder of the project file. |
| Settings | Stop the task if it runs longer than one hour. |

With the data of this repository, as of 3 December 2026. Totals copied from real runs of the same commands.

| Run | Totals | Exit code |
|---|---|---|
| Insurance project | `😺 passed: 42     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| `run-smoke-then-the-rest.ps1`, first step | `😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| `run-smoke-then-the-rest.ps1`, second step | `😺 passed: 1     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | 10 |

The script ends with exit code 10 because two of the six tests fail on purpose, as explained below. One test of the insurance project checks that its data is at most a week old, so from about a week after 3 December 2026 the plain run ends with 10 too, and it is right to; see the [insurance sample project](../../sample-projects/insurance/).

## What to look at in the scripts

- **`-ExecutionTimeLimit`** stops a run that hangs. One hour is a ceiling, not an estimate: set what suits your tests.
- **`-ExecutionPolicy Bypass`** in the action that `-SmokeThenTheRest` registers lets the task's PowerShell run the unsigned script, for that process only.
- **`-WorkingDirectory`** is the folder of the project file, the "Start in" box of the dialog.
- **`exit $LASTEXITCODE`** at the end of the script is what makes the exit code of the second `catcli` the task's result; without it a script ends with `0` whatever happened.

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

- [CAT in Windows Task Scheduler](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-windows-task-scheduler/): the guide, which also covers the PowerShell module.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [SQL Server Agent](../sql-server-agent/) and [cron](../cron/): the same job on a database server and on Linux.
