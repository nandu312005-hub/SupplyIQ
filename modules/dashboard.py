import streamlit as st
import pandas as pd
from sqlalchemy import text
from modules.db import get_engine

ROLE_LABELS = {
    "super_admin": "Super Admin",
    "operations_admin": "Operations Admin",
    "analytics_admin": "Analytics Admin",
    "customer": "Customer"
}

def render_dashboard(user):
    role = user["role"]
    st.title(f"Welcome, {user['full_name'].split()[0]} 👋")
    st.caption(f"{ROLE_LABELS[role]} workspace · SupplyIQ")
    if role == "super_admin":
        render_super_admin()
    elif role == "operations_admin":
        render_operations()
    elif role == "analytics_admin":
        render_analytics()
    else:
        render_customer(user)

def render_super_admin():
    st.subheader("Platform administration")
    engine = get_engine()
    with engine.connect() as conn:
        users = pd.read_sql(text("SELECT id, company_name, full_name, email, role, is_active, created_at FROM users ORDER BY created_at DESC"), conn)
    a,b,c = st.columns(3)
    a.metric("Registered users", len(users))
    b.metric("Customers", int((users.role == "customer").sum()) if not users.empty else 0)
    c.metric("Admin accounts", int((users.role != "customer").sum()) if not users.empty else 0)
    st.markdown("### User directory")
    st.dataframe(users, use_container_width=True, hide_index=True)
    st.info("Admin accounts should be provisioned by the platform owner using the secure setup script. Customer self-registration cannot create administrator privileges.")

def render_operations():
    st.subheader("Operations control centre")
    st.write("Monitor inventory, suppliers, procurement and customer orders.")
    a,b,c = st.columns(3)
    a.metric("Products", "—")
    b.metric("Low-stock items", "—")
    c.metric("Open orders", "—")
    st.info("Inventory, supplier and order management modules are the next implementation milestone.")

def render_analytics():
    st.subheader("Supply-chain performance")
    st.write("Analytics workspace for operational KPIs, trends and risk indicators.")
    st.info("Connect operational records to unlock live KPIs, supplier scorecards and demand forecasting.")

def render_customer(user):
    st.subheader("Customer workspace")
    st.write(f"Company: **{user.get('company_name') or 'Not provided'}**")
    engine = get_engine()
    with engine.connect() as conn:
        orders = pd.read_sql(text("SELECT id, order_status, order_total, created_at FROM customer_orders WHERE customer_id=:uid ORDER BY created_at DESC"),
                             conn, params={"uid": user["id"]})
    st.metric("Your orders", len(orders))
    st.markdown("### Your order history")
    if orders.empty:
        st.info("You have no orders yet. Order placement will be available in the next release.")
    else:
        st.dataframe(orders, use_container_width=True, hide_index=True)
