-- Query 12: Top 5 Best-Selling Products per Category
-- Demonstrates: CTEs, Window Functions (DENSE_RANK)
WITH ranked_products AS (
    SELECT 
        p.category,
        p.product_id,
        p.product_name,
        SUM(o.revenue) AS total_revenue,
        SUM(o.quantity) AS total_quantity,
        DENSE_RANK() OVER(PARTITION BY p.category ORDER BY SUM(o.revenue) DESC) AS sales_rank
    FROM orders o
    INNER JOIN products p ON o.product_id = p.product_id
    GROUP BY p.category, p.product_id, p.product_name
)
SELECT 
    category,
    product_id,
    product_name,
    total_revenue,
    total_quantity,
    sales_rank
FROM ranked_products
WHERE sales_rank <= 5
ORDER BY category ASC, sales_rank ASC;
