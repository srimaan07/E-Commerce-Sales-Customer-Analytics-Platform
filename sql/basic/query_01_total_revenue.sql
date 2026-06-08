-- Query 01: Total Revenue, Total Profit, and Average Discount
-- Demonstrates: Basic aggregations (SUM, AVG)
SELECT 
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit,
    AVG(discount) * 100 AS average_discount_pct
FROM orders;
