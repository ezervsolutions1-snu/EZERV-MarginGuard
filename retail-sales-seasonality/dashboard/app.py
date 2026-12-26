import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="MarginGuard",
    page_icon="📊",
    layout="wide"
)

# -----------------------------
# LOAD DATA
# -----------------------------

df = pd.read_csv(
    "data/processed/cleaned_retail_data.csv",
    low_memory=False
)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Year"] = df["InvoiceDate"].dt.year
df["Month"] = df["InvoiceDate"].dt.month

# -----------------------------
# HEADER
# -----------------------------

st.title("📊 MarginGuard")
st.subheader("Retail Sales Trend & Seasonality Dashboard")

st.caption(
    "Retail Sales Analytics | Revenue Trends | Seasonal Patterns"
)

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------

st.sidebar.header("Sales Filters")

years = ["All"] + sorted(df["Year"].unique().tolist())

selected_year = st.sidebar.selectbox(
    "Select Year",
    years
)

months = {
    "All": 0,
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12
}

selected_month = st.sidebar.selectbox(
    "Select Month",
    list(months.keys())
)

filtered_df = df.copy()

if selected_year != "All":
    filtered_df = filtered_df[
        filtered_df["Year"] == selected_year
    ]

if selected_month != "All":
    filtered_df = filtered_df[
        filtered_df["Month"] == months[selected_month]
    ]

# -----------------------------
# KPI CALCULATIONS
# -----------------------------

total_revenue = filtered_df["Sales"].sum()
total_units = filtered_df["Quantity"].sum()
total_transactions = filtered_df["Invoice"].nunique()

# -----------------------------
# KPI CARDS
# -----------------------------

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Revenue",
    f"{total_revenue:,.2f}"
)

col2.metric(
    "Units Sold",
    f"{total_units:,.0f}"
)

col3.metric(
    "Transactions",
    f"{total_transactions:,.0f}"
)

st.divider()

# -----------------------------
# MONTHLY SALES TREND
# -----------------------------

st.header("📈 Monthly Sales Trend")

monthly = filtered_df.groupby(
    filtered_df["InvoiceDate"].dt.to_period("M")
).agg(
    Revenue=("Sales", "sum"),
    Units=("Quantity", "sum"),
    Transactions=("Invoice", "nunique")
).reset_index()

monthly["InvoiceDate"] = monthly["InvoiceDate"].astype(str)

fig1 = px.line(
    monthly,
    x="InvoiceDate",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend",
    labels={
        "InvoiceDate": "Month",
        "Revenue": "Revenue"
    }
)

st.plotly_chart(
    fig1,
    use_container_width=True
)

# -----------------------------
# SEASONAL ANALYSIS
# -----------------------------

st.header("📅 Seasonal Revenue Analysis")

seasonal = filtered_df.groupby("Month")["Sales"].sum().reset_index()

seasonal["Month_Name"] = seasonal["Month"].apply(
    lambda x: pd.Timestamp(month=x, day=1, year=2000).strftime("%b")
)

fig2 = px.bar(
    seasonal,
    x="Month_Name",
    y="Sales",
    title="Revenue by Month",
    labels={
        "Month_Name": "Month",
        "Sales": "Revenue"
    }
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

# -----------------------------
# TOP SELLING PRODUCTS
# -----------------------------

st.header("🛒 Top Selling Products")

top_products = filtered_df.groupby("Description").agg(
    Units_Sold=("Quantity", "sum"),
    Revenue=("Sales", "sum")
).reset_index()

top_products = top_products.sort_values(
    by="Revenue",
    ascending=False
).head(10)

st.dataframe(
    top_products,
    use_container_width=True
)

# -----------------------------
# COUNTRY-WISE REVENUE
# -----------------------------

st.header("🌍 Country-Wise Revenue")

country_sales = filtered_df.groupby("Country")["Sales"].sum().reset_index()

country_sales = country_sales.sort_values(
    by="Sales",
    ascending=False
).head(10)

fig3 = px.bar(
    country_sales,
    x="Country",
    y="Sales",
    title="Top 10 Countries by Revenue"
)

st.plotly_chart(
    fig3,
    use_container_width=True
)

# -----------------------------
# BUSINESS INSIGHTS
# -----------------------------

st.header("💡 Business Insights")

st.info(
    "November is the highest average revenue month, "
    "with approximately 1.49 million in sales."
)

st.info(
    "February has the lowest average revenue, "
    "at approximately 538,486."
)

st.info(
    "Revenue rises significantly from September to November, "
    "indicating a recurring high-sales period."
)

st.info(
    "Retailers could review inventory availability before "
    "the September–November peak period."
)

st.info(
    "Low-sales months may offer opportunities for targeted "
    "promotions and demand-generation strategies."
)

st.warning(
    "This dataset contains sales and price information, "
    "but no product cost or inventory data. "
    "Profit margin and inventory efficiency cannot be calculated."
)

# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.caption(
    "MarginGuard | Retail Sales Trend & Seasonality | Analytics Prototype"
)