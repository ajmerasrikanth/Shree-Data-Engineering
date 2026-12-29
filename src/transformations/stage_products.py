
from src.database.db_connection import get_connection


def stage_products():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Clear the previous staging snapshot
            cursor.execute("""
                TRUNCATE TABLE staging.products;
            """)

            # 2. Transfer products from raw to staging
            cursor.execute("""
                INSERT INTO staging.products (
                    product_id,
                    sku,
                    product_name,
                    category,
                    unit_price,
                    stock_quantity,
                    source_created_at
                )
                SELECT
                    product_id,
                    sku,
                    product_name,
                    category,
                    unit_price,
                    stock_quantity,
                    created_at
                FROM raw.products;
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
    result = stage_products()
    print("Product staging result:", result)

