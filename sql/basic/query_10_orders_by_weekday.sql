-- Query 10: Orders and Sales by Day of Week
-- Demonstrates: Date formatting and day extraction in PostgreSQL (TO_CHAR, EXTRACT)
SELECT 
    TO_CHAR(order_date, 'FMDay') AS day_of_week,
    EXTRACT(DOW FROM order_date) AS day_num,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(revenue) AS total_revenue
FROM orders
GROUP BY day_of_week, day_num
ORDER BY day_num ASC;
