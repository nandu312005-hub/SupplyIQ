import streamlit as st
from modules.auth import login_user, register_customer, logout
from modules.db import init_db, get_engine
from modules.dashboard import render_dashboard

st.set_page_config(page_title="SupplyIQ", page_icon="📦", layout="wide")
init_db()

st.markdown("""
<style>
/* SupplyIQ high-contrast light theme */
.stApp, [data-testid="stAppViewContainer"] { background:linear-gradient(135deg,#f4f8ff 0%,#eefaf7 55%,#fff8ef 100%) !important; color:#172554 !important; }
[data-testid="stHeader"] { background:rgba(244,248,255,.96) !important; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#102a56 0%,#164e63 100%) !important; }
[data-testid="stSidebar"] * { color:#f8fafc !important; }
.stApp p, .stApp label, .stApp span, .stApp li, .stApp [data-testid="stCaptionContainer"] p { color:#263b5b; }
h1,h2,h3,h4 { color:#12366b !important; font-weight:750 !important; }
[data-testid="stMetric"] { background:linear-gradient(135deg,#ffffff,#e6f0ff) !important; border:1px solid #c6dcff !important; padding:17px !important; border-radius:16px !important; box-shadow:0 5px 18px rgba(30,64,175,.09); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p, [data-testid="stMetricValue"], [data-testid="stMetricDelta"] { color:#17365f !important; opacity:1 !important; }
.stTabs [data-baseweb="tab-list"] { gap:9px; border-bottom:2px solid #cbdcf2; }
.stTabs [data-baseweb="tab"] { background:#dceafe !important; color:#17365f !important; border-radius:10px 10px 0 0; padding:11px 16px; }
.stTabs [data-baseweb="tab"] p { color:#17365f !important; font-weight:700 !important; }
.stTabs [aria-selected="true"] { background:#1d4ed8 !important; }
.stTabs [aria-selected="true"] p { color:#ffffff !important; }
.stButton>button, [data-testid="stFormSubmitButton"] button { background:linear-gradient(90deg,#1d4ed8,#0f9f91) !important; color:#fff !important; border:0 !important; border-radius:10px !important; font-weight:700 !important; }
.stButton>button p, [data-testid="stFormSubmitButton"] button p { color:#fff !important; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #cbdcf2; border-radius:12px; overflow:hidden; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(255,255,255,.88) !important; border-color:#cbdcf2 !important; border-radius:16px; }
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { color:#172554 !important; background:#fff !important; }
[data-baseweb="select"] * { color:#172554 !important; }
[data-testid="stAlert"] p { color:#17365f !important; }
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
