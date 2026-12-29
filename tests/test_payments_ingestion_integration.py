
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.db_connection import get_test_connection
from src.ingestion import load_payments


class TestPaymentsIngestionIntegration(unittest.TestCase):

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
                    CREATE TABLE raw.payments (
                        payment_id BIGINT
                            GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        order_id VARCHAR NOT NULL,
                        payment_attempt_number INTEGER NOT NULL,
                        amount NUMERIC NOT NULL,
                        payment_method VARCHAR NOT NULL,
                        payment_status VARCHAR NOT NULL,
                        gateway_transaction_id VARCHAR UNIQUE,
                        payment_date TIMESTAMP NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        CONSTRAINT uq_order_payment_attempt
                            UNIQUE (order_id, payment_attempt_number)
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
        self.csv_path = Path(self.temp_dir.name) / "payments.csv"

        self.records = [
            {
                "order_id": "TEST-O001",
                "payment_attempt_number": 1,
                "amount": 1000,
                "payment_method": "Card",
                "payment_status": "Failed",
                "gateway_transaction_id": "TEST-TXN001",
                "payment_date": "2026-12-20 10:00:00"
            },
            {
                "order_id": "TEST-O001",
                "payment_attempt_number": 2,
                "amount": 1000,
                "payment_method": "UPI",
                "payment_status": "Successful",
                "gateway_transaction_id": "TEST-TXN002",
                "payment_date": "2026-12-20 10:05:00"
            },
            {
                "order_id": "TEST-O002",
                "payment_attempt_number": 1,
                "amount": 500,
                "payment_method": "Card",
                "payment_status": "Successful",
                "gateway_transaction_id": "TEST-TXN003",
                "payment_date": "2026-12-20 11:00:00"
            }
        ]

        with open(self.csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "order_id",
                    "payment_attempt_number",
                    "amount",
                    "payment_method",
                    "payment_status",
                    "gateway_transaction_id",
                    "payment_date"
                ]
            )
            writer.writeheader()
            writer.writerows(self.records)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reloading_same_csv_preserves_payment_attempts(self):

        with (
            patch(
                "src.ingestion.load_payments.get_connection",
                side_effect=get_test_connection
            ),
            patch.object(
                load_payments,
                "CSV_FILE",
                self.csv_path
            )
        ):
            first_result = load_payments.load_payments()
            second_result = load_payments.load_payments()

        self.assertEqual(first_result["status"], "SUCCESS")
        self.assertEqual(first_result["inserted"], 3)

        self.assertEqual(second_result["status"], "SUCCESS")
        self.assertEqual(second_result["inserted"], 0)

        connection = get_test_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM raw.payments;")
                total_rows = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(DISTINCT (order_id, payment_attempt_number))
                    FROM raw.payments;
                """)
                unique_attempts = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM raw.payments
                    WHERE order_id = 'TEST-O001';
                """)
                first_order_attempts = cursor.fetchone()[0]

            self.assertEqual(total_rows, 3)
            self.assertEqual(unique_attempts, 3)
            self.assertEqual(first_order_attempts, 2)

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
