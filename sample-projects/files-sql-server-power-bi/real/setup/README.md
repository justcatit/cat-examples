# Build the landscape

SQL Server database `cat_examples_shop`, with the staging tables and the warehouse of the shop. Run
the three scripts in order, with `sqlcmd` or any other client:

```
sqlcmd -S localhost -U <user> -P <password> -C -i 00-create-database.sql
sqlcmd -S localhost -U <user> -P <password> -C -i 01-create-tables.sql
sqlcmd -S localhost -U <user> -P <password> -C -i 02-load.sql
```

`-C` trusts the server certificate, as a local server needs. `01-create-tables.sql` drops the
tables and makes them again, so running the three scripts again gives the same database. To
remove everything: `DROP DATABASE cat_examples_shop;`.

`02-load.sql` is written by [`make_load_script.py`](make_load_script.py) from the CSV files of
[`data/`](../../../../data/): `staging.*` from `data/shop`, `dwh.*` from `data/warehouse` and
`data/power-bi`. You do not need to run the Python script; it is here so that every row can be
traced. Python 3, standard library only.
