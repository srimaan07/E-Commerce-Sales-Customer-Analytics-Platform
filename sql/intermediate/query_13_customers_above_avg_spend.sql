-- Query 13: Customers with Spend Above Average Customer Spend
-- Demonstrates: Subqueries in WHERE clause, CTEs, aggregation comparisons
WITH customer_spend AS (
    SELECT 
        customer_id,
        SUM(revenue) AS total_spend
    FROM orders
    GROUP BY customer_id
)
SELECT 
    c.customer_id,
    c.city,
    c.state,
    c.segment,
    cs.total_spend
FROM customer_spend cs
INNER JOIN customers c ON cs.customer_id = c.customer_id
WHERE cs.total_spend > (SELECT AVG(total_spend) FROM customer_spend)
ORDER BY cs.total_spend DESC;
