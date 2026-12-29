
import unittest
from unittest.mock import patch

from tests.db_connection import get_test_connection
from src.validation import data_quality


class TestDataQualityIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Verify the dedicated test database before changing anything.
        connection = get_test_connection()

        try:
            if not connection.info.dbname.endswith("_test"):
                raise RuntimeError(
                    "Refusing to modify a database that is not a test database."
                )

            with connection.cursor() as cursor:

                cursor.execute("DROP SCHEMA IF EXISTS staging CASCADE;")
                cursor.execute("CREATE SCHEMA staging;")

                cursor.execute("""
                    CREATE TABLE staging.customers (
                        customer_id INTEGER NOT NULL,
                        source_customer_id VARCHAR NOT NULL,
                        customer_name VARCHAR NOT NULL,
                        date_of_birth DATE,
                        city VARCHAR NOT NULL,
                        email VARCHAR,
                        source_created_at TIMESTAMP,
                        staged_at TIMESTAMP
                    );

                    CREATE TABLE staging.products (
                        product_id UUID NOT NULL,
                        sku VARCHAR NOT NULL,
                        product_name VARCHAR NOT NULL,
                        category VARCHAR NOT NULL,
                        unit_price NUMERIC NOT NULL,
                        stock_quantity INTEGER NOT NULL,
                        source_created_at TIMESTAMP,
                        staged_at TIMESTAMP
                    );

                    CREATE TABLE staging.orders (
                        order_id VARCHAR NOT NULL,
                        customer_id INTEGER NOT NULL,
                        order_status VARCHAR NOT NULL,
                        order_date TIMESTAMP NOT NULL,
                        source_created_at TIMESTAMP,
                        staged_at TIMESTAMP
                    );

                    CREATE TABLE staging.order_items (
                        order_item_id BIGINT NOT NULL,
                        order_id VARCHAR NOT NULL,
                        product_id UUID NOT NULL,
                        quantity INTEGER NOT NULL,
                        unit_price NUMERIC NOT NULL,
                        source_created_at TIMESTAMP,
                        staged_at TIMESTAMP
                    );

                    CREATE TABLE staging.payments (
                        payment_id BIGINT NOT NULL,
                        order_id VARCHAR NOT NULL,
                        payment_attempt_number INTEGER NOT NULL,
                        amount NUMERIC NOT NULL,
                        payment_method VARCHAR NOT NULL,
                        payment_status VARCHAR NOT NULL,
                        gateway_transaction_id VARCHAR,
                        payment_date TIMESTAMP NOT NULL,
                        source_created_at TIMESTAMP,
                        staged_at TIMESTAMP
                    );
                """)

                # Customers: one valid, one with missing email.
                cursor.execute("""
                    INSERT INTO staging.customers
                        (customer_id, source_customer_id, customer_name,
                         city, email)
                    VALUES
                        (1, 'TEST-C001', 'Customer One',
                         'Hyderabad', 'one@test.com'),
                        (2, 'TEST-C002', 'Customer Two',
                         'Hyderabad', NULL);
                """)

                # Products: one valid, one with invalid price and stock.
                cursor.execute("""
                    INSERT INTO staging.products
                        (product_id, sku, product_name, category,
                         unit_price, stock_quantity)
                    VALUES
                        ('11111111-1111-1111-1111-111111111111',
                         'TEST-P001', 'Valid Product', 'Electronics',
                         100, 10),
                        ('22222222-2222-2222-2222-222222222222',
                         'TEST-P002', 'Invalid Product', 'Electronics',
                         -10, -5);
                """)

                # One valid order and one order referencing a missing customer.
                cursor.execute("""
                    INSERT INTO staging.orders
                        (order_id, customer_id, order_status, order_date)
                    VALUES
                        ('TEST-O001', 1, 'Confirmed', CURRENT_TIMESTAMP),
                        ('TEST-O002', 999, 'Confirmed', CURRENT_TIMESTAMP);
                """)

                # Duplicate ID, missing order, and missing product.
                cursor.execute("""
                    INSERT INTO staging.order_items
                        (order_item_id, order_id, product_id,
                         quantity, unit_price)
                    VALUES
                        (1001, 'TEST-O001',
                         '11111111-1111-1111-1111-111111111111', 1, 100),
                        (1001, 'TEST-O001',
                         '11111111-1111-1111-1111-111111111111', 1, 100),
                        (1002, 'TEST-MISSING-ORDER',
                         '11111111-1111-1111-1111-111111111111', 1, 50),
                        (1003, 'TEST-O001',
                         '33333333-3333-3333-3333-333333333333', 1, 50);
                """)

                # Order total = 250; successful payment = 300.
                cursor.execute("""
                    INSERT INTO staging.payments
                        (payment_id, order_id, payment_attempt_number,
                         amount, payment_method, payment_status,
                         payment_date)
                    VALUES
                        (2001, 'TEST-O001', 1, 300,
                         'Card', 'Successful', CURRENT_TIMESTAMP);
                """)

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        # Redirect the real validation functions to shree_test.
        cls.connection_patch = patch(
            "src.validation.data_quality.get_connection",
            side_effect=get_test_connection
        )
        cls.connection_patch.start()

    @classmethod
    def tearDownClass(cls):
        cls.connection_patch.stop()

    def test_duplicate_order_items(self):
        self.assertEqual(
            data_quality.check_duplicate_order_items(), 1
        )

    def test_orphan_orders(self):
        self.assertEqual(
            data_quality.check_orphan_orders(), 1
        )

    def test_orphan_order_items(self):
        self.assertEqual(
            data_quality.check_orphan_order_items(), 2
        )

    def test_overpayments(self):
        self.assertEqual(
            data_quality.check_overpayments(), 1
        )

    def test_missing_customer_data(self):
        self.assertEqual(
            data_quality.check_missing_customer_data(), 1
        )

    def test_invalid_product_data(self):
        self.assertEqual(
            data_quality.check_invalid_product_data(), 1
        )


if __name__ == "__main__":
    unittest.main()
