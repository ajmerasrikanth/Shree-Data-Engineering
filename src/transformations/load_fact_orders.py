
from src.database.db_connection import get_connection


def load_fact_orders():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO warehouse.fact_orders (
                    order_id,
                    customer_key,
                    order_date_key,
                    order_status,
                    order_total_amount,
                    total_quantity,
                    line_count
                )
                SELECT
                    o.order_id,
                    c.customer_key,
                    d.date_key,
                    o.order_status,
                    items.order_total_amount,
                    items.total_quantity,
                    items.line_count

                FROM staging.orders AS o

                JOIN warehouse.dim_customers AS c
                    ON o.customer_id = c.customer_id
                   AND o.order_date >= c.effective_from
                   AND o.order_date < c.effective_to

                JOIN warehouse.dim_date AS d
                    ON o.order_date::DATE = d.full_date

                JOIN (
                    SELECT
                        order_id,
                        SUM(quantity * unit_price) AS order_total_amount,
                        SUM(quantity) AS total_quantity,
                        COUNT(*) AS line_count
                    FROM staging.order_items
                    GROUP BY order_id
                ) AS items
                    ON o.order_id = items.order_id

                ON CONFLICT (order_id) DO NOTHING;
            """)

            inserted_count = cursor.rowcount

        connection.commit()

        return {
            "status": "SUCCESS",
            "inserted": inserted_count
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    result = load_fact_orders()
    print("Fact orders result:", result)
