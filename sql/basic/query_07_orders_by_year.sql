-- Query 07: Total Orders and Revenue by Year
-- Demonstrates: Extraction of year-based metrics
SELECT 
    year,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit,
    (SUM(profit) / SUM(revenue)) * 100 AS net_profit_margin_pct
FROM orders
GROUP BY year
ORDER BY year ASC;
