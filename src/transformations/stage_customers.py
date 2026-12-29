
from src.database.db_connection import get_connection


def stage_customers():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Clear the previous staging snapshot
            cursor.execute("""
                TRUNCATE TABLE staging.customers;
            """)

            # 2. Transfer customers from raw to staging
            cursor.execute("""
                INSERT INTO staging.customers (
                    customer_id,
                    source_customer_id,
                    customer_name,
                    date_of_birth,
                    city,
                    email,
                    source_created_at
                )
                SELECT
                    customer_id,
                    source_customer_id,
                    customer_name,
                    date_of_birth,
                    city,
                    email,
                    created_at
                FROM raw.customers;
            """)

            staged_count = cursor.rowcount

        connection.commit()

        return {
            "status": "SUCCESS",
            "staged": staged_count
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    result = stage_customers()
    print("Customer staging result:", result)
