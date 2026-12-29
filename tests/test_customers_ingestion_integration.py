
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.db_connection import get_test_connection
from src.ingestion import load_customers


class TestCustomersIngestionIntegration(unittest.TestCase):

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
                        customer_id INTEGER
                            GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        customer_name VARCHAR NOT NULL,
                        date_of_birth DATE,
                        city VARCHAR NOT NULL,
                        email VARCHAR UNIQUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        source_customer_id VARCHAR NOT NULL UNIQUE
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
        self.csv_path = Path(self.temp_dir.name) / "customers.csv"

        self.records = [
            {
                "source_customer_id": "TEST-C001",
                "customer_name": "Customer One",
                "date_of_birth": "2000-01-15",
                "city": "Hyderabad",
                "email": "one@test.com"
            },
            {
                "source_customer_id": "TEST-C002",
                "customer_name": "Customer Two",
                "date_of_birth": "1999-06-20",
                "city": "Warangal",
                "email": "two@test.com"
            },
            {
                "source_customer_id": "TEST-C003",
                "customer_name": "Customer Three",
                "date_of_birth": "",
                "city": "Karimnagar",
                "email": "three@test.com"
            }
        ]

        with open(self.csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "source_customer_id",
                    "customer_name",
                    "date_of_birth",
                    "city",
                    "email"
                ]
            )
            writer.writeheader()
            writer.writerows(self.records)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reloading_same_csv_does_not_create_duplicates(self):

        with (
            patch(
                "src.ingestion.load_customers.get_connection",
                side_effect=get_test_connection
            ),
            patch.object(
                load_customers,
                "CSV_FILE",
                self.csv_path
            )
        ):
            first_result = load_customers.load_customers()
            second_result = load_customers.load_customers()

        self.assertEqual(first_result["status"], "SUCCESS")
        self.assertEqual(first_result["inserted"], 3)

        self.assertEqual(second_result["status"], "SUCCESS")
        self.assertEqual(second_result["inserted"], 0)

        connection = get_test_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM raw.customers;")
                total_rows = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(DISTINCT source_customer_id)
                    FROM raw.customers;
                """)
                unique_customers = cursor.fetchone()[0]

            self.assertEqual(total_rows, 3)
            self.assertEqual(unique_customers, 3)

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
