import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

CLEAN_CSV_PATH = "data/processed/ecommerce_clean.csv"
REPORT_XLSX_PATH = "reports/executive_pricing_report.xlsx"
ASSETS_DIR = "assets"

# Konfigurasi Tema Dark Cinematic untuk Grafik GitHub README
plt.rcParams["figure.facecolor"] = "#0d1117"
plt.rcParams["axes.facecolor"] = "#161b22"
plt.rcParams["axes.edgecolor"] = "#30363d"
plt.rcParams["axes.labelcolor"] = "#e2e8f0"
plt.rcParams["xtick.color"] = "#94a3b8"
plt.rcParams["ytick.color"] = "#94a3b8"
plt.rcParams["text.color"] = "#f8fafc"
plt.rcParams["font.sans-serif"] = "DejaVu Sans"

def generate_charts(df):
    os.makedirs(ASSETS_DIR, exist_ok=True)

    # ---------------------------------------------------------
    # CHART 1: Top 10 Brands by Estimated Revenue (USD)
    # ---------------------------------------------------------
    top_brands = (
        df.groupby("brand", as_index=False)
        .agg(est_revenue=("est_revenue_usd", "sum"), sku_count=("product_id", "count"))
        .sort_values("est_revenue", ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    bars = sns.barplot(
        data=top_brands,
        x="est_revenue",
        y="brand",
        palette="cool",
        ax=ax
    )
    ax.set_title("Top 10 Brands by Estimated Revenue Proxy (USD)", fontsize=14, fontweight="bold", pad=15, color="#38bdf8")
    ax.set_xlabel("Estimated Revenue (USD)", fontsize=11)
    ax.set_ylabel("")
    ax.grid(axis="x", linestyle="--", alpha=0.2, color="#94a3b8")
    sns.despine(top=True, right=True)

    for container in ax.containers:
        ax.bar_label(container, fmt="$%.0f", padding=5, fontsize=9, color="#e2e8f0")

    plt.xlim(0, top_brands["est_revenue"].max() * 1.15)
    plt.tight_layout()
    plt.savefig(f"{ASSETS_DIR}/01_revenue_by_brand.png", dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # CHART 2: Price Distribution & Rating across Subcategories
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    sns.boxplot(
        data=df,
        x="subcategory",
        y="price_usd",
        palette=["#38bdf8", "#f97316", "#10b981"],
        width=0.45,
        boxprops=dict(alpha=0.85),
        ax=ax
    )
    sns.stripplot(
        data=df,
        x="subcategory",
        y="price_usd",
        color="#f8fafc",
        alpha=0.6,
        size=5,
        jitter=True,
        ax=ax
    )
    ax.set_title("Product Price Distribution by Subcategory (USD)", fontsize=14, fontweight="bold", pad=15, color="#38bdf8")
    ax.set_xlabel("Product Subcategory", fontsize=11)
    ax.set_ylabel("Price (USD)", fontsize=11)
    ax.grid(axis="y", linestyle="--", alpha=0.2, color="#94a3b8")
    sns.despine(top=True, right=True)

    plt.tight_layout()
    plt.savefig(f"{ASSETS_DIR}/02_price_distribution.png", dpi=300)
    plt.close()

    # ---------------------------------------------------------
    # CHART 3: Laptop Pricing by RAM Capacity & Rating
    # ---------------------------------------------------------
    laptops = df[(df["subcategory"] == "Laptops") & (df["ram_gb"].notna())].copy()
    laptops["ram_label"] = laptops["ram_gb"].astype(int).astype(str) + " GB RAM"

    ram_order = (
        laptops.groupby("ram_gb")["ram_label"]
        .first()
        .sort_index()
        .tolist()
    )

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    sns.barplot(
        data=laptops,
        x="ram_label",
        y="price_usd",
        order=ram_order,
        estimator=np.mean,
        errorbar=None,
        palette="viridis",
        ax=ax
    )
    ax.set_title("Average Laptop Price by RAM Capacity (USD)", fontsize=14, fontweight="bold", pad=15, color="#38bdf8")
    ax.set_xlabel("Memory (RAM)", fontsize=11)
    ax.set_ylabel("Average Price (USD)", fontsize=11)
    ax.grid(axis="y", linestyle="--", alpha=0.2, color="#94a3b8")
    sns.despine(top=True, right=True)

    for container in ax.containers:
        ax.bar_label(container, fmt="$%.2f", padding=4, fontsize=9, color="#e2e8f0")

    plt.ylim(0, laptops.groupby("ram_gb")["price_usd"].mean().max() * 1.15)
    plt.tight_layout()
    plt.savefig(f"{ASSETS_DIR}/03_laptop_ram_pricing.png", dpi=300)
    plt.close()

    print("✅ 3 Grafik berhasil disimpan di folder assets/")

def generate_excel_report(df):
    os.makedirs("reports", exist_ok=True)

    # Buat tabel ringkasan kategori dan merek
    subcat_summary = (
        df.groupby(["category", "subcategory"], as_index=False)
        .agg(
            Total_SKU=("product_id", "count"),
            Avg_Price_USD=("price_usd", "mean"),
            Total_Reviews=("review_count", "sum"),
            Est_Revenue_USD=("est_revenue_usd", "sum"),
            Avg_Rating=("rating", "mean")
        )
        .sort_values("Est_Revenue_USD", ascending=False)
    )

    brand_summary = (
        df.groupby("brand", as_index=False)
        .agg(
            Total_SKU=("product_id", "count"),
            Avg_Price_USD=("price_usd", "mean"),
            Total_Reviews=("review_count", "sum"),
            Est_Revenue_USD=("est_revenue_usd", "sum"),
            Avg_Rating=("rating", "mean")
        )
        .sort_values("Est_Revenue_USD", ascending=False)
    )

    # Tulis ke Excel
    with pd.ExcelWriter(REPORT_XLSX_PATH, engine="openpyxl") as writer:
        subcat_summary.to_excel(writer, sheet_name="Executive_Summary", index=False, startrow=4)
        brand_summary.to_excel(writer, sheet_name="Brand_Performance", index=False, startrow=1)
        df.to_excel(writer, sheet_name="Clean_Dataset", index=False)

    # Styling & Penambahan Formula Excel Dinamis dengan OpenPyXL
    wb = load_workbook(REPORT_XLSX_PATH)
    ws_exec = wb["Executive_Summary"]

    # Judul Header Report
    ws_exec["A1"] = "E-COMMERCE PRICING & SALES INTELLIGENCE REPORT"
    ws_exec["A1"].font = Font(size=14, bold=True, color="0F172A")
    ws_exec["A2"] = "Automated Pipeline: Requests + BeautifulSoup -> Pandas -> PostgreSQL -> Excel"
    ws_exec["A2"].font = Font(size=10, italic=True, color="475569")

    # Tambahkan baris Total menggunakan rumus SUM & AVERAGE Excel
    last_row = 5 + len(subcat_summary)
    ws_exec[f"A{last_row + 1}"] = "GRAND TOTAL / AVG"
    ws_exec[f"C{last_row + 1}"] = f"=SUM(C6:C{last_row})"
    ws_exec[f"D{last_row + 1}"] = f"=AVERAGE(D6:D{last_row})"
    ws_exec[f"E{last_row + 1}"] = f"=SUM(E6:E{last_row})"
    ws_exec[f"F{last_row + 1}"] = f"=SUM(F6:F{last_row})"
    ws_exec[f"G{last_row + 1}"] = f"=AVERAGE(G6:G{last_row})"

    # Styling Header & Total Row
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(color="38BDF8", bold=True)
    total_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1")
    )

    for col_idx in range(1, 8):
        cell = ws_exec.cell(row=5, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

        tot_cell = ws_exec.cell(row=last_row + 1, column=col_idx)
        tot_cell.fill = total_fill
        tot_cell.font = Font(bold=True)
        tot_cell.border = thin_border

    # Format angka mata uang & desimal
    for row_idx in range(6, last_row + 2):
        ws_exec.cell(row=row_idx, column=4).number_format = "$#,##0.00"
        ws_exec.cell(row=row_idx, column=6).number_format = "$#,##0.00"
        ws_exec.cell(row=row_idx, column=7).number_format = "0.00"

    # Auto-fit lebar kolom di semua sheet
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        for col in ws.columns:
            max_len = max((len(str(cell.value)) for cell in col if cell.value is not None), default=10)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    wb.save(REPORT_XLSX_PATH)
    print(f"✅ Laporan Excel terformat & berformula disimpan di: {REPORT_XLSX_PATH}")

if __name__ == "__main__":
    df_clean = pd.read_csv(CLEAN_CSV_PATH)
    generate_charts(df_clean)
    generate_excel_report(df_clean)
    print("\n🎉 TAHAP 4 SELESAI! Grafik dan Laporan Excel siap dipakai.")