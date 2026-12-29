
from src.database.db_connection import get_connection


def check_duplicate_order_items():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*)
                FROM (
                    SELECT order_id, product_id
                    FROM order_items
                    GROUP BY order_id, product_id
                    HAVING COUNT(*) > 1
                ) AS duplicates;
            """)

            duplicate_count = cursor.fetchone()[0]

            return duplicate_count

    finally:
        conn.close()

def check_orphan_orders():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*)
                FROM orders o
                LEFT JOIN customers c
                    ON o.customer_id = c.customer_id
                WHERE c.customer_id IS NULL;
            """)

            orphan_count = cursor.fetchone()[0]

            return orphan_count

    finally:
        conn.close()

def check_orphan_order_items():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*)
                FROM order_items oi
                LEFT JOIN orders o
                    ON oi.order_id = o.order_id
                LEFT JOIN products p
                    ON oi.product_id = p.product_id
                WHERE o.order_id IS NULL
                   OR p.product_id IS NULL;
            """)

            orphan_count = cursor.fetchone()[0]

            return orphan_count

    finally:
        conn.close()

def check_overpayments():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                WITH order_totals AS (
                    SELECT
                        order_id,
                        SUM(quantity * unit_price) AS order_total
                    FROM order_items
                    GROUP BY order_id
                ),
                payment_totals AS (
                    SELECT
                        order_id,
                        SUM(amount) AS paid_total
                    FROM payments
                    WHERE payment_status = 'Successful'
                    GROUP BY order_id
                )
                SELECT COUNT(*)
                FROM order_totals o
                JOIN payment_totals p
                    ON o.order_id = p.order_id
                WHERE p.paid_total > o.order_total;
            """)

            overpayment_count = cursor.fetchone()[0]

            return overpayment_count

    finally:
        conn.close()

def check_missing_customer_data():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*)
                FROM customers
                WHERE customer_name IS NULL
                   OR email IS NULL
                   OR city IS NULL;
            """)

            missing_count = cursor.fetchone()[0]

            return missing_count

    finally:
        conn.close()

def check_invalid_product_data():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*)
                FROM products
                WHERE product_name IS NULL
                   OR unit_price <= 0
                   OR stock_quantity < 0;
            """)

            invalid_count = cursor.fetchone()[0]

            return invalid_count

    finally:
        conn.close()



if __name__ == "__main__":

    validations = {
        "Duplicate order items": check_duplicate_order_items,
        "Orphan orders": check_orphan_orders,
        "Orphan order items": check_orphan_order_items,
        "Overpayments": check_overpayments,
        "Missing customer data": check_missing_customer_data,
        "Invalid product data": check_invalid_product_data
    }

    passed = 0
    failed = 0

    print("\n========== SHREE DATA QUALITY REPORT ==========\n")

    for check_name, check_function in validations.items():

        try:
            violation_count = check_function()

            if violation_count == 0:
                print(f"{check_name}: {violation_count} | PASS")
                passed += 1

            else:
                print(f"{check_name}: {violation_count} | FAIL")
                failed += 1

        except Exception as error:
            print(f"{check_name}: ERROR - {error}")
            failed += 1

    print("\n=============== FINAL SUMMARY ===============")
    print("Total checks:", len(validations))
    print("Passed:", passed)
    print("Failed:", failed)

    if failed == 0:
        print("Overall result: PASS")
    else:
        print("Overall result: FAIL")