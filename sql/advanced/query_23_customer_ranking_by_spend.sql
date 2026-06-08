-- Query 23: Top Customers Ranked within their State by Total Spend
-- Demonstrates: Window function (DENSE_RANK OVER PARTITION BY)
WITH customer_revenue AS (
    SELECT 
        o.customer_id,
        c.state,
        c.city,
        SUM(o.revenue) AS total_revenue,
        SUM(o.profit) AS total_profit
    FROM orders o
    INNER JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY o.customer_id, c.state, c.city
),
ranked_customers AS (
    SELECT 
        customer_id,
        state,
        city,
        total_revenue,
        total_profit,
        DENSE_RANK() OVER (PARTITION BY state ORDER BY total_revenue DESC) AS state_spend_rank
    FROM customer_revenue
)
SELECT 
    state,
    state_spend_rank,
    customer_id,
    city,
    total_revenue,
    total_profit
FROM ranked_customers
WHERE state_spend_rank <= 5
ORDER BY state ASC, state_spend_rank ASC;
