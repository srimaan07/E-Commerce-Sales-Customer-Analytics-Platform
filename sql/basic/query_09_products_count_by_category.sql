-- Query 09: Products Count by Category & Sub-Category
-- Demonstrates: Multi-level GROUP BY, count metric
SELECT 
    category,
    sub_category,
    COUNT(DISTINCT product_id) AS product_count
FROM products
GROUP BY category, sub_category
ORDER BY category ASC, product_count DESC;
