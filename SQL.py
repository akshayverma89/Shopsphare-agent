import os
import random
import sqlite3
from datetime import date, timedelta

random.seed(7)
DB_PATH = "shopsphere.db"

# Creating a Fresh files
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

# ---------------- TABLES ----------------
cur.executescript("""
CREATE TABLE customers (
    customer_id   TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    phone         TEXT,
    email         TEXT,
    city          TEXT,
    is_plus       INTEGER DEFAULT 0,      -- 1 = ShopSphere Plus member
    supercoins    INTEGER DEFAULT 0,
    joined_on     TEXT
);

CREATE TABLE orders (
    order_id        TEXT PRIMARY KEY,
    customer_id     TEXT NOT NULL,
    item            TEXT NOT NULL,
    category        TEXT NOT NULL,
    amount          INTEGER NOT NULL,
    payment_method  TEXT,
    city            TEXT,
    status          TEXT NOT NULL,
    order_date      TEXT NOT NULL,
    delivery_date   TEXT,                 -- NULL agar abhi deliver nahi hua
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE tickets (
    ticket_id    TEXT PRIMARY KEY,
    customer_id  TEXT NOT NULL,
    order_id     TEXT,
    issue_type   TEXT NOT NULL,
    status       TEXT NOT NULL,           -- Open / In Progress / Resolved
    created_on   TEXT NOT NULL,
    resolution   TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (order_id)    REFERENCES orders(order_id)
);

CREATE INDEX idx_orders_customer  ON orders(customer_id);
CREATE INDEX idx_tickets_customer ON tickets(customer_id);
CREATE INDEX idx_tickets_order    ON tickets(order_id);
""")

# ---------------- CUSTOMERS (40) ----------------
first = ["Aarav", "Riya", "Kabir", "Ananya", "Rohan", "Sneha", "Vikram", "Pooja", "Arjun", "Neha",
         "Aditya", "Kavya", "Manish", "Priya", "Rahul", "Simran", "Yash", "Isha", "Harsh", "Divya"]
last = ["Sharma", "Verma", "Patel", "Joshi", "Chouhan", "Yadav", "Mishra", "Gupta", "Rathore", "Tiwari"]
cities = ["Indore", "Bhopal", "Betul", "Jaipur", "Pune", "Nagpur", "Delhi", "Mumbai", "Lucknow", "Hyderabad", "Bengaluru", "Kolkata"]

customers = []
for i in range(1, 41):
    name = f"{random.choice(first)} {random.choice(last)}"
    cid = f"CUST-{1000 + i}"
    joined = date(2022, 1, 1) + timedelta(days=random.randint(0, 1400))
    customers.append((
        cid, name, f"9{random.randint(100000000, 999999999)}",
        f"{name.split()[0].lower()}{i}@example.com", random.choice(cities),
        1 if random.random() < 0.3 else 0, random.randint(0, 900), joined.isoformat(),
    ))
cur.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)", customers)

# ---------------- ORDERS (120): SS-ORD-50001 .. SS-ORD-50120 ----------------
products = {
    "Electronics": ["Smartphone", "Laptop", "Wireless Headphones", "Smartwatch", "Bluetooth Speaker", "Power Bank"],
    "Fashion": ["Men's Cotton T-Shirt", "Women's Kurti", "Slim Fit Jeans", "Running Shoes", "Silk Saree"],
    "Home and Kitchen": ["Mixer Grinder", "Air Fryer", "Cotton Bedsheet Set", "Electric Kettle"],
    "Beauty and Personal Care": ["Vitamin C Face Serum", "Sunscreen SPF 50", "Hair Dryer"],
    "Books and Stationery": ["Python Programming Guide", "A5 Ruled Notebook", "UPSC Prelims Practice Book"],
    "Sports and Fitness": ["Yoga Mat", "Adjustable Dumbbell Set", "Badminton Racket"],
    "Grocery and Gourmet": ["Basmati Rice 5 kg", "Assorted Dry Fruits 500 g", "Ghee 1 L"],
}
price_range = {
    "Electronics": (999, 89999), "Fashion": (299, 6999), "Home and Kitchen": (349, 24999),
    "Beauty and Personal Care": (149, 3999), "Books and Stationery": (49, 1499),
    "Sports and Fitness": (199, 34999), "Grocery and Gourmet": (89, 1899),
}
pay = ["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking", "Wallet"]
statuses = ["Delivered"] * 5 + ["Shipped", "Out for Delivery", "Cancelled", "Return Requested", "Refund Completed", "Packed", "Delayed"]

TODAY = date(2026, 9, 30)
orders = []
for i in range(1, 121):
    cat = random.choice(list(products))
    item = random.choice(products[cat])
    amount = random.randint(*price_range[cat])
    status = random.choice(statuses)
    order_date = TODAY - timedelta(days=random.randint(2, 75))
    delivery_date = None
    if status in ("Delivered", "Return Requested", "Refund Completed"):
        delivery_date = order_date + timedelta(days=random.randint(2, 8))
        if delivery_date > TODAY:
            delivery_date = TODAY
    cust = random.choice(customers)
    orders.append((
        f"SS-ORD-{50000 + i}", cust[0], item, cat, amount, random.choice(pay),
        cust[4], status, order_date.isoformat(), delivery_date.isoformat() if delivery_date else None,
    ))
cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?)", orders)

# ---------------- TICKETS (30) ----------------
issues = {
    "Late delivery": "50 SuperCoins credited as apology",
    "Damaged product": "Replacement sent after photo verification",
    "Wrong item delivered": "Free pickup and full refund",
    "Refund not received": "ARN shared, escalated to Payments team",
    "Coupon not applied": "Wallet bonus credited after supervisor approval",
    "Product not working": "Replacement approved within 7-day window",
}
tickets = []
sample_orders = random.sample(orders, 30)
for i, o in enumerate(sample_orders, start=1):
    issue = random.choice(list(issues))
    st = random.choice(["Resolved", "Resolved", "Resolved", "In Progress", "Open"])
    created = date.fromisoformat(o[8]) + timedelta(days=random.randint(3, 12))
    if created > TODAY:
        created = TODAY
    tickets.append((
        f"TKT-{9000 + i}", o[1], o[0], issue, st, created.isoformat(),
        issues[issue] if st == "Resolved" else None,
    ))
cur.executemany("INSERT INTO tickets VALUES (?,?,?,?,?,?,?)", tickets)

conn.commit()

# ---------------- QUICK CHECK ----------------
for t in ("customers", "orders", "tickets"):
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"{t}: {n} rows")

print("\nSample: SS-ORD-50012")
print(cur.execute("SELECT * FROM orders WHERE order_id = ?", ("SS-ORD-50012",)).fetchone())
conn.close()
print(f"\nDatabase ready: {DB_PATH}")