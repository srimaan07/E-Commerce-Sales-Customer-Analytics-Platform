import pandas as pd
import numpy as np

def clean_customers(df_customers):
    """
    Cleans Customers dataframe:
    - Handles missing values (fills with 'Unknown')
    - Standardizes text columns
    - Drops duplicates
    """
    df = df_customers.copy()
    
    # Drop exact duplicates
    df = df.drop_duplicates()
    
    # Fill missing values
    text_cols = ["City", "State", "Country", "Segment"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()
            
    if "Customer ID" in df.columns:
        df["Customer ID"] = df["Customer ID"].astype(str).str.strip()
        df = df.dropna(subset=["Customer ID"])
        
    return df

def clean_products(df_products):
    """
    Cleans Products dataframe:
    - Fills missing names or categories
    - Drops duplicates
    """
    df = df_products.copy()
    
    # Drop duplicate product records
    df = df.drop_duplicates(subset=["Product ID"])
    
    # Fill missing values
    for col in ["Product Name", "Category", "Sub Category"]:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()
            
    if "Product ID" in df.columns:
        df["Product ID"] = df["Product ID"].astype(str).str.strip()
        df = df.dropna(subset=["Product ID"])
        
    return df

def clean_orders(df_orders):
    """
    Cleans Orders dataframe:
    - Converts dates to datetime format
    - Handles negative quantities or prices (caps or drops)
    - Imputes missing discount values with 0
    - Removes rows with invalid primary columns
    - Creates derived columns: Revenue, Profit Margin %, Month, Quarter, Year
    """
    df = df_orders.copy()
    
    # Drop exact duplicates
    df = df.drop_duplicates()
    
    # Handle missing values
    if "Discount" in df.columns:
        df["Discount"] = df["Discount"].fillna(0.0).astype(float)
    if "Quantity" in df.columns:
        df["Quantity"] = df["Quantity"].fillna(1).astype(int)
    if "Sales Amount" in df.columns:
        df["Sales Amount"] = df["Sales Amount"].fillna(0.0).astype(float)
    if "Profit" in df.columns:
        df["Profit"] = df["Profit"].fillna(0.0).astype(float)
        
    # Convert dates
    if "Order Date" in df.columns:
        df["Order Date"] = pd.to_datetime(df["Order Date"])
        df = df.dropna(subset=["Order Date"])
    else:
        raise ValueError("Orders dataframe must contain 'Order Date' column.")
        
    # Outlier handling & invalid values
    # Remove records with Quantity <= 0 or Sales Amount <= 0
    df = df[df["Quantity"] > 0]
    df = df[df["Sales Amount"] >= 0.0]
    
    # Cap discount if it is outside [0.0, 1.0]
    df["Discount"] = df["Discount"].clip(0.0, 1.0)
    
    # Generate Derived Columns
    # Revenue is represented by Sales Amount (which is final total revenue)
    df["Revenue"] = df["Sales Amount"]
    
    # Profit Margin % = (Profit / Revenue) * 100, set to 0 where Revenue is 0
    df["Profit Margin %"] = np.where(
        df["Revenue"] > 0,
        (df["Profit"] / df["Revenue"]) * 100,
        0.0
    )
    df["Profit Margin %"] = df["Profit Margin %"].round(2)
    
    # Date Parts
    df["Month"] = df["Order Date"].dt.strftime("%B") # Month name (e.g. January)
    df["Quarter"] = "Q" + df["Order Date"].dt.quarter.astype(str) # Q1, Q2, etc.
    df["Year"] = df["Order Date"].dt.year.astype(int)
    
    return df

def clean_payments(df_payments):
    """
    Cleans Payments dataframe:
    - Drops duplicates
    - Fills missing values
    - Standardizes Payment Type
    """
    df = df_payments.copy()
    df = df.drop_duplicates()
    
    if "Payment Value" in df.columns:
        df["Payment Value"] = df["Payment Value"].fillna(0.0).astype(float)
        df = df[df["Payment Value"] >= 0]
        
    if "Payment Type" in df.columns:
        df["Payment Type"] = df["Payment Type"].fillna("Unknown").astype(str).str.strip()
        
    if "Order ID" in df.columns:
        df["Order ID"] = df["Order ID"].astype(str).str.strip()
        df = df.dropna(subset=["Order ID"])
        
    return df
