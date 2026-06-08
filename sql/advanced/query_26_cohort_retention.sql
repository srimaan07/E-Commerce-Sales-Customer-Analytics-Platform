-- Query 26: Customer Cohort Retention Analysis
-- Demonstrates: Complex multi-CTE pipeline, tracking first purchase month and retention across subsequent periods
-- Target Dialect: PostgreSQL (uses DATE_TRUNC and EXTRACT)
WITH customer_first_purchase AS (
    -- Get the first purchase date/month for each customer
    SELECT 
        customer_id,
        MIN(order_date) AS cohort_date,
        -- Format first purchase month as a starting period (first day of that month)
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    GROUP BY customer_id
),
purchase_activity AS (
    -- Join orders with customer cohort definition to get month indexes
    SELECT 
        o.customer_id,
        o.order_id,
        o.order_date,
        fp.cohort_month,
        DATE_TRUNC('month', o.order_date) AS order_month,
        -- Calculate the difference in months between cohort start and purchase month
        (EXTRACT(YEAR FROM o.order_date) * 12 + EXTRACT(MONTH FROM o.order_date)) - 
        (EXTRACT(YEAR FROM fp.cohort_month) * 12 + EXTRACT(MONTH FROM fp.cohort_month)) AS period_month_index
    FROM orders o
    INNER JOIN customer_first_purchase fp ON o.customer_id = fp.customer_id
),
cohort_sizes AS (
    -- Count total unique customers in each cohort
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM customer_first_purchase
    GROUP BY cohort_month
),
retention_counts AS (
    -- Count unique customers active in each period index
    SELECT 
        cohort_month,
        period_month_index,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM purchase_activity
    GROUP BY cohort_month, period_month_index
)
SELECT 
    c.cohort_month,
    c.cohort_size,
    r.period_month_index,
    r.active_customers,
    ROUND((r.active_customers * 100.0) / c.cohort_size, 2) AS retention_rate_pct
FROM cohort_sizes c
LEFT JOIN retention_counts r ON c.cohort_month = r.cohort_month
ORDER BY c.cohort_month, r.period_month_index;
