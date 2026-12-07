"""Create the initial Super Admin. Run once from a trusted local terminal."""
from getpass import getpass
from sqlalchemy import text
from werkzeug.security import generate_password_hash
from modules.db import get_engine

email = input("Super Admin email: ").strip().lower()
name = input("Super Admin full name: ").strip()
password = "alfinjaxr@2026"
if len(password) < 14:
    raise SystemExit("Use at least 14 characters.")

with get_engine().begin() as conn:
    result = conn.execute(
        text("""
            UPDATE users
            SET full_name = :name,
                password_hash = :password_hash
            WHERE email = :email AND role = 'super_admin'
        """),
        {
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password)
        }
    )

if result.rowcount:
    print("Super Admin password updated successfully!")
else:
    print("Super Admin account not found. Check the email.")
