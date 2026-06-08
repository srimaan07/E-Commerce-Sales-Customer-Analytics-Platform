import pandas as pd
import numpy as np

def calculate_kpis(df_orders):
    """
    Computes top-level executive KPIs:
    - Total Revenue
    - Total Profit
    - Total Orders
    - Total Customers
    - Profit Margin %
    """
    total_revenue = df_orders["revenue"].sum()
    total_profit = df_orders["profit"].sum()
    total_orders = df_orders["order_id"].nunique()
    total_customers = df_orders["customer_id"].nunique()
    profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0.0
    
    return {
        "Total Revenue": round(total_revenue, 2),
        "Total Profit": round(total_profit, 2),
        "Total Orders": total_orders,
        "Total Customers": total_customers,
        "Profit Margin %": round(profit_margin, 2)
    }

def revenue_by_month(df_orders):
    """
    Calculates monthly revenue and profitability trends.
    """
    # Group by Year and Month, need sort index
    df_grouped = df_orders.groupby(["year", "month"]).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique")
    ).reset_index()
    
    # Sort logically by year and month sequence
    month_order = {
        'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6,
        'July': 7, 'August': 8, 'September': 9, 'October': 10, 'November': 11, 'December': 12
    }
    df_grouped["month_num"] = df_grouped["month"].map(month_order)
    df_grouped = df_grouped.sort_values(["year", "month_num"]).drop(columns=["month_num"])
    
    return df_grouped

def sales_by_category(df_orders, df_products):
    """
    Calculates sales metrics broken down by product categories and sub-categories.
    """
    df_merged = pd.merge(df_orders, df_products, on="product_id")
    df_grouped = df_merged.groupby(["category", "sub_category"]).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        quantity=("quantity", "sum")
    ).reset_index()
    
    df_grouped["profit_margin_pct"] = (df_grouped["profit"] / df_grouped["revenue"] * 100).round(2)
    return df_grouped.sort_values(by="revenue", ascending=False)

def sales_by_state(df_orders, df_customers):
    """
    Calculates sales metrics by customer geographic locations (state and city).
    """
    df_merged = pd.merge(df_orders, df_customers, on="customer_id")
    df_grouped = df_merged.groupby(["state", "city"]).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique")
    ).reset_index()
    
    df_grouped["profit_margin_pct"] = (df_grouped["profit"] / df_grouped["revenue"] * 100).round(2)
    return df_grouped.sort_values(by="revenue", ascending=False)

def customer_cohort_behavior(df_orders):
    """
    Analyzes customer type (New vs Returning) and AOV.
    """
    # Identify first purchase date for each customer
    df_first_order = df_orders.groupby("customer_id")["order_date"].min().reset_index()
    df_first_order.columns = ["customer_id", "first_order_date"]
    
    # Merge back to orders
    df_merged = pd.merge(df_orders, df_first_order, on="customer_id")
    df_merged["customer_type"] = np.where(
        df_merged["order_date"] == df_merged["first_order_date"],
        "New",
        "Returning"
    )
    
    df_type_summary = df_merged.groupby("customer_type").agg(
        revenue=("revenue", "sum"),
        orders=("order_id", "nunique"),
        avg_order_value=("revenue", lambda x: x.sum() / df_merged.loc[x.index, "order_id"].nunique())
    ).reset_index()
    
    return df_type_summary

def product_performance(df_orders, df_products, top_n=10):
    """
    Identifies top selling, high profit, and low profit (loss-making) products.
    """
    df_merged = pd.merge(df_orders, df_products, on="product_id")
    df_grouped = df_merged.groupby(["product_id", "product_name", "category"]).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        quantity_sold=("quantity", "sum")
    ).reset_index()
    
    top_selling = df_grouped.sort_values(by="revenue", ascending=False).head(top_n)
    high_profit = df_grouped.sort_values(by="profit", ascending=False).head(top_n)
    low_profit = df_grouped.sort_values(by="profit", ascending=True).head(top_n)
    
    return {
        "top_selling": top_selling,
        "high_profit": high_profit,
        "low_profit": low_profit
    }
