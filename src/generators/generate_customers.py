import uuid
import random
from datetime import date, timedelta
import csv

# 1. Sample data
first_names = ["Rahul", "Priya", "Arjun", "Sneha", "Kiran"]
last_names = ["Sharma", "Reddy", "Kumar", "Patel", "Rao"]
cities = ["Hyderabad", "Bengaluru", "Mumbai", "Chennai", "Pune"]


# 2. Generate date of birth
def generate_dob():
    start_date = date(1970, 1, 1)
    end_date = date(2005, 12, 31)

    days_between = (end_date - start_date).days
    random_days = random.randint(0, days_between)

    return start_date + timedelta(days=random_days)


# 3. Generate one complete customer
def generate_customer():
    source_customer_id = str(uuid.uuid4())

    customer_name = (
        f"{random.choice(first_names)} "
        f"{random.choice(last_names)}"
    )

    city = random.choice(cities)
    date_of_birth = generate_dob()

    email_id = source_customer_id.replace("-", "")[:8]
    email = f"customer{email_id}@shree.example"

    customer = {
        "source_customer_id": source_customer_id,
        "customer_name": customer_name,
        "date_of_birth": date_of_birth,
        "city": city,
        "email": email
    }

    return customer


# 4. Test the function
customers = []

NUM_CUSTOMERS = 100

for i in range(NUM_CUSTOMERS):
    customer = generate_customer()
    customers.append(customer)

print("Total customers generated:", len(customers))

with open("data/raw/customers_batch_002.csv", "w", newline="") as file:
    fieldnames = [
        "source_customer_id",
        "customer_name",
        "date_of_birth",
        "city",
        "email"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(customers)

print("Customer data saved successfully!")

# Validate generated customer data

with open("data/raw/customers_batch_002.csv", "r", newline="") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

customer_ids = [row["source_customer_id"] for row in rows]
emails = [row["email"] for row in rows]

missing_values = sum(
    1 for row in rows
    if any(not value for value in row.values())
)

print("\nDATA VALIDATION")
print("Total records:", len(rows))
print("Unique customer IDs:", len(set(customer_ids)))
print("Unique emails:", len(set(emails)))
print("Missing values:", missing_values)




