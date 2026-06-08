-- Query 20: Worst Performing Products (Net Loss-Making)
-- Demonstrates: Filtering on aggregates, inner joins
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    SUM(o.revenue) AS total_revenue,
    SUM(o.profit) AS total_profit,
    (SUM(o.profit) / SUM(o.revenue)) * 100 AS net_loss_margin_pct
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
HAVING SUM(o.profit) < 0
ORDER BY total_profit ASC
LIMIT 15;
