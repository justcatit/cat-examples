"""Writes dim_product.csv, the product dimension of the warehouse, from data/shop/products.csv.

The warehouse files in data/warehouse have no product dimension; the Power BI project and the
sample projects that use it need one. Standard library only; running it again writes the same file.
"""
import csv
from pathlib import Path

here = Path(__file__).resolve().parent
with open(here.parent / "shop" / "products.csv", newline="", encoding="utf-8") as f:
    products = list(csv.DictReader(f))

# The warehouse went live on 5 January 2026 with every product of that day, like dim_customer.
with open(here / "dim_product.csv", "w", newline="", encoding="utf-8") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["product_key", "product_id", "product_name", "category", "unit_price", "loaded_at"])
    for key, p in enumerate(products, start=1):
        out.writerow([key, p["product_id"], p["name"], p["category"], p["unit_price"], "2026-01-05 02:00:00"])
