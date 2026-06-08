-- Query 04: Sales by Customer Segment
-- Demonstrates: INNER JOIN, multi-column aggregation, and formatting
SELECT 
    c.segment,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.quantity) AS total_quantity,
    SUM(o.revenue) AS total_revenue,
    AVG(o.discount) * 100 AS avg_discount_pct
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.segment
ORDER BY total_revenue DESC;
