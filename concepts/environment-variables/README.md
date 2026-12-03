# Concept: environment variables

A value that does not belong in the project file stays outside it: a path, a window of
dates, a host, a password. In the file you write the name of an environment variable between
percent signs, `%ORDERS_FROM%`, and CAT replaces it with the value when it reads the project.
The file stays the same and goes into Git; the value changes with the machine, the
environment or the day.

## Three projects

| Project | What comes from a variable | Runs after a clone |
|---|---|---|
| [`date-window.cat.yaml`](date-window.cat.yaml) | the window of dates the tests look at | yes, it has a default |
| [`data-folder.cat.yaml`](data-folder.cat.yaml) | the folder of the data | after you set `SHOP_DATA` |
| [`secret-in-a-connection-string.cat.yaml`](secret-in-a-connection-string.cat.yaml) | the host and the password of a SQL Server | no: it needs your SQL Server, and `SHOP_DB_HOST` and `SHOP_DB_PASSWORD` set |

In each, `Provider` is what CAT uses to reach the data and `@2` is its version, see
[providers](https://docs.justcat.it/reference/data-sources/providers/overview/) and
[what a provider is](https://docs.justcat.it/reference/data-sources/providers/introduction/);
`Technology` is only the label CAT Studio shows for the data source, see
[technologies](https://docs.justcat.it/reference/data-sources/technologies/).

The rules, in short. Everything is on
[environment variables](https://docs.justcat.it/reference/project-file/environment-variables/).

- `%NAME%` is replaced wherever a value is read: in a connection string, in a query, in a name,
  in a path. A key, the word before the colon, is never replaced.
- It is replaced **only when a variable of that name exists**. When it does not, the text
  stays as it is, and CAT says nothing. That is why `LIKE '%SMITH%'` in a query is left alone as long as no variable is called
  `SMITH` (`LIKE '%PATH%'` would be replaced, and there is no escape), and why a
  misspelled name reaches the provider with its percent signs.
- A plain YAML value must not start with a percent sign. Put it in quotes.
- On Windows a variable name is not case-sensitive; on Linux and macOS it is.

## The window of dates

```
cd concepts/environment-variables
catcli run -p date-window.cat.yaml
```

```
😺 passed: 2     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

The two tests look at the orders between `ORDERS_FROM` and `ORDERS_TO`. Without the variables the
window is the whole of 2026, which is what the file says:

```yaml
WHERE order_date >= coalesce(try_cast('%ORDERS_FROM%' AS DATE), DATE '2026-01-01')
```

When `ORDERS_FROM` does not exist, the query still has the text `'%ORDERS_FROM%'`. It is not a date, so
`try_cast` gives `NULL` and `coalesce` takes the date written after it. That is a way to give a
variable a default, with the SQL of the data source; CAT has no syntax for it. DuckDB SQL here; other databases have their own `try_cast`.

Set both variables, for one run only. In bash:

```
ORDERS_FROM=2026-02-01 ORDERS_TO=2026-02-28 catcli run -p date-window.cat.yaml -l Error
```

and in PowerShell, where the variable stays in the session until you remove it:

```
$Env:ORDERS_FROM = '2026-02-01'; $Env:ORDERS_TO = '2026-02-28'
catcli run -p date-window.cat.yaml -l Error
Remove-Item Env:ORDERS_FROM, Env:ORDERS_TO
```

(`-l Error` makes a test that did not pass print its rows, and its query.) February has 31
orders and 5 are cancelled, 16.1 percent, above the 15 the second test allows:

```
😺 passed: 1     😿 failed: 1     🙀 error: 0     🐱 inconclusive: 0
```

```
[Window].[Orders in the window are not cancelled more than 15 percent] - details:
No row was expected, but at least 1 row exists.

┌───────┬──────────┐
│orders │cancelled │
╞═══════╪══════════╡
│31     │5         │
└───────┴──────────┘

Description: More than 15 percent of the orders in the window are cancelled. ...
First Query:

SELECT count(*) AS orders,
       count(*) FILTER (WHERE status = 'cancelled') AS cancelled
FROM "Shop"."orders"
WHERE order_date >= coalesce(try_cast('2026-02-01' AS DATE), DATE '2026-01-01')
  AND order_date <= coalesce(try_cast('2026-02-28' AS DATE), DATE '2026-12-31')
HAVING ...
```

(Shortened: the lines about `Maximum errors logged` and the rest of the query are left out.)
The query in the message is the one that ran, the variable replaced by its value. Keep
that in mind for secrets: do not put one in a query.

One more thing to see. With `ORDERS_FROM=2026-07-01` there is no order in the window, the first
test fails, and **the second passes**: its query returns no row, because it has nothing to
count. A rule written as "no row breaks it" holds for an empty window. Pair it with a test that
the window has data, as the first test does.

## The folder of the data

```
cd concepts/environment-variables
SHOP_DATA=../../data/shop catcli run -p data-folder.cat.yaml
```

in PowerShell `$Env:SHOP_DATA = '../../data/shop'` first. One test, and it passes.

```
😺 passed: 1     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

The value is a path, and for `Csv@2` a relative path is resolved against the folder of the project file.
Without the variable the project opens, `catcli show -p data-folder.cat.yaml` is fine, because
nothing reads the files yet. The run stops with exit code 1 and, after a long stack trace, this message:

```
Could not find a part of the path '.../concepts/environment-variables/%SHOP_DATA%'.
```

`%SHOP_DATA%` is in it, with the percent signs: the variable was not replaced, because the
process CAT runs in does not have it. Check in the session you run from: `echo "$SHOP_DATA"`
in bash, `$Env:SHOP_DATA` in PowerShell. Nothing printed means CAT will not see it either.
A variable set in a terminal is not in a terminal opened before, nor in CAT Studio started
before. How to define one on each system, for a user, for a machine and in a pipeline:
[use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/).

The quotes in `"%SHOP_DATA%/*.csv"` are needed. Without them the project does not open:

```
Failed to parse the project file. While scanning for the next token, found character that cannot start any token.
```

## A secret

```yaml
Connection string: "Server=%SHOP_DB_HOST%;Database=shop;User Id=cat_reader;Password=%SHOP_DB_PASSWORD%;TrustServerCertificate=true"
```

**Not runnable as it is.** The project needs a SQL Server with a database `shop`, a table
`dbo.orders` and a user `cat_reader` that may read it; this repository has none. It opens
without them (`catcli show -p secret-in-a-connection-string.cat.yaml --tests` exits 0, and lists the one test): CAT
connects when a test runs. To run it, set the two variables:

| Variable | What it is |
|---|---|
| `SHOP_DB_HOST` | the server, for example `localhost` |
| `SHOP_DB_PASSWORD` | the password of the user `cat_reader` |

A password is never written into a project file: the file is text, it is in Git, and what is in Git stays there.
Only the secret is a variable here, not the whole connection string; the user name is no secret.
The variable carries it into every pipeline too: the platform keeps the secret and puts it into the environment of the step that
runs CAT. When the password is wrong, the run fails with `Login failed for user 'cat_reader'`, and in that run the password was
not in the output; that was tried with an invented one. How to keep secrets out of a file, with integrated authentication and Microsoft Entra ID as
well: [work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/).

CAT Studio: if the variable is set in the session Studio was started from, a test shows the query
with the values filled in, once **Let me use environment variables** is on in Settings;
see [use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/).

## Studio and a pipeline

The same project file runs in [CAT Studio](../pipeline-and-studio/) and in a pipeline. What
differs is outside the file: the variables of the session on one side, the variables and the
secrets of the pipeline on the other.

## Read more

- [Environment variables](https://docs.justcat.it/reference/project-file/environment-variables/)
- [Use environment variables](https://docs.justcat.it/how-to-guides/organize-and-run-tests/use-environment-variables/)
- [Work with secrets](https://docs.justcat.it/how-to-guides/organize-and-run-tests/work-with-secrets/)
- [Pipeline and Studio](../pipeline-and-studio/): one project, two places to run it.
