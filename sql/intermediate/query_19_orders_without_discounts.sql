-- Query 19: Discount vs No-Discount Impact Analysis
-- Demonstrates: Conditional aggregates, profit margin comparisons
SELECT 
    CASE 
        WHEN discount = 0 THEN 'No Discount'
        ELSE 'Discounted'
    END AS discount_status,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_items_sold,
    SUM(revenue) AS total_sales,
    SUM(profit) AS total_profit,
    (SUM(profit) / SUM(revenue)) * 100 AS profit_margin_pct
FROM orders
GROUP BY discount_status;
