import pytest
import pandas as pd
import numpy as np
from src.cleaning import clean_customers, clean_products, clean_orders, clean_payments

def test_clean_customers():
    # Setup mock data with duplicates and missing values
    data = {
        "Customer ID": ["CUST-01", "CUST-01", "CUST-02"],
        "City": [" New York ", " New York ", None],
        "State": ["New York", "New York", "California"],
        "Country": ["United States", "United States", "United States"],
        "Segment": ["Consumer", "Consumer", "Corporate"]
    }
    df = pd.DataFrame(data)
    
    cleaned = clean_customers(df)
    
    # Assertions
    assert len(cleaned) == 2  # Duplicates dropped
    assert "CUST-01" in cleaned["Customer ID"].values
    assert "CUST-02" in cleaned["Customer ID"].values
    # Check whitespace stripping
    assert cleaned.loc[cleaned["Customer ID"] == "CUST-01", "City"].values[0] == "New York"
    # Check null handling
    assert cleaned.loc[cleaned["Customer ID"] == "CUST-02", "City"].values[0] == "Unknown"

def test_clean_products():
    data = {
        "Product ID": ["PROD-01", "PROD-01", "PROD-02"],
        "Product Name": ["Item A", "Item A", None],
        "Category": ["Furniture", "Furniture", "Technology"],
        "Sub Category": ["Chairs", "Chairs", "Phones"]
    }
    df = pd.DataFrame(data)
    
    cleaned = clean_products(df)
    
    assert len(cleaned) == 2
    assert cleaned.loc[cleaned["Product ID"] == "PROD-02", "Product Name"].values[0] == "Unknown"

def test_clean_orders():
    data = {
        "Order ID": ["ORD-01", "ORD-02", "ORD-03"],
        "Customer ID": ["CUST-01", "CUST-02", "CUST-03"],
        "Product ID": ["PROD-01", "PROD-02", "PROD-03"],
        "Order Date": ["2025-01-15", "2025-06-20", "2025-11-05"],
        "Quantity": [2, -1, 5], # ORD-02 should be filtered out because quantity <= 0
        "Sales Amount": [100.0, 50.0, 10.0],
        "Discount": [0.1, 0.0, 1.5], # ORD-03 discount should clip to 1.0
        "Profit": [20.0, 10.0, -5.0]
    }
    df = pd.DataFrame(data)
    
    cleaned = clean_orders(df)
    
    # Assertions
    assert len(cleaned) == 2  # ORD-02 dropped because of quantity -1
    assert "ORD-01" in cleaned["Order ID"].values
    assert "ORD-03" in cleaned["Order ID"].values
    
    # Check derived fields
    row_1 = cleaned[cleaned["Order ID"] == "ORD-01"].iloc[0]
    assert row_1["Revenue"] == 100.0
    assert row_1["Profit Margin %"] == 20.0  # (20 / 100) * 100
    assert row_1["Month"] == "January"
    assert row_1["Quarter"] == "Q1"
    assert row_1["Year"] == 2025
    
    row_3 = cleaned[cleaned["Order ID"] == "ORD-03"].iloc[0]
    assert row_3["Discount"] == 1.0  # Clipped from 1.5

def test_clean_payments():
    data = {
        "Order ID": ["ORD-01", "ORD-01", "ORD-02"],
        "Payment Type": ["Credit Card", "Credit Card", "PayPal"],
        "Payment Value": [50.0, 50.0, -10.0]  # ORD-02 value is negative, should be filtered
    }
    df = pd.DataFrame(data)
    
    cleaned = clean_payments(df)
    
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["Order ID"] == "ORD-01"
    assert cleaned.iloc[0]["Payment Value"] == 50.0
