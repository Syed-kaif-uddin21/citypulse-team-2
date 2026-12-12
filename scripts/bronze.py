
# ============================================
# CITY PULSE - BRONZE LAYER
# Purpose: Clean the raw retail dataset
# ============================================

import pandas as pd
import numpy as np
from pathlib import Path

# 1. Set project file paths
PROJECT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_DIR / "data" / "raw_data.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "bronze_data.csv"


# 2. Function to print cleaning audit
def audit(step, before, after):
    print(f"{step}: {before} -> {after} rows")


# 3. Read raw data
print("\n========== BRONZE LAYER STARTED ==========")

df = pd.read_csv(INPUT_FILE)

print("Original dataset shape:", df.shape)

# Convert empty spaces into missing values
for column in df.select_dtypes(include="object").columns:
    df[column] = df[column].replace(r"^\s*$", np.nan, regex=True)

# 4. Remove exact duplicate records
before = len(df)

df = df.drop_duplicates()

audit("Exact duplicates removed", before, len(df))


# 5. Remove extra spaces from text columns
for column in df.select_dtypes(include="object").columns:
    df[column] = df[column].str.strip()

# Standardize text casing
text_columns = [
    "Customer_Segment",
    "Product_Category",
    "Order_Status"
]

for column in text_columns:
    df[column] = df[column].str.title()


# 6. Standardize payment methods
payment_mapping = {
    "cc": "Credit Card",
    "credit card": "Credit Card",
    "dc": "Debit Card",
    "debit card": "Debit Card",
    "wallet": "Digital Wallet",
    "digital wallet": "Digital Wallet",
    "upi": "UPI",
    "cash": "Cash"
}

df["Payment_Method"] = (
    df["Payment_Method"]
    .str.lower()
    .map(payment_mapping)
    .fillna("Unknown")
)


# 7. Standardize city names
city_mapping = {
    "mumbai": "Mumbai",
    "mumabi": "Mumbai",
    "pune": "Pune",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["Store_City"] = (
    df["Store_City"]
    .str.lower()
    .map(city_mapping)
)


# 8. Parse and validate dates
before = len(df)

df["Order_Date"] = pd.to_datetime(
    df["Order_Date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

df = df.dropna(subset=["Order_Date"])

audit("Invalid dates removed", before, len(df))


# 9. Convert quantity words into numbers
df["Quantity"] = (
    df["Quantity"]
    .str.lower()
    .replace({
        "two": "2",
        "three": "3"
    })
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)


# 10. Clean unit prices
df["Unit_Price"] = (
    df["Unit_Price"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)

df["Unit_Price"] = pd.to_numeric(
    df["Unit_Price"],
    errors="coerce"
)


# 11. Clean delivery days
df["Delivery_Days"] = (
    df["Delivery_Days"]
    .str.replace(" days", "", regex=False)
    .str.strip()
)

df["Delivery_Days"] = pd.to_numeric(
    df["Delivery_Days"],
    errors="coerce"
)


# 12. Normalize discount percentages
def clean_discount(value):

    if pd.isna(value):
        return 0.0

    value = str(value).strip()

    if "%" in value:
        value = value.replace("%", "")
        number = pd.to_numeric(value, errors="coerce")

        if pd.isna(number):
            return 0.0

        number = number / 100

    else:
        number = pd.to_numeric(value, errors="coerce")

        if pd.isna(number):
            return 0.0

        if number > 1:
            number = number / 100

    if number < 0 or number > 0.80:
        return 0.0

    return float(number)


df["Discount_Pct"] = df["Discount_Pct"].apply(
    clean_discount
)


# 13. Remove invalid quantities
before = len(df)

df = df.dropna(subset=["Quantity"])

df = df[
    (df["Quantity"] > 0) &
    (df["Quantity"] <= 100)
]

df["Quantity"] = df["Quantity"].astype(int)

audit("Invalid quantities removed", before, len(df))


# 14. Resolve duplicate transaction IDs
before = len(df)

df = df.drop_duplicates(
    subset=["Transaction_ID"],
    keep="first"
)

audit("Duplicate transaction IDs removed", before, len(df))


# 15. Fill missing store zones
zone_mapping = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North"
}

df["Store_Zone"] = df["Store_Zone"].fillna(
    df["Store_City"].map(zone_mapping)
)


# 16. Fill missing customer details
df["Customer_ID"] = df["Customer_ID"].fillna("GUEST")

df["Customer_Segment"] = df["Customer_Segment"].fillna(
    "Regular"
)


# 17. Fix and impute unit prices
df.loc[df["Unit_Price"] <= 0, "Unit_Price"] = np.nan

overall_price_median = df["Unit_Price"].median()

price_medians = df.groupby("Product_SKU")[
    "Unit_Price"
].transform("median")

df["Unit_Price"] = df["Unit_Price"].fillna(
    price_medians
)

df["Unit_Price"] = df["Unit_Price"].fillna(
    overall_price_median
)


# 18. Fix delivery days
df.loc[df["Delivery_Days"] < 0, "Delivery_Days"] = np.nan

delivery_median = df["Delivery_Days"].median()

df["Delivery_Days"] = df["Delivery_Days"].fillna(
    delivery_median
)

df["Delivery_Days"] = df["Delivery_Days"].astype(int)


# 19. Validate and impute customer ratings
df.loc[
    (df["Customer_Rating"] < 1.0) |
    (df["Customer_Rating"] > 5.0),
    "Customer_Rating"
] = np.nan

rating_medians = df.groupby("Product_Category")[
    "Customer_Rating"
].transform("median")

overall_rating_median = df["Customer_Rating"].median()

df["Customer_Rating"] = df["Customer_Rating"].fillna(
    rating_medians
)

df["Customer_Rating"] = df["Customer_Rating"].fillna(
    overall_rating_median
).round(1)


# 20. Final verification
print("\n========== CLEANING VERIFICATION ==========")

print("Final dataset shape:", df.shape)

print("\nMissing values in each column:")
print(df.isnull().sum())

if df.isnull().sum().sum() > 0:
    raise ValueError(
        "Cleaning incomplete: missing values still exist."
    )

print("\nAll missing values have been handled!")

# 21. Export cleaned dataset
df.to_csv(OUTPUT_FILE, index=False)

print("\nCleaned data saved successfully!")
print("Output:", OUTPUT_FILE)

print("\n========== BRONZE LAYER COMPLETED ==========")
