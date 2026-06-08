-- Query 29: Repeat Purchase Rate by Customer Segment
-- Demonstrates: Conditional expressions, ratios, aggregations
WITH customer_order_counts AS (
    SELECT 
        c.segment,
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM orders o
    INNER JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY c.segment, o.customer_id
)
SELECT 
    segment,
    COUNT(customer_id) AS total_customers,
    SUM(CASE WHEN total_orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        (SUM(CASE WHEN total_orders > 1 THEN 1 ELSE 0 END) * 100.0) / COUNT(customer_id), 
        2
    ) AS repeat_purchase_rate_pct
FROM customer_order_counts
GROUP BY segment
ORDER BY repeat_purchase_rate_pct DESC;
