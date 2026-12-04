# CAT examples

Whole CAT projects you can read, copy and run.

[CAT](https://justcat.it) is an AI-native data quality toolkit. A test is a query and an
expectation about what comes back; a project file holds the tests, the data sources they run
against and where the results go. The [documentation](https://docs.justcat.it) describes
every property. This repository shows them in context: the files, the folders and the setup
of projects that work.

## What is here

| Folder | What you find there |
|---|---|
| [`starting-projects/`](starting-projects/) | A small project per technology. Copy the folder, change the connection, and you have a project that runs against your own data. |
| [`testing-patterns/`](testing-patterns/) | What to test and how: the shapes most data tests take, each as a project with its data. |
| [`concepts/`](concepts/) | How a project is put together, one idea per folder. |
| [`integrations/`](integrations/) | The pipeline and scheduler code that runs a project unattended: whole files you copy, one folder per platform. |
| [`sample-projects/`](sample-projects/) | Whole projects as a data team would keep them, testing a solution from its sources to its reports. |
| [`data/`](data/) | The small data set the examples share: CSV files, two workbooks and a Power BI project. |

### Starting projects

One folder per technology, from CSV files to Snowflake, and one project with several
technologies: the [list](starting-projects/) says which of them we ran against a real system.

### Testing patterns

| Folder | The question it answers |
|---|---|
| [`find-problems/`](testing-patterns/find-problems/) | Which rows break a rule? The shape most data tests have. |
| [`smoke-tests/`](testing-patterns/smoke-tests/) | Is there data where data should be? |
| [`compare-data-across-systems/`](testing-patterns/compare-data-across-systems/) | Do two systems hold the same data? |
| [`incremental-loads/`](testing-patterns/incremental-loads/) | Did a load that takes only what changed skip, miss or double anything? |
| [`schemas-and-metadata/`](testing-patterns/schemas-and-metadata/) | Are the tables and columns the ones the design says? |
| [`compliance-rules/`](testing-patterns/compliance-rules/) | Is an erased person gone, is a column masked, is nothing kept too long? |
| [`files-before-the-load/`](testing-patterns/files-before-the-load/) | Is a delivered file fit to be loaded? |

### Concepts

| Folder | What it shows |
|---|---|
| [`expectations/`](concepts/expectations/) | The five expectations, each with a test that passes and one that fails. |
| [`generate-tests-from-metadata/`](concepts/generate-tests-from-metadata/) | One test written once and run for every table. |
| [`environment-variables/`](concepts/environment-variables/) | Paths, dates, hosts and passwords kept outside the project file. |
| [`organize-tests/`](concepts/organize-tests/) | Tests in one file or split over several, and how to run a part of them. |
| [`lists/`](concepts/lists/) | Tests, data sources and queries kept in a workbook, a CSV file or a database table. |
| [`outputs/`](concepts/outputs/) | Where the results of a run go: files and a table with the history. |
| [`pipeline-and-studio/`](concepts/pipeline-and-studio/) | One project file for CAT Studio and for a pipeline. |

### Integrations

Azure DevOps, GitHub Actions, GitLab, Jenkins, cron, Windows Task Scheduler, SQL Server Agent
and Apache Airflow: the [list](integrations/) has a folder for each.

### Sample projects

| Folder | What it tests |
|---|---|
| [`insurance/`](sample-projects/insurance/) | An insurance portfolio that arrives as Excel exports from three systems. |
| [`files-sql-server-power-bi/`](sample-projects/files-sql-server-power-bi/) | A web shop from its files through SQL Server to its Power BI report. |
| [`databases-databricks-power-bi/`](sample-projects/databases-databricks-power-bi/) | Three source databases, a Databricks lakehouse and a Power BI model. |
| [`migration/`](sample-projects/migration/) | A warehouse moved from SQL Server to Databricks, wave by wave. |

The last three come as a pair: the project on its real stack, and a twin on files that runs
after a clone.

## Run an example

1. Install CAT CLI: [installation](https://docs.justcat.it/reference/cat-cli/installation/).
   It runs on Windows and Linux, and on macOS as a preview. The examples were run with CAT
   CLI 3.3.0; use that version or a newer one. An older CAT does not know everything they use
   and ends some of their tests with Error.
2. Sign in once, in two steps. The first sends a code to your e-mail, the second uses it:

   ```
   catcli signin --email you@example.com
   catcli signin --email you@example.com --code 123456
   ```

   More in [signin](https://docs.justcat.it/reference/cat-cli/signin/). With an Enterprise
   license key you skip this step: put the key into the environment variable
   `CAT_LICENSE_KEY`, and CAT needs no sign-in
   ([the license key](https://docs.justcat.it/reference/integrations/#sign-in-the-license-key)).
3. Clone this repository and run a project:

   ```
   git clone https://github.com/justcatit/cat-examples.git
   cd cat-examples/testing-patterns/find-problems
   catcli run -p find-problems.cat.yaml -l Error
   ```

`-p` names the project file. `-l` is the logging level; with `-l Error` the run also prints
the details of every test that did not pass: the rows that broke the rule. All options are
on [run](https://docs.justcat.it/reference/cat-cli/run/). A test ends as Passed, Failed,
Error or Inconclusive; [Results](https://docs.justcat.it/reference/tests/results/) says what
each means.

The same project files open in [CAT Studio](https://docs.justcat.it/get-started/cat-studio/),
the Windows desktop application, where you run one test with a click and see its rows.

Every README says whether its example runs right after a clone. Those that do run on the
free Starter plan, when you run them yourself on your own machine; the plan has 500 checks a
day, and a test that passes or fails is one check. A run inside a container
or a pipeline needs the Enterprise plan. What each plan includes is on
[Compare plans](https://docs.justcat.it/compare-plans/).

## Working with a coding agent

The project files are plain YAML, so an agent can read and write them like any other code.
The [CAT skills](https://github.com/justcatit/cat-skills) teach it how to propose, write,
run and diagnose tests; the examples here are what the result looks like.

## Licence

[MIT](LICENSE). Copy what you need into your own projects.
