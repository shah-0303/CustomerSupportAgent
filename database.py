import sqlite3
from datetime import datetime

DB_FILE = "support_system.db"

def init_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Customer Profiles
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id TEXT PRIMARY KEY,
        name TEXT,
        email TEXT,
        tier TEXT
    )
    """)

    # Orders Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        customer_id TEXT,
        product_name TEXT,
        price REAL,
        order_date TEXT,
        status TEXT,
        tracking_number TEXT,
        carrier TEXT,
        delivery_estimate TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
    )
    """)

    # Support Escalation Tickets
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
        ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id TEXT,
        customer_id TEXT,
        issue_summary TEXT,
        urgency TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    # Seed Database with Large Sample Dataset
    sample_customers = [
        ("CUST-1001", "Alice Vance", "alice@example.com", "Gold"),
        ("CUST-1002", "Marcus Brody", "marcus@example.com", "Standard"),
        ("CUST-1003", "Elena Rostova", "elena@example.com", "Platinum"),
        ("CUST-1004", "David Kim", "david.k@example.com", "Standard"),
    ]

    sample_orders = [
        ("ORD-9011", "CUST-1001", "AeroWave Noise-Cancelling Headphones", 249.99, "2026-08-10", "Delivered", "TRK-987211", "FedEx", "2026-08-14"),
        ("ORD-9012", "CUST-1001", "SmartFit Pro Fitness Watch", 179.50, "2026-08-16", "In Transit", "TRK-987212", "UPS", "2026-08-19"),
        ("ORD-9013", "CUST-1002", "ErgoDesk Ultra Electric Standing Desk", 499.00, "2026-08-15", "Processing", "TRK-Pending", "FreightLine", "2026-08-23"),
        ("ORD-9014", "CUST-1003", "Visionary 4K Ultrawide Monitor 34-inch", 799.99, "2026-08-01", "Delivered", "TRK-881204", "DHL Express", "2026-08-04"),
        ("ORD-9015", "CUST-1003", "Mechanical Gaming Keyboard RGB", 129.99, "2026-08-17", "Shipped", "TRK-881299", "FedEx", "2026-08-20"),
        ("ORD-9016", "CUST-1004", "USB-C Multiport Hub 8-in-1", 45.00, "2026-07-20", "Delivered", "TRK-112233", "USPS", "2026-07-24"),
    ]

    cursor.executemany("INSERT OR IGNORE INTO customers VALUES (?, ?, ?, ?)", sample_customers)
    cursor.executemany("INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", sample_orders)

    conn.commit()
    conn.close()

def get_order_by_id(order_id: str):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT o.*, c.name as customer_name, c.email as customer_email, c.tier as customer_tier
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.order_id = ?
    """, (order_id.strip(),))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def record_support_ticket(order_id: str, customer_id: str, summary: str, urgency: str = "Medium"):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO tickets (order_id, customer_id, issue_summary, urgency, status, created_at)
        VALUES (?, ?, ?, ?, 'Open', ?)
    """, (order_id, customer_id, summary, urgency, created_at))
    ticket_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return ticket_id

def process_refund_record(order_id: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status = 'Refunded' WHERE order_id = ?", (order_id.strip(),))
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated