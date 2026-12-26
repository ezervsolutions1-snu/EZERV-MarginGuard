import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("results/seasonal_analysis.csv")

plt.figure(figsize=(12, 6))

plt.bar(df["Month_Name"], df["Average_Revenue"])

plt.title("MarginGuard - Average Monthly Seasonal Revenue")
plt.xlabel("Month")
plt.ylabel("Average Revenue")

plt.grid(axis="y")
plt.tight_layout()

plt.savefig("results/seasonal_revenue.png")

plt.show()

print("Seasonal chart saved successfully!")