"""Writes the shop data set used by the examples.

The files it writes are committed, so nobody has to run it. It is here so that you can see
where every row comes from. The seed and the dates are fixed: a rerun writes the same files.

    python data/generate.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SHOP = Path(__file__).parent / "shop"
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


def write(name, header, rows):
    with open(SHOP / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{name}: {len(rows)} rows")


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


if __name__ == "__main__":
    main()
