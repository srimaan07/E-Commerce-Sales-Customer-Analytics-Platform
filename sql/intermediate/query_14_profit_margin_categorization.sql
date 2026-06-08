-- Query 14: Product Profitability Categorization
-- Demonstrates: CASE WHEN, aggregate functions, filtering
SELECT 
    p.category,
    p.sub_category,
    COUNT(DISTINCT o.product_id) AS total_products,
    SUM(o.revenue) AS total_revenue,
    SUM(o.profit) AS total_profit,
    CASE 
        WHEN (SUM(o.profit) / SUM(o.revenue)) > 0.30 THEN 'High Profit Margin (>30%)'
        WHEN (SUM(o.profit) / SUM(o.revenue)) BETWEEN 0.10 AND 0.30 THEN 'Healthy Profit Margin (10-30%)'
        WHEN (SUM(o.profit) / SUM(o.revenue)) BETWEEN 0.00 AND 0.10 THEN 'Low Profit Margin (0-10%)'
        ELSE 'Unprofitable (Negative Margin)'
    END AS profitability_tier
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.category, p.sub_category
ORDER BY total_profit DESC;
