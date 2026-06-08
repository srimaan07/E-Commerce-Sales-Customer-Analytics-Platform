-- Query 22: 7-Day Moving Average of Sales
-- Demonstrates: Window function (AVG OVER with preceding/following rows)
WITH daily_sales AS (
    SELECT 
        order_date,
        SUM(revenue) AS total_sales
    FROM orders
    GROUP BY order_date
)
SELECT 
    order_date,
    total_sales AS daily_sales,
    AVG(total_sales) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS moving_avg_7day
FROM daily_sales
ORDER BY order_date;
