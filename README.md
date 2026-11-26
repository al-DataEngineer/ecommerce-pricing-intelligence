<div align="center">
  <h1>📊 E-Commerce Pricing & Sales Intelligence Pipeline</h1>
  <p><b>End-to-End Data Analytics & Engineering Project: Web Scraping • Pandas ETL • PostgreSQL • Statistical Visualization • Executive Excel Reporting</b></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
    <img src="https://img.shields.io/badge/BeautifulSoup4-4B8BBE?style=for-the-badge&logo=python&logoColor=white" />
    <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
    <img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white" />
    <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" />
    <img src="https://img.shields.io/badge/Seaborn_%26_Matplotlib-38bdf8?style=for-the-badge&logo=python&logoColor=0f172a" />
    <img src="https://img.shields.io/badge/OpenPyXL_Excel-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white" />
  </p>
</div>

---

## 🎯 Project Overview & Business Problem

Dalam pasar e-commerce elektronik yang kompetitif, menentukan strategi harga (*pricing strategy*) membutuhkan pemahaman menyeluruh mengenai posisi harga kompetitor, diferensiasi spesifikasi perangkat keras (RAM & Storage), serta volume ulasan pelanggan sebagai proksi permintaan pasar.

Proyek ini membangun **automated end-to-end data pipeline** dari nol untuk mengekstrak katalog produk elektronik (`Computers > Laptops`, `Computers > Tablets`, `Phones > Touch`), melakukan pembersihan data dan *feature engineering* berbasis Regex, memuat data terstruktur ke dalam database relasional **PostgreSQL** (`fact_products`), menjalankan kueri analitik berbasis **Window Functions & CTE**, serta menghasilkan visualisasi statistik *dark-theme* dan laporan eksekutif **Excel** berformula otomatis.

### 📌 Dataset & Pipeline Snapshot
| Metrik | Nilai |
| :--- | :--- |
| **Total Produk (SKU)** | `147` SKUs (`117` Laptops, `21` Tablets, `9` Touch Phones) |
| **Total Merek Unik** | `28` Brands |
| **Rata-Rata Harga Katalog** | `$781.48` (Laptops `$909.39` • Touch `$400.66` • Tablets `$232.04`) |
| **Total Est. Revenue Proxy** | `$808,789.94` (`price_usd × review_count`) |
| **Top 3 Brands (Est. Revenue)** | `Dell` (`$155,498.92`) • `Asus` (`$145,503.51`) • `Lenovo` (`$139,008.22`) |

---

## 🏗️ Data Pipeline Architecture

```text
[Web Catalog (HTML + Pagination)]
        │
        ▼  src/scraper.py (Requests + BeautifulSoup4)
data/raw/ecommerce_raw.csv  (147 raw SKUs)
        │
        ▼  src/cleaner.py (Pandas + Regex Feature Engineering)
data/processed/ecommerce_clean.csv  &  reports/ecommerce_clean_data.xlsx
        │
        ├───────────────────────────────────────┐
        ▼                                       ▼
src/db_loader.py                        src/visualize_and_report.py
(SQLAlchemy + Psycopg2 → PostgreSQL)    (Matplotlib/Seaborn + OpenPyXL)
        │                                       │
        ▼                                       ├──▶ assets/*.png (3 High-Res Charts)
PostgreSQL: fact_products                       └──▶ reports/executive_pricing_report.xlsx
        │
        ▼
sql/analysis_queries.sql (5 Analytical Queries)
```

### 🔄 Tahapan Pipeline
1. **Extract (`src/scraper.py`)**: Mengambil data dari seluruh halaman (*multi-page pagination* `rel="next"`) pada 3 kategori target (`Laptops`, `Tablets`, `Touch`) dengan jeda request `0.5s` untuk menjaga stabilitas server.
2. **Transform & Feature Engineering (`src/cleaner.py`)**:
   - Menghapus duplikat dan menormalisasi harga (`$1,299.99` → `1299.99`) serta jumlah ulasan (`"14 reviews"` → `14`).
   - Mengekstrak **Brand**, **RAM (`ram_gb`)**, dan **Storage (`storage_gb`, termasuk konversi `TB` → `GB`)** menggunakan *Regular Expressions*.
   - Mengklasifikasikan segmen harga ke dalam `price_tier`: **Budget (`< $300`)**, **Mid-Range (`$300 - $799`)**, dan **Premium (`>= $800`)**.
   - Menghitung metrik proksi pendapatan `est_revenue_usd = price_usd * review_count`.
3. **Load (`src/db_loader.py`)**: Memuat dataset bersih ke database PostgreSQL (`ecommerce_analytics`) tabel `fact_products` secara *idempotent* (`DROP TABLE IF EXISTS` + `ALTER TABLE ... ADD PRIMARY KEY (product_id)`).
4. **Analyze, Visualize & Report (`sql/analysis_queries.sql` & `src/visualize_and_report.py`)**:
   - Menyediakan 5 kueri SQL analitik untuk *market share*, peringkat merek, segmentasi harga, dan dampak spesifikasi RAM/Storage terhadap harga laptop.
   - Menghasilkan 3 grafik beresolusi tinggi (`300 DPI`, tema *GitHub Dark*) serta laporan Excel multi-sheet dengan *styling* profesional dan formula dinamis (`SUM`, `AVERAGE`).

---

## 📁 Project Structure

```text
ecommerce-pricing-intelligence/
├── assets/
│   ├── 01_revenue_by_brand.png          # Top 10 brands by estimated revenue proxy
│   ├── 02_price_distribution.png        # Price distribution across subcategories
│   └── 03_laptop_ram_pricing.png        # Average laptop price by RAM capacity
├── data/
│   ├── raw/
│   │   └── ecommerce_raw.csv            # Raw scraped product catalog
│   └── processed/
│       └── ecommerce_clean.csv          # Cleaned & feature-engineered dataset
├── reports/
│   ├── ecommerce_clean_data.xlsx        # Clean dataset export (sheet: Clean_Products)
│   └── executive_pricing_report.xlsx    # Multi-sheet executive report with Excel formulas
├── sql/
│   └── analysis_queries.sql             # 5 PostgreSQL analytical queries (CTE & Window Functions)
├── src/
│   ├── scraper.py                       # Web scraper with pagination handling
│   ├── cleaner.py                       # Data cleaning & regex feature engineering
│   ├── db_loader.py                     # PostgreSQL loader via SQLAlchemy
│   └── visualize_and_report.py          # Dark-theme charts & OpenPyXL Excel generator
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 📈 Key Analytical Visuals

### 1. Top 10 Brands by Estimated Revenue Proxy
> **Dell (`$155.5K`)**, **Asus (`$145.5K`)**, dan **Lenovo (`$139.0K`)** mendominasi total proksi pendapatan katalog, mencerminkan kombinasi SKU berharga menengah-tinggi dan volume ulasan yang kuat.

![Top 10 Brands by Estimated Revenue](assets/01_revenue_by_brand.png)

### 2. Product Price Distribution by Subcategory
> Kategori **Laptops** memiliki rentang harga terluas dengan rata-rata `$909.39` dan menyumbang **`$748,938.20` (~92.6%)** dari total estimasi pendapatan, sedangkan **Tablets** dan **Touch Phones** bermain di segmen `$232`–`$401`.

![Product Price Distribution by Subcategory](assets/02_price_distribution.png)

### 3. Average Laptop Price by RAM Capacity
> Analisis *hardware pricing premium* menunjukkan korelasi positif yang jelas antara peningkatan kapasitas **RAM** dan kenaikan harga rata-rata unit laptop.

![Average Laptop Price by RAM Capacity](assets/03_laptop_ram_pricing.png)

---

## 🐘 Database Schema & SQL Analytics

Data dimuat ke dalam tabel **`fact_products`** di PostgreSQL (`product_id` sebagai `PRIMARY KEY`) dengan kolom utama:
`product_id`, `category`, `subcategory`, `brand`, `product_name`, `price_usd`, `price_tier`, `rating`, `review_count`, `est_revenue_usd`, `ram_gb`, `storage_gb`, `description`, `product_url`, `scraped_at`.

Kueri analitik pada [`sql/analysis_queries.sql`](sql/analysis_queries.sql) mencakup:
1. **Executive Summary per Subcategory** — Menghitung total SKU, min/avg/max harga, total ulasan, dan persentase pangsa pendapatan (`SUM(...) OVER ()`).
2. **Top 10 Brands Ranking** — Menggunakan **CTE** (`brand_metrics`) dan `RANK() OVER (ORDER BY est_revenue DESC)`.
3. **Pricing Tier Segmentation** — Membandingkan performa *Budget*, *Mid-Range*, dan *Premium* berdasarkan rating dan rata-rata ulasan per SKU.
4. **Top 3 Products per Subcategory** — Menggunakan `DENSE_RANK() OVER (PARTITION BY subcategory ORDER BY est_revenue_usd DESC, rating DESC)`.
5. **Hardware Spec Pricing Premium** — Mengukur rata-rata harga dan rating laptop berdasarkan kombinasi `ram_gb` dan `storage_gb`.

---

## 📊 Executive Excel Deliverables

File [`reports/executive_pricing_report.xlsx`](reports/executive_pricing_report.xlsx) dibuat otomatis menggunakan **Pandas + OpenPyXL** dan berisi 3 *worksheet*:
- **`Executive_Summary`**: Ringkasan performa per kategori & subkategori, dilengkapi header bergaya korporat, format mata uang (`$#,##0.00`), serta baris **`GRAND TOTAL / AVG`** dengan formula Excel dinamis (`=SUM(...)` dan `=AVERAGE(...)`).
- **`Brand_Performance`**: Agregasi performa seluruh `28` merek diurutkan berdasarkan `Est_Revenue_USD`.
- **`Clean_Dataset`**: Seluruh `147` baris data produk bersih siap untuk eksplorasi *ad-hoc* atau *pivot table*.

---

## 🛠️ Tech Stack

| Komponen | Teknologi / Library |
| :--- | :--- |
| **Language** | Python 3.x |
| **Web Scraping** | `requests`, `beautifulsoup4` |
| **Data Processing** | `pandas`, `numpy`, `re` (Regex) |
| **Database & ORM** | PostgreSQL, `sqlalchemy`, `psycopg2-binary` |
| **Visualization** | `matplotlib`, `seaborn` |
| **Excel Reporting** | `openpyxl` |

---

## 🚀 How to Run Locally

### 1. Clone Repository & Install Dependencies
```bash
git clone https://github.com/al-DataEngineer/ecommerce-pricing-intelligence.git
cd ecommerce-pricing-intelligence
pip install -r requirements.txt
```

### 2. Jalankan Pipeline Extract, Transform & Reporting
```bash
# 1. Scrape katalog produk -> data/raw/ecommerce_raw.csv
python src/scraper.py

# 2. Cleaning & Feature Engineering -> data/processed/ecommerce_clean.csv & reports/ecommerce_clean_data.xlsx
python src/cleaner.py

# 3. Generate grafik & laporan Excel eksekutif -> assets/*.png & reports/executive_pricing_report.xlsx
python src/visualize_and_report.py
```

### 3. (Opsional) Load ke PostgreSQL Lokal
1. Pastikan service **PostgreSQL** aktif dan buat database `ecommerce_analytics`.
2. Sesuaikan `DB_USER`, `DB_PASSWORD`, `DB_HOST`, dan `DB_PORT` di [`src/db_loader.py`](src/db_loader.py).
3. Jalankan loader dan eksplorasi kueri di [`sql/analysis_queries.sql`](sql/analysis_queries.sql):
```bash
python src/db_loader.py
```

---

<div align="center">
  <p>Dibuat oleh <b>Ahmad Alimin</b> • <a href="https://github.com/al-DataEngineer">GitHub</a> • <a href="https://www.linkedin.com/in/ahmad-alimin">LinkedIn</a></p>
</div>
