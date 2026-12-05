# citypulse-team-2

# GROUP MEMBERS
1. Kaif : AU25UG061 (owner)
2. Afifa : AU25UG092
3. Aiman : AU25UG075
4. Supriya : AU25UG058
5. Harsita : AU25UG019


# Project Name: City Pulse
Domain: Retail – Multi-City Omnichannel Operations
Technology: Python, Pandas, NumPy
Development Environment: Visual Studio Code (VS Code)

City Pulse is a retail data engineering and analytics project designed to clean, process, and analyse retail transaction data from five major Indian cities: Mumbai, Pune, Bengaluru, Delhi, and Hyderabad.

The dataset contains 1,235 raw retail transaction records from 2025. However, the data contains several inconsistencies, including duplicate records, missing values, incorrect dates, inconsistent city names, invalid numerical values, and formatting errors.

The main goal of this project is to build a reproducible data pipeline that cleans the raw dataset and generates meaningful business insights to help retail management make better decisions.

# 2. Project Objectives

The project is divided into two major stages:

A. Data Cleaning

The raw dataset is processed using Pandas to improve data quality and consistency.

The cleaning process includes:

Duplicate Removal: Remove exact duplicate records and duplicate Transaction IDs.

Text Standardization: Remove unnecessary spaces and standardize text casing.

City Normalization: Correct spelling mistakes and standardize city names.

Date Validation: Convert different date formats into a consistent datetime format and remove invalid dates.

Numeric Cleaning: Convert text-based quantities, prices, and delivery days into numeric values.

Discount Normalization: Convert discount values into decimal format and handle invalid percentages.

Missing Value Imputation: Fill missing values using appropriate business rules and statistical methods.

Outlier Handling: Remove invalid quantities and handle negative delivery days.

Rating Validation: Validate customer ratings and fill missing ratings using category-wise median values.

Feature Engineering: Generate additional columns such as Gross Revenue, Net Revenue, Order Month, and Order Day of Week.

The cleaned dataset is saved as:

data/cleaned_data.csv


## 3. Required Project Structure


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


## Workflow
1. Load the raw retail dataset.
2. Clean missing values, duplicates and invalid records.
3. Transform and prepare the cleaned dataset.
4. Perform business analysis using Pandas.
5. Generate KPIs and visualisations.
6. Identify actionable business insights.


## How to Run

```bash
bash setup.sh
python scripts/clean.py
python scripts/analysis.py
```

## Expected Outputs
- Cleaned retail dataset.
- Business KPIs and analysis results.
- Business insights to support data-driven decisions.
