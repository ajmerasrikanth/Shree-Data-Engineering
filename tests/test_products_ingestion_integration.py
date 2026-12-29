
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.db_connection import get_test_connection
from src.ingestion import load_products


class TestProductsIngestionIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        connection = get_test_connection()

        try:
            if not connection.info.dbname.endswith("_test"):
                raise RuntimeError("Refusing to modify a non-test database.")

            with connection.cursor() as cursor:
                cursor.execute("DROP SCHEMA IF EXISTS raw CASCADE;")
                cursor.execute("CREATE SCHEMA raw;")

                cursor.execute("""
                    CREATE TABLE raw.products (
                        product_id UUID PRIMARY KEY,
                        sku VARCHAR NOT NULL UNIQUE,
                        product_name VARCHAR NOT NULL,
                        category VARCHAR NOT NULL,
                        unit_price NUMERIC NOT NULL,
                        stock_quantity INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "products.csv"

        self.records = [
            {
                "product_id": "11111111-1111-1111-1111-111111111111",
                "sku": "TEST-P001",
                "product_name": "Laptop",
                "category": "Electronics",
                "unit_price": 50000,
                "stock_quantity": 10
            },
            {
                "product_id": "22222222-2222-2222-2222-222222222222",
                "sku": "TEST-P002",
                "product_name": "Keyboard",
                "category": "Accessories",
                "unit_price": 1500,
                "stock_quantity": 25
            },
            {
                "product_id": "33333333-3333-3333-3333-333333333333",
                "sku": "TEST-P003",
                "product_name": "Mouse",
                "category": "Accessories",
                "unit_price": 800,
                "stock_quantity": 40
            }
        ]

        with open(self.csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "product_id",
                    "sku",
                    "product_name",
                    "category",
                    "unit_price",
                    "stock_quantity"
                ]
            )
            writer.writeheader()
            writer.writerows(self.records)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reloading_same_csv_does_not_create_duplicates(self):

        with (
            patch(
                "src.ingestion.load_products.get_connection",
                side_effect=get_test_connection
            ),
            patch.object(
                load_products,
                "CSV_FILE",
                self.csv_path
            )
        ):
            first_result = load_products.load_products()
            second_result = load_products.load_products()

        self.assertEqual(first_result["status"], "SUCCESS")
        self.assertEqual(first_result["inserted"], 3)

        self.assertEqual(second_result["status"], "SUCCESS")
        self.assertEqual(second_result["inserted"], 0)

        connection = get_test_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM raw.products;")
                total_rows = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(DISTINCT sku)
                    FROM raw.products;
                """)
                unique_skus = cursor.fetchone()[0]

            self.assertEqual(total_rows, 3)
            self.assertEqual(unique_skus, 3)

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
