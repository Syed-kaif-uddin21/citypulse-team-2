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
        labels = ["0% (Full Price)", "1%–10% (Low)", "11%–20% (Medium)", ">20% (Deep)"]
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


def plot_monthly_trend(completed):
    """5. Line chart of monthly Net Revenue with MoM growth annotations."""
    monthly = completed.groupby("Order_Month")["Net_Revenue"].sum().sort_index()
    mom_growth = monthly.pct_change() * 100

    plt.figure(figsize=(10, 5))
    plt.plot(monthly.index, monthly.values, marker="o", color="#2b6cb0", linewidth=2)

    for month, rev, growth in zip(monthly.index, monthly.values, mom_growth.values):
        if pd.notna(growth):
            plt.text(
                month,
                rev + 600,
                f"{growth:+.1f}%",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    plt.title("Monthly Net Revenue Trend & MoM Growth (2025)")
    plt.xlabel("Order Month")
    plt.ylabel("Net Revenue ($)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("reports/05_monthly_trend.png", dpi=150)
    plt.close()


def plot_day_of_week(completed):
    """6. Bar chart of order count by weekday (Monday to Sunday)."""
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    dow_counts = (
        completed["Order_DayOfWeek"]
        .value_counts()
        .reindex(day_order)
    )

    plt.figure(figsize=(9, 5))
    plt.bar(dow_counts.index, dow_counts.values, color="#dd6b20")
    plt.title("Completed Order Count by Day of Week")
    plt.xlabel("Day of Week")
    plt.ylabel("Order Count")
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig("reports/06_day_of_week.png", dpi=150)
    plt.close()


def plot_segment_value(completed):
    """7. Grouped bar chart comparing Net Revenue and AOV by customer segment."""
    seg = (
        completed.groupby("Customer_Segment")
        .agg(Net_Revenue=("Net_Revenue", "sum"), AOV=("Net_Revenue", "mean"))
        .sort_values(by="Net_Revenue", ascending=False)
    )

    x = list(range(len(seg)))
    width = 0.35

    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax2 = ax1.twinx()

    bars1 = ax1.bar(
        [i - width / 2 for i in x],
        seg["Net_Revenue"],
        width=width,
        color="#2b6cb0",
        label="Net Revenue ($)",
    )
    bars2 = ax2.bar(
        [i + width / 2 for i in x],
        seg["AOV"],
        width=width,
        color="#38a169",
        label="AOV ($)",
    )

    ax1.set_title("Net Revenue and AOV by Customer Segment")
    ax1.set_xlabel("Customer Segment")
    ax1.set_ylabel("Total Net Revenue ($)", color="#2b6cb0")
    ax2.set_ylabel("Average Order Value ($)", color="#38a169")
    ax1.set_xticks(x)
    ax1.set_xticklabels(seg.index)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

    plt.tight_layout()
    plt.savefig("reports/07_segment_value.png", dpi=150)
    plt.close()


def plot_order_status(df):
    """8. Pie chart of order status distribution."""
    status_counts = df["Order_Status"].value_counts()

    plt.figure(figsize=(7, 6))
    plt.pie(
        status_counts.values,
        labels=status_counts.index,
        autopct="%1.1f%%",
        startangle=140,
    )
    plt.title("Order Status Distribution")
    plt.tight_layout()
    plt.savefig("reports/08_order_status.png", dpi=150)
    plt.close()


def plot_delivery_vs_rating(df):
    """9. Line chart of mean Customer Rating by Delivery Days."""
    delivery_rating = (
        df.groupby("Delivery_Days")["Customer_Rating"]
        .mean()
        .sort_index()
    )

    plt.figure(figsize=(8, 5))
    plt.plot(
        delivery_rating.index,
        delivery_rating.values,
        marker="o",
        color="#e53e3e",
        linewidth=2,
    )
    plt.title("Mean Customer Rating by Delivery Days")
    plt.xlabel("Delivery Days")
    plt.ylabel("Mean Customer Rating (1.0 - 5.0)")
    plt.ylim(1.0, 5.0)
    plt.xticks(delivery_rating.index)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("reports/09_delivery_vs_rating.png", dpi=150)
    plt.close()


def plot_discount_tier(completed):
    """10. Bar chart of Average Net Revenue per Order by discount tier."""
    tier_order = ["0% (Full Price)", "1%–10% (Low)", "11%–20% (Medium)", ">20% (Deep)"]
    tier_rev = (
        completed.groupby("Discount_Tier", observed=False)["Net_Revenue"]
        .mean()
        .reindex(tier_order)
    )

    plt.figure(figsize=(8, 5))
    plt.bar(tier_rev.index.astype(str), tier_rev.values, color="#319795")
    plt.title("Average Net Revenue per Order by Discount Tier")
    plt.xlabel("Discount Tier")
    plt.ylabel("Average Net Revenue ($)")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig("reports/10_discount_tier.png", dpi=150)
    plt.close()


def plot_payment_by_city(completed):
    """11. Stacked bar chart of payment method share (%) by city."""
    city_payment_pct = (
        pd.crosstab(
            completed["Store_City"], completed["Payment_Method"], normalize="index"
        )
        * 100
    )

    ax = city_payment_pct.plot(kind="bar", stacked=True, figsize=(9, 6))
    ax.set_title("Payment Method Share (%) by Store City")
    ax.set_xlabel("Store City")
    ax.set_ylabel("Share of Completed Orders (%)")
    plt.xticks(rotation=0)
    plt.legend(title="Payment Method", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig("reports/11_payment_by_city.png", dpi=150)
    plt.close()


def main():
    print("=" * 55)
    print("CITY PULSE - BI CHART GENERATION")
    print("=" * 55)

    df = load_data()
    completed = df[df["Order_Status"] == "Completed"].copy()

    plot_kpi_summary(completed)
    plot_city_revenue(completed)
    plot_category_revenue(completed)
    plot_top5_skus(completed)
    plot_monthly_trend(completed)
    plot_day_of_week(completed)
    plot_segment_value(completed)
    plot_order_status(df)
    plot_delivery_vs_rating(df)
    plot_discount_tier(completed)
    plot_payment_by_city(completed)

    print("Successfully generated all 11 charts in reports/!")
    print("=" * 55)


if __name__ == "__main__":
    main()
