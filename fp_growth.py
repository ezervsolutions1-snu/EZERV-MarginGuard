
import pandas as pd
import time

from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import fpgrowth, association_rules


# ==========================================
# 1. EXPERIMENTAL CONFIGURATION
# ==========================================

MIN_SUPPORT = 0.30
MIN_CONFIDENCE = 0.50

CSV_FILE = "sample_transactions.csv"


# ==========================================
# 2. LOAD TRANSACTION DATASET
# ==========================================

df = pd.read_csv(CSV_FILE)

# Validate required columns
if "transaction_id" not in df.columns or "products" not in df.columns:
    raise ValueError(
        "CSV must contain 'transaction_id' and 'products' columns."
    )

if df["products"].isna().any():
    raise ValueError("The products column contains missing values.")

# Convert semicolon-separated products into lists
transactions = df["products"].apply(
    lambda x: [item.strip() for item in x.split(";") if item.strip()]
).tolist()

print("==========================================")
print("       FP-GROWTH IMPLEMENTATION")
print("==========================================")

print("\nExperimental Configuration")
print("------------------------------------------")
print("Algorithm          : FP-Growth")
print("Minimum Support    :", MIN_SUPPORT)
print("Minimum Confidence :", MIN_CONFIDENCE)
print("Number of Transactions:", len(transactions))


# ==========================================
# 3. ONE-HOT ENCODE TRANSACTIONS
# ==========================================

encoder = TransactionEncoder()

encoded_data = encoder.fit(transactions).transform(transactions)

encoded_df = pd.DataFrame(
    encoded_data,
    columns=encoder.columns_
)

print("\nOne-Hot Encoded Dataset")
print("------------------------------------------")
print(encoded_df)


# ==========================================
# 4. APPLY FP-GROWTH
# ==========================================

start_time = time.perf_counter()

frequent_itemsets = fpgrowth(
    encoded_df,
    min_support=MIN_SUPPORT,
    use_colnames=True
)

end_time = time.perf_counter()

execution_time = end_time - start_time


# ==========================================
# 5. DISPLAY FREQUENT ITEMSETS
# ==========================================

frequent_itemsets = frequent_itemsets.sort_values(
    by=["support", "itemsets"],
    ascending=[False, True]
).reset_index(drop=True)

print("\n==========================================")
print("          FREQUENT ITEMSETS")
print("==========================================")

if not frequent_itemsets.empty:

    display_itemsets = frequent_itemsets.copy()

    display_itemsets["itemsets"] = display_itemsets[
        "itemsets"
    ].apply(lambda x: ", ".join(sorted(x)))

    display_itemsets["support"] = display_itemsets[
        "support"
    ].round(3)

    print(
        display_itemsets.to_string(index=False)
    )

else:
    print("No frequent itemsets found.")


# ==========================================
# 6. GENERATE ASSOCIATION RULES
# ==========================================

rules = association_rules(
    frequent_itemsets,
    metric="confidence",
    min_threshold=MIN_CONFIDENCE
)


# ==========================================
# 7. DISPLAY ASSOCIATION RULES
# ==========================================

print("\n==========================================")
print("          ASSOCIATION RULES")
print("==========================================")

if not rules.empty:

    display_rules = rules.copy()

    display_rules["antecedents"] = display_rules[
        "antecedents"
    ].apply(lambda x: ", ".join(sorted(x)))

    display_rules["consequents"] = display_rules[
        "consequents"
    ].apply(lambda x: ", ".join(sorted(x)))

    display_rules = display_rules.sort_values(
        by="confidence",
        ascending=False
    )

    display_rules = display_rules[
        [
            "antecedents",
            "consequents",
            "support",
            "confidence",
            "lift"
        ]
    ].round(3)

    print(
        display_rules.to_string(index=False)
    )

    print("\nTotal Association Rules:", len(rules))

else:
    print("No association rules found.")


# ==========================================
# 8. EXECUTION SUMMARY
# ==========================================

print("\n==========================================")
print("          EXECUTION SUMMARY")
print("==========================================")

print("Total Transactions :", len(transactions))
print("Unique Products    :", len(encoder.columns_))
print("Frequent Itemsets  :", len(frequent_itemsets))
print("Association Rules  :", len(rules))

print(
    "Execution Time     :",
    round(execution_time, 6),
    "seconds"
)

print("\nFP-Growth execution completed successfully!")
