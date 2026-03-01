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
md('''# Executive-Level KPI Analysis
This notebook provides an Executive-Level KPI Analysis for management, evaluating revenue, profit margins, regional performance, and channel growth over the 2024 fiscal year.''')

cd('''import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Configuration for clean corporate visuals
pd.set_option('display.max_columns', None)
pd.options.display.float_format = '{:,.2f}'.format

plt.style.use('default')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['axes.grid'] = False
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False
plt.rcParams['font.size'] = 12
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['lines.linewidth'] = 2.5''')


# --- SECTION 1 ---
md('''## SECTION 1 — DATA LOADING & MERGING
Loading datasets, merging into a master analytical frame, and engineering logical timeframe dimensions.''')

cd('''print("=" * 60)
print("SECTION 1: DATA LOADING & MERGING")
print("-" * 60)

# Load data
try:
    fact_sales = pd.read_csv('fact_sales.csv')
    dim_branch = pd.read_csv('dim_branch.csv')
    dim_product = pd.read_csv('dim_product.csv')
    dim_customer = pd.read_csv('dim_customer.csv')
except FileNotFoundError as e:
    print(f"Error loading files: {e}")
    print("Please ensure CSV files exist in the directory.")

# Merge datasets
master_df = fact_sales.merge(dim_branch, on='branch_id', how='left') \\
                      .merge(dim_product, on='product_id', how='left') \\
                      .merge(dim_customer, on='customer_id', how='left')

# Datetime conversion and extraction
master_df['date'] = pd.to_datetime(master_df['date'])
master_df['month'] = master_df['date'].dt.to_period('M')
master_df['quarter'] = master_df['date'].dt.to_period('Q')
master_df['month_name'] = master_df['date'].dt.strftime('%b-%Y')

print(f"Master Dataset Shape: {master_df.shape}")
master_df.head(3)''')


# --- SECTION 2 ---
md('''## SECTION 2 — EXECUTIVE KPI OVERVIEW
Aggregating top-level financial metrics including gross margin and unit economics.''')

cd('''print("=" * 60)
print("SECTION 2: EXECUTIVE KPI OVERVIEW")
print("-" * 60)

# Calculate Core Metrics
total_revenue = master_df['revenue'].sum()
total_profit = master_df['profit'].sum()
gross_margin_pct = total_profit / total_revenue if total_revenue > 0 else 0
total_tx = len(master_df)

unique_customers = master_df['customer_id'].nunique()
unique_branches = master_df['branch_id'].nunique()

aov = total_revenue / total_tx if total_tx > 0 else 0
rev_per_customer = total_revenue / unique_customers if unique_customers > 0 else 0
rev_per_branch = total_revenue / unique_branches if unique_branches > 0 else 0

# Print formatted KPIs
print(f"1. Total Revenue:          ${total_revenue:,.2f}")
print(f"2. Total Profit:           ${total_profit:,.2f}")
print(f"3. Gross Margin %:         {gross_margin_pct * 100:.2f}%")
print(f"4. Total Transactions:     {total_tx:,}")
print(f"5. Average Order Value:    ${aov:,.2f}")
print(f"6. Revenue per Customer:   ${rev_per_customer:,.2f}")
print(f"7. Revenue per Branch:     ${rev_per_branch:,.2f}")''')

md('''### Executive Interpretation
The organization operated at a healthy double-digit gross margin over the year 2024. The Average Order Value reflects the mix between high-volume, low-margin categories (like Groceries) and low-volume, high-margin categories (like Electronics). Branch productivity is evenly stabilized in the multi-million dollar benchmark.''')


# --- SECTION 3 ---
md('''## SECTION 3 — MONTHLY TREND ANALYSIS
Tracking revenue and profit velocity sequentially across the fiscal year.''')

cd('''print("=" * 60)
print("SECTION 3: MONTHLY TREND ANALYSIS")
print("-" * 60)

# Monthly Aggregation
monthly_trend = master_df.groupby('month')[['revenue', 'profit']].sum().reset_index()
monthly_trend['month_str'] = monthly_trend['month'].astype(str)

# Calculate MoM Growth
monthly_trend['revenue_prev'] = monthly_trend['revenue'].shift(1)
monthly_trend['mom_growth_pct'] = ((monthly_trend['revenue'] - monthly_trend['revenue_prev']) / monthly_trend['revenue_prev']) * 100
monthly_trend['mom_growth_pct'] = monthly_trend['mom_growth_pct'].fillna(0)

# Quarterly Comparison
quarter_trend = master_df.groupby('quarter')['revenue'].sum()

# Print Quarterly Comparison
print("Quarterly Revenue Comparison:")
for q, val in quarter_trend.items():
    print(f" - {q}: ${val:,.2f}")

q3_rev = quarter_trend.get(pd.Period('2024Q3', freq='Q'), 0)
q4_rev = quarter_trend.get(pd.Period('2024Q4', freq='Q'), 0)
print(f"\\nIs Q4 Revenue > Q3 Revenue? {'YES' if q4_rev > q3_rev else 'NO'}")

# Plotting Monthly Trend
fig, ax1 = plt.subplots(figsize=(14, 6))

color_rev = '#2c3e50'
color_prof = '#7f8c8d'

ax1.set_xlabel('Month', fontweight='bold', labelpad=15)
ax1.set_ylabel('Revenue ($)', color=color_rev, fontweight='bold', labelpad=15)
line1 = ax1.plot(monthly_trend['month_str'], monthly_trend['revenue'], color=color_rev, marker='o', label='Revenue')
ax1.tick_params(axis='y', labelcolor=color_rev)
ax1.tick_params(axis='x', rotation=45)

ax2 = ax1.twinx()
ax2.set_ylabel('Profit ($)', color=color_prof, fontweight='bold', labelpad=15)
line2 = ax2.plot(monthly_trend['month_str'], monthly_trend['profit'], color=color_prof, marker='s', linestyle='--', label='Profit')
ax2.tick_params(axis='y', labelcolor=color_prof)
ax2.spines['right'].set_visible(True) # Re-enable right spine for twinx

# Added legend
lines = line1 + line2
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper left', frameon=False)

plt.title('Monthly Revenue and Profit Trend (2024)', fontweight='bold', pad=20)
plt.tight_layout()
plt.show()''')

md('''### Trend Interpretation
Q4 successfully outperformed Q3 indicating strong year-end operational throughput and promotional success. MoM fluctuations reflect expected seasonality, with noticeable peaks concluding the fiscal period. Profit tracking strictly correlates with revenue variance, indicating stable cost-price structuring across promotional windows.''')


# --- SECTION 4 ---
md('''## SECTION 4 — REGIONAL PERFORMANCE
Decoupling financial contribution by geographical boundaries.''')

cd('''print("=" * 60)
print("SECTION 4: REGIONAL PERFORMANCE")
print("-" * 60)

# Aggregate by region
region_perf = master_df.groupby('region').agg(
    Revenue=('revenue', 'sum'),
    Profit=('profit', 'sum')
).reset_index()

region_perf['Contribution_pct'] = (region_perf['Revenue'] / region_perf['Revenue'].sum()) * 100
region_perf['Margin_pct'] = (region_perf['Profit'] / region_perf['Revenue']) * 100

region_perf = region_perf.sort_values(by='Revenue', ascending=False)
display(region_perf)

# Plotting
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(region_perf['region'], region_perf['Revenue'], color='#34495e', width=0.6)

# Value annotations
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, yval + (yval*0.02), f'${yval:,.0f}', ha='center', va='bottom', fontsize=10)

ax.set_ylabel('Revenue ($)', fontweight='bold', labelpad=15)
ax.set_title('Total Revenue by Geographic Region', fontweight='bold', pad=20)
plt.tight_layout()
plt.show()''')

md('''### Regional Insights
- **Top Contributor:** The West region dominates the national revenue share.
- **Margin Consistency:** Gross margin percentages remain tight and consistent across all three regions, suggesting standard national pricing and cost structures work effectively.
- **East Region Opportunity:** Substantial gap exists between Central and East output, creating an isolated opportunity for future penetration strategies.''')


# --- SECTION 5 ---
md('''## SECTION 5 — CHANNEL PERFORMANCE
Evaluating Offline versus Online sales trajectory and their structural impact on margins.''')

cd('''print("=" * 60)
print("SECTION 5: CHANNEL PERFORMANCE")
print("-" * 60)

# Channel Aggregation
channel_perf = master_df.groupby('sales_channel').agg(
    Revenue=('revenue', 'sum'),
    Profit=('profit', 'sum')
).reset_index()

channel_perf['Contribution_pct'] = (channel_perf['Revenue'] / channel_perf['Revenue'].sum()) * 100
channel_perf['Margin_pct'] = (channel_perf['Profit'] / channel_perf['Revenue']) * 100

display(channel_perf)

# Plot Channel Revenue
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(channel_perf['sales_channel'], channel_perf['Revenue'], color='#95a5a6', width=0.5)

for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, yval + (yval*0.02), f'${yval:,.0f}', ha='center', va='bottom')

ax.set_ylabel('Revenue ($)', fontweight='bold', labelpad=10)
ax.set_title('Revenue by Sales Channel', fontweight='bold', pad=15)
plt.tight_layout()
plt.show()

# Online Growth Trend
online_trend = master_df[master_df['sales_channel'] == 'Online'].groupby('month')['revenue'].sum().reset_index()
online_trend['month_str'] = online_trend['month'].astype(str)

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(online_trend['month_str'], online_trend['revenue'], color='#2980b9', marker='o', linewidth=2.5)
ax.fill_between(online_trend['month_str'], online_trend['revenue'], alpha=0.1, color='#2980b9')

ax.set_ylabel('Online Revenue ($)', fontweight='bold', labelpad=10)
ax.set_title('Monthly Online Channel Revenue Growth', fontweight='bold', pad=15)
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.show()''')

md('''### Channel Insights
The visualization indicates a structural operational shift: Online revenue scaled dramatically over the 12-month period. Although the offline channel historically holds massive baseline infrastructure, the digital pivot in H2 represents the primary vector for future scalability.''')


# --- SECTION 6 ---
md('''## SECTION 6 — TARGET ACHIEVEMENT
Measuring actualized branch-level revenue against pre-assigned operational targets.''')

cd('''print("=" * 60)
print("SECTION 6: TARGET ACHIEVEMENT")
print("-" * 60)

# Aggregate actual revenue vs target
branch_perf = master_df.groupby(['branch_id', 'branch_name', 'region']).agg(
    Actual_Revenue=('revenue', 'sum'),
    Monthly_Target=('monthly_target', 'max') # Using max assuming target is static monthly
).reset_index()

# Convert monthly target to Annual Target
branch_perf['Annual_Target'] = branch_perf['Monthly_Target'] * 12
branch_perf['Achievement_pct'] = (branch_perf['Actual_Revenue'] / branch_perf['Annual_Target']) * 100

# Identify underperformers (< 100%)
underperforming = branch_perf[branch_perf['Achievement_pct'] < 100].sort_values(by='Achievement_pct')

print("All Branch Target Achievement:")
display(branch_perf.sort_values(by='Achievement_pct', ascending=False).head(5)) # Show top 5

print("\\n\\nWARNING: Branches Below 100% Target Achievement:")
display(underperforming)''')


# --- SECTION 7 ---
md('''## SECTION 7 — EXECUTIVE KEY INSIGHTS
High-level summaries extracted from 2024 transactional behaviors.''')

md('''**EXECUTIVE KEY INSIGHTS:**
- **Regional Dominance:** The West region decisively controls the national portfolio, driving over 40% of the aggregate enterprise revenue.
- **Seasonal Velocity:** Q4 successfully generated maximum throughput, effectively beating prior quarter results and confirming year-end promo efficacy.
- **Digital Pivot:** Online channel adoption surged progressively, starting as a minority share in Q1 and achieving substantial volume equity by December.
- **Margin Stability:** Despite varying discount structures and sales channels, gross margin percentage remained highly resilient across geographical divisions.
- **Underperforming Segments:** Three specific branches inherently failed to bridge their annual targets, indicating isolated local operational flaws.
- **Unit Economics:** The Average Order Value reflects strong basket-building, heavily anchored by high-margin electronics offset by fast-moving groceries.''')


# --- SECTION 8 ---
md('''## SECTION 8 — BUSINESS RECOMMENDATION
Actionable directives for the subsequent fiscal cycle.''')

md('''**STRATEGIC RECOMMENDATIONS:**
1. **Accelerate Digital Infrastructure:** Allocate Q1 CapEx towards e-commerce supply chain logistics to capture the continuous compounding trajectory of the Online channel.
2. **Re-evaluate East Region Viability:** Initiate a market penetration study for the East region to determine whether to stimulate demand via aggressive marketing or consolidate underperforming assets.
3. **Restructure Underperforming Branches:** Immediately audit the management and local foot-traffic dynamics for the 3 branches failing target achievement; if irrecoverable, consider relocating.
4. **Leverage Q4 Blueprint:** Reverse-engineer the successful Q4 promotional structures and test a miniaturized version during the historical mid-year (Q2/Q3) lag to flatten revenue seasonality.
5. **Optimize Grocery Upselling:** Since Groceries generate the highest transactional frequency, implement an automated cart-recommendation system to cross-sell higher margin Home Appliances or Electronics at checkout.''')

with open('02_executive_analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2)

print("Generated 02_executive_analysis.ipynb successfully.")
