import streamlit as st
import pandas as pd
import plotly.express as px

# Ensure every dashboard chart uses a readable light canvas and high-contrast labels.
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = ["#6D9197", "#658B6F", "#2F575D", "#99AEAD", "#28363D", "#C4CDC1"]
from sqlalchemy import text
from modules.db import get_engine
from werkzeug.security import generate_password_hash


def show_chart(fig):
    """Render Plotly charts using the SupplyIQ slate-and-sage palette."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#DEE1DD",
        plot_bgcolor="#DEE1DD",
        font=dict(color="#28363D", family="Arial, sans-serif", size=15),
        title=dict(font=dict(color="#2F575D", size=20, family="Arial, sans-serif")),
        legend=dict(font=dict(color="#28363D", size=15, family="Arial, sans-serif"), title=dict(font=dict(color="#28363D", size=15, family="Arial, sans-serif"))),
        margin=dict(l=28, r=24, t=62, b=28),
        colorway=["#6D9197", "#658B6F", "#2F575D", "#99AEAD", "#28363D", "#C4CDC1"],
    )
    fig.update_xaxes(title_font=dict(color="#2F575D", size=14), tickfont=dict(color="#28363D", size=13),
                     gridcolor="#C4CDC1", zerolinecolor="#99AEAD", automargin=True)
    fig.update_yaxes(title_font=dict(color="#2F575D", size=14), tickfont=dict(color="#28363D", size=13),
                     gridcolor="#C4CDC1", zerolinecolor="#99AEAD", automargin=True)
    st.plotly_chart(fig, use_container_width=True)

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
    if st.button("Refresh latest data", key="operations_refresh"):
        st.rerun()
    st.caption("Use Refresh latest data to load customer orders placed in other active sessions.")
    products = query_df("""SELECT p.id,p.sku,p.name,p.category,p.unit_price,p.reorder_level,
        COALESCE(SUM(i.quantity),0) AS stock
        FROM products p LEFT JOIN inventory i ON i.product_id=p.id
        GROUP BY p.id,p.sku,p.name,p.category,p.unit_price,p.reorder_level ORDER BY p.name""")
    suppliers = query_df("SELECT * FROM suppliers ORDER BY name")
    low_stock = products[products.stock <= products.reorder_level] if not products.empty else products
    orders = query_df("""SELECT o.id,o.order_status,o.order_total,o.created_at,o.expected_delivery_date,
        u.full_name AS customer_name FROM customer_orders o
        JOIN users u ON u.id=o.customer_id ORDER BY o.created_at DESC""")
    purchase_orders = query_df("""SELECT po.id,po.po_number,po.status,po.expected_date,po.total_amount,
        s.name AS supplier_name FROM purchase_orders po JOIN suppliers s ON s.id=po.supplier_id
        ORDER BY po.created_at DESC""")
    a,b,c,d = st.columns(4)
    a.metric("Products",len(products)); b.metric("Suppliers",len(suppliers))
    c.metric("Low-stock items",len(low_stock)); d.metric("Customer orders",len(orders))

    product_tab,supplier_tab,stock_tab,replenish_tab,order_tab = st.tabs(
        ["Add product","Suppliers","Inventory","Replenishment orders","Customer orders"])
    with product_tab:
        with st.form("add_product_form",clear_on_submit=True):
            sku=st.text_input("SKU"); name=st.text_input("Product name"); category=st.text_input("Category")
            price=st.number_input("Unit price (₹)",min_value=0.0,step=10.0)
            reorder=st.number_input("Reorder level",min_value=0,step=1)
            qty=st.number_input("Opening stock",min_value=0,step=1)
            warehouse=st.text_input("Warehouse",value="Main Warehouse")
            save=st.form_submit_button("Save product")
        if save:
            if not sku.strip() or not name.strip(): st.error("SKU and product name are required.")
            else:
                try:
                    with get_engine().begin() as conn:
                        pid=conn.execute(text("""INSERT INTO products (sku,name,category,unit_price,reorder_level)
                            VALUES (:sku,:name,:category,:price,:reorder)"""),
                            {"sku":sku.strip(),"name":name.strip(),"category":category.strip(),"price":price,"reorder":int(reorder)}).lastrowid
                        conn.execute(text("""INSERT INTO inventory (product_id,warehouse,quantity)
                            VALUES (:pid,:warehouse,:qty)"""),{"pid":pid,"warehouse":warehouse.strip() or "Main Warehouse","qty":int(qty)})
                    st.success("Product saved."); st.rerun()
                except Exception: st.error("Could not save product. Check whether the SKU already exists.")
    with supplier_tab:
        st.markdown("#### Registered suppliers")
        if suppliers.empty: st.info("No suppliers registered yet.")
        else:
            st.dataframe(suppliers[["name","contact_email","phone","city","lead_time_days","rating"]],use_container_width=True,hide_index=True)
        st.divider(); st.markdown("#### Add supplier")
        with st.form("add_supplier_form",clear_on_submit=True):
            sn=st.text_input("Supplier name"); se=st.text_input("Contact email")
            sp=st.text_input("Phone"); city=st.text_input("City")
            lead=st.number_input("Lead time (days)",min_value=0,step=1)
            save_supplier=st.form_submit_button("Save supplier")
        if save_supplier:
            if not sn.strip(): st.error("Supplier name is required.")
            else:
                with get_engine().begin() as conn:
                    conn.execute(text("""INSERT INTO suppliers (name,contact_email,phone,city,lead_time_days)
                        VALUES (:name,:email,:phone,:city,:lead)"""),
                        {"name":sn.strip(),"email":se.strip(),"phone":sp.strip(),"city":city.strip(),"lead":int(lead)})
                st.success("Supplier added."); st.rerun()
    with stock_tab:
        st.markdown("#### Current stock levels")
        if products.empty: st.info("Add products to start inventory tracking.")
        else:
            st.dataframe(products,use_container_width=True,hide_index=True)
            st.markdown("#### Adjust warehouse stock")
            pmap={f"{r.sku} — {r.name}":int(r.id) for r in products.itertuples()}
            chosen=st.selectbox("Product to adjust",list(pmap),key="adjust_product")
            wh=st.text_input("Warehouse",value="Main Warehouse",key="adjust_warehouse")
            qty=st.number_input("Set available quantity",min_value=0,step=1,key="adjust_qty")
            if st.button("Save stock adjustment"):
                with get_engine().begin() as conn:
                    exists=conn.execute(text("SELECT id FROM inventory WHERE product_id=:p AND warehouse=:w"),
                        {"p":pmap[chosen],"w":wh.strip() or "Main Warehouse"}).scalar()
                    if exists: conn.execute(text("UPDATE inventory SET quantity=:q WHERE id=:id"),{"q":int(qty),"id":exists})
                    else: conn.execute(text("INSERT INTO inventory (product_id,warehouse,quantity) VALUES (:p,:w,:q)"),
                        {"p":pmap[chosen],"w":wh.strip() or "Main Warehouse","q":int(qty)})
                st.success("Stock updated."); st.rerun()
            if not low_stock.empty:
                st.warning("Reorder required: "+", ".join(low_stock.name.astype(str).tolist()))
    with replenish_tab:
        st.markdown("#### Low-stock replenishment")
        if low_stock.empty: st.success("No products are currently at or below their reorder level.")
        else: st.dataframe(low_stock[["sku","name","stock","reorder_level","unit_price"]],use_container_width=True,hide_index=True)
        if suppliers.empty: st.warning("Add a supplier before creating a replenishment order.")
        elif not products.empty:
            st.markdown("#### Create purchase order")
            pchoices={f"{r.sku} — {r.name} (stock {int(r.stock)}, reorder at {int(r.reorder_level)})":r for r in (low_stock.itertuples() if not low_stock.empty else products.itertuples())}
            with st.form("create_replenishment_po",clear_on_submit=True):
                pchoice=st.selectbox("Product",list(pchoices))
                supplier_map={f"{r.name} · {int(r.lead_time_days or 0)} day lead time":r for r in suppliers.itertuples()}
                schoice=st.selectbox("Supplier",list(supplier_map))
                po_qty=st.number_input("Quantity to order",min_value=1,value=20,step=1)
                unit_cost=st.number_input("Estimated unit cost (₹)",min_value=0.0,value=float(pchoices[pchoice].unit_price),step=10.0)
                submit_po=st.form_submit_button("Place replenishment order")
            if submit_po:
                prod=pchoices[pchoice]; sup=supplier_map[schoice]
                eta=pd.Timestamp.today().date()+pd.Timedelta(days=int(sup.lead_time_days or 0))
                with get_engine().begin() as conn:
                    po_no=f"PO-{pd.Timestamp.now().strftime('%y%m%d%H%M%S')}"
                    poid=conn.execute(text("""INSERT INTO purchase_orders
                        (supplier_id,po_number,status,expected_date,total_amount)
                        VALUES (:sid,:po,'Ordered',:eta,:total)"""),
                        {"sid":int(sup.id),"po":po_no,"eta":eta,"total":float(unit_cost)*int(po_qty)}).lastrowid
                    conn.execute(text("""INSERT INTO purchase_order_items
                        (purchase_order_id,product_id,quantity,unit_cost)
                        VALUES (:po,:pid,:qty,:cost)"""),
                        {"po":poid,"pid":int(prod.id),"qty":int(po_qty),"cost":float(unit_cost)})
                st.success(f"{po_no} placed with {sup.name}. Expected delivery: {eta}.")
                st.rerun()
        st.divider(); st.markdown("#### Purchase order tracking")
        if purchase_orders.empty: st.info("No replenishment orders placed yet.")
        else:
            st.dataframe(purchase_orders,use_container_width=True,hide_index=True)
            po_map={f"{r.po_number} · {r.supplier_name} · {r.status}":r for r in purchase_orders.itertuples()}
            selected_po=st.selectbox("Select purchase order",list(po_map),key="po_status_select")
            po=po_map[selected_po]
            new_po_status=st.selectbox("Update purchase order status",["Ordered","In Transit","Received","Cancelled"],index=["Ordered","In Transit","Received","Cancelled"].index(po.status) if po.status in ["Ordered","In Transit","Received","Cancelled"] else 0)
            if st.button("Save purchase order update"):
                with get_engine().begin() as conn:
                    previous=conn.execute(text("SELECT status FROM purchase_orders WHERE id=:id FOR UPDATE"),{"id":int(po.id)}).scalar()
                    if new_po_status=="Received" and previous!="Received":
                        lines=conn.execute(text("SELECT product_id,quantity FROM purchase_order_items WHERE purchase_order_id=:id"),{"id":int(po.id)}).fetchall()
                        for line in lines:
                            stockrow=conn.execute(text("SELECT id FROM inventory WHERE product_id=:pid ORDER BY id LIMIT 1"),{"pid":line[0]}).scalar()
                            if stockrow: conn.execute(text("UPDATE inventory SET quantity=quantity+:qty WHERE id=:id"),{"qty":line[1],"id":stockrow})
                            else: conn.execute(text("INSERT INTO inventory (product_id,warehouse,quantity) VALUES (:pid,'Main Warehouse',:qty)"),{"pid":line[0],"qty":line[1]})
                    conn.execute(text("UPDATE purchase_orders SET status=:status WHERE id=:id"),{"status":new_po_status,"id":int(po.id)})
                st.success("Purchase order status updated. Stock is increased when an order is marked Received."); st.rerun()
    with order_tab:
        st.markdown("#### Customer orders and delivery updates")
        if orders.empty: st.info("No customer orders have been placed.")
        else:
            st.dataframe(orders,use_container_width=True,hide_index=True)
            omap={f"Order #{int(r.id)} · {r.customer_name} · {r.order_status}":r for r in orders.itertuples()}
            selected=st.selectbox("Select customer order",list(omap),key="customer_order_select")
            order=omap[selected]
            statuses=["Placed","Processing","Dispatched","Delivered","Cancelled"]
            status=st.selectbox("New order status",statuses,index=statuses.index(order.order_status) if order.order_status in statuses else 0)
            default_eta=order.expected_delivery_date.date() if pd.notna(order.expected_delivery_date) and hasattr(order.expected_delivery_date,"date") else (pd.Timestamp.today()+pd.Timedelta(days=3)).date()
            eta=st.date_input("Expected delivery date",value=default_eta,key=f"eta_{int(order.id)}")
            if st.button("Update customer order"):
                with get_engine().begin() as conn:
                    conn.execute(text("""UPDATE customer_orders SET order_status=:status,
                        expected_delivery_date=:eta,status_updated_at=CURRENT_TIMESTAMP WHERE id=:id"""),
                        {"status":status,"eta":eta,"id":int(order.id)})
                st.success("Customer order and delivery estimate updated."); st.rerun()


def render_analytics():
    st.subheader("Supply-chain analytics")
    if st.button("Refresh latest data", key="analytics_refresh"):
        st.rerun()
    st.caption("Use Refresh latest data to load customer orders placed in other active sessions.")
    products=query_df("""SELECT p.id,p.name,p.category,p.reorder_level,COALESCE(SUM(i.quantity),0) stock
        FROM products p LEFT JOIN inventory i ON i.product_id=p.id
        GROUP BY p.id,p.name,p.category,p.reorder_level ORDER BY p.name""")
    orders=query_df("SELECT id,order_status,order_total,created_at FROM customer_orders ORDER BY created_at")
    suppliers=query_df("SELECT name,lead_time_days,rating FROM suppliers")
    customers=int(query_df("SELECT COUNT(*) n FROM users WHERE role='customer'").iloc[0]["n"])
    low=products[products.stock<=products.reorder_level] if not products.empty else products
    revenue=float(orders.order_total.sum()) if not orders.empty else 0
    k1,k2,k3,k4=st.columns(4)
    k1.metric("Customers",customers); k2.metric("Products",len(products))
    k3.metric("Low-stock SKUs",len(low)); k4.metric("Customer order value",f"₹{revenue:,.0f}")
    st.caption("Explore each chart by hovering, zooming, selecting legend categories and using the chart toolbar.")
    if not products.empty:
        c1,c2=st.columns(2)
        with c1:
            fig=px.bar(products.sort_values("stock"),x="name",y="stock",color="category",title="1. Available inventory by product",hover_data=["reorder_level"])
            fig.add_hline(y=0,line_dash="dot"); show_chart(fig)
            if not low.empty: st.info(f"Insight: {len(low)} of {len(products)} products are at or below their reorder point. Prioritise replenishment for {', '.join(low.name.head(3))}.")
            else: st.success("Insight: All products are currently above their reorder points.")
        with c2:
            health=products.assign(stock_health=products.apply(lambda r:"Reorder now" if r.stock<=r.reorder_level else "Healthy",axis=1)).groupby("stock_health").size().reset_index(name="products")
            fig=px.pie(health,names="stock_health",values="products",hole=.5,title="2. Inventory health split")
            show_chart(fig)
            st.info(f"Insight: {len(low)} SKUs need attention; review reorder quantities and supplier lead times to reduce stockout risk.")
    if not orders.empty:
        orders["created_at"]=pd.to_datetime(orders["created_at"])
        trend=orders.groupby(orders.created_at.dt.to_period("M").astype(str)).agg(orders=("id","count"),revenue=("order_total","sum")).reset_index(names="month")
        c3,c4=st.columns(2)
        with c3:
            fig=px.line(trend,x="month",y="orders",markers=True,title="3. Monthly customer order volume")
            show_chart(fig)
            peak=trend.loc[trend.orders.idxmax()]
            st.info(f"Insight: The busiest month in this dataset is {peak.month} with {int(peak.orders)} orders. Use this pattern when planning inventory.")
        with c4:
            fig=px.area(trend,x="month",y="revenue",title="4. Monthly order value trend")
            show_chart(fig)
            st.info(f"Insight: Recorded customer order value is ₹{revenue:,.2f}. Compare monthly peaks with stock availability before promotions.")
        status_counts=orders.groupby("order_status").size().reset_index(name="orders")
        fig=px.pie(status_counts,names="order_status",values="orders",hole=.45,title="5. Customer order status mix")
        show_chart(fig)
        delayed=orders[orders.order_status.isin(["Placed","Processing","Dispatched"])]
        st.info(f"Insight: {len(delayed)} orders remain in progress. Keep expected delivery dates current so customers can plan around dispatch.")
    else: st.info("Order trend charts will populate after customers place orders.")
    if not suppliers.empty:
        fig=px.bar(suppliers.sort_values("lead_time_days"),x="name",y="lead_time_days",color="rating",title="6. Supplier lead-time comparison",hover_data=["rating"])
        show_chart(fig)
        fastest=suppliers.loc[suppliers.lead_time_days.idxmin()]
        st.info(f"Insight: {fastest['name']} has the shortest recorded lead time ({int(fastest.lead_time_days)} days). Consider lead time as well as rating when selecting a replenishment partner.")
    else: st.info("Supplier comparison will appear after suppliers are registered.")


def render_customer(user):
    st.subheader("Customer workspace")
    st.write(f"Company: **{user.get('company_name') or 'Not provided'}**")
    if st.button("Refresh latest updates",key="customer_refresh"): st.rerun()
    products=query_df("""SELECT p.id,p.sku,p.name,p.category,p.unit_price,
        COALESCE(SUM(i.quantity),0) stock
        FROM products p LEFT JOIN inventory i ON i.product_id=p.id
        GROUP BY p.id,p.sku,p.name,p.category,p.unit_price ORDER BY p.name""")
    orders=query_df("""SELECT o.id,o.order_status,o.order_total,o.created_at,o.expected_delivery_date,
        o.status_updated_at,GROUP_CONCAT(CONCAT(p.name,' × ',oi.quantity) SEPARATOR ', ') AS items
        FROM customer_orders o LEFT JOIN customer_order_items oi ON oi.order_id=o.id
        LEFT JOIN products p ON p.id=oi.product_id
        WHERE o.customer_id=:uid GROUP BY o.id,o.order_status,o.order_total,o.created_at,
        o.expected_delivery_date,o.status_updated_at ORDER BY o.created_at DESC""",{"uid":user["id"]})
    x,y=st.columns(2); x.metric("Available products",len(products)); y.metric("Your orders",len(orders))
    catalogue,history=st.tabs(["Product catalogue","My orders & delivery tracking"])
    with catalogue:
        available=products[products.stock>0] if not products.empty else products
        if available.empty: st.info("No products are currently available.")
        else:
            st.dataframe(available[["sku","name","category","unit_price","stock"]],use_container_width=True,hide_index=True)
            opts={f"{r.sku} — {r.name} (₹{float(r.unit_price):,.2f})":r for r in available.itertuples()}
            chosen=st.selectbox("Choose product",list(opts)); quantity=st.number_input("Quantity",min_value=1,max_value=10000,value=1,step=1)
           
            if st.button("Place customer order", type="primary"):
                item = opts[chosen]
                order_placed = False

                with get_engine().begin() as conn:
                    changed = conn.execute(
                        text("""UPDATE inventory SET quantity=quantity-:qty
                            WHERE product_id=:pid AND quantity>=:qty
                            ORDER BY id LIMIT 1"""),
                        {"qty": int(quantity), "pid": int(item.id)}
                    )

                    if changed.rowcount > 0:
                        oid = conn.execute(
                            text("""INSERT INTO customer_orders
                                (customer_id, order_status, order_total)
                                VALUES (:uid, 'Placed', :total)"""),
                            {
                                "uid": user["id"],
                                "total": float(item.unit_price) * int(quantity)
                            }
                        ).lastrowid

                        conn.execute(
                            text("""INSERT INTO customer_order_items
                                (order_id, product_id, quantity, unit_price)
                                VALUES (:oid, :pid, :qty, :price)"""),
                            {
                                "oid": oid,
                                "pid": int(item.id),
                                "qty": int(quantity),
                                "price": float(item.unit_price)
                            }
                        )
                        order_placed = True

                # Transaction has committed before rerunning
                if order_placed:
                    st.success(f"Order #{oid} placed successfully!")
                    st.rerun()
                else:
                    st.error("Insufficient stock. Refresh the catalogue and try again.")

    with history:
        if orders.empty: st.info("You have not placed any orders yet.")
        else:
            st.dataframe(orders[["id","items","order_status","order_total","created_at","expected_delivery_date","status_updated_at"]],use_container_width=True,hide_index=True)
            for row in orders.itertuples():
                with st.container(border=True):
                    st.markdown(f"**Order #{row.id}** · {row.order_status}")
                    st.write(f"Items: {row.items or 'Order details unavailable'}")
                    st.write(f"Expected delivery: {row.expected_delivery_date if pd.notna(row.expected_delivery_date) else 'Not yet estimated'}")
                    if row.status_updated_at is not None and pd.notna(row.status_updated_at):
                        st.caption(f"Last status update: {row.status_updated_at}")
