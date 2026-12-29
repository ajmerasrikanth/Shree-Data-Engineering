
from src.database.db_connection import get_connection


def stage_payments():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Clear the previous staging snapshot
            cursor.execute("""
                TRUNCATE TABLE staging.payments;
            """)

            # 2. Transfer payments from raw to staging
            cursor.execute("""
                INSERT INTO staging.payments (
                    payment_id,
                    order_id,
                    payment_attempt_number,
                    amount,
                    payment_method,
                    payment_status,
                    gateway_transaction_id,
                    payment_date,
                    source_created_at
                )
                SELECT
                    payment_id,
                    order_id,
                    payment_attempt_number,
                    amount,
                    payment_method,
                    payment_status,
                    gateway_transaction_id,
                    payment_date,
                    created_at
                FROM raw.payments;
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
    result = stage_payments()
    print("Payments staging result:", result)
