<div align="center">
  <h1>📊 E-Commerce Pricing & Sales Intelligence Pipeline</h1>
  <p><b>End-to-End Data Analytics Project: Web Scraping • Data Engineering • PostgreSQL • Python Visualization • Executive Excel Reporting</b></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
    <img src="https://img.shields.io/badge/BeautifulSoup-4B8BBE?style=for-the-badge&logo=python&logoColor=white" />
    <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
    <img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white" />
    <img src="https://img.shields.io/badge/Seaborn_%26_Matplotlib-38bdf8?style=for-the-badge&logo=python&logoColor=0f172a" />
    <img src="https://img.shields.io/badge/Excel_Reporting-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white" />
  </p>
</div>

---

### 🎯 Project Overview & Business Problem
Dalam pasar e-commerce elektronik yang kompetitif, menentukan strategi harga (*pricing strategy*) membutuhkan pemahaman mendalam mengenai posisi harga kompetitor, spesifikasi perangkat keras, serta volume ulasan pelanggan sebagai proksi permintaan pasar. 

Proyek ini membangun **automated data pipeline** dari nol untuk mengumpulkan data katalog produk elektronik (Laptops, Tablets, Touch Phones), membersihkannya, menyimpannya ke dalam database relasional **PostgreSQL**, serta menghasilkan insight analitik dalam bentuk visualisasi statistik dan laporan eksekutif **Excel**.

---

### 🏗️ Data Pipeline Architecture

```text
[Web Catalog (HTML)] ──▶ src/scraper.py (Requests + BeautifulSoup)
                               │
                               ▼
                      data/raw/ecommerce_raw.csv (147 SKUs)
                               │
                               ▼
                      src/cleaner.py (Pandas + Regex Feature Engineering)
                               │
                 ┌─────────────┴─────────────┐
                 ▼                           ▼
   src/db_loader.py (PostgreSQL)    src/visualize_and_report.py
                 │                           │
                 ▼                           ├──▶ assets/*.png (High-Res Charts)
      sql/analysis_queries.sql               └──▶ reports/executive_pricing_report.xlsx