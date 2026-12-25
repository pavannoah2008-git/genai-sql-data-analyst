import sqlite3

conn = sqlite3.connect("company_database.db")
cursor = conn.cursor()

# Create Customers and Orders tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS Customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT,
    city TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product TEXT,
    amount REAL,
    order_date TEXT
)
""")

# Insert sample business data
customers = [
    (1, "Arun Kumar", "Chennai"),
    (2, "Priya Sharma", "Coimbatore"),
    (3, "Karthik Raja", "Chennai"),
    (4, "Divya Nair", "Madurai"),
    (5, "Vikram Singh", "Bengaluru")
]

orders = [
    (101, 1, "Laptop", 65000, "2026-11-05"),
    (102, 2, "Wireless Mouse", 1200, "2026-11-12"),
    (103, 1, "Monitor", 18000, "2026-12-01"),
    (104, 3, "Mechanical Keyboard", 4500, "2026-12-08"),
    (105, 4, "Laptop", 62000, "2026-12-15"),
    (106, 5, "Headphones", 3500, "2026-12-20"),
    (107, 3, "Laptop", 65000, "2026-12-22")
]

cursor.executemany("INSERT OR IGNORE INTO Customers VALUES (?, ?, ?)", customers)
cursor.executemany("INSERT OR IGNORE INTO Orders VALUES (?, ?, ?, ?, ?)", orders)

conn.commit()
conn.close()
print("Success! company_database.db created.")
