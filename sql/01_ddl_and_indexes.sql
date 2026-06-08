-- Schema definition and index optimization script
-- Target Database: PostgreSQL

-- 1. Create Customers Table
CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    segment VARCHAR(50)
);

-- 2. Create Products Table
CREATE TABLE products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(255),
    category VARCHAR(100),
    sub_category VARCHAR(100)
);

-- 3. Create Orders Table
CREATE TABLE orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) REFERENCES customers(customer_id),
    product_id VARCHAR(50) REFERENCES products(product_id),
    order_date DATE NOT NULL,
    quantity INTEGER,
    sales_amount DOUBLE PRECISION,
    discount DOUBLE PRECISION,
    profit DOUBLE PRECISION,
    revenue DOUBLE PRECISION,
    profit_margin_pct DOUBLE PRECISION,
    month VARCHAR(20),
    quarter VARCHAR(10),
    year INTEGER
);

-- 4. Create Payments Table
CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    order_id VARCHAR(50) REFERENCES orders(order_id),
    payment_type VARCHAR(50),
    payment_value DOUBLE PRECISION
);

-- 5. Performance Optimizing Indexes
CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_orders_product ON orders (product_id);
CREATE INDEX idx_orders_date ON orders (order_date);
CREATE INDEX idx_orders_year ON orders (year);
CREATE INDEX idx_payments_order ON payments (order_id);
CREATE INDEX idx_customers_state ON customers (state);
CREATE INDEX idx_products_category ON products (category);
