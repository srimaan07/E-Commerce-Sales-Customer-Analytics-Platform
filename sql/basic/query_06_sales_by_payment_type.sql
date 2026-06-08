-- Query 06: Sales by Payment Type
-- Demonstrates: LEFT JOIN, GROUP BY, aggregates on associated values
SELECT 
    p.payment_type,
    COUNT(DISTINCT p.order_id) AS total_transactions,
    SUM(p.payment_value) AS total_payment_value,
    AVG(p.payment_value) AS avg_transaction_value
FROM payments p
GROUP BY p.payment_type
ORDER BY total_payment_value DESC;
