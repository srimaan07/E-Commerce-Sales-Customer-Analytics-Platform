-- Query 11: Average Discount by Sub-Category with Sales Threshold
-- Demonstrates: HAVING clause, aggregations on joined tables
SELECT 
    p.sub_category,
    AVG(o.discount) * 100 AS avg_discount_pct,
    SUM(o.revenue) AS total_revenue
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.sub_category
HAVING SUM(o.revenue) > 50000
ORDER BY avg_discount_pct DESC;
