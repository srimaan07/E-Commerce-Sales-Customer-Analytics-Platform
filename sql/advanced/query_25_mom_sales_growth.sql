-- Query 25: Month-over-Month (MoM) Growth Rate
-- Demonstrates: LAG window function, year-month ordering
WITH monthly_sales AS (
    SELECT 
        year,
        month,
        SUM(revenue) AS current_month_revenue,
        -- Need a date representation for ordering months correctly
        MIN(order_date) AS min_date
    FROM orders
    GROUP BY year, month
),
mom_prep AS (
    SELECT 
        year,
        month,
        current_month_revenue,
        LAG(current_month_revenue, 1) OVER (ORDER BY min_date) AS prior_month_revenue
    FROM monthly_sales
)
SELECT 
    year,
    month,
    current_month_revenue,
    prior_month_revenue,
    (current_month_revenue - prior_month_revenue) AS revenue_delta,
    ROUND(
        ((current_month_revenue - prior_month_revenue) / prior_month_revenue) * 100.0, 
        2
    ) AS mom_growth_pct
FROM mom_prep
ORDER BY year, 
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
