"""Writes the files of this example that are not text: tests.xlsx and tests.duckdb, and the
two CSV files. You do not need to run it; the files are committed. It is here so that
you can see how they were made.

Needs `pip install duckdb openpyxl`. Run it from this folder.
"""
import csv
import os

import duckdb
from openpyxl import Workbook

TESTS = [
    ("Smoke", "The shop has orders",
     "The orders file has no rows. The load delivered an empty file.",
     "SELECT 1 FROM \"Shop\".\"orders\" LIMIT 1",
     "set is not empty", "owner-sales"),
    ("Validity", "Every product has a positive price",
     "A product has a price of zero or less. It would be given away or its sales would count as a loss.",
     "SELECT product_id, unit_price FROM \"Shop\".\"products\" WHERE unit_price <= 0",
     "set is empty", "owner-sales"),
    ("Validity", "Every payment method is a known one",
     "A payment has a method that is not on the list. The finance report groups by method and would show a group nobody expects.",
     "SELECT payment_id, method FROM \"Shop\".\"payments\" WHERE method NOT IN ('bank transfer', 'card', 'cash on delivery')",
     "set is empty", "owner-finance"),
    ("Business rules", "No payment is higher than its order",
     "A payment is larger than the total of the order it pays.",
     "SELECT p.payment_id, p.order_id, p.amount, o.total FROM \"Shop\".\"payments\" AS p JOIN \"Shop\".\"orders\" AS o ON o.order_id = p.order_id WHERE p.amount > o.total",
     "set is empty", "owner-finance"),
]


def rows():
    # Every test reads the data source Shop, so the column is added here.
    for suite, name, description, query, expectation, tags in TESTS:
        yield [suite, name, description, "Shop", query, expectation, tags]


HEADER = ["Suite", "Name", "Description", "Data source", "Query", "Expectation", "Tags"]

wb = Workbook()
ws = wb.active
ws.title = "Tests"
ws.append(HEADER)
for r in rows():
    ws.append(r)
wb.save("tests.xlsx")

with open("tests.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(HEADER)
    w.writerows(rows())

with open("data_sources.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Name", "Provider", "Technology", "Connection string"])
    w.writerow(["Shop", "Csv@2", "Csv", "../../data/shop/*.csv"])

if os.path.exists("tests.duckdb"):
    os.remove("tests.duckdb")
con = duckdb.connect("tests.duckdb")
con.execute("""CREATE TABLE cat_test (
    suite VARCHAR, name VARCHAR NOT NULL, description VARCHAR, data_source VARCHAR,
    query VARCHAR NOT NULL, expectation VARCHAR NOT NULL, tags VARCHAR)""")
con.executemany("INSERT INTO cat_test VALUES (?, ?, ?, ?, ?, ?, ?)", list(rows()))
con.close()
