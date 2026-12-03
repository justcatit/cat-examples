# SQL Server Agent: CAT as a job step

Two T-SQL scripts that create a SQL Server Agent job running a CAT project every night, one with a single step and one that runs the smoke tests first.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** both scripts were parsed by SQL Server 2025 (`SET PARSEONLY ON`, so nothing ran), and the parameter names of `sp_add_job`, `sp_add_jobstep`, `sp_add_jobschedule` and `sp_add_jobserver` were looked up in `msdb` of that server. No job was created, and no job ran in an Agent. The `catcli` command line in the steps is the one that ran, on Linux and with a Linux path.

**Runs after a clone:** no. It needs a Windows server with SQL Server and its Agent, and the license key of an Enterprise plan on the account the step runs as.

## Set up

1. Install CAT CLI on the server: [Installation](https://docs.justcat.it/reference/cat-cli/installation/). Pin the version and upgrade it the way you upgrade anything else there.
2. Put this repository on the server, for example in `C:\cat-examples`, and change the paths in `@command` and `@output_file_name` if yours differ.
3. The step runs as the SQL Server Agent service account, or as a proxy account. Run `catcli instance --setLicenseKey "<your key>"` **as that account**: the key, like the environment variables a project file reads, belongs to one user. How the key works is on [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/). The default service account, `NT SERVICE\SQLSERVERAGENT`, is a virtual account without a password, so nobody can log on as it to run that command. Two ways work: a proxy, a credential for a Windows account you can log on as, granted the CmdExec subsystem and named in `@proxy_name` of the step; or that kind of account as the Agent's service account, set in SQL Server Configuration Manager. Log on as that account, or start a command prompt as it with `runas /user:<domain>\<account> cmd`, and run the command there.
4. Run the script on the server, in SSMS or with `sqlcmd -i create-job.sql`. It creates the job in `msdb`. To remove it: `EXEC msdb.dbo.sp_delete_job @job_name = N'CAT tests';`.

## The files

| File | What it does |
|---|---|
| [`create-job.sql`](create-job.sql) | A job `CAT tests` with one step that runs the insurance sample project, every night at 2:15. |
| [`create-job-smoke-then-the-rest.sql`](create-job-smoke-then-the-rest.sql) | A job `CAT tests, smoke first` with two steps: the tests tagged `smoke`, then the rest, which runs only when the first step succeeded. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project the second job runs. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes).

The step type is **Operating system (CmdExec)**, not PowerShell: the Agent's own PowerShell step runs Windows PowerShell, and CAT CLI is a program, which CmdExec starts the way a command prompt does. CmdExec fails a step on any exit code other than 0 (`@cmdexec_success_code = 0`), so `catcli run` exiting with `10` on a failed test fails the step, and `@on_fail_action = 2` fails the job. The job history keeps at most 4000 characters of a step's message, which cuts a long run short, so each step also writes its whole output to the file in `@output_file_name` (the account the step runs as needs write access to it, and only a member of the `sysadmin` role can set a step to write its output to a file). The Agent has no test report; for results in a table on the same server see [Database outputs](https://docs.justcat.it/reference/outputs/database-outputs/). A run by the Agent is an autonomous run for CAT, which is why the key is needed.

With the data of this repository, as of 3 December 2026. Totals copied from real runs of the same commands.

| Step | Totals | Exit code |
|---|---|---|
| Insurance project (`create-job.sql`) | `😺 passed: 42     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| Smoke tests (`-i smoke`) | `😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| The rest of the tests (`-e smoke`) | `😺 passed: 1     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | 10 |

So the second job fails in its second step, because two of the six tests fail on purpose, as explained below. One test of the insurance project checks that its data is at most a week old, so from about a week after 3 December 2026 the first job fails too, and it is right to; see the [insurance sample project](../../sample-projects/insurance/).

## What to look at in the scripts

- **`@on_success_action = 3`** on the first step means "go to the next step", `1` means "quit the job reporting success" and `2` "quit the job reporting failure". That is how the rest runs only after the smoke tests passed.
- **`@active_start_time = 021500`** is a time written as `hhmmss`, and `@freq_type = 4` means daily.
- **`@output_file_name`** is the file with the step's whole output; `@flags = 2` on the second step appends to it instead of overwriting.
- **`sp_add_jobserver`** attaches the job to this server; without it the job exists and never runs.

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

- [CAT in SQL Server Agent](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/sql-agent-cat-cli/): the guide, which also covers the PowerShell module.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [Windows Task Scheduler](../windows-task-scheduler/) and [cron](../cron/): the same job without a SQL Server, on Windows and on Linux.
