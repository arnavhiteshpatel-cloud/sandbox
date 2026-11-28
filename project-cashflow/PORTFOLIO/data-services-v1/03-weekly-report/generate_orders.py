#!/usr/bin/env python3
"""Generate a SYNTHETIC 10-week order export for a fictional shop (with a planted refund spike)."""
import csv
import random
from datetime import datetime, timedelta

random.seed(11)
PRODUCTS = {"Ceramic Mug (demo)": ("Kitchen", 18), "Linen Apron (demo)": ("Kitchen", 34), "Oak Cutting Board (demo)": ("Kitchen", 46),
            "Soy Candle (demo)": ("Home", 22), "Wool Throw (demo)": ("Home", 89), "Brass Planter (demo)": ("Home", 39),
            "Notebook Set (demo)": ("Stationery", 15), "Fountain Pen (demo)": ("Stationery", 58)}
CHANNELS = [("Online store", .58), ("Marketplace", .27), ("Wholesale", .09), ("Pop-up", .06)]
start = datetime(2026, 9, 14)  # Monday
rows, oid = [], 10000
for day in range(70):
    d = start + timedelta(days=day)
    n = int(random.gauss(26 + day * 0.15, 5)) + (12 if d.weekday() >= 5 else 0)
    for _ in range(max(n, 5)):
        oid += 1
        ch = random.choices([c for c, _ in CHANNELS], [w for _, w in CHANNELS])[0]
        for prod in random.sample(list(PRODUCTS), k=random.choice([1, 1, 1, 2])):
            cat, price = PRODUCTS[prod]
            q = random.choice([1, 1, 1, 2, 3]) * (4 if ch == "Wholesale" else 1)
            disc = round(q * price * random.choice([0, 0, 0, .1, .15]), 2)
            refund_p = 0.03 if not (56 <= day < 63) else 0.11  # planted spike in week 9
            rows.append([oid, (d + timedelta(minutes=random.randint(480, 1320))).strftime("%Y-%m-%d %H:%M"),
                         prod, cat, ch, q, price, disc, "yes" if random.random() < refund_p else "no"])
rows.append(rows[5])  # one duplicated export line, to show it gets caught
with open("orders_export.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "order_date", "product", "category", "channel", "quantity", "unit_price", "discount", "refunded"])
    w.writerows(rows)
print(f"wrote orders_export.csv ({len(rows)} lines, synthetic)")
