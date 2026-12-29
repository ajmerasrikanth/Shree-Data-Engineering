
import unittest
from unittest.mock import patch

from src.validation import data_quality


class TestDataQualityChecks(unittest.TestCase):

    @patch("src.validation.data_quality.check_invalid_product_data", return_value=0)
    @patch("src.validation.data_quality.check_missing_customer_data", return_value=0)
    @patch("src.validation.data_quality.check_overpayments", return_value=0)
    @patch("src.validation.data_quality.check_orphan_order_items", return_value=0)
    @patch("src.validation.data_quality.check_orphan_orders", return_value=0)
    @patch("src.validation.data_quality.check_duplicate_order_items", return_value=0)
    def test_all_checks_pass(
        self, *mock_checks
    ):
        results = data_quality.run_data_quality_checks()

        self.assertEqual(results["summary"]["total_checks"], 6)
        self.assertEqual(results["summary"]["passed"], 6)
        self.assertEqual(results["summary"]["failed"], 0)
        self.assertEqual(results["summary"]["errors"], 0)
        self.assertEqual(results["summary"]["overall_status"], "PASS")

    @patch("src.validation.data_quality.check_invalid_product_data", return_value=3)
    @patch("src.validation.data_quality.check_missing_customer_data", return_value=0)
    @patch("src.validation.data_quality.check_overpayments", return_value=0)
    @patch("src.validation.data_quality.check_orphan_order_items", return_value=0)
    @patch("src.validation.data_quality.check_orphan_orders", return_value=0)
    @patch("src.validation.data_quality.check_duplicate_order_items", return_value=0)
    def test_violation_produces_fail(
        self, *mock_checks
    ):
        results = data_quality.run_data_quality_checks()

        self.assertEqual(results["summary"]["passed"], 5)
        self.assertEqual(results["summary"]["failed"], 1)
        self.assertEqual(results["summary"]["overall_status"], "FAIL")
        self.assertEqual(
            results["Invalid product data"]["violation_count"], 3
        )

    @patch("src.validation.data_quality.check_invalid_product_data", side_effect=RuntimeError("Database unavailable"))
    @patch("src.validation.data_quality.check_missing_customer_data", return_value=0)
    @patch("src.validation.data_quality.check_overpayments", return_value=0)
    @patch("src.validation.data_quality.check_orphan_order_items", return_value=0)
    @patch("src.validation.data_quality.check_orphan_orders", return_value=0)
    @patch("src.validation.data_quality.check_duplicate_order_items", return_value=0)
    def test_exception_produces_error(
        self, *mock_checks
    ):
        results = data_quality.run_data_quality_checks()

        self.assertEqual(results["summary"]["passed"], 5)
        self.assertEqual(results["summary"]["errors"], 1)
        self.assertEqual(results["summary"]["overall_status"], "FAIL")
        self.assertEqual(
            results["Invalid product data"]["status"], "ERROR"
        )


if __name__ == "__main__":
    unittest.main()
