import streamlit as st
from modules.auth import login_user, register_customer, logout
from modules.db import init_db, get_engine
from modules.dashboard import render_dashboard

st.set_page_config(page_title="SupplyIQ", page_icon="📦", layout="wide")
init_db()

st.markdown("""
<style>
/* SUPPLYIQ — accessible slate & sage theme. Text is always dark on light surfaces. */
:root {
 --sq-paper:#DEE1DD; --sq-sage:#C4CDC1; --sq-mist:#99AEAD;
 --sq-blue:#6D9197; --sq-green:#658B6F; --sq-teal:#2F575D; --sq-ink:#28363D;
}
html, body, [data-testid="stAppViewContainer"], .stApp,
[data-testid="stMain"], section.main, .main .block-container {
 background:#DEE1DD !important; color:#28363D !important;
}
[data-testid="stAppViewContainer"] { background:linear-gradient(145deg,#DEE1DD,#C4CDC1 65%,#99AEAD) !important; }
[data-testid="stHeader"] { background:rgba(222,225,221,.98) !important; }
[data-testid="stSidebar"] { background:#28363D !important; border-right:3px solid #6D9197 !important; }
[data-testid="stSidebar"] * { color:#DEE1DD !important; font-weight:650 !important; }
[data-testid="stMain"] *:not(svg):not(path):not(canvas):not(.js-plotly-plot *) { text-shadow:none !important; }
[data-testid="stMain"] p, [data-testid="stMain"] label,
[data-testid="stMain"] li, [data-testid="stMain"] span,
[data-testid="stMain"] small, [data-testid="stMain"] .stMarkdown,
[data-testid="stMain"] [data-testid="stCaptionContainer"] p {
 color:#28363D !important; font-weight:650 !important;
}
h1,h2,h3,h4,h5,h6,
[data-testid="stMain"] h1,[data-testid="stMain"] h2,
[data-testid="stMain"] h3,[data-testid="stMain"] h4 {
 color:#2F575D !important; font-weight:850 !important;
}
[data-testid="stMetric"] { background:#C4CDC1 !important; border:2px solid #99AEAD !important; border-radius:14px !important; padding:16px !important; }
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"],[data-testid="stMetricValue"] *,
[data-testid="stMetricDelta"],[data-testid="stMetricDelta"] * {
 color:#28363D !important; opacity:1 !important; font-weight:850 !important;
}
.stTabs [data-baseweb="tab-list"] { gap:8px !important; border-bottom:2px solid #6D9197 !important; }
.stTabs [data-baseweb="tab"] { background:#C4CDC1 !important; border:1px solid #99AEAD !important; border-radius:9px 9px 0 0 !important; }
.stTabs [data-baseweb="tab"] *, .stTabs [data-baseweb="tab"] p { color:#28363D !important; font-weight:800 !important; opacity:1 !important; }
.stTabs [data-baseweb="tab"][aria-selected="true"], .stTabs [aria-selected="true"] { background:#2F575D !important; }
.stTabs [data-baseweb="tab"][aria-selected="true"] *, .stTabs [aria-selected="true"] * { color:#DEE1DD !important; }
.stButton>button,[data-testid="stFormSubmitButton"] button {
 background:#2F575D !important; color:#DEE1DD !important; border:2px solid #658B6F !important;
 border-radius:10px !important; font-weight:850 !important; min-height:42px !important;
}
.stButton>button *,[data-testid="stFormSubmitButton"] button * { color:#DEE1DD !important; font-weight:850 !important; }
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"] > div {
 background:#DEE1DD !important; border:1px solid #6D9197 !important;
}
[data-baseweb="input"] input,[data-baseweb="textarea"] textarea,
[data-baseweb="select"] *,input,textarea {
 color:#28363D !important; -webkit-text-fill-color:#28363D !important; font-weight:700 !important;
}
input::placeholder,textarea::placeholder { color:#52666A !important; opacity:1 !important; }
[data-testid="stDataFrame"],[data-testid="stTable"] { border:2px solid #99AEAD !important; border-radius:12px !important; }
[data-testid="stAlert"] *,[data-testid="stAlert"] p { color:#28363D !important; font-weight:750 !important; }
[data-testid="stExpander"] { background:#C4CDC1 !important; border:1px solid #6D9197 !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color:#28363D !important; font-weight:800 !important; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(222,225,221,.95) !important; border:1px solid #99AEAD !important; border-radius:14px !important; }
a { color:#2F575D !important; font-weight:800 !important; text-decoration:underline !important; }
hr { border-color:#99AEAD !important; }
/* Readability overrides: Streamlit alerts, login form and all small UI copy */
[data-testid="stAlert"], [data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stAlertContent"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
  background:#C4CDC1 !important;
  color:#28363D !important;
  border-color:#6D9197 !important;
  opacity:1 !important;
}
[data-testid="stAlert"] * {
  color:#28363D !important;
  -webkit-text-fill-color:#28363D !important;
  font-size:16px !important;
  line-height:1.55 !important;
  font-weight:800 !important;
  opacity:1 !important;
}
[data-testid="stAlert"] { border:2px solid #6D9197 !important; border-left:7px solid #658B6F !important; border-radius:12px !important; padding:12px 16px !important; }
[data-testid="stMain"] .stMarkdown p,
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] .stRadio label,
[data-testid="stMain"] .stCheckbox label {
  font-size:16px !important; line-height:1.55 !important; font-weight:750 !important;
}
[data-testid="stMain"] input,
[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"] div {
  font-size:16px !important; font-weight:700 !important;
}
[data-testid="stMain"] button,
[data-testid="stMain"] button p { font-size:16px !important; font-weight:850 !important; }
[data-testid="stMain"] [data-baseweb="tab"] p { font-size:16px !important; font-weight:850 !important; }
.supplyiq-login-title { color:#2F575D !important; font-size:44px !important; line-height:1.2 !important; font-weight:900 !important; text-align:center; }
.supplyiq-login-subtitle { color:#28363D !important; font-size:19px !important; line-height:1.5 !important; font-weight:800 !important; text-align:center; }
[data-testid="stMetricLabel"] *, [data-testid="stMetricValue"] * { font-size:18px !important; font-weight:900 !important; }
[data-testid="stMetricValue"] * { font-size:30px !important; }

/* FINAL INPUT VISIBILITY FIX — force light fields and dark entered values */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
input[type="text"], input[type="email"], input[type="password"], input[type="number"] {
    background-color:#DEE1DD !important;
    color:#28363D !important;
    -webkit-text-fill-color:#28363D !important;
    caret-color:#28363D !important;
    font-size:17px !important;
    font-weight:800 !important;
    opacity:1 !important;
    border:0 !important;
}
[data-testid="stTextInput"] div[data-baseweb="input"],
[data-testid="stNumberInput"] div[data-baseweb="input"],
[data-testid="stTextArea"] div[data-baseweb="textarea"],
div[data-baseweb="input"],
div[data-baseweb="textarea"] {
    background-color:#DEE1DD !important;
    border:2px solid #6D9197 !important;
    border-radius:9px !important;
    box-shadow:none !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder,
input::placeholder, textarea::placeholder {
    color:#52666A !important;
    -webkit-text-fill-color:#52666A !important;
    opacity:1 !important;
    font-weight:650 !important;
}
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
    background-color:#DEE1DD !important;
    border:2px solid #6D9197 !important;
}
[data-testid="stSelectbox"] div[data-baseweb="select"] *,
[data-testid="stMultiSelect"] div[data-baseweb="select"] * {
    color:#28363D !important;
    -webkit-text-fill-color:#28363D !important;
    font-size:16px !important;
    font-weight:800 !important;
    opacity:1 !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    background-color:#DEE1DD !important;
    outline:2px solid #658B6F !important;
}

</style>
""", unsafe_allow_html=True)

if "user" not in st.session_state:
    st.session_state.user = None

def login_view():
    st.markdown("<h1 class='supplyiq-login-title'>📦 SupplyIQ</h1>", unsafe_allow_html=True)
    st.markdown("<p class='supplyiq-login-subtitle'>Smart Supply Chain Management Platform</p>", unsafe_allow_html=True)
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
