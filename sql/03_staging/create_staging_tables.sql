-- Create staging tables and identity columns.
-- Source: schema-only export from Shree PostgreSQL database.

CREATE TABLE staging.customers (
    customer_id integer NOT NULL,
    source_customer_id character varying(50) NOT NULL,
    customer_name character varying(100) NOT NULL,
    date_of_birth date,
    city character varying(100) NOT NULL,
    email character varying(150),
    source_created_at timestamp without time zone,
    staged_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);




CREATE TABLE staging.order_items (
    order_item_id bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    product_id uuid NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    source_created_at timestamp without time zone,
    staged_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);




CREATE TABLE staging.orders (
    order_id character varying(20) NOT NULL,
    customer_id integer NOT NULL,
    order_status character varying(30) NOT NULL,
    order_date timestamp without time zone NOT NULL,
    source_created_at timestamp without time zone,
    staged_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);




CREATE TABLE staging.payments (
    payment_id bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    payment_attempt_number integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    payment_method character varying(30) NOT NULL,
    payment_status character varying(20) NOT NULL,
    gateway_transaction_id character varying(100),
    payment_date timestamp without time zone NOT NULL,
    source_created_at timestamp without time zone,
    staged_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);




CREATE TABLE staging.products (
    product_id uuid NOT NULL,
    sku character varying(30) NOT NULL,
    product_name character varying(150) NOT NULL,
    category character varying(100) NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    stock_quantity integer NOT NULL,
    source_created_at timestamp without time zone,
    staged_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);



