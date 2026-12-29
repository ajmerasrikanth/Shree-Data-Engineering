
from src.database.db_connection import get_connection


def load_fact_payments():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO warehouse.fact_payments (
                    payment_id,
                    order_id,
                    order_date_key,
                    payment_date_key,
                    payment_attempt_number,
                    amount,
                    payment_method,
                    payment_status,
                    gateway_transaction_id
                )
                SELECT
                    p.payment_id,
                    p.order_id,
                    order_date.date_key,
                    payment_date.date_key,
                    p.payment_attempt_number,
                    p.amount,
                    p.payment_method,
                    p.payment_status,
                    p.gateway_transaction_id

                FROM staging.payments AS p

                JOIN staging.orders AS o
                    ON p.order_id = o.order_id

                JOIN warehouse.dim_date AS order_date
                    ON o.order_date::DATE = order_date.full_date

                JOIN warehouse.dim_date AS payment_date
                    ON p.payment_date::DATE = payment_date.full_date

                ON CONFLICT (payment_id) DO NOTHING;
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
    result = load_fact_payments()
    print("Fact payments result:", result)

