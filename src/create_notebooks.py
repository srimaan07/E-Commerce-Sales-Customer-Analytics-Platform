import os
import json

def create_eda_notebook():
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Phase 3: Exploratory Data Analysis & Business Insights\n",
                    "This notebook demonstrates exploratory data analysis (EDA) for our E-Commerce Sales & Customer Analytics Platform. We connect to our cleaned SQLite database to retrieve orders, customers, and products data, compute key business KPIs, analyze sales trends, geographical distributions, and evaluate product performance."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import os\n",
                    "import pandas as pd\n",
                    "import numpy as np\n",
                    "import matplotlib.pyplot as plt\n",
                    "import seaborn as sns\n",
                    "from sqlalchemy import create_engine\n",
                    "\n",
                    "# Set plotting style\n",
                    "sns.set_theme(style=\"whitegrid\")\n",
                    "plt.rcParams[\"figure.figsize\"] = (12, 6)\n",
                    "plt.rcParams[\"font.family\"] = \"sans-serif\"\n",
                    "plt.rcParams[\"font.size\"] = 10"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 1. Connect to Database & Load Data\n",
                    "We pull orders, products, and customers data from our optimized database."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "db_path = os.path.abspath(\"../ecommerce_analytics.db\")\n",
                    "engine = create_engine(f\"sqlite:///{db_path}\")\n",
                    "\n",
                    "df_orders = pd.read_sql(\"SELECT * FROM orders\", engine)\n",
                    "df_customers = pd.read_sql(\"SELECT * FROM customers\", engine)\n",
                    "df_products = pd.read_sql(\"SELECT * FROM products\", engine)\n",
                    "df_payments = pd.read_sql(\"SELECT * FROM payments\", engine)\n",
                    "\n",
                    "print(f\"Loaded {len(df_orders)} orders, {len(df_customers)} customers, and {len(df_products)} products.\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 2. Executive Key Performance Indicators (KPIs)\n",
                    "Let's calculate top-level metrics: Total Revenue, Total Profit, Profit Margin, Total Orders, and Active Customers."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "total_rev = df_orders[\"revenue\"].sum()\n",
                    "total_prof = df_orders[\"profit\"].sum()\n",
                    "total_ord = df_orders[\"order_id\"].nunique()\n",
                    "total_cust = df_orders[\"customer_id\"].nunique()\n",
                    "margin = (total_prof / total_rev) * 100\n",
                    "\n",
                    "print(f\"Executive Metrics Summary:\")\n",
                    "print(f\"-------------------------\")\n",
                    "print(f\"Total Revenue: ${total_rev:,.2f}\")\n",
                    "print(f\"Total Profit:  ${total_prof:,.2f}\")\n",
                    "print(f\"Total Orders:  {total_ord:,}\")\n",
                    "print(f\"Customers:     {total_cust:,}\")\n",
                    "print(f\"Profit Margin: {margin:.2f}%\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 3. Revenue Trend Analysis\n",
                    "We analyze sales and profit growth over quarters and months."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Group by year and month\n",
                    "df_orders['order_date'] = pd.to_datetime(df_orders['order_date'])\n",
                    "df_monthly = df_orders.groupby(['year', 'month']).agg(sales=('revenue', 'sum'), profit=('profit', 'sum')).reset_index()\n",
                    "\n",
                    "# Order months logically\n",
                    "month_map = {'January':1, 'February':2, 'March':3, 'April':4, 'May':5, 'June':6, 'July':7, 'August':8, 'September':9, 'October':10, 'November':11, 'December':12}\n",
                    "df_monthly['month_num'] = df_monthly['month'].map(month_map)\n",
                    "df_monthly = df_monthly.sort_values(by=['year', 'month_num']).reset_index(drop=True)\n",
                    "df_monthly['year_month'] = df_monthly['year'].astype(str) + \"-\" + df_monthly['month_num'].astype(str).str.zfill(2)\n",
                    "\n",
                    "# Plotting Sales Trend\n",
                    "plt.figure(figsize=(14, 6))\n",
                    "sns.lineplot(data=df_monthly, x='year_month', y='sales', label='Sales', marker='o', color='#2b5c8f', linewidth=2.5)\n",
                    "sns.lineplot(data=df_monthly, x='year_month', y='profit', label='Profit', marker='s', color='#2ca02c', linewidth=2)\n",
                    "plt.title('Monthly Sales and Profit Trend (2022 - 2025)', fontsize=14, fontweight='bold')\n",
                    "plt.xlabel('Period (Year-Month)', fontsize=12)\n",
                    "plt.ylabel('Amount ($)', fontsize=12)\n",
                    "plt.xticks(rotation=45)\n",
                    "plt.legend(fontsize=11)\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 4. Product Category breakdowns\n",
                    "Which categories drive revenue vs profitability?"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_prod_sales = pd.merge(df_orders, df_products, on='product_id')\n",
                    "df_cat = df_prod_sales.groupby('category').agg(sales=('revenue', 'sum'), profit=('profit', 'sum')).reset_index()\n",
                    "df_cat['profit_margin'] = (df_cat['profit'] / df_cat['sales']) * 100\n",
                    "\n",
                    "fig, ax1 = plt.subplots(figsize=(10, 5))\n",
                    "\n",
                    "# Sales bar chart\n",
                    "sns.barplot(data=df_cat, x='category', y='sales', ax=ax1, palette='Blues_r')\n",
                    "ax1.set_ylabel('Sales ($)', color='#1f77b4', fontsize=12)\n",
                    "ax1.tick_params(axis='y', labelcolor='#1f77b4')\n",
                    "ax1.set_title('Sales & Profit Margin by Product Category', fontsize=14, fontweight='bold')\n",
                    "\n",
                    "# Twin axis for margin %\n",
                    "ax2 = ax1.twinx()\n",
                    "sns.lineplot(data=df_cat, x='category', y='profit_margin', ax=ax2, color='#ff7f0e', marker='o', linewidth=3, sort=False)\n",
                    "ax2.set_ylabel('Profit Margin (%)', color='#ff7f0e', fontsize=12)\n",
                    "ax2.tick_params(axis='y', labelcolor='#ff7f0e')\n",
                    "\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 5. Geographical Sales Analysis\n",
                    "Let's identify the top states by sales volume and profitability."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_geo = pd.merge(df_orders, df_customers, on='customer_id')\n",
                    "df_state = df_geo.groupby('state').agg(sales=('revenue', 'sum'), profit=('profit', 'sum')).reset_index().sort_values(by='sales', ascending=False).head(10)\n",
                    "\n",
                    "plt.figure(figsize=(12, 6))\n",
                    "sns.barplot(data=df_state, x='sales', y='state', palette='viridis')\n",
                    "plt.title('Top 10 States by Sales Volume', fontsize=14, fontweight='bold')\n",
                    "plt.xlabel('Sales ($)', fontsize=12)\n",
                    "plt.ylabel('State', fontsize=12)\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 6. Product Performance Analysis\n",
                    "Let's isolate top selling products vs. loss makers."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_prod = df_prod_sales.groupby('product_name').agg(sales=('revenue', 'sum'), profit=('profit', 'sum')).reset_index()\n",
                    "top_products = df_prod.sort_values(by='sales', ascending=False).head(5)\n",
                    "worst_products = df_prod.sort_values(by='profit', ascending=True).head(5)\n",
                    "\n",
                    "print(\"Top 5 Products by Sales:\")\n",
                    "display(top_products)\n",
                    "print(\"\\nBottom 5 Products by Net Profit (Loss Leaders/Drainers):\")\n",
                    "display(worst_products)"
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    return notebook

def create_segmentation_notebook():
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Phase 4: RFM Customer Segmentation\n",
                    "This notebook implements Customer Segmentation using the RFM (Recency, Frequency, Monetary Value) framework. Customers are grouped based on purchase behavior, scored from 1 to 5, classified into marketing personas, and mapped to targeted marketing recommendations."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import os\n",
                    "import pandas as pd\n",
                    "import numpy as np\n",
                    "import matplotlib.pyplot as plt\n",
                    "import seaborn as sns\n",
                    "from sqlalchemy import create_engine\n",
                    "\n",
                    "try:\n",
                    "    from src.segmentation import run_segmentation_analysis, get_segment_recommendations\n",
                    "except ImportError:\n",
                    "    import sys\n",
                    "    sys.path.append(\"../\")\n",
                    "    from src.segmentation import run_segmentation_analysis, get_segment_recommendations\n",
                    "\n",
                    "sns.set_theme(style=\"whitegrid\")\n",
                    "plt.rcParams[\"figure.figsize\"] = (12, 6)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 1. Load Orders Data\n",
                    "Retrieve transaction history to feed the RFM pipeline."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "db_path = os.path.abspath(\"../ecommerce_analytics.db\")\n",
                    "engine = create_engine(f\"sqlite:///{db_path}\")\n",
                    "df_orders = pd.read_sql(\"SELECT * FROM orders\", engine)\n",
                    "print(f\"Loaded {len(df_orders)} transactions for segment calculations.\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 2. Compute RFM Scores & Persona Segments\n",
                    "Utilizing our custom RFM segmentation engine."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_rfm = run_segmentation_analysis(df_orders)\n",
                    "print(\"RFM Calculation complete. Sample customer profiles:\")\n",
                    "display(df_rfm.head())"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 3. Customer Segment Size Distribution\n",
                    "Let's see how many customers fall into each category."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_dist = df_rfm[\"Customer_Segment\"].value_counts().reset_index()\n",
                    "df_dist.columns = [\"Segment\", \"Count\"]\n",
                    "df_dist[\"Percentage\"] = (df_dist[\"Count\"] / df_dist[\"Count\"].sum() * 100).round(2)\n",
                    "\n",
                    "plt.figure(figsize=(10, 5))\n",
                    "sns.barplot(data=df_dist, x='Segment', y='Count', palette='crest')\n",
                    "plt.title('Customer Segment Distribution', fontsize=14, fontweight='bold')\n",
                    "plt.xlabel('Customer Persona', fontsize=12)\n",
                    "plt.ylabel('Count of Customers', fontsize=12)\n",
                    "for i, v in enumerate(df_dist['Count']):\n",
                    "    plt.text(i, v + 50, f\"{v:,} ({df_dist['Percentage'][i]}%)\", ha='center', fontweight='bold')\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 4. Financial Contribution by Segment\n",
                    "Which segments drive the highest revenue for the company?"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_fin = df_rfm.groupby('Customer_Segment').agg(\n",
                    "    total_monetary=('monetary', 'sum'),\n",
                    "    avg_monetary=('monetary', 'mean'),\n",
                    "    avg_frequency=('frequency', 'mean')\n",
                    ").reset_index().sort_values(by='total_monetary', ascending=False)\n",
                    "\n",
                    "plt.figure(figsize=(10, 5))\n",
                    "sns.barplot(data=df_fin, x='Customer_Segment', y='total_monetary', palette='rocket')\n",
                    "plt.title('Total Revenue Contribution by Customer Segment', fontsize=14, fontweight='bold')\n",
                    "plt.xlabel('Segment', fontsize=12)\n",
                    "plt.ylabel('Total Sales ($)', fontsize=12)\n",
                    "plt.tight_layout()\n",
                    "plt.show()\n",
                    "\n",
                    "print(\"Segment Financial Summary:\")\n",
                    "display(df_fin)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 5. Strategic Marketing Action Plan\n",
                    "Below are actionable strategies loaded directly from our segmentation engine to optimize marketing ROI."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "recs = get_segment_recommendations()\n",
                    "for segment, detail in recs.items():\n",
                    "    print(f\"=== personas: {segment} ===\")\n",
                    "    print(f\"Description: {detail['Description']}\")\n",
                    "    print(f\"Strategy:    {detail['Marketing Strategy']}\\n\")"
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    return notebook

def create_forecasting_notebook():
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Phase 5: Weekly Sales Forecasting\n",
                    "This notebook implements predictive sales modeling. We aggregate historical transactions, engineer time-series features (rolling averages, lags, calendar metrics), train three Machine Learning models (Linear Regression, Random Forest, and XGBoost), evaluate performance (RMSE, MAE, R²), and project revenues 6 months into the future."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import os\n",
                    "import pandas as pd\n",
                    "import numpy as np\n",
                    "import matplotlib.pyplot as plt\n",
                    "import seaborn as sns\n",
                    "from sqlalchemy import create_engine\n",
                    "\n",
                    "try:\n",
                    "    from src.forecasting import prepare_forecasting_data, split_time_series, train_and_evaluate_models, forecast_future_sales\n",
                    "except ImportError:\n",
                    "    import sys\n",
                    "    sys.path.append(\"../\")\n",
                    "    from src.forecasting import prepare_forecasting_data, split_time_series, train_and_evaluate_models, forecast_future_sales\n",
                    "\n",
                    "sns.set_theme(style=\"whitegrid\")\n",
                    "plt.rcParams[\"figure.figsize\"] = (14, 7)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 1. Extract Historical Sales & Resample\n",
                    "Extract daily orders and aggregate into weekly sales intervals."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "db_path = os.path.abspath(\"../ecommerce_analytics.db\")\n",
                    "engine = create_engine(f\"sqlite:///{db_path}\")\n",
                    "df_orders = pd.read_sql(\"SELECT * FROM orders\", engine)\n",
                    "\n",
                    "df_features = prepare_forecasting_data(df_orders)\n",
                    "print(f\"Prepared time-series data with {len(df_features)} rows. Head:\")\n",
                    "display(df_features.head())"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 2. Train-Test Split (Chronological)\n",
                    "We split chronologically (last 26 weeks as testing set) to evaluate predictions."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "X_train, X_test, y_train, y_test, train, test = split_time_series(df_features, test_weeks=26)\n",
                    "print(f\"Training instances: {X_train.shape[0]} weeks\")\n",
                    "print(f\"Testing instances:  {X_test.shape[0]} weeks (6 Months)\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 3. Model Training & Comparison\n",
                    "We fit Linear Regression, Random Forest, and XGBoost to predict the sales target."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "trained_models, df_metrics = train_and_evaluate_models(X_train, X_test, y_train, y_test)\n",
                    "print(\"Model Evaluation Summary:\")\n",
                    "display(df_metrics)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 4. Visualizing Predictions vs Actuals\n",
                    "Let's compare model test predictions against real validation data."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "plt.figure(figsize=(14, 6))\n",
                    "plt.plot(test[\"date\"], y_test, label=\"Actual sales\", color=\"black\", linewidth=2, marker=\"o\")\n",
                    "\n",
                    "for name, model in trained_models.items():\n",
                    "    preds = model.predict(X_test)\n",
                    "    plt.plot(test[\"date\"], preds, label=f\"{name} predictions\", linestyle=\"--\", alpha=0.8)\n",
                    "    \n",
                    "plt.title(\"Model Test Predictions Comparison (Last 6 Months)\", fontsize=14, fontweight=\"bold\")\n",
                    "plt.xlabel(\"Date\", fontsize=12)\n",
                    "plt.ylabel(\"Sales ($)\", fontsize=12)\n",
                    "plt.legend(fontsize=11)\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 5. 6-Month Sales Forecast (Future projection)\n",
                    "We select the best model based on R² / RMSE to project revenues for the next 26 weeks."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Find the model with highest R²\n",
                    "best_model_name = df_metrics.sort_values(by=\"R² Score\", ascending=False).iloc[0][\"Model\"]\n",
                    "best_model = trained_models[best_model_name]\n",
                    "print(f\"Selected Best Model: {best_model_name}\\n\")\n",
                    "\n",
                    "# Forecast next 26 weeks\n",
                    "df_forecast = forecast_future_sales(best_model, df_features.iloc[-1], df_features, num_weeks=26)\n",
                    "print(\"Projected sales for the next 6 months:\")\n",
                    "display(df_forecast.head(10))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 6. Plotting Future Forecast\n",
                    "Combine historical sales and the projected forecast in a single trend chart."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_forecast[\"date\"] = pd.to_datetime(df_forecast[\"date\"])\n",
                    "\n",
                    "plt.figure(figsize=(14, 6))\n",
                    "plt.plot(df_features[\"date\"].iloc[-52:], df_features[\"sales\"].iloc[-52:], label=\"Historical Weekly Sales (Last 1yr)\", color=\"#2b5c8f\")\n",
                    "plt.plot(df_forecast[\"date\"], df_forecast[\"forecasted_sales\"], label=f\"Forecasted Sales ({best_model_name})\", color=\"#e31a1c\", linestyle=\"--\", marker=\"x\")\n",
                    "plt.title(\"E-Commerce 6-Month Revenue Forecast\", fontsize=14, fontweight=\"bold\")\n",
                    "plt.xlabel(\"Date\", fontsize=12)\n",
                    "plt.ylabel(\"Sales ($)\", fontsize=12)\n",
                    "plt.legend(fontsize=11)\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    return notebook

def main():
    notebooks_dir = "../notebooks"
    os.makedirs(notebooks_dir, exist_ok=True)
    
    # Write EDA Notebook
    eda_path = os.path.join(notebooks_dir, "01_eda_and_insights.ipynb")
    print(f"Creating notebook: {eda_path}")
    with open(eda_path, "w") as f:
        json.dump(create_eda_notebook(), f, indent=1)
        
    # Write RFM Notebook
    rfm_path = os.path.join(notebooks_dir, "02_rfm_segmentation.ipynb")
    print(f"Creating notebook: {rfm_path}")
    with open(rfm_path, "w") as f:
        json.dump(create_segmentation_notebook(), f, indent=1)
        
    # Write Forecasting Notebook
    forecasting_path = os.path.join(notebooks_dir, "03_sales_forecasting.ipynb")
    print(f"Creating notebook: {forecasting_path}")
    with open(forecasting_path, "w") as f:
        json.dump(create_forecasting_notebook(), f, indent=1)
        
    print("All notebooks created successfully!")

if __name__ == "__main__":
    main()
