
from src.database.db_connection import get_connection


def check_duplicate_order_items():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM (
                    SELECT order_item_id
                    FROM staging.order_items
                    GROUP BY order_item_id
                    HAVING COUNT(*) > 1
                ) AS duplicates;
            """)

            return cursor.fetchone()[0]

    finally:
        conn.close()


def check_orphan_orders():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM staging.orders o
                LEFT JOIN staging.customers c
                    ON o.customer_id = c.customer_id
                WHERE c.customer_id IS NULL;
            """)

            return cursor.fetchone()[0]

    finally:
        conn.close()


def check_orphan_order_items():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM staging.order_items oi
                LEFT JOIN staging.orders o
                    ON oi.order_id = o.order_id
                LEFT JOIN staging.products p
                    ON oi.product_id = p.product_id
                WHERE o.order_id IS NULL
                   OR p.product_id IS NULL;
            """)

            return cursor.fetchone()[0]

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
                    FROM staging.order_items
                    GROUP BY order_id
                ),
                payment_totals AS (
                    SELECT
                        order_id,
                        SUM(amount) AS paid_total
                    FROM staging.payments
                    WHERE payment_status = 'Successful'
                    GROUP BY order_id
                )
                SELECT COUNT(*)
                FROM order_totals o
                JOIN payment_totals p
                    ON o.order_id = p.order_id
                WHERE p.paid_total > o.order_total;
            """)

            return cursor.fetchone()[0]

    finally:
        conn.close()


def check_missing_customer_data():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM staging.customers
                WHERE customer_name IS NULL
                   OR email IS NULL
                   OR city IS NULL;
            """)

            return cursor.fetchone()[0]

    finally:
        conn.close()


def check_invalid_product_data():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM staging.products
                WHERE product_name IS NULL
                   OR unit_price <= 0
                   OR stock_quantity < 0;
            """)

            return cursor.fetchone()[0]

    finally:
        conn.close()


def run_data_quality_checks():

    validations = {
        "Duplicate order items": check_duplicate_order_items,
        "Orphan orders": check_orphan_orders,
        "Orphan order items": check_orphan_order_items,
        "Overpayments": check_overpayments,
        "Missing customer data": check_missing_customer_data,
        "Invalid product data": check_invalid_product_data
    }

    results = {}
    passed = 0
    failed = 0
    errors = 0

    print("\n========== SHREE DATA QUALITY REPORT ==========\n")

    for check_name, check_function in validations.items():

        try:
            violation_count = check_function()

            if violation_count == 0:
                status = "PASS"
                passed += 1
            else:
                status = "FAIL"
                failed += 1

            results[check_name] = {
                "status": status,
                "violation_count": violation_count
            }

            print(f"{check_name}: {violation_count} | {status}")

        except Exception as error:
            errors += 1

            results[check_name] = {
                "status": "ERROR",
                "violation_count": None,
                "error": str(error)
            }

            print(f"{check_name}: ERROR - {error}")

    results["summary"] = {
        "total_checks": len(validations),
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "overall_status": (
            "PASS" if failed == 0 and errors == 0 else "FAIL"
        )
    }

    print("\n=============== FINAL SUMMARY ===============")
    print("Total checks:", len(validations))
    print("Passed:", passed)
    print("Failed:", failed)
    print("Errors:", errors)
    print("Overall result:", results["summary"]["overall_status"])

    return results


if __name__ == "__main__":
    run_data_quality_checks()







