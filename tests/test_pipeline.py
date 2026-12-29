
import unittest
from unittest.mock import patch

from src.orchestration import pipeline


class TestShreePipeline(unittest.TestCase):

    @patch("src.orchestration.pipeline.execute_with_retry")
    def test_all_jobs_execute_successfully(self, mock_retry):

        mock_retry.side_effect = (
            lambda job_name, job_function: {
                "job": job_name,
                "status": "SUCCESS"
            }
        )

        report = pipeline.run_pipeline()

        self.assertEqual(report["status"], "SUCCESS")
        self.assertEqual(report["total_jobs"], 16)
        self.assertEqual(report["successful_jobs"], 16)
        self.assertEqual(report["failed_jobs"], 0)
        self.assertEqual(len(report["jobs"]), 16)
        self.assertEqual(mock_retry.call_count, 16)

    @patch("src.orchestration.pipeline.execute_with_retry")
    def test_pipeline_stops_when_a_job_fails(self, mock_retry):

        def execute_job(job_name, job_function):

            if job_name == "Load products":
                raise RuntimeError("Simulated product loading failure")

            return {"status": "SUCCESS"}

        mock_retry.side_effect = execute_job

        report = pipeline.run_pipeline()

        self.assertEqual(report["status"], "FAILED")
        self.assertEqual(report["successful_jobs"], 1)
        self.assertEqual(report["failed_jobs"], 1)
        self.assertEqual(len(report["jobs"]), 2)

        self.assertEqual(
            report["jobs"][-1]["job"],
            "Load products"
        )

    @patch("src.orchestration.pipeline.execute_with_retry")
    def test_pipeline_execution_order(self, mock_retry):

        executed_jobs = []

        def execute_job(job_name, job_function):
            executed_jobs.append(job_name)
            return {"status": "SUCCESS"}

        mock_retry.side_effect = execute_job

        pipeline.run_pipeline()

        expected_jobs = [
            job_name for job_name, _ in pipeline.PIPELINE_JOBS
        ]

        self.assertEqual(executed_jobs, expected_jobs)


if __name__ == "__main__":
    unittest.main()
