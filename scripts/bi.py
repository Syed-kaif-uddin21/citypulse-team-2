import os
import pandas as pd
import matplotlib.pyplot as plt


def load_data():
    """Load silver_data.csv (or fallback to cleaned_data.csv) and ensure reports/ exists."""
    os.makedirs("reports", exist_ok=True)

    if os.path.exists("data/silver_data.csv"):
        df = pd.read_csv("data/silver_data.csv")
    else:
        df = pd.read_csv("data/cleaned_data.csv")

    if "Discount_Tier" not in df.columns:
        bins = [-0.01, 0.0, 0.10, 0.20, 1.0]
        labels = ["0% (Full Price)", "1%-10% (Low)", "11%-20% (Medium)", ">20% (Deep)"]
        df["Discount_Tier"] = pd.cut(df["Discount_Pct"], bins=bins, labels=labels)

    return df


def plot_kpi_summary(completed):
    """1. Executive KPI summary table image."""
    total_orders = len(completed)
    total_units = int(completed["Quantity"].sum())
    gross_rev = completed["Gross_Revenue"].sum()
    net_rev = completed["Net_Revenue"].sum()
    total_discount = gross_rev - net_rev
    aov = completed["Net_Revenue"].mean()

    rows = [
        ["Total Completed Orders", f"{total_orders:,}"],
        ["Total Units Sold", f"{total_units:,}"],
        ["Gross Revenue", f"${gross_rev:,.2f}"],
        ["Total Discount Amount", f"${total_discount:,.2f}"],
        ["Net Revenue", f"${net_rev:,.2f}"],
        ["Average Order Value (AOV)", f"${aov:,.2f}"],
    ]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.axis("off")
    ax.set_title("City Pulse - Executive KPI Summary (Completed Orders)", fontsize=13, fontweight="bold", pad=12)

    table = ax.table(
        cellText=rows,
        colLabels=["Metric", "Value"],
        cellLoc="left",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.8)

    plt.tight_layout()
    plt.savefig("reports/01_kpi_summary.png", dpi=150)
    plt.close()


def plot_city_revenue(completed):
    """2. Bar chart of Net Revenue by city with % share labels."""
    city_rev = (
        completed.groupby("Store_City")["Net_Revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    total_rev = city_rev.sum()

    plt.figure(figsize=(8, 5))
    bars = plt.bar(city_rev.index, city_rev.values, color="#2b6cb0")

    for bar, val in zip(bars, city_rev.values):
        share = (val / total_rev) * 100
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            val + (total_rev * 0.005),
            f"{share:.1f}%",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.title("Net Revenue by Store City")
    plt.xlabel("Store City")
    plt.ylabel("Net Revenue ($)")
    plt.tight_layout()
    plt.savefig("reports/02_city_revenue.png", dpi=150)
    plt.close()


def plot_category_revenue(completed):
    """3. Horizontal bar chart of Net Revenue by product category."""
    cat_rev = (
        completed.groupby("Product_Category")["Net_Revenue"]
        .sum()
        .sort_values(ascending=True)
    )

    plt.figure(figsize=(8, 5))
    plt.barh(cat_rev.index, cat_rev.values, color="#2f855a")
    plt.title("Net Revenue by Product Category")
    plt.xlabel("Net Revenue ($)")
    plt.ylabel("Product Category")
    plt.tight_layout()
    plt.savefig("reports/03_category_revenue.png", dpi=150)
    plt.close()


def plot_top5_skus(completed):
    """4. Bar chart of the Top 5 SKUs by Net Revenue."""
    top5 = (
        completed.groupby("Product_SKU")["Net_Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
    )

    plt.figure(figsize=(8, 5))
    plt.bar(top5.index, top5.values, color="#805ad5")
    plt.title("Top 5 SKUs by Net Revenue")
    plt.xlabel("Product SKU")
    plt.ylabel("Net Revenue ($)")
    plt.tight_layout()
    plt.savefig("reports/04_top5_skus.png", dpi=150)
    plt.close()


def main():
    df = load_data()
    completed = df[df["Order_Status"] == "Completed"].copy()

    plot_kpi_summary(completed)
    plot_city_revenue(completed)
    plot_category_revenue(completed)
    plot_top5_skus(completed)
    print("Generated charts 1-4 in reports/")


if __name__ == "__main__":
    main()
