from sqlalchemy import create_engine, text

DATABASE_URL = (
    "mysql+pymysql://supplyiq_user:"
    "SupplyIQ2026Secure@localhost:3306/supplyiq"
)

try:
    engine = create_engine(DATABASE_URL)

    with engine.connect() as connection:
        result = connection.execute(text("SELECT DATABASE()"))
        print("Connected successfully!")
        print("Database:", result.scalar())

except Exception as e:
    print("Connection failed:", e)
    