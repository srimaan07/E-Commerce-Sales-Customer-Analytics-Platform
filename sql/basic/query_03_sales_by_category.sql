-- Query 03: Total Sales and Profit by Category
-- Demonstrates: INNER JOIN, GROUP BY, and ORDER BY
SELECT 
    p.category,
    SUM(o.revenue) AS total_revenue,
    SUM(o.profit) AS total_profit,
    (SUM(o.profit) / SUM(o.revenue)) * 100 AS profit_margin_pct
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;
