import os
import pandas as pd
from sqlalchemy import create_engine, text

# Konfigurasi koneksi PostgreSQL lokal
DB_USER = "postgres"
DB_PASSWORD = "password_postgres_kamu"  # <-- GANTI dengan password PostgreSQL kamu
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_analytics"

CLEAN_CSV_PATH = "data/processed/ecommerce_clean.csv"

def load_to_postgres():
    if not os.path.exists(CLEAN_CSV_PATH):
        raise FileNotFoundError(f"File tidak ditemukan: {CLEAN_CSV_PATH}")

    df = pd.read_csv(CLEAN_CSV_PATH)
    
    # Buat SQLAlchemy engine
    conn_str = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(conn_str)

    try:
        with engine.begin() as conn:
            # Drop tabel lama jika skrip dijalankan ulang (idempotent)
            conn.execute(text("DROP TABLE IF EXISTS fact_products CASCADE;"))
            
            # Masukkan data ke tabel fact_products
            df.to_sql("fact_products", con=conn, index=False, if_exists="replace")
            
            # Tambahkan Primary Key agar skema database profesional
            conn.execute(text("ALTER TABLE fact_products ADD PRIMARY KEY (product_id);"))

        print("=" * 55)
        print("🐘 LOAD DATA KE POSTGRESQL BERHASIL!")
        print(f"   • Database : {DB_NAME}")
        print(f"   • Tabel    : fact_products ({len(df)} baris)")
        print("=" * 55)

    except Exception as e:
        print(f"❌ Gagal terhubung ke PostgreSQL: {e}")
        print("💡 Pastikan service PostgreSQL aktif dan DB_PASSWORD sudah benar.")

if __name__ == "__main__":
    load_to_postgres()