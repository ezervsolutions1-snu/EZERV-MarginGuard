import pandas as pd

file_path = "data/raw/online_retail_II.xlsx"

sheet1 = pd.read_excel(file_path, sheet_name=0)
sheet2 = pd.read_excel(file_path, sheet_name=1)

df = pd.concat([sheet1, sheet2], ignore_index=True)

print("Original Records:", len(df))

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Remove missing product descriptions
df = df.dropna(subset=["Description"])

# Remove cancelled invoices
df = df[~df["Invoice"].astype(str).str.startswith("C")]

# Remove negative or zero quantities
df = df[df["Quantity"] > 0]

# Remove zero or negative prices
df = df[df["Price"] > 0]

# Calculate sales revenue
df["Sales"] = df["Quantity"] * df["Price"]

print("Cleaned Records:", len(df))

print("\nCleaned Dataset Summary")
print(df.describe())

# Save cleaned dataset
df.to_csv("data/processed/cleaned_retail_data.csv", index=False)

print("\nCleaned dataset saved successfully!")