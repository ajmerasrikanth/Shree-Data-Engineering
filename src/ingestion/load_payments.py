
from pathlib import Path

from src.database.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "payments.csv"


def load_payments():

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Payments CSV file not found: {CSV_FILE}"
        )

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Create temporary staging table
            cursor.execute("""
                CREATE TEMP TABLE payment_staging AS
                SELECT
                    order_id,
                    payment_attempt_number,
                    amount,
                    payment_method,
                    payment_status,
                    gateway_transaction_id,
                    payment_date
                FROM raw.payments
                WITH NO DATA;
            """)

            # 2. Load CSV into temporary staging table
            with open(
                CSV_FILE, "r", newline="", encoding="utf-8"
            ) as file:

                with cursor.copy("""
                    COPY payment_staging (
                        order_id,
                        payment_attempt_number,
                        amount,
                        payment_method,
                        payment_status,
                        gateway_transaction_id,
                        payment_date
                    )
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE)
                """) as copy:

                    while data := file.read(1024 * 1024):
                        copy.write(data)

            # 3. Insert only new payment attempts into raw layer
            cursor.execute("""
                INSERT INTO raw.payments (
                    order_id,
                    payment_attempt_number,
                    amount,
                    payment_method,
                    payment_status,
                    gateway_transaction_id,
                    payment_date
                )
                SELECT
                    order_id,
                    payment_attempt_number,
                    amount,
                    payment_method,
                    payment_status,
                    gateway_transaction_id,
                    payment_date
                FROM payment_staging
                ON CONFLICT DO NOTHING;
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
    result = load_payments()
    print("Payments ingestion result:", result)
