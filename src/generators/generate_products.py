import uuid
import random
import csv
from pathlib import Path

products = {
    "Electronics": [
        "Wireless Headphones",
        "Bluetooth Speaker",
        "Smart Watch",
        "USB Cable",
        "Power Bank",
        "Laptop Stand",
        "Wireless Mouse",
        "Mechanical Keyboard"
    ],

    "Fashion": [
        "Cotton Shirt",
        "Denim Jeans",
        "Casual T-Shirt",
        "Running Shoes",
        "Formal Shoes",
        "Hoodie",
        "Jacket",
        "Backpack"
    ],

    "Beauty": [
        "Face Moisturizer",
        "Sunscreen",
        "Face Wash",
        "Hair Conditioner",
        "Body Lotion",
        "Lip Balm"
    ],

    "Home Appliances": [
        "Electric Kettle",
        "Mixer Grinder",
        "Blender",
        "Air Fryer",
        "Table Fan",
        "Rice Cooker"
    ]
}



def generate_product(product_number):

    category = random.choice(list(products.keys()))

    product_name = random.choice(products[category])

    product_id = str(uuid.uuid4())

    sku = f"SHR-PROD-{product_number:05d}"
    
    unit_price = round(random.uniform(100, 10000), 2)

    stock_quantity = random.randint(0, 500)

    product = {
        "product_id": product_id,
        "sku": sku,
        "product_name": product_name,
        "category": category,
        "unit_price": unit_price,
        "stock_quantity": stock_quantity
    }

    return product


NUM_PRODUCTS = 5000

products_list = []

for i in range(NUM_PRODUCTS):
    product = generate_product(i + 1)
    products_list.append(product)

print("Total products generated:", len(products_list))

skus = [product["sku"] for product in products_list]

print("Total products:", len(products_list))
print("Unique SKUs:", len(set(skus)))
print("Missing SKUs:", sum(1 for sku in skus if not sku))

product_ids = [p["product_id"] for p in products_list]
product_names = [p["product_name"] for p in products_list]
categories = [p["category"] for p in products_list]
prices = [p["unit_price"] for p in products_list]
stock = [p["stock_quantity"] for p in products_list]

print("Unique product IDs:", len(set(product_ids)))
print("Missing product names:", sum(1 for x in product_names if not x))
print("Valid categories:", set(categories))
print("Invalid prices:", sum(1 for x in prices if x <= 0))
print("Invalid stock values:", sum(1 for x in stock if x < 0))


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_FILE = PROJECT_ROOT / "data" / "raw" / "products.csv"

with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
    fieldnames = [
        "product_id",
        "sku",
        "product_name",
        "category",
        "unit_price",
        "stock_quantity"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(products_list)

print("Products saved successfully:", CSV_FILE)

