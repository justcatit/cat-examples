"""Writes the two warehouses of the migration as CSV files: old/ and new/.

Standard library only. The files are committed, so nobody has to run this. Running it again
writes the same files.

    old/  the shop's old warehouse, the tables as they are on SQL Server today. Built from
          data/shop and the customer keys of data/warehouse; the one change is that customer 4
          is spelled with the accents of her name, "Clára Horák", where data/shop writes
          "Clara Horak". Nothing is wrong in it: the migration is tested against it.
    new/  the new platform as it is after wave 3 of 4. What went wrong on the way, on purpose:
          - dim_customer: customer 50 was not loaded, and the name of customer 4 was damaged:
            the export wrote it in UTF-8 and the load read it as Windows-1252, so every "á"
            became "Ã¡" and "Clára Horák" became "ClÃ¡ra HorÃ¡k"
          - fact_orders: the totals of three orders were rounded to whole euros (the column
            was created as decimal(10,0) instead of decimal(10,2)), 113.40 became 113
          - fact_payments: the column amount is called payment_amount, and four payments have
            the date they had when wave 3 copied the table: the old warehouse corrected them
            afterwards, one day earlier, and nobody copied the correction
          agg_daily_revenue, wave 4, is not migrated yet, so it has no file.

    python make_data.py
"""
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

here = Path(__file__).resolve().parent
data = here.parents[3] / "data"


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def write(folder, name, header, rows):
    (here / folder).mkdir(exist_ok=True)
    with open(here / folder / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)
    print(f"{folder}/{name}.csv: {len(rows)} rows")


_, wh_customers = read(data / "warehouse" / "dim_customer.csv")
customer_key = {r[1]: r[0] for r in wh_customers}              # customer_id -> customer_key
_, customers = read(data / "shop" / "customers.csv")
_, products = read(data / "shop" / "products.csv")
product_key = {p[0]: str(i) for i, p in enumerate(products, start=1)}
_, orders = read(data / "shop" / "orders.csv")
_, lines = read(data / "shop" / "order_lines.csv")
_, payments = read(data / "shop" / "payments.csv")

old = {}
old["dim_country"] = (["country_code", "country_name"],
                      [["AT", "Austria"], ["CZ", "Czechia"], ["DE", "Germany"],
                       ["NL", "Netherlands"], ["PL", "Poland"], ["SK", "Slovakia"]])
days = [date(2026, 1, 5) + timedelta(d) for d in range((date(2026, 6, 30) - date(2026, 1, 5)).days + 1)]
old["dim_date"] = (["date_key", "full_date", "year", "month", "day_of_week"],
                   [[d.strftime("%Y%m%d"), d.isoformat(), d.year, d.month, d.isoweekday()] for d in days])
old["dim_product"] = (["product_key", "product_id", "product_name", "category", "unit_price"],
                      [[product_key[p[0]], p[0], p[1], p[2], p[3]] for p in products])
ACCENTED = {"4": "Clára Horák"}
old["dim_customer"] = (["customer_key", "customer_id", "customer_name", "email", "country_code", "created_on"],
                       sorted([[customer_key[c[0]], c[0], ACCENTED.get(c[0], c[1]), c[2], c[3], c[4]]
                               for c in customers],
                              key=lambda r: int(r[0])))
# an order of an unknown customer is booked on the key -1, as the warehouse always did
old["fact_orders"] = (["order_id", "customer_key", "order_date", "order_status", "order_total"],
                      [[o[0], customer_key.get(o[1], "-1"), o[2], o[3], o[4]] for o in orders])
old["fact_order_lines"] = (["order_id", "line_number", "product_key", "quantity", "unit_price"],
                           [[l[0], l[1], product_key[l[2]], l[3], l[4]] for l in lines])
old["fact_payments"] = (["payment_id", "order_id", "paid_on", "amount", "method"], payments)
per_day = defaultdict(lambda: [0, 0.0])
for o in orders:
    per_day[o[2]][0] += 1
    per_day[o[2]][1] += float(o[4])
old["agg_daily_revenue"] = (["order_date", "orders", "revenue"],
                            [[d, n, f"{r:.2f}"] for d, (n, r) in sorted(per_day.items())])
# a table nobody remembers; it is not in the migration plan
old["staging_import_2019"] = (["import_id", "file_name", "imported_on"],
                              [[i, f"orders_2019_{i:02d}.csv", f"2019-{i:02d}-01"] for i in range(1, 6)])
for name, (header, rows) in old.items():
    write("old", name, header, rows)

new = {name: (header, [list(map(str, r)) for r in rows]) for name, (header, rows) in old.items()
       if name not in ("agg_daily_revenue", "staging_import_2019")}

header, rows = new["dim_customer"]
rows = [r for r in rows if r[1] != "50"]
for r in rows:
    if r[1] == "4":
        r[2] = r[2].encode("utf-8").decode("cp1252")
new["dim_customer"] = (header, rows)

header, rows = new["fact_orders"]
rounded = 0
for r in rows:
    if rounded < 3 and Decimal(r[4]) != Decimal(r[4]).to_integral_value():
        r[4] = str(Decimal(r[4]).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        rounded += 1
new["fact_orders"] = (header, rows)

header, rows = new["fact_payments"]
header = [("payment_amount" if h == "amount" else h) for h in header]
# the old warehouse moved these four a day earlier after the copy; the new platform kept the date before
for r in rows[2:6]:
    r[2] = (datetime.strptime(r[2], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
new["fact_payments"] = (header, rows)

for name, (header, rows) in new.items():
    write("new", name, header, rows)
