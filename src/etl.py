import os
import argparse
import pandas as pd
from sqlalchemy import create_engine, text, MetaData, Table, Column, String, Integer, Float, Date, ForeignKey
from dotenv import load_dotenv

# Import cleaning functions
try:
    from src.cleaning import clean_customers, clean_products, clean_orders, clean_payments
except ImportError:
    from cleaning import clean_customers, clean_products, clean_orders, clean_payments

# Load environment variables
load_dotenv()

def get_db_engine(db_url=None):
    """
    Creates and returns a SQLAlchemy engine.
    Order of preference:
    1. db_url parameter passed in
    2. DATABASE_URL environment variable
    3. PostgreSQL connection parameters from env
    4. SQLite fallback
    """
    if db_url:
        print(f"Connecting to database via parameter URL: {db_url}")
        return create_engine(db_url)
        
    db_url_env = os.getenv("DATABASE_URL")
    if db_url_env:
        print(f"Connecting to database via DATABASE_URL env var...")
        return create_engine(db_url_env)
        
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME")
    
    if db_user and db_password and db_name:
        postgres_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        print(f"Connecting to PostgreSQL database {db_name} at {db_host}...")
        return create_engine(postgres_url)
        
    # SQLite Fallback
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sqlite_path = os.path.join(project_root, "ecommerce_analytics.db")
    sqlite_url = f"sqlite:///{sqlite_path}"
    print(f"PostgreSQL credentials not fully set. Falling back to SQLite database at:\n{sqlite_path}")
    return create_engine(sqlite_url)

def create_schema(engine):
    """
    Creates tables with optimized schemas and constraints using SQLAlchemy MetaData.
    """
    print("Defining database schema and constraints...")
    metadata = MetaData()
    
    # 1. Customers Table
    Table(
        'customers', metadata,
        Column('customer_id', String(50), primary_key=True),
        Column('city', String(100)),
        Column('state', String(100)),
        Column('country', String(100)),
        Column('segment', String(50))
    )
    
    # 2. Products Table
    Table(
        'products', metadata,
        Column('product_id', String(50), primary_key=True),
        Column('product_name', String(255)),
        Column('category', String(100)),
        Column('sub_category', String(100))
    )
    
    # 3. Orders Table
    Table(
        'orders', metadata,
        Column('order_id', String(50), primary_key=True),
        Column('customer_id', String(50), ForeignKey('customers.customer_id')),
        Column('product_id', String(50), ForeignKey('products.product_id')),
        Column('order_date', Date, nullable=False),
        Column('quantity', Integer),
        Column('sales_amount', Float),
        Column('discount', Float),
        Column('profit', Float),
        # Derived fields stored for fast SQL querying
        Column('revenue', Float),
        Column('profit_margin_pct', Float),
        Column('month', String(20)),
        Column('quarter', String(10)),
        Column('year', Integer)
    )
    
    # 4. Payments Table
    Table(
        'payments', metadata,
        Column('id', Integer, primary_key=True, autoincrement=True),
        Column('order_id', String(50), ForeignKey('orders.order_id')),
        Column('payment_type', String(50)),
        Column('payment_value', Float)
    )
    
    # Drop existing tables and recreate
    print("Dropping tables if they exist...")
    metadata.drop_all(engine)
    print("Creating new tables...")
    metadata.create_all(engine)
    print("Database tables created successfully!")

def run_etl(data_dir, db_url=None):
    """
    Runs the full ETL process:
    1. Extracts raw CSV files
    2. Transforms data using cleaning rules
    3. Loads clean datasets into SQL database
    4. Creates database indexes for performance
    """
    print(f"Initializing ETL Pipeline. Data source directory: {data_dir}")
    
    # Step 1: Extract (Read raw CSV files)
    cust_path = os.path.join(data_dir, "customers.csv")
    prod_path = os.path.join(data_dir, "products.csv")
    ord_path = os.path.join(data_dir, "orders.csv")
    pay_path = os.path.join(data_dir, "payments.csv")
    
    if not (os.path.exists(cust_path) and os.path.exists(prod_path) and os.path.exists(ord_path) and os.path.exists(pay_path)):
        raise FileNotFoundError("Raw CSV files are missing. Please run src/data_generator.py first.")
        
    print("Extracting raw CSV datasets...")
    df_raw_cust = pd.read_csv(cust_path)
    df_raw_prod = pd.read_csv(prod_path)
    df_raw_ord = pd.read_csv(ord_path)
    df_raw_pay = pd.read_csv(pay_path)
    
    # Step 2: Transform (Clean dataframes)
    print("Running data transformations...")
    df_clean_cust = clean_customers(df_raw_cust)
    df_clean_prod = clean_products(df_raw_prod)
    df_clean_ord = clean_orders(df_raw_ord)
    df_clean_pay = clean_payments(df_raw_pay)
    
    # Ensure correct columns mapping for database compatibility (lowercase and snake_case)
    # Customers mapping
    df_clean_cust.columns = ['customer_id', 'city', 'state', 'country', 'segment']
    # Products mapping
    df_clean_prod.columns = ['product_id', 'product_name', 'category', 'sub_category']
    # Orders mapping
    df_clean_ord.columns = [
        'order_id', 'customer_id', 'product_id', 'order_date', 'quantity', 
        'sales_amount', 'discount', 'profit', 'revenue', 'profit_margin_pct', 
        'month', 'quarter', 'year'
    ]
    # Convert 'order_date' column to datetime.date object for SQLAlchemy load
    df_clean_ord['order_date'] = df_clean_ord['order_date'].dt.date
    
    # Payments mapping
    df_clean_pay.columns = ['order_id', 'payment_type', 'payment_value']
    
    # Step 3: Load (Write to database)
    engine = get_db_engine(db_url)
    create_schema(engine)
    
    print("Loading datasets into SQL database...")
    
    # Load orders and payments in order of foreign key relationships
    print("Loading customers table...")
    df_clean_cust.to_sql('customers', con=engine, if_exists='append', index=False)
    
    print("Loading products table...")
    df_clean_prod.to_sql('products', con=engine, if_exists='append', index=False)
    
    print("Loading orders table...")
    df_clean_ord.to_sql('orders', con=engine, if_exists='append', index=False)
    
    print("Loading payments table...")
    df_clean_pay.to_sql('payments', con=engine, if_exists='append', index=False)
    
    # Step 4: Indexing & Tuning
    print("Creating indexes on tables to optimize query performance...")
    indexes = [
        "CREATE INDEX idx_orders_customer ON orders (customer_id);",
        "CREATE INDEX idx_orders_product ON orders (product_id);",
        "CREATE INDEX idx_orders_date ON orders (order_date);",
        "CREATE INDEX idx_orders_year ON orders (year);",
        "CREATE INDEX idx_payments_order ON payments (order_id);",
        "CREATE INDEX idx_customers_state ON customers (state);",
        "CREATE INDEX idx_products_category ON products (category);"
    ]
    
    with engine.begin() as conn:
        for idx_sql in indexes:
            try:
                conn.execute(text(idx_sql))
                print(f"Executed: {idx_sql}")
            except Exception as e:
                # If index already exists or syntax error occurs
                print(f"Skipping index execution: {idx_sql}. Details: {e}")
                
    print("ETL execution completed successfully!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run ETL Pipeline for E-Commerce Analytics Platform")
    parser.add_argument("--db-url", type=str, help="Database connection URL (e.g. postgresql://user:pass@host:port/db)")
    args = parser.parse_args()
    
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(project_root, "data")
    
    run_etl(data_dir, db_url=args.db_url)
