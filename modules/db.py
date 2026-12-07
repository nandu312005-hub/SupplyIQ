import os
import streamlit as st
from sqlalchemy import create_engine, text

@st.cache_resource
def get_engine():
    try:
        url = st.secrets["DATABASE_URL"]
    except Exception:
        url = os.getenv("DATABASE_URL", "")

    if not url:
        st.error("Database is not configured. Add DATABASE_URL to Streamlit Secrets.")
        st.stop()

    return create_engine(
        url,
        connect_args={
            "ssl": {
                "ca": "isrgrootx1.pem"
            }
        },
        pool_pre_ping=True,
        future=True
    )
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
            phone VARCHAR(40),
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
            reorder_level INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS inventory (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            product_id BIGINT NOT NULL,
            warehouse VARCHAR(120) NOT NULL,
            quantity INT NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY uq_product_warehouse (product_id, warehouse),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )""",
        """CREATE TABLE IF NOT EXISTS purchase_orders (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            supplier_id BIGINT NOT NULL,
            po_number VARCHAR(40) NOT NULL UNIQUE,
            status VARCHAR(30) NOT NULL DEFAULT 'Draft',
            expected_date DATE NULL,
            total_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )""",
        """CREATE TABLE IF NOT EXISTS purchase_order_items (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            purchase_order_id BIGINT NOT NULL,
            product_id BIGINT NOT NULL,
            quantity INT NOT NULL,
            unit_cost DECIMAL(12,2) NOT NULL DEFAULT 0,
            FOREIGN KEY (purchase_order_id) REFERENCES purchase_orders(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )""",
        """CREATE TABLE IF NOT EXISTS customer_orders (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            customer_id BIGINT NOT NULL,
            order_status VARCHAR(40) NOT NULL DEFAULT 'Placed',
            order_total DECIMAL(12,2) NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(id)
        )""",
        """CREATE TABLE IF NOT EXISTS customer_order_items (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            order_id BIGINT NOT NULL,
            product_id BIGINT NOT NULL,
            quantity INT NOT NULL,
            unit_price DECIMAL(12,2) NOT NULL,
            FOREIGN KEY (order_id) REFERENCES customer_orders(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )"""
    ]
    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))
        # Additive migrations for existing installations.
        customer_columns = {row[0] for row in conn.execute(text(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'customer_orders'"
        )).fetchall()}
        if "expected_delivery_date" not in customer_columns:
            conn.execute(text("ALTER TABLE customer_orders ADD COLUMN expected_delivery_date DATE NULL"))
        if "status_updated_at" not in customer_columns:
            conn.execute(text("ALTER TABLE customer_orders ADD COLUMN status_updated_at TIMESTAMP NULL"))
