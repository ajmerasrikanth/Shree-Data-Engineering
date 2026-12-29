-- Create analytics views. Requires raw/staging/warehouse dependencies to exist.

CREATE VIEW analytics.vw_category_performance AS
 SELECT p.category,
    count(DISTINCT f.order_id) AS total_orders,
    sum(f.quantity) AS total_units_sold,
    sum(f.line_total_amount) AS total_sales_value,
    round(((100.0 * sum(f.line_total_amount)) / NULLIF(sum(sum(f.line_total_amount)) OVER (), (0)::numeric)), 2) AS revenue_percentage
   FROM (warehouse.fact_order_items f
     JOIN warehouse.dim_products p ON ((f.product_key = p.product_key)))
  GROUP BY p.category;




CREATE VIEW analytics.vw_customer_rfm AS
 WITH customer_rfm AS (
         SELECT c.customer_id,
            c.customer_name,
            c.city,
            max(d.full_date) AS last_order_date,
            (1 + ('2026-12-25'::date - max(d.full_date))) AS recency_days,
            count(DISTINCT f.order_id) AS frequency,
            sum(f.order_total_amount) AS monetary_value
           FROM ((warehouse.fact_orders f
             JOIN warehouse.dim_customers c ON ((f.customer_key = c.customer_key)))
             JOIN warehouse.dim_date d ON ((f.order_date_key = d.date_key)))
          GROUP BY c.customer_id, c.customer_name, c.city
        ), rfm_scores AS (
         SELECT customer_rfm.customer_id,
            customer_rfm.customer_name,
            customer_rfm.city,
            customer_rfm.last_order_date,
            customer_rfm.recency_days,
            customer_rfm.frequency,
            customer_rfm.monetary_value,
            ntile(5) OVER (ORDER BY customer_rfm.recency_days DESC) AS r_score,
            ntile(5) OVER (ORDER BY customer_rfm.frequency) AS f_score,
            ntile(5) OVER (ORDER BY customer_rfm.monetary_value) AS m_score
           FROM customer_rfm
        ), segmented_customers AS (
         SELECT rfm_scores.customer_id,
            rfm_scores.customer_name,
            rfm_scores.city,
            rfm_scores.last_order_date,
            rfm_scores.recency_days,
            rfm_scores.frequency,
            rfm_scores.monetary_value,
            rfm_scores.r_score,
            rfm_scores.f_score,
            rfm_scores.m_score,
            concat(rfm_scores.r_score, rfm_scores.f_score, rfm_scores.m_score) AS rfm_score,
                CASE
                    WHEN ((rfm_scores.r_score >= 4) AND (rfm_scores.f_score >= 4) AND (rfm_scores.m_score >= 4)) THEN 'Champions'::text
                    WHEN ((rfm_scores.r_score >= 3) AND (rfm_scores.f_score >= 4)) THEN 'Loyal Customers'::text
                    WHEN ((rfm_scores.r_score >= 4) AND (rfm_scores.f_score <= 2)) THEN 'Recent Customers'::text
                    WHEN ((rfm_scores.r_score <= 2) AND (rfm_scores.f_score >= 3)) THEN 'At Risk'::text
                    WHEN ((rfm_scores.r_score <= 2) AND (rfm_scores.f_score <= 2)) THEN 'Lost Customers'::text
                    ELSE 'Others'::text
                END AS customer_segment
           FROM rfm_scores
        )
 SELECT customer_id,
    customer_name,
    city,
    last_order_date,
    recency_days,
    frequency,
    monetary_value,
    r_score,
    f_score,
    m_score,
    rfm_score,
    customer_segment
   FROM segmented_customers;




CREATE VIEW analytics.vw_customer_value AS
 SELECT c.customer_id,
    c.customer_name,
    c.city,
    count(DISTINCT f.order_id) AS total_orders,
    sum(f.total_quantity) AS total_units_purchased,
    sum(f.order_total_amount) AS lifetime_order_value,
    round((sum(f.order_total_amount) / (NULLIF(count(DISTINCT f.order_id), 0))::numeric), 2) AS average_order_value
   FROM (warehouse.fact_orders f
     JOIN warehouse.dim_customers c ON ((f.customer_key = c.customer_key)))
  GROUP BY c.customer_id, c.customer_name, c.city;




CREATE VIEW analytics.vw_monthly_sales AS
 SELECT d.year,
    d.month,
    d.month_name,
    count(DISTINCT f.order_id) AS total_orders,
    sum(f.order_total_amount) AS total_order_value,
    round((sum(f.order_total_amount) / (NULLIF(count(DISTINCT f.order_id), 0))::numeric), 2) AS average_order_value
   FROM (warehouse.fact_orders f
     JOIN warehouse.dim_date d ON ((f.order_date_key = d.date_key)))
  GROUP BY d.year, d.month, d.month_name;




CREATE VIEW analytics.vw_payment_performance AS
 SELECT payment_status,
    count(*) AS total_payment_attempts,
    count(DISTINCT order_id) AS unique_orders,
    sum(amount) AS total_payment_amount,
    round(((100.0 * (count(*))::numeric) / sum(count(*)) OVER ()), 2) AS attempt_percentage
   FROM warehouse.fact_payments
  GROUP BY payment_status;




CREATE VIEW analytics.vw_product_performance AS
 SELECT p.product_id,
    p.sku,
    p.product_name,
    p.category,
    count(DISTINCT f.order_id) AS total_orders,
    sum(f.quantity) AS total_units_sold,
    sum(f.line_total_amount) AS total_sales_value,
    round((sum(f.line_total_amount) / (NULLIF(sum(f.quantity), 0))::numeric), 2) AS average_selling_price
   FROM (warehouse.fact_order_items f
     JOIN warehouse.dim_products p ON ((f.product_key = p.product_key)))
  GROUP BY p.product_id, p.sku, p.product_name, p.category;



