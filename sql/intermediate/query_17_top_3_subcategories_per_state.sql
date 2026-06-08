-- Query 17: Top 3 Product Subcategories by Sales in Each State
-- Demonstrates: CTEs, Window Functions (ROW_NUMBER / DENSE_RANK)
WITH state_subcat_sales AS (
    SELECT 
        c.state,
        p.sub_category,
        SUM(o.revenue) AS total_revenue,
        ROW_NUMBER() OVER(PARTITION BY c.state ORDER BY SUM(o.revenue) DESC) AS rank
    FROM orders o
    INNER JOIN customers c ON o.customer_id = c.customer_id
    INNER JOIN products p ON o.product_id = p.product_id
    GROUP BY c.state, p.sub_category
)
SELECT 
    state,
    sub_category,
    total_revenue
FROM state_subcat_sales
WHERE rank <= 3
ORDER BY state ASC, rank ASC;
