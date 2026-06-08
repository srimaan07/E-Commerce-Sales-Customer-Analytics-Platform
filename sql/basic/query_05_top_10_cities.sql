-- Query 05: Top 10 Cities by Total Sales
-- Demonstrates: GROUP BY, ORDER BY, LIMIT
SELECT 
    c.city,
    c.state,
    SUM(o.revenue) AS total_revenue,
    SUM(o.profit) AS total_profit
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.city, c.state
ORDER BY total_revenue DESC
LIMIT 10;
