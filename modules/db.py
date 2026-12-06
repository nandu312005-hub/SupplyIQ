import os
import streamlit as st
from sqlalchemy import create_engine, text

def get_engine():
    url = st.secrets.get("DATABASE_URL", os.getenv("DATABASE_URL", ""))
    if not url:
        st.error("Database is not configured. Add DATABASE_URL to .streamlit/secrets.toml.")
        st.stop()
    return create_engine(url, pool_pre_ping=True, future=True)

def init_db():
    engine = get_engine()
    statements = [
        """CREATE TABLE IF NOT EXISTS users (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            company_name VARCHAR(180),
            full_name VARCHAR(120) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            phone VARCHAR(40),
            business_type VARCHAR(50),
            password_hash VARCHAR(255) NOT NULL,
            role ENUM('super_admin','operations_admin','analytics_admin','customer') NOT NULL DEFAULT 'customer',
            is_active BOOLEAN NOT NULL DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS suppliers (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(180) NOT NULL,
            contact_email VARCHAR(255),
            city VARCHAR(100),
            lead_time_days INT DEFAULT 0,
            rating DECIMAL(3,2) DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS products (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            sku VARCHAR(80) NOT NULL UNIQUE,
            name VARCHAR(180) NOT NULL,
            category VARCHAR(100),
            unit_price DECIMAL(12,2) DEFAULT 0,
            reorder_level INT DEFAULT 0
        )""",
        """CREATE TABLE IF NOT EXISTS inventory (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            product_id BIGINT NOT NULL,
            warehouse VARCHAR(120) NOT NULL,
            quantity INT NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )""",
        """CREATE TABLE IF NOT EXISTS customer_orders (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            customer_id BIGINT NOT NULL,
            order_status VARCHAR(40) NOT NULL DEFAULT 'Placed',
            order_total DECIMAL(12,2) NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(id)
        )"""
    ]
    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))
