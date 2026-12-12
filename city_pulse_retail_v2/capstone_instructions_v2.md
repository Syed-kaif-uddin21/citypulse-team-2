# Capstone Project: City Pulse: Omnichannel Retail Analytics

## 1. Project Overview
* **Project Name:** City Pulse
* **Industry Domain:** Retail (Multi-City Omnichannel Operations)
* **Primary Technology:** Python (`pandas`, `numpy`, `matplotlib`)
* **Architecture:** Medallion pipeline (Bronze → Silver → Gold → BI)
* **Development Environment:** Visual Studio Code (VS Code)
* **Dataset:** `data/raw_data.csv` (1,235 raw retail transaction records across 5 major cities in 2025)

**Business Context:**
City Pulse is a fast-growing omnichannel retail chain operating flagship stores and rapid-delivery hubs across **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**. Leadership has exported a year of Point-of-Sale (POS) and e-commerce order logs (`raw_data.csv`), but manual store entries, legacy POS integrations, and missing fields have corrupted the dataset. Your mission is to build a reproducible, script-driven **Pandas data engineering and analytics pipeline** in VS Code that cleans the raw data, enriches it, surfaces business KPIs, and produces chart images for leadership.

**Pipeline Layers:**

| Layer | Script | Purpose | Reads | Writes |
| :--- | :--- | :--- | :--- | :--- |
| Bronze | `scripts/bronze.py` | Data cleaning | `data/raw_data.csv` | `data/bronze_data.csv` |
| Silver | `scripts/silver.py` | Data enrichment | `data/bronze_data.csv` | `data/silver_data.csv` |
| Gold | `scripts/gold.py` | Business KPIs | `data/silver_data.csv` | `reports/gold_*.csv` |
| BI | `scripts/bi.py` | Business intelligence (charts) | `data/silver_data.csv`, `reports/gold_*.csv` | `reports/*.png` |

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
├── scripts/
│   ├── bronze.py
│   ├── silver.py
│   ├── gold.py
│   └── bi.py
└── reports/
```

*(Note: Each script saves its output so the next layer can ingest it cleanly. The `reports/` folder is where all gold summary CSVs and BI chart PNGs are saved.)*

---

## 3. VS Code Setup & Environment Guidelines

### Step 1: Initialize Workspace in VS Code
1. Create a folder named `city-pulse` on your machine and place the provided `raw_data.csv` inside `city-pulse/data/`.
2. Open VS Code, go to **File > Open Folder...**, and select `city-pulse`.
3. Open the VS Code Integrated Terminal using `` Ctrl+` `` (Windows/Linux) or `` Cmd+` `` (macOS).

### Step 2: Configure `requirement.txt`
Create `requirement.txt` in the project root with the core dependencies:
```text
pandas>=2.0.0
numpy>=1.24.0
matplotlib>=3.7.0
```

### Step 3: Configure `setup.sh`
Create `setup.sh` in the project root to automate directory creation, virtual environment setup, and package installation:
```bash
#!/usr/bin/env bash
set -e

echo "Initializing City Pulse project structure..."
mkdir -p data scripts reports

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
3. Create `readme.md` documenting your project overview, setup steps, cleaning rules, enrichment features, key analytical findings, and embedded chart images from `reports/`.
4. Execute the pipeline sequentially from the project root:
   ```bash
   python scripts/bronze.py
   python scripts/silver.py
   python scripts/gold.py
   python scripts/bi.py
   ```

---

## 4. Dataset Schema (`data/raw_data.csv`)

| Column Name | Expected Type | Description & Known Data Anomalies |
| :--- | :--- | :--- |
| `Transaction_ID` | `str` | Unique order identifier (`TXN-10001` onward); contains exact duplicate rows and duplicate IDs. |
| `Order_Date` | `datetime64` | Transaction date across 2025; mixed formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `Mon DD, YYYY`, `YYYY/MM/DD`), nulls, and invalid dates (`2025-02-30`, `2025-13-45`, `INVALID_DATE`). |
| `Store_City` | `str` | Store location; inconsistent casing, extra whitespace, and typos (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`). |
| `Store_Zone` | `str` | Geographic region (`West`, `South`, `North`); ~7% missing values. |
| `Customer_ID` | `str` | Customer identifier (`CUST-XXXX`); extra spaces and missing values for walk-in guests. |
| `Customer_Segment` | `str` | Tier (`VIP`, `Loyalty`, `Regular`, `New`); casing/spacing inconsistencies and missing values. |
| `Product_Category` | `str` | Merchandise department (`Electronics`, `Apparel`, `Groceries`, `Home & Kitchen`, `Beauty & Personal Care`); inconsistent casing/spacing. |
| `Product_SKU` | `str` | Stock Keeping Unit code (e.g., `SKU-EL-101`). |
| `Quantity` | `int` | Units purchased; includes negative numbers, zeros, text numbers (`two`, `three`), padded values, and extreme entry errors (`500`, `999`). |
| `Unit_Price` | `float` | Price per unit in USD; includes `$` symbols, padding, negative prices, and missing values. |
| `Discount_Pct` | `float` | Promotional discount; mixed representations (`0.15`, `15%`, `10`), negative/excessive values (`-0.1`, `99`, `150`), and nulls. |
| `Payment_Method` | `str` | Tender type (`UPI`, `Credit Card`, `Debit Card`, `Digital Wallet`, `Cash`); abbreviations (`CC`, `DC`, `Wallet`), mixed case, and nulls. |
| `Order_Status` | `str` | Fulfillment state (`Completed`, `Returned`, `Cancelled`, `Pending`); inconsistent casing. |
| `Customer_Rating` | `float` | Post-purchase satisfaction score (`1.0` to `5.0`); includes nulls and out-of-bounds values (`0.0`, `-1.0`, `6.5`, `7.5`). |
| `Delivery_Days` | `int` | Fulfillment lead time in days; includes `' days'` text suffixes, negative values (`-2`), and nulls. |

---

## 5. Bronze Layer: Data Cleaning Objectives (`scripts/bronze.py`)

Implement all **10 cleaning objectives** in `scripts/bronze.py` using `pandas`. The script reads `data/raw_data.csv` and saves the cleaned output to `data/bronze_data.csv`.

1. **Deduplication:** Remove exact duplicate records (`drop_duplicates()`) and resolve duplicate `Transaction_ID` entries by retaining the first valid record.
2. **Whitespace & Text Casing Standardization:** Strip leading/trailing whitespace across all string columns and standardize casing (`Title Case` for `Customer_Segment`, `Product_Category`, and `Order_Status`). Standardize `Payment_Method` abbreviations and casing (`'cc'`/`'credit card'` → `'Credit Card'`, `'dc'` → `'Debit Card'`, `'wallet'` → `'Digital Wallet'`, `'upi'` → `'UPI'`, `'cash'` → `'Cash'`, and missing values → `'Unknown'`).
3. **Store City Normalization:** Map all spelling variants, typos, and whitespace anomalies in `Store_City` to 5 canonical city names: `'Mumbai'` (`'Mumabi'`), `'Pune'`, `'Bengaluru'` (`'Bangalore'`), `'Delhi'` (`'New Delhi'`), and `'Hyderabad'` (`'hyd'`).
4. **Multi-Format Date Parsing & Validation:** Parse `Order_Date` across mixed date formats (`pd.to_datetime(..., format='mixed', dayfirst=True, errors='coerce')`) and drop rows where `Order_Date` is missing or unparseable (`NaT`).
5. **Numeric String Sanitization:** Convert word-based quantities (`'two'` → `2`, `'three'` → `3`) to numeric; strip `$` and `,` characters from `Unit_Price`; strip `' days'` suffixes from `Delivery_Days`; coerce all three columns to numeric types.
6. **Discount Percentage Normalization:** Standardize `Discount_Pct` into clean decimal fractions between `0.0` and `0.80` by parsing `%` strings (`'15%'` → `0.15`), rescaling whole numbers (`10` → `0.10`), filling missing values with `0.0`, and resetting invalid values (`< 0` or `> 0.80`) to `0.0`.
7. **Domain-Driven Missing Value Imputation:** Impute missing `Store_Zone` values from `Store_City` (`Mumbai`/`Pune` → `'West'`, `Bengaluru`/`Hyderabad` → `'South'`, `Delhi` → `'North'`); fill missing `Customer_ID` with `'GUEST'`; fill missing `Customer_Segment` with `'Regular'`; replace `Unit_Price <= 0` with `NaN` and impute missing `Unit_Price` using the median price per `Product_SKU`.
8. **Quantity & Delivery Outlier Handling:** Filter out invalid order quantities (`Quantity <= 0` or `Quantity > 100`), convert `Quantity` to `int`, replace negative `Delivery_Days` (`< 0`) with `NaN`, and impute missing `Delivery_Days` with the column median (`int`).
9. **Customer Rating Validation & Imputation:** Invalidate out-of-range `Customer_Rating` values (`< 1.0` or `> 5.0`) by setting them to `NaN`, then impute missing ratings using the median rating grouped by `Product_Category` (rounded to 1 decimal place).
10. **Verification & Clean Export:** Verify zero remaining null values, print a cleaning audit log (row counts before and after each step), and export to `data/bronze_data.csv`.

---

## 6. Silver Layer: Data Enrichment Objectives (`scripts/silver.py`)

Implement all **6 enrichment objectives** in `scripts/silver.py` using `pandas`. The script reads `data/bronze_data.csv` and saves the enriched output to `data/silver_data.csv`.

1. **Revenue Features:** Create `Gross_Revenue` (`Quantity * Unit_Price`), `Net_Revenue` (`Gross_Revenue * (1 - Discount_Pct)`), and `Discount_Amount` (`Gross_Revenue - Net_Revenue`).
2. **Calendar Features:** Create `Order_Month` (`YYYY-MM`), `Order_DayOfWeek` (day name), and `Is_Weekend` (`True` for Saturday/Sunday).
3. **Discount Tier Feature:** Create `Discount_Tier` with four labels: `0% (Full Price)`, `1%–10% (Low)`, `11%–20% (Medium)`, and `>20% (Deep)`.
4. **Customer Flag:** Create `Is_Guest` (`True` where `Customer_ID == 'GUEST'`).
5. **Revenue Loss Feature:** Create `Revenue_Lost` equal to `Gross_Revenue` for `Returned` and `Cancelled` orders, and `0` otherwise.
6. **Verification & Enriched Export:** Verify zero null values, round all monetary columns to 2 decimal places, print the final column list and shape, and export to `data/silver_data.csv`.

---

## 7. Gold Layer: Business Analysis Objectives (`scripts/gold.py`)

Implement all **10 analytical objectives** in `scripts/gold.py` using `pandas`. The script reads `data/silver_data.csv`, prints formatted summary tables to the console, and exports each summary as a CSV to `reports/` (for example `reports/gold_city_leaderboard.csv`).

1. **Executive Topline KPIs:** Filter for `'Completed'` orders and compute Total Completed Orders, Total Units Sold, Gross Revenue, Total Discount Amount, Net Revenue, and Average Order Value (AOV).
2. **City & Zone Revenue Leaderboard:** Aggregate completed orders by `Store_Zone` and `Store_City` to rank cities by Net Revenue, Order Count, AOV, and percentage share of total company revenue.
3. **Category & Top SKU Performance:** Compute Net Revenue, Units Sold, and Average Discount (%) by `Product_Category`, and identify the **Top 5 `Product_SKU`s** by Net Revenue.
4. **Monthly Revenue Trend & MoM Growth:** Group completed orders by `Order_Month` (`2025-01` through `2025-12`) to compute monthly Net Revenue, Order Count, and Month-over-Month (MoM) percentage growth using `.pct_change()`.
5. **Day-of-Week Shopping Behavior:** Analyze order count, total Net Revenue, and AOV across `Order_DayOfWeek` (ordered Monday through Sunday) to determine peak traffic days and compare Weekend vs. Weekday performance.
6. **Customer Segment Value & Repeat Rate:** Compare `VIP`, `Loyalty`, `Regular`, and `New` segments across Total Net Revenue, AOV, Average Discount (%), and repeat customer rate (share of non-`'GUEST'` customers with >1 completed order).
7. **Order Fulfillment & Return/Cancellation Audit:** Calculate the percentage distribution of `Order_Status` (`Completed`, `Returned`, `Cancelled`, `Pending`) overall and by `Product_Category`, quantifying the Gross Revenue lost to returns and cancellations.
8. **Delivery Speed vs. Customer Satisfaction:** Compute the Pearson correlation (`df['Delivery_Days'].corr(df['Customer_Rating'])`) across all orders and build a breakdown table of mean `Customer_Rating` and order count for each `Delivery_Days` value (`0` to `7` days).
9. **Discount Tier Elasticity Analysis:** Using `Discount_Tier`, compare Average Units per Order and Average Net Revenue per Order across the four discount tiers for completed orders.
10. **Payment Method Adoption & City Cross-Tabulation:** Calculate transaction count, revenue share (%), and AOV by `Payment_Method`, then generate a `pd.crosstab()` showing payment method share (%) across each `Store_City`.

---

## 8. BI Layer: Business Intelligence Objectives (`scripts/bi.py`)

Implement all **11 visualization objectives** in `scripts/bi.py` using `matplotlib`. The script reads `data/silver_data.csv` and the gold summaries in `reports/`, then saves each chart as a PNG in the `reports/` folder. Every chart must have a title, labeled axes, readable tick labels, and a clean layout.

| # | Output File | Chart Description |
| :--- | :--- | :--- |
| 1 | `reports/01_kpi_summary.png` | Executive KPI summary card/table image (orders, units, gross revenue, discount, net revenue, AOV) |
| 2 | `reports/02_city_revenue.png` | Bar chart of Net Revenue by city with % share labels |
| 3 | `reports/03_category_revenue.png` | Horizontal bar chart of Net Revenue by product category |
| 4 | `reports/04_top5_skus.png` | Bar chart of the Top 5 SKUs by Net Revenue |
| 5 | `reports/05_monthly_trend.png` | Line chart of monthly Net Revenue with MoM growth annotations |
| 6 | `reports/06_day_of_week.png` | Bar chart of order count by weekday (Monday to Sunday) |
| 7 | `reports/07_segment_value.png` | Grouped bar chart comparing Net Revenue and AOV by customer segment |
| 8 | `reports/08_order_status.png` | Pie or bar chart of order status distribution |
| 9 | `reports/09_delivery_vs_rating.png` | Line or scatter chart of mean Customer Rating by Delivery Days |
| 10 | `reports/10_discount_tier.png` | Bar chart of Average Net Revenue per Order by discount tier |
| 11 | `reports/11_payment_by_city.png` | Stacked bar chart of payment method share (%) by city |

---

## 9. Final Deliverables Checklist

* Working `bronze.py`, `silver.py`, `gold.py`, and `bi.py` that run end-to-end in order without errors.
* `data/bronze_data.csv` and `data/silver_data.csv` generated by the pipeline.
* Gold summary CSVs and all 11 PNG charts saved in `reports/`.
* `readme.md` covering project overview, setup steps, cleaning rules, enrichment features, key findings, and embedded chart images.