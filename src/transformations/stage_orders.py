
from src.database.db_connection import get_connection


def stage_orders():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Clear the previous staging snapshot
            cursor.execute("""
                TRUNCATE TABLE staging.orders;
            """)

            # 2. Transfer orders from raw to staging
            cursor.execute("""
                INSERT INTO staging.orders (
                    order_id,
                    customer_id,
                    order_status,
                    order_date,
                    source_created_at
                )
                SELECT
                    order_id,
                    customer_id,
                    order_status,
                    order_date,
                    created_at
                FROM raw.orders;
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
    result = stage_orders()
    print("Order staging result:", result)

