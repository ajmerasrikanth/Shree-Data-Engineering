
from src.database.db_connection import get_connection


def stage_order_items():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Clear the previous staging snapshot
            cursor.execute("""
                TRUNCATE TABLE staging.order_items;
            """)

            # 2. Transfer order items from raw to staging
            cursor.execute("""
                INSERT INTO staging.order_items (
                    order_item_id,
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    source_created_at
                )
                SELECT
                    order_item_id,
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    created_at
                FROM raw.order_items;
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
    result = stage_order_items()
    print("Order items staging result:", result)
