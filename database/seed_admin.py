"""Create the initial Super Admin. Run once from a trusted local terminal."""
from getpass import getpass
from sqlalchemy import text
from werkzeug.security import generate_password_hash
from modules.db import get_engine

email = input("Super Admin email: ").strip().lower()
name = input("Super Admin full name: ").strip()
password = getpass("Password (minimum 14 characters): ")
if len(password) < 14:
    raise SystemExit("Use at least 14 characters.")
with get_engine().begin() as conn:
    conn.execute(text("""INSERT INTO users (full_name,email,password_hash,role)
        VALUES (:name,:email,:password_hash,'super_admin')"""),
        {"name": name, "email": email, "password_hash": generate_password_hash(password)})
print("Super Admin created.")
