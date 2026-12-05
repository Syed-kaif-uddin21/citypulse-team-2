# Capstone Project: City Pulse — Omnichannel Retail Analytics

## 1. Project Overview
* **Project Name:** City Pulse
* **Industry Domain:** Retail (Multi-City Omnichannel Operations)
* **Primary Technology:** Python (`pandas`, `numpy`)
* **Development Environment:** Visual Studio Code (VS Code)
* **Dataset:** `data/raw_data.csv` (1,235 raw retail transaction records across 5 major cities in 2025)

**Business Context:**  
City Pulse is a fast-growing omnichannel retail chain operating flagship stores and rapid-delivery hubs across **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**. Leadership has exported a year of Point-of-Sale (POS) and e-commerce order logs (`city_pulse_retail/raw_data.csv`), but manual store entries, legacy POS integrations, and missing fields have corrupted the dataset. Your mission is to build a reproducible, script-driven **Pandas data engineering and analytics pipeline** in VS Code that cleans the raw data and surfaces actionable commercial insights.

---

## 2. Required Project Structure
Create the following exact directory and file hierarchy in your VS Code workspace before writing code:

```text
city-pulse/
├── readme.md
├── setup.sh
├── requirement.txt
├── data/
│   └── raw_data.csv
└── scripts/
    ├── clean.py
    └── analysis.py
```

*(Note: When `scripts/clean.py` executes, it should save the processed dataset to `data/cleaned_data.csv` so `scripts/analysis.py` can ingest it cleanly.)*

---

## 3. VS Code Setup & Environment Guidelines

### Step 1: Initialize Workspace in VS Code
1. Create a folder named `city-pulse` on your machine and place the provided `city_pulse_retail/raw_data.csv` inside `city-pulse/data/`.
2. Open VS Code, go to **File > Open Folder...**, and select `city-pulse`.
3. Open the VS Code Integrated Terminal using `` Ctrl+` `` (Windows/Linux) or `` Cmd+` `` (macOS).

### Step 2: Configure `requirement.txt`
Create `requirement.txt` in the project root with the core dependencies:
```text
pandas>=2.0.0
numpy>=1.24.0
```

### Step 3: Configure `setup.sh`
Create `setup.sh` in the project root to automate directory creation, virtual environment setup, and package installation:
```bash
#!/usr/bin/env bash
set -e

echo "Initializing City Pulse project structure..."
mkdir -p data scripts

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "Virtual environment created at .venv"
fi

source .venv/bin/activate
pip install --upgrade pip
pip install -r requirement.txt

echo "Setup complete! Activate environment with: source .venv/bin/activate"
```
*(Windows users can run `setup.sh` via Git Bash in VS Code, or activate via `.venv\Scripts\activate`.)*

### Step 4: Select Interpreter & Run Pipeline in VS Code
1. Run `bash setup.sh` in the VS Code terminal.
2. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on macOS), type **Python: Select Interpreter**, and choose `./.venv/bin/python`.
3. Create `readme.md` documenting your project overview, setup steps, cleaning rules, and key analytical findings.
4. Execute the pipeline sequentially from the project root:
   ```bash
   python scripts/clean.py
   python scripts/analysis.py
   ```

---

## 4. Dataset Schema (`data/raw_data.csv`)

| Column Name | Expected Type | Description & Known Data Anomalies |
| :--- | :--- | :--- |
| `Transaction_ID` | `str` | Unique order identifier (`TXN-10001` onward); contains exact duplicate rows and duplicate IDs. |
| `Order_Date` | `datetime64` | Transaction date across 2025; mixed formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `Mon DD, YYYY`, `YYYY/MM/DD`), nulls, and invalid dates (`2025-02-30`, `INVALID_DATE`). |
| `Store_City` | `str` | Store location; inconsistent casing, extra whitespace, and typos (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`). |
| `Store_Zone` | `str` | Geographic region (`West`, `South`, `North`); ~7% missing values. |
| `Customer_ID` | `str` | Customer identifier (`CUST-XXXX`); extra spaces and missing values for walk-in guests. |
| `Customer_Segment` | `str` | Tier (`VIP`, `Loyalty`, `Regular`, `New`); casing/spacing inconsistencies and missing values. |
| `Product_Category` | `str` | Merchandise department (`Electronics`, `Apparel`, `Groceries`, `Home & Kitchen`, `Beauty & Personal Care`); inconsistent casing/spacing. |
| `Product_SKU` | `str` | Stock Keeping Unit code (e.g., `SKU-EL-101`). |
| `Quantity` | `int` | Units purchased; includes negative numbers, zeros, text numbers (`two`, `three`), and extreme entry errors (`500`, `999`). |
| `Unit_Price` | `float` | Price per unit in USD; includes `$` symbols, commas, negative prices, and missing values. |
| `Discount_Pct` | `float` | Promotional discount; mixed representations (`0.15`, `15%`, `10`), negative/excessive values (`-0.1`, `150`), and nulls. |
| `Payment_Method` | `str` | Tender type (`UPI`, `Credit Card`, `Debit Card`, `Digital Wallet`, `Cash`); abbreviations (`CC`, `DC`, `Wallet`), mixed case, and nulls. |
| `Order_Status` | `str` | Fulfillment state (`Completed`, `Returned`, `Cancelled`, `Pending`); inconsistent casing. |
| `Customer_Rating` | `float` | Post-purchase satisfaction score (`1.0` to `5.0`); includes nulls and out-of-bounds values (`0.0`, `-1.0`, `6.5`, `7.5`). |
| `Delivery_Days` | `int` | Fulfillment lead time in days; includes `' days'` text suffixes, negative values (`-2`), and nulls. |

---

## 5. Data Cleaning Objectives (`scripts/clean.py`)

Implement all **10 cleaning objectives** in `scripts/clean.py` using `pandas`:

1. **Deduplication:** Remove exact duplicate records (`drop_duplicates()`) and resolve duplicate `Transaction_ID` entries by retaining the first valid record.
2. **Whitespace & Text Casing Standardization:** Strip leading/trailing whitespace across all string columns and standardize casing (`Title Case` for `Customer_Segment`, `Product_Category`, and `Order_Status`). Standardize `Payment_Method` abbreviations and casing (`'cc'`/`'credit card'` $\rightarrow$ `'Credit Card'`, `'dc'` $\rightarrow$ `'Debit Card'`, `'wallet'` $\rightarrow$ `'Digital Wallet'`, `'upi'` $\rightarrow$ `'UPI'`, `'cash'` $\rightarrow$ `'Cash'`, and missing values $\rightarrow$ `'Unknown'`).
3. **Store City Normalization:** Map all spelling variants, typos, and whitespace anomalies in `Store_City` to 5 canonical city names: `'Mumbai'` (`'Mumabi'`), `'Pune'`, `'Bengaluru'` (`'Bangalore'`), `'Delhi'` (`'New Delhi'`), and `'Hyderabad'` (`'hyd'`).
4. **Multi-Format Date Parsing & Validation:** Parse `Order_Date` across mixed date formats (`pd.to_datetime(..., format='mixed', dayfirst=True, errors='coerce')`) and drop rows where `Order_Date` is missing or unparseable (`NaT`).
5. **Numeric String Sanitization:** Convert word-based quantities (`'two'` $\rightarrow$ `2`, `'three'` $\rightarrow$ `3`) to numeric; strip `$` and `,` characters from `Unit_Price`; strip `' days'` suffixes from `Delivery_Days`; coerce all three columns to numeric types.
6. **Discount Percentage Normalization:** Standardize `Discount_Pct` into clean decimal fractions between `0.0` and `0.80` by parsing `%` strings (`'15%'` $\rightarrow$ `0.15`), rescaling whole numbers (`10` $\rightarrow$ `0.10`), filling missing values with `0.0`, and resetting invalid values (`< 0` or `> 0.80`) to `0.0`.
7. **Domain-Driven Missing Value Imputation:** Impute missing `Store_Zone` values from `Store_City` (`Mumbai`/`Pune` $\rightarrow$ `'West'`, `Bengaluru`/`Hyderabad` $\rightarrow$ `'South'`, `Delhi` $\rightarrow$ `'North'`); fill missing `Customer_ID` with `'GUEST'`; fill missing `Customer_Segment` with `'Regular'`; replace `Unit_Price <= 0` with `NaN` and impute missing `Unit_Price` using the median price per `Product_SKU`.
8. **Quantity & Delivery Outlier Handling:** Filter out invalid order quantities (`Quantity <= 0` or `Quantity > 100`), convert `Quantity` to `int`, replace negative `Delivery_Days` (`< 0`) with `NaN`, and impute missing `Delivery_Days` with the column median (`int`).
9. **Customer Rating Validation & Imputation:** Invalidate out-of-range `Customer_Rating` values (`< 1.0` or `> 5.0`) by setting them to `NaN`, then impute missing ratings using the median rating grouped by `Product_Category` (rounded to 1 decimal place).
10. **Feature Engineering & Clean Export:** Create four derived columns—`Gross_Revenue` (`Quantity * Unit_Price`), `Net_Revenue` (`Gross_Revenue * (1 - Discount_Pct)`), `Order_Month` (`YYYY-MM`), and `Order_DayOfWeek` (day name)—verify zero remaining null values, print a cleaning audit log, and export to `data/cleaned_data.csv`.

---

## 6. Business Analysis Objectives (`scripts/analysis.py`)

Implement all **10 analytical objectives** in `scripts/analysis.py` using `pandas`, printing formatted summary tables to the console (and optionally exporting summary CSVs):

1. **Executive Topline KPIs:** Filter for `'Completed'` orders and compute Total Completed Orders, Total Units Sold, Gross Revenue, Total Discount Amount, Net Revenue, and Average Order Value (AOV).
2. **City & Zone Revenue Leaderboard:** Aggregate completed orders by `Store_Zone` and `Store_City` to rank cities by Net Revenue, Order Count, AOV, and percentage share of total company revenue.
3. **Category & Top SKU Performance:** Compute Net Revenue, Units Sold, and Average Discount (%) by `Product_Category`, and identify the **Top 5 `Product_SKU`s** by Net Revenue.
4. **Monthly Revenue Trend & MoM Growth:** Group completed orders by `Order_Month` (`2025-01` through `2025-12`) to compute monthly Net Revenue, Order Count, and Month-over-Month (MoM) percentage growth using `.pct_change()`.
5. **Day-of-Week Shopping Behavior:** Analyze order count, total Net Revenue, and AOV across `Order_DayOfWeek` (ordered Monday through Sunday) to determine peak traffic days and compare Weekend vs. Weekday performance.
6. **Customer Segment Value & Repeat Rate:** Compare `VIP`, `Loyalty`, `Regular`, and `New` segments across Total Net Revenue, AOV, Average Discount (%), and repeat customer rate (share of non-`'GUEST'` customers with $>1$ completed order).
7. **Order Fulfillment & Return/Cancellation Audit:** Calculate the percentage distribution of `Order_Status` (`Completed`, `Returned`, `Cancelled`, `Pending`) overall and by `Product_Category`, quantifying the Gross Revenue lost to returns and cancellations.
8. **Delivery Speed vs. Customer Satisfaction:** Compute the Pearson correlation (`df['Delivery_Days'].corr(df['Customer_Rating'])`) across all orders and build a breakdown table of mean `Customer_Rating` and order count for each `Delivery_Days` value (`0` to `7` days).
9. **Discount Tier Elasticity Analysis:** Segment completed orders into four discount tiers—`0% (Full Price)`, `1%–10% (Low)`, `11%–20% (Medium)`, and `>20% (Deep)`—and compare Average Units per Order and Average Net Revenue per Order across tiers.
10. **Payment Method Adoption & City Cross-Tabulation:** Calculate transaction count, revenue share (%), and AOV by `Payment_Method`, then generate a `pd.crosstab()` showing payment method share (%) across each `Store_City`.
