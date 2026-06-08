-- Query 08: Average Order Value (AOV)
-- Demonstrates: Subquery / CTE aggregates for order level analysis
WITH order_totals AS (
    SELECT 
        order_id,
        SUM(revenue) AS order_revenue
    FROM orders
    GROUP BY order_id
)
SELECT 
    AVG(order_revenue) AS average_order_value,
    MIN(order_revenue) AS min_order_value,
    MAX(order_revenue) AS max_order_value
FROM order_totals;
