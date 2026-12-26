import pandas as pd

df = pd.read_csv("data/processed/cleaned_retail_data.csv")

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Overall KPIs
total_revenue = df["Sales"].sum()
total_units = df["Quantity"].sum()
total_transactions = df["Invoice"].nunique()

print("OVERALL SALES ANALYSIS")
print("----------------------")
print("Total Revenue:", round(total_revenue, 2))
print("Total Units Sold:", total_units)
print("Total Transactions:", total_transactions)

# Monthly analysis
df["Month"] = df["InvoiceDate"].dt.to_period("M")

monthly = df.groupby("Month").agg(
    Revenue=("Sales", "sum"),
    Units=("Quantity", "sum"),
    Transactions=("Invoice", "nunique")
).reset_index()

monthly["Growth_Percentage"] = monthly["Revenue"].pct_change() * 100

print("\nMONTHLY SALES TREND")
print("----------------------")
print(monthly.to_string(index=False))

# Highest and lowest months
print("\nHighest Revenue Month:")
print(monthly.loc[monthly["Revenue"].idxmax()])

print("\nLowest Revenue Month:")
print(monthly.loc[monthly["Revenue"].idxmin()])

# Save results
monthly.to_csv("results/monthly_sales_trend.csv", index=False)

print("\nMonthly analysis saved successfully!")