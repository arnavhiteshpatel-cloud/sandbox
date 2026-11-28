#!/usr/bin/env python3
"""Generate a SYNTHETIC messy contact export (fictional people/companies) with known defects."""
import csv
import random
from datetime import date, timedelta

random.seed(7)
FIRST = ["James", "Maria", "Wei", "Aisha", "Carlos", "Priya", "John", "Elena", "Kwame", "Sofia", "Liam", "Fatima",
         "Noah", "Hannah", "Omar", "Grace", "Lucas", "Mei", "Daniel", "Zara", "Ethan", "Leila", "Mateo", "Chloe"]
LAST = ["Smith", "Garcia", "Chen", "Khan", "Lopez", "Patel", "O'Brien", "Novak", "Mensah", "Rossi", "McDonald",
        "Haddad", "Kim", "Schmidt", "Nguyen", "van der Berg", "Silva", "Ito", "Brown", "Ali"]
COMPANIES = ["Acme Demo Corp", "Bluebird Analytics (demo)", "Cedar Lane Dental (demo)", "Delta Freight Demo",
             "Evergreen Realty Demo", "Foxglove Studio (demo)", "Granite Peak Demo LLC"]
STATES = ["California", "CA", "ca", "Texas", "TX", "New York", "NY", "Florida", "fl", "Illinois", "IL", "Washington"]


def phone_variants(d):
    a, b, c = d[:3], d[3:6], d[6:]
    return random.choice([f"({a}) {b}-{c}", f"{a}.{b}.{c}", f"{a}-{b}-{c}", f"+1 {a} {b} {c}", f"1{a}{b}{c}",
                          f"{a}{b}{c}", f"{a}-{b}-{c} x{random.randint(10, 999)}"])


def date_variants(d):
    return random.choice([d.strftime("%Y-%m-%d"), d.strftime("%m/%d/%Y"), d.strftime("%m/%d/%y"),
                          d.strftime("%b %d, %Y"), d.strftime("%d-%b-%Y")])


people = []
for i in range(240):
    fn, ln = random.choice(FIRST), random.choice(LAST)
    email = f"{fn}.{ln}".lower().replace("'", "").replace(" ", "") + f"{i}@example.com"
    digits = f"{random.randint(201, 989)}{random.randint(200, 999)}{random.randint(1000, 9999)}"
    people.append(dict(full_name=f"{fn} {ln}", email=email, phone=digits, company=random.choice(COMPANIES),
                       state=random.choice(STATES), signup=date(2025, 1, 1) + timedelta(days=random.randint(0, 680))))

rows = []
for p in people:
    name = p["full_name"]
    name = random.choice([name, name.upper(), name.lower(), "  " + name + " ", name.replace(" ", "  ")])
    email = random.choice([p["email"], p["email"].upper(), " " + p["email"] + " ", p["email"].title()])
    company = random.choice([p["company"], p["company"].upper(), p["company"].lower() + " "])
    rows.append([name, email, phone_variants(p["phone"]), company, p["state"], date_variants(p["signup"])])

# exact/near duplicates: same email (different formatting), same phone, and a typo'd name
for p in random.sample(people, 22):
    rows.append([p["full_name"].lower(), p["email"].upper(), phone_variants(p["phone"]), p["company"], p["state"],
                 date_variants(p["signup"])])
for p in random.sample(people, 6):
    rows.append([p["full_name"], "", phone_variants(p["phone"]), p["company"], "", ""])  # dup by phone, sparse
for p in random.sample(people, 4):  # near-duplicate name, different email → should be flagged, not merged
    nm = p["full_name"]
    rows.append([nm[:-1] if len(nm) > 6 else nm + "e", "alt." + p["email"], "", p["company"], p["state"], ""])
# genuinely broken values to surface as issues
rows.append(["Test Person", "not-an-email", "555-0100", "Acme Demo Corp", "Ontario", "31/31/2025"])
rows.append(["Second Test", "someone@@example.com", "12345", "Acme Demo Corp", "TX", "sometime in May"])
random.shuffle(rows)
with open("contacts_messy.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["full_name", "email", "phone", "company", "state", "signup_date"])
    w.writerows(rows)
print(f"wrote contacts_messy.csv ({len(rows)} rows, synthetic)")
