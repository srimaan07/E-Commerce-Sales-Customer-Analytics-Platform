-- Query 16: Orders Utilising Split Payments
-- Demonstrates: HAVING count > 1, joins, and average split percentages
WITH split_orders AS (
    SELECT 
        order_id,
        COUNT(payment_type) AS payment_methods_count,
        SUM(payment_value) AS total_paid
    FROM payments
    GROUP BY order_id
    HAVING COUNT(payment_type) > 1
)
SELECT 
    so.order_id,
    so.payment_methods_count,
    so.total_paid,
    o.customer_id,
    o.order_date
FROM split_orders so
INNER JOIN orders o ON so.order_id = o.order_id
ORDER BY so.total_paid DESC
LIMIT 15;
