
from src.database.db_connection import get_connection


def load_dim_products():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Expire current versions when tracked attributes change
            cursor.execute("""
                UPDATE warehouse.dim_products AS dim
                SET
                    effective_to = CURRENT_TIMESTAMP,
                    is_current = FALSE
                FROM staging.products AS src
                WHERE dim.product_id = src.product_id
                  AND dim.is_current = TRUE
                  AND (
                      dim.sku IS DISTINCT FROM src.sku
                      OR dim.product_name IS DISTINCT FROM src.product_name
                      OR dim.category IS DISTINCT FROM src.category
                      OR dim.unit_price IS DISTINCT FROM src.unit_price
                  );
            """)

            expired_count = cursor.rowcount

            # 2. Insert new products and new historical versions
            cursor.execute("""
                INSERT INTO warehouse.dim_products (
                    product_id,
                    sku,
                    product_name,
                    category,
                    unit_price,
                    effective_from,
                    effective_to,
                    is_current
                )
                SELECT
                    src.product_id,
                    src.sku,
                    src.product_name,
                    src.category,
                    src.unit_price,
                    CASE
                        WHEN EXISTS (
                            SELECT 1
                            FROM warehouse.dim_products AS history
                            WHERE history.product_id = src.product_id
                        )
                        THEN CURRENT_TIMESTAMP
                        ELSE TIMESTAMP '2025-01-01 00:00:00'
                    END,
                    TIMESTAMP '9999-12-31 23:59:59',
                    TRUE
                FROM staging.products AS src
                LEFT JOIN warehouse.dim_products AS dim
                    ON dim.product_id = src.product_id
                   AND dim.is_current = TRUE
                WHERE dim.product_id IS NULL;
            """)

            inserted_count = cursor.rowcount

        connection.commit()

        return {
            "status": "SUCCESS",
            "expired": expired_count,
            "inserted": inserted_count
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    result = load_dim_products()
    print("Product dimension result:", result)

