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
| [`sample-projects/`](sample-projects/) | Whole projects as a data team would keep them, testing a solution from its sources to its reports. |
| [`data/`](data/) | The small data set the examples share: CSV files and two workbooks. |

This is the beginning: each folder has its first example, and more are being added.

## Run an example

1. Install CAT CLI: [installation](https://docs.justcat.it/reference/cat-cli/installation/).
   It runs on Windows and Linux, and on macOS as a preview.
2. Sign in once, in two steps. The first sends a code to your e-mail, the second uses it:

   ```
   catcli signin --email you@example.com
   catcli signin --email you@example.com --code 123456
   ```

   More in [signin](https://docs.justcat.it/reference/cat-cli/signin/).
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
free Starter plan, when you run them yourself on your own machine. A run inside a container
or a pipeline needs the Enterprise plan. What each plan includes is on
[Compare plans](https://docs.justcat.it/compare-plans/).

## Working with a coding agent

The project files are plain YAML, so an agent can read and write them like any other code.
The [CAT skills](https://github.com/justcatit/cat-skills) teach it how to propose, write,
run and diagnose tests; the examples here are what the result looks like.

## Licence

[MIT](LICENSE). Copy what you need into your own projects.
