-- Query 27: Customer Lifetime Value (CLV) Analysis
-- Demonstrates: Complex metrics, frequency, recency, monetary value, CLV approximation
-- Target Dialect: PostgreSQL
WITH customer_stats AS (
    SELECT 
        customer_id,
        MIN(order_date) AS first_purchase_date,
        MAX(order_date) AS last_purchase_date,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(revenue) AS total_revenue,
        SUM(profit) AS total_profit
    FROM orders
    GROUP BY customer_id
),
clv_metrics AS (
    SELECT 
        customer_id,
        total_orders,
        total_revenue,
        total_profit,
        -- Lifespan in months (using GREATEST to handle 1-day spans as 1 month baseline)
        GREATEST(
            (last_purchase_date - first_purchase_date) / 30.0, 
            1.0
        ) AS customer_lifespan_months,
        -- Avg Order Value
        total_revenue / total_orders AS avg_order_value
    FROM customer_stats
)
SELECT 
    c.customer_id,
    c.city,
    c.state,
    c.segment,
    cm.total_orders,
    cm.total_revenue,
    ROUND(cm.avg_order_value, 2) AS avg_order_value,
    ROUND(cm.customer_lifespan_months, 1) AS lifespan_months,
    -- CLV = AOV * Total Orders / Lifespan * Lifespan = Total Revenue (historic)
    -- Projected CLV = AOV * (Total Orders / Lifespan) * 12 (to project 1-year value)
    ROUND((cm.avg_order_value * (cm.total_orders / cm.customer_lifespan_months)) * 12.0, 2) AS projected_12m_clv,
    ROUND(cm.total_profit, 2) AS total_historical_profit
FROM clv_metrics cm
INNER JOIN customers c ON cm.customer_id = c.customer_id
ORDER BY projected_12m_clv DESC
LIMIT 50;
