# citypulse-team-2

# GROUP MEMBERS
1. Kaif : AU25UG061 (owner)
2. Afifa : AU25UG092
3. Aiman : AU25UG075
4. Supriya : AU25UG058
5. Harsita : AU25UG019

---

# Project Name: City Pulse — Omnichannel Retail Analytics
* **Domain:** Retail – Multi-City Omnichannel Operations
* **Technology:** Python (`pandas`, `numpy`, `matplotlib`)
* **Architecture:** Medallion Pipeline (Bronze → Silver → Gold → BI)
* **Development Environment:** Visual Studio Code (VS Code)

City Pulse is a retail data engineering and analytics pipeline built to clean, enrich, analyze, and visualize 2025 POS and e-commerce transaction logs (`data/raw_data.csv`, 1,235 raw records) across five major Indian cities: **Mumbai, Pune, Bengaluru, Delhi, and Hyderabad**.

## Project Structure
```text
citypulse-team-2/
├── README.md
├── setup.sh
├── requirements.txt
├── data/
│   ├── raw_data.csv
│   ├── bronze_data.csv
│   └── silver_data.csv
├── scripts/
│   ├── bronze.py
│   ├── silver.py
│   ├── gold.py
│   └── bi.py
└── reports/
    ├── gold_*.csv
    └── *.png
```

## Setup & How to Run
```bash
bash setup.sh
python scripts/bronze.py
python scripts/silver.py
python scripts/gold.py
python scripts/bi.py
```

## Pipeline Layers

### 1. Bronze Layer — Data Cleaning (`scripts/bronze.py`)
Reads `data/raw_data.csv` and writes `data/bronze_data.csv` (1,116 clean rows, 0 nulls):
- **Deduplication:** Removed 30 exact duplicates and 5 duplicate `Transaction_ID`s.
- **Text & Payment Standardization:** Stripped whitespace, standardized casing, and normalized `Payment_Method` abbreviations (`cc`, `dc`, `wallet`, etc.) with missing values mapped to `'Unknown'`.
- **City Normalization:** Mapped typos and variants (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`) to 5 canonical city names.
- **Date Validation:** Parsed mixed `Order_Date` formats (`dayfirst=True`) and dropped 47 invalid/missing dates.
- **Numeric & Discount Sanitization:** Converted word quantities (`two`, `three`), stripped `$`/`,`/`' days'`, and normalized `Discount_Pct` to `0.0`–`0.80`.
- **Imputation & Outliers:** Imputed `Store_Zone`, `Customer_ID` (`'GUEST'`), `Customer_Segment` (`'Regular'`), `Unit_Price` (by SKU median), `Delivery_Days` (median), and `Customer_Rating` (by category median); dropped 37 invalid quantity rows.

### 2. Silver Layer — Data Enrichment (`scripts/silver.py`)
Reads `data/bronze_data.csv` and writes `data/silver_data.csv` (1,116 rows, 24 columns, 0 nulls):
- **Revenue Features:** `Gross_Revenue`, `Net_Revenue`, `Discount_Amount`
- **Calendar Features:** `Order_Month`, `Order_DayOfWeek`, `Is_Weekend`
- **Discount Tier:** `Discount_Tier` (`0% (Full Price)`, `1%–10% (Low)`, `11%–20% (Medium)`, `>20% (Deep)`)
- **Flags & Loss:** `Is_Guest`, `Revenue_Lost`

### 3. Gold Layer — Business Analysis (`scripts/gold.py`)
Reads `data/silver_data.csv`, prints 10 analytical summaries, and exports Gold CSVs to `reports/`:
- **Executive KPIs:** 870 completed orders, 2,361 units sold, **\$360,764.58** Gross Revenue, **\$29,806.51** total discounts, **\$330,958.07** Net Revenue, and **\$380.41** AOV.
- **Top Cities:** Bengaluru (\$86,030.92, 25.99%), Mumbai (\$78,486.25, 23.71%), and Delhi (\$69,216.51, 20.91%).
- **Category & SKU Leaders:** Electronics led with \$208,406.83 Net Revenue, driven by `SKU-EL-102` (\$106,781.90) and `SKU-EL-101` (\$60,393.01).
- **Fulfillment Audit:** 77.96% Completed, 9.32% Returned, 8.42% Cancelled, 4.30% Pending — **\$90,833.69** in Gross Revenue lost (19.28% of total).
- **Delivery vs. Satisfaction:** Strong negative Pearson correlation (**-0.6005**); mean rating drops from **4.57** (0 days) to **3.42** (7 days).

### 4. BI Layer — Visualizations (`scripts/bi.py`)
Generates 11 PNG charts in `reports/`:

![Executive KPI Summary](reports/01_kpi_summary.png)
![City Revenue](reports/02_city_revenue.png)
![Category Revenue](reports/03_category_revenue.png)
![Top 5 SKUs](reports/04_top5_skus.png)
![Monthly Trend](reports/05_monthly_trend.png)
![Day of Week](reports/06_day_of_week.png)
![Segment Value](reports/07_segment_value.png)
![Order Status](reports/08_order_status.png)
![Delivery vs Rating](reports/09_delivery_vs_rating.png)
![Discount Tier](reports/10_discount_tier.png)
![Payment by City](reports/11_payment_by_city.png)
