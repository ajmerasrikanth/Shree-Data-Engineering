
import csv
from datetime import datetime
from pathlib import Path

from psycopg.types.json import Jsonb

from src.database.db_connection import get_connection
from src.monitoring.logging_config import get_logger


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "orders.csv"

REQUIRED_COLUMNS = {
    "order_id",
    "customer_id",
    "order_status",
    "order_date",
}

VALID_ORDER_STATUSES = {
    "Pending",
    "Confirmed",
    "Shipped",
    "Delivered",
    "Cancelled",
}

logger = get_logger()


def load_orders():

    if not CSV_FILE.exists():
        raise FileNotFoundError(f"Orders CSV not found: {CSV_FILE}")

    valid_records = []
    rejected_records = []

    # Step 1: Read and validate CSV records.

    try:
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("Orders CSV is empty or has no header.")

            if not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
                missing = REQUIRED_COLUMNS - set(reader.fieldnames)
                raise ValueError(f"Missing CSV columns: {sorted(missing)}")

            for row_number, row in enumerate(reader, start=2):

                record = dict(row)
                errors = []

                order_id = (row.get("order_id") or "").strip()
                customer_id_raw = (row.get("customer_id") or "").strip()
                order_status = (row.get("order_status") or "").strip()
                order_date_raw = (row.get("order_date") or "").strip()

                customer_id = None
                order_date = None

                if not order_id:
                    errors.append("Missing order_id")

                if not customer_id_raw:
                    errors.append("Missing customer_id")
                else:
                    try:
                        customer_id = int(customer_id_raw)
                    except ValueError:
                        errors.append("Invalid customer_id: must be an integer")

                if not order_status:
                    errors.append("Missing order_status")
                elif order_status not in VALID_ORDER_STATUSES:
                    errors.append(f"Invalid order_status: {order_status}")

                if not order_date_raw:
                    errors.append("Missing order_date")
                else:
                    try:
                        order_date = datetime.fromisoformat(order_date_raw)

                        if order_date.tzinfo is not None:
                            errors.append(
                                "order_date must not contain timezone information"
                            )

                    except ValueError:
                        errors.append(
                            f"Invalid order_date: {order_date_raw}"
                        )

                if errors:
                    rejected_records.append({
                        "row_number": row_number,
                        "record": record,
                        "reason": "; ".join(errors),
                    })
                else:
                    valid_records.append({
                        "row_number": row_number,
                        "order_id": order_id,
                        "customer_id": customer_id,
                        "order_status": order_status,
                        "order_date": order_date,
                        "record": record,
                    })

    except csv.Error:
        logger.exception("CSV parsing failed for %s", CSV_FILE.name)
        raise

    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            # Step 2: Validate customer foreign keys in one query.

            customer_ids = list({
                record["customer_id"]
                for record in valid_records
            })

            if customer_ids:

                cursor.execute(
                    """
                    SELECT customer_id
                    FROM raw.customers
                    WHERE customer_id = ANY(%s);
                    """,
                    (customer_ids,),
                )

                existing_customer_ids = {
                    row[0] for row in cursor.fetchall()
                }

            else:
                existing_customer_ids = set()

            # Step 3: Move unknown customers to DLQ.

            accepted_records = []

            for record in valid_records:

                if record["customer_id"] not in existing_customer_ids:

                    rejected_records.append({
                        "row_number": record["row_number"],
                        "record": record["record"],
                        "reason": (
                            f"Customer does not exist: "
                            f"{record['customer_id']}"
                        ),
                    })

                else:
                    accepted_records.append(record)

            # Step 4: Create temporary typed staging table.

            cursor.execute(
                """
                CREATE TEMP TABLE order_staging AS
                SELECT
                    order_id,
                    customer_id,
                    order_status,
                    order_date
                FROM raw.orders
                WITH NO DATA;
                """
            )

            # Step 5: Load valid records into temporary staging.

            with cursor.copy(
                """
                COPY order_staging (
                    order_id,
                    customer_id,
                    order_status,
                    order_date
                )
                FROM STDIN;
                """
            ) as copy:

                for record in accepted_records:

                    copy.write_row((
                        record["order_id"],
                        record["customer_id"],
                        record["order_status"],
                        record["order_date"],
                    ))

            # Step 6: Insert valid records into raw.orders.

            cursor.execute(
                """
                INSERT INTO raw.orders (
                    order_id,
                    customer_id,
                    order_status,
                    order_date
                )
                SELECT
                    order_id,
                    customer_id,
                    order_status,
                    order_date
                FROM order_staging
                ON CONFLICT DO NOTHING;
                """
            )

            inserted_count = cursor.rowcount

            # Step 7: Send rejected records to DLQ.

            if rejected_records:

                dlq_values = [
                    (
                        "orders",
                        CSV_FILE.name,
                        record["row_number"],
                        Jsonb(record["record"]),
                        record["reason"],
                    )
                    for record in rejected_records
                ]

                cursor.executemany(
                    """
                    INSERT INTO raw.dead_letter_queue (
                        source_table,
                        source_file,
                        source_row_number,
                        record_data,
                        error_reason
                    )
                    VALUES (%s, %s, %s, %s, %s);
                    """,
                    dlq_values,
                )

        connection.commit()

        result = {
            "status": "SUCCESS",
            "inserted": inserted_count,
            "rejected": len(rejected_records),
            "duplicates_ignored": (
                len(accepted_records) - inserted_count
            ),
        }

        logger.info(
            "Orders ingestion completed | Inserted: %s | Rejected: %s | Duplicates ignored: %s",
            result["inserted"],
            result["rejected"],
            result["duplicates_ignored"],
        )

        return result

    except Exception:

        connection.rollback()
        logger.exception("Orders ingestion failed")
        raise

    finally:
        connection.close()


if __name__ == "__main__":

    result = load_orders()

    print("\nOrder ingestion result:")
    print(result)

