import os
import re
import numpy as np
import pandas as pd

RAW_PATH = "data/raw/ecommerce_raw.csv"
CLEAN_CSV_PATH = "data/processed/ecommerce_clean.csv"
CLEAN_XLSX_PATH = "reports/ecommerce_clean_data.xlsx"

KNOWN_BRANDS = [
    "Lenovo", "Asus", "Dell", "HP", "Acer", "Apple", "MSI",
    "Toshiba", "Samsung", "Sony", "LG", "Huawei", "Xiaomi",
    "Nokia", "Motorola", "BlackBerry", "HTC", "Prestigio", "Packard Bell"
]

def extract_brand(row):
    text = f"{row['product_name']} {row['description']}".lower()
    for brand in KNOWN_BRANDS:
        if re.search(rf"\b{re.escape(brand.lower())}\b", text):
            return brand
    # Fallback: ambil kata pertama dari product_name jika tidak ada di daftar
    first_word = str(row["product_name"]).split()[0].strip(",.-")
    return first_word.capitalize() if first_word else "Other"

def extract_ram_gb(desc):
    if not isinstance(desc, str):
        return np.nan
    # Cari pola seperti "4GB", "8 GB", "16GB RAM"
    matches = re.findall(r"\b(2|3|4|6|8|12|16|32|64)\s*GB\b", desc, flags=re.IGNORECASE)
    if matches:
        # Umumnya kapasitas terkecil yang disebut pertama adalah RAM (sebelum SSD/HDD)
        vals = [int(m) for m in matches]
        ram_candidates = [v for v in vals if v <= 64]
        return min(ram_candidates) if ram_candidates else np.nan
    return np.nan

def extract_storage_gb(desc):
    if not isinstance(desc, str):
        return np.nan
    # Cek satuan TB terlebih dahulu (misal 1TB -> 1024 GB)
    tb_match = re.search(r"\b(\d+)\s*TB\b", desc, flags=re.IGNORECASE)
    if tb_match:
        return int(tb_match.group(1)) * 1024

    # Cek kapasitas penyimpanan dalam GB (>= 16GB agar tidak tertukar dengan RAM kecil)
    gb_matches = re.findall(r"\b(\d+)\s*GB\b", desc, flags=re.IGNORECASE)
    if gb_matches:
        vals = [int(m) for m in gb_matches if int(m) >= 16]
        if len(vals) >= 2:
            return max(vals)
        elif len(vals) == 1 and vals[0] >= 32:
            return vals[0]
    return np.nan

def classify_price_tier(price):
    if price < 300:
        return "Budget (< $300)"
    elif price < 800:
        return "Mid-Range ($300 - $799)"
    else:
        return "Premium (>= $800)"

def clean_data():
    if not os.path.exists(RAW_PATH):
        raise FileNotFoundError(f"File mentah tidak ditemukan di {RAW_PATH}. Jalankan scraper.py dulu.")

    df = pd.read_csv(RAW_PATH)
    initial_rows = len(df)

    # 1. Hapus duplikat jika ada
    df = df.drop_duplicates(subset=["product_name", "description", "raw_price"]).copy()

    # 2. Bersihkan kolom harga ($1,299.99 -> 1299.99)
    df["price_usd"] = (
        df["raw_price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(float)
    )

    # 3. Bersihkan kolom review ("14 reviews" -> 14)
    df["review_count"] = (
        df["raw_reviews"]
        .astype(str)
        .str.extract(r"(\d+)")[0]
        .fillna(0)
        .astype(int)
    )

    # 4. Feature Engineering: Brand, RAM, Storage, Price Tier, Revenue Proxy
    df["brand"] = df.apply(extract_brand, axis=1)
    df["ram_gb"] = df["description"].apply(extract_ram_gb)
    df["storage_gb"] = df["description"].apply(extract_storage_gb)
    df["price_tier"] = df["price_usd"].apply(classify_price_tier)
    df["est_revenue_usd"] = (df["price_usd"] * df["review_count"]).round(2)

    # 5. Rapikan urutan kolom
    clean_cols = [
        "category", "subcategory", "brand", "product_name",
        "price_usd", "price_tier", "rating", "review_count",
        "est_revenue_usd", "ram_gb", "storage_gb",
        "description", "product_url", "scraped_at"
    ]
    df_clean = df[clean_cols].reset_index(drop=True)
    df_clean.insert(0, "product_id", df_clean.index + 1)

    # 6. Simpan hasil bersih ke CSV & Excel
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    df_clean.to_csv(CLEAN_CSV_PATH, index=False, encoding="utf-8")
    df_clean.to_excel(CLEAN_XLSX_PATH, index=False, sheet_name="Clean_Products")

    print("=" * 55)
    print("🧹 DATA CLEANING & FEATURE ENGINEERING SELESAI")
    print(f"   • Baris awal         : {initial_rows}")
    print(f"   • Baris bersih       : {len(df_clean)}")
    print(f"   • Total Merek unik   : {df_clean['brand'].nunique()}")
    print(f"   • Rata-rata Harga    : ${df_clean['price_usd'].mean():.2f}")
    print(f"   • Est. Total Revenue : ${df_clean['est_revenue_usd'].sum():,.2f}")
    print(f"📁 CSV Tersimpan di     : {CLEAN_CSV_PATH}")
    print(f"📊 Excel Tersimpan di   : {CLEAN_XLSX_PATH}")
    print("=" * 55)

if __name__ == "__main__":
    clean_data()