import pandas as pd
import numpy as np


def remove_duplicates(df):
    """Objective 1: Remove exact duplicate rows and duplicate Transaction_IDs."""
    start_rows = len(df)
    df = df.drop_duplicates()
    after_exact_dups = len(df)

    df["Transaction_ID"] = df["Transaction_ID"].str.strip()
    df = df.drop_duplicates(subset=["Transaction_ID"], keep="first")
    after_id_dups = len(df)

    print(
        f"2. Deduplication: removed {start_rows - after_exact_dups} exact duplicates "
        f"and {after_exact_dups - after_id_dups} duplicate Transaction_IDs"
    )
    return df


def standardize_text_and_payment(df):
    """Objective 2: Strip whitespace, standardize casing, and normalize Payment_Method."""
    text_columns = df.select_dtypes(include=["object", "string"]).columns
    for col in text_columns:
        df[col] = df[col].str.strip()

    df["Customer_Segment"] = df["Customer_Segment"].str.title()
    df["Customer_Segment"] = df["Customer_Segment"].replace({"Vip": "VIP"})
    df["Product_Category"] = df["Product_Category"].str.title()
    df["Order_Status"] = df["Order_Status"].str.title()

    df["Payment_Method"] = df["Payment_Method"].str.lower()
    payment_map = {
        "cc": "Credit Card",
        "credit card": "Credit Card",
        "dc": "Debit Card",
        "debit card": "Debit Card",
        "wallet": "Digital Wallet",
        "digital wallet": "Digital Wallet",
        "upi": "UPI",
        "cash": "Cash",
    }
    df["Payment_Method"] = df["Payment_Method"].replace(payment_map)
    df["Payment_Method"] = df["Payment_Method"].fillna("Unknown")

    print("3. Standardized text casing, whitespace, and Payment_Method values")
    return df


def normalize_store_city(df):
    """Objective 3: Map Store_City variants and typos to 5 canonical city names."""
    df["Store_City"] = df["Store_City"].str.lower()
    city_map = {
        "mumbai": "Mumbai",
        "mumabi": "Mumbai",
        "pune": "Pune",
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "delhi": "Delhi",
        "new delhi": "Delhi",
        "hyderabad": "Hyderabad",
        "hyd": "Hyderabad",
    }
    df["Store_City"] = df["Store_City"].replace(city_map)

    print("4. Normalized Store_City names to 5 canonical cities")
    return df


def parse_order_dates(df):
    """Objective 4: Parse mixed Order_Date formats and drop missing/invalid dates."""
    before_date_drop = len(df)
    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"], format="mixed", dayfirst=True, errors="coerce"
    )
    df = df.dropna(subset=["Order_Date"])

    print(
        f"5. Parsed Order_Date: dropped {before_date_drop - len(df)} rows with missing/invalid dates"
    )
    return df


def sanitize_numeric_strings(df):
    """Objective 5: Clean text artifacts from Quantity, Unit_Price, and Delivery_Days."""
    df["Quantity"] = df["Quantity"].replace({"two": "2", "three": "3"})
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

    df["Unit_Price"] = (
        df["Unit_Price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")

    df["Delivery_Days"] = (
        df["Delivery_Days"].astype(str).str.replace(" days", "", regex=False)
    )
    df["Delivery_Days"] = pd.to_numeric(df["Delivery_Days"], errors="coerce")

    print("6. Sanitized numeric columns (Quantity, Unit_Price, Delivery_Days)")
    return df


def normalize_discount_pct(df):
    """Objective 6: Standardize Discount_Pct to decimal fractions between 0.0 and 0.80."""
    df["Discount_Pct"] = (
        df["Discount_Pct"].astype(str).str.replace("%", "", regex=False)
    )
    df["Discount_Pct"] = pd.to_numeric(df["Discount_Pct"], errors="coerce")
    df["Discount_Pct"] = df["Discount_Pct"].fillna(0.0)

    df.loc[df["Discount_Pct"] > 1, "Discount_Pct"] = df["Discount_Pct"] / 100

    invalid_discount = (df["Discount_Pct"] < 0) | (df["Discount_Pct"] > 0.80)
    df.loc[invalid_discount, "Discount_Pct"] = 0.0

    print("7. Normalized Discount_Pct to decimals between 0.0 and 0.80")
    return df


def impute_missing_values(df):
    """Objective 7: Fill missing Store_Zone, Customer_ID, Customer_Segment, and Unit_Price."""
    city_to_zone = {
        "Mumbai": "West",
        "Pune": "West",
        "Bengaluru": "South",
        "Hyderabad": "South",
        "Delhi": "North",
    }
    df["Store_Zone"] = df["Store_Zone"].fillna(df["Store_City"].map(city_to_zone))
    df["Customer_ID"] = df["Customer_ID"].fillna("GUEST")
    df["Customer_Segment"] = df["Customer_Segment"].fillna("Regular")

    df.loc[df["Unit_Price"] <= 0, "Unit_Price"] = np.nan
    sku_median_price = df.groupby("Product_SKU")["Unit_Price"].transform("median")
    df["Unit_Price"] = df["Unit_Price"].fillna(sku_median_price)

    print("8. Imputed missing Store_Zone, Customer_ID, Customer_Segment, and Unit_Price")
    return df


def handle_quantity_and_delivery_outliers(df):
    """Objective 8: Filter invalid Quantity values and impute negative/missing Delivery_Days."""
    before_qty_filter = len(df)
    df = df[(df["Quantity"] > 0) & (df["Quantity"] <= 100)].copy()
    df["Quantity"] = df["Quantity"].astype(int)

    df.loc[df["Delivery_Days"] < 0, "Delivery_Days"] = np.nan
    median_delivery = int(df["Delivery_Days"].median())
    df["Delivery_Days"] = df["Delivery_Days"].fillna(median_delivery).astype(int)

    print(
        f"9. Handled Quantity & Delivery outliers: dropped {before_qty_filter - len(df)} "
        f"invalid quantity rows; imputed Delivery_Days with median ({median_delivery})"
    )
    return df


def validate_and_impute_ratings(df):
    """Objective 9: Reset out-of-range Customer_Rating values and impute by category median."""
    invalid_rating = (df["Customer_Rating"] < 1.0) | (df["Customer_Rating"] > 5.0)
    df.loc[invalid_rating, "Customer_Rating"] = np.nan

    category_median_rating = df.groupby("Product_Category")["Customer_Rating"].transform(
        "median"
    )
    df["Customer_Rating"] = df["Customer_Rating"].fillna(category_median_rating).round(1)

    print("10. Validated and imputed Customer_Rating by Product_Category median")
    return df


def engineer_features_and_export(df, initial_rows, output_path="data/cleaned_data.csv"):
    """Objective 10: Add derived revenue/date columns, print audit summary, and export CSV."""
    df["Gross_Revenue"] = (df["Quantity"] * df["Unit_Price"]).round(2)
    df["Net_Revenue"] = (df["Gross_Revenue"] * (1 - df["Discount_Pct"])).round(2)
    df["Order_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
    df["Order_DayOfWeek"] = df["Order_Date"].dt.day_name()

    df = df.reset_index(drop=True)
    total_nulls = df.isna().sum().sum()

    df.to_csv(output_path, index=False)

    print("\n" + "-" * 55)
    print("CLEANING AUDIT SUMMARY")
    print("-" * 55)
    print(f"Initial raw rows   : {initial_rows}")
    print(f"Final clean rows   : {len(df)}")
    print(f"Total rows removed : {initial_rows - len(df)}")
    print(f"Remaining nulls    : {total_nulls}")
    print(f"Saved cleaned data : {output_path}")
    print("=" * 55)
    return df


def main():
    print("=" * 55)
    print("CITY PULSE - DATA CLEANING PIPELINE")
    print("=" * 55)

    df = pd.read_csv("data/raw_data.csv")
    initial_rows = len(df)
    print(f"1. Loaded raw_data.csv: {initial_rows} rows, {len(df.columns)} columns")

    df = remove_duplicates(df)
    df = standardize_text_and_payment(df)
    df = normalize_store_city(df)
    df = parse_order_dates(df)
    df = sanitize_numeric_strings(df)
    df = normalize_discount_pct(df)
    df = impute_missing_values(df)
    df = handle_quantity_and_delivery_outliers(df)
    df = validate_and_impute_ratings(df)
    df = engineer_features_and_export(df, initial_rows)


if __name__ == "__main__":
    main()
