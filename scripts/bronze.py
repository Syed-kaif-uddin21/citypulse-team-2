import os
import pandas as pd

# File paths
RAW_PATH = os.path.join("data", "raw_data.csv")
BRONZE_PATH = os.path.join("data", "bronze_data.csv")

# Mapping tables for standardizing text values
CITY_MAP = {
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

ZONE_MAP = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North",
}

SEGMENT_MAP = {
    "vip": "VIP",
    "loyalty": "Loyalty",
    "regular": "Regular",
    "new": "New",
}

PAYMENT_MAP = {
    "cc": "Credit Card",
    "credit card": "Credit Card",
    "dc": "Debit Card",
    "debit card": "Debit Card",
    "wallet": "Digital Wallet",
    "digital wallet": "Digital Wallet",
    "upi": "UPI",
    "cash": "Cash",
}

WORD_NUMBERS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
}


def clean_discount(value):
    """Convert discount strings/numbers into a decimal between 0.0 and 0.80."""
    if pd.isna(value):
        return 0.0

    text = str(value).strip()
    if text == "":
        return 0.0

    has_percent = text.endswith("%")
    if has_percent:
        text = text[:-1].strip()

    try:
        num = float(text)
    except ValueError:
        return 0.0

    if has_percent or num > 1.0:
        num = num / 100.0

    if num < 0.0 or num > 0.80:
        return 0.0

    return round(num, 4)


def clean_text_columns(df):
    """Strip whitespace and standardize category, status, segment, city, and payment text."""
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
        df[col] = df[col].replace("", pd.NA)

    df["Product_Category"] = df["Product_Category"].str.title()
    df["Order_Status"] = df["Order_Status"].str.title()

    df["Customer_Segment"] = (
        df["Customer_Segment"]
        .str.lower()
        .map(SEGMENT_MAP)
        .fillna(df["Customer_Segment"].str.title())
    )

    df["Store_City"] = (
        df["Store_City"]
        .str.lower()
        .map(CITY_MAP)
        .fillna(df["Store_City"].str.title())
    )

    df["Payment_Method"] = (
        df["Payment_Method"]
        .str.lower()
        .map(PAYMENT_MAP)
        .fillna("Unknown")
    )
    return df


def main():
    df = pd.read_csv(RAW_PATH)
    print(f"[Start] Raw rows: {len(df)}")

    # 1. Deduplication
    df["Transaction_ID"] = df["Transaction_ID"].astype(str).str.strip()
    df = df.drop_duplicates()
    print(f"[Step 1a] After removing exact duplicates: {len(df)}")

    df = df.drop_duplicates(subset=["Transaction_ID"], keep="first")
    print(f"[Step 1b] After removing duplicate Transaction_IDs: {len(df)}")

    # 2 & 3. Whitespace, casing, payment, and city normalization
    df = clean_text_columns(df)

    # 4. Multi-format date parsing & validation
    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"], format="mixed", dayfirst=True, errors="coerce"
    )
    df = df.dropna(subset=["Order_Date"])
    print(f"[Step 4] After dropping invalid/missing Order_Date: {len(df)}")

    # 5. Numeric string sanitization
    qty_text = df["Quantity"].astype(str).str.strip().str.lower().replace(WORD_NUMBERS)
    df["Quantity"] = pd.to_numeric(qty_text, errors="coerce")

    price_text = (
        df["Unit_Price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    df["Unit_Price"] = pd.to_numeric(price_text, errors="coerce")

    delivery_text = (
        df["Delivery_Days"]
        .astype(str)
        .str.replace("days", "", case=False, regex=False)
        .str.strip()
    )
    df["Delivery_Days"] = pd.to_numeric(delivery_text, errors="coerce")

    # 6. Discount percentage normalization
    df["Discount_Pct"] = df["Discount_Pct"].apply(clean_discount)

    # 7. Domain-driven missing value imputation
    df["Store_Zone"] = df["Store_Zone"].fillna(df["Store_City"].map(ZONE_MAP))
    df["Customer_ID"] = df["Customer_ID"].fillna("GUEST")
    df["Customer_Segment"] = df["Customer_Segment"].fillna("Regular")

    df.loc[df["Unit_Price"] <= 0, "Unit_Price"] = pd.NA
    sku_median_price = df.groupby("Product_SKU")["Unit_Price"].transform("median")
    df["Unit_Price"] = df["Unit_Price"].fillna(sku_median_price)
    df["Unit_Price"] = df["Unit_Price"].fillna(df["Unit_Price"].median()).round(2)

    # 8. Quantity & delivery outlier handling
    df = df[(df["Quantity"] > 0) & (df["Quantity"] <= 100)]
    df["Quantity"] = df["Quantity"].astype(int)
    print(f"[Step 8] After filtering Quantity outliers (<=0 or >100): {len(df)}")

    df.loc[df["Delivery_Days"] < 0, "Delivery_Days"] = pd.NA
    delivery_median = int(round(df["Delivery_Days"].median()))
    df["Delivery_Days"] = df["Delivery_Days"].fillna(delivery_median).astype(int)

    # 9. Customer rating validation & imputation
    df["Customer_Rating"] = pd.to_numeric(df["Customer_Rating"], errors="coerce")
    df.loc[(df["Customer_Rating"] < 1.0) | (df["Customer_Rating"] > 5.0), "Customer_Rating"] = pd.NA
    cat_median_rating = df.groupby("Product_Category")["Customer_Rating"].transform("median")
    df["Customer_Rating"] = df["Customer_Rating"].fillna(cat_median_rating)
    df["Customer_Rating"] = df["Customer_Rating"].fillna(df["Customer_Rating"].median()).round(1)

    # 10. Verification & clean export
    df = df.reset_index(drop=True)
    remaining_nulls = int(df.isna().sum().sum())
    print(f"[Step 10] Remaining null values: {remaining_nulls}")
    if remaining_nulls > 0:
        print(df.isna().sum())
        raise ValueError("Cleaned data still contains null values!")

    os.makedirs(os.path.dirname(BRONZE_PATH), exist_ok=True)
    df.to_csv(BRONZE_PATH, index=False)
    print(f"[Done] Saved {len(df)} clean rows to {BRONZE_PATH}")


if __name__ == "__main__":
    main()
