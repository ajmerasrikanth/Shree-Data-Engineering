-- Add primary keys, unique constraints, foreign keys, and indexes.
-- Run after all table creation scripts.

ALTER TABLE ONLY raw.customers
    ADD CONSTRAINT customers_email_key UNIQUE (email);

ALTER TABLE ONLY raw.customers
    ADD CONSTRAINT customers_pkey PRIMARY KEY (customer_id);

ALTER TABLE ONLY raw.customers
    ADD CONSTRAINT customers_source_customer_id_key UNIQUE (source_customer_id);

ALTER TABLE ONLY raw.dead_letter_queue
    ADD CONSTRAINT dead_letter_queue_pkey PRIMARY KEY (dlq_id);

ALTER TABLE ONLY raw.order_items
    ADD CONSTRAINT order_items_pkey PRIMARY KEY (order_item_id);

ALTER TABLE ONLY raw.orders
    ADD CONSTRAINT orders_pkey PRIMARY KEY (order_id);

ALTER TABLE ONLY raw.payments
    ADD CONSTRAINT payments_gateway_transaction_id_key UNIQUE (gateway_transaction_id);

ALTER TABLE ONLY raw.payments
    ADD CONSTRAINT payments_pkey PRIMARY KEY (payment_id);

ALTER TABLE ONLY raw.products
    ADD CONSTRAINT products_pkey PRIMARY KEY (product_id);

ALTER TABLE ONLY raw.products
    ADD CONSTRAINT products_sku_key UNIQUE (sku);

ALTER TABLE ONLY raw.payments
    ADD CONSTRAINT uq_order_payment_attempt UNIQUE (order_id, payment_attempt_number);

ALTER TABLE ONLY staging.customers
    ADD CONSTRAINT customers_pkey PRIMARY KEY (customer_id);

ALTER TABLE ONLY staging.customers
    ADD CONSTRAINT customers_source_customer_id_key UNIQUE (source_customer_id);

ALTER TABLE ONLY staging.order_items
    ADD CONSTRAINT order_items_pkey PRIMARY KEY (order_item_id);

ALTER TABLE ONLY staging.orders
    ADD CONSTRAINT orders_pkey PRIMARY KEY (order_id);

ALTER TABLE ONLY staging.payments
    ADD CONSTRAINT payments_pkey PRIMARY KEY (payment_id);

ALTER TABLE ONLY staging.products
    ADD CONSTRAINT products_pkey PRIMARY KEY (product_id);

ALTER TABLE ONLY staging.products
    ADD CONSTRAINT products_sku_key UNIQUE (sku);

ALTER TABLE ONLY warehouse.dim_customers
    ADD CONSTRAINT dim_customers_pkey PRIMARY KEY (customer_key);

ALTER TABLE ONLY warehouse.dim_date
    ADD CONSTRAINT dim_date_full_date_key UNIQUE (full_date);

ALTER TABLE ONLY warehouse.dim_date
    ADD CONSTRAINT dim_date_pkey PRIMARY KEY (date_key);

ALTER TABLE ONLY warehouse.dim_products
    ADD CONSTRAINT dim_products_pkey PRIMARY KEY (product_key);

ALTER TABLE ONLY warehouse.fact_order_items
    ADD CONSTRAINT fact_order_items_order_item_id_key UNIQUE (order_item_id);

ALTER TABLE ONLY warehouse.fact_order_items
    ADD CONSTRAINT fact_order_items_pkey PRIMARY KEY (order_item_key);

ALTER TABLE ONLY warehouse.fact_orders
    ADD CONSTRAINT fact_orders_order_id_key UNIQUE (order_id);

ALTER TABLE ONLY warehouse.fact_orders
    ADD CONSTRAINT fact_orders_pkey PRIMARY KEY (order_key);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT fact_payments_gateway_transaction_id_key UNIQUE (gateway_transaction_id);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT fact_payments_payment_id_key UNIQUE (payment_id);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT fact_payments_pkey PRIMARY KEY (payment_key);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT uq_fact_payments_order_attempt UNIQUE (order_id, payment_attempt_number);

CREATE UNIQUE INDEX uq_raw_order_items_order_product ON raw.order_items USING btree (order_id, product_id);

CREATE UNIQUE INDEX uq_dim_customers_current ON warehouse.dim_customers USING btree (customer_id) WHERE (is_current = true);

CREATE UNIQUE INDEX uq_dim_products_current ON warehouse.dim_products USING btree (product_id) WHERE (is_current = true);

ALTER TABLE ONLY raw.order_items
    ADD CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES raw.orders(order_id);

ALTER TABLE ONLY raw.order_items
    ADD CONSTRAINT fk_order_items_product FOREIGN KEY (product_id) REFERENCES raw.products(product_id);

ALTER TABLE ONLY raw.orders
    ADD CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES raw.customers(customer_id);

ALTER TABLE ONLY raw.payments
    ADD CONSTRAINT fk_payments_order FOREIGN KEY (order_id) REFERENCES raw.orders(order_id);

ALTER TABLE ONLY warehouse.fact_order_items
    ADD CONSTRAINT fk_fact_order_items_date FOREIGN KEY (order_date_key) REFERENCES warehouse.dim_date(date_key);

ALTER TABLE ONLY warehouse.fact_order_items
    ADD CONSTRAINT fk_fact_order_items_order FOREIGN KEY (order_id) REFERENCES warehouse.fact_orders(order_id);

ALTER TABLE ONLY warehouse.fact_order_items
    ADD CONSTRAINT fk_fact_order_items_product FOREIGN KEY (product_key) REFERENCES warehouse.dim_products(product_key);

ALTER TABLE ONLY warehouse.fact_orders
    ADD CONSTRAINT fk_fact_orders_customer FOREIGN KEY (customer_key) REFERENCES warehouse.dim_customers(customer_key);

ALTER TABLE ONLY warehouse.fact_orders
    ADD CONSTRAINT fk_fact_orders_date FOREIGN KEY (order_date_key) REFERENCES warehouse.dim_date(date_key);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT fk_fact_payments_order FOREIGN KEY (order_id) REFERENCES warehouse.fact_orders(order_id);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT fk_fact_payments_order_date FOREIGN KEY (order_date_key) REFERENCES warehouse.dim_date(date_key);

ALTER TABLE ONLY warehouse.fact_payments
    ADD CONSTRAINT fk_fact_payments_payment_date FOREIGN KEY (payment_date_key) REFERENCES warehouse.dim_date(date_key);
