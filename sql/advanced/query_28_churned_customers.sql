-- Query 28: Churned Customers Identification (No purchases in the last 180 days of dataset)
-- Demonstrates: Subqueries, date arithmetic, flag indicators
-- Target Dialect: PostgreSQL
WITH max_dataset_date AS (
    SELECT MAX(order_date) AS max_date FROM orders
),
customer_last_purchase AS (
    SELECT 
        customer_id,
        MAX(order_date) AS last_purchase_date
    FROM orders
    GROUP BY customer_id
)
SELECT 
    c.customer_id,
    c.city,
    c.state,
    c.segment,
    clp.last_purchase_date,
    (mdd.max_date - clp.last_purchase_date) AS days_since_last_purchase
FROM customer_last_purchase clp
INNER JOIN customers c ON clp.customer_id = c.customer_id
CROSS JOIN max_dataset_date mdd
WHERE (mdd.max_date - clp.last_purchase_date) > 180
ORDER BY days_since_last_purchase DESC;
