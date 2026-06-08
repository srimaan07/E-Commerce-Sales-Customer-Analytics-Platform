-- Query 30: Average Days Between Purchases for Repeat Customers
-- Demonstrates: LEAD/LAG window functions, date differences, multi-level aggregation
-- Target Dialect: PostgreSQL
WITH order_dates AS (
    SELECT DISTINCT 
        customer_id,
        order_date
    FROM orders
),
next_purchase AS (
    SELECT 
        customer_id,
        order_date,
        LEAD(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS next_order_date
    FROM order_dates
),
purchase_gaps AS (
    SELECT 
        customer_id,
        (next_order_date - order_date) AS days_between
    FROM next_purchase
    WHERE next_order_date IS NOT NULL
)
SELECT 
    c.segment,
    COUNT(pg.customer_id) AS gap_measurements_count,
    ROUND(AVG(pg.days_between), 1) AS avg_days_between_purchases,
    MIN(pg.days_between) AS min_days_between,
    MAX(pg.days_between) AS max_days_between
FROM purchase_gaps pg
INNER JOIN customers c ON pg.customer_id = c.customer_id
GROUP BY c.segment
ORDER BY avg_days_between_purchases ASC;
