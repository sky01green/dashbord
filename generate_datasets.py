import csv
import random
from datetime import datetime, timedelta
import os

os.makedirs("datasets", exist_ok=True)

configs = [
    {
        "filename": "datasets/delhi_darbar_jan_2026.csv",
        "start_date": "2026-01-01",
        "items": ["Butter Chicken", "Dal Makhani", "Garlic Naan", "Paneer Tikka", "Gulab Jamun"],
        "base_rev": 25000,
        "base_orders": 40
    },
    {
        "filename": "datasets/mumbai_spice_feb_2026.csv",
        "start_date": "2026-02-01",
        "items": ["Vada Pav", "Pav Bhaji", "Misal Pav", "Pani Puri", "Bombay Sandwich"],
        "base_rev": 12000,
        "base_orders": 120
    },
    {
        "filename": "datasets/chennai_express_mar_2026.csv",
        "start_date": "2026-03-01",
        "items": ["Masala Dosa", "Idli Sambar", "Medu Vada", "Filter Coffee", "Uttapam"],
        "base_rev": 18000,
        "base_orders": 85
    },
    {
        "filename": "datasets/kolkata_rolls_apr_2026.csv",
        "start_date": "2026-04-01",
        "items": ["Egg Chicken Roll", "Paneer Roll", "Mutton Kathi Roll", "Chicken Kosha", "Rasgulla"],
        "base_rev": 15000,
        "base_orders": 90
    },
    {
        "filename": "datasets/punjabi_dhaba_may_2026.csv",
        "start_date": "2026-05-01",
        "items": ["Sarson Ka Saag", "Makki Di Roti", "Lassi", "Chole Bhature", "Tandoori Chicken"],
        "base_rev": 22000,
        "base_orders": 60
    }
]

headers = [
    "date", "day_of_week", "total_revenue", "total_orders", "avg_order_value",
    "top_item_1", "top_item_2", "top_item_3",
    "breakfast_revenue", "lunch_revenue", "dinner_revenue",
    "new_customers", "returning_customers", "cancelled_orders",
    "discount_given", "staff_count", "table_turnover_rate", "peak_hour", "weather", "notes"
]

weathers = ["Sunny", "Clear", "Cloudy", "Rainy", "Humid"]
notes_repo = ["Busy evening", "Slow morning", "Festival day", "Normal day", "Weekend rush", "Corporate lunch orders"]
peak_hours = ["13:00", "14:00", "19:00", "20:00", "21:00"]

for cfg in configs:
    start = datetime.strptime(cfg["start_date"], "%Y-%m-%d")
    rows = [headers]
    for i in range(30):
        current_date = start + timedelta(days=i)
        is_weekend = current_date.weekday() >= 5
        
        # Multiply baseline for weekends
        multiplier = random.uniform(1.2, 1.8) if is_weekend else random.uniform(0.8, 1.1)
        
        orders = int(cfg["base_orders"] * multiplier)
        revenue = round(cfg["base_rev"] * multiplier, 2)
        aov = round(revenue / orders, 2)
        
        # Random distribution
        brk = round(revenue * random.uniform(0.1, 0.2), 2)
        lun = round(revenue * random.uniform(0.3, 0.45), 2)
        din = round(revenue - brk - lun, 2)
        
        top3 = random.sample(cfg["items"], 3)
        ret_c = int(orders * random.uniform(0.5, 0.8))
        new_c = orders - ret_c
        
        row = [
            current_date.strftime("%Y-%m-%d"),
            current_date.strftime("%A"),
            revenue,
            orders,
            aov,
            top3[0], top3[1], top3[2],
            brk, lun, din,
            new_c, ret_c,
            random.randint(0, 3) if orders > 20 else 0, # cancelled
            round(revenue * random.uniform(0, 0.05), 2), # discount
            random.randint(4, 12), # staff
            round(random.uniform(2.0, 5.0), 1), # turnover
            random.choice(peak_hours),
            random.choice(weathers),
            random.choice(notes_repo)
        ]
        rows.append(row)
        
    with open(cfg["filename"], "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)
        
print("Successfully generated 5 Indian datasets in datasets/")
