# test_conexion.py
from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql+psycopg2://postgres:1234@localhost:5432/sakila"

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM film"))
        count = result.scalar()
        print(f"✅ Conexión exitosa. Películas: {count}")
except Exception as e:
    print(f"❌ Error: {e}")
