
import time

import psycopg
from psycopg import errors

from src.monitoring.logging_config import get_logger


logger = get_logger()


# Database errors considered potentially temporary
RETRYABLE_EXCEPTIONS = (
    psycopg.OperationalError,
    errors.SerializationFailure,
    errors.DeadlockDetected,
)


# Retry configuration
MAX_ATTEMPTS = 3
INITIAL_DELAY = 2


def execute_with_retry(
    job_name,
    job_function,
    max_attempts=MAX_ATTEMPTS,
    initial_delay=INITIAL_DELAY
):

    for attempt in range(1, max_attempts + 1):

        try:
            return job_function()

        except RETRYABLE_EXCEPTIONS:

            if attempt == max_attempts:

                logger.exception(
                    "Job failed after %s attempts: %s",
                    max_attempts,
                    job_name
                )

                raise

            delay = initial_delay * (2 ** (attempt - 1))

            logger.warning(
                "Job failed: %s | Attempt %s/%s | "
                "Retrying in %s seconds",
                job_name,
                attempt,
                max_attempts,
                delay,
                exc_info=True
            )

            time.sleep(delay)
