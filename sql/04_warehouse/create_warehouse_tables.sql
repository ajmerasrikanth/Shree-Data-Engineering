-- Create warehouse tables and identity columns.
-- Source: schema-only export from Shree PostgreSQL database.

CREATE TABLE warehouse.dim_products (
    product_key bigint NOT NULL,
    product_id uuid NOT NULL,
    sku character varying(30) NOT NULL,
    product_name character varying(150) NOT NULL,
    category character varying(100) NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    effective_from timestamp without time zone NOT NULL,
    effective_to timestamp without time zone NOT NULL,
    is_current boolean DEFAULT true NOT NULL,
    CONSTRAINT chk_product_effective_dates CHECK ((effective_to > effective_from))
);




CREATE TABLE warehouse.fact_order_items (
    order_item_key bigint NOT NULL,
    order_item_id bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    product_key bigint NOT NULL,
    order_date_key integer NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    line_total_amount numeric(14,2) NOT NULL,
    CONSTRAINT chk_fact_order_items_price CHECK ((unit_price >= (0)::numeric)),
    CONSTRAINT chk_fact_order_items_quantity CHECK ((quantity > 0)),
    CONSTRAINT chk_fact_order_items_total CHECK ((line_total_amount >= (0)::numeric))
);




CREATE TABLE warehouse.dim_customers (
    customer_key bigint NOT NULL,
    customer_id integer NOT NULL,
    source_customer_id character varying(50) NOT NULL,
    customer_name character varying(100) NOT NULL,
    date_of_birth date,
    city character varying(100) NOT NULL,
    email character varying(150),
    effective_from timestamp without time zone NOT NULL,
    effective_to timestamp without time zone NOT NULL,
    is_current boolean DEFAULT true NOT NULL,
    CONSTRAINT chk_customer_effective_dates CHECK ((effective_to > effective_from))
);




CREATE TABLE warehouse.dim_date (
    date_key integer NOT NULL,
    full_date date NOT NULL,
    day integer NOT NULL,
    month integer NOT NULL,
    month_name character varying(20) NOT NULL,
    quarter integer NOT NULL,
    year integer NOT NULL,
    day_of_week integer NOT NULL,
    day_name character varying(20) NOT NULL,
    is_weekend boolean NOT NULL
);




CREATE TABLE warehouse.fact_orders (
    order_key bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    customer_key bigint NOT NULL,
    order_date_key integer NOT NULL,
    order_status character varying(30) NOT NULL,
    order_total_amount numeric(14,2) NOT NULL,
    total_quantity integer NOT NULL,
    line_count integer NOT NULL,
    CONSTRAINT chk_fact_orders_amount CHECK ((order_total_amount >= (0)::numeric)),
    CONSTRAINT chk_fact_orders_line_count CHECK ((line_count >= 0)),
    CONSTRAINT chk_fact_orders_quantity CHECK ((total_quantity >= 0))
);




CREATE TABLE warehouse.fact_payments (
    payment_key bigint NOT NULL,
    payment_id bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    order_date_key integer NOT NULL,
    payment_date_key integer NOT NULL,
    payment_attempt_number integer NOT NULL,
    amount numeric(12,2) NOT NULL,
    payment_method character varying(50) NOT NULL,
    payment_status character varying(30) NOT NULL,
    gateway_transaction_id character varying(100) NOT NULL,
    CONSTRAINT chk_fact_payments_amount CHECK ((amount >= (0)::numeric)),
    CONSTRAINT chk_fact_payments_attempt CHECK ((payment_attempt_number > 0)),
    CONSTRAINT chk_fact_payments_status CHECK (((payment_status)::text = ANY ((ARRAY['Pending'::character varying, 'Successful'::character varying, 'Failed'::character varying])::text[])))
);




ALTER TABLE warehouse.dim_customers ALTER COLUMN customer_key ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME warehouse.dim_customers_customer_key_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE warehouse.dim_products ALTER COLUMN product_key ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME warehouse.dim_products_product_key_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE warehouse.fact_order_items ALTER COLUMN order_item_key ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME warehouse.fact_order_items_order_item_key_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE warehouse.fact_orders ALTER COLUMN order_key ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME warehouse.fact_orders_order_key_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE warehouse.fact_payments ALTER COLUMN payment_key ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME warehouse.fact_payments_payment_key_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);
