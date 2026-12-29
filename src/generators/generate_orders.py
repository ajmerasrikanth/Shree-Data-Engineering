from src.generators.payment_scenarios import get_payment_scenario
import random
import csv
from pathlib import Path
from datetime import datetime, timedelta

from src.database.db_connection import get_connection


def get_customer_ids():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT customer_id
                FROM raw.customers;
            """)

            customer_ids = [row[0] for row in cursor.fetchall()]

        return customer_ids

    finally:
        conn.close()

def generate_order(customer_ids, order_number):

    order_id = f"ORD-{order_number:03d}"

    customer_id = random.choice(customer_ids)

    scenario = get_payment_scenario(order_number)

    if scenario in (
        "successful_first_attempt",
        "failed_then_successful",
        "partial_payments",
    ):
       order_status = random.choice([
        "Confirmed",
        "Shipped",
        "Delivered"
       ])

    elif scenario == "failed_only":
        order_status = "Cancelled"

    else:
        order_status = "Pending"

    start_date = datetime(2025, 1, 1)
    end_date = datetime(2026, 12, 25)

    random_days = random.randint(
        0,
        (end_date - start_date).days
    )

    order_date = start_date + timedelta(days=random_days)

    order = {
        "order_id": order_id,
        "customer_id": customer_id,
        "order_status": order_status,
        "order_date": order_date
    }

    return order

NUM_ORDERS = 50000

customer_ids = get_customer_ids()

orders_list = []

for i in range(NUM_ORDERS):
    order = generate_order(customer_ids, i + 1)
    orders_list.append(order)

print("Total orders generated:", len(orders_list))

order_ids = [order["order_id"] for order in orders_list]
customer_references = [order["customer_id"] for order in orders_list]
statuses = [order["order_status"] for order in orders_list]
order_dates = [order["order_date"] for order in orders_list]

print("Total orders:", len(orders_list))
print("Unique order IDs:", len(set(order_ids)))
print("Missing customer IDs:", sum(1 for x in customer_references if x is None))
print("Invalid customer references:", sum(1 for x in customer_references if x not in customer_ids))
print("Valid statuses:", set(statuses))
print("Missing order dates:", sum(1 for x in order_dates if x is None))
print("Duplicate order IDs:", len(order_ids) - len(set(order_ids)))



PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_FILE = PROJECT_ROOT / "data" / "raw" / "orders.csv"

with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:

    fieldnames = [
        "order_id",
        "customer_id",
        "order_status",
        "order_date"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(orders_list)

print("Orders saved successfully:", CSV_FILE)