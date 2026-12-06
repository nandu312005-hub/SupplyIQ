import streamlit as st
from modules.auth import login_user, register_customer, logout
from modules.db import init_db, get_engine
from modules.dashboard import render_dashboard

st.set_page_config(page_title="SupplyIQ", page_icon="📦", layout="wide")
init_db()

if "user" not in st.session_state:
    st.session_state.user = None

def login_view():
    st.markdown("<h1 style='text-align:center;color:#16324F'>📦 SupplyIQ</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:#64748b'>Smart Supply Chain Management Platform</p>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.2, 1])
    with center:
        tab_login, tab_register = st.tabs(["Sign in", "Create customer account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", use_container_width=True)
            if submitted:
                user = login_user(email, password)
                if user:
                    st.session_state.user = user
                    st.rerun()
                st.error("Invalid email or password, or account is inactive.")
        with tab_register:
            with st.form("register_form"):
                company = st.text_input("Company name")
                name = st.text_input("Contact person")
                email = st.text_input("Business email", key="reg_email")
                phone = st.text_input("Phone number")
                business_type = st.selectbox("Business type", ["Retailer", "Manufacturer", "Distributor", "Wholesaler", "Other"])
                password = st.text_input("Create password", type="password", key="reg_password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", use_container_width=True)
            if submitted:
                if password != confirm:
                    st.error("Passwords do not match.")
                elif len(password) < 10:
                    st.error("Use a password with at least 10 characters.")
                else:
                    ok, message = register_customer(company, name, email, phone, business_type, password)
                    (st.success if ok else st.error)(message)

def main_view():
    user = st.session_state.user
    with st.sidebar:
        st.markdown("## 📦 SupplyIQ")
        st.caption("Supply Chain Intelligence")
        st.write(f"**{user['full_name']}**")
        st.caption(user["role"].replace("_", " ").title())
        st.divider()
        if st.button("Sign out", use_container_width=True):
            logout()
            st.rerun()
    render_dashboard(user)

if st.session_state.user is None:
    login_view()
else:
    main_view()
