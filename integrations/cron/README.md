# cron: CAT on a schedule on Linux

Two shell scripts and a crontab line that run a CAT project from cron, the scheduler of Linux and macOS, and turn a failed test into the job's exit code.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** both scripts ran on a Linux machine in an environment as bare as cron's (`env -i`, `PATH=/usr/bin:/bin`, a home folder without CAT's settings), with the license key only in the key file: the totals below and the exit codes `0` and `10`; a key CAT cannot use ended the run with `8`, and no key at all with `2`. The crontab line itself was not installed in a crontab.

**Runs after a clone:** no. It needs the license key of an Enterprise plan on the user that cron runs the job as.

## Set up

1. Install CAT CLI: [Installation](https://docs.justcat.it/reference/cat-cli/installation/), the Linux section. It puts `catcli` in `/usr/local/bin`.
2. Put this repository where the job will read it, for example `/opt/cat-examples`.
3. Give the user that will run the job the license key, either in a file only that user can read:

   ```
   mkdir -p ~/.config/cat-examples
   cp integrations/cron/cat.env.example ~/.config/cat-examples/cat.env   # then put your key in it
   chmod 600 ~/.config/cat-examples/cat.env
   ```

   or stored by CAT with `catcli instance --setLicenseKey "<your key>"`, which keeps it in `~/.config/CAT/.catconfig` of that user; the scripts find it there when there is no key file. The key is per user: the job needs it under the user cron runs it as, not under yours. How the key works is on [Apply a license key](https://docs.justcat.it/how-to-guides/licensing-and-admin/apply-license-key/).
4. Run the script once by hand, as that user, before you schedule it: `integrations/cron/run-tests.sh`.
5. `crontab -e` as that user, and paste the line of [`crontab.example`](crontab.example), with your paths. To undo it, delete the line the same way.

## The files

| File | What it does |
|---|---|
| [`run-tests.sh`](run-tests.sh) | The plain run: the insurance sample project; its exit code is CAT's: `0` when every test passed, `10` when one did not. |
| [`run-smoke-then-the-rest.sh`](run-smoke-then-the-rest.sh) | The tests tagged `smoke` first, the rest only when they passed. |
| [`crontab.example`](crontab.example) | The crontab line: every night at 2:15, output appended to a log. |
| [`cat.env.example`](cat.env.example) | The key file the scripts read, with a placeholder instead of a key. |
| [`pipeline-tests.cat.yaml`](pipeline-tests.cat.yaml) | The small project the second script runs. |

## Run it

`-p` names the project file, `-l Error` makes CAT print the rows that broke a rule when a test fails, `-i smoke` runs only the tests with the tag `smoke`, `-e smoke` runs only the tests without it. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes).

cron has no screen and no test report, so there are two places to look: the log file the crontab line appends to, and the exit code, which a monitoring tool watching the job can read. A scheduler is an autonomous run for CAT, which is why the key is needed.

With the data of this repository, as of 3 December 2026. Totals copied from real runs of the scripts.

| Script | Totals | Exit code |
|---|---|---|
| `run-tests.sh` | `😺 passed: 42     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| `run-smoke-then-the-rest.sh`, first step | `😺 passed: 3     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0` | 0 |
| `run-smoke-then-the-rest.sh`, second step | `😺 passed: 1     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | 10 |

The second script ends with exit code 10 because two of the six tests fail on purpose, as explained below. One test of the insurance project checks that its data is at most a week old, so from about a week after 3 December 2026 the plain run ends with 10 too, and it is right to; see the [insurance sample project](../../sample-projects/insurance/).

The log of a run, shortened to the lines the script adds and the totals:

```
2026-12-03T16:05:06Z start
😺 passed: 42     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
2026-12-03T16:05:09Z catcli exit code 0
```

## What to look at in the scripts

- **Everything the run needs is in the script.** cron starts a job with no profile and, usually, a `PATH` of `/usr/bin:/bin`, so the scripts name `catcli` with its full path (`CATCLI` changes it), read the key from a file, and change into the repository's folder themselves.
- **The key file is optional.** Without it the scripts use the key CAT stored for the user.
- **The time stamps are in UTC**, written with `date -u` and a format of the POSIX `date`, so the scripts do not depend on the `date` of one system.
- **The crontab line redirects the output** to a log with `>> ... 2>&1`; without it cron mails the output or drops it.
- **The second script stops after the first `catcli`** when it did not exit with `0`, and ends with that exit code.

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

- [CAT in cron](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/cat-in-cron/): the guide, which runs the PowerShell module from a PowerShell script.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [Windows Task Scheduler](../windows-task-scheduler/) and [SQL Server Agent](../sql-server-agent/): the same job on Windows.
