# Shree — End-to-End Data Engineering Pipeline

Shree is a local, end-to-end data engineering project that simulates an e-commerce data platform. It generates source data, ingests it into PostgreSQL, stages and validates the data, builds dimensional warehouse tables, and exposes business metrics through Tableau.

> **Data note:** The source datasets are synthetic and are used to simulate an e-commerce business. They are not real customer or transaction records.

## Architecture

```text
Synthetic CSV source data
        |
        v
   PostgreSQL RAW
        |
        v
 PostgreSQL STAGING
        |
        v
 Data quality validation
        |
        v
 PostgreSQL WAREHOUSE
   |       |        |
   v       v        v
Dimensions  Fact tables
        |
        v
 Business analytics
        |
        v
 Tableau dashboard
```

The pipeline is orchestrated as a sequence of ingestion, staging, validation, and warehouse-loading jobs. Retry handling and structured logging support execution and troubleshooting. Invalid order records are routed to a dead-letter queue (DLQ).

## Data layers

| Layer | Purpose |
|---|---|
| Raw | Stores ingested source records in PostgreSQL |
| Staging | Holds prepared records for downstream validation and transformation |
| Warehouse | Provides dimensional and fact tables for analytics |

### Warehouse model

**Dimensions**
- `dim_customers` — customer attributes with Slowly Changing Dimension Type 2 history
- `dim_products` — product attributes with Slowly Changing Dimension Type 2 history
- `dim_date` — calendar attributes, initialized automatically by the pipeline

**Facts**
- `fact_orders` — order-level measures and customer/date keys
- `fact_order_items` — product-level quantities and line revenue
- `fact_payments` — payment attempts, status, amount, and date keys

## Data volume: original populated database

The following counts describe the original populated local database and its baseline.

| Table | Raw rows | Staging rows |
|---|---:|---:|
| Customers | 50,100 | 50,100 |
| Products | 5,000 | 5,000 |
| Orders | 50,000 | 50,000 |
| Order items | 150,661 | 150,661 |
| Payments | 62,500 | 62,500 |
| **Total** | **318,261** | **318,261** |

Original warehouse baseline:

| Warehouse table | Rows |
|---|---:|
| `dim_customers` | 50,100 |
| `dim_products` | 5,000 |
| `dim_date` | 1,461 |
| `fact_orders` | 50,000 |
| `fact_order_items` | 150,661 |
| `fact_payments` | 62,500 |

## Fresh-database rebuild verification

A clean PostgreSQL database named `shree_setup_test` was created for isolated validation. The SQL setup scripts were executed against this empty database in dependency order, recreating the schemas, tables, constraints, indexes, and six analytics views.

The complete pipeline was then executed against that database using:

```bash
python -m src.orchestration.pipeline --execute --database shree_setup_test
```

**Fresh rebuild result: 17 of 17 jobs succeeded.** The run completed in approximately 9.1 seconds, with zero failed jobs.

### Fresh rebuild row counts

| Table | Rows |
|---|---:|
| `raw.customers` | 50,100 |
| `raw.products` | 5,000 |
| `raw.orders` | 49,906 |
| `raw.order_items` | 150,381 |
| `raw.payments` | 62,383 |
| `staging.customers` | 50,100 |
| `staging.products` | 5,000 |
| `staging.orders` | 49,906 |
| `staging.order_items` | 150,381 |
| `staging.payments` | 62,383 |
| `warehouse.dim_customers` | 50,100 |
| `warehouse.dim_products` | 5,000 |
| `warehouse.dim_date` | 1,461 |
| `warehouse.fact_orders` | 49,906 |
| `warehouse.fact_order_items` | 150,381 |
| `warehouse.fact_payments` | 62,383 |

Raw and staging row counts matched for all five entities. The pipeline's six data-quality checks all passed: duplicate order items, orphan orders, orphan order items, overpayments, missing customer data, and invalid product data.

The fresh rebuild intentionally excluded records that could not satisfy parent references: 94 orders were rejected by order ingestion, 280 order items were excluded for missing references, and 117 payments were excluded because their orders were missing. Foreign-key constraints remained enabled.

The date dimension was populated automatically by the pipeline with 1,461 dates covering 2024-01-01 through 2027-12-31. The three fact tables were populated during the same 17-job pipeline run.

## Original database reconciliation

The original populated database was also checked with read-only SQL queries. These checks establish consistency of that baseline dataset.

- Seven fact-to-dimension/business relationship checks returned zero orphan records:
  - Orders to customers
  - Orders to order dates
  - Order items to products
  - Order items to order dates
  - Payments to orders
  - Payments to payment dates
  - Payments to order dates
- Order revenue matched order-item revenue: **₹2,263,518,417.34**.
- Order quantities matched item quantities: **451,732 units**.
- Order-level payment reconciliation:
  - 50,000 total orders
  - 42,500 fully paid
  - 7,500 unpaid
  - 0 underpaid
  - 0 overpaid

Payment figures represent payment attempts. Failed and pending attempts are not treated as collected revenue; multiple attempts can exist for one order.

### Automated tests and CI

The automated test suite contains **21 tests**, covering retry behavior, data-quality checks, ingestion integration, and pipeline orchestration. The latest reported GitHub Actions run completed successfully with all 21 tests passing.

## Tableau dashboard

[View the Shree Business Performance Dashboard on Tableau Public](https://public.tableau.com/views/Book1_17982994738680/ShreeBusinessPerformanceDashboard?:language=en-US&publish=yes&:display_count=n)

The dashboard includes KPI summaries, monthly sales trends, order and average-order-value comparisons, top products, category revenue, and a year filter.

The packaged Tableau workbook is available in this repository as `Shree_Business_performance.twbx`.

## Technology

- Python
- PostgreSQL
- SQL
- pandas / CSV-based data workflows
- Git and GitHub Actions
- Tableau

## Repository notes

Generated source datasets, local environment files, virtual environments, logs, and analytics exports are excluded from version control. Configure your own local PostgreSQL connection through environment variables before running the project. Never commit database credentials or other secrets.

## Current project status

The ingestion loaders, staging transformations, data-quality checks, warehouse loads, date-dimension initialization, pipeline orchestration, retry handling, automated tests, SQL setup scripts, and Tableau dashboard are implemented. A fresh-database rebuild was verified against the isolated `shree_setup_test` database. The original populated database baseline is documented separately from the fresh-rebuild counts.
