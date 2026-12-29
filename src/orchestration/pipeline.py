
import argparse
import time

from datetime import datetime, timezone

from src.monitoring.logging_config import get_logger

from src.ingestion.load_customers import load_customers
from src.ingestion.load_products import load_products
from src.ingestion.load_orders import load_orders
from src.ingestion.load_order_items import load_order_items
from src.ingestion.load_payments import load_payments

from src.transformations.stage_customers import stage_customers
from src.transformations.stage_products import stage_products
from src.transformations.stage_orders import stage_orders
from src.transformations.stage_order_items import stage_order_items
from src.transformations.stage_payments import stage_payments

from src.validation.data_quality import run_data_quality_checks

from src.transformations.load_dim_customers import load_dim_customers
from src.transformations.load_dim_products import load_dim_products

from src.transformations.load_fact_orders import load_fact_orders
from src.transformations.load_fact_order_items import load_fact_order_items
from src.transformations.load_fact_payments import load_fact_payments
from src.orchestration.retry import execute_with_retry

logger = get_logger()


def validate_data_quality():

    results = run_data_quality_checks()

    summary = results["summary"]

    if summary["overall_status"] != "PASS":
        raise RuntimeError(
            f"Data quality validation failed: {summary}"
        )

    return summary


PIPELINE_JOBS = [
    ("Load customers", load_customers),
    ("Load products", load_products),
    ("Load orders", load_orders),
    ("Load order items", load_order_items),
    ("Load payments", load_payments),

    ("Stage customers", stage_customers),
    ("Stage products", stage_products),
    ("Stage orders", stage_orders),
    ("Stage order items", stage_order_items),
    ("Stage payments", stage_payments),

    ("Data quality validation", validate_data_quality),

    ("Load customer dimension", load_dim_customers),
    ("Load product dimension", load_dim_products),

    ("Load fact orders", load_fact_orders),
    ("Load fact order items", load_fact_order_items),
    ("Load fact payments", load_fact_payments)
]


def run_pipeline():

    pipeline_start = time.perf_counter()
    pipeline_started_at = datetime.now(timezone.utc)

    execution_report = []

    logger.info("========== SHREE PIPELINE STARTED ==========")
    logger.info("Pipeline start time: %s", pipeline_started_at.isoformat())
    logger.info("Total scheduled jobs: %s", len(PIPELINE_JOBS))

    for job_number, (job_name, job_function) in enumerate(
        PIPELINE_JOBS, start=1
    ):

        job_start = time.perf_counter()

        logger.info(
            "Starting job %s/%s: %s",
            job_number,
            len(PIPELINE_JOBS),
            job_name
        )

        try:
            result = execute_with_retry(
                job_name=job_name,
                job_function=job_function
            )

            duration = round(
                time.perf_counter() - job_start, 3
            )

            job_result = {
                "job": job_name,
                "status": "SUCCESS",
                "duration_seconds": duration,
                "result": result
            }

            execution_report.append(job_result)

            logger.info(
                "Completed job: %s | Duration: %s seconds | Result: %s",
                job_name,
                duration,
                result
            )

        except Exception as error:

            duration = round(
                time.perf_counter() - job_start, 3
            )

            job_result = {
                "job": job_name,
                "status": "FAILED",
                "duration_seconds": duration,
                "error": str(error)
            }

            execution_report.append(job_result)

            logger.exception(
                "Pipeline stopped at job: %s",
                job_name
            )

            break

    total_duration = round(
        time.perf_counter() - pipeline_start, 3
    )

    pipeline_finished_at = datetime.now(timezone.utc)

    successful_jobs = sum(
        job["status"] == "SUCCESS"
        for job in execution_report
    )

    failed_jobs = sum(
        job["status"] == "FAILED"
        for job in execution_report
    )

    pipeline_status = (
        "FAILED" if failed_jobs else
        "SUCCESS" if successful_jobs == len(PIPELINE_JOBS)
        else "INCOMPLETE"
    )

    final_report = {
        "pipeline": "SHREE",
        "status": pipeline_status,
        "started_at": pipeline_started_at.isoformat(),
        "finished_at": pipeline_finished_at.isoformat(),
        "duration_seconds": total_duration,
        "total_jobs": len(PIPELINE_JOBS),
        "successful_jobs": successful_jobs,
        "failed_jobs": failed_jobs,
        "jobs": execution_report
    }

    logger.info("========== SHREE PIPELINE SUMMARY ==========")
    logger.info("Pipeline status: %s", pipeline_status)
    logger.info("Successful jobs: %s", successful_jobs)
    logger.info("Failed jobs: %s", failed_jobs)
    logger.info("Total duration: %s seconds", total_duration)

    return final_report


def main():

    parser = argparse.ArgumentParser(
        description="Shree Data Engineering Pipeline"
    )

    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute the pipeline against the database"
    )

    args = parser.parse_args()

    if not args.execute:

        print("\n========== SHREE PIPELINE EXECUTION PLAN ==========\n")

        for index, (job_name, _) in enumerate(PIPELINE_JOBS, start=1):
            print(f"{index:02d}. {job_name}")

        print("\nDry run only. No database jobs were executed.")
        print("Use --execute to run the actual pipeline.")

        return

    run_pipeline()


if __name__ == "__main__":
    main()

