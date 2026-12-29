
from pathlib import Path

from src.database.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "products.csv"


def load_products():

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Product CSV file not found: {CSV_FILE}"
        )

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Create temporary staging table
            cursor.execute("""
                CREATE TEMP TABLE product_staging AS
                SELECT
                    product_id,
                    sku,
                    product_name,
                    category,
                    unit_price,
                    stock_quantity
                FROM raw.products
                WITH NO DATA;
            """)

            # 2. Load CSV into temporary staging table
            with open(
                CSV_FILE, "r", newline="", encoding="utf-8"
            ) as file:

                with cursor.copy("""
                    COPY product_staging (
                        product_id,
                        sku,
                        product_name,
                        category,
                        unit_price,
                        stock_quantity
                    )
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE)
                """) as copy:

                    while data := file.read(1024 * 1024):
                        copy.write(data)

            # 3. Insert only new products into raw layer
            cursor.execute("""
                INSERT INTO raw.products (
                    product_id,
                    sku,
                    product_name,
                    category,
                    unit_price,
                    stock_quantity
                )
                SELECT
                    product_id,
                    sku,
                    product_name,
                    category,
                    unit_price,
                    stock_quantity
                FROM product_staging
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
    result = load_products()
    print("Product ingestion result:", result)
