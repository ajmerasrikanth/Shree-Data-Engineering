-- Create raw tables and identity columns.
-- Source: schema-only export from Shree PostgreSQL database.

CREATE TABLE raw.customers (
    customer_id integer NOT NULL,
    customer_name character varying(100) NOT NULL,
    date_of_birth date,
    city character varying(100) NOT NULL,
    email character varying(150),
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    source_customer_id character varying(50) NOT NULL
);




CREATE TABLE raw.dead_letter_queue (
    dlq_id bigint NOT NULL,
    source_table character varying(100) NOT NULL,
    source_file character varying(255),
    source_row_number integer,
    record_data jsonb NOT NULL,
    error_reason text NOT NULL,
    failed_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    status character varying(20) DEFAULT 'PENDING'::character varying NOT NULL,
    retry_count integer DEFAULT 0 NOT NULL,
    CONSTRAINT chk_dlq_retry_count CHECK ((retry_count >= 0)),
    CONSTRAINT chk_dlq_status CHECK (((status)::text = ANY ((ARRAY['PENDING'::character varying, 'RESOLVED'::character varying, 'IGNORED'::character varying])::text[])))
);




CREATE TABLE raw.order_items (
    order_item_id bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    product_id uuid NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT order_items_quantity_check CHECK ((quantity > 0)),
    CONSTRAINT order_items_unit_price_check CHECK ((unit_price > (0)::numeric))
);




CREATE TABLE raw.orders (
    order_id character varying(20) NOT NULL,
    customer_id integer NOT NULL,
    order_status character varying(30) NOT NULL,
    order_date timestamp without time zone NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_order_status CHECK (((order_status)::text = ANY ((ARRAY['Pending'::character varying, 'Confirmed'::character varying, 'Shipped'::character varying, 'Delivered'::character varying, 'Cancelled'::character varying])::text[])))
);




CREATE TABLE raw.payments (
    payment_id bigint NOT NULL,
    order_id character varying(20) NOT NULL,
    payment_attempt_number integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    payment_method character varying(30) NOT NULL,
    payment_status character varying(20) NOT NULL,
    gateway_transaction_id character varying(100),
    payment_date timestamp without time zone NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT payments_amount_check CHECK ((amount > (0)::numeric)),
    CONSTRAINT payments_payment_attempt_number_check CHECK ((payment_attempt_number > 0)),
    CONSTRAINT payments_payment_status_check CHECK (((payment_status)::text = ANY ((ARRAY['Pending'::character varying, 'Successful'::character varying, 'Failed'::character varying])::text[])))
);




CREATE TABLE raw.products (
    product_id uuid NOT NULL,
    sku character varying(30) NOT NULL,
    product_name character varying(150) NOT NULL,
    category character varying(100) NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    stock_quantity integer NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT products_stock_quantity_check CHECK ((stock_quantity >= 0)),
    CONSTRAINT products_unit_price_check CHECK ((unit_price > (0)::numeric))
);




ALTER TABLE raw.customers ALTER COLUMN customer_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME raw.customers_customer_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE raw.dead_letter_queue ALTER COLUMN dlq_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME raw.dead_letter_queue_dlq_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE raw.order_items ALTER COLUMN order_item_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME raw.order_items_order_item_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE raw.payments ALTER COLUMN payment_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME raw.payments_payment_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);
