
from pathlib import Path

from src.database.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "customers_batch_002.csv"


def load_customers():

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Customer CSV file not found: {CSV_FILE}"
        )

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Create temporary staging table
            cursor.execute("""
                CREATE TEMP TABLE customer_staging AS
                SELECT
                    source_customer_id,
                    customer_name,
                    date_of_birth,
                    city,
                    email
                FROM raw.customers
                WITH NO DATA;
            """)

            # 2. Load CSV into temporary staging table
            with open(
                CSV_FILE, "r", newline="", encoding="utf-8"
            ) as file:

                with cursor.copy("""
                    COPY customer_staging (
                        source_customer_id,
                        customer_name,
                        date_of_birth,
                        city,
                        email
                    )
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE)
                """) as copy:

                    while data := file.read(1024 * 1024):
                        copy.write(data)

            # 3. Insert only new customers into raw layer
            cursor.execute("""
                INSERT INTO raw.customers (
                    source_customer_id,
                    customer_name,
                    date_of_birth,
                    city,
                    email
                )
                SELECT
                    source_customer_id,
                    customer_name,
                    date_of_birth,
                    city,
                    email
                FROM customer_staging
                ON CONFLICT DO NOTHING;
            """)

            inserted_count = cursor.rowcount

        # 4. Commit transaction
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
    result = load_customers()
    print("Customer ingestion result:", result)


    