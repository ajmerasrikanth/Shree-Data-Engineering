
import unittest
from unittest.mock import Mock, patch

import psycopg

from src.orchestration.retry import execute_with_retry


class TestExecuteWithRetry(unittest.TestCase):

    @patch("src.orchestration.retry.time.sleep")
    def test_success_on_first_attempt(self, mock_sleep):
        job = Mock(return_value="SUCCESS")

        result = execute_with_retry(
            "test_job",
            job
        )

        self.assertEqual(result, "SUCCESS")
        self.assertEqual(job.call_count, 1)
        mock_sleep.assert_not_called()

    @patch("src.orchestration.retry.time.sleep")
    def test_retry_then_success(self, mock_sleep):
        job = Mock(
            side_effect=[
                psycopg.OperationalError("Temporary failure"),
                psycopg.OperationalError("Temporary failure"),
                "SUCCESS"
            ]
        )

        result = execute_with_retry(
            "test_job",
            job
        )

        self.assertEqual(result, "SUCCESS")
        self.assertEqual(job.call_count, 3)

        self.assertEqual(
            [call.args[0] for call in mock_sleep.call_args_list],
            [2, 4]
        )

    @patch("src.orchestration.retry.time.sleep")
    def test_failure_after_max_attempts(self, mock_sleep):
        job = Mock(
            side_effect=psycopg.OperationalError(
                "Database unavailable"
            )
        )

        with self.assertRaises(psycopg.OperationalError):
            execute_with_retry(
                "test_job",
                job
            )

        self.assertEqual(job.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch("src.orchestration.retry.time.sleep")
    def test_non_retryable_exception(self, mock_sleep):
        job = Mock(
            side_effect=ValueError("Invalid input")
        )

        with self.assertRaises(ValueError):
            execute_with_retry(
                "test_job",
                job
            )

        self.assertEqual(job.call_count, 1)
        mock_sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
