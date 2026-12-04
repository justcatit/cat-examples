# Azure DevOps classic releases: CAT in a release pipeline

How to run a CAT project in a classic release, the release pipelines you build in the web interface instead of in YAML, with the place of the data kept out of the project file.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

**Tried by us:** the project file opened and ran with the environment variable set, and with the variable missing; the script of the task ran on a Linux machine with the license key only in `CAT_LICENSE_KEY`. A classic release is a form in the web interface, so there is no file to copy: the settings below were not tried in Azure DevOps and are written from its interface and the CAT guide.

**Runs after a clone:** no. It needs a release pipeline of your own, the variables below and an Enterprise license key.

## Set up

A classic release pipeline has no YAML file, so the task's script and its settings are given here as text.

1. **Artifact.** Add this repository, or a repository of yours with `integrations/azure-devops-classic-releases` and `data/shop` in it, as the artifact of the release, with the source alias `examples`. The files land under `$(System.DefaultWorkingDirectory)/_examples/`.
2. **Variables** (the release's **Variables** tab): `CatVersion`, for example `3.3.0`, pinned; `CatLicenseKey`, your Enterprise license key, locked as a secret; `ShopFiles`, `../../data/shop/*.csv`, locked as a secret. A variable can have a different value for each environment, which is how a TEST and a PROD stage keep different connection strings.
3. **Task 1, Bash**, type inline, with the script below. Under **Environment Variables** of the task map the variables, because a secret variable is not passed to a task unless the task maps it:

   | Name | Value |
   |---|---|
   | `CAT_VERSION` | `$(CatVersion)` |
   | `CAT_LICENSE_KEY` | `$(CatLicenseKey)` |
   | `SHOP_FILES` | `$(ShopFiles)` |

   ```bash
   set -e
   cd "$AGENT_TEMPDIRECTORY"
   curl -fLO "https://docs.justcat.it/releases/cat-cli-${CAT_VERSION}-linux-x64.tar.gz"
   curl -fLO "https://docs.justcat.it/releases/cat-cli-${CAT_VERSION}-linux-x64.tar.gz.sha256"
   sha256sum -c "cat-cli-${CAT_VERSION}-linux-x64.tar.gz.sha256"
   mkdir -p "$HOME/.local/opt/catcli" "$HOME/.local/bin"
   tar -xzf "cat-cli-${CAT_VERSION}-linux-x64.tar.gz" -C "$HOME/.local/opt/catcli"
   ln -sfn "$HOME/.local/opt/catcli/catcli" "$HOME/.local/bin/catcli"
   export PATH="$HOME/.local/bin:$PATH"
   catcli run -p "$(System.DefaultWorkingDirectory)/_examples/integrations/azure-devops-classic-releases/release-tests.cat.yaml" -l Error
   ```

4. **Task 2, Publish Test Results**: format **JUnit**, search folder `$(System.DefaultWorkingDirectory)`, test results files `**/TestResults/*.xml`. Under **Control Options** set **Run this task** to run even if a previous task has failed, because a red task otherwise skips what follows it.
5. The agent job needs a Linux agent with `curl` and ICU, the Unicode library CAT CLI needs.

## The files

| File | What it does |
|---|---|
| [`release-tests.cat.yaml`](release-tests.cat.yaml) | The small project the release runs. Its data source reads where the CSV files are from the environment variable `SHOP_FILES`. |

## Run it

`-p` names the project file, and `-l Error` makes CAT print the rows that broke a rule when a test fails. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/).

`catcli run` exits with `0` when every selected test passed and with `10` when one did not (it also exits with `10` when no test was selected); other codes mean the run itself did not complete, for example `8` for a license key CAT cannot use. The list is on [the CLI introduction](https://docs.justcat.it/reference/cat-cli/introduction/#exit-codes). The task fails when the script exits with a non-zero code, and the release stage with it.

On a laptop you run the same project file without any change. Set the variable first, in the folder of the project file:

```
export SHOP_FILES="../../data/shop/*.csv"
catcli run -p release-tests.cat.yaml -l Error
```

With the data of this repository, as of 3 December 2026:

| Run | Totals | Exit code |
|---|---|---|
| all six tests | `😺 passed: 4     😿 failed: 2     🙀 error: 0     🐱 inconclusive: 0` | 10 |
| `SHOP_FILES` not set | `😺 passed: 0     😿 failed: 0     🙀 error: 6     🐱 inconclusive: 0` | 10 |

Two tests fail on purpose, as explained below, so the release stage ends red. Without the variable CAT cannot find any file and every test ends with an error, which is also exit code `10`: the log of a red release says which of the two it was. The report goes to `TestResults/cat-junit.xml` next to the project file, and the second task publishes it. A run on a laptop needs a plan that allows outputs, which Starter does not, because the project asks for one.

## What to look at in the project file

- **`Connection string: "%SHOP_FILES%"`.** CAT replaces `%NAME%` in the project file with the environment variable `NAME` when it opens the project, so the connection string, or here the place of the files, lives in the release's secret variable and not in the repository. See [Environment variables in project files](https://docs.justcat.it/reference/project-file/environment-variables/) and the [guide for this very case](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/ados-classic-releases/).
- **`Output: - Format: junit`** asks for a JUnit report, which the second task reads. See [JUnit](https://docs.justcat.it/reference/outputs/junit/).
- The project has six tests, three tagged `smoke` that pass and three tagged `rules`, of which two fail on purpose: the shop data has flaws planted in it, order 1018 belongs to customer 999, who does not exist, and order 1024 has a line with the quantity -2. `Tags` is a property of a test, see [test properties](https://docs.justcat.it/reference/tests/properties/); `Expectation: set is empty` passes when the test's query returns no row, see [set is empty](https://docs.justcat.it/reference/tests/expectations/set-is-empty/).
- `Provider: Csv@2` names the driver CAT uses to read the CSV files, and `@2` is its version ([providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology: Csv` is only the label CAT Studio shows for the data source ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)); CAT CLI does not read it.

## Read more

- [CAT in Azure DevOps Classic Releases](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/ados-classic-releases/): the guide with screenshots, which runs the PowerShell module.
- [Integrations](https://docs.justcat.it/reference/integrations/): plan, key, tool, secrets, results and exit codes on one page.
- [Azure DevOps YAML pipelines](../azure-devops/): the same job as a file.
