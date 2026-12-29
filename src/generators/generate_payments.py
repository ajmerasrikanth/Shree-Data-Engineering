from src.generators.payment_scenarios import get_payment_scenario
import csv
import random
import uuid
from pathlib import Path
from datetime import timedelta
from decimal import Decimal

from src.database.db_connection import get_connection


NUM_ORDERS = {
    "successful_first_attempt": 30000,
    "failed_then_successful": 7500,
    "partial_payments": 5000,
    "failed_only": 5000,
    "pending": 2500
}

PAYMENT_METHODS = ["UPI", "Card", "Net Banking"]


def get_order_totals():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT
                    o.order_id,
                    o.order_date,
                    SUM(oi.quantity * oi.unit_price) AS order_total
                FROM raw.orders o
                JOIN raw.order_items oi
                    ON o.order_id = oi.order_id
                GROUP BY o.order_id, o.order_date;
            """)

            return {
                row[0]: (row[1], row[2])
                for row in cursor.fetchall()
            }

    finally:
        conn.close()


def create_payment(
    order_id,
    attempt_number,
    amount,
    status,
    payment_date
):
    return {
        "order_id": order_id,
        "payment_attempt_number": attempt_number,
        "amount": amount,
        "payment_method": random.choice(PAYMENT_METHODS),
        "payment_status": status,
        "gateway_transaction_id": str(uuid.uuid4()),
        "payment_date": payment_date
    }


def generate_payments(order_totals):

    order_ids = list(order_totals.keys())

    if len(order_ids) != sum(NUM_ORDERS.values()):
        raise ValueError("Unexpected number of orders.")

    payments = []

    for order_id in order_ids:

        order_number = int(order_id.split("-")[1])

        scenario = get_payment_scenario(order_number)

        order_date, order_total = order_totals[order_id]

        first_date = order_date + timedelta(
            minutes=random.randint(1, 60)
        )

        if scenario == "successful_first_attempt":

            payments.append(
                create_payment(
                    order_id, 1, order_total,
                    "Successful", first_date
                )
            )

        elif scenario == "failed_then_successful":

            second_date = first_date + timedelta(
                minutes=random.randint(1, 60)
            )

            payments.append(
                create_payment(
                    order_id, 1, order_total,
                    "Failed", first_date
                )
            )

            payments.append(
                create_payment(
                    order_id, 2, order_total,
                    "Successful", second_date
                )
            )

        elif scenario == "partial_payments":

            first_amount = (
                order_total * Decimal(
                    str(round(random.uniform(0.2, 0.8), 4))
                )
            ).quantize(Decimal("0.01"))

            second_amount = order_total - first_amount

            second_date = first_date + timedelta(
                minutes=random.randint(1, 60)
            )

            payments.append(
                create_payment(
                    order_id, 1, first_amount,
                    "Successful", first_date
                )
            )

            payments.append(
                create_payment(
                    order_id, 2, second_amount,
                    "Successful", second_date
                )
            )

        elif scenario == "failed_only":

            payments.append(
                create_payment(
                    order_id, 1, order_total,
                    "Failed", first_date
                )
            )

        elif scenario == "pending":

            payments.append(
                create_payment(
                    order_id, 1, order_total,
                    "Pending", first_date
                )
            )

    return payments


def validate_payments(payments, order_totals):

    order_attempts = {}
    gateway_ids = set()
    invalid_orders = 0
    invalid_amounts = 0
    invalid_statuses = 0
    invalid_attempts = 0

    for payment in payments:

        order_id = payment["order_id"]

        if order_id not in order_totals:
            invalid_orders += 1

        if payment["amount"] <= 0:
            invalid_amounts += 1

        if payment["payment_status"] not in [
            "Pending", "Successful", "Failed"
        ]:
            invalid_statuses += 1

        if payment["gateway_transaction_id"] in gateway_ids:
            invalid_attempts += 1

        gateway_ids.add(payment["gateway_transaction_id"])

        order_attempts.setdefault(order_id, []).append(
            payment["payment_attempt_number"]
        )

    duplicate_attempts = sum(
        len(numbers) != len(set(numbers))
        for numbers in order_attempts.values()
    )

    print("\n--- PAYMENT VALIDATION ---")
    print("Total payment records:", len(payments))
    print("Unique gateway IDs:", len(gateway_ids))
    print("Invalid order references:", invalid_orders)
    print("Invalid amounts:", invalid_amounts)
    print("Invalid statuses:", invalid_statuses)
    print("Duplicate gateway IDs:", invalid_attempts)
    print("Orders with duplicate attempt numbers:", duplicate_attempts)

    assert len(payments) == 62500
    assert len(gateway_ids) == len(payments)
    assert invalid_orders == 0
    assert invalid_amounts == 0
    assert invalid_statuses == 0
    assert invalid_attempts == 0
    assert duplicate_attempts == 0

    print("All basic validations passed!")


def export_payments(payments):

    output_path = Path("data/raw/payments.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "order_id",
        "payment_attempt_number",
        "amount",
        "payment_method",
        "payment_status",
        "gateway_transaction_id",
        "payment_date"
    ]

    with open(output_path, "w", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for payment in payments:
            row = payment.copy()
            row["payment_date"] = row["payment_date"].isoformat(
                sep=" "
            )
            writer.writerow(row)

    print(f"\nPayments saved successfully: {output_path}")


if __name__ == "__main__":

    order_totals = get_order_totals()

    print("Orders retrieved:", len(order_totals))

    payments = generate_payments(order_totals)

    validate_payments(payments, order_totals)

    export_payments(payments)
