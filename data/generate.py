"""Writes the data set used by the examples.

The files it writes are committed, so nobody has to run it. It is here so that you can see
where every row comes from. The seed and the dates are fixed: a rerun writes the same files.

    pip install openpyxl
    python data/generate.py

The shop comes first. Everything else is derived from it: the warehouse copy of the shop,
the design workbook, a partner delivery and the files about personal data.
"""
import csv
import io
import random
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook

DATA = Path(__file__).parent

SHOP = DATA / "shop"
FIRST_DAY = date(2026, 1, 5)
LAST_DAY = date(2026, 6, 30)

FIRST_NAMES = ["Anna", "Ben", "Clara", "David", "Eva", "Filip", "Greta", "Hugo", "Iva", "Jonas",
               "Klara", "Leo", "Marta", "Nils", "Olga", "Pavel", "Rosa", "Sven", "Tereza", "Viktor"]
LAST_NAMES = ["Novak", "Berg", "Costa", "Dvorak", "Engel", "Fischer", "Garcia", "Horak", "Ivanov",
              "Jensen", "Kovac", "Lang", "Meyer", "Nagy", "Olsen"]
COUNTRIES = ["CZ", "DE", "AT", "PL", "SK", "NL"]
PRODUCTS = [
    ("Espresso beans 1 kg", "Coffee", 18.90), ("Filter beans 1 kg", "Coffee", 16.50),
    ("Decaf beans 500 g", "Coffee", 11.20), ("Green tea 100 g", "Tea", 7.40),
    ("Black tea 100 g", "Tea", 6.90), ("Herbal tea 100 g", "Tea", 6.20),
    ("Hand grinder", "Equipment", 49.00), ("Pour-over kettle", "Equipment", 64.00),
    ("French press 1 l", "Equipment", 29.50), ("Paper filters 100 pcs", "Accessories", 4.80),
    ("Milk jug 350 ml", "Accessories", 12.90), ("Tamper 58 mm", "Accessories", 21.00),
    ("Espresso cups, set of 2", "Tableware", 15.00), ("Tea glasses, set of 2", "Tableware", 13.50),
    ("Travel mug 400 ml", "Tableware", 19.90), ("Cleaning tablets 20 pcs", "Accessories", 8.70),
    ("Scale with timer", "Equipment", 34.00), ("Cold brew bottle", "Equipment", 27.00),
    ("Chai blend 100 g", "Tea", 7.90), ("Gift box", "Gifts", 39.00),
]
STATUSES = ["new", "paid", "shipped", "delivered", "cancelled"]
METHODS = ["card", "bank transfer", "cash on delivery"]


def write(name, header, rows, folder=SHOP):
    folder.mkdir(exist_ok=True)
    with open(folder / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{folder.name}/{name}: {len(rows)} rows")


def write_workbook(path, sheets):
    """Writes an xlsx file with one sheet per entry of `sheets`: a header row, then rows.

    openpyxl stamps the time of saving into the file, so the parts are copied into a new
    archive with fixed times. That keeps a rerun byte for byte the same.
    """
    book = Workbook()
    book.remove(book.active)
    for title, header, rows in sheets:
        sheet = book.create_sheet(title)
        sheet.append(header)
        for row in rows:
            sheet.append(row)
    book.properties.creator = "generate.py"
    book.properties.created = book.properties.modified = datetime(2026, 7, 1)
    buffer = io.BytesIO()
    book.save(buffer)
    with zipfile.ZipFile(buffer) as source, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as target:
        for item in source.infolist():
            data = source.read(item.filename)
            if item.filename == "docProps/core.xml":
                # openpyxl writes the time of saving as the modified time, whatever was set
                text = data.decode("utf-8")
                start = text.index("<dcterms:modified")
                end = text.index("</dcterms:modified>") + len("</dcterms:modified>")
                text = (text[:start] + '<dcterms:modified xsi:type="dcterms:W3CDTF">'
                        "2026-07-01T00:00:00Z</dcterms:modified>" + text[end:])
                data = text.encode("utf-8")
            target.writestr(zipfile.ZipInfo(item.filename, (2026, 7, 1, 0, 0, 0)), data,
                            zipfile.ZIP_DEFLATED)
    print(f"{path.parent.name}/{path.name}: {', '.join(title for title, _, _ in sheets)}")


def main():
    rng = random.Random(20260105)
    SHOP.mkdir(exist_ok=True)
    days = (LAST_DAY - FIRST_DAY).days

    customers = []
    for customer_id in range(1, 51):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        customers.append([customer_id, f"{first} {last}",
                          f"{first}.{last}{customer_id}@example.com".lower(),
                          rng.choice(COUNTRIES),
                          FIRST_DAY - timedelta(days=rng.randint(1, 700))])

    products = [[i, name, category, f"{price:.2f}"]
                for i, (name, category, price) in enumerate(PRODUCTS, start=101)]

    orders, order_lines, payments = [], [], []
    for order_id in range(1001, 1201):
        order_date = FIRST_DAY + timedelta(days=rng.randint(0, days))
        status = rng.choices(STATUSES, weights=[5, 10, 15, 60, 10])[0]
        total = 0.0
        for line_number in range(1, rng.randint(1, 4) + 1):
            product = rng.choice(products)
            quantity = rng.randint(1, 3)
            total += quantity * float(product[3])
            order_lines.append([order_id, line_number, product[0], quantity, product[3]])
        orders.append([order_id, rng.randint(1, 50), order_date, status, f"{total:.2f}"])
        if status in ("paid", "shipped", "delivered"):
            payments.append([len(payments) + 5001, order_id,
                             order_date + timedelta(days=rng.randint(0, 3)),
                             f"{total:.2f}", rng.choice(METHODS)])

    # The flaws. Every one is listed in data/README.md, and the examples find them.
    orders[17][1] = 999                      # an order of a customer who does not exist
    customers[30][2] = customers[11][2]      # two customers with the same e-mail address
    customers[41][2] = ""                    # a customer with no e-mail address
    order_lines[60][3] = -2                  # a negative quantity
    orders[88][3] = "shiped"                 # a status that is not on the list
    orders[140][4] = f"{float(orders[140][4]) + 10:.2f}"   # a total that is not the sum of its lines

    write("customers.csv", ["customer_id", "name", "email", "country", "created_on"], customers)
    write("products.csv", ["product_id", "name", "category", "unit_price"], products)
    write("orders.csv", ["order_id", "customer_id", "order_date", "status", "total"], orders)
    write("order_lines.csv", ["order_id", "line_number", "product_id", "quantity", "unit_price"], order_lines)
    write("payments.csv", ["payment_id", "order_id", "paid_on", "amount", "method"], payments)

    warehouse(customers, orders, order_lines)
    design()
    delivery(products)
    compliance(customers, orders)


def find(rows, row_id):
    return next(row for row in rows if row[0] == row_id)


def warehouse(customers, orders, order_lines):
    """The shop as a warehouse holds it after its nightly loads, with the flaws listed in
    data/README.md. The warehouse went live on 5 January 2026 with every customer of that
    day; after that, each night at two loads the orders of the day before."""
    folder = DATA / "warehouse"
    first_load = datetime(FIRST_DAY.year, FIRST_DAY.month, FIRST_DAY.day, 2, 0)

    # A warehouse numbers its rows itself: the customer key follows the order of loading.
    by_age = sorted(customers, key=lambda c: (c[4], c[0]))
    key_of = {c[0]: key for key, c in enumerate(by_age, start=1)}
    dim_customer = [[key_of[c[0]], c[0], c[1], c[2], c[3], c[4], first_load] for c in by_age]
    # Olga moved from Germany to Poland; the change of her country never reached the warehouse.
    find(dim_customer, key_of[7])[4] = "DE"

    def loaded(order_date, hour=2, minute=0):
        night = order_date + timedelta(days=1)
        return datetime(night.year, night.month, night.day, hour, minute)

    missing = {1050, 1179}               # two orders never loaded: one in March, one late in June
    fact_orders = []
    for order_id, customer_id, order_date, status, total in orders:
        if order_id in missing:
            continue
        # an order whose customer is not in the warehouse gets the key of the unknown customer
        fact_orders.append([order_id, key_of.get(customer_id, -1), order_date, status, total,
                            loaded(order_date)])
    find(fact_orders, 1180)[3] = "shipped"    # delivered in the shop; the update was missed
    find(fact_orders, 1077)[4] = "112.20"     # 111.90 in the shop: 30 cents off
    find(fact_orders, 1133)[4] = "17.404"     # 17.40 in the shop: less than a cent off
    rerun = list(find(fact_orders, 1064))     # the load of 18 June ran twice
    rerun[5] = loaded(rerun[2], 4, 30)
    fact_orders.insert(fact_orders.index(find(fact_orders, 1064)) + 1, rerun)
    # Order 1201 was loaded on 26 June and deleted in the shop afterwards.
    deleted_on = date(2026, 6, 25)
    fact_orders.append([1201, key_of[15], deleted_on, "new", "7.40", loaded(deleted_on)])

    # The order lines carry no load time, and their quantity is written as a decimal number.
    fact_order_lines = [[order_id, line_number, product_id, f"{quantity:.1f}", unit_price]
                        for order_id, line_number, product_id, quantity, unit_price in order_lines
                        if order_id not in missing]
    fact_order_lines.append([1201, 1, 104, "1.0", "7.40"])

    write("dim_customer.csv", ["customer_key", "customer_id", "customer_name", "email", "country",
                               "created_on", "loaded_at"], dim_customer, folder)
    write("fact_orders.csv", ["order_id", "customer_key", "order_date", "order_status",
                              "order_total", "loaded_at"], fact_orders, folder)
    write("fact_order_lines.csv", ["order_id", "line_number", "product_id", "quantity",
                                   "unit_price"], fact_order_lines, folder)


def design():
    """What the design of the warehouse says it holds. The data types are families, not the
    spelling of any one database. The design lists one column the warehouse does not have."""
    folder = DATA / "reference"
    folder.mkdir(exist_ok=True)
    tables = [
        ["dim_customer", "One row per customer of the shop"],
        ["fact_orders", "One row per order"],
        ["fact_order_lines", "One row per line of an order"],
    ]
    columns = [
        ["dim_customer", "customer_key", "integer"],
        ["dim_customer", "customer_id", "integer"],
        ["dim_customer", "customer_name", "text"],
        ["dim_customer", "email", "text"],
        ["dim_customer", "country", "text"],
        ["dim_customer", "segment", "text"],
        ["dim_customer", "created_on", "date"],
        ["dim_customer", "loaded_at", "timestamp"],
        ["fact_orders", "order_id", "integer"],
        ["fact_orders", "customer_key", "integer"],
        ["fact_orders", "order_date", "date"],
        ["fact_orders", "order_status", "text"],
        ["fact_orders", "order_total", "decimal"],
        ["fact_orders", "loaded_at", "timestamp"],
        ["fact_order_lines", "order_id", "integer"],
        ["fact_order_lines", "line_number", "integer"],
        ["fact_order_lines", "product_id", "integer"],
        ["fact_order_lines", "quantity", "integer"],
        ["fact_order_lines", "unit_price", "decimal"],
        ["fact_order_lines", "loaded_at", "timestamp"],
    ]
    write_workbook(folder / "design.xlsx", [
        ("Tables", ["Table name", "Description"], tables),
        ("Columns", ["Table name", "Column name", "Data type"], columns),
    ])


def delivery(products):
    """The orders a marketplace sold for the shop on 1 July 2026, and the control workbook
    the marketplace sends with them."""
    folder = DATA / "delivery"
    folder.mkdir(exist_ok=True)
    rng = random.Random(20260701)
    day = date(2026, 7, 1)
    rows = []
    for number in range(1, 26):
        product = rng.choice(products)
        quantity = rng.randint(1, 3)
        rows.append([f"MP-{70000 + number}", day.isoformat(), product[0], quantity,
                     f"{quantity * float(product[3]):.2f}"])
    rows[16][1] = day.strftime("%d.%m.%Y")    # one date in another format
    write("orders_2026-07-01.csv", ["order_ref", "order_date", "product_id", "quantity", "amount"],
          rows, folder)
    declared = sum(float(row[4]) for row in rows) + 12.50    # the declared sum is 12.50 too high
    write_workbook(folder / "control.xlsx", [
        ("Control", ["File", "Rows", "Total amount"],
         [["orders_2026-07-01.csv", len(rows), round(declared, 2)]]),
    ])


def compliance(customers, orders):
    """Erasure requests, the customers as sent to an analytics agency, and the retention
    periods. Customer 23 asked to be erased and is still everywhere."""
    folder = DATA / "compliance"
    requests = [
        [1, 54, date(2022, 10, 3), date(2022, 10, 20)],    # kept longer than three years
        [2, 51, date(2026, 2, 11), date(2026, 2, 18)],
        [3, 52, date(2026, 4, 2), date(2026, 4, 9)],
        [4, 23, date(2026, 5, 20), date(2026, 5, 27)],     # marked done, but customer 23 is still there
        [5, 53, date(2026, 6, 8), date(2026, 6, 15)],
    ]
    write("erasure_requests.csv", ["request_id", "customer_id", "requested_on", "completed_on"],
          requests, folder)

    order_count = {}
    for order in orders:
        order_count[order[1]] = order_count.get(order[1], 0) + 1
    export = []
    for customer_id, _, email, country, _ in customers:
        masked = f"{email[0]}***@{email.split('@')[1]}" if email else ""
        export.append([customer_id, masked, country, order_count.get(customer_id, 0)])
    find(export, 9)[1] = find(customers, 9)[2]   # one address went out unmasked
    write("analytics_export.csv", ["customer_id", "email", "country", "orders"], export, folder)

    write("retention.csv", ["data_source", "table_name", "date_column", "keep_years"], [
        ["Shop", "orders", "order_date", 10],
        ["Shop", "payments", "paid_on", 10],
        ["Compliance", "erasure_requests", "completed_on", 3],
    ], folder)


if __name__ == "__main__":
    main()
