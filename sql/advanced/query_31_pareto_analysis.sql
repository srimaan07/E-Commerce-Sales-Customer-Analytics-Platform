-- Query 31: Pareto (80/20 Rule) Analysis of Customers
-- Demonstrates: Window function percentage running totals, sorting, and classifications
-- Target Dialect: PostgreSQL
WITH customer_revenues AS (
    SELECT 
        customer_id,
        SUM(revenue) AS total_customer_revenue
    FROM orders
    GROUP BY customer_id
),
revenue_percentages AS (
    SELECT 
        customer_id,
        total_customer_revenue,
        SUM(total_customer_revenue) OVER (ORDER BY total_customer_revenue DESC) AS cumulative_revenue,
        SUM(total_customer_revenue) OVER () AS total_platform_revenue
    FROM customer_revenues
),
pareto_mapping AS (
    SELECT 
        customer_id,
        total_customer_revenue,
        cumulative_revenue,
        total_platform_revenue,
        (cumulative_revenue / total_platform_revenue) * 100.0 AS cumulative_percentage
    FROM revenue_percentages
)
SELECT 
    CASE 
        WHEN cumulative_percentage <= 80.0 THEN 'Core 80% Contributor (Top Spenders)'
        ELSE 'Long Tail 20% Contributor'
    END AS customer_class,
    COUNT(customer_id) AS customer_count,
    ROUND((COUNT(customer_id) * 100.0) / (SELECT COUNT(*) FROM customer_revenues), 2) AS pct_of_customers,
    SUM(total_customer_revenue) AS aggregated_sales,
    ROUND((SUM(total_customer_revenue) * 100.0) / MAX(total_platform_revenue), 2) AS pct_of_sales
FROM pareto_mapping
GROUP BY customer_class;
