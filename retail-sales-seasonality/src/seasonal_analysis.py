import pandas as pd

df = pd.read_csv("data/processed/cleaned_retail_data.csv")
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

df["Year"] = df["InvoiceDate"].dt.year
df["Month"] = df["InvoiceDate"].dt.month

monthly = df.groupby(["Year", "Month"])["Sales"].sum().reset_index()

seasonal = monthly.pivot(
    index="Month",
    columns="Year",
    values="Sales"
)

seasonal["Average_Revenue"] = seasonal.mean(axis=1)

month_names = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

seasonal["Month_Name"] = month_names

seasonal = seasonal[
    ["Month_Name"] + [col for col in seasonal.columns if col != "Month_Name"]
]

print("MONTHLY SEASONAL ANALYSIS")
print("------------------------")
print(seasonal.to_string(index=False))

print("\nHighest Average Revenue Month:")
print(seasonal.loc[seasonal["Average_Revenue"].idxmax()])

print("\nLowest Average Revenue Month:")
print(seasonal.loc[seasonal["Average_Revenue"].idxmin()])

seasonal.to_csv("results/seasonal_analysis.csv", index=False)

print("\nSeasonal analysis saved successfully!")