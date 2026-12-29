
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.db_connection import get_test_connection
from src.ingestion import load_orders


class TestOrdersIngestionIntegration(unittest.TestCase):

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
                    CREATE TABLE raw.customers (
                        customer_id INTEGER PRIMARY KEY
                    );

                    CREATE TABLE raw.orders (
                        order_id VARCHAR PRIMARY KEY,
                        customer_id INTEGER NOT NULL,
                        order_status VARCHAR NOT NULL,
                        order_date TIMESTAMP NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );

                    CREATE TABLE raw.dead_letter_queue (
                        dlq_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        source_table VARCHAR NOT NULL,
                        source_file VARCHAR,
                        source_row_number INTEGER,
                        record_data JSONB NOT NULL,
                        error_reason TEXT NOT NULL,
                        failed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status VARCHAR NOT NULL DEFAULT 'PENDING',
                        retry_count INTEGER NOT NULL DEFAULT 0
                    );
                """)

                cursor.execute("""
                    INSERT INTO raw.customers (customer_id)
                    VALUES (101);
                """)

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "orders.csv"

        self.records = [
            {
                "order_id": "TEST-O001",
                "customer_id": "101",
                "order_status": "Confirmed",
                "order_date": "2026-12-20 10:00:00"
            },
            {
                "order_id": "TEST-O002",
                "customer_id": "999",
                "order_status": "Confirmed",
                "order_date": "2026-12-20 11:00:00"
            },
            {
                "order_id": "TEST-O003",
                "customer_id": "101",
                "order_status": "InvalidStatus",
                "order_date": "2026-12-20 12:00:00"
            }
        ]

        with open(self.csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "order_id",
                    "customer_id",
                    "order_status",
                    "order_date"
                ]
            )
            writer.writeheader()
            writer.writerows(self.records)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_order_ingestion_validation_dlq_and_duplicates(self):

        with (
            patch(
                "src.ingestion.load_orders.get_connection",
                side_effect=get_test_connection
            ),
            patch.object(
                load_orders,
                "CSV_FILE",
                self.csv_path
            )
        ):
            first_result = load_orders.load_orders()
            second_result = load_orders.load_orders()

        self.assertEqual(first_result["status"], "SUCCESS")
        self.assertEqual(first_result["inserted"], 1)
        self.assertEqual(first_result["rejected"], 2)
        self.assertEqual(first_result["duplicates_ignored"], 0)

        self.assertEqual(second_result["status"], "SUCCESS")
        self.assertEqual(second_result["inserted"], 0)
        self.assertEqual(second_result["rejected"], 2)
        self.assertEqual(second_result["duplicates_ignored"], 1)

        connection = get_test_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute("SELECT COUNT(*) FROM raw.orders;")
                order_count = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM raw.dead_letter_queue;
                """)
                dlq_count = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM raw.dead_letter_queue
                    WHERE error_reason LIKE 'Customer does not exist:%';
                """)
                unknown_customer_count = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM raw.dead_letter_queue
                    WHERE error_reason LIKE 'Invalid order_status:%';
                """)
                invalid_status_count = cursor.fetchone()[0]

            self.assertEqual(order_count, 1)
            self.assertEqual(dlq_count, 4)
            self.assertEqual(unknown_customer_count, 2)
            self.assertEqual(invalid_status_count, 2)

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
