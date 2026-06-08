import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_synthetic_data(output_dir, num_customers=12000, num_products=1200, num_orders=110000, seed=42):
    """
    Generates realistic synthetic e-commerce dataset containing:
    - Customers: customer demographics and segments
    - Products: product categories, subcategories, names, and pricing
    - Orders: transaction details (dates, quantities, prices, discounts, profits)
    - Payments: payment types and split payment values
    """
    print(f"Starting data generation (seed={seed})...")
    np.random.seed(seed)
    random.seed(seed)

    # 1. Generate Customers
    print("Generating Customers table...")
    segments = ["Consumer", "Corporate", "Home Office"]
    segment_probs = [0.5, 0.3, 0.2]
    
    # Realistic cities and states mapping (US only)
    us_geography = [
        {"city": "New York", "state": "New York", "country": "United States"},
        {"city": "Los Angeles", "state": "California", "country": "United States"},
        {"city": "Chicago", "state": "Illinois", "country": "United States"},
        {"city": "Houston", "state": "Texas", "country": "United States"},
        {"city": "Phoenix", "state": "Arizona", "country": "United States"},
        {"city": "Philadelphia", "state": "Pennsylvania", "country": "United States"},
        {"city": "San Antonio", "state": "Texas", "country": "United States"},
        {"city": "San Diego", "state": "California", "country": "United States"},
        {"city": "Dallas", "state": "Texas", "country": "United States"},
        {"city": "San Jose", "state": "California", "country": "United States"},
        {"city": "Austin", "state": "Texas", "country": "United States"},
        {"city": "Jacksonville", "state": "Florida", "country": "United States"},
        {"city": "San Francisco", "state": "California", "country": "United States"},
        {"city": "Columbus", "state": "Ohio", "country": "United States"},
        {"city": "Indianapolis", "state": "Indiana", "country": "United States"},
        {"city": "Charlotte", "state": "North Carolina", "country": "United States"},
        {"city": "Seattle", "state": "Washington", "country": "United States"},
        {"city": "Denver", "state": "Colorado", "country": "United States"},
        {"city": "Boston", "state": "Massachusetts", "country": "United States"},
        {"city": "El Paso", "state": "Texas", "country": "United States"},
        {"city": "Detroit", "state": "Michigan", "country": "United States"},
        {"city": "Nashville", "state": "Tennessee", "country": "United States"},
        {"city": "Portland", "state": "Oregon", "country": "United States"},
        {"city": "Memphis", "state": "Tennessee", "country": "United States"},
        {"city": "Oklahoma City", "state": "Oklahoma", "country": "United States"},
        {"city": "Las Vegas", "state": "Nevada", "country": "United States"},
        {"city": "Louisville", "state": "Kentucky", "country": "United States"},
        {"city": "Baltimore", "state": "Maryland", "country": "United States"},
        {"city": "Milwaukee", "state": "Wisconsin", "country": "United States"},
        {"city": "Albuquerque", "state": "New Mexico", "country": "United States"},
    ]

    customers = []
    for i in range(1, num_customers + 1):
        cust_id = f"CUST-{i:06d}"
        geo = random.choice(us_geography)
        segment = np.random.choice(segments, p=segment_probs)
        customers.append({
            "Customer ID": cust_id,
            "City": geo["city"],
            "State": geo["state"],
            "Country": geo["country"],
            "Segment": segment
        })
    df_customers = pd.DataFrame(customers)

    # 2. Generate Products
    print("Generating Products table...")
    product_taxonomy = {
        "Technology": {
            "Phones": ["iPhone 14", "Samsung Galaxy S23", "Google Pixel 7", "OnePlus 11", "Phone Case", "Wireless Charger"],
            "Copiers": ["Canon ImageRunner", "HP LaserJet Enterprise", "Brother Monochrome Copier", "Xerox VersaLink"],
            "Machines": ["3D Printer", "Desktop CNC Router", "Label Maker", "Binding Machine", "Paper Shredder"],
            "Accessories": ["Logitech Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "Laptop Stand", "Webcam 1080p"]
        },
        "Furniture": {
            "Chairs": ["Ergonomic Mesh Chair", "Executive Leather Chair", "Gaming Chair", "Drafting Stool", "Guest Chair"],
            "Tables": ["Oak Dining Table", "Adjustable Standing Desk", "Conference Table", "Coffee Table", "Folding Table"],
            "Bookcases": ["5-Shelf Wood Bookcase", "Metal Storage Rack", "Corner Bookcase", "Modular Shelving Unit"],
            "Furnishings": ["Desk Lamp", "Area Rug", "Wall Clock", "Floor Mat", "Picture Frame"]
        },
        "Office Supplies": {
            "Paper": ["Premium Printer Paper", "Legal Pad", "Notebook 3-Pack", "Sticky Notes", "Graph Paper"],
            "Art": ["Colored Pencils", "Sketchbook", "Oil Paint Set", "Watercolor Markers", "Scissors"],
            "Binders": ["3-Ring Binder", "Sheet Protectors", "Index Tab Dividers", "Pocket Folders"],
            "Storage": ["Plastic Storage Bin", "File Folder Box", "Desktop Organizer", "Drawer Drawer Units"],
            "Appliances": ["Compact Refrigerator", "Microwave", "Coffee Maker", "Air Purifier", "Space Heater"],
            "Fasteners": ["Stapler", "Paper Clips", "Binder Clips", "Rubber Bands", "Push Pins"],
            "Envelopes": ["Bubble Mailers", "Business Envelopes", "Clasp Envelopes", "Window Envelopes"],
            "Labels": ["Address Labels", "Shipping Labels", "File Folder Labels", "Price Tags"],
            "Supplies": ["Tape Dispenser", "Utility Knife", "Heavy Duty Ruler", "Hole Punch"]
        }
    }

    products = []
    product_base_prices = {}
    product_margins = {}
    
    prod_counter = 1
    for category, subcats in product_taxonomy.items():
        for subcategory, items in subcats.items():
            for base_name in items:
                # Create multiple products for each model to simulate variety
                for v in range(1, 4):
                    prod_id = f"PROD-{prod_counter:05d}"
                    prod_name = f"{base_name} - v{v}"
                    
                    # Determine realistic pricing/margins based on categories
                    if category == "Technology":
                        base_price = random.uniform(50, 1200)
                        margin = random.uniform(0.15, 0.40) # Tech is usually high margin
                    elif category == "Furniture":
                        base_price = random.uniform(80, 800)
                        # Tables/Bookcases can be loss leaders or low margin
                        margin = random.uniform(-0.10, 0.25) 
                    else:
                        base_price = random.uniform(2, 150)
                        margin = random.uniform(0.20, 0.60) # Office supplies have high markups but low absolute cost
                    
                    products.append({
                        "Product ID": prod_id,
                        "Product Name": prod_name,
                        "Category": category,
                        "Sub Category": subcategory
                    })
                    product_base_prices[prod_id] = base_price
                    product_margins[prod_id] = margin
                    prod_counter += 1
                    
    df_products = pd.DataFrame(products)
    actual_num_products = len(df_products)
    print(f"Generated {actual_num_products} unique products.")

    # 3. Generate Orders
    print(f"Generating {num_orders} transactions...")
    
    # Establish customer purchase weights to mimic Pareto distribution
    # 20% of customers get 80% weight
    customer_ids = df_customers["Customer ID"].tolist()
    num_top_customers = int(num_customers * 0.2)
    top_customers = customer_ids[:num_top_customers]
    other_customers = customer_ids[num_top_customers:]
    
    # Weights sum to 1.0
    weights = np.zeros(num_customers)
    weights[:num_top_customers] = 0.8 / num_top_customers
    weights[num_top_customers:] = 0.2 / len(other_customers)
    
    # Timeframe: Jan 1, 2022 to Dec 31, 2025 (4 years)
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2025, 12, 31)
    total_days = (end_date - start_date).days
    
    orders = []
    payments = []
    
    # Generate batch parameters to make generation vector-like or faster
    selected_customers = np.random.choice(customer_ids, size=num_orders, p=weights)
    selected_products = np.random.choice(df_products["Product ID"].tolist(), size=num_orders)
    
    # Order ID sequence
    order_id_counter = 1
    
    for i in range(num_orders):
        cust_id = selected_customers[i]
        prod_id = selected_products[i]
        
        # Determine order date with seasonal adjustments
        # Random day offset from start_date
        day_offset = random.randint(0, total_days)
        order_date = start_date + timedelta(days=day_offset)
        
        # Add seasonality weights (e.g. increase probability for Nov/Dec)
        # Nov (11) and Dec (12) have a 1.8x multiplier. Jan/Feb have 0.7x multiplier.
        month = order_date.month
        if month in [11, 12]:
            if random.random() > 0.6: # 40% chance of keeping, otherwise shift order dates towards Nov/Dec
                pass
        elif month in [1, 2]:
            if random.random() < 0.3: # Redraw to shift away from Jan/Feb
                day_offset = random.randint(0, total_days)
                order_date = start_date + timedelta(days=day_offset)
                
        # Order quantity (Pareto-like: mostly 1-3, up to 10)
        quantity = int(np.random.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], p=[0.40, 0.25, 0.15, 0.08, 0.05, 0.03, 0.02, 0.01, 0.005, 0.005]))
        
        # Product unit price and final sales amount
        base_unit_price = product_base_prices[prod_id]
        # Introduce slight price volatility over years (inflation/markdowns)
        year_multiplier = 1 + (order_date.year - 2022) * 0.04
        unit_price = round(base_unit_price * year_multiplier * random.uniform(0.95, 1.05), 2)
        
        # Discount probabilities: 0% (70% of time), 10% (10%), 20% (10%), 30% (5%), 50% (5%)
        discount = np.random.choice([0.0, 0.1, 0.2, 0.3, 0.5], p=[0.70, 0.10, 0.10, 0.05, 0.05])
        
        # Calculate final sales amount
        # Sales amount is quantity * price * (1 - discount)
        gross_sales = round(unit_price * quantity, 2)
        sales_amount = round(gross_sales * (1 - discount), 2)
        
        # Calculate profit
        # Cost is base price * margin factor
        margin = product_margins[prod_id]
        cost_price = unit_price * (1 - margin)
        total_cost = cost_price * quantity
        profit = round(sales_amount - total_cost, 2)
        
        order_id = f"ORD-{order_id_counter:07d}"
        orders.append({
            "Order ID": order_id,
            "Customer ID": cust_id,
            "Product ID": prod_id,
            "Order Date": order_date.strftime("%Y-%m-%d"),
            "Quantity": quantity,
            "Sales Amount": sales_amount,
            "Discount": discount,
            "Profit": profit
        })
        
        # Generate payment(s) for the order
        # Split payment? (5% chance of splitting between 2 payment methods, 95% single payment)
        is_split = (random.random() < 0.05)
        payment_types = ["Credit Card", "Debit Card", "PayPal", "Voucher"]
        payment_probs = [0.55, 0.20, 0.15, 0.10]
        
        if is_split:
            p1_type, p2_type = np.random.choice(payment_types, size=2, replace=False, p=payment_probs)
            split_pct = round(random.uniform(0.2, 0.8), 2)
            p1_val = round(sales_amount * split_pct, 2)
            p2_val = round(sales_amount - p1_val, 2)
            
            payments.append({
                "Order ID": order_id,
                "Payment Type": p1_type,
                "Payment Value": p1_val
            })
            payments.append({
                "Order ID": order_id,
                "Payment Type": p2_type,
                "Payment Value": p2_val
            })
        else:
            p_type = np.random.choice(payment_types, p=payment_probs)
            payments.append({
                "Order ID": order_id,
                "Payment Type": p_type,
                "Payment Value": sales_amount
            })
            
        order_id_counter += 1

    df_orders = pd.DataFrame(orders)
    df_payments = pd.DataFrame(payments)
    
    # 4. Save to CSV files
    print(f"Creating output directory at {output_dir}...")
    os.makedirs(output_dir, exist_ok=True)
    
    customers_path = os.path.join(output_dir, "customers.csv")
    products_path = os.path.join(output_dir, "products.csv")
    orders_path = os.path.join(output_dir, "orders.csv")
    payments_path = os.path.join(output_dir, "payments.csv")
    
    print(f"Saving Customers data ({len(df_customers)} rows)...")
    df_customers.to_csv(customers_path, index=False)
    
    print(f"Saving Products data ({len(df_products)} rows)...")
    df_products.to_csv(products_path, index=False)
    
    print(f"Saving Orders data ({len(df_orders)} rows)...")
    df_orders.to_csv(orders_path, index=False)
    
    print(f"Saving Payments data ({len(df_payments)} rows)...")
    df_payments.to_csv(payments_path, index=False)
    
    print("Synthetic data generation completed successfully!")
    return customers_path, products_path, orders_path, payments_path

if __name__ == "__main__":
    # If run directly, generate data under 'data' directory relative to project root
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(project_root, "data")
    generate_synthetic_data(data_dir)
