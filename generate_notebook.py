import json

notebook = {
    "cells": [],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

def md(text):
    notebook["cells"].append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" if i < len(text.split("\n")) - 1 else line for i, line in enumerate(text.split("\n"))]
    })

def cd(text):
    notebook["cells"].append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" if i < len(text.split("\n")) - 1 else line for i, line in enumerate(text.split("\n"))]
    })

# --- Introduction ---
md('''# Enterprise Sales Performance Dashboard - Data Validation
This notebook performs rigorous data quality, business logic consistency, and enterprise rule validations on the simulated 2024 generated datasets before passing them on for further analytical visualization and modeling.''')

cd('''import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Configuration for notebook outputs
pd.set_option('display.max_columns', None)
plt.style.use('ggplot')''')

# --- Section 1 ---
md('''## SECTION 1 — DATA LOADING
- Load all 4 CSV files
- Display shape of each table
- Display column names
- Merge all tables into one master dataframe
- Print final merged shape''')

cd('''print("=" * 60)
print("SECTION 1: DATA LOADING")
print("=" * 60)

# Load data
fact_sales = pd.read_csv('fact_sales.csv')
dim_branch = pd.read_csv('dim_branch.csv')
dim_product = pd.read_csv('dim_product.csv')
dim_customer = pd.read_csv('dim_customer.csv')

# Display shapes and columns
datasets = {
    'fact_sales': fact_sales,
    'dim_branch': dim_branch,
    'dim_product': dim_product,
    'dim_customer': dim_customer
}

for name, df in datasets.items():
    print(f"\\n[{name.upper()}]")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")

# Merge into master dataframe
master_df = fact_sales.merge(dim_branch, on='branch_id', how='left') \\
                      .merge(dim_product, on='product_id', how='left') \\
                      .merge(dim_customer, on='customer_id', how='left')

print(f"\\nFINAL MERGED MASTER DATAFRAME SHAPE: {master_df.shape}")
master_df.head()''')

# --- Section 2 ---
md('''## SECTION 2 — STRUCTURAL VALIDATION
Validating explicit row counts, duplicate transactions, and foreign key integrity.''')

cd('''print("=" * 60)
print("SECTION 2: STRUCTURAL VALIDATION")
print("=" * 60)

# 1. Row Counts
is_sales_25k = len(fact_sales) == 25000
is_branch_20 = len(dim_branch) == 20
is_product_150 = len(dim_product) == 150

print(f"fact_sales contains exactly 25,000 rows: {'PASS' if is_sales_25k else 'FAIL'} ({len(fact_sales)})")
print(f"dim_branch contains 20 rows: {'PASS' if is_branch_20 else 'FAIL'} ({len(dim_branch)})")
print(f"dim_product contains 150 rows: {'PASS' if is_product_150 else 'FAIL'} ({len(dim_product)})")

# 2. Duplicate Check
duplicate_tx = fact_sales['transaction_id'].duplicated().sum()
is_unique_tx = duplicate_tx == 0
print(f"No duplicate transaction_id: {'PASS' if is_unique_tx else f'FAIL ({duplicate_tx} duplicates)'}")

# 3. Foreign Keys
invalid_branches = fact_sales[~fact_sales['branch_id'].isin(dim_branch['branch_id'])]
invalid_products = fact_sales[~fact_sales['product_id'].isin(dim_product['product_id'])]
invalid_customers = fact_sales[~fact_sales['customer_id'].isin(dim_customer['customer_id'])]

fk_branch_pass = len(invalid_branches) == 0
fk_product_pass = len(invalid_products) == 0
fk_customer_pass = len(invalid_customers) == 0

print(f"All branch_id exist in dim_branch: {'PASS' if fk_branch_pass else 'FAIL'}")
print(f"All product_id exist in dim_product: {'PASS' if fk_product_pass else 'FAIL'}")
print(f"All customer_id exist in dim_customer: {'PASS' if fk_customer_pass else 'FAIL'}")''')

# --- Section 3 ---
md('''## SECTION 3 — MISSING VALUE CHECK
Check null values across the board and highlight critical column integrity (revenue, profit, quantity, date).''')

cd('''print("=" * 60)
print("SECTION 3: MISSING VALUE CHECK")
print("=" * 60)

# Check all nulls
null_counts = master_df.isnull().sum()
print("Null values per column:")
print(null_counts[null_counts > 0] if null_counts.sum() > 0 else "None detected across all columns.\\n")

# Check critical
critical_cols = ['revenue', 'profit', 'quantity', 'date']
critical_nulls = master_df[critical_cols].isnull().sum()
has_missing_critical = critical_nulls.sum() > 0

if has_missing_critical:
    print("WARNING: Missing values detected in critical columns!")
    print(critical_nulls[critical_nulls > 0])
else:
    print("PASS: No missing values in critical columns (revenue, profit, quantity, date).")''')

# --- Section 4 ---
md('''## SECTION 4 — BUSINESS LOGIC VALIDATION
Validate calculations using given formulas:
- Revenue = quantity × unit_price × (1 - discount_pct)
- Cost = quantity × cost_price
- Profit = revenue - cost''')

cd('''print("=" * 60)
print("SECTION 4: BUSINESS LOGIC VALIDATION")
print("=" * 60)

# Recalculate Logic
calc_revenue = master_df['quantity'] * master_df['unit_price'] * (1 - master_df['discount_pct'])
calc_cost = master_df['quantity'] * master_df['cost_price']
calc_profit = round(calc_revenue, 2) - round(calc_cost, 2)

# Calculate sum of absolute differences
diff_revenue = np.abs(master_df['revenue'] - round(calc_revenue, 2)).sum()
diff_cost = np.abs(master_df['cost'] - round(calc_cost, 2)).sum()
diff_profit = np.abs(master_df['profit'] - calc_profit).sum()

rev_logic_pass = diff_revenue < 1.0 # Float tolerance
cost_logic_pass = diff_cost < 1.0
profit_logic_pass = diff_profit < 1.0

print(f"Revenue Logic Difference: {diff_revenue:.2f} -> {'PASS' if rev_logic_pass else 'FAIL (Deviation detected)'}")
print(f"Cost Logic Difference: {diff_cost:.2f} -> {'PASS' if cost_logic_pass else 'FAIL (Deviation detected)'}")
print(f"Profit Logic Difference: {diff_profit:.2f} -> {'PASS' if profit_logic_pass else 'FAIL (Deviation detected)'}")''')

# --- Section 5 ---
md('''## SECTION 5 — DATE VALIDATION
Ensuring the transactional date boundaries restrictively fall within the generated parameter of the 2024 fiscal year.''')

cd('''print("=" * 60)
print("SECTION 5: DATE VALIDATION")
print("=" * 60)

master_df['date'] = pd.to_datetime(master_df['date'])

min_date = master_df['date'].min()
max_date = master_df['date'].max()

print(f"Minimum Date Recorded: {min_date}")
print(f"Maximum Date Recorded: {max_date}")

# Checks
is_within_2024 = (min_date.year == 2024) and (max_date.year == 2024)
covers_full_year = (min_date.month == 1) and (max_date.month == 12)
date_pass = is_within_2024 and covers_full_year

print(f"No dates outside 2024: {'PASS' if is_within_2024 else 'FAIL'}")
print(f"Covers full 2024 (Jan-Dec): {'PASS' if covers_full_year else 'FAIL'}")''')

# --- Section 6 ---
md('''## SECTION 6 — DISTRIBUTION VALIDATION
Validate regional contributions, year-end surge (Q4 > Q3), and the gradually increasing online sales channel trends.''')

cd('''print("=" * 60)
print("SECTION 6: DISTRIBUTION VALIDATION")
print("=" * 60)

# 1. Revenue by Region (Target: West ~45%, Central ~35%, East ~20%)
region_rev = master_df.groupby('region')['revenue'].sum()
region_pct = (region_rev / region_rev.sum()) * 100

print("1. Revenue Distribution by Region:")
for reg, pct in region_pct.items():
    print(f"   - {reg}: {pct:.1f}%")

region_dist_pass = (
    (42 <= region_pct.get('West', 0) <= 48) and
    (32 <= region_pct.get('Central', 0) <= 38) and
    (17 <= region_pct.get('East', 0) <= 23)
)
print(f"   -> Region Distribution Rule Check: {'PASS' if region_dist_pass else 'FAIL'}")

# 2. Quarter Revenue Check (Target: Q4 > Q3)
master_df['quarter'] = master_df['date'].dt.to_period('Q')
quarter_rev = master_df.groupby('quarter')['revenue'].sum()

print("\\n2. Quarter Revenue Check:")
for q, rev in quarter_rev.items():
    print(f"   - {q}: ${rev:,.2f}")

q3_rev = quarter_rev.loc['2024Q3'] if '2024Q3' in quarter_rev else 0
q4_rev = quarter_rev.loc['2024Q4'] if '2024Q4' in quarter_rev else 0

q4_greater_q3 = q4_rev > q3_rev
print(f"   -> Year-End Promo Target (Q4 > Q3): {'PASS' if q4_greater_q3 else 'FAIL'}")

# 3. Online Channel Trend
master_df['month'] = master_df['date'].dt.to_period('M')
monthly_channel = master_df.groupby(['month', 'sales_channel'])['revenue'].sum().unstack()

print("\\n3. Online Channel Trend:")
print(monthly_channel.applymap(lambda x: f"${x:,.0f}"))

# Online Growth Check -> Ensure second half of year is significantly greater than first half
h1_online = monthly_channel.iloc[:6]['Online'].sum()
h2_online = monthly_channel.iloc[6:]['Online'].sum()
online_growth_pass = h2_online > h1_online

print(f"   -> Online Channel gradual growth (H2 > H1): {'PASS' if online_growth_pass else 'FAIL'} (H1=${h1_online:,.0f}, H2=${h2_online:,.0f})")

# Visual chart
monthly_channel.plot(kind='bar', stacked=True, figsize=(10, 5), title="Monthly Revenue by Sales Channel", color=['#ff9999','#66b3ff'])
plt.ylabel("Revenue ($)")
plt.xlabel("Month")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()''')

# --- Section 7 ---
md('''## SECTION 7 — ANOMALY CHECK
Looking for physically impossible transactions (Negative revenue, Negative profit, zero-quantity orders).''')

cd('''print("=" * 60)
print("SECTION 7: ANOMALY CHECK")
print("=" * 60)

negative_rev = master_df[master_df['revenue'] < 0]
negative_prof = master_df[master_df['profit'] < 0]
zero_qty = master_df[master_df['quantity'] <= 0]

print(f"Transactions with negative revenue: {len(negative_rev)}")
print(f"Transactions with negative profit: {len(negative_prof)}")
print(f"Transactions with zero or negative quantity: {len(zero_qty)}")

anomalies_pass = (len(negative_rev) == 0) and (len(negative_prof) == 0) and (len(zero_qty) == 0)
print(f"Anomaly Check Result: {'PASS' if anomalies_pass else 'FAIL'}")''')

# --- Section 8 ---
md('''## SECTION 8 — SUMMARY REPORT
Consolidated executive view on data quality status.''')

cd('''print("=" * 60)
print("DATA VALIDATION SUMMARY")
print("-" * 60)

print(f"{'Total Transactions:':<30} {len(fact_sales):,}")
print(f"{'Duplicate Transactions Check:':<30} {'PASS' if is_unique_tx else 'FAIL'}")
print(f"{'Missing Values Check:':<30} {'PASS' if not has_missing_critical else 'FAIL'}")
print(f"{'Revenue Logic Integrity:':<30} {'PASS' if rev_logic_pass else 'FAIL'}")
print(f"{'Profit Logic Integrity:':<30} {'PASS' if profit_logic_pass else 'FAIL'}")
print(f"{'Date Bounds Coverage:':<30} {'PASS' if date_pass else 'FAIL'}")
print(f"{'Geographical Distribution:':<30} {'PASS' if region_dist_pass else 'FAIL'}")
print(f"{'Seasonal Pattern (Q4 > Q3):':<30} {'PASS' if q4_greater_q3 else 'FAIL'}")
print(f"{'Online Platform Growth Trend:':<30} {'PASS' if online_growth_pass else 'FAIL'}")
print(f"{'Negative Revenue/Profit Bias:':<30} {'PASS' if anomalies_pass else 'FAIL'}")
print("=" * 60)''')


with open('Enterprise_Data_Validation.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2)

print("Generated Enterprise_Data_Validation.ipynb successfully.")
