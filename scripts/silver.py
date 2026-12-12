import pandas as pd

df = pd.read_csv("data/bronze_data.csv", parse_dates=["Order_Date"])

df["Gross_Revenue"] = df["Quantity"] * df["Unit_Price"]
df["Net_Revenue"] = df["Gross_Revenue"] * (1 - df["Discount_Pct"])
df["Discount_Amount"] = df["Gross_Revenue"] - df["Net_Revenue"]

df["Order_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
df["Order_DayOfWeek"] = df["Order_Date"].dt.day_name()
df["Is_Weekend"] = df["Order_DayOfWeek"].isin(["Saturday", "Sunday"])

bins = [-1, 0, 0.10, 0.20, 1]
names = ["0% (Full Price)", "1%–10% (Low)", "11%–20% (Medium)", ">20% (Deep)"]
df["Discount_Tier"] = pd.cut(df["Discount_Pct"], bins=bins, labels=names)

df["Is_Guest"] = df["Customer_ID"] == "GUEST"

lost = df["Order_Status"].isin(["Returned", "Cancelled"])
df["Revenue_Lost"] = df["Gross_Revenue"].where(lost, 0)

cols = ["Unit_Price", "Gross_Revenue", "Net_Revenue", "Discount_Amount", "Revenue_Lost"]
df[cols] = df[cols].round(2)

n = df.isnull().sum().sum()

if n == 0:
    df.to_csv("data/silver_data.csv", index=False)
    print("Null values:", n)
    print("Columns:", list(df.columns))
    print("Shape:", df.shape)
    print("Saved data/silver_data.csv")
else:
    print("Found null values, file not saved")
    print(df.isnull().sum())
