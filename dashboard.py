import streamlit as st
import pandas as st_pd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Set page config
st.set_page_config(
    page_title="Enterprise Sales Dashboard",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for UI adjustments
st.markdown("""
<style>
    .reportview-container .main .block-container {
        padding-top: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 5px;
        padding: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Function to load data with caching to optimize performance
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('sales_data_clean.csv')
        df['date'] = pd.to_datetime(df['date'])
        df['month_name'] = df['date'].dt.strftime('%b %Y')
        df['month'] = df['date'].dt.to_period('M').astype(str)
        return df
    except FileNotFoundError:
        st.error("Error: sales_data_clean.csv not found. Please ensure the data generation script has been run.")
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.stop()

# --- SIDEBAR FILTERS ---
st.sidebar.title("🔍 Filter Data")
st.sidebar.markdown("Use these filters to dynamically slice the dashboard.")

# Region Filter
selected_regions = st.sidebar.multiselect(
    "Select Region",
    options=df['region'].unique(),
    default=df['region'].unique()
)

# Category Filter
selected_categories = st.sidebar.multiselect(
    "Select Product Category",
    options=df['category'].unique(),
    default=df['category'].unique()
)

# Sales Channel Filter
selected_channels = st.sidebar.multiselect(
    "Select Sales Channel",
    options=df['sales_channel'].unique(),
    default=df['sales_channel'].unique()
)

# Apply filters
filtered_df = df[
    (df['region'].isin(selected_regions)) &
    (df['category'].isin(selected_categories)) &
    (df['sales_channel'].isin(selected_channels))
]

# Only calculate against 'Closed Won' for pure revenue metrics if status exists
# (To be safe with the generator structure, we check if 'status' exists)
if 'status' in filtered_df.columns:
    won_df = filtered_df[filtered_df['status'] == 'Closed Won']
else:
    won_df = filtered_df

# --- HEADER ---
st.title("🏢 Enterprise Sales Performance Dashboard")
st.markdown("Interactive Analytical Portfolio demonstrating Top-Line Revenue, Profitability, and Channel Growth.")
st.divider()

# --- KPIs ---
total_revenue = won_df['revenue'].sum()
total_profit = won_df['profit'].sum()
gross_margin = (total_profit / total_revenue) * 100 if total_revenue > 0 else 0
total_transactions = len(won_df)

# Helper function to format large numbers
def format_large_number(num):
    if num >= 1_000_000_000:
        return f"${num/1_000_000_000:.2f}B"
    elif num >= 1_000_000:
        return f"${num/1_000_000:.2f}M"
    elif num >= 1_000:
        return f"${num/1_000:.1f}K"
    else:
        return f"${num:.0f}"

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="Total Revenue", value=format_large_number(total_revenue))
with col2:
    st.metric(label="Total Profit", value=format_large_number(total_profit))
with col3:
    st.metric(label="Gross Margin (%)", value=f"{gross_margin:.1f}%")
with col4:
    st.metric(label="Total Won Deals", value=f"{total_transactions:,}")

st.divider()

# --- CHARTS ROW 1 ---
st.subheader("📈 Monthly Performance Trend")
# Grouping by month
monthly_trend = won_df.groupby('month')[['revenue', 'profit']].sum().reset_index()

fig_trend = px.line(
    monthly_trend, 
    x='month', 
    y=['revenue', 'profit'],
    labels={'value': 'Amount ($)', 'month': 'Month', 'variable': 'Metric'},
    title="Revenue & Profit Trajectory (2024)",
    markers=True,
    color_discrete_map={'revenue': '#2c3e50', 'profit': '#18bc9c'}
)
fig_trend.update_layout(xaxis_tickangle=-45, legend_title_text='Metric')
st.plotly_chart(fig_trend, use_container_width=True)

# --- CHARTS ROW 2 ---
col_ch1, col_ch2 = st.columns(2)

with col_ch1:
    st.subheader("🌎 Regional Revenue Share")
    region_rev = won_df.groupby('region')['revenue'].sum().reset_index()
    fig_region = px.pie(
        region_rev, 
        names='region', 
        values='revenue', 
        title="Revenue by Region",
        hole=0.4,
        color_discrete_sequence=px.colors.sequential.Teal
    )
    fig_region.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_region, use_container_width=True)

with col_ch2:
    st.subheader("📦 Category Profitability")
    cat_prof = won_df.groupby('category')[['revenue', 'profit']].sum().reset_index()
    cat_prof['margin'] = (cat_prof['profit'] / cat_prof['revenue']) * 100
    
    fig_cat = px.bar(
        cat_prof.sort_values('revenue', ascending=True), 
        x='revenue', 
        y='category', 
        orientation='h',
        title="Revenue by Product Category (Color = Margin %)",
        color='margin',
        color_continuous_scale='Viridis',
        labels={'revenue': 'Total Revenue ($)', 'category': 'Category'}
    )
    st.plotly_chart(fig_cat, use_container_width=True)

# --- SECTION 3: TOP SALES REPS ---
st.divider()
st.subheader("🏆 Sales Representative Leaderboard")

if 'sales_rep' in won_df.columns:
    rep_perf = won_df.groupby('sales_rep').agg(
        Total_Revenue=('revenue', 'sum'),
        Deals_Won=('transaction_id', 'count')
    ).reset_index().sort_values(by='Total_Revenue', ascending=False)
    
    rep_perf['Average_Deal_Size'] = rep_perf['Total_Revenue'] / rep_perf['Deals_Won']
    
    # Format columns for display
    display_reps = rep_perf.head(10).copy()
    display_reps['Total_Revenue'] = display_reps['Total_Revenue'].apply(lambda x: f"${x:,.0f}")
    display_reps['Average_Deal_Size'] = display_reps['Average_Deal_Size'].apply(lambda x: f"${x:,.0f}")
    
    st.dataframe(display_reps, use_container_width=True, hide_index=True)
else:
    st.info("Sales Rep data not found in this dataset view.")

# --- FOOTER ---
st.markdown("---")
st.markdown("*Generated exclusively for Data Analyst Portfolio Demonstration.*")
