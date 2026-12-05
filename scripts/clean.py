import pandas as pd
import numpy as np


def main():
    print("=" * 55)
    print("CITY PULSE - DATA CLEANING PIPELINE")
    print("=" * 55)

    # Load the raw dataset
    df = pd.read_csv("data/raw_data.csv")
    initial_rows = len(df)
    print(f"1. Loaded raw_data.csv: {initial_rows} rows, {len(df.columns)} columns")

    # ---------------------------------------------------------
    # Objective 1: Deduplication
    # ---------------------------------------------------------
    # Remove exact duplicate rows first
    df = df.drop_duplicates()
    after_exact_dups = len(df)

    # Strip spaces in Transaction_ID and keep only the first occurrence of each ID
    df["Transaction_ID"] = df["Transaction_ID"].str.strip()
    df = df.drop_duplicates(subset=["Transaction_ID"], keep="first")
    after_id_dups = len(df)
    print(
        f"2. Deduplication: removed {initial_rows - after_exact_dups} exact duplicates "
        f"and {after_exact_dups - after_id_dups} duplicate Transaction_IDs"
    )

    # ---------------------------------------------------------
    # Objective 2: Whitespace & Text Casing Standardization
    # ---------------------------------------------------------
    # Strip leading and trailing spaces from all text columns
    text_columns = df.select_dtypes(include=["object", "string"]).columns
    for col in text_columns:
        df[col] = df[col].str.strip()

    # Standardize casing for Customer_Segment, Product_Category, and Order_Status
    df["Customer_Segment"] = df["Customer_Segment"].str.title()
    # Keep 'VIP' in uppercase instead of 'Vip'
    df["Customer_Segment"] = df["Customer_Segment"].replace({"Vip": "VIP"})

    df["Product_Category"] = df["Product_Category"].str.title()
    df["Order_Status"] = df["Order_Status"].str.title()

    # Standardize Payment_Method abbreviations and missing values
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

    # ---------------------------------------------------------
    # Objective 3: Store City Normalization
    # ---------------------------------------------------------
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

    # ---------------------------------------------------------
    # Objective 4: Multi-Format Date Parsing & Validation
    # ---------------------------------------------------------
    before_date_drop = len(df)
    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"], format="mixed", dayfirst=True, errors="coerce"
    )
    df = df.dropna(subset=["Order_Date"])
    print(
        f"5. Parsed Order_Date: dropped {before_date_drop - len(df)} rows with missing/invalid dates"
    )

    # ---------------------------------------------------------
    # Objective 5: Numeric String Sanitization
    # ---------------------------------------------------------
    # Convert word numbers in Quantity to digits, then to numeric
    df["Quantity"] = df["Quantity"].replace({"two": "2", "three": "3"})
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

    # Remove '$' and ',' from Unit_Price, then convert to numeric
    df["Unit_Price"] = (
        df["Unit_Price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")

    # Remove ' days' from Delivery_Days, then convert to numeric
    df["Delivery_Days"] = (
        df["Delivery_Days"].astype(str).str.replace(" days", "", regex=False)
    )
    df["Delivery_Days"] = pd.to_numeric(df["Delivery_Days"], errors="coerce")
    print("6. Sanitized numeric columns (Quantity, Unit_Price, Delivery_Days)")

    # ---------------------------------------------------------
    # Objective 6: Discount Percentage Normalization
    # ---------------------------------------------------------
    # Remove '%' symbol and convert to numeric
    df["Discount_Pct"] = (
        df["Discount_Pct"].astype(str).str.replace("%", "", regex=False)
    )
    df["Discount_Pct"] = pd.to_numeric(df["Discount_Pct"], errors="coerce")

    # Fill missing discounts with 0.0
    df["Discount_Pct"] = df["Discount_Pct"].fillna(0.0)

    # Convert whole numbers (like 10 or 15) into decimals (0.10 or 0.15)
    df.loc[df["Discount_Pct"] > 1, "Discount_Pct"] = df["Discount_Pct"] / 100

    # Reset invalid discounts (< 0 or > 0.80) to 0.0
    invalid_discount = (df["Discount_Pct"] < 0) | (df["Discount_Pct"] > 0.80)
    df.loc[invalid_discount, "Discount_Pct"] = 0.0
    print("7. Normalized Discount_Pct to decimals between 0.0 and 0.80")

    # ---------------------------------------------------------
    # Objective 7: Domain-Driven Missing Value Imputation
    # ---------------------------------------------------------
    # Fill missing Store_Zone using Store_City
    city_to_zone = {
        "Mumbai": "West",
        "Pune": "West",
        "Bengaluru": "South",
        "Hyderabad": "South",
        "Delhi": "North",
    }
    df["Store_Zone"] = df["Store_Zone"].fillna(df["Store_City"].map(city_to_zone))

    # Fill missing Customer_ID and Customer_Segment
    df["Customer_ID"] = df["Customer_ID"].fillna("GUEST")
    df["Customer_Segment"] = df["Customer_Segment"].fillna("Regular")

    # Replace Unit_Price <= 0 with NaN and fill with median price per Product_SKU
    df.loc[df["Unit_Price"] <= 0, "Unit_Price"] = np.nan
    sku_median_price = df.groupby("Product_SKU")["Unit_Price"].transform("median")
    df["Unit_Price"] = df["Unit_Price"].fillna(sku_median_price)
    print("8. Imputed missing Store_Zone, Customer_ID, Customer_Segment, and Unit_Price")

    # ---------------------------------------------------------
    # Objective 8: Quantity & Delivery Outlier Handling
    # ---------------------------------------------------------
    before_qty_filter = len(df)
    df = df[(df["Quantity"] > 0) & (df["Quantity"] <= 100)].copy()
    df["Quantity"] = df["Quantity"].astype(int)

    # Replace negative Delivery_Days with NaN and fill with column median
    df.loc[df["Delivery_Days"] < 0, "Delivery_Days"] = np.nan
    median_delivery = int(df["Delivery_Days"].median())
    df["Delivery_Days"] = df["Delivery_Days"].fillna(median_delivery).astype(int)
    print(
        f"9. Handled Quantity & Delivery outliers: dropped {before_qty_filter - len(df)} "
        f"invalid quantity rows; imputed Delivery_Days with median ({median_delivery})"
    )

    # ---------------------------------------------------------
    # Objective 9: Customer Rating Validation & Imputation
    # ---------------------------------------------------------
    invalid_rating = (df["Customer_Rating"] < 1.0) | (df["Customer_Rating"] > 5.0)
    df.loc[invalid_rating, "Customer_Rating"] = np.nan

    category_median_rating = df.groupby("Product_Category")["Customer_Rating"].transform(
        "median"
    )
    df["Customer_Rating"] = df["Customer_Rating"].fillna(category_median_rating).round(1)
    print("10. Validated and imputed Customer_Rating by Product_Category median")

    # ---------------------------------------------------------
    # Objective 10: Feature Engineering & Clean Export
    # ---------------------------------------------------------
    df["Gross_Revenue"] = (df["Quantity"] * df["Unit_Price"]).round(2)
    df["Net_Revenue"] = (df["Gross_Revenue"] * (1 - df["Discount_Pct"])).round(2)
    df["Order_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
    df["Order_DayOfWeek"] = df["Order_Date"].dt.day_name()

    # Reset index cleanly and check for any remaining nulls
    df = df.reset_index(drop=True)
    total_nulls = df.isna().sum().sum()

    # Save cleaned dataset
    output_path = "data/cleaned_data.csv"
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


if __name__ == "__main__":
    main()
