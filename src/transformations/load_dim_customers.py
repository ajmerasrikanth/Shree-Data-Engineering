
from src.database.db_connection import get_connection


def load_dim_customers():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Identify and expire changed customer records
            cursor.execute("""
                UPDATE warehouse.dim_customers AS dim
                SET
                    effective_to = CURRENT_TIMESTAMP,
                    is_current = FALSE
                FROM staging.customers AS src
                WHERE dim.customer_id = src.customer_id
                  AND dim.is_current = TRUE
                  AND (
                      dim.customer_name IS DISTINCT FROM src.customer_name
                      OR dim.date_of_birth IS DISTINCT FROM src.date_of_birth
                      OR dim.city IS DISTINCT FROM src.city
                      OR dim.email IS DISTINCT FROM src.email
                  );
            """)

            expired_count = cursor.rowcount

            # 2. Insert new customers and new versions
            cursor.execute("""
                INSERT INTO warehouse.dim_customers (
                    customer_id,
                    source_customer_id,
                    customer_name,
                    date_of_birth,
                    city,
                    email,
                    effective_from,
                    effective_to,
                    is_current
                )
                SELECT
                    src.customer_id,
                    src.source_customer_id,
                    src.customer_name,
                    src.date_of_birth,
                    src.city,
                    src.email,
                    CASE
                        WHEN EXISTS (
                            SELECT 1
                            FROM warehouse.dim_customers AS history
                            WHERE history.customer_id = src.customer_id
                        )
                        THEN CURRENT_TIMESTAMP
                        ELSE TIMESTAMP '2025-01-01 00:00:00'
                    END,
                    TIMESTAMP '9999-12-31 23:59:59',
                    TRUE
                FROM staging.customers AS src
                LEFT JOIN warehouse.dim_customers AS dim
                    ON dim.customer_id = src.customer_id
                   AND dim.is_current = TRUE
                WHERE dim.customer_id IS NULL;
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
    result = load_dim_customers()
    print("Customer dimension result:", result)

