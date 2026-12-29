
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_test_connection():
    expected_db = os.getenv("TEST_DB_NAME", "shree_test")

    # Safety guard: never allow this helper to connect to the main database.
    if not expected_db.endswith("_test"):
        raise RuntimeError(
            "Safety check failed: test database name must end with '_test'."
        )

    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=expected_db,
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    if connection.info.dbname != expected_db:
        connection.close()
        raise RuntimeError("Connected to an unexpected database.")

    return connection
