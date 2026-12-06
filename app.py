import streamlit as st
from modules.auth import login_user, register_customer, logout
from modules.db import init_db, get_engine
from modules.dashboard import render_dashboard

st.set_page_config(page_title="SupplyIQ", page_icon="📦", layout="wide")
init_db()

st.markdown("""
<style>
:root { --supply-primary:#2563eb; --supply-accent:#0d9488; }
.stApp { background: linear-gradient(135deg,#f4f7ff 0%,#eefaf8 55%,#fff7ed 100%); color:#172554; }
[data-testid="stHeader"] { background:rgba(244,247,255,.88); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#102a56 0%,#164e63 100%); }
[data-testid="stSidebar"] * { color:#f8fafc !important; }
h1,h2,h3 { color:#17356b; font-weight:750; }
[data-testid="stMetric"] { background:linear-gradient(135deg,#ffffff,#eaf2ff); border:1px solid #d7e5ff; padding:16px; border-radius:16px; box-shadow:0 4px 16px rgba(37,99,235,.07); }
.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] { background:#e5eefc; border-radius:10px 10px 0 0; padding:10px 16px; }
.stTabs [aria-selected="true"] { background:#2563eb !important; color:white !important; }
.stButton>button, [data-testid="stFormSubmitButton"] button { background:linear-gradient(90deg,#2563eb,#0d9488); color:white; border:0; border-radius:10px; font-weight:650; }
.stButton>button:hover, [data-testid="stFormSubmitButton"] button:hover { border:0; color:white; filter:brightness(1.08); }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #dbeafe; border-radius:12px; overflow:hidden; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(255,255,255,.82); border-color:#dbeafe; border-radius:16px; }
</style>
""", unsafe_allow_html=True)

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
