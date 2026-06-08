-- Query 02: Total Orders and Unique Customers
-- Demonstrates: COUNT and COUNT DISTINCT
SELECT 
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    CAST(COUNT(DISTINCT order_id) AS FLOAT) / COUNT(DISTINCT customer_id) AS average_orders_per_customer
FROM orders;
