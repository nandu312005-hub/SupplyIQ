import streamlit as st
from sqlalchemy import text
from werkzeug.security import generate_password_hash, check_password_hash
from modules.db import get_engine

def login_user(email, password):
    engine = get_engine()
    with engine.connect() as conn:
        row = conn.execute(text("""SELECT id, company_name, full_name, email, role, password_hash, is_active
            FROM users WHERE email=:email"""), {"email": email.strip().lower()}).mappings().first()
    if not row or not row["is_active"] or not check_password_hash(row["password_hash"], password):
        return None
    return {k: row[k] for k in ["id", "company_name", "full_name", "email", "role"]}

def register_customer(company, name, email, phone, business_type, password):
    if not all([company.strip(), name.strip(), email.strip(), password]):
        return False, "Please complete all required fields."
    engine = get_engine()
    try:
        with engine.begin() as conn:
            conn.execute(text("""INSERT INTO users
                (company_name, full_name, email, phone, business_type, password_hash, role)
                VALUES (:company, :name, :email, :phone, :business_type, :password_hash, 'customer')"""),
                {"company": company.strip(), "name": name.strip(), "email": email.strip().lower(),
                 "phone": phone.strip(), "business_type": business_type,
                 "password_hash": generate_password_hash(password)})
        return True, "Account created successfully. You can now sign in."
    except Exception as exc:
        if "Duplicate" in str(exc) or "unique" in str(exc).lower():
            return False, "An account with this email already exists."
        return False, "Could not create account. Please check the database connection."

def logout():
    st.session_state.user = None
