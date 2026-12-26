import pandas as pd

df = pd.read_csv(
    "data/processed/cleaned_retail_data.csv",
    low_memory=False
)

monthly = pd.read_csv("results/monthly_sales_trend.csv")

print("DASHBOARD DATA VALIDATION")
print("------------------------")

print("Revenue:", round(df["Sales"].sum(), 2))
print("Units Sold:", df["Quantity"].sum())
print("Transactions:", df["Invoice"].nunique())

print("\nMONTHLY REVENUE VALIDATION")

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)

check = df.groupby("Month")["Sales"].sum().reset_index()

check.columns = ["Month", "Calculated_Revenue"]

comparison = monthly.merge(check, on="Month")

comparison["Difference"] = (
    comparison["Revenue"] - comparison["Calculated_Revenue"]
)

print(comparison[["Month", "Revenue", "Calculated_Revenue", "Difference"]].to_string(index=False))

if comparison["Difference"].abs().max() < 0.01:
    print("\nVALIDATION PASSED")
else:
    print("\nVALIDATION NEEDS REVIEW")
    