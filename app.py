import streamlit as st
from modules.auth import login_user, register_customer, logout
from modules.db import init_db, get_engine
from modules.dashboard import render_dashboard

st.set_page_config(page_title="SupplyIQ", page_icon="📦", layout="wide")
init_db()

st.markdown("""
<style>
/* SupplyIQ botanical slate palette */
:root {
  --sq-paper:#DEE1DD; --sq-sage:#C4CDC1; --sq-mist:#99AEAD;
  --sq-blue:#6D9197; --sq-green:#658B6F; --sq-teal:#2F575D; --sq-ink:#28363D;
}
.stApp, [data-testid="stAppViewContainer"] { background:linear-gradient(135deg,#DEE1DD 0%,#C4CDC1 58%,#99AEAD 100%) !important; color:#28363D !important; }
[data-testid="stHeader"] { background:rgba(222,225,221,.96) !important; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#28363D 0%,#2F575D 100%) !important; border-right:1px solid #6D9197; }
[data-testid="stSidebar"] * { color:#DEE1DD !important; }
.stApp p, .stApp label, .stApp span, .stApp li, .stApp [data-testid="stCaptionContainer"] p { color:#28363D !important; }
h1,h2,h3,h4 { color:#2F575D !important; font-weight:750 !important; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#DEE1DD,#C4CDC1) !important; border:1px solid #99AEAD !important; padding:17px !important; border-radius:16px !important; box-shadow:0 5px 18px rgba(40,54,61,.10); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p, [data-testid="stMetricValue"], [data-testid="stMetricDelta"] { color:#28363D !important; opacity:1 !important; }
.stTabs [data-baseweb="tab-list"] { gap:9px; border-bottom:2px solid #99AEAD; }
.stTabs [data-baseweb="tab"] { background:#C4CDC1 !important; color:#28363D !important; border-radius:10px 10px 0 0; padding:11px 16px; }
.stTabs [data-baseweb="tab"] p { color:#28363D !important; font-weight:700 !important; }
.stTabs [aria-selected="true"] { background:#2F575D !important; }
.stTabs [aria-selected="true"] p { color:#DEE1DD !important; }
.stButton>button, [data-testid="stFormSubmitButton"] button { background:linear-gradient(90deg,#2F575D,#658B6F) !important; color:#DEE1DD !important; border:1px solid #6D9197 !important; border-radius:10px !important; font-weight:700 !important; }
.stButton>button p, [data-testid="stFormSubmitButton"] button p { color:#DEE1DD !important; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #99AEAD; border-radius:12px; overflow:hidden; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(222,225,221,.88) !important; border-color:#99AEAD !important; border-radius:16px; }
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { color:#28363D !important; background:#DEE1DD !important; }
[data-baseweb="select"] * { color:#28363D !important; }
[data-testid="stAlert"] p { color:#28363D !important; }
[data-testid="stExpander"] { background:rgba(196,205,193,.72); border:1px solid #99AEAD; border-radius:12px; }
a { color:#2F575D !important; }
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
