import pandas as pd
import matplotlib.pyplot as plt

monthly = pd.read_csv("results/monthly_sales_trend.csv")

monthly["Month"] = monthly["Month"].astype(str)

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["Month"],
    monthly["Revenue"],
    marker="o"
)

plt.title("MarginGuard - Monthly Sales Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=60)
plt.grid(True)

plt.tight_layout()
plt.savefig("results/monthly_sales_trend.png")

plt.show()

print("Sales trend chart saved successfully!")