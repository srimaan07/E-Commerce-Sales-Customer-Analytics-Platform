# Technical Interview Preparation Guide: E-Commerce Sales & Customer Analytics

This guide contains **70 technical interview questions and answers** based directly on the E-Commerce Sales & Customer Analytics Platform. It is designed to prepare data analysts for L2/L3 roles by showcasing technical depth in SQL, Power BI, and Python.

---

## Part 1: Advanced SQL Interview Questions (30 Q&As)

### Basic & Intermediate SQL

#### Q1: What is the difference between `COUNT(*)` and `COUNT(column_name)`? How did you use them?
*Answer*: `COUNT(*)` counts all rows in the result set, including NULL values. `COUNT(column_name)` counts only non-NULL values in that specific column. In this project, we used `COUNT(DISTINCT customer_id)` to count unique customers, and `COUNT(order_id)` to count total transaction records (including split payments).

#### Q2: How do you handle division by zero in SQL?
*Answer*: Use `NULLIF(denominator, 0)`. If the denominator is 0, `NULLIF` returns `NULL`, and the division results in `NULL` instead of a database error. We can then use `COALESCE(..., 0)` to default the result to 0.
```sql
SELECT profit / COALESCE(NULLIF(revenue, 0), 1) * 100 AS profit_margin FROM orders;
```

#### Q3: What is the difference between `INNER JOIN` and `LEFT JOIN`? When would you use a `LEFT JOIN` in this project?
*Answer*: `INNER JOIN` returns rows when there is a match in both tables. `LEFT JOIN` returns all rows from the left table and matched rows from the right table, filling with `NULL` where there is no match. We used `LEFT JOIN` when joining `orders` with `payments` to ensure that even if an order did not have a matching payment record, the order still appeared in the sales aggregates.

#### Q4: Write a query to find the total revenue and profit margin for the 'Technology' category in 2024.
*Answer*:
```sql
SELECT 
    p.category,
    SUM(o.revenue) AS total_revenue,
    (SUM(o.profit) / SUM(o.revenue)) * 100 AS margin_pct
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
WHERE o.year = 2024 AND p.category = 'Technology'
GROUP BY p.category;
```

#### Q5: Explain the purpose of `GROUP BY` and `HAVING`. Can you use a column alias in the `HAVING` clause?
*Answer*: `GROUP BY` groups rows that have the same values into summary rows. `HAVING` filters groups based on aggregate conditions (e.g. `SUM(sales) > 10000`). Typically, standard SQL does not allow column aliases in the `HAVING` clause because `HAVING` is executed *before* `SELECT` in the SQL query execution order.

#### Q6: How do you extract the month and year from a date in PostgreSQL vs. SQLite?
*Answer*:
- In PostgreSQL: `EXTRACT(YEAR FROM order_date)` or `TO_CHAR(order_date, 'YYYY-MM')`.
- In SQLite: `strftime('%Y', order_date)` or `strftime('%m', order_date)`.

#### Q7: Write a query to find customers who placed more than 5 orders in 2025.
*Answer*:
```sql
SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
FROM orders
WHERE year = 2025
GROUP BY customer_id
HAVING COUNT(DISTINCT order_id) > 5;
```

#### Q8: Write a query to display the top 3 sub-categories by sales volume.
*Answer*:
```sql
SELECT p.sub_category, SUM(o.revenue) AS total_sales
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.sub_category
ORDER BY total_sales DESC
LIMIT 3;
```

#### Q9: What is a CTE, and why is it preferred over nested subqueries?
*Answer*: A CTE (Common Table Expression) is a temporary result set defined using the `WITH` clause. It is preferred because it improves query readability, is modular, and can be referenced multiple times in the same query. It also enables recursive queries.

#### Q10: Write a query using a CASE statement to categorize orders into 'Large' (>10 items), 'Medium' (3-10 items), and 'Small' (<3 items) based on quantity.
*Answer*:
```sql
SELECT 
    order_id,
    quantity,
    CASE 
        WHEN quantity > 10 THEN 'Large'
        WHEN quantity BETWEEN 3 AND 10 THEN 'Medium'
        ELSE 'Small'
    END AS order_size
FROM orders;
```

---

### Advanced SQL & Window Functions

#### Q11: Explain what a Window Function is and the role of the `OVER` clause.
*Answer*: A window function performs a calculation across a set of table rows that are related to the current row. Unlike regular aggregates, it does not collapse rows. The `OVER` clause defines the "window" or partition of rows to compute the calculation over (using `PARTITION BY` and `ORDER BY`).

#### Q12: What is the difference between `RANK()`, `DENSE_RANK()`, and `ROW_NUMBER()`?
*Answer*:
- `ROW_NUMBER()` assigns a unique, sequential integer starting at 1 to each row.
- `RANK()` assigns ranks, but if there are ties, it skips ranks (e.g. 1, 2, 2, 4).
- `DENSE_RANK()` assigns ranks, and if there are ties, it does *not* skip ranks (e.g. 1, 2, 2, 3).

#### Q13: Write a query to find the running total of sales for each day in 2025.
*Answer*:
```sql
SELECT 
    order_date,
    SUM(revenue) AS daily_sales,
    SUM(SUM(revenue)) OVER (ORDER BY order_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total
FROM orders
WHERE year = 2025
GROUP BY order_date
ORDER BY order_date;
```

#### Q14: Write a query to calculate a 7-day moving average of daily sales.
*Answer*:
```sql
WITH daily_sales AS (
    SELECT order_date, SUM(revenue) AS revenue
    FROM orders
    GROUP BY order_date
)
SELECT 
    order_date,
    revenue,
    AVG(revenue) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS moving_avg_7day
FROM daily_sales;
```

#### Q15: How would you write a query to rank products within their category by total profit?
*Answer*:
```sql
SELECT 
    p.category,
    p.product_id,
    p.product_name,
    SUM(o.profit) AS total_profit,
    DENSE_RANK() OVER (PARTITION BY p.category ORDER BY SUM(o.profit) DESC) AS profit_rank
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
GROUP BY p.category, p.product_id, p.product_name;
```

#### Q16: Explain the `LAG` and `LEAD` functions. How did you use them to calculate MoM sales growth?
*Answer*: `LAG` accesses data from a previous row in the same result set, while `LEAD` accesses data from a subsequent row. To calculate MoM growth:
```sql
WITH monthly_sales AS (
    SELECT year, month, SUM(revenue) AS sales, MIN(order_date) AS min_date
    FROM orders
    GROUP BY year, month
),
lag_prep AS (
    SELECT year, month, sales, LAG(sales, 1) OVER (ORDER BY min_date) AS prior_month_sales
    FROM monthly_sales
)
SELECT 
    year, month, sales, prior_month_sales,
    (sales - prior_month_sales) / prior_month_sales * 100 AS mom_growth_pct
FROM lag_prep;
```

#### Q17: Write a SQL query to identify customers who bought products in 2024 but did not buy anything in 2025 (Churn indicators).
*Answer*:
```sql
SELECT DISTINCT customer_id FROM orders WHERE year = 2024
EXCEPT
SELECT DISTINCT customer_id FROM orders WHERE year = 2025;
```

#### Q18: What is a recursive CTE, and how does it differ from a standard CTE?
*Answer*: A recursive CTE references itself in the query definitions. It is executed iteratively until it returns no more rows. It is commonly used for hierarchical structures (e.g. org charts) or generating date ranges.

#### Q19: Explain the difference between `UNION` and `UNION ALL`.
*Answer*: `UNION` combines the result sets of two queries and removes duplicate rows. `UNION ALL` combines them and retains all rows, including duplicates. `UNION ALL` is faster because it does not require a sorting/de-duplication step.

#### Q20: Write a query to find the second-highest order amount in the dataset.
*Answer*:
```sql
SELECT DISTINCT revenue 
FROM orders 
ORDER BY revenue DESC 
OFFSET 1 LIMIT 1;
```

#### Q21: What are Indexes, and how do they optimize queries? What indexes did you build for this project?
*Answer*: Indexes are lookup structures that allow the database to locate rows quickly without scanning the entire table. We created indexes on foreign keys (`customer_id`, `product_id`), date fields (`order_date`, `year`), and filtering dimensions (`state`, `category`) to optimize join latency and aggregation speeds.

#### Q22: What is database normalization? Explain 1NF, 2NF, and 3NF.
*Answer*: Normalization is the process of organizing data to reduce redundancy:
- **1NF**: Atomic values, no repeating groups.
- **2NF**: In 1NF, and all non-key columns depend fully on the primary key.
- **3NF**: In 2NF, and no transitive dependencies (non-key columns depend only on the primary key).
Our e-commerce tables (`customers`, `products`, `orders`, `payments`) are normalized to 3NF.

#### Q23: Write a query to perform Cohort Analysis: group customers by their first purchase month and track if they order in month 1 (index 1).
*Answer*:
```sql
WITH first_orders AS (
    SELECT customer_id, DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    GROUP BY customer_id
),
purchase_index AS (
    SELECT 
        o.customer_id,
        fo.cohort_month,
        DATE_TRUNC('month', o.order_date) AS order_month,
        (EXTRACT(YEAR FROM o.order_date)*12 + EXTRACT(MONTH FROM o.order_date)) - 
        (EXTRACT(YEAR FROM fo.cohort_month)*12 + EXTRACT(MONTH FROM fo.cohort_month)) AS period_index
    FROM orders o
    INNER JOIN first_orders fo ON o.customer_id = fo.customer_id
)
SELECT 
    cohort_month,
    COUNT(DISTINCT customer_id) AS total_cohort_size,
    COUNT(DISTINCT CASE WHEN period_index = 1 THEN customer_id END) AS month_1_retained,
    ROUND(COUNT(DISTINCT CASE WHEN period_index = 1 THEN customer_id END) * 100.0 / COUNT(DISTINCT customer_id), 2) AS retention_rate_pct
FROM purchase_index
GROUP BY cohort_month
ORDER BY cohort_month;
```

#### Q24: What is the difference between `DELETE`, `TRUNCATE`, and `DROP`?
*Answer*:
- `DELETE` is a DML command that deletes rows matching a WHERE clause. It can be rolled back.
- `TRUNCATE` is a DDL command that empties a table. It is fast because it does not scan rows.
- `DROP` deletes the entire table schema, indexes, and constraints.

#### Q25: Write a query to find the percentage of total sales contributed by each customer segment.
*Answer*:
```sql
SELECT 
    c.segment,
    SUM(o.revenue) AS segment_sales,
    SUM(o.revenue) / SUM(SUM(o.revenue)) OVER () * 100 AS sales_percentage
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.segment;
```

#### Q26: What is a transaction? Explain ACID properties.
*Answer*: A transaction is a unit of work. ACID properties guarantee consistency:
- **Atomicity**: All or nothing.
- **Consistency**: Transition from one valid state to another.
- **Isolation**: Concurrent transactions do not interfere.
- **Durability**: Committed data survives crashes.

#### Q27: How do you identify duplicate rows in a table without using unique keys?
*Answer*: Use `ROW_NUMBER() OVER (PARTITION BY [all columns] ORDER BY [any column]) AS rn`. Rows where `rn > 1` are duplicates.

#### Q28: Write a query to find the top customer in each state by total profit.
*Answer*:
```sql
WITH customer_profit AS (
    SELECT c.state, o.customer_id, SUM(o.profit) AS total_profit,
           ROW_NUMBER() OVER (PARTITION BY c.state ORDER BY SUM(o.profit) DESC) AS rn
    FROM orders o
    INNER JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY c.state, o.customer_id
)
SELECT state, customer_id, total_profit
FROM customer_profit
WHERE rn = 1;
```

#### Q29: What is the purpose of `EXPLAIN` or `EXPLAIN ANALYZE`?
*Answer*: It shows the execution plan of a query, detailing whether the database will use sequential table scans, index scans, or nested loop joins. `EXPLAIN ANALYZE` actually executes the query to show real vs. estimated runtimes, which helps isolate bottlenecks.

#### Q30: Write a query to find the cumulative percentage of sales by customer to perform Pareto analysis (sorting from highest spending customer downwards).
*Answer*:
```sql
WITH customer_sales AS (
    SELECT customer_id, SUM(revenue) AS sales
    FROM orders
    GROUP BY customer_id
),
cumulative_sales AS (
    SELECT 
        customer_id, sales,
        SUM(sales) OVER (ORDER BY sales DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
        SUM(sales) OVER () AS total_sales
    FROM customer_sales
)
SELECT customer_id, sales, (running_total / total_sales) * 100 AS cumulative_percentage
FROM cumulative_sales
ORDER BY sales DESC;
```

---

## Part 2: Power BI Interview Questions (20 Q&As)

### Data Modeling & Relationships

#### Q31: What is a Star Schema, and why does Power BI prefer it over a single flat table?
*Answer*: A Star Schema organizes data into a central fact table (`orders`) containing numeric keys/measures, surrounded by radial dimension tables (`customers`, `products`, `calendar`). Power BI prefers this because it optimizes query speeds through clean column relationships, simplifies DAX modeling, and improves engine scanning performance.

#### Q32: What is the difference between active and inactive relationships?
*Answer*: Active relationships propagate filters automatically between tables. Inactive relationships do not apply automatically, but can be invoked explicitly in DAX calculations using `USERELATIONSHIP(dim_table[key], fact_table[key])`. We use this for multiple date keys (e.g. Order Date vs. Ship Date).

#### Q33: Why should you avoid bidirectional relationships?
*Answer*: Bidirectional filters permit filtering in both directions. However, they introduce ambiguity into the data model, lead to circular paths, and degrade DAX execution speed. Standard modeling relies on single-direction (one-to-many) filters.

#### Q34: What is the difference between calculated columns and measures in Power BI?
*Answer*:
- **Calculated Columns**: Computed during data load/refresh. Saved in RAM, increasing model file size. Calculated row-by-row.
- **Measures**: Computed dynamically on-the-fly when values are selected on a visual. They do not consume disk space and adapt to slicer filters.

#### Q35: What is the Date table (`Calendar`) and why is it essential?
*Answer*: A Date table contains a continuous list of dates covering the dataset range. It is essential for using time intelligence functions (e.g. `SAMEPERIODLASTYEAR`, `DATEADD`) to ensure date calculations remain accurate even if sales did not occur on specific days.

---

### DAX Calculations & Context

#### Q36: Explain the difference between Row Context and Filter Context.
*Answer*:
- **Row Context**: Refers to the current row in a table. It is present in calculated columns and when using iterator functions (like `SUMX`).
- **Filter Context**: Refers to any active filters applied to a visual by slicers, cross-filtering from other visuals, or internal visual filters.

#### Q37: How does the `CALCULATE` function work?
*Answer*: `CALCULATE` is the most powerful function in DAX. It evaluates an expression under a modified filter context. It can add, remove, or override filters in the current evaluation context.

#### Q38: What is the difference between `SUM` and `SUMX`?
*Answer*: `SUM` is an aggregator. It adds all values in a column. `SUMX` is an iterator. It evaluates an expression row-by-row for each row in a table (row context) and then sums the results (e.g., `SUMX(Orders, Orders[Quantity] * Orders[Unit Price])`).

#### Q39: Write a DAX formula to calculate Year-over-Year (YoY) Sales Growth %.
*Answer*:
```dax
YoY Sales Growth % = 
VAR SalesCurrent = [Total Revenue]
VAR SalesPriorYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Calendar'[Date]))
RETURN
DIVIDE(SalesCurrent - SalesPriorYear, SalesPriorYear, 0) * 100
```

#### Q40: What does `DIVIDE` do, and why is it preferred over the `/` operator?
*Answer*: `DIVIDE` performs safe division. It automatically handles division by zero. If the denominator is zero, it returns an alternate result (defaults to blank or a value you specify), whereas `/` returns an `Infinity` or `NaN` error.

#### Q41: Explain `ALL`, `ALLEXCEPT`, and `ALLSELECTED`.
*Answer*:
- `ALL`: Removes all filters on a table or column.
- `ALLEXCEPT`: Removes all filters *except* those on specified columns.
- `ALLSELECTED`: Removes filters from the visual but respects external slicer filters.

#### Q42: Write a DAX formula to calculate the repeat purchase rate.
*Answer*:
```dax
Repeat Purchase Rate % = 
VAR CustomersWithMultipleOrders = 
    COUNTROWS(
        FILTER(
            ADDCOLUMNS(VALUES(orders[customer_id]), "OrdersCount", CALCULATE(DISTINCTCOUNT(orders[order_id]))),
            [OrdersCount] > 1
        )
    )
VAR TotalCust = [Total Customers]
RETURN
DIVIDE(CustomersWithMultipleOrders, TotalCust, 0) * 100
```

#### Q43: What is Context Transition? How does it occur?
*Answer*: Context Transition is the process where row context is converted into filter context. It occurs when a measure is called inside an iterator function (like `SUMX`, `FILTER`), or when using `CALCULATE` within a row context.

#### Q44: What are variables (`VAR`) in DAX, and what are their benefits?
*Answer*: Variables store the result of an expression inside a measure. Benefits include:
- **Performance**: Evaluated once, reducing redundant calculations.
- **Readability**: Makes complex code structured and easy to read.
- **Debugging**: Simplifies isolating issues by returning variable values step-by-step.

#### Q45: How would you show "No Sales" as 0 instead of Blank in a card visual?
*Answer*: Use `COALESCE([Total Sales], 0)` or `[Total Sales] + 0` inside the DAX measure.

---

### Dashboard Performance & Design

#### Q46: What is Performance Analyzer, and how did you use it?
*Answer*: It is a tool in Power BI Desktop that records the duration of user actions and visual loads. We used it to check query execution times and identify slow-loading DAX measures.

#### Q47: How do you optimize a slow-loading Power BI report?
*Answer*:
1. Remove unused tables, columns, and measures.
2. Replace calculated columns with conditional logic in Power Query or SQL.
3. Use integer keys instead of strings for relationships.
4. Avoid bidirectional filters.
5. Limit visual density on a single page.

#### Q48: What is cross-filtering vs. cross-highlighting?
*Answer*:
- **Cross-highlighting**: Selecting data in one visual dims unrelated values in another visual while keeping the axis intact.
- **Cross-filtering**: Selecting data in one visual filters out unrelated rows in other visuals entirely.

#### Q49: What is row-level security (RLS), and how do you implement it?
*Answer*: RLS restricts data access for specific users based on filter rules. It is implemented by defining roles in Power BI Desktop (using DAX filters on dimensions, e.g. `customers[state] = "Texas"`), and assigning users to those roles in the Power BI Service.

#### Q50: How do you implement a dynamic "Top N" filter in Power BI?
*Answer*: Use the `RANKX` function in a measure, or use the built-in "Top N" filter option in the Filter Pane, dragging in the ranking measure (e.g. Sales) to determine the top values.

---

## Part 3: Python Data Analytics Interview Questions (20 Q&As)

### Pandas & NumPy Optimization

#### Q51: What is the difference between `.loc` and `.iloc` in Pandas?
*Answer*:
- `.loc` is label-based indexing. It selects rows and columns by name.
- `.iloc` is integer-based indexing. It selects rows and columns by their numeric index position.

#### Q52: How do you handle missing values in a Pandas DataFrame? What did you use for this project?
*Answer*: Use `.isna().sum()` to profile nulls, then handle them:
- Imputation: `.fillna(value)` (we filled missing discounts with `0.0`, text columns with `"Unknown"`).
- Dropping: `.dropna(subset=[cols])` (we dropped records missing primary identifiers like `Order Date` or `Customer ID`).

#### Q53: What is vectorisation in Pandas, and why is it faster than looping?
*Answer*: Vectorisation performs operations on entire arrays at once using underlying C libraries (NumPy) rather than looping through rows in Python. It avoids interpreter overhead. For example, `df["Revenue"] = df["Sales Amount"]` is vectorized and executes instantly.

#### Q54: How does `.groupby()` work under the hood?
*Answer*: It follows the **Split-Apply-Combine** pattern:
1. **Split**: Splits the DataFrame into groups based on key values.
2. **Apply**: Evaluates aggregation functions (like `sum`, `mean`, `count`) on each group.
3. **Combine**: Merges the results back into a single output DataFrame.

#### Q55: What is the difference between `.merge()` and `.concat()` in Pandas?
*Answer*:
- `.merge()` joins DataFrames horizontally based on key columns (like SQL joins).
- `.concat()` stacks DataFrames vertically or horizontally along an axis (like SQL `UNION ALL`).

#### Q56: How do you optimize memory consumption when loading a huge CSV file in Pandas?
*Answer*:
1. Specify `dtype` for columns (e.g. use `category` instead of `object` for segments).
2. Load data in chunks using the `chunksize` parameter in `pd.read_csv()`.
3. Use the `usecols` parameter to load only the required columns.

#### Q57: How do you calculate percentiles/quantiles in Pandas? How was this used in RFM?
*Answer*: Use `pd.qcut(series, q=5, labels=False)`. We used this to divide recency, frequency, and monetary columns into 5 equal-sized buckets (quintiles) to score customers from 1 to 5.

#### Q58: How do you resolve a "Duplicate Bin Edges" error in `pd.qcut()`?
*Answer*: This happens when too many rows have identical values (e.g. many customers have a purchase frequency of 1 order). We resolved this by ranking the column first using `.rank(method="first")` before calling `qcut`, which guarantees unique values for division.

#### Q59: Write a python expression to compute the profit margin percentage, handling zero sales division safely.
*Answer*:
```python
df["Profit Margin %"] = np.where(df["Revenue"] > 0, (df["Profit"] / df["Revenue"]) * 100, 0.0)
```

#### Q60: What is target encoding vs. one-hot encoding?
*Answer*:
- **One-Hot Encoding**: Creates binary columns for each categorical variable.
- **Target Encoding**: Replaces categories with the mean target value for that category. It keeps data dimensionality low but carries a risk of data leakage.

---

### Machine Learning & Forecasting

#### Q61: What features did you engineer for time-series forecasting in this project?
*Answer*:
- **Lags**: Past sales (`lag_1`, `lag_2`, `lag_4`, `lag_8`) to capture trends.
- **Rolling Averages**: Moving means (`rolling_mean_4`, `rolling_mean_8`) to capture momentum.
- **Calendar**: `week_of_year`, `month`, `year` to capture holiday seasonality and annual trends.

#### Q62: Why did you perform a chronological train-test split instead of a random train-test split?
*Answer*: Random splits shuffle rows, which causes data leakage because future information appears in the training set. Chronological splits preserve time sequence, training on past periods and testing on subsequent future weeks (like a real forecasting deployment).

#### Q63: Explain RMSE, MAE, and R² Score metrics.
*Answer*:
- **MAE** (Mean Absolute Error): Average magnitude of errors without direction. Easily interpretable.
- **RMSE** (Root Mean Squared Error): Penalizes larger errors more heavily because errors are squared.
- **R² Score** (Coefficient of Determination): Measures the percentage of target variance explained by the model features (value range: -infinity to 1.0).

#### Q64: How does a Random Forest Regressor work?
*Answer*: It is an ensemble method that trains multiple independent decision tree regressors. Each tree is trained on a random bootstrap sample of the data and a random subset of features. The model averages the predictions of all trees to reduce variance and prevent overfitting.

#### Q65: What is XGBoost, and why is it highly regarded in data science competitions?
*Answer*: XGBoost stands for Extreme Gradient Boosting. It is an optimized gradient boosting library. Unlike Random Forest (which builds trees in parallel), XGBoost builds trees sequentially. Each new tree corrects the errors made by previous trees, which results in high accuracy and fast runtimes.

#### Q66: What is a recursive forecast? How did you use it?
*Answer*: A recursive forecast predicts one step ahead (e.g., week t+1), appends the prediction to the history, and uses it to calculate lags and rolling windows for the next step (week t+2). We used this recursive approach to forecast weekly sales for the next 26 weeks.

#### Q67: How do you identify feature importance in a Random Forest model?
*Answer*: Use `model.feature_importances_`. It measures how much the model's prediction error increases when a feature is randomly shuffled.

#### Q68: What is data leakage, and how do you prevent it during scaling/normalization?
*Answer*: Data leakage occurs when test information is used to train the model. During scaling (like `StandardScaler`), you must only fit the scaler on the training set (`scaler.fit(X_train)`), and then transform both sets (`scaler.transform(X_train)`, `scaler.transform(X_test)`).

#### Q69: Why do tree-based models not require feature scaling (like normalization or standardization)?
*Answer*: Tree models split nodes based on threshold rules (e.g. `feature > 5.5`). The choice of split is unaffected by monotonic transformations or scale differences of other features.

#### Q70: How do you evaluate a forecasting model's baseline?
*Answer*: Use a naive baseline (e.g., predicting that next week's sales will equal this week's sales). The ML model must outperform this baseline metric (lower RMSE/MAE) to prove its value.
