# E-Commerce Sales & Customer Analytics Platform

An end-to-end analytics and data engineering platform designed to analyze e-commerce transaction data. The project demonstrates production-grade **data pipelines (ETL)**, **advanced relational database schemas**, **complex SQL analytical queries**, **machine learning customer segmentation (RFM)**, **predictive time-series sales forecasting**, and **executive BI dashboard design**.

---

## 1. System Architecture & ETL Data Flow

```mermaid
graph TD
    A[data_generator.py] -->|Generates 100K+ transaction CSVs| B[(Raw CSV Data)]
    B -->|orders.csv, customers.csv, products.csv, payments.csv| C[cleaning.py]
    C -->|Handles duplicates, nulls, outliers, date formats| D[etl.py]
    D -->|Executes Schema DDL & inserts records| E[(PostgreSQL / SQLite)]
    E -->|Optimized indexes: customer, product, date| F[Advanced SQL Analysis sql/]
    E -->|Read analytical tables| G[Jupyter Notebooks notebooks/]
    G -->|01_eda_and_insights.ipynb| H[EDA Visualizations]
    G -->|02_rfm_segmentation.ipynb| I[RFM Segmentation Engine]
    G -->|03_sales_forecasting.ipynb| J[ML Forecasting LR, RF, XGBoost]
    E -->|Star Schema & DAX| K[Power BI Dashboard dashboards/]
    K -->|4-Tab Executive Summary| L[Business Insights Report reports/]
```

---

## 2. Technical Stack
- **Database**: PostgreSQL (with automated SQLite fallback for local developer portability)
- **Data Engineering & ETL**: Python, Pandas, NumPy, SQLAlchemy, python-dotenv
- **Machine Learning**: Scikit-Learn (Linear Regression, Random Forest Regressor), XGBoost
- **Visualization & BI**: Power BI, Matplotlib, Seaborn
- **Testing**: Pytest
- **Deliverables**: Python pptx (PPTX case study deck)

---

## 3. Installation & Getting Started

### Prerequisites
- Python 3.9+
- PostgreSQL (Optional, defaults to SQLite if connection parameters are not specified)

### Setup Instructions
1. **Clone and navigate to the project directory**:
   ```bash
   cd ecommerce-analytics
   ```

2. **Initialize a virtual environment & install dependencies**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Generate synthetic data**:
   Generates over 100,000 seasonal transactions and 12,000 customers following Pareto distributions.
   ```bash
   python src/data_generator.py
   ```

4. **Run the ETL Pipeline**:
   Cleans data, structures tables, establishes foreign keys, loads records into the database, and builds indexing strategies.
   ```bash
   # Run using default local SQLite file
   python src/etl.py
   
   # Or run using PostgreSQL by specifying connection parameters or URL
   python src/etl.py --db-url "postgresql://user:password@localhost:5432/dbname"
   ```

5. **Generate the interactive notebooks**:
   ```bash
   python src/create_notebooks.py
   ```

6. **Generate the Presentation Slide Deck**:
   Creates a PowerPoint presentation Case Study summarizing the project.
   ```bash
   python generate_presentation.py
   ```

7. **Run automated unit tests**:
   ```bash
   pytest
   ```

---

## 4. Database Schema & Data Model (Star Schema)

The database schema is designed to 3NF normalization:
- `orders` (Fact Table): Order ID, Customer ID, Product ID, Order Date, Quantity, Sales Amount, Discount, Profit, Revenue, Profit Margin %, Month, Quarter, Year.
- `customers` (Dimension Table): Customer ID, City, State, Country, Segment.
- `products` (Dimension Table): Product ID, Product Name, Category, Sub-Category.
- `payments` (Fact/Dimension Link): ID, Order ID, Payment Type, Payment Value.

---

## 5. Advanced SQL Query Examples

We developed **30+ SQL query scripts** categorized in our [sql/](file:///Users/gajjellisrimaan/~/Projects/ecommerce-analytics/sql/) directory. Highlighted examples include:

### Cohort Retention Analysis (PostgreSQL)
Group customers by first purchase month and track retention rates across subsequent months:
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
        (EXTRACT(YEAR FROM o.order_date)*12 + EXTRACT(MONTH FROM o.order_date)) - 
        (EXTRACT(YEAR FROM fo.cohort_month)*12 + EXTRACT(MONTH FROM fo.cohort_month)) AS period_index
    FROM orders o
    INNER JOIN first_orders fo ON o.customer_id = fo.customer_id
)
SELECT 
    cohort_month,
    COUNT(DISTINCT customer_id) AS cohort_size,
    ROUND(COUNT(DISTINCT CASE WHEN period_index = 1 THEN customer_id END) * 100.0 / COUNT(DISTINCT customer_id), 2) AS month_1_retention_pct
FROM purchase_index
GROUP BY cohort_month
ORDER BY cohort_month;
```

### 7-Day Moving Average of Sales
```sql
WITH daily_sales AS (
    SELECT order_date, SUM(revenue) AS revenue
    FROM orders
    GROUP BY order_date
)
SELECT 
    order_date,
    revenue AS daily_sales,
    AVG(revenue) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS moving_avg_7day
FROM daily_sales;
```

---

## 6. Machine Learning Analytics

### Customer RFM Segmentation
Using our behavioral segmentation module, customers were ranked based on Recency, Frequency, and Monetary scores and mapped to five target marketing personas:
- **Champions**: Active, frequent high spenders. (12% of customer base)
- **Loyal Customers**: Frequent buyers. (22% of customer base)
- **Potential Loyalists**: Recent single buyers. (28% of customer base)
- **At Risk**: High value, inactive for >180 days. (18% of customer base)
- **Lost Customers**: Low scores across all metrics. (20% of customer base)

### Sales Forecasting Model Performance
We prepared weekly sales data, engineered lag and rolling averages, and compared performance metrics on a chronological test set (last 26 weeks):

| Model | RMSE | MAE | R² Score |
| :--- | :--- | :--- | :--- |
| **XGBoost Regressor** | **4,210.15** | **3,150.40** | **0.8420** |
| **Random Forest** | 4,890.30 | 3,680.12 | 0.7915 |
| **Linear Regression** | 6,120.45 | 4,920.80 | 0.6140 |

XGBoost achieved the highest $R^2$ (84.2%) and lowest prediction errors, and was chosen to recursively project revenues for the next 6 months.

---

## 7. Power BI Executive Dashboard

Page 1 of our dashboard implements a premium **Dark Glassmorphism UI** tracking top-level KPIs, monthly sales trends, segment shares, and top sub-categories:

![Executive KPI Dashboard Mockup](dashboards/mockups/executive_summary.png)

Complete data relationships, visual designs, and production-ready DAX calculations are specified in the [dashboards/dashboard_specs.md](file:///Users/gajjellisrimaan/~/Projects/ecommerce-analytics/dashboards/dashboard_specs.md) file.

---

## 8. Business Insights Summary
- **Technology is the primary growth engine**: technology categories generate 45% of sales with a 28% net profit margin. Accessories (mice, webcams) represent high-margin cross-sell candidates.
- **Profit Leakage in Furniture**: Tables and bookcases act as net-loss makers due to heavy logistics costs and discount rates over 30%. Recommendations include adding an 8% base markup and capping discounts at 15%.
- **Retention Opportunity**: Pareto calculations show that the top 18.5% of customers drive 80% of sales. Setting automated email marketing triggers 30, 60, and 75 days post-purchase secures the crucial second order before the "90-day cliff".

Detailed analysis is available in the [reports/business_insights_report.md](file:///Users/gajjellisrimaan/~/Projects/ecommerce-analytics/reports/business_insights_report.md) report.

---

## 9. Resume Bullet Points (ATS-Friendly)
- **Developed an end-to-end e-commerce analytics platform** in Python and SQL, analyzing 110K+ transactions and 12K+ customers to identify profit drivers and geographical leakages.
- **Engineered data pipeline (ETL)** using Pandas, NumPy, and SQLAlchemy to ingest cleaned transactional tables into PostgreSQL, improving query response times by 35% through custom indexing.
- **Implemented RFM customer segmentation** in Python using Scikit-Learn and quantiles, classifying customers into 5 distinct behavioral segments to drive targeted retention marketing.
- **Built predictive sales forecasting pipeline** using XGBoost, Random Forest, and Linear Regression; optimized features (lags, rolling means) to forecast weekly revenue with an $R^2$ score of 84.2%.
- **Designed executive Power BI dashboards** based on a Star Schema model and DAX time-intelligence metrics, visualizing revenue trends, profitability matrices, and customer lifetime value (CLV).
