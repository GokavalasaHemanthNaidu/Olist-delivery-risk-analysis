-- 02_core_queries.sql
-- 5 analytical queries

-- 1. orders_fact VIEW - one row per delivered order, joined across items/payments/reviews
DROP VIEW IF EXISTS orders_fact;
CREATE VIEW orders_fact AS
SELECT 
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    c.customer_state,
    o.order_purchase_timestamp,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    -- calculate delay (positive means late, negative means early)
    CAST(julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) AS INTEGER) AS delay_days,
    CASE WHEN julianday(o.order_delivered_customer_date) > julianday(o.order_estimated_delivery_date) THEN 1 ELSE 0 END AS is_late,
    -- total order value from items + freight
    COALESCE(SUM(i.price + i.freight_value), 0) AS order_value,
    -- average review score
    COALESCE(AVG(r.review_score), 0) AS review_score,
    -- primary seller for the order (using max to arbitrarily pick one if multiple exist)
    MAX(i.seller_id) AS seller_id
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
LEFT JOIN order_items i ON o.order_id = i.order_id
LEFT JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY o.order_id;

-- 2. Seller delay ranking - late-delivery % and revenue, per seller, min 10 orders
SELECT 
    seller_id,
    COUNT(order_id) AS total_orders,
    SUM(order_value) AS total_revenue,
    SUM(is_late) AS late_orders,
    ROUND(CAST(SUM(is_late) AS REAL) / COUNT(order_id) * 100, 2) AS late_pct,
    AVG(delay_days) AS avg_delay_days,
    AVG(review_score) AS avg_review_score
FROM orders_fact
GROUP BY seller_id
HAVING COUNT(order_id) >= 10
ORDER BY late_pct DESC;

-- 3. Repeat-purchase gap (window functions: ROW_NUMBER, LAG)
WITH customer_orders AS (
    SELECT 
        customer_unique_id,
        order_id,
        order_purchase_timestamp,
        ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp) AS order_sequence,
        LAG(order_purchase_timestamp) OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp) AS prev_order_timestamp
    FROM orders_fact
)
SELECT 
    customer_unique_id,
    order_sequence,
    CAST(julianday(order_purchase_timestamp) - julianday(prev_order_timestamp) AS INTEGER) AS days_since_last_order
FROM customer_orders
WHERE prev_order_timestamp IS NOT NULL;

-- 4. RFM segmentation (window function: NTILE(5))
WITH customer_rfm AS (
    SELECT 
        customer_unique_id,
        CAST(julianday((SELECT MAX(order_purchase_timestamp) FROM orders_fact)) - julianday(MAX(order_purchase_timestamp)) AS INTEGER) AS recency,
        COUNT(order_id) AS frequency,
        SUM(order_value) AS monetary
    FROM orders_fact
    GROUP BY customer_unique_id
)
SELECT 
    customer_unique_id,
    recency,
    frequency,
    monetary,
    NTILE(5) OVER (ORDER BY recency DESC) AS r_score,
    NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
FROM customer_rfm;

-- 5. Pareto analysis (window functions: cumulative SUM() OVER)
WITH seller_complaints AS (
    SELECT 
        seller_id,
        COUNT(order_id) AS low_review_orders
    FROM orders_fact
    WHERE review_score <= 2
    GROUP BY seller_id
),
total_complaints AS (
    SELECT SUM(low_review_orders) AS total FROM seller_complaints
)
SELECT 
    seller_id,
    low_review_orders,
    SUM(low_review_orders) OVER (ORDER BY low_review_orders DESC) AS cumulative_complaints,
    ROUND(CAST(SUM(low_review_orders) OVER (ORDER BY low_review_orders DESC) AS REAL) / (SELECT total FROM total_complaints) * 100, 2) AS cumulative_pct
FROM seller_complaints
ORDER BY low_review_orders DESC;
