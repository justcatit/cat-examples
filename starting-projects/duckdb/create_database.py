"""Writes the files this example tests: shop.duckdb, products.parquet and orders.json.

Run it from this folder with Python and the duckdb package (pip install duckdb). You do not
need to: the files are committed. It is here so that every row can be traced; running it
again writes the same rows.
"""
import duckdb

SHOP = "../../data/shop"

con = duckdb.connect("shop.duckdb", config={"storage_compatibility_version": "v1.5.6"})

# A table inside the database file.
con.execute(f"CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv_auto('{SHOP}/customers.csv')")

# A Parquet file and a JSON file next to the database, and a view over each, so that CAT
# tests them like tables. A view reads its file when it is queried.
con.execute(f"COPY (SELECT * FROM read_csv_auto('{SHOP}/products.csv') ORDER BY product_id) TO 'products.parquet' (FORMAT parquet)")
con.execute(f"COPY (SELECT * FROM read_csv_auto('{SHOP}/orders.csv') ORDER BY order_id) TO 'orders.json' (FORMAT json, ARRAY true)")
con.execute("CREATE OR REPLACE VIEW products AS SELECT * FROM read_parquet('products.parquet')")
con.execute("CREATE OR REPLACE VIEW orders AS SELECT * FROM read_json_auto('orders.json')")
con.close()
