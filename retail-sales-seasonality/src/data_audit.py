import pandas as pd

file_path = "data/raw/online_retail_II.xlsx"

print("Loading dataset...")

sheet1 = pd.read_excel(file_path, sheet_name=0)
sheet2 = pd.read_excel(file_path, sheet_name=1)

df = pd.concat([sheet1, sheet2], ignore_index=True)

print("\nDATASET OVERVIEW")
print("Total Records:", len(df))
print("Total Columns:", len(df.columns))
print("Columns:", list(df.columns))

print("\nDATE RANGE")
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

print("Start Date:", df["InvoiceDate"].min())
print("End Date:", df["InvoiceDate"].max())

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nNEGATIVE QUANTITIES")
print((df["Quantity"] < 0).sum())

print("\nINVALID PRICES")
print((df["Price"] <= 0).sum())

print("\nCANCELLATIONS")
print(df["Invoice"].astype(str).str.startswith("C").sum())

print("\nAUDIT COMPLETED")