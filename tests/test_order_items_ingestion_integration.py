
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.db_connection import get_test_connection
from src.ingestion import load_order_items


class TestOrderItemsIngestionIntegration(unittest.TestCase):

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
                    CREATE TABLE raw.order_items (
                        order_item_id BIGINT GENERATED ALWAYS AS IDENTITY
                            PRIMARY KEY,
                        order_id VARCHAR NOT NULL,
                        product_id UUID NOT NULL,
                        quantity INTEGER NOT NULL,
                        unit_price NUMERIC NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );

                    CREATE UNIQUE INDEX
                        uq_raw_order_items_order_product
                    ON raw.order_items (order_id, product_id);
                """)

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "order_items.csv"

        self.records = [
            {
                "order_id": "TEST-O001",
                "product_id": "11111111-1111-1111-1111-111111111111",
                "quantity": 2,
                "unit_price": 100
            },
            {
                "order_id": "TEST-O002",
                "product_id": "22222222-2222-2222-2222-222222222222",
                "quantity": 1,
                "unit_price": 200
            },
            {
                "order_id": "TEST-O003",
                "product_id": "33333333-3333-3333-3333-333333333333",
                "quantity": 3,
                "unit_price": 50
            }
        ]

        with open(self.csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "order_id",
                    "product_id",
                    "quantity",
                    "unit_price"
                ]
            )
            writer.writeheader()
            writer.writerows(self.records)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reloading_same_csv_does_not_create_duplicates(self):

        with (
            patch(
                "src.ingestion.load_order_items.get_connection",
                side_effect=get_test_connection
            ),
            patch.object(
                load_order_items,
                "CSV_FILE",
                self.csv_path
            )
        ):
            first_result = load_order_items.load_order_items()
            second_result = load_order_items.load_order_items()

        self.assertEqual(first_result["status"], "SUCCESS")
        self.assertEqual(first_result["inserted"], 3)

        self.assertEqual(second_result["status"], "SUCCESS")
        self.assertEqual(second_result["inserted"], 0)

        connection = get_test_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM raw.order_items;")
                total_rows = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(DISTINCT (order_id, product_id))
                    FROM raw.order_items;
                """)
                unique_combinations = cursor.fetchone()[0]

            self.assertEqual(total_rows, 3)
            self.assertEqual(unique_combinations, 3)

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
