import os
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://webscraper.io/test-sites/e-commerce/static"

# Daftar endpoint kategori utama pada katalog e-commerce
CATEGORIES = [
    {"category": "Computers", "subcategory": "Laptops", "url": f"{BASE_URL}/computers/laptops"},
    {"category": "Computers", "subcategory": "Tablets", "url": f"{BASE_URL}/computers/tablets"},
    {"category": "Phones", "subcategory": "Touch", "url": f"{BASE_URL}/phones/touch"},
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
}

def scrape_catalog():
    all_products = []
    scraped_at = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")

    for cat in CATEGORIES:
        current_url = cat["url"]
        page_num = 1
        print(f"🔍 Memulai scraping kategori: {cat['category']} > {cat['subcategory']}")

        while current_url:
            try:
                response = requests.get(current_url, headers=HEADERS, timeout=15)
                response.raise_for_status()
            except requests.RequestException as e:
                print(f"❌ Gagal mengakses {current_url}: {e}")
                break

            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.select("div.thumbnail")

            for card in cards:
                # 1. Nama Produk & URL Detail
                title_tag = card.select_one("a.title")
                product_name = title_tag.get("title", "").strip() if title_tag else ""
                if not product_name and title_tag:
                    product_name = title_tag.text.strip()
                product_url = urljoin(BASE_URL, title_tag["href"]) if title_tag and title_tag.has_attr("href") else ""

                # 2. Harga Mentah (masih mengandung simbol '$')
                price_tag = card.select_one("h4.price")
                raw_price = price_tag.text.strip() if price_tag else ""

                # 3. Deskripsi & Spesifikasi Singkat
                desc_tag = card.select_one("p.description")
                description = desc_tag.text.strip() if desc_tag else ""

                # 4. Jumlah Reviews Mentah (misal: "12 reviews")
                review_tag = card.select_one("p.review-count")
                raw_reviews = review_tag.text.strip() if review_tag else "0 reviews"

                # 5. Rating Bintang (dari atribut data-rating)
                rating_tag = card.select_one("p[data-rating]")
                rating = int(rating_tag["data-rating"]) if rating_tag and rating_tag.has_attr("data-rating") else 0

                all_products.append({
                    "category": cat["category"],
                    "subcategory": cat["subcategory"],
                    "product_name": product_name,
                    "raw_price": raw_price,
                    "description": description,
                    "raw_reviews": raw_reviews,
                    "rating": rating,
                    "product_url": product_url,
                    "scraped_at": scraped_at
                })

            print(f"   ✅ Halaman {page_num}: berhasil mengambil {len(cards)} produk")

            # Cek tombol pagination "Next" (rel="next")
            next_btn = soup.select_one('ul.pagination li.page-item a[rel="next"]')
            if next_btn and next_btn.has_attr("href"):
                current_url = urljoin(current_url, next_btn["href"])
                page_num += 1
                time.sleep(0.5)  # Jeda sopan agar tidak membebani server
            else:
                current_url = None

    # Simpan ke CSV mentah
    os.makedirs("data/raw", exist_ok=True)
    df_raw = pd.DataFrame(all_products)
    output_path = "data/raw/ecommerce_raw.csv"
    df_raw.to_csv(output_path, index=False, encoding="utf-8")

    print("\n" + "=" * 50)
    print(f"🎉 Scraping Selesai! Total data terkumpul: {len(df_raw)} baris")
    print(f"📁 File tersimpan di: {output_path}")
    print("=" * 50)

if __name__ == "__main__":
    scrape_catalog()