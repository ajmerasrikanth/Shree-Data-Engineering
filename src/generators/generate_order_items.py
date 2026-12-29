import random
import csv
from pathlib import Path
from src.database.db_connection import get_connection


def get_order_and_product_ids():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT order_id FROM orders;
            """)
            order_ids = [row[0] for row in cursor.fetchall()]

            cursor.execute("""
                SELECT product_id, unit_price
                FROM products;
            """)

            product_prices = {
            row[0]: row[1]
               for row in cursor.fetchall()
           }

        return order_ids, product_prices

    finally:
        conn.close()


def generate_order_items(order_ids, product_prices):

    order_items = []

    product_ids = list(product_prices.keys())

    for order_id in order_ids:

        number_of_products = random.randint(1, 5)

        selected_products = random.sample(
            product_ids,
            number_of_products
        )

        for product_id in selected_products:

            quantity = random.randint(1, 5)

            unit_price = product_prices[product_id]

            order_item = {
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price
            }

            order_items.append(order_item)

    return order_items



if __name__ == "__main__":

    order_ids, product_prices = get_order_and_product_ids()

    order_items = generate_order_items(order_ids, product_prices)

    print("Total order items generated:", len(order_items))
    print("Sample order items:", order_items[:5])

    order_item_ids = [
    (item["order_id"], item["product_id"])
    for item in order_items
]

quantities = [item["quantity"] for item in order_items]
prices = [item["unit_price"] for item in order_items]

print("Total order items:", len(order_items))

print(
    "Unique order-product combinations:",
    len(set(order_item_ids))
)

print(
    "Invalid order references:",
    sum(1 for item in order_items if item["order_id"] not in order_ids)
)

print(
    "Invalid quantities:",
    sum(1 for q in quantities if q <= 0)
)

print(
    "Invalid prices:",
    sum(1 for p in prices if p <= 0)
)

print(
    "Missing product IDs:",
    sum(1 for item in order_items if item["product_id"] is None)
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_FILE = PROJECT_ROOT / "data" / "raw" / "order_items.csv"

with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:

    fieldnames = [
        "order_id",
        "product_id",
        "quantity",
        "unit_price"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(order_items)

print("Order items saved successfully:", CSV_FILE)

