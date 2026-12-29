
from pathlib import Path

from src.database.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "order_items.csv"


def load_order_items():

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Order items CSV file not found: {CSV_FILE}"
        )

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Create temporary staging table
            cursor.execute("""
                CREATE TEMP TABLE order_item_staging AS
                SELECT
                    order_id,
                    product_id,
                    quantity,
                    unit_price
                FROM raw.order_items
                WITH NO DATA;
            """)

            # 2. Load CSV into temporary staging table
            with open(
                CSV_FILE, "r", newline="", encoding="utf-8"
            ) as file:

                with cursor.copy("""
                    COPY order_item_staging (
                        order_id,
                        product_id,
                        quantity,
                        unit_price
                    )
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE)
                """) as copy:

                    while data := file.read(1024 * 1024):
                        copy.write(data)

            # 3. Insert only new order/product combinations
            cursor.execute("""
                INSERT INTO raw.order_items (
                    order_id,
                    product_id,
                    quantity,
                    unit_price
                )
                SELECT
                    order_id,
                    product_id,
                    quantity,
                    unit_price
                FROM order_item_staging
                ON CONFLICT (order_id, product_id)
                DO NOTHING;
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
    result = load_order_items()
    print("Order items ingestion result:", result)
