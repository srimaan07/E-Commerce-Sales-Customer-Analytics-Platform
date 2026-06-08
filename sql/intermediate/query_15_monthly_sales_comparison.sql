-- Query 15: Monthly Sales and YoY Trend Comparison
-- Demonstrates: Extraction of year/month, aggregate comparisons
SELECT 
    month,
    SUM(CASE WHEN year = 2022 THEN revenue ELSE 0 END) AS sales_2022,
    SUM(CASE WHEN year = 2023 THEN revenue ELSE 0 END) AS sales_2023,
    SUM(CASE WHEN year = 2024 THEN revenue ELSE 0 END) AS sales_2024,
    SUM(CASE WHEN year = 2025 THEN revenue ELSE 0 END) AS sales_2025
FROM orders
GROUP BY month
ORDER BY 
    CASE month
        WHEN 'January' THEN 1
        WHEN 'February' THEN 2
        WHEN 'March' THEN 3
        WHEN 'April' THEN 4
        WHEN 'May' THEN 5
        WHEN 'June' THEN 6
        WHEN 'July' THEN 7
        WHEN 'August' THEN 8
        WHEN 'September' THEN 9
        WHEN 'October' THEN 10
        WHEN 'November' THEN 11
        WHEN 'December' THEN 12
    END;
