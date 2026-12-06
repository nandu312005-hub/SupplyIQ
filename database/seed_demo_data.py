"""Insert realistic demo customers, suppliers, products and opening stock.

Run from the project root:
    python -m database.seed_demo_data

Safe to rerun: existing customer emails, product SKUs and supplier names are skipped.
All records are fictional and intended only for coursework/demo use.
"""
from werkzeug.security import generate_password_hash
from sqlalchemy import text
from modules.db import get_engine

DEMO_PASSWORD = "SupplyIQDemo@2026"

CUSTOMERS = [
    ("Aarav Mehta", "aarav.mehta@example.com", "Northstar Retail", "Retail", "+91-9000000101"),
    ("Diya Nair", "diya.nair@example.com", "GreenBasket Stores", "Retail", "+91-9000000102"),
    ("Rohan Iyer", "rohan.iyer@example.com", "UrbanCart Trading", "Wholesale", "+91-9000000103"),
    ("Ananya Rao", "ananya.rao@example.com", "FreshFields Market", "FMCG", "+91-9000000104"),
    ("Kabir Shah", "kabir.shah@example.com", "MetroMart Supplies", "Retail", "+91-9000000105"),
    ("Meera Menon", "meera.menon@example.com", "BluePeak Distributors", "Distribution", "+91-9000000106"),
    ("Arjun Pillai", "arjun.pillai@example.com", "DailyNeeds Hub", "Retail", "+91-9000000107"),
    ("Ishita Kapoor", "ishita.kapoor@example.com", "PrimeSource Traders", "Wholesale", "+91-9000000108"),
    ("Dev Patel", "dev.patel@example.com", "Evergreen Grocers", "FMCG", "+91-9000000109"),
    ("Sana Khan", "sana.khan@example.com", "CityLine Retail", "Retail", "+91-9000000110"),
    ("Vikram Reddy", "vikram.reddy@example.com", "Apex Business Stores", "Wholesale", "+91-9000000111"),
    ("Tara Bose", "tara.bose@example.com", "Sunrise Essentials", "Retail", "+91-9000000112"),
    ("Neil Fernandes", "neil.fernandes@example.com", "Coastal Trade Link", "Distribution", "+91-9000000113"),
    ("Pooja Desai", "pooja.desai@example.com", "ValuePoint Mart", "Retail", "+91-9000000114"),
    ("Aditya Kulkarni", "aditya.kulkarni@example.com", "Vertex Supplies", "Wholesale", "+91-9000000115"),
    ("Kavya Shetty", "kavya.shetty@example.com", "MangoTree Stores", "Retail", "+91-9000000116"),
    ("Rahul Verma", "rahul.verma@example.com", "Central Wholesale Co", "Wholesale", "+91-9000000117"),
    ("Nisha Thomas", "nisha.thomas@example.com", "HappyHome Retail", "Retail", "+91-9000000118"),
    ("Siddharth Jain", "siddharth.jain@example.com", "SwiftCart Online", "E-commerce", "+91-9000000119"),
    ("Aisha Joseph", "aisha.joseph@example.com", "Harmony Foods", "FMCG", "+91-9000000120"),
]

SUPPLIERS = [
    ("Aster Packaging Solutions", "sales@asterpack.example.com", "+91-8000000201", "Bengaluru", 4, 4.6),
    ("Nandi Consumer Goods", "orders@nandi.example.com", "+91-8000000202", "Mysuru", 6, 4.4),
    ("PrimeTech Components", "supply@primetech.example.com", "+91-8000000203", "Chennai", 8, 4.2),
    ("GreenLeaf Wholesale", "hello@greenleaf.example.com", "+91-8000000204", "Coimbatore", 5, 4.7),
    ("RapidRoute Logistics", "dispatch@rapidroute.example.com", "+91-8000000205", "Hyderabad", 3, 4.3),
]

PRODUCTS = [
    ("SKU-1001", "Corrugated Shipping Box", "Packaging", 42.00, 80, 420),
    ("SKU-1002", "Bubble Wrap Roll", "Packaging", 185.00, 25, 110),
    ("SKU-1003", "Packing Tape Pack", "Packaging", 95.00, 40, 260),
    ("SKU-1004", "Thermal Label Roll", "Packaging", 125.00, 30, 190),
    ("SKU-1005", "Reusable Storage Crate", "Storage", 340.00, 20, 95),
    ("SKU-1006", "A4 Copier Paper Ream", "Office Supplies", 285.00, 50, 310),
    ("SKU-1007", "Black Marker Set", "Office Supplies", 78.00, 35, 175),
    ("SKU-1008", "Barcode Scanner", "Electronics", 2450.00, 8, 24),
    ("SKU-1009", "USB Receipt Printer", "Electronics", 3890.00, 6, 18),
    ("SKU-1010", "Handheld Weighing Scale", "Equipment", 1290.00, 10, 32),
    ("SKU-1011", "Safety Gloves Pair", "Safety", 65.00, 45, 220),
    ("SKU-1012", "Protective Face Mask Box", "Safety", 145.00, 30, 140),
    ("SKU-1013", "Stretch Film Roll", "Packaging", 210.00, 25, 125),
    ("SKU-1014", "Plastic Pallet", "Storage", 1150.00, 12, 48),
    ("SKU-1015", "Hand Pallet Truck", "Equipment", 18500.00, 3, 9),
]

def main():
    engine = get_engine()
    password_hash = generate_password_hash(DEMO_PASSWORD)
    inserted = {"customers": 0, "suppliers": 0, "products": 0, "inventory": 0}

    with engine.begin() as conn:
        for name, email, company, business_type, phone in CUSTOMERS:
            exists = conn.execute(
                text("SELECT id FROM users WHERE email=:email"),
                {"email": email},
            ).scalar()
            if not exists:
                conn.execute(text("""
                    INSERT INTO users
                    (company_name, full_name, email, phone, business_type, password_hash, role, is_active)
                    VALUES (:company, :name, :email, :phone, :business_type, :password_hash, 'customer', 1)
                """), {
                    "company": company, "name": name, "email": email, "phone": phone,
                    "business_type": business_type, "password_hash": password_hash,
                })
                inserted["customers"] += 1

        for name, email, phone, city, lead_time, rating in SUPPLIERS:
            exists = conn.execute(
                text("SELECT id FROM suppliers WHERE name=:name LIMIT 1"),
                {"name": name},
            ).scalar()
            if not exists:
                conn.execute(text("""
                    INSERT INTO suppliers (name, contact_email, phone, city, lead_time_days, rating)
                    VALUES (:name, :email, :phone, :city, :lead, :rating)
                """), {
                    "name": name, "email": email, "phone": phone, "city": city,
                    "lead": lead_time, "rating": rating,
                })
                inserted["suppliers"] += 1

        for sku, name, category, price, reorder_level, quantity in PRODUCTS:
            product_id = conn.execute(
                text("SELECT id FROM products WHERE sku=:sku"),
                {"sku": sku},
            ).scalar()
            if not product_id:
                product_id = conn.execute(text("""
                    INSERT INTO products (sku, name, category, unit_price, reorder_level)
                    VALUES (:sku, :name, :category, :price, :reorder)
                """), {
                    "sku": sku, "name": name, "category": category,
                    "price": price, "reorder": reorder_level,
                }).lastrowid
                inserted["products"] += 1

            stock_exists = conn.execute(text("""
                SELECT id FROM inventory
                WHERE product_id=:product_id AND warehouse='Main Warehouse'
            """), {"product_id": product_id}).scalar()
            if not stock_exists:
                conn.execute(text("""
                    INSERT INTO inventory (product_id, warehouse, quantity)
                    VALUES (:product_id, 'Main Warehouse', :quantity)
                """), {"product_id": product_id, "quantity": quantity})
                inserted["inventory"] += 1

    print("SupplyIQ demo data loaded.")
    print(f"New customers: {inserted['customers']}")
    print(f"New suppliers: {inserted['suppliers']}")
    print(f"New products: {inserted['products']}")
    print(f"New inventory rows: {inserted['inventory']}")
    print(f"Demo customer login password: {DEMO_PASSWORD}")
    print("Customer emails: name@example.com values listed in database/seed_demo_data.py")

if __name__ == "__main__":
    main()
