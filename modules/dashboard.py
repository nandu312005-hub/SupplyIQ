import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text
from modules.db import get_engine
from werkzeug.security import generate_password_hash

ROLE_LABELS = {
    "super_admin": "Super Admin",
    "operations_admin": "Operations Admin",
    "analytics_admin": "Analytics Admin",
    "customer": "Customer"
}

def query_df(sql, params=None):
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})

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
    st.subheader("Super Admin control centre")
    platform_tab, inventory_tab, analytics_tab = st.tabs(
        ["Platform administration", "Inventory management", "Analytics dashboard"]
    )
    with platform_tab:
        render_super_admin_platform()
    with inventory_tab:
        render_operations()
    with analytics_tab:
        render_analytics()


def render_super_admin_platform():
    st.subheader("Platform administration")
    users = query_df("SELECT id, company_name, full_name, email, role, is_active, created_at FROM users ORDER BY created_at DESC")
    a, b, c, d = st.columns(4)
    a.metric("Registered users", len(users))
    b.metric("Customers", int((users.role == "customer").sum()) if not users.empty else 0)
    c.metric("Admin accounts", int((users.role != "customer").sum()) if not users.empty else 0)
    d.metric("Active accounts", int((users.is_active == 1).sum()) if not users.empty else 0)

    create_tab, directory_tab = st.tabs(["Create admin account", "User directory"])
    with create_tab:
        st.markdown("#### Provision an administrator")
        with st.form("create_admin_form", clear_on_submit=True):
            name = st.text_input("Full name")
            email = st.text_input("Work email")
            role = st.selectbox("Admin role", ["operations_admin", "analytics_admin"],
                                format_func=lambda x: ROLE_LABELS[x])
            password = st.text_input("Temporary password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create admin", use_container_width=True)
        if submitted:
            if not all([name.strip(), email.strip(), password]):
                st.error("Complete all fields.")
            elif len(password) < 12:
                st.error("Use at least 12 characters for the temporary password.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                try:
                    with get_engine().begin() as conn:
                        conn.execute(text("""INSERT INTO users
                            (full_name,email,password_hash,role,is_active)
                            VALUES (:name,:email,:password_hash,:role,1)"""),
                            {"name": name.strip(), "email": email.strip().lower(),
                             "password_hash": generate_password_hash(password), "role": role})
                    st.success(f"{ROLE_LABELS[role]} account created.")
                    st.rerun()
                except Exception as exc:
                    if "Duplicate" in str(exc) or "unique" in str(exc).lower():
                        st.error("An account with that email already exists.")
                    else:
                        st.error("Could not create the account. Check the database connection.")

    with directory_tab:
        st.markdown("#### User directory")
        if not users.empty:
            st.dataframe(users, use_container_width=True, hide_index=True)
            st.markdown("#### Activate or deactivate an account")
            choices = {f"{r.full_name} · {r.email} · {r.role}": int(r.id)
                       for r in users.itertuples() if r.role != "super_admin"}
            if choices:
                selected_label = st.selectbox("Select account", list(choices))
                selected_id = choices[selected_label]
                current_active = bool(users.loc[users.id == selected_id, "is_active"].iloc[0])
                new_state = st.toggle("Account active", value=current_active, key=f"active_{selected_id}")
                if st.button("Save account status"):
                    with get_engine().begin() as conn:
                        conn.execute(text("UPDATE users SET is_active=:active WHERE id=:id AND role <> 'super_admin'"),
                                     {"active": int(new_state), "id": selected_id})
                    st.success("Account status updated.")
                    st.rerun()
        else:
            st.info("No users registered yet.")

def render_operations():
    st.subheader("Operations control centre")
    products = query_df("""SELECT p.id,p.sku,p.name,p.category,p.unit_price,p.reorder_level,
        COALESCE(SUM(i.quantity),0) AS stock
        FROM products p LEFT JOIN inventory i ON i.product_id=p.id
        GROUP BY p.id,p.sku,p.name,p.category,p.unit_price,p.reorder_level ORDER BY p.name""")
    suppliers = query_df("SELECT * FROM suppliers ORDER BY name")
    orders = query_df("SELECT * FROM customer_orders ORDER BY created_at DESC")
    low_stock = products[products.stock <= products.reorder_level] if not products.empty else products
    a,b,c,d = st.columns(4)
    a.metric("Products", len(products))
    b.metric("Suppliers", len(suppliers))
    c.metric("Low-stock items", len(low_stock))
    d.metric("Customer orders", len(orders))

    inventory_tab, supplier_tab, stock_tab, order_tab = st.tabs(
        ["Add product", "Add supplier", "Inventory", "Customer orders"])
    with inventory_tab:
        with st.form("add_product_form", clear_on_submit=True):
            sku = st.text_input("SKU")
            name = st.text_input("Product name")
            category = st.text_input("Category")
            price = st.number_input("Unit price (₹)", min_value=0.0, step=10.0)
            reorder = st.number_input("Reorder level", min_value=0, step=1)
            qty = st.number_input("Opening stock", min_value=0, step=1)
            warehouse = st.text_input("Warehouse", value="Main Warehouse")
            save_product = st.form_submit_button("Save product")
        if save_product:
            if not sku.strip() or not name.strip():
                st.error("SKU and product name are required.")
            else:
                try:
                    with get_engine().begin() as conn:
                        product_id = conn.execute(text("""INSERT INTO products
                            (sku,name,category,unit_price,reorder_level)
                            VALUES (:sku,:name,:category,:price,:reorder)"""),
                            {"sku":sku.strip(),"name":name.strip(),"category":category.strip(),
                             "price":price,"reorder":int(reorder)}).lastrowid
                        conn.execute(text("""INSERT INTO inventory (product_id,warehouse,quantity)
                            VALUES (:pid,:warehouse,:qty)"""),
                            {"pid":product_id,"warehouse":warehouse.strip() or "Main Warehouse","qty":int(qty)})
                    st.success("Product and opening stock saved.")
                    st.rerun()
                except Exception as exc:
                    st.error("Could not save product. Check that the SKU is unique.")
    with supplier_tab:
        st.markdown("#### Existing suppliers")
        if suppliers.empty:
            st.info("No suppliers have been added yet.")
        else:
            supplier_view = suppliers[[
                "name", "contact_email", "phone", "city",
                "lead_time_days", "rating"
            ]].copy()
            st.dataframe(supplier_view, use_container_width=True, hide_index=True)
            st.caption(f"{len(suppliers)} supplier(s) currently registered")

        st.divider()
        st.markdown("#### Add a new supplier")
        with st.form("add_supplier_form", clear_on_submit=True):
            supplier_name = st.text_input("Supplier name")
            supplier_email = st.text_input("Contact email")
            supplier_phone = st.text_input("Phone")
            city = st.text_input("City")
            lead = st.number_input("Lead time (days)", min_value=0, step=1)
            save_supplier = st.form_submit_button("Save supplier")
        if save_supplier:
            if not supplier_name.strip():
                st.error("Supplier name is required.")
            else:
                with get_engine().begin() as conn:
                    conn.execute(text("""INSERT INTO suppliers
                        (name,contact_email,phone,city,lead_time_days)
                        VALUES (:name,:email,:phone,:city,:lead)"""),
                        {"name":supplier_name.strip(),"email":supplier_email.strip(),
                         "phone":supplier_phone.strip(),"city":city.strip(),"lead":int(lead)})
                st.success("Supplier saved.")
                st.rerun()
    with stock_tab:
        st.markdown("#### Current inventory")
        if products.empty:
            st.info("Add products to start tracking inventory.")
        else:
            st.dataframe(products, use_container_width=True, hide_index=True)
            st.markdown("#### Update warehouse stock")
            product_options = {f"{r.sku} — {r.name}": int(r.id) for r in products.itertuples()}
            selected_product = st.selectbox("Product", list(product_options))
            warehouse_name = st.text_input("Warehouse name", value="Main Warehouse")
            adjustment = st.number_input("New quantity", min_value=0, step=1)
            if st.button("Save stock quantity"):
                with get_engine().begin() as conn:
                    pid = product_options[selected_product]
                    warehouse = warehouse_name.strip() or "Main Warehouse"
                    existing = conn.execute(text("""SELECT id FROM inventory
                        WHERE product_id=:pid AND warehouse=:warehouse LIMIT 1"""),
                        {"pid":pid,"warehouse":warehouse}).scalar()
                    if existing:
                        conn.execute(text("UPDATE inventory SET quantity=:qty WHERE id=:id"),
                                     {"qty":int(adjustment),"id":existing})
                    else:
                        conn.execute(text("""INSERT INTO inventory (product_id,warehouse,quantity)
                            VALUES (:pid,:warehouse,:qty)"""),
                            {"pid":pid,"warehouse":warehouse,"qty":int(adjustment)})
                st.success("Inventory updated.")
                st.rerun()
            if not low_stock.empty:
                st.warning("Low-stock alert: " + ", ".join(low_stock.name.astype(str).tolist()))
    with order_tab:
        st.markdown("#### Customer orders")
        if orders.empty:
            st.info("No customer orders have been placed.")
        else:
            st.dataframe(orders, use_container_width=True, hide_index=True)
            order_ids = {f"Order #{int(r.id)} · {r.order_status}": int(r.id) for r in orders.itertuples()}
            selected_order = st.selectbox("Update order status", list(order_ids))
            status = st.selectbox("New status", ["Placed","Processing","Dispatched","Delivered","Cancelled"])
            if st.button("Update order"):
                with get_engine().begin() as conn:
                    conn.execute(text("UPDATE customer_orders SET order_status=:status WHERE id=:id"),
                                 {"status":status,"id":order_ids[selected_order]})
                st.success("Order status updated.")
                st.rerun()

def render_analytics():
    st.subheader("Supply-chain performance")
    products = query_df("""SELECT p.name,p.category,p.reorder_level,COALESCE(SUM(i.quantity),0) stock
        FROM products p LEFT JOIN inventory i ON i.product_id=p.id
        GROUP BY p.id,p.name,p.category,p.reorder_level ORDER BY p.name""")
    orders = query_df("SELECT order_status,order_total,created_at FROM customer_orders ORDER BY created_at")
    suppliers = query_df("SELECT name,lead_time_days,rating FROM suppliers")
    customers = query_df("SELECT COUNT(*) AS n FROM users WHERE role='customer'").iloc[0]["n"]
    low = int((products.stock <= products.reorder_level).sum()) if not products.empty else 0
    a,b,c,d = st.columns(4)
    a.metric("Customers", int(customers))
    b.metric("Active products", len(products))
    c.metric("Low-stock SKUs", low)
    d.metric("Total order value", f"₹{orders.order_total.sum():,.2f}" if not orders.empty else "₹0.00")
    left,right = st.columns(2)
    with left:
        st.markdown("#### Inventory by product")
        if not products.empty:
            fig = px.bar(products, x="name", y="stock", color="category", title="Available stock")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Inventory charts will appear after products are added.")
    with right:
        st.markdown("#### Customer order status")
        if not orders.empty:
            counts = orders.groupby("order_status").size().reset_index(name="orders")
            fig = px.pie(counts, names="order_status", values="orders", hole=0.45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Order analytics will appear after customers place orders.")
    st.markdown("#### Supplier lead times")
    if not suppliers.empty:
        st.dataframe(suppliers, use_container_width=True, hide_index=True)
    else:
        st.info("Add suppliers in the Operations workspace to see supplier metrics.")

def render_customer(user):
    st.subheader("Customer workspace")
    st.write(f"Company: **{user.get('company_name') or 'Not provided'}**")
    products = query_df("""SELECT p.id,p.sku,p.name,p.category,p.unit_price,
        COALESCE(SUM(i.quantity),0) stock
        FROM products p LEFT JOIN inventory i ON i.product_id=p.id
        GROUP BY p.id,p.sku,p.name,p.category,p.unit_price ORDER BY p.name""")
    orders = query_df("""SELECT id,order_status,order_total,created_at
        FROM customer_orders WHERE customer_id=:uid ORDER BY created_at DESC""",
        {"uid":user["id"]})
    a,b = st.columns(2)
    a.metric("Available products", len(products))
    b.metric("Your orders", len(orders))
    catalogue_tab, history_tab = st.tabs(["Product catalogue", "My orders"])
    with catalogue_tab:
        if products.empty:
            st.info("The product catalogue is being prepared. Please check back soon.")
        else:
            available = products[products.stock > 0]
            st.dataframe(available[["sku","name","category","unit_price","stock"]],
                         use_container_width=True, hide_index=True)
            if not available.empty:
                options = {f"{r.sku} — {r.name} (₹{float(r.unit_price):,.2f})": r for r in available.itertuples()}
                selected = st.selectbox("Choose product", list(options))
                quantity = st.number_input("Quantity", min_value=1, max_value=10000, value=1, step=1)
                if st.button("Place order", type="primary"):
                    item = options[selected]
                    if int(quantity) > int(item.stock):
                        st.error("Requested quantity exceeds available stock.")
                    else:
                        with get_engine().begin() as conn:
                            order_id = conn.execute(text("""INSERT INTO customer_orders
                                (customer_id,order_status,order_total)
                                VALUES (:uid,'Placed',:total)"""),
                                {"uid":user["id"],"total":float(item.unit_price)*int(quantity)}).lastrowid
                            conn.execute(text("""INSERT INTO customer_order_items
                                (order_id,product_id,quantity,unit_price)
                                VALUES (:oid,:pid,:qty,:price)"""),
                                {"oid":order_id,"pid":int(item.id),"qty":int(quantity),"price":float(item.unit_price)})
                            conn.execute(text("""UPDATE inventory SET quantity=quantity-:qty
                                WHERE product_id=:pid AND quantity>=:qty ORDER BY id LIMIT 1"""),
                                {"qty":int(quantity),"pid":int(item.id)})
                        st.success(f"Order #{order_id} placed successfully.")
                        st.rerun()
    with history_tab:
        if orders.empty:
            st.info("You have no orders yet.")
        else:
            st.dataframe(orders, use_container_width=True, hide_index=True)
