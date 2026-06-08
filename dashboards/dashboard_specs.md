# Power BI Dashboard Specification: E-Commerce Sales & Customer Analytics Platform

This document serves as the complete engineering specification for building a production-grade Executive KPI Dashboard in Power BI. Since Power BI `.pbix` files are binary, this specification documents the exact data model, relationships, DAX formulas, and visual layouts.

---

## 1. Data Model & Relationships (Star Schema)

The dashboard is structured as a **Star Schema** with one fact table and three dimension tables, plus a generated Date table for proper time intelligence.

```mermaid
erDiagram
    orders {
        VARCHAR order_id PK
        VARCHAR customer_id FK
        VARCHAR product_id FK
        DATE order_date FK
        INTEGER quantity
        FLOAT sales_amount
        FLOAT discount
        FLOAT profit
        FLOAT revenue
        FLOAT profit_margin_pct
        VARCHAR month
        VARCHAR quarter
        INTEGER year
    }
    customers {
        VARCHAR customer_id PK
        VARCHAR city
        VARCHAR state
        VARCHAR country
        VARCHAR segment
    }
    products {
        VARCHAR product_id PK
        VARCHAR product_name
        VARCHAR category
        VARCHAR sub_category
    }
    payments {
        INTEGER id PK
        VARCHAR order_id FK
        VARCHAR payment_type
        FLOAT payment_value
    }
    calendar {
        DATE date PK
        INTEGER year
        INTEGER quarter
        VARCHAR quarter_name
        INTEGER month_num
        VARCHAR month_name
        INTEGER week_num
        VARCHAR day_of_week
    }

    orders }|--|| customers : "customer_id"
    orders }|--|| products : "product_id"
    orders }|--|| calendar : "order_date"
    payments }|--|| orders : "order_id"
```

### Relationships:
- `orders` (Many) ─── `customers` (One) on `customer_id` (Active, Single direction filter)
- `orders` (Many) ─── `products` (One) on `product_id` (Active, Single direction filter)
- `orders` (Many) ─── `calendar` (One) on `order_date` -> `date` (Active, Single direction filter)
- `payments` (Many) ─── `orders` (One) on `order_id` (Active, Bidirectional or Single direction filter)

---

## 2. Calendar Table Generation (DAX)
To perform robust time-intelligence operations, create a dedicated `Calendar` table using the following DAX script:

```dax
Calendar = 
VAR MinDate = MIN(orders[order_date])
VAR MaxDate = MAX(orders[order_date])
RETURN
ADDCOLUMNS(
    CALENDAR(MinDate, MaxDate),
    "Year", YEAR([Date]),
    "Quarter", QUARTER([Date]),
    "Quarter Name", "Q" & QUARTER([Date]),
    "Month Num", MONTH([Date]),
    "Month Name", FORMAT([Date], "MMMM"),
    "Month Short", FORMAT([Date], "MMM"),
    "Week Num", WEEKNUM([Date]),
    "Day of Week", FORMAT([Date], "dddd"),
    "Year Month", FORMAT([Date], "YYYY-MM"),
    "Year Month Sort", YEAR([Date]) * 100 + MONTH([Date])
)
```

---

## 3. DAX Measures Catalog

Implement the following measures inside the `orders` fact table (categorized into folders):

### Folder: Executive KPIs
```dax
Total Revenue = SUM(orders[revenue])
```
```dax
Total Profit = SUM(orders[profit])
```
```dax
Total Orders = DISTINCTCOUNT(orders[order_id])
```
```dax
Total Customers = DISTINCTCOUNT(orders[customer_id])
```
```dax
Net Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0) * 100
```
```dax
Average Order Value (AOV) = DIVIDE([Total Revenue], [Total Orders], 0)
```
```dax
Items Sold = SUM(orders[quantity])
```

### Folder: Time Intelligence & Growth
```dax
Sales PY (Prior Year) = 
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR('Calendar'[Date])
)
```
```dax
YoY Sales Growth Amount = [Total Revenue] - [Sales PY]
```
```dax
YoY Sales Growth % = 
DIVIDE(
    [YoY Sales Growth Amount],
    [Sales PY],
    0
) * 100
```
```dax
Sales PM (Prior Month) = 
CALCULATE(
    [Total Revenue],
    DATEADD('Calendar'[Date], -1, MONTH)
)
```
```dax
MoM Sales Growth % = 
DIVIDE(
    [Total Revenue] - [Sales PM],
    [Sales PM],
    0
) * 100
```

### Folder: Customer & Cohort Metrics
```dax
Repeat Customers Count = 
VAR CustomerOrders = 
    ADDCOLUMNS(
        VALUES(orders[customer_id]),
        "OrderCount", CALCULATE(DISTINCTCOUNT(orders[order_id]))
    )
RETURN
    COUNTROWS(FILTER(CustomerOrders, [OrderCount] > 1))
```
```dax
Repeat Purchase Rate % = 
DIVIDE([Repeat Customers Count], [Total Customers], 0) * 100
```

---

## 4. Visual Layouts and Pages

### Page 1: Executive KPI Dashboard (Dark Glassmorphism Theme)

![Executive KPI Dashboard Mockup](mockups/executive_summary.png)

- **Grid Layout**: 4 columns, 3 rows.
- **Top Row (KPI Cards)**: 4 clean KPI cards showing:
  - Total Revenue (with YoY growth % indicator)
  - Total Profit (with profit margin % indicator)
  - Total Orders
  - Active Customers
- **Middle Row**:
  - **Left Visual (70% width)**: Area Chart showing *Revenue and Profit Trend* by month, with year-over-year overlay.
  - **Right Visual (30% width)**: Donut Chart showing *Revenue by Customer Segment* (Consumer, Corporate, Home Office).
- **Bottom Row**:
  - **Left Visual (50% width)**: Horizontal Bar Chart showing *Top 5 Product Sub-categories by Revenue*.
  - **Right Visual (50% width)**: Clustered Column Chart showing *Revenue by Payment Type*.
- **Left Panel Slicers**:
  - Year (Dropdown)
  - Customer Segment (Multi-select list)
  - State (Searchable dropdown)

### Page 2: Revenue & Regional Analysis (Drill-down Focus)
- **Top Row KPI Cards**: AOV, Sales per Customer, Total States.
- **Map Visual (60% width)**: Filled Map of US States, color-coded by *Total Revenue*, with tooltips displaying state revenue, state profit, and top selling sub-category.
- **Scatter Plot (40% width)**: State Profitability Matrix. X-axis: Revenue; Y-axis: Profit Margin %. Quadrant lines at average values to identify high-revenue/low-profit states (leakages).
- **Bottom Matrix Table**: State and City drill-down table showing:
  - Total Sales
  - Total Profit
  - YoY Sales Growth %
  - Primary Payment Method

### Page 3: Customer Behavior & RFM personas
- **Top Metrics**: Repeat Purchase Rate %, Champions Count, At Risk Count.
- **Bar Chart (40% width)**: Horizontal bar chart showing *Count of Customers by RFM Segment* (Champions, Loyal Customers, Potential Loyalists, At Risk, Lost Customers).
- **Treemap (30% width)**: *Monetary Contribution by RFM Segment* to show which segment brings the most cash.
- **Cohort Matrix Grid (30% width)**: Pivot table visualization mapping *Cohort Start Month* against *Active Months (1-12)*, displaying percentage customer retention.
- **Bottom Persona Details Table**: Lists customer segments with descriptions and target marketing actions.

### Page 4: Sales Forecasting & Product Analytics
- **Top Row Metrics**: Average Forecast Margin, Product Return/Discount Drag %.
- **Main Forecasting Line Visual (70% width)**: Weekly Historical Sales (represented as solid line) with a 6-month forecasted continuation (shaded confidence band and dashed forecasting projection).
- **Waterfall Chart (30% width)**: Profit contribution breakdown by category, isolating positive/negative pricing effects (discount drag).
- **Product Drill-down Table**: Columns for Product Name, Category, Units Sold, Gross Margin %, and Average Discount %.

---

## 5. UI/UX Design System (Professional Palette)

To look premium, implement this exact color palette:
- **Background**: Very Dark Slate Gray (`#111827`)
- **Card Background**: Semi-transparent dark blue/gray (`#1f2937` with 80% opacity)
- **Accent Primary (Sales)**: Soft Electric Blue (`#3b82f6`)
- **Accent Secondary (Profit)**: Warm Emerald Green (`#10b981`)
- **Warning/Alerts (Loss/At Risk)**: Orange Red (`#ef4444`)
- **Fonts**: Primary font set to `Segoe UI` or `Segoe UI Semibold` (standard for Power BI) to ensure clean readability across high-density charts.
