"""
City Pulse - Gold Layer
Reads enriched data from data/silver_data.csv, prints business summaries,
and exports Gold-layer CSV files to reports/.

Run from the project root:
    python scripts/gold.py
"""

from pathlib import Path
import pandas as pd


# Resolve paths from this script so it works regardless of the terminal's
# current working directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "data" / "silver_data.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"

WEEKDAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]
SEGMENTS = ["VIP", "Loyalty", "Regular", "New"]
ORDER_STATUSES = ["Completed", "Returned", "Cancelled", "Pending"]
DISCOUNT_TIERS = [
    "0% (Full Price)",
    "1%–10% (Low)",
    "11%–20% (Medium)",
    ">20% (Deep)",
]


def print_section(title: str) -> None:
    """Print a clear heading for each analysis section."""
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def save_summary(df: pd.DataFrame, filename: str) -> None:
    """Save a summary DataFrame in the reports directory."""
    path = REPORTS_DIR / filename
    df.to_csv(path, index=False)
    print(f"Saved: {path.relative_to(PROJECT_ROOT)}")


def show_table(df: pd.DataFrame) -> None:
    """Print a readable version of a summary table."""
    if df.empty:
        print("No data available for this summary.")
    else:
        print(df.to_string(index=False, float_format=lambda value: f"{value:,.2f}"))


def require_columns(df: pd.DataFrame, columns: list[str]) -> None:
    """Stop with a useful message if the Silver dataset is missing fields."""
    missing = [column for column in columns if column not in df.columns]
    if missing:
        raise ValueError(
            "silver_data.csv is missing required column(s): "
            + ", ".join(missing)
            + ". Run the Silver layer and check its output."
        )


def main() -> None:
    print_section("CITY PULSE - GOLD LAYER BUSINESS ANALYSIS")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"{INPUT_FILE} not found. Run bronze.py and silver.py first."
        )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT_FILE)

    required = [
        "Transaction_ID", "Order_Date", "Store_City", "Store_Zone",
        "Customer_ID", "Customer_Segment", "Product_Category",
        "Product_SKU", "Quantity", "Gross_Revenue", "Net_Revenue",
        "Discount_Pct", "Payment_Method", "Order_Status",
        "Customer_Rating", "Delivery_Days", "Order_Month",
        "Order_DayOfWeek", "Discount_Tier",
    ]
    require_columns(df, required)

    # Make numeric calculations reliable if a CSV column was read as text.
    numeric_columns = [
        "Quantity", "Gross_Revenue", "Net_Revenue", "Discount_Pct",
        "Customer_Rating", "Delivery_Days",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    completed = df[df["Order_Status"].eq("Completed")].copy()
    if completed.empty:
        raise ValueError("No Completed orders found in silver_data.csv.")

    total_net_revenue = completed["Net_Revenue"].sum()
    total_gross_revenue = completed["Gross_Revenue"].sum()
    total_completed_orders = len(completed)

    # 1. Executive topline KPIs
    print_section("1. EXECUTIVE TOPLINE KPIs - COMPLETED ORDERS")
    total_units = completed["Quantity"].sum()
    total_discount = (completed["Gross_Revenue"] - completed["Net_Revenue"]).sum()
    aov = total_net_revenue / total_completed_orders

    kpis = pd.DataFrame({
        "KPI": [
            "Total Completed Orders",
            "Total Units Sold",
            "Gross Revenue",
            "Total Discount Amount",
            "Net Revenue",
            "Average Order Value (AOV)",
        ],
        "Value": [
            total_completed_orders, total_units, total_gross_revenue,
            total_discount, total_net_revenue, aov,
        ],
    })
    show_table(kpis)
    save_summary(kpis, "gold_kpi_summary.csv")

    # 2. City and zone revenue leaderboard
    print_section("2. CITY & ZONE REVENUE LEADERBOARD")
    city = (
        completed.groupby(["Store_Zone", "Store_City"], dropna=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Order_Count=("Transaction_ID", "count"),
        )
        .reset_index()
    )
    city["AOV"] = city["Net_Revenue"] / city["Order_Count"]
    city["Revenue_Share_%"] = (
        city["Net_Revenue"] / total_net_revenue * 100
        if total_net_revenue else 0
    )
    city = city.sort_values("Net_Revenue", ascending=False).reset_index(drop=True)
    city.insert(0, "Rank", range(1, len(city) + 1))
    show_table(city)
    save_summary(city, "gold_city_leaderboard.csv")

    zone = (
        completed.groupby("Store_Zone", dropna=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Order_Count=("Transaction_ID", "count"),
        )
        .reset_index()
    )
    zone["AOV"] = zone["Net_Revenue"] / zone["Order_Count"]
    zone["Revenue_Share_%"] = (
        zone["Net_Revenue"] / total_net_revenue * 100
        if total_net_revenue else 0
    )
    zone = zone.sort_values("Net_Revenue", ascending=False)
    show_table(zone)
    save_summary(zone, "gold_zone_leaderboard.csv")

    # 3. Category and top SKU performance
    print_section("3. CATEGORY & TOP SKU PERFORMANCE")
    category = (
        completed.groupby("Product_Category", dropna=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Units_Sold=("Quantity", "sum"),
            Average_Discount_Pct=("Discount_Pct", "mean"),
        )
        .reset_index()
        .sort_values("Net_Revenue", ascending=False)
    )
    category["Average_Discount_Pct"] *= 100
    show_table(category)
    save_summary(category, "gold_category_performance.csv")

    top_skus = (
        completed.groupby("Product_SKU", dropna=False)
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Units_Sold=("Quantity", "sum"),
        )
        .reset_index()
        .sort_values("Net_Revenue", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )
    top_skus.insert(0, "Rank", range(1, len(top_skus) + 1))
    show_table(top_skus)
    save_summary(top_skus, "gold_top5_skus.csv")

    # 4. Monthly revenue trend and month-over-month growth
    print_section("4. MONTHLY REVENUE TREND & MoM GROWTH")
    monthly = (
        completed.groupby("Order_Month")
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Order_Count=("Transaction_ID", "count"),
        )
        .reset_index()
    )
    monthly["_month_sort"] = pd.to_datetime(
        monthly["Order_Month"], format="%Y-%m", errors="coerce"
    )
    monthly = monthly.sort_values("_month_sort").drop(columns="_month_sort")
    monthly["MoM_Growth_%"] = monthly["Net_Revenue"].pct_change() * 100
    show_table(monthly)
    save_summary(monthly, "gold_monthly_trend.csv")

    if not monthly.empty:
        best_month = monthly.loc[monthly["Net_Revenue"].idxmax()]
        worst_month = monthly.loc[monthly["Net_Revenue"].idxmin()]
        print(
            f"Best month: {best_month['Order_Month']} "
            f"(${best_month['Net_Revenue']:,.2f})"
        )
        print(
            f"Worst month: {worst_month['Order_Month']} "
            f"(${worst_month['Net_Revenue']:,.2f})"
        )

    # 5. Day-of-week behavior and weekend/weekday comparison
    print_section("5. DAY-OF-WEEK SHOPPING BEHAVIOR")
    weekday = (
        completed.groupby("Order_DayOfWeek")
        .agg(
            Order_Count=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
        )
        .reindex(WEEKDAYS)
        .rename_axis("Day")
        .reset_index()
    )
    weekday["Order_Count"] = weekday["Order_Count"].fillna(0).astype(int)
    weekday["Net_Revenue"] = weekday["Net_Revenue"].fillna(0)
    weekday["AOV"] = (
        weekday["Net_Revenue"] / weekday["Order_Count"].replace(0, pd.NA)
    )
    show_table(weekday)
    save_summary(weekday, "gold_day_of_week.csv")

    completed["Day_Type"] = completed["Order_DayOfWeek"].map(
        lambda day: "Weekend" if day in ["Saturday", "Sunday"] else "Weekday"
    )
    weekend = (
        completed.groupby("Day_Type")
        .agg(
            Order_Count=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
            Active_Days=("Order_Date", "nunique"),
        )
        .reset_index()
    )
    weekend["AOV"] = weekend["Net_Revenue"] / weekend["Order_Count"]
    weekend["Orders_Per_Day"] = weekend["Order_Count"] / weekend["Active_Days"]
    weekend["Revenue_Per_Day"] = weekend["Net_Revenue"] / weekend["Active_Days"]
    show_table(weekend)
    save_summary(weekend, "gold_weekday_weekend.csv")

    if not weekday.empty and weekday["Order_Count"].max() > 0:
        peak = weekday.loc[weekday["Order_Count"].idxmax()]
        print(f"Peak traffic day: {peak['Day']} ({peak['Order_Count']} orders)")

    # 6. Customer segment value and repeat customer rate
    print_section("6. CUSTOMER SEGMENT VALUE & REPEAT RATE")
    segment = (
        completed.groupby("Customer_Segment")
        .agg(
            Net_Revenue=("Net_Revenue", "sum"),
            Order_Count=("Transaction_ID", "count"),
            Average_Discount_Pct=("Discount_Pct", "mean"),
        )
    )
    segment["AOV"] = segment["Net_Revenue"] / segment["Order_Count"]
    segment["Average_Discount_Pct"] *= 100

    known_customers = completed[completed["Customer_ID"].ne("GUEST")].copy()
    customer_orders = (
        known_customers.groupby(["Customer_Segment", "Customer_ID"])
        .size()
        .rename("Completed_Order_Count")
        .reset_index()
    )
    repeat_rate = (
        customer_orders.assign(
            Is_Repeat=customer_orders["Completed_Order_Count"] > 1
        )
        .groupby("Customer_Segment")["Is_Repeat"]
        .mean()
        * 100
    )
    segment["Repeat_Customer_Rate_%"] = repeat_rate
    segment = segment.reindex(SEGMENTS).rename_axis("Customer_Segment").reset_index()
    show_table(segment)
    save_summary(segment, "gold_customer_segments.csv")

    # 7. Fulfillment, returns, cancellations, and revenue loss
    print_section("7. ORDER FULFILLMENT & RETURN/CANCELLATION AUDIT")
    status_distribution = (
        df["Order_Status"].value_counts(normalize=True)
        .reindex(ORDER_STATUSES, fill_value=0)
        .mul(100)
        .rename_axis("Order_Status")
        .reset_index(name="Share_%")
    )
    show_table(status_distribution)
    save_summary(status_distribution, "gold_order_status_overall.csv")

    category_status = (
        pd.crosstab(
            df["Product_Category"],
            df["Order_Status"],
            normalize="index",
        )
        .mul(100)
        .reindex(columns=ORDER_STATUSES, fill_value=0)
        .reset_index()
    )
    show_table(category_status)
    save_summary(category_status, "gold_order_status_by_category.csv")

    lost_orders = df[df["Order_Status"].isin(["Returned", "Cancelled"])].copy()
    revenue_lost = (
        lost_orders.groupby("Order_Status")["Gross_Revenue"]
        .sum()
        .reindex(["Returned", "Cancelled"], fill_value=0)
        .rename("Gross_Revenue_Lost")
        .reset_index()
    )
    total_lost = revenue_lost["Gross_Revenue_Lost"].sum()
    all_gross = df["Gross_Revenue"].sum()
    revenue_lost["Share_of_All_Gross_Revenue_%"] = (
        revenue_lost["Gross_Revenue_Lost"] / all_gross * 100
        if all_gross else 0
    )
    show_table(revenue_lost)
    print(f"Total gross revenue lost: {total_lost:,.2f}")
    print(
        "Share of all gross revenue lost: "
        f"{(total_lost / all_gross * 100) if all_gross else 0:,.2f}%"
    )
    save_summary(revenue_lost, "gold_revenue_lost.csv")

    # 8. Delivery speed versus customer satisfaction
    print_section("8. DELIVERY SPEED vs CUSTOMER SATISFACTION")
    correlation = df["Delivery_Days"].corr(df["Customer_Rating"])
    correlation_summary = pd.DataFrame({
        "Metric": ["Pearson correlation: Delivery_Days vs Customer_Rating"],
        "Value": [correlation],
    })
    print(f"Pearson correlation: {correlation:.4f}" if pd.notna(correlation)
          else "Pearson correlation: unavailable")
    save_summary(correlation_summary, "gold_delivery_rating_correlation.csv")

    delivery = df[df["Delivery_Days"].between(0, 7)].copy()
    delivery_summary = (
        delivery.groupby("Delivery_Days")
        .agg(
            Mean_Customer_Rating=("Customer_Rating", "mean"),
            Order_Count=("Transaction_ID", "count"),
        )
        .reindex(range(0, 8))
        .rename_axis("Delivery_Days")
        .reset_index()
    )
    show_table(delivery_summary)
    save_summary(delivery_summary, "gold_delivery_rating_breakdown.csv")

    # 9. Discount tier elasticity
    print_section("9. DISCOUNT TIER ELASTICITY ANALYSIS")
    discount = (
        completed.groupby("Discount_Tier", observed=False)
        .agg(
            Order_Count=("Transaction_ID", "count"),
            Average_Units_Per_Order=("Quantity", "mean"),
            Average_Net_Revenue_Per_Order=("Net_Revenue", "mean"),
        )
        .reindex(DISCOUNT_TIERS)
        .rename_axis("Discount_Tier")
        .reset_index()
    )
    show_table(discount)
    save_summary(discount, "gold_discount_tier.csv")

    # 10. Payment adoption and city cross-tabulation
    print_section("10. PAYMENT METHOD ADOPTION & CITY CROSS-TABULATION")
    payment = (
        completed.groupby("Payment_Method", dropna=False)
        .agg(
            Transaction_Count=("Transaction_ID", "count"),
            Net_Revenue=("Net_Revenue", "sum"),
        )
        .reset_index()
    )
    payment["Revenue_Share_%"] = (
        payment["Net_Revenue"] / total_net_revenue * 100
        if total_net_revenue else 0
    )
    payment["AOV"] = payment["Net_Revenue"] / payment["Transaction_Count"]
    payment = payment.sort_values("Net_Revenue", ascending=False)
    show_table(payment)
    save_summary(payment, "gold_payment_method.csv")

    payment_city = (
        pd.crosstab(
            completed["Payment_Method"],
            completed["Store_City"],
            normalize="columns",
        )
        .mul(100)
        .reset_index()
    )
    show_table(payment_city)
    save_summary(payment_city, "gold_payment_by_city.csv")

    print_section("GOLD LAYER COMPLETE")
    print(f"Input rows: {len(df):,}")
    print(f"Completed orders analysed for sales KPIs: {len(completed):,}")
    print(f"Gold CSV reports saved in: {REPORTS_DIR}")


if __name__ == "__main__":
    main()
