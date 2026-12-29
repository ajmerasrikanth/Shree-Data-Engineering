# Shree SQL schema scripts

These scripts were organized from a schema-only PostgreSQL export of the existing Shree database (PostgreSQL 17.12). They contain DDL, not table data.

## Execution order

Run from a fresh, empty Shree database, using a PostgreSQL role with permission to create schemas and objects:

1. `01_schemas/create_schemas.sql`
2. `02_raw/create_raw_tables.sql`
3. `03_staging/create_staging_tables.sql`
4. `04_warehouse/create_warehouse_tables.sql`
5. `06_indexes_constraints/constraints_and_indexes.sql`
6. `05_analytics/create_analytics_views.sql`

The scripts were successfully executed against a fresh, empty shree_setup_test database using PostgreSQL 17.12. Schema, table, constraint, index, and analytics-view creation were verified. Data loading and full pipeline execution against this fresh database have not yet been validated. Do not run them against the populated `shree` database: they create existing objects and are not migration scripts.

## Deliberate exclusions / cautions

- `raw.orders_backup` and `raw.payments_backup` are excluded as backup artifacts, not core pipeline tables.
- Source database ownership statements and role grants are excluded because role names and permissions are environment-specific.
- No source data is included.
- Create required PostgreSQL login roles and configure privileges separately for the target environment.
- The analytics views may depend on the expected underlying warehouse schema and should be validated after setup.

Keep the original `shree_schema.sql` export outside this curated folder as an archival reference.
