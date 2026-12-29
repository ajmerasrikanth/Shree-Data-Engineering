
from src.database.db_connection import get_connection


def load_fact_order_items():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO warehouse.fact_order_items (
                    order_item_id,
                    order_id,
                    product_key,
                    order_date_key,
                    quantity,
                    unit_price,
                    line_total_amount
                )
                SELECT
                    oi.order_item_id,
                    oi.order_id,
                    p.product_key,
                    d.date_key,
                    oi.quantity,
                    oi.unit_price,
                    oi.quantity * oi.unit_price

                FROM staging.order_items AS oi

                JOIN staging.orders AS o
                    ON oi.order_id = o.order_id

                JOIN warehouse.dim_products AS p
                    ON oi.product_id = p.product_id
                   AND o.order_date >= p.effective_from
                   AND o.order_date < p.effective_to

                JOIN warehouse.dim_date AS d
                    ON o.order_date::DATE = d.full_date

                ON CONFLICT (order_item_id) DO NOTHING;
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
    result = load_fact_order_items()
    print("Fact order items result:", result)
