-- Query 18: Customer Purchase Frequency Distribution
-- Demonstrates: Subqueries, CASE WHEN categorisation, count aggregation
WITH customer_orders AS (
    SELECT 
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM orders
    GROUP BY customer_id
)
SELECT 
    CASE 
        WHEN order_count = 1 THEN '1: One-Time Buyer'
        WHEN order_count BETWEEN 2 AND 5 THEN '2: Repeat Buyer (2-5 orders)'
        WHEN order_count BETWEEN 6 AND 10 THEN '3: Regular Customer (6-10 orders)'
        ELSE '4: Loyal Power User (10+ orders)'
    END AS purchase_frequency_tier,
    COUNT(customer_id) AS customer_count,
    ROUND((COUNT(customer_id) * 100.0) / (SELECT COUNT(*) FROM customer_orders), 2) AS pct_of_customers
FROM customer_orders
GROUP BY purchase_frequency_tier
ORDER BY purchase_frequency_tier ASC;
