"""Writes the three layers of the lakehouse as CSV files: bronze/, silver/ and gold/.

Standard library only. The files are committed, so nobody has to run this. Running it again
writes the same files.

    The lakehouse loads every night. At 1:30 bronze is rebuilt from a full export of the three
    source systems, silver is cleaned from it, and at 2:00 gold takes the orders of the day
    before (gold is the warehouse of data/warehouse, which has loaded nightly since it went live
    on 5 January 2026). The files are the layers as the last night left them, the night of
    28 to 29 June: the orders end on 26 June, the payments on 28 June.

    bronze/  the export of that night, as it arrived, with the column _ingested_at, the time of
             the load. Two things went wrong on the way, on purpose:
             - order 1185 was loaded twice: the load of the orders ran again at 1:50 and
               appended its rows instead of replacing them
             - payments 5008 and 5100 never arrived
    silver/  bronze, cleaned: one row per key (the latest load wins), text trimmed, e-mail
             addresses and statuses in lower case, no _ingested_at. It does not correct the
             shop's own flaws (an order of an unknown customer, a negative quantity, ...).
    gold/    the warehouse of data/warehouse as it is, plus dim_product, which that folder
             does not have, loaded once when the warehouse went live. Only dim_product is
             written here; the other three tables are read from data/warehouse by the project
             file.

    python make_layers.py
"""
import csv
from pathlib import Path

here = Path(__file__).resolve().parent
shop = here.parents[3] / "data" / "shop"

LOADED = "2026-06-29 01:30:00"
RERUN = "2026-06-29 01:50:00"
DUPLICATED_ORDER = "1185"
LOST_PAYMENTS = {"5008", "5100"}
KEYS = {
    "customers": ["customer_id"],
    "orders": ["order_id"],
    "order_lines": ["order_id", "line_number"],
    "payments": ["payment_id"],
    "products": ["product_id"],
}


def read(name):
    with open(shop / f"{name}.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def write(folder, name, header, rows):
    (here / folder).mkdir(exist_ok=True)
    with open(here / folder / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)
    print(f"{folder}/{name}.csv: {len(rows)} rows")


for name, key in KEYS.items():
    header, rows = read(name)
    bronze = [r + [LOADED] for r in rows]
    if name == "orders":
        bronze += [r + [RERUN] for r in rows if r[0] == DUPLICATED_ORDER]
    if name == "payments":
        bronze = [r for r in bronze if r[0] not in LOST_PAYMENTS]
    write("bronze", name, header + ["_ingested_at"], bronze)

    # silver: the latest load of every key
    index = [header.index(k) for k in key]
    latest = {}
    for r in bronze:
        latest[tuple(r[i] for i in index)] = r[:-1]
    silver = []
    for r in latest.values():
        r = [v.strip() for v in r]
        if "email" in header:
            r[header.index("email")] = r[header.index("email")].lower()
        if "status" in header:
            r[header.index("status")] = r[header.index("status")].lower()
        silver.append(r)
    write("silver", name, header, silver)

# gold.dim_product: the product dimension of the warehouse, one row per product
header, products = read("products")
write("gold", "dim_product",
      ["product_key", "product_id", "product_name", "category", "unit_price", "loaded_at"],
      [[key, p[0], p[1], p[2], p[3], "2026-01-05 02:00:00"] for key, p in enumerate(products, start=1)])
