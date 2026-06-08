-- Query 21: Running Total of Sales over Time per Category
-- Demonstrates: Window function (SUM OVER with ORDER BY)
SELECT 
    order_date,
    category,
    daily_sales,
    SUM(daily_sales) OVER (PARTITION BY category ORDER BY order_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total_sales
FROM (
    SELECT 
        o.order_date,
        p.category,
        SUM(o.revenue) AS daily_sales
    FROM orders o
    INNER JOIN products p ON o.product_id = p.product_id
    GROUP BY o.order_date, p.category
) t
ORDER BY category, order_date;
