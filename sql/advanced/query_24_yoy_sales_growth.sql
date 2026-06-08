-- Query 24: Year-over-Year (YoY) Sales Growth by Quarter
-- Demonstrates: LAG window function, multi-column partitioning, rate calculations
WITH quarterly_sales AS (
    SELECT 
        year,
        quarter,
        SUM(revenue) AS current_quarter_revenue
    FROM orders
    GROUP BY year, quarter
),
yoy_prep AS (
    SELECT 
        year,
        quarter,
        current_quarter_revenue,
        LAG(current_quarter_revenue, 4) OVER (ORDER BY year, quarter) AS prior_year_quarter_revenue
    FROM quarterly_sales
)
SELECT 
    year,
    quarter,
    current_quarter_revenue,
    prior_year_quarter_revenue,
    (current_quarter_revenue - prior_year_quarter_revenue) AS revenue_delta,
    ROUND(
        ((current_quarter_revenue - prior_year_quarter_revenue) / prior_year_quarter_revenue) * 100.0, 
        2
    ) AS yoy_growth_pct
FROM yoy_prep
ORDER BY year, quarter;
