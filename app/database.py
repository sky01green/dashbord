import sqlite3
import os
import time

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "restaurant.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Track the uploaded files
    c.execute("""
        CREATE TABLE IF NOT EXISTS datasets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            uploaded_at REAL
        )
    """)

    # Link daily stats to a specific dataset
    c.execute("""
        CREATE TABLE IF NOT EXISTS daily_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dataset_id INTEGER,
            date TEXT,
            day_of_week TEXT,
            total_revenue REAL,
            total_orders INTEGER,
            avg_order_value REAL,
            top_item_1 TEXT,
            top_item_2 TEXT,
            top_item_3 TEXT,
            breakfast_revenue REAL,
            lunch_revenue REAL,
            dinner_revenue REAL,
            new_customers INTEGER,
            returning_customers INTEGER,
            cancelled_orders INTEGER,
            discount_given REAL,
            staff_count INTEGER,
            table_turnover_rate REAL,
            peak_hour TEXT,
            weather TEXT,
            notes TEXT,
            FOREIGN KEY(dataset_id) REFERENCES datasets(id)
        )
    """)
    conn.commit()
    conn.close()

def create_dataset(filename):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO datasets (filename, uploaded_at) VALUES (?, ?)", (filename, time.time()))
    dataset_id = c.lastrowid
    conn.commit()
    conn.close()
    return dataset_id

def get_datasets():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM datasets ORDER BY uploaded_at DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_latest_dataset_id():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id FROM datasets ORDER BY uploaded_at DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row[0] if row else None

def insert_rows(dataset_id, rows):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for row in rows:
        c.execute("""
            INSERT INTO daily_stats (
                dataset_id, date, day_of_week, total_revenue, total_orders, avg_order_value,
                top_item_1, top_item_2, top_item_3,
                breakfast_revenue, lunch_revenue, dinner_revenue,
                new_customers, returning_customers, cancelled_orders,
                discount_given, staff_count, table_turnover_rate,
                peak_hour, weather, notes
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            dataset_id,
            row.get("date"), row.get("day_of_week"),
            float(row.get("total_revenue", 0) or 0),
            int(row.get("total_orders", 0) or 0),
            float(row.get("avg_order_value", 0) or 0),
            row.get("top_item_1"), row.get("top_item_2"), row.get("top_item_3"),
            float(row.get("breakfast_revenue", 0) or 0),
            float(row.get("lunch_revenue", 0) or 0),
            float(row.get("dinner_revenue", 0) or 0),
            int(row.get("new_customers", 0) or 0),
            int(row.get("returning_customers", 0) or 0),
            int(row.get("cancelled_orders", 0) or 0),
            float(row.get("discount_given", 0) or 0),
            int(row.get("staff_count", 0) or 0),
            float(row.get("table_turnover_rate", 0) or 0),
            row.get("peak_hour"), row.get("weather"), row.get("notes")
        ))
    conn.commit()
    conn.close()

def get_all_stats(dataset_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM daily_stats WHERE dataset_id = ? ORDER BY date ASC", (dataset_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_summary_stats(dataset_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT COUNT(*) as days FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    days = c.fetchone()["days"]
    
    if days == 0:
        conn.close()
        return None

    c.execute("SELECT SUM(total_revenue) as total, AVG(total_revenue) as avg, MAX(total_revenue) as max, MIN(total_revenue) as min FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    rev = dict(c.fetchone())

    c.execute("SELECT SUM(total_orders) as total, AVG(total_orders) as avg FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    orders = dict(c.fetchone())

    c.execute("SELECT AVG(avg_order_value) as avg FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    aov = c.fetchone()["avg"]

    c.execute("SELECT SUM(new_customers) as new_c, SUM(returning_customers) as ret_c FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    customers = dict(c.fetchone())

    c.execute("SELECT SUM(breakfast_revenue) as b, SUM(lunch_revenue) as l, SUM(dinner_revenue) as d FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    meal = dict(c.fetchone())

    c.execute("SELECT SUM(cancelled_orders) as cancelled FROM daily_stats WHERE dataset_id = ?", (dataset_id,))
    cancelled = c.fetchone()["cancelled"]

    # Top items by frequency
    items = {}
    for col in ["top_item_1", "top_item_2", "top_item_3"]:
        c.execute(f"SELECT {col}, COUNT(*) as cnt FROM daily_stats WHERE dataset_id = ? GROUP BY {col} ORDER BY cnt DESC", (dataset_id,))
        for r in c.fetchall():
            if r[0]:
                items[r[0]] = items.get(r[0], 0) + r[1]
    top_items = sorted(items.items(), key=lambda x: x[1], reverse=True)[:5]

    # Latest entry for recent context
    c.execute("SELECT * FROM daily_stats WHERE dataset_id = ? ORDER BY date DESC LIMIT 1", (dataset_id,))
    latest = dict(c.fetchone())

    conn.close()
    return {
        "days": days,
        "revenue": rev,
        "orders": orders,
        "avg_order_value": round(aov or 0, 2),
        "customers": customers,
        "meal_breakdown": meal,
        "cancelled_orders": cancelled,
        "top_items": top_items,
        "latest": latest
    }
