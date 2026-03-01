# 🏢 Enterprise Sales Analytics & Strategic Operations

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pandas](https://img.shields.io/badge/Pandas-Data_Manipulation-150458.svg)
![Plotly](https://img.shields.io/badge/Plotly-Interactive_Charts-3F4F75.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Data_App-FF4B4B.svg)

## 📌 Project Overview
This project is an **end-to-end Data Analytics & Business Intelligence Portfolio** simulating a national B2B enterprise in Indonesia. It showcases the ability to transform raw, unstructured transactional data into highly actionable, executive-level strategic decisions. 

Instead of stopping at simple descriptive statistics, this repository deeply explores **Revenue Concentration Risk**, **Pareto Segmenting**, **Sales Imbalances**, and **Time-Series Forecasting**, culminating in a fully interactive C-Suite Dashboard.

## 🎯 The Business Problems Addressed
Enterprise companies often generate noise instead of signal. This project solves three key structural vulnerabilities:
1. **The Pareto Threat:** Does the company rely too heavily on a handful of products to survive? (Mitigating Single-Point-of-Failure Risk).
2. **Sales Dependency:** Are revenue numbers equally distributed, or is the organization artificially propped up by 1 or 2 elite "Rainmaker" Sales Reps?
3. **Inventory Extrapolation:** Can we accurately predict Q1 post-holiday slumps to prevent purchasing unneeded inventory based on Q4 momentum?

---

## 📂 Repository Architecture

The project is chronologically structured across 5 Python Jupyter Notebooks representing the full analytical lifecycle, plus 1 Interactive Web Application.

### 📊 Phase 1: Data Engineering & Validation
* **`01_Enterprise_Data_Validation.ipynb`**
  * Automated testing scripts verifying foreign-key constraints across Star Schemas mapping 25,000 transactions.
  * Re-calculating raw line-item variables (`Profit`, `Revenue`) against base formulas to detect computational slippages.

### 📈 Phase 2: Executive Reporting (Descriptive)
* **`02_executive_analysis.ipynb`**
  * Top-Level KPI Aggregations (AOV, Gross Margin %, Regional Splits).
  * Visualization of structural operational shifts (e.g., the pivot from Offline baseline channels to Online channels).

### ⚡ Phase 3: Strategic Portfolio Analysis (Diagnostic)
* **`03_Product_Pareto_Strategic_Analysis.ipynb`**
  * Applying the **80/20 Rule** visually overlaying cumulative contribution bounds against standard bar plots.
  * Generating an automated Business Matrix grouping the 150-SKU catalog into `STAR`, `VOLUME DRIVER`, `NICHE`, and `UNDERPERFORMER` quadrants using median profit/revenue splits.

### 🚨 Phase 4: Business Risk Profiling (Simulations)
* **`04_Business_Risk_and_Sales_Performance.ipynb`**
  * Constructing mathematical "Shock Simulations" (e.g., predicting immediate top-line impacts if Top 3 items drop 15%, or global margins compress).
  * Analyzing specific rep-level output (Deal Size vs Volumes) to calculate Corporate Revenue vulnerability tied strictly to the #1 Sales Rep.

### 🔮 Phase 5: Predictive Analytics (Forecasting)
* **`05_Revenue_Forecasting.ipynb`**
  * Rolling raw data into `Weekly` Time-Series distributions.
  * Extrapolating baseline 2024 growth regressions (via `scipy.stats`) firmly into Q1 2025.
  * Adjusting the mathematical linear forecast downwards using a realistic *Historical Seasonality Q4 Contraction Ratio* for practical budgeting metrics.

### 🕸️ Phase 6: Production Dashboard
* **`dashboard.py`**
  * A scalable, interactive web app built in Streamlit.
  * Dynamically recalculating total KPIs referencing heavily-loaded Plotly charts whenever Sidebar filters (Region/Category) are modified.

---

## 🛠️ Tech Stack Used
* **Languages:** Python
* **Data Manipulation:** `pandas`, `numpy`
* **Statistical Modeling:** `scipy`
* **Static Visuals:** `matplotlib`, `seaborn`
* **Interactive Visuals:** `plotly`
* **Dashboard Deployment:** `streamlit`

---

## 🚀 How to Run Locally

If you'd like to clone the repository and interact with the data directly:

**1. Clone the repository**
```bash
git clone https://github.com/YourUsername/Enterprise-Sales-Analytics.git
cd Enterprise-Sales-Analytics
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Launch the Interactive Dashboard**
```bash
streamlit run dashboard.py
```
*(The dashboard will automatically open in your local web browser dynamically tracking the `sales_data_clean.csv` dataframe).*

---
*Created by [Your Name] for demonstration of Advanced Data Analytics & Enterprise Strategic Operations.*
