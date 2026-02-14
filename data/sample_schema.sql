-- Sample E-commerce Database Schema
-- This schema represents a simple online store with customers, orders, and products

-- Customers table
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    country VARCHAR(50),
    city VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Products table
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders table
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    total_amount DECIMAL(10, 2) NOT NULL,
    shipping_address TEXT,
    CONSTRAINT valid_status CHECK (status IN ('pending', 'processing', 'shipped', 'delivered', 'cancelled'))
);

-- Order items (junction table)
CREATE TABLE order_items (
    item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL
);

-- Product reviews
CREATE TABLE reviews (
    review_id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id, customer_id)  -- One review per customer per product
);

-- Create indexes for common queries
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_reviews_product ON reviews(product_id);
CREATE INDEX idx_reviews_customer ON reviews(customer_id);
CREATE INDEX idx_products_category ON products(category);

-- Sample data for testing
-- Insert sample customers
INSERT INTO customers (email, first_name, last_name, phone, country, city, created_at) VALUES
('john.doe@email.com', 'John', 'Doe', '555-0101', 'USA', 'New York', '2024-01-15 10:30:00'),
('jane.smith@email.com', 'Jane', 'Smith', '555-0102', 'USA', 'Los Angeles', '2024-02-20 14:20:00'),
('bob.jones@email.com', 'Bob', 'Jones', '555-0103', 'Canada', 'Toronto', '2024-03-10 09:15:00'),
('alice.williams@email.com', 'Alice', 'Williams', '555-0104', 'UK', 'London', '2024-04-05 16:45:00'),
('charlie.brown@email.com', 'Charlie', 'Brown', '555-0105', 'USA', 'Chicago', '2024-05-12 11:30:00');

-- Insert sample products
INSERT INTO products (name, description, category, price, stock_quantity) VALUES
('Wireless Mouse', 'Ergonomic wireless mouse with USB receiver', 'Electronics', 29.99, 150),
('Mechanical Keyboard', 'RGB mechanical gaming keyboard', 'Electronics', 89.99, 75),
('USB-C Cable', '6ft braided USB-C charging cable', 'Accessories', 12.99, 300),
('Laptop Stand', 'Adjustable aluminum laptop stand', 'Accessories', 49.99, 100),
('Noise-Cancelling Headphones', 'Premium wireless headphones', 'Electronics', 199.99, 50),
('Phone Case', 'Protective silicone phone case', 'Accessories', 15.99, 200),
('Portable Charger', '20000mAh power bank', 'Electronics', 39.99, 120),
('Screen Protector', 'Tempered glass screen protector', 'Accessories', 9.99, 250),
('Bluetooth Speaker', 'Waterproof portable speaker', 'Electronics', 69.99, 80),
('Desk Lamp', 'LED desk lamp with USB port', 'Home', 34.99, 90);

-- Insert sample orders
INSERT INTO orders (customer_id, order_date, status, total_amount, shipping_address) VALUES
(1, '2024-06-01 10:00:00', 'delivered', 119.98, '123 Main St, New York, NY 10001'),
(2, '2024-06-05 14:30:00', 'delivered', 62.98, '456 Oak Ave, Los Angeles, CA 90001'),
(1, '2024-06-10 09:15:00', 'shipped', 249.98, '123 Main St, New York, NY 10001'),
(3, '2024-06-15 16:45:00', 'processing', 89.99, '789 Maple Rd, Toronto, ON M5H 2N2'),
(4, '2024-06-20 11:20:00', 'delivered', 149.97, '321 Elm St, London, UK SW1A 1AA'),
(5, '2024-06-25 13:00:00', 'pending', 75.97, '654 Pine Ln, Chicago, IL 60601'),
(2, '2024-07-01 15:30:00', 'delivered', 199.99, '456 Oak Ave, Los Angeles, CA 90001'),
(1, '2024-07-05 10:45:00', 'cancelled', 49.99, '123 Main St, New York, NY 10001');

-- Insert sample order items
INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal) VALUES
(1, 1, 2, 29.99, 59.98),
(1, 3, 2, 12.99, 25.98),
(1, 8, 3, 9.99, 29.97),
(2, 4, 1, 49.99, 49.99),
(2, 6, 1, 15.99, 15.99),
(3, 5, 1, 199.99, 199.99),
(3, 7, 1, 39.99, 39.99),
(4, 2, 1, 89.99, 89.99),
(5, 9, 1, 69.99, 69.99),
(5, 10, 2, 34.99, 69.98),
(6, 1, 1, 29.99, 29.99),
(6, 3, 1, 12.99, 12.99),
(6, 6, 2, 15.99, 31.98),
(7, 5, 1, 199.99, 199.99),
(8, 4, 1, 49.99, 49.99);

-- Insert sample reviews
INSERT INTO reviews (product_id, customer_id, rating, review_text, created_at) VALUES
(1, 1, 5, 'Great mouse! Very comfortable to use.', '2024-06-05 14:20:00'),
(1, 2, 4, 'Good quality, but a bit pricey.', '2024-06-08 10:15:00'),
(2, 3, 5, 'Best keyboard I have ever owned!', '2024-06-18 16:30:00'),
(5, 4, 5, 'Amazing sound quality and comfort.', '2024-06-23 11:45:00'),
(5, 2, 5, 'Worth every penny. Excellent noise cancellation.', '2024-07-03 09:20:00'),
(9, 5, 4, 'Good speaker, but battery life could be better.', '2024-06-28 15:10:00');
