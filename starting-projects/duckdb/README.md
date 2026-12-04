# Starting project: DuckDB

A complete small project that tests a DuckDB database file, and through it a Parquet file and a JSON file. Copy the folder and make it yours.

Installing CAT and signing in are in the [README of the repository](../../README.md#run-an-example).

**Runs after a clone:** yes, started from this folder. A relative `DataSource` is resolved against the folder CAT is started from, not against the project file.

**Run by us against a real system:** yes, the project is run as written; DuckDB has no server, the database is a file of this folder.

```
cd starting-projects/duckdb
catcli run -p duckdb.cat.yaml -l Error
```

```
😺 passed: 4     😿 failed: 0     🙀 error: 0     🐱 inconclusive: 0
```

Started from another folder, the first test ends in Error: `Cannot open database ".../shop.duckdb" in read-only mode: database does not exist`, with the path of the folder you started from. An absolute path in `DataSource` is not enough here: the views name their files without a path, and those are looked for in the folder the run starts from as well, so the Parquet and JSON tests end in Error (`No files found that match the pattern "products.parquet"`). Start the run from this folder ([DuckDB@1](https://docs.justcat.it/reference/data-sources/providers/duckdb-1/#connection-string)).

`-p` names the project file. `-l Error` sets the logging level so that a test that did not pass prints its details. All options are on [run](https://docs.justcat.it/reference/cat-cli/run/). `Provider` names the component CAT connects with; the number after the `@` is its version ([why providers have versions](https://docs.justcat.it/reference/data-sources/providers/introduction/#versions), [all providers](https://docs.justcat.it/reference/data-sources/providers/overview/)). `Technology` is only a label: CAT Studio shows its icon and its connection form, and the other tools ignore it ([technologies](https://docs.justcat.it/reference/data-sources/technologies/)).

## What you need

- **Installed beyond CAT:** nothing on Linux. On Windows the Microsoft Visual C++ Redistributable, which most machines already have.
- **Internet access:** DuckDB loads its extensions from `extensions.duckdb.org` the first time a query needs them ([DuckDB@1 prerequisites](https://docs.justcat.it/reference/data-sources/providers/duckdb-1/#prerequisites)).

## What is in the folder

| File | What it is |
|---|---|
| [`duckdb.cat.yaml`](duckdb.cat.yaml) | The project: one data source and four tests. |
| `shop.duckdb` | The database: a table `customers`, a view `products` over `products.parquet`, a view `orders` over `orders.json`. |
| `products.parquet`, `orders.json` | The shop's products and orders, as a Parquet file and a JSON file. |
| [`create_database.py`](create_database.py) | Wrote the three files above from the CSV files of [`data/shop`](../../data/shop/). You do not need it: the files are committed. It needs Python and `pip install duckdb`. |

## What is in the project

- **The data source** uses the provider `DuckDB@1`. `DataSource` is the path to the database file; `access_mode=READ_ONLY` opens it read-only, so nothing a test does can change your data, and a mistyped path fails instead of creating an empty database. Every query is DuckDB's SQL.
- **CAT answers** is the connectivity test, `SELECT 'cat'`. It asks for no table, so it passes as soon as CAT runs. `Expectation: set is not empty` means that the test passes when the query returns at least one row ([set is not empty](https://docs.justcat.it/reference/tests/expectations/set-is-not-empty/)).
- **The customers table has rows** expects at least one row in a table of the database file.
- **The Parquet file holds 20 products** and **The JSON file holds 200 orders** expect an exact number of rows (`Expectation: set row count`, with `Expected row count`, [set row count](https://docs.justcat.it/reference/tests/expectations/set-row-count/)). The views read the files when the query runs, so this is how CAT tests Parquet, JSON and the other files DuckDB reads, which have no provider of their own ([Test Parquet, JSON and other files with DuckDB](https://docs.justcat.it/how-to-guides/data-platforms/test-parquet-json-and-other-files-with-duckdb/)). The views name the files without a path, so they too are found from the folder the run starts in.

`create_database.py` sets `storage_compatibility_version` when it writes the database. The DuckDB engine inside CAT reads files up to a certain format, and a file written by a newer DuckDB without that setting does not open ([Files from a newer DuckDB](https://docs.justcat.it/reference/data-sources/providers/duckdb-1/#files-from-a-newer-duckdb)).

Every test has a `Suite`, which groups tests, and a `Description` that says what is wrong when the test fails. The `Description` is printed with the failure, so it is written for the person who will read it then ([test properties](https://docs.justcat.it/reference/tests/properties/)).

## Make it yours

1. Prepare your database outside CAT, with DuckDB's own client or your pipeline, and close it: one writer or many readers can hold a file, never both. Change `DataSource` to its path.
2. Keep the connectivity test. Replace the others with the first things you want to know about your tables and views.

## Read more

- [DuckDB@1](https://docs.justcat.it/reference/data-sources/providers/duckdb-1/) in the documentation: the connection string, the locking, the types and the in-memory databases.
- [Testing patterns](../../testing-patterns/): what to test next; [find problems](../../testing-patterns/find-problems/) is the usual first shape.
- [Starting projects](../): the other technologies.
